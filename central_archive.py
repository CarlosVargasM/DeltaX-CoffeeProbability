"""Read existing central observations; never contact satellite providers."""
import json
from urllib.request import urlopen
from urllib.parse import urlencode
from pathlib import Path
import argparse
import os

def stream(base, territory, **filters):
    if not base:
        raise RuntimeError("Central archive endpoint not configured")
    url=base.rstrip("/")+"/api/satellite/observations?"+urlencode({"territory":territory,**filters})
    with urlopen(url) as response:
        for line in response:
            row=json.loads(line)
            if row.get("territory",row.get("requested_territory"))!=territory:
                raise ValueError("Territory mismatch")
            yield row

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--territory",default="SV-05")
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--ee-source",action="append",default=[])
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    sources=[("mrv",os.environ.get("DELTAX_MRV_API") or (os.environ["DELTAX_ARCHIVE_GATEWAY"].rstrip("/")+"/mrv" if os.environ.get("DELTAX_ARCHIVE_GATEWAY") else None),{})]
    sources += [("ee-"+s,os.environ.get("DELTAX_EARTHENGINE_API") or (os.environ["DELTAX_ARCHIVE_GATEWAY"].rstrip("/")+"/earthengine" if os.environ.get("DELTAX_ARCHIVE_GATEWAY") else None),{"source":s}) for s in a.ee_source]
    report={}
    for name,base,filters in sources:
        target=a.output/(name+".ndjson")
        temp=target.with_suffix(".tmp")
        count=0
        try:
            with temp.open("w") as out:
                for row in stream(base,a.territory,**filters):
                    out.write(json.dumps(row,allow_nan=False)+"\n")
                    count+=1
            temp.replace(target)
            report[name]={"records":count,"status":"read"}
        except Exception as exc:
            temp.unlink(missing_ok=True)
            report[name]={"status":"unavailable","error":type(exc).__name__}
    print(json.dumps(report))
    if any(v["status"]!="read" for v in report.values()):raise SystemExit(1)
if __name__=="__main__":main()
