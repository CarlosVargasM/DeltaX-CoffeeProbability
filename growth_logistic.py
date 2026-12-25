"""Morales Peña et al. 2024, doi:10.3390/agriculture14101723, Eq. 3, tables 1–2.
Original published parameters; no local calibration. Weeks since field establishment.
Each result is a treatment scenario, not a validated age or confidence interval.
"""
from math import exp,log,isfinite
# Each entry: basal diameter (cm), height (m); tuples (phi1,phi2,phi3).
PARAMETERS={
"C/Lime":((5.94,67.44,54.07),(3.08,87.78,64.22)),
"EP/Lime":((6.12,65.31,52.66),(2.69,72.26,63.26)),
"GP/Lime":((5.84,62.79,44.14),(2.58,74.07,73.89)),
"PS1/Lime":((6.85,78.31,55.78),(2.65,69.42,59.39)),
"PS2/Lime":((4.26,60.19,58.38),(2.59,164.49,133.22)),
"C/F1":((6.04,55.95,42.61),(3.07,76.46,52.89)),
"EP/F1":((7.74,78.81,55.66),(2.71,64.23,48.80)),
"GP/F1":((6.99,66.79,50.62),(2.66,62.56,50.68)),
"PS1/F1":((7.57,67.79,56.58),(2.91,71.99,63.94)),
"PS2/F1":((5.91,91.55,66.75),(2.30,81.77,73.14)),
"C/F2":((6.85,76.24,66.11),(3.49,97.29,67.61)),
"EP/F2":((7.21,71.50,49.30),(2.83,70.73,57.43)),
"GP/F2":((7.24,79.72,53.50),(2.62,70.43,63.51)),
"PS1/F2":((7.59,67.65,53.96),(3.01,75.43,65.18)),
"PS2/F2":((7.07,106.11,70.62),(3.42,166.39,103.79))}
WEEKS=(24,218)
def forward(weeks,params):
    a,b,c=params
    if not isfinite(weeks) or weeks<0:raise ValueError("Weeks since establishment must be nonnegative")
    return a/(1+exp(-(weeks-b)/c))
def inverse(value,params):
    a,b,c=params
    if not isfinite(value) or not 0<value<a:return None
    t=b+c*log(value/(a-value))
    if t < -1e-9:return None
    return max(0,t)
def estimate(*,height_m=None,basal_diameter_cm=None,cultivation="unknown",pruning_status="unknown"):
    if cultivation not in ("shade","full_sun","unknown"):raise ValueError("Unknown cultivation")
    # PS1 nominal full sun was influenced by adjacent C canopy in the trial; separate from PS2.
    history_warning = None if pruning_status=="unpruned" else "Pruning/history unresolved: scenario describes size-equivalent growth, not chronological age."
    supplied={k:v for k,v in (("height_m",height_m),("basal_diameter_cm",basal_diameter_cm)) if v is not None}
    if any(not isinstance(v,(int,float)) or not isfinite(v) or v<=0 for v in supplied.values()):raise ValueError("Invalid measurement")
    rows=[]
    for key,(d,h) in PARAMETERS.items():
        group="full_sun" if key.startswith("PS2") else "partial_shade" if key.startswith("PS1") else "shade"
        if cultivation!="unknown" and group!=cultivation and not (cultivation=="shade" and group=="partial_shade"):continue
        row={"treatment":key,"cultivation":group,"height_weeks":inverse(height_m,h) if height_m is not None else None,"diameter_weeks":inverse(basal_diameter_cm,d) if basal_diameter_cm is not None else None}
        if supplied and all(row["height_weeks" if k=="height_m" else "diameter_weeks"] is not None for k in supplied):
            for k in ("height_weeks","diameter_weeks"):
                t=row[k]
                row[k+"_basis"]=None if t is None else "within_study_window" if WEEKS[0]-1e-9<=t<=WEEKS[1]+1e-9 else "extrapolated"
            rows.append(row)
    ages=[r[k] for r in rows for k in ("height_weeks","diameter_weeks") if r[k] is not None]
    return {"status":("extrapolated_scenario_uncalibrated" if any(t<WEEKS[0]-1e-9 or t>WEEKS[1]+1e-9 for t in ages) else "published_scenario_uncalibrated") if ages else "no_valid_solution","scenarios":rows,"age_min_weeks":min(ages) if ages else None,"age_max_weeks":max(ages) if ages else None,"range_type":"treatment_and_measurement_scenario_envelope_not_confidence_interval","history_warning":history_warning,"chronological_age_confirmed":False,"locally_validated":False,"reference_variety":"Esperanza L4A5","source":"10.3390/agriculture14101723","study_weeks":list(WEEKS)}
