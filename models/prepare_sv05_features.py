"""Prepare spatially aligned SV-05 features from read-only MRV SQL. No new acquisition."""
import argparse, collections, csv, gzip, hashlib, json, math, pathlib, sqlite3
import numpy as np

BANDS=("B02","B03","B04","B08","B05","B06","B07","B8A","B11","B12","SCL","CLDPRB")
BASE=set(BANDS[:4])
# Native nominal UTM support: retain distinct original spatial resolutions.
def read_rows(db):
    return db.execute("""SELECT o.*,t.geometry_hash,t.selection_json
      FROM satellite_observations o JOIN satellite_observation_territories t ON o.id=t.observation_id
      WHERE t.territory_id='SV-05' AND o.indicator IN (%s)"""%(",".join("?"*len(BANDS))),BANDS)

def decode(r):
    payload=r["payload_blob"]
    if payload is None or hashlib.sha256(payload).hexdigest()!=r["payload_sha256"]:
        raise ValueError("Invalid original payload")
    v=np.frombuffer(payload,dtype=np.dtype(r["native_dtype"])).reshape(-1)
    selection=json.loads(r["source_selection_json"])
    i=np.asarray(selection["linear_indices"],dtype=np.int64)
    pos=np.asarray(json.loads(r["selection_json"]),dtype=np.int64)
    if pos.ndim!=1 or i.ndim!=1 or len(i)!=len(v) or np.any(pos<0) or np.any(pos>=len(v)):
        raise ValueError("Invalid territory pixel indices")
    info=json.loads(r["encoding_json"])
    h,w=map(int,info["grid"])
    if np.any(i<0) or np.any(i>=h*w):raise ValueError("Invalid native grid indices")
    tr=info["transform"]; a,b,c,d,e,f=map(float,tr[:6])
    if b!=0 or d!=0 or a<=0 or e>=0 or abs(a)!=abs(e) or a not in (10,20):
        raise ValueError("Unsupported grid transform")
    # Only use shared 10/20 m integer UTM cell lattice when actually aligned.
    if abs(c/a-round(c/a))>1e-7 or abs(f/a-round(f/a))>1e-7:
        raise ValueError("Grid not aligned to declared nominal support")
    if info.get("dataMask_packed_hex") is None:
        raise ValueError("Missing explicit provider coverage mask")
    mask=np.unpackbits(np.frombuffer(bytes.fromhex(info["dataMask_packed_hex"]),dtype=np.uint8),bitorder="little")
    if info.get("dataMask_length")!=len(v) or len(mask)<len(v):
        raise ValueError("Coverage mask length mismatch")
    rr,cc=np.divmod(i[pos],w)
    x=np.floor((c+a*(cc+.5))/a).astype(np.int64)
    y=np.floor((f+e*(rr+.5))/a).astype(np.int64)
    valid=(mask[pos]==1)&np.isfinite(v[pos])
    return info,r["unit"],int(a),x[valid],y[valid],v[pos][valid],int(len(pos)-valid.sum())

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--sql",type=pathlib.Path,required=True)
    p.add_argument("--period",required=True)
    p.add_argument("--out",type=pathlib.Path,required=True)
    args=p.parse_args();out=args.out;out.mkdir(parents=True,exist_ok=True)
    report={"territory":"SV-05","period":args.period,"archive_run":49127238029,"geometry_hashes":[],"records":0,"territory_masked_or_missing":0,"decoded_values":0,"decoded_by_band":{},"rejected_records":{},"features":0,"complete_10m_pixels":0,"clear_vegetation_pixels":0,"calibrated_reflectance_indices":0,"conflicting_cells":0}
    obs={}; geoms=set(); rejected=collections.Counter(); decoded=collections.Counter()
    with sqlite3.connect(args.sql.resolve().as_uri()+"?mode=ro",uri=True) as db:
        db.row_factory=sqlite3.Row
        for r in read_rows(db):
            report["records"]+=1; geoms.add(r["geometry_hash"])
            code=r["indicator"]
            try:info,unit,res,x,y,val,missing=decode(r)
            except (ValueError,KeyError,TypeError) as exc:
                rejected[code+": "+str(exc)]+=1;continue
            report["territory_masked_or_missing"]+=missing
            report["decoded_values"]+=len(val); decoded[code]+=len(val)
            crs=info["crs"]
            # Acquisition ID prevents mixing L1C/L2A or different acquisition times.
            k=(r["acquisition_id"],r["observed_at"],crs)
            band=obs.setdefault(k,{}).setdefault(code,{"res":res,"unit":unit,"values":{},"conflicts":set()})
            if band["res"]!=res or band["unit"]!=unit:raise ValueError("Unexpected resolution/units within acquisition")
            cells=band["values"]; conflicts=band["conflicts"]
            for ix,iy,v in zip(x.tolist(),y.tolist(),val.tolist()):
                point=(ix,iy)
                if point in conflicts:continue
                if point in cells and cells[point]!=v:
                    conflicts.add(point);cells.pop(point);report["conflicting_cells"]+=1
                else:cells[point]=v
    report["geometry_hashes"]=sorted(geoms)
    if len(geoms)!=1:raise ValueError("Different geometry revisions cannot be merged")
    report["decoded_by_band"]=dict(decoded);report["rejected_records"]=dict(rejected)
    assert report["decoded_values"]>0,"No verified observations decoded"
    fields=["acquisition_id","observed_at","crs","x_center_m","y_center_m"]+list(BANDS)+["scl_clear_vegetation","NDVI","NDWI_green_nir","NBR"]
    with gzip.open(out/"spectral-features.csv.gz","wt",newline="") as f:
        writer=csv.writer(f);writer.writerow(fields)
        provenance=[]
        for (aid,when,crs),bands in sorted(obs.items()):
            if not BASE.issubset(bands):continue
            assert all(bands[b]["res"]==10 for b in BASE)
            keys=set.intersection(*(set(bands[b]["values"]) for b in BASE))
            if not keys:continue
            provenance.append({"acquisition_id":aid,"observed_at":when,"crs":crs,"bands":{b:{"resolution_m":v["res"],"unit":v["unit"]} for b,v in bands.items()}})
            def value(b,ix,iy):
                if b not in bands:return None
                item=bands[b];res=item["res"]
                return item["values"].get(((ix*10+5)//res,(iy*10+5)//res))
            def nd(a,b):
                if a is None or b is None or a+b==0:return None
                return (a-b)/(a+b)
            for ix,iy in sorted(keys):
                v={b:value(b,ix,iy) for b in BANDS}
                veg=v["SCL"]==4 if v["SCL"] is not None else None
                report["complete_10m_pixels"]+=1
                if veg:report["clear_vegetation_pixels"]+=1
                # Native DN, especially unharmonized Sentinel-2 with offsets, is not reflectance.
                # Calculate indices only if source explicitly reports reflectance and SCL identifies vegetation.
                def index(b1,b2):
                    if not veg or not all(b in bands and bands[b]["unit"].lower() in ("reflectance","surface reflectance") for b in (b1,b2)):return None
                    return nd(v[b1],v[b2])
                inds=[index("B08","B04"),index("B03","B08"),index("B08","B12")]
                report["calibrated_reflectance_indices"]+=sum(x is not None for x in inds)
                writer.writerow([aid,when,crs,ix*10+5,iy*10+5]+[v[b] for b in BANDS]+[veg]+inds)
                report["features"]+=1
    (out/"provenance.json").write_text(json.dumps(provenance,indent=2))
    report["model_input_status"]={"Embrapa":"aligned Sentinel-2 spectral observations; not original HLS 2023 full-year feature vector; do not classify until harmonized compatible features and native model are available","logistic":"requires plant-specific height or basal diameter; spectral values cannot supply these directly","CAF2021":"requires daily meteorology, soil, management and original site parameters","DynACof":"requires daily meteorology, soil, coffee and shade-tree parameters"}
    (out/"feature-report.json").write_text(json.dumps(report,indent=2))
    print("FEATURE_REPORT",json.dumps(report))
    if not report["features"]:raise SystemExit("No coincident complete base-band features")
if __name__=="__main__":main()
