# Created and owned by Shoukhin.
import json,re,math
from pathlib import Path
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}",x):raise ValueError("invalid identifier")
    return x
def num(x,lo=0,hi=10**12):
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid integer")
    return x
def text(x,limit=2000):
    if not isinstance(x,str) or not x.strip() or len(x)>limit or "\x00" in x:raise ValueError("invalid text")
    return x
def rows(x,limit=1000):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("invalid list")
    return x
import sqlite3
def sha(x):
    if not isinstance(x,str) or not re.fullmatch(r"[a-f0-9]{64}",x):raise ValueError("digest required")
    return x
def run(d,db=":memory:"):
    workers={}
    for w in rows(d["workers"],100):
        i=ident(w["id"])
        if i in workers:raise ValueError("duplicate worker")
        workers[i]={ident(x) for x in rows(w["capabilities"],30)}
    c=sqlite3.connect(db,timeout=5);c.row_factory=sqlite3.Row
    try:
        c.execute("CREATE TABLE IF NOT EXISTS jobs(seq INTEGER PRIMARY KEY,id TEXT UNIQUE,capability TEXT,payload TEXT,state TEXT,worker TEXT,receipt INTEGER,result TEXT)");c.commit();events=[]
        with c:
            c.execute("BEGIN IMMEDIATE")
            for x in rows(d["operations"],1000):
                a=x["action"]
                if a=="enqueue":
                    i=ident(x["id"]);cap=ident(x["capability"]);p=sha(x["payload_sha256"])
                    if c.execute("SELECT 1 FROM jobs WHERE id=?",(i,)).fetchone():raise ValueError("duplicate task")
                    c.execute("INSERT INTO jobs(id,capability,payload,state) VALUES(?,?,?,'pending')",(i,cap,p))
                elif a=="claim":
                    w=ident(x["worker"])
                    if w not in workers:raise ValueError("unknown worker")
                    if c.execute("SELECT 1 FROM jobs WHERE state='claimed' AND worker=?",(w,)).fetchone():raise ValueError("worker busy")
                    job=next((j for j in c.execute("SELECT * FROM jobs WHERE state='pending' ORDER BY seq") if j["capability"] in workers[w]),None)
                    if job:
                        c.execute("UPDATE jobs SET state='claimed',worker=?,receipt=? WHERE id=?",(w,job["seq"],job["id"]));events.append({"id":job["id"],"receipt":job["seq"],"worker":w})
                elif a=="finish":
                    i=ident(x["id"]);w=ident(x["worker"]);r=num(x["receipt"],1);digest=sha(x["result_sha256"])
                    if c.execute("UPDATE jobs SET state='complete',result=? WHERE id=? AND worker=? AND receipt=? AND state='claimed'",(digest,i,w,r)).rowcount!=1:raise ValueError("receipt mismatch")
                else:raise ValueError("unknown operation")
            jobs=[dict(j) for j in c.execute("SELECT * FROM jobs ORDER BY seq LIMIT 1001")]
            if len(jobs)>1000:raise ValueError("queue limit")
        return {"events":events,"jobs":jobs}
    finally:c.close()
