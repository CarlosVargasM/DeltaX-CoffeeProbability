"""Read previously transformed SV-05 artifacts; no acquisition, no invented classifications."""
import argparse, collections, csv, gzip, json, math, pathlib
p=argparse.ArgumentParser()
p.add_argument("--inputs",type=pathlib.Path,required=True)
p.add_argument("--output",type=pathlib.Path,required=True)
a=p.parse_args()
monthly=[]
all_cells=set()
all_veg=set()
all_scl=set()
geometry=set()
for report_path in sorted(a.inputs.rglob("feature-report.json")):
    report=json.loads(report_path.read_text())
    assert report["territory"]=="SV-05"
    geometry.update(report["geometry_hashes"])
    cells=set(); vegetated=set(); classified=set()
    class_counts=collections.Counter()
    observations=0
    with gzip.open(report_path.parent/"spectral-features.csv.gz","rt",newline="") as f:
        for r in csv.DictReader(f):
            key=(r["crs"],int(r["x_center_m"]),int(r["y_center_m"]))
            cells.add(key)
            observations+=1
            scl=r["SCL"]
            if scl:
                code=float(scl)
                if math.isfinite(code) and code.is_integer():
                    class_counts[int(code)]+=1
                    classified.add(key)
                    if code==4:vegetated.add(key)
    assert observations==report["features"]
    assert class_counts[4]==report["clear_vegetation_pixels"]
    all_cells.update(cells);all_veg.update(vegetated);all_scl.update(classified)
    monthly.append({"period":report["period"],"spectral_observations":observations,"decoded_values":report["decoded_values"],"distinct_nominal_10m_cells":len(cells),"distinct_cells_with_scl":len(classified),"distinct_cells_ever_scl4":len(vegetated),"scl4_observations":class_counts[4],"scl_observation_counts":dict(class_counts),"scl4_share_of_scl_observations":class_counts[4]/sum(class_counts.values()) if class_counts else None})
assert len(monthly)==4 and len(geometry)==1
assert {m["period"] for m in monthly}=={"2026-09","2026-10","2026-11","2026-12"}
def unavailable(reason):return {"value":None,"status":"unavailable_from_current_inputs","reason":reason}
result={"territory":"SV-05","name":"San Carlos Dos","cultivation":"shade","reported_cooperative_area_ha":490,"archive_run":49127238029,"transformation_run":50075346761,"archive_geometry_reference":next(iter(geometry)),"monthly":monthly,
"totals":{"spectral_observations":sum(m["spectral_observations"] for m in monthly),"decoded_values":sum(m["decoded_values"] for m in monthly),"distinct_nominal_10m_cells":len(all_cells),"distinct_cells_with_scl":len(all_scl),"distinct_cells_ever_scl4":len(all_veg),"scl4_observations":sum(m["scl4_observations"] for m in monthly)},
"interpretation":"Distinct CRS/grid cells are nominal observation support, not exact area, not a plantation inventory. Cross-CRS overlap has not been dissolved. SCL4 identifies vegetation, not coffee or tree species. Observations repeat cells over time.",
"requested_results":{"coffee_cultivated_ha":unavailable("No compatible coffee-specific classification from current four-month DN feature tables"),"coffee_plant_count":unavailable("No coffee-specific classified area and documented density or individual detections"),"tree_count":unavailable("No individual non-coffee tree detections in current features"),"tree_species":unavailable("No individual-linked species evidence"),"coffee_height_m":unavailable("No plant-specific height measurements"),"coffee_age_years":unavailable("No plant-specific height or basal diameter for the logistic model"),"coffee_species_variety":unavailable("No identified photographic or other individual evidence"),"CAF2021_territorial_result":unavailable("Current spectral tables do not supply daily meteorology, soil and management inputs"),"DynACof_territorial_result":unavailable("Current spectral tables do not supply site, meteorology, soil, coffee and shade-tree inputs"),"Embrapa_territorial_result":unavailable("Original fitted temporal HLS feature schema is incompatible with current four-month unharmonized Sentinel-2 DN tables")}}
a.output.parent.mkdir(parents=True,exist_ok=True)
a.output.write_text(json.dumps(result,indent=2,allow_nan=False))
print("SV05_RESULTS",json.dumps(result,allow_nan=False))
