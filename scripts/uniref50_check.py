#!/usr/bin/env python3
"""UniRef50 cluster check for the 12 structural-search targets: does a <=50%-identity
cluster mate exist in another taxon? (Catches homologs the UniRef90 test misses.)"""
import requests
S=requests.Session()
meta={}
for l in open("data/uniref_check_results.tsv").readlines()[1:]:
    p=l.rstrip("\n").split("\t"); meta[p[1]]=(p[3],p[4])
out=open("data/uniref50_targets.tsv","w"); out.write("accession\torganism\ttaxid\tuniref50_cluster\tmemberCount\tother_taxa_sample\n")
for acc in [l.strip() for l in open("data/foldseek_targets.txt") if l.strip()]:
    org,taxid=meta.get(acc,("",""))
    r=S.get("https://rest.uniprot.org/uniref/search", params={"query":acc,"format":"json","size":25}, timeout=60)
    c50=[x for x in r.json().get("results",[]) if x["id"].startswith("UniRef50")]
    if not c50: out.write(f"{acc}\t{org}\t{taxid}\tNONE\t\t\n"); print(acc,"no UniRef50"); continue
    c=c50[0]
    r2=S.get(f"https://rest.uniprot.org/uniref/{c['id']}", params={"format":"json"}, timeout=60)
    u=r2.json(); taxa=set()
    rep=u.get("representativeMember",{})
    if rep.get("organismTaxId"): taxa.add((rep["organismTaxId"], rep.get("organismName","")))
    for m in u.get("members",[]):
        if m.get("organismTaxId"): taxa.add((m["organismTaxId"], m.get("organismName","")))
    others=[f"{t}:{n}" for t,n in taxa if str(t)!=str(taxid)]
    out.write(f"{acc}\t{org}\t{taxid}\t{c['id']}\t{c.get('memberCount')}\t{'; '.join(others[:8])}\n")
    print(acc, c["id"], "members:", c.get("memberCount"), "other taxa:", others[:4], flush=True)
out.close()
