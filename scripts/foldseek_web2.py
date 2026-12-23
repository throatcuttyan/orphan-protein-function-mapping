#!/usr/bin/env python3
"""Foldseek web server API, corrected database identifiers (paths from
GET https://search.foldseek.com/api/databases): afdb50, pdb100, afdb_swissprot, bfvd_v3."""
import requests, time, os, json
S=requests.Session(); BASE="https://search.foldseek.com"
DBS=['afdb50','pdb100','afdb_swissprot','bfvd_v3']
def submit(pdb_path):
    with open(pdb_path,'rb') as fh:
        files={'q':(os.path.basename(pdb_path), fh)}
        data=[('database[]',d) for d in DBS]+[('mode','3diaa')]
        r=S.post(f"{BASE}/api/ticket", files=files, data=data, timeout=120)
    r.raise_for_status(); return r.json()["id"]
def wait(tid, max_s=1200):
    t0=time.time()
    while time.time()-t0<max_s:
        r=S.get(f"{BASE}/api/ticket/{tid}", timeout=60); st=r.json().get("status")
        if st=="COMPLETE": return True
        if st in ("ERROR","INVALID"): return False
        time.sleep(20)
    return False
os.makedirs("data/foldseek", exist_ok=True)
targets=[l.strip() for l in open("data/foldseek_targets.txt") if l.strip()]
for acc in targets:
    outp=f"data/foldseek/{acc}.json"
    if os.path.exists(outp): print(acc,"cached"); continue
    d=requests.get(f"https://alphafold.ebi.ac.uk/api/prediction/{acc}", timeout=60).json()
    pdb=f"/tmp/{acc}.pdb"
    if not os.path.exists(pdb):
        open(pdb,'wb').write(requests.get(d[0]["pdbUrl"], timeout=120).content)
    try:
        tid=submit(pdb); print(acc,"ticket",tid, flush=True)
        ok=wait(tid); print(acc,"COMPLETE" if ok else "FAILED/TIMEOUT", flush=True)
        if ok:
            res=S.get(f"{BASE}/api/result/{tid}/0", timeout=120).json()
            json.dump(res, open(outp,"w"))
            for dbres in res.get("results",[]):
                alns=dbres.get("alignments") or []
                top=alns[0] if alns else None
                print("  ", dbres.get("db"), "hits:", len(alns), "top:", (top.get("target"), round(top.get("prob",0),3), top.get("eval")) if top else None, flush=True)
    except Exception as e:
        print(acc,"ERROR",str(e)[:150], flush=True)
