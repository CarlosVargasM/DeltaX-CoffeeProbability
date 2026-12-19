"""Verify exact archived native comparison ZIPs and compute per-scenario checks.
Does not acquire any new data. The workflow run ID and SHA256s bind the artifacts.
"""
import argparse,csv,datetime,hashlib,io,json,math,statistics,zipfile
from pathlib import Path
ARTIFACTS={
 "caf2021":(17312521300,"23ae83dee3b5721a6c44b2a87985be4f5381d6e2c35fba87d7e9dfeadae59b6a","e752e2024c420cb1f4518fcfc29010fa65670afd"),
 "dynacof":(17312600518,"15f57ccb25905451394af95ad6ad45cc1a184ad51e6ff71fc7a17e55185189c6","dbe67964825edffda1b42b4de2f05d38f37eedbe")
}
def verify(model, path):
 id,digest,rev=ARTIFACTS[model]
 assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
 with zipfile.ZipFile(path) as z:
  doc=json.loads(z.read(f"{model}/comparison.json"))
  results=[]
  for name in sorted(n for n in z.namelist() if n.endswith("/daily.csv")):
   base=name.rsplit("/",1)[0]
   raw=z.read(name)
   rows=list(csv.DictReader(io.StringIO(raw.decode())))
   report=json.loads(z.read(base+"/summary.json"))
   assert report in doc["runs"]
   dates=[(datetime.date(2025,1,1)+datetime.timedelta(days=i)).isoformat()for i in range(485)]
   assert len(rows)==report["days"]==485 and [r["date"] for r in rows]==dates
   assert len(rows[0])-1==report["variables"] and all(len(r)==len(rows[0]) for r in rows)
   if model=="caf2021":
    assert all(math.isfinite(float(v)) for r in rows for k,v in r.items() if k!="date")
   for m in report["metrics"]:
    values=[r[m["variable"]] for r in rows]
    if m["variable"]=="Harvest_Fruit":
     assert all(v in ("NA","") for v in values)
     assert all(r["Date_harvest"] in ("NA","") for r in rows)
     assert m["finite_days"]==0 and m["not_applicable_days"]==485
     for k in ("min","max","mean","last"):m[k]=None
    else:
     values=list(map(float,values))
     assert all(map(math.isfinite,values))
     stats={"min":min(values),"max":max(values),"mean":statistics.fmean(values),"last":values[-1]}
     for k,v in stats.items():assert math.isclose(v,m[k],rel_tol=1e-10,abs_tol=1e-10),(model,m["variable"],k)
   if report["scenario"]=="full_sun":
    fields=("Shade_f","CabgT_f") if model=="caf2021" else ("LAI_Tree","Stocking_Tree")
    assert all(abs(float(r[field]))<1e-9 for r in rows for field in fields)
   report["daily_csv_sha256"]=hashlib.sha256(raw).hexdigest()
   report["native_rds_sha256"]=hashlib.sha256(z.read(base+"/native.rds")).hexdigest()
   results.append(report)
 assert len(results)==4 and len({(r["weather"],r["scenario"]) for r in results})==4
 return {"territory":"SV-05","scope":"Regional reference weather and soil, shade and full sun model scenarios; no named full-sun pilot or observed/cooperative-wide estimates","period":["2025-01-01","2026-04-30"],"weather_run":50120935237,"execution_run":50494215181,"artifact_id":id,"artifact_sha256":digest,"original_revision":rev,"verification":"Independent Python CSV check: artifact SHA-256, dates, row and column counts, all CAF values finite, selected DynACof continuous metrics finite, all summary statistics recomputed, no-tree outputs zero in full sun, Harvest_Fruit NA reconciled with Date_harvest; native RDS retained and hashed but not separately decoded","results":results}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("--caf",type=Path,required=True)
 p.add_argument("--dyn",type=Path,required=True)
 p.add_argument("--out",type=Path,required=True)
 a=p.parse_args()
 a.out.mkdir(parents=True,exist_ok=True)
 for model,path in [("caf2021",a.caf),("dynacof",a.dyn)]:
  result=verify(model,path)
  (a.out/f"sv05-{model}-paired-simulation.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
  print(model,len(result["results"]),sum(r["days"] for r in result["results"]),sum(r["days"]*r["variables"] for r in result["results"]))
if __name__=="__main__":main()
