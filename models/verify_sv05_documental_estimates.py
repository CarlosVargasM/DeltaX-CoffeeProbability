"""Verify the documented and conditional values displayed for San Carlos Dos.
No external acquisition. Does not create verified local counts.
"""
import json,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
e=json.loads((root/"data/sv05-documental-estimates.json").read_text())
refs=json.loads((root/"data/sv05-logistic-sun-comparison.json").read_text())["results"]
assert e["territory"]=="SV-05"
s,r=e["sources"],e["results"]
area=s["cesppo"]["production_ha"]
assert r["coffee_production_area_ha"]["value"]==area
assert r["coffee_plants"]["value"]==area*s["ico"]["density_coffee_plants_per_ha"]
assert r["trees_dbh_ge_10_cm"]["value"]==area*s["inb"]["tree_density_per_ha"]
assert r["trees_dbh_ge_10_cm"]["minimum_dbh_cm"]==10
assert r["coffee_plants"]["local_count"] is None and r["trees_dbh_ge_10_cm"]["local_count"] is None
assert r["coffee_production_area_ha"]["observed_satellite_ha"] is None
assert r["coffee_height_reference_m"]["range"]==[min(x["height_m"] for x in refs),max(x["height_m"] for x in refs)]
expected=[min(x["scenarios"]["shade"]["plant"]["age_min_weeks"] for x in refs)/52.1775,max(x["scenarios"]["shade"]["plant"]["age_max_weeks"] for x in refs)/52.1775]
assert all(math.isclose(x,y) for x,y in zip(expected,r["coffee_size_equivalent_age_reference_years"]["range"]))
assert r["coffee_varieties"]["values"]==s["cesppo"]["varieties"]
assert r["coffee_height_reference_m"]["local_height"] is None
assert r["coffee_size_equivalent_age_reference_years"]["local_age"] is None
print("SV05 documentary estimates verified: area basis, coffee and tree extrapolations, reference height/age, varieties; actual local measurements remain null")
