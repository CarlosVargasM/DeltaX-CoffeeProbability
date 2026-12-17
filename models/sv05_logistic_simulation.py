"""SV-05 scenario simulation from authorized measured reference dimensions, not invented observations."""
import json, pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from growth_logistic import estimate
ROOT=pathlib.Path(__file__).resolve().parents[1]
data=json.loads((ROOT/"data/sv05-authorized-scientific-inputs.json").read_text())
source=data["sources"]["ues_2020"]
rows=[]
for r in source["rows"]:
    full=estimate(height_m=r["height_m"],cultivation="shade")
    shoot=estimate(height_m=r["shoot_height_m"],basal_diameter_cm=r["shoot_basal_diameter_cm"],cultivation="shade")
    def years(result):
        return [result[k]/52.1775 if result[k] is not None else None for k in ("age_min_weeks","age_max_weeks")]
    rows.append({"target":"SV-05","scenario_reference_farm":r["farm"],"reference_sample_n":r["n"],"input_height_m":r["height_m"],"input_shoot_height_m":r["shoot_height_m"],"input_shoot_basal_diameter_cm":r["shoot_basal_diameter_cm"],"plant_size_equivalent_age_years":years(full),"shoot_size_equivalent_age_years":years(shoot),"plant_model_output":full,"shoot_model_output":shoot})
assert len(rows)==4 and sum(r["reference_sample_n"] for r in rows)==72
result={"schema_version":1,"territory":"SV-05","name":"San Carlos Dos","status":"simulated_from_authorized_real_reference_measurements","model":"logistic_cr_2024","model_doi":"10.3390/agriculture14101723","source":source["url"],"source_location":source["scope"],"source_table":2,"source_page":12,"cultivation":"shade","transfer_method":"Four actual published farm-average dimension scenarios applied independently to SV-05. No assumption of frequency or uniform assignment to parcels.","scenarios":rows,"simulated_height_range_m":[min(r["input_height_m"] for r in rows),max(r["input_height_m"] for r in rows)],"simulated_size_equivalent_age_range_years":[min(r["plant_size_equivalent_age_years"][0] for r in rows),max(r["plant_size_equivalent_age_years"][1] for r in rows)],"local_observed_height":None,"local_chronological_age":None,"local_plant_count":None,"warning":"Reference scenarios, not a measured or predicted spatial age distribution. No field validation prerequisite; no claim of actual chronological age or plant density. Shoots are regrowth and not whole-plant basal diameters."}
out=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "evidence/sv05-logistic-simulation.json")
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False))
print("SV05_LOGISTIC_SIMULATION",json.dumps(result,ensure_ascii=False,allow_nan=False))
