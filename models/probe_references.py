"""Read-only reference catalogue, no site data acquisition."""
import json,urllib.request
from pathlib import Path
urls={"caf2021":"https://zenodo.org/api/records/5862195","embrapa":"https://api.datacite.org/dois/10.48432/4HRRJQ","dynacof":"https://api.github.com/repos/VEZY/DynACof"}
out={}
for k,url in urls.items():
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"DeltaX-model-review"}),timeout=45) as r:d=json.load(r)
        if k=="caf2021":out[k]={"status":"catalogue_ok","title":d["metadata"]["title"],"license":d["metadata"].get("license"),"files":[{n:f.get(n) for n in ("key","size","checksum","links")} for f in d["files"]]}
        elif k=="dynacof":out[k]={"status":"catalogue_ok","default_branch":d.get("default_branch"),"license":d.get("license"),"url":d.get("html_url")}
        else:
            a=d["data"]["attributes"];out[k]={"status":"catalogue_ok","titles":a.get("titles"),"url":a.get("url"),"rights":a.get("rightsList")}
    except Exception as e:out[k]={"status":"error","error":str(e)}
Path("growth-reference-inventory.json").write_text(json.dumps(out,indent=2))
print("MODEL_REFERENCES",json.dumps(out))
