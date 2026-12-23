#!/usr/bin/env python3
"""Sample orphan candidates (seeded random, length>=50) and query AlphaFold DB API
for model existence + mean pLDDT (globalMetricValue)."""
import csv, random, requests, sys, json
from concurrent.futures import ThreadPoolExecutor
csv.field_size_limit(10**9)
S=requests.Session()
def load(path):
    with open(path, newline="") as f:
        rows=[r for r in csv.DictReader(f, delimiter="\t") if int(r["Length"] or 0)>=50]
    return rows
def check(acc):
    try:
        r=S.get(f"https://alphafold.ebi.ac.uk/api/prediction/{acc}", timeout=30)
        if r.status_code==404: return (acc,None,None,None)
        d=r.json()
        if not d: return (acc,None,None,None)
        e=d[0]
        return (acc, e.get("globalMetricValue"), e.get("taxId"), e.get("modelEntityId"))
    except Exception as ex:
        return (acc,"ERR",str(ex)[:60],None)
out=open("data/afdb_sample_results.tsv","w"); out.write("slice\taccession\tlength\torganism\ttaxid\tmean_pLDDT\tmodelEntityId\n")
for label,path,sample_n in [("phage","data/phage_orphan_candidates.tsv",400),("bacteria","data/bacteria_orphan_candidates.tsv",400)]:
    rows=load(path)
    rng=random.Random(20261222)
    samp=rng.sample(rows, min(sample_n,len(rows)))
    meta={r["Entry"]:(r["Length"],r["Organism"],r["Organism (ID)"]) for r in samp}
    have=hi=0
    with ThreadPoolExecutor(max_workers=8) as ex:
        for acc,plddt,taxid,mid in ex.map(check,[r["Entry"] for r in samp]):
            if plddt not in (None,"ERR"):
                have+=1
                if float(plddt)>=70: hi+=1
            L,O,T=meta[acc]
            out.write(f"{label}\t{acc}\t{L}\t{O}\t{T}\t{plddt if plddt is not None else ''}\t{mid or ''}\n")
    print(f"{label}: eligible(len>=50) pool, sampled={len(samp)} with_AF_model={have} mean_pLDDT>=70: {hi}")
out.close()
