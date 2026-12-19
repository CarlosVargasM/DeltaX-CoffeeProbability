"""Compare native logistic treatments on the four existing measured reference means.
These are not samples from a named full-sun SV-05 pilot. No new acquisition.
"""
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from growth_logistic import estimate
source=json.loads((ROOT/"data/sv05-authorized-scientific-inputs.json").read_text())["sources"]["ues_2020"]
result={"territory":"SV-05","status":"reference_scenario_only","source":source["url"],"source_scope":source["scope"],"model_doi":"10.3390/agriculture14101723","model_article_license":"CC BY 4.0","warning":"Reference means from Comasagua, not local observations or calibrated ages; PS2 treatments represent full sun. Null means no inverse within the study window.","results":[]}
for r in source["rows"]:
    row={"reference_farm":r["farm"],"sample_n":r["n"],"height_m":r["height_m"],"shoot_height_m":r["shoot_height_m"],"shoot_basal_diameter_cm":r["shoot_basal_diameter_cm"],"scenarios":{}}
    for mode in ("shade","full_sun"):
        row["scenarios"][mode]={"plant":estimate(height_m=r["height_m"],cultivation=mode),"shoot":estimate(height_m=r["shoot_height_m"],basal_diameter_cm=r["shoot_basal_diameter_cm"],cultivation=mode)}
    result["results"].append(row)
assert len(result["results"])==4
assert sum(r["sample_n"] for r in result["results"])==72
for r in result["results"]:
    for item in r["scenarios"]["full_sun"].values():
        assert all(s["treatment"].startswith("PS2") for s in item["scenarios"])
        assert not item["locally_validated"]
out=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"data/sv05-logistic-sun-comparison.json"
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+"\n")
