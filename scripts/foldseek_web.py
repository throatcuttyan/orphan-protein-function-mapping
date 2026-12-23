#!/usr/bin/env python3
"""Structural search via the Foldseek web server API (search.foldseek.com) —
free public route. Submits each candidate's AlphaFold PDB against afdb50 + pdb
(mode 3diaa), polls the ticket, saves the raw result JSON."""
import requests, time, os, json, sys
S=requests.Session()
BASE="https://search.foldseek.com"
def submit(pdb_path):
    with open(pdb_path,'rb') as fh:
        files={'q':(os.path.basename(pdb_path), fh)}
        data=[('database[]','afdb50'),('database[]','pdb'),('mode','3diaa')]
        r=S.post(f"{BASE}/api/ticket", files=files, data=data, timeout=120)
    r.raise_for_status()
    return r.json()["id"]
def wait(tid, max_s=900):
    t0=time.time()
    while time.time()-t0<max_s:
        r=S.get(f"{BASE}/api/ticket/{tid}", timeout=60); st=r.json().get("status")
        if st=="COMPLETE": return True
        if st in ("ERROR","INVALID"): return False
        time.sleep(15)
    return False
def result(tid):
    r=S.get(f"{BASE}/api/result/{tid}/0", timeout=120); return r.json()
os.makedirs("data/foldseek", exist_ok=True)
targets=[l.strip() for l in open("data/foldseek_targets.txt") if l.strip()]
for acc in targets:
    outp=f"data/foldseek/{acc}.json"
    if os.path.exists(outp): print(acc,"cached"); continue
    # get pdbUrl from AFDB API
    d=requests.get(f"https://alphafold.ebi.ac.uk/api/prediction/{acc}", timeout=60).json()
    pdb_url=d[0]["pdbUrl"]
    pdb=f"/tmp/{acc}.pdb"
    open(pdb,'wb').write(requests.get(pdb_url, timeout=120).content)
    try:
        tid=submit(pdb); print(acc,"ticket",tid, flush=True)
        ok=wait(tid); print(acc,"complete" if ok else "FAILED/TIMEOUT", flush=True)
        if ok:
            res=result(tid)
            json.dump(res, open(outp,"w"))
            for db in res.get("results",[]):
                alns=db.get("alignments") or []
                top=alns[0] if alns else None
                print("  ", db.get("db"), "hits:", len(alns), "top:", (top.get("target"), round(top.get("prob",0),3), top.get("eval")) if top else None, flush=True)
    except Exception as e:
        print(acc,"ERROR",str(e)[:120], flush=True)
