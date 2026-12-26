"""Read existing central observations; never contact satellite providers.

Each source is read from its service when an address is configured, and otherwise from the results
that DeltaX-MRV and DeltaX-EarthEngine publish for every territory of the master."""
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

PUBLISHED={"mrv":"https://raw.githubusercontent.com/CarlosVargasM/DeltaX-MRV/main/data/history/{}.json",
    "earthengine":"https://carlosvargasm.github.io/DeltaX-EarthEngine/territorial-stock/{}.json"}

def published(source, territory, opener=urlopen):
    """One row per month and indicator of the published territorial results."""
    url=PUBLISHED[source].format(territory)
    with opener(url,timeout=60) as response:
        data=json.load(response)
    owner=data["territory"]
    if (owner["id"] if isinstance(owner,dict) else owner)!=territory:
        raise ValueError("Territory mismatch")
    if source=="mrv":
        for month in data["monthly"]:
            for indicator,total in month["totals"].items():
                yield {"territory":territory,"month":month["month"],"indicator":indicator,"value":total["area_weighted_mean"],
                       "coverage_fraction":total["area_coverage_fraction"],"status":month["status"],"source":url}
    else:
        for month in data["months"]:
            for indicator,value in month.items():
                if isinstance(value,(int,float)) and not isinstance(value,bool):
                    yield {"territory":territory,"month":month["month"],"indicator":indicator,"value":value,"partial":month.get("partial"),"source":url}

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
    p.add_argument("--territory",required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--ee-source",action="append",default=[])
    p.add_argument("--mrv-sql",action="append",default=[])
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    ee=os.environ.get("DELTAX_EARTHENGINE_API")
    sources=[("mrv",os.environ.get("DELTAX_MRV_API"),{})]
    sources += [("ee-"+s,ee,{"source":s}) for s in a.ee_source] if ee else [("earthengine",None,{})]
    report={}
    for name,base,filters in sources:
        target=a.output/(name+".ndjson")
        temp=target.with_suffix(".tmp")
        count=0
        try:
            with temp.open("w") as out:
                for row in (sql_stream(a.mrv_sql,a.territory) if name=="mrv" and a.mrv_sql else stream(base,a.territory,**filters) if base else published(name,a.territory)):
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
