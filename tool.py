# Created and owned by Shoukhin.
import argparse,json
from pathlib import Path
from core import run
def main():
    p=argparse.ArgumentParser();p.add_argument("input");p.add_argument("--db",required=True);a=p.parse_args()
    try:
        with Path(a.input).open("rb") as f:b=f.read(2097153)
        if len(b)>2097152:raise ValueError("input limit")
        d=json.loads(b.decode("utf-8"));print(json.dumps(run(d,a.db),indent=2,allow_nan=False))
    except Exception:p.error("request refused or execution failed")
if __name__=="__main__":main()
