"""Acquire exact published CAF2021 source and inventory/compile it. No site data."""
import hashlib,json,subprocess,urllib.request,zipfile
from pathlib import Path
out=Path("caf2021-reference");out.mkdir(exist_ok=True)
url="https://zenodo.org/api/records/5862195/files/MarcelVanOijen/CAF2021-v1.1.zip/content"
with urllib.request.urlopen(url,timeout=90) as r: raw=r.read()
assert hashlib.md5(raw).hexdigest()=="38e84463cbab549308e1f4ac64888c68"
(out/"source.zip").write_bytes(raw)
root=out/"native";root.mkdir(exist_ok=True)
with zipfile.ZipFile(out/"source.zip") as z:
    for f in z.infolist():
        p=(root/f.filename).resolve()
        if not p.is_relative_to(root.resolve()):raise ValueError("Invalid archive path")
    z.extractall(root)
files=[p for p in root.rglob("*") if p.is_file()]
report={"version":"1.1","sha256":hashlib.sha256(raw).hexdigest(),"files":[str(p.relative_to(root)) for p in files],"guides":{}}
for p in files:
    if p.name.lower().startswith(("readme","license","makefile")) or p.suffix.lower()==".r":
        report["guides"][str(p.relative_to(root))]=p.read_text(errors="replace")[:30000]
print("CAF_SOURCE_INVENTORY",json.dumps(report),flush=True)
(out/"inventory.json").write_text(json.dumps(report,indent=2))
