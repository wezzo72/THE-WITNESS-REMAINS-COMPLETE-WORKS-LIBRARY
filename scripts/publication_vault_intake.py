#!/usr/bin/env python3
"""Batch-based source intake for THE WITNESS REMAINS publication vault.

Stages at most 20 source documents per run. Original repositories are never
modified. The checkpoint advances only after the batch has been written.
This is a discovery/staging process, not a publication-readiness verdict.
"""
import csv, hashlib, json, pathlib, subprocess
from datetime import datetime, timezone

ROOT=pathlib.Path.cwd()
VAULT=ROOT/"PUBLICATION_VAULT"
OUT=VAULT/"00_MASTER_CATALOGUE"
OUT.mkdir(parents=True,exist_ok=True)
STAGE=VAULT/"14_NEW_WORK_INTAKE"/"source_files"
STAGE.mkdir(parents=True,exist_ok=True)
CHECK=OUT/"intake_checkpoint.json"
LIMIT=20
SOURCES=[
 "wezzo72/Barrandodger","wezzo72/THE-WITNESS-REMAINS-COMPLETE-WORKS-LIBRARY",
 "wezzo72/witness-remains-books","wezzo72/barrandodger-rebuild",
 "wezzo72/witness-remains-kronos","wezzo72/the-witness-remains-ministry",
 "wezzo72/pdf-archive","wezzo72/barran-dodger-archive",
 "wezzo72/barran-dodger-ministry","wezzo72/Backup",
 "wezzo72/golden-witness-publishing-house","wezzo72/Myaidrive",
 "wezzo72/urgent-barran-dodger-appeal","wezzo72/OS-Barran-Dodger-Bitcoin-Archive-2026",
 "wezzo72/-church-of-barran-dodger","drbarrandodger/Barrandodger",
 "drbarrandodger/barran-dodger-archive","drbarrandodger/New-github-barran-dodger-website-",
 "wezzo72/New","drbarrandodger/Bazdod-"
]
EXTS={".pdf",".md",".txt",".html",".htm",".docx",".rtf",".epub",".odt"}
def run(cmd,cwd=None):
 return subprocess.run(cmd,cwd=cwd,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
checkpoint=json.loads(CHECK.read_text()) if CHECK.exists() else {"offset":0}
offset=int(checkpoint.get("offset",0))
candidates=[]
errors=[]
for full in SOURCES:
 owner,name=full.split("/",1)
 dest=pathlib.Path("/tmp/source-repos")/owner/name
 dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists():
  p=run(["git","clone","--depth","1",f"https://github.com/{full}.git",str(dest)])
  if p.returncode:
   errors.append({"repository":full,"status":"CLONE FAILED","detail":p.stderr[-700:]})
   continue
 for p in sorted(dest.rglob("*")):
  if not p.is_file() or p.suffix.lower() not in EXTS: continue
  rel=p.relative_to(dest)
  if ".git" in rel.parts or "PUBLICATION_VAULT/14_NEW_WORK_INTAKE/source_files" in str(rel): continue
  candidates.append((full,p,rel))
candidates.sort(key=lambda x:(x[0],str(x[2])))
batch=candidates[offset:offset+LIMIT]
records=[]
for full,p,rel in batch:
 try:
  raw=p.read_bytes()
  rec={"repository":full,"path":str(rel),"format":p.suffix.lower(),"bytes":len(raw)}
  if raw.startswith(b"version https://git-lfs.github.com/spec/v1"):
   rec["status"]="GIT LFS POINTER — CONTENT NOT RETRIEVED"
   records.append(rec); continue
  rec["sha256"]=hashlib.sha256(raw).hexdigest()
  if p.suffix.lower()==".pdf":
   q=run(["pdftotext","-layout",str(p),"-"])
   rec["text_extractable"]=bool(q.stdout.strip())
   rec["inspection_status"]="TEXT EXTRACTED — CONTENT REVIEW STILL REQUIRED" if q.returncode==0 and q.stdout.strip() else "PAGE-IMAGE REVIEW REQUIRED"
  else:
   rec["inspection_status"]="SOURCE COPIED — CONTENT REVIEW STILL REQUIRED"
  rec["status"]="STAGED SOURCE COPY"
  target=STAGE/full/rel
  target.parent.mkdir(parents=True,exist_ok=True)
  if not target.exists(): target.write_bytes(raw)
  records.append(rec)
 except Exception as e:
  records.append({"repository":full,"path":str(rel),"status":"READ ERROR","detail":str(e)})
new_offset=offset+len(batch)
done=new_offset>=len(candidates)
CHECK.write_text(json.dumps({"offset":0 if done else new_offset,"last_completed_offset":new_offset,
 "candidate_count_last_scan":len(candidates),"batch_size":len(batch),"cycle_complete":done,
 "updated_utc":datetime.now(timezone.utc).isoformat()},indent=2))
(OUT/"latest_intake_batch.json").write_text(json.dumps({
 "generated_utc":datetime.now(timezone.utc).isoformat(),"batch_offset":offset,
 "batch_limit":LIMIT,"candidate_count_this_scan":len(candidates),
 "cycle_complete":done,"records":records,"repository_errors":errors,
 "note":"A staged copy or extracted text is not proof of full content inspection or publication readiness."
},indent=2,ensure_ascii=False))
print(f"Processed {len(batch)} of {len(candidates)} candidate files; next offset {new_offset}; cycle_complete={done}")
