"""Apply CoffeeProbability to SV-05 archive; do not acquire data or invent missing inputs."""
import argparse, collections, hashlib, json, pathlib, sqlite3, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from growth_logistic import estimate
from coffee_engine import estimate_plants

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--sql",required=True,type=pathlib.Path)
    p.add_argument("--period",required=True)
    p.add_argument("--output",required=True,type=pathlib.Path)
    a=p.parse_args()
    master=pathlib.Path(__file__).resolve().parents[1]/"data/territorial-inputs.json"
    scope=next(r for r in json.loads(master.read_text())["records"] if r["id"]=="SV-05")
    assert scope["scope"]=="full_cooperative" and not scope.get("pilot_ha")
    groups={}
    matches=collections.Counter()
    geom=set()
    ages=[]
    with sqlite3.connect(a.sql.resolve().as_uri()+"?mode=ro",uri=True) as db:
        db.row_factory=sqlite3.Row
        for r in db.execute("""SELECT o.*,t.geometry_hash,t.selection_json,t.intersection_method
        FROM satellite_observations o JOIN satellite_observation_territories t ON o.id=t.observation_id
        WHERE t.territory_id='SV-05'"""):
            payload=r["payload_blob"]
            if payload is not None and hashlib.sha256(payload).hexdigest()!=r["payload_sha256"]:
                raise ValueError("Original payload hash mismatch")
            geom.add(r["geometry_hash"])
            key=(r["source_id"],r["indicator"],r["unit"],r["native_dtype"],r["resolution_m"])
            v=groups.setdefault(key,{"records":0,"elements":0,"first":r["observed_at"],"last":r["observed_at"],"payload_verified":0})
            v["records"]+=1; v["elements"]+=r["element_count"] or 0
            v["first"]=min(v["first"],r["observed_at"]);v["last"]=max(v["last"],r["observed_at"])
            v["payload_verified"]+=int(payload is not None)
            if r["indicator"] in ("coffee_height_m","coffee_basal_diameter_cm","coffee_classified_ha","coffee_density_per_ha"):
                matches[r["indicator"]]+=1
                # Only explicitly plant-specific scalar dimensions with declared units can enter the logistic model.
                if r["value"] is not None and r["storage_kind"] in ("scalar","legacy"):
                    if r["indicator"]=="coffee_height_m" and r["unit"]=="m":
                        result=estimate(height_m=r["value"],cultivation="shade")
                    elif r["indicator"]=="coffee_basal_diameter_cm" and r["unit"]=="cm":
                        result=estimate(basal_diameter_cm=r["value"],cultivation="shade")
                    else: continue
                    ages.append({"observation_id":r["id"],"observed_at":r["observed_at"],"result":result})
    assert groups,"No observations in SV-05 archive"
    assert len(geom)==1,"Multiple geometry revisions; segregate before combining"
    result={"territory":"SV-05","scope":"full_cooperative_archive_selection","reported_cooperative_area_ha":scope["reported_area_ha"],"period":a.period,"archive_geometry_hash":next(iter(geom)),"source_archive_run":49127238029,
    "observations":[dict(zip(("source","indicator","unit","dtype","resolution_m"),k),**v) for k,v in sorted(groups.items(),key=lambda x:str(x[0]))],
    "plant_specific_indicators":dict(matches),"logistic_scenarios":ages,
    "models":{"logistic":{"status":"applied_to_explicit_measurements" if ages else "missing_plant_height_or_basal_diameter"},"CAF2021":{"status":"requires_daily_meteorology_soil_management_and_site_parameters"},"DynACof":{"status":"requires_site_meteorology_soil_coffee_and_tree_inputs"},"Embrapa":{"status":"requires_compatible_HLS_feature_space_and_native_model"}},
    "coffee_classified_ha":None,"estimated_count":None,"tree_count":None,
    "note":"Archive selection is not evidence of full cultivated coverage. No canopy height treated as coffee height; no historical pilot or synthetic site values used."}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2,allow_nan=False))
    print(json.dumps({"period":a.period,"geometry_hash":next(iter(geom)),"records":sum(x["records"] for x in groups.values()),"elements":sum(x["elements"] for x in groups.values()),"plant_specific_indicators":dict(matches),"logistic_scenarios":len(ages),"model_status":result["models"]}))
if __name__=="__main__":main()
