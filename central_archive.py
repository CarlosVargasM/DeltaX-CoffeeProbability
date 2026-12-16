"""Read existing central observations; never contact satellite providers."""
import json
from urllib.request import urlopen
from urllib.parse import urlencode
from pathlib import Path
import argparse
import os
import sqlite3, hashlib, base64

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

def sql_stream(paths, territory):
    for path in paths:
        with sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro",uri=True) as db:
            db.row_factory=sqlite3.Row
            for record in db.execute("SELECT o.*,t.geometry_hash,t.selection_json,t.intersection_method FROM satellite_observations o JOIN satellite_observation_territories t ON o.id=t.observation_id WHERE t.territory_id=?",(territory,)):
                row=dict(record)
                payload=row.pop("payload_blob")
                if payload is None or hashlib.sha256(payload).hexdigest()!=row["payload_sha256"]:
                    raise ValueError("Missing or invalid original payload")
                row.update(payload_base64=base64.b64encode(payload).decode(),requested_territory=territory,source="MRV")
                yield row

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--territory",default="SV-05")
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--ee-source",action="append",default=[])
    p.add_argument("--mrv-sql",action="append",default=[])
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    sources=[("mrv",os.environ.get("DELTAX_MRV_API"),{})]
    sources += [("ee-"+s,os.environ.get("DELTAX_EARTHENGINE_API"),{"source":s}) for s in a.ee_source]
    report={}
    for name,base,filters in sources:
        target=a.output/(name+".ndjson")
        temp=target.with_suffix(".tmp")
        count=0
        try:
            with temp.open("w") as out:
                for row in (sql_stream(a.mrv_sql,a.territory) if name=="mrv" and a.mrv_sql else stream(base,a.territory,**filters)):
                    out.write(json.dumps(row,allow_nan=False)+"\n")
                    count+=1
            if not count: raise ValueError("No territorial records")
            temp.replace(target)
            report[name]={"records":count,"status":"read"}
        except Exception as exc:
            temp.unlink(missing_ok=True)
            report[name]={"status":"unavailable","error":type(exc).__name__}
    print(json.dumps(report))
    if any(v["status"]!="read" for v in report.values()):raise SystemExit(1)
if __name__=="__main__":main()
