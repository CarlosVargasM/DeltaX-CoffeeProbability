"""Retrieve numerical agroclimate and soil model inputs; no new satellite imagery."""
import csv,datetime as dt,json,math,statistics,sys,urllib.parse,urllib.request
from pathlib import Path
LON,LAT=-88.198333,13.77175
SCOPE="Canonical MRV SV-05 reference Caserio El Tablon, 1425 m; one scenario point, not ownership boundary or 490-ha average"
MASTER="CarlosVargasM/DeltaX-MRV/engine/DeltaX-Master-Geometries.json blob ecf0baf69bc3e9555c779d7dd294b67f8ec73a17"
START,END="2025-01-01","2026-04-30"
OUT=Path("evidence");OUT.mkdir(exist_ok=True)
def write(name,obj):
    (OUT/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False))
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"DeltaX scientific numerical reference retrieval"})
    with urllib.request.urlopen(req,timeout=60) as r:return r.read()
def weather():
    codes=["T2M","T2M_MAX","T2M_MIN","PRECTOTCORR","RH2M","WS2M","PS","ALLSKY_SFC_SW_DWN","GWETROOT"]
    query=urllib.parse.urlencode({"parameters":",".join(codes),"community":"AG","latitude":LAT,"longitude":LON,"start":START.replace("-",""),"end":END.replace("-",""),"format":"JSON","time-standard":"LST"})
    url="https://power.larc.nasa.gov/api/temporal/daily/point?"+query
    raw=json.loads(get(url));write("power-original.json",raw)
    p=raw["properties"]["parameter"];a=dt.date.fromisoformat(START);b=dt.date.fromisoformat(END)
    dates=[(a+dt.timedelta(days=i)).strftime("%Y%m%d") for i in range((b-a).days+1)]
    fill=raw.get("header",{}).get("fill_value",-999);summary={}
    with (OUT/"weather-daily.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["date"]+codes)
        for d in dates:w.writerow([d]+[p[k].get(d) if p[k].get(d) not in (None,fill,-999) else "" for k in codes])
    for k in codes:
        values=[p[k].get(d) for d in dates];valid=[x for x in values if isinstance(x,(float,int)) and math.isfinite(x) and x not in (fill,-999)]
        summary[k]={"valid_days":len(valid),"unit":raw.get("parameters",{}).get(k,{}).get("units"),"mean":statistics.mean(valid) if valid else None,"min":min(valid) if valid else None,"max":max(valid) if valid else None,"sum":sum(valid) if k=="PRECTOTCORR" and len(valid)==len(dates) else None}
    report={"source":"NASA POWER AG daily LST","scope":SCOPE,"master":MASTER,"coordinates":[LON,LAT],"url":url,"period":[START,END],"expected_days":len(dates),"variables":summary,"complete":all(x["valid_days"]==len(dates) for x in summary.values())}
    write("weather-summary.json",report);print("SV05_WEATHER",json.dumps(report,allow_nan=False),flush=True)
def soil(prop):
    from rasterio.io import MemoryFile
    from rasterio.warp import transform
    props={"bdod":(100,"kg/dm3"),"sand":(10,"%"),"silt":(10,"%"),"clay":(10,"%"),"soc":(10,"g/kg"),"phh2o":(10,"pH"),"cfvo":(10,"vol%"),"wv0033":(10,"vol%"),"wv1500":(10,"vol%")}
    factor,unit=props[prop];rows=[]
    for depth in ["0-5","5-15","15-30","30-60","60-100","100-200"]:
        rec={"property":prop,"depth_cm":depth,"unit":unit,"value":None}
        for service_prop in ([prop,"wv003"] if prop=="wv0033" else [prop]):
            layer=service_prop+"_"+depth+"cm_mean"
            params=[("map","/map/"+service_prop+".map"),("SERVICE","WCS"),("VERSION","2.0.1"),("REQUEST","GetCoverage"),("COVERAGEID",layer),("FORMAT","image/tiff"),("SUBSET",f"long({LON-.005},{LON+.005})"),("SUBSET",f"lat({LAT-.005},{LAT+.005})"),("SUBSETTINGCRS","http://www.opengis.net/def/crs/EPSG/0/4326"),("OUTPUTCRS","http://www.opengis.net/def/crs/EPSG/0/4326")]
            url="https://maps.isric.org/mapserv?"+urllib.parse.urlencode(params)
            try:
                raw=get(url)
                with MemoryFile(raw) as m,m.open() as ds:
                    x,y=transform("EPSG:4326",ds.crs,[LON],[LAT]);v=next(ds.sample([(x[0],y[0])],masked=True))[0]
                    if getattr(v,"mask",False) or not math.isfinite(float(v)) or float(v)<0:raise ValueError("No valid grid value")
                    rec.update(value=float(v)/factor,raw=float(v),url=url,layer=layer);rec.pop("error",None)
                break
            except Exception as e:rec.update(error=str(e)[:350],url=url)
        rows.append(rec);print("SV05_SOIL_ROW",json.dumps(rec,allow_nan=False),flush=True)
    write("soil-"+prop+".json",{"source":"ISRIC SoilGrids WCS 250m prediction","coordinates":[LON,LAT],"scope":SCOPE,"master":MASTER,"rows":rows})
if sys.argv[1]=="weather":weather()
else:soil(sys.argv[1])
