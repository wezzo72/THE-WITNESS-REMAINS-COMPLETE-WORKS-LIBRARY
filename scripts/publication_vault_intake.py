#!/usr/bin/env python3
"""Resumable, priority-ordered import of every Gospel and prophetic candidate.

Each run copies up to 20 original files from their source repositories into the
Publication Vault's permanent category folders. It preserves the original bytes,
records SHA-256, and never modifies source repositories. LFS pointers are logged
as retrieval failures rather than presented as imported manuscripts.
"""
import csv, hashlib, json, pathlib, re, subprocess
from datetime import datetime, timezone

ROOT=pathlib.Path.cwd()
VAULT=ROOT/"PUBLICATION_VAULT"
CATALOGUE=VAULT/"00_MASTER_CATALOGUE"
REGISTER=CATALOGUE/"priority_candidate_register.csv"
CHECK=CATALOGUE/"gospel_prophecy_import_checkpoint.json"
LOG=CATALOGUE/"gospel_prophecy_import_log.json"
LIMIT=20
CATEGORY_DIRS={
 "01_GOSPELS_AND_FOUNDATIONAL_WRITINGS":"01_GOSPELS_AND_FOUNDATIONAL_WRITINGS",
 "02_PROPHETIC_NARRATIVES_AND_SCROLLS":"02_PROPHECIES_AND_PROPHETIC_NARRATIVES",
}
def run(cmd):
 return subprocess.run(cmd,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
def slug(title, mid):
 name=pathlib.Path(title).stem
 name=re.sub(r"[^A-Za-z0-9._-]+","-",name).strip("-")
 name=re.sub(r"-+","-",name)[:90]
 return name or mid
def utc():
 return datetime.now(timezone.utc).isoformat()

with REGISTER.open(encoding="utf-8-sig",newline="") as f:
 rows=list(csv.DictReader(f))
candidates=[r for r in rows if r.get("category") in CATEGORY_DIRS]
candidates.sort(key=lambda r:(0 if r["category"].startswith("01_") else 1,r.get("manuscript_id","")))
state=json.loads(CHECK.read_text()) if CHECK.exists() else {"offset":0}
offset=int(state.get("offset",0))
batch=candidates[offset:offset+LIMIT]
repos={}
records=[]
for row in batch:
 full=row["source_repository"]
 if full not in repos:
  owner,name=full.split("/",1)
  dest=pathlib.Path("/tmp/publication-sources")/owner/name
  dest.parent.mkdir(parents=True,exist_ok=True)
  p=run(["git","clone","--depth","1",f"https://github.com/{full}.git",str(dest)])
  if p.returncode:
   repos[full]={"error":p.stderr[-1000:]}
  else:
   repos[full]={"path":dest}
 source=repos[full]
 mid=row["manuscript_id"]
 rel=pathlib.PurePosixPath(row["source_path"])
 target_dir=VAULT/CATEGORY_DIRS[row["category"]]
 target=target_dir/(mid+"--"+slug(row["title"],mid)+rel.suffix.lower())
 rec={"manuscript_id":mid,"title":row["title"],"source_repository":full,
      "source_path":row["source_path"],"destination":str(target.relative_to(ROOT)),
      "format":row["format"],"source_url":row["source_url"]}
 if "error" in source:
  rec["status"]="SOURCE_REPOSITORY_CLONE_FAILED";rec["detail"]=source["error"]
 elif not (source["path"]/pathlib.Path(row["source_path"])).is_file():
  rec["status"]="SOURCE_FILE_NOT_FOUND"
 else:
  src=source["path"]/pathlib.Path(row["source_path"])
  raw=src.read_bytes()
  rec["bytes"]=len(raw)
  if raw.startswith(b"version https://git-lfs.github.com/spec/v1"):
   rec["status"]="GIT_LFS_POINTER_ONLY — ORIGINAL BYTES NOT RETRIEVED"
  else:
   rec["sha256"]=hashlib.sha256(raw).hexdigest()
   target_dir.mkdir(parents=True,exist_ok=True)
   if target.exists():
    existing=target.read_bytes()
    if hashlib.sha256(existing).hexdigest()!=rec["sha256"]:
     rec["status"]="DESTINATION_CONFLICT — NOT OVERWRITTEN"
    else: rec["status"]="ALREADY_IMPORTED_AND_HASH_VERIFIED"
   else:
    target.write_bytes(raw)
    rec["status"]="IMPORTED — SOURCE AND DESTINATION SHA256 RECORDED"
 records.append(rec)

new_offset=offset+len(batch)
complete=new_offset>=len(candidates)
CHECK.write_text(json.dumps({"offset":0 if complete else new_offset,
 "last_completed_offset":new_offset,"total_candidates":len(candidates),
 "batch_size":LIMIT,"cycle_complete":complete,"updated_utc":utc()},indent=2))
previous=json.loads(LOG.read_text()) if LOG.exists() else {"batches":[]}
previous.setdefault("batches",[]).append({"timestamp_utc":utc(),"offset":offset,
 "processed":len(batch),"total_candidates":len(candidates),"records":records})
LOG.write_text(json.dumps(previous,ensure_ascii=False,indent=2))
print(f"Processed {len(batch)} Gospel/prophetic candidates; {new_offset}/{len(candidates)}; complete={complete}")
