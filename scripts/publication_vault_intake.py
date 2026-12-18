#!/usr/bin/env python3
"""Conservative intake scanner for THE WITNESS REMAINS publication vault.

This workflow stages source documents and existing PDFs. It does not label
publication readiness automatically and does not alter source repositories.
"""
import csv, hashlib, json, os, pathlib, subprocess, sys
from datetime import datetime, timezone

ROOT=pathlib.Path.cwd()
VAULT=ROOT/"PUBLICATION_VAULT"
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
OUT=VAULT/"00_MASTER_CATALOGUE"
OUT.mkdir(parents=True,exist_ok=True)
STAGE=VAULT/"14_NEW_WORK_INTAKE"/"source_files"
STAGE.mkdir(parents=True,exist_ok=True)
records=[]
def run(cmd, cwd=None):
    return subprocess.run(cmd,cwd=cwd,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
for full in SOURCES:
    owner,name=full.split("/",1)
    dest=pathlib.Path("/tmp/source-repos")/owner/name
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():
        p=run(["git","clone","--depth","1",f"https://github.com/{full}.git",str(dest)])
        if p.returncode:
            records.append({"repository":full,"status":"CLONE FAILED","detail":p.stderr[-1000:]})
            continue
    for p in dest.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in EXTS: continue
        rel=p.relative_to(dest)
        if ".git" in rel.parts or "PUBLICATION_VAULT" in rel.parts: continue
        try:
            raw=p.read_bytes()
            if raw.startswith(b"version https://git-lfs.github.com/spec/v1"):
                records.append({"repository":full,"path":str(rel),"status":"GIT LFS POINTER — CONTENT NOT RETRIEVED"})
                continue
            digest=hashlib.sha256(raw).hexdigest()
            rec={"repository":full,"path":str(rel),"format":p.suffix.lower(),"bytes":len(raw),"sha256":digest,"status":"SOURCE DISCOVERED"}
            if p.suffix.lower()==".pdf":
                q=run(["pdftotext","-layout",str(p),"-"])
                rec["text_extractable"]=bool(q.stdout.strip())
                rec["inspection_status"]="TEXT EXTRACTED" if q.returncode==0 and q.stdout.strip() else "PAGE-IMAGE REVIEW REQUIRED"
            else:
                rec["inspection_status"]="CONTENT AVAILABLE FOR REVIEW"
            records.append(rec)
            # Preserve source files in a source-addressed directory; avoid collisions.
            target=STAGE/owner/name/rel
            target.parent.mkdir(parents=True,exist_ok=True)
            if not target.exists(): target.write_bytes(raw)
        except Exception as e:
            records.append({"repository":full,"path":str(rel),"status":"READ ERROR","detail":str(e)})
(OUT/"live_intake_inventory.json").write_text(json.dumps({
 "generated_utc":datetime.now(timezone.utc).isoformat(),
 "scope":"Configured public GitHub repositories; latest default-branch snapshot",
 "important":"Discovery and staging are not a publication-readiness decision. Human/content review remains required.",
 "records":records
},indent=2,ensure_ascii=False))
with (OUT/"live_intake_inventory.csv").open("w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=sorted({k for r in records for k in r}))
    w.writeheader(); w.writerows(records)
print(f"Intake complete: {len(records)} file/status records")
