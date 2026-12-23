#!/usr/bin/env python3
"""UniRef90 cross-lineage re-derivation for pLDDT>=70 candidates.
Strict orphan = UniRef90 cluster has no member from another organism taxon.
same_genus_mate = mates only within candidate's genus; cross_genus_mate = fails orphan test."""
import requests, csv
from concurrent.futures import ThreadPoolExecutor
S=requests.Session()
rows=[]
with open("data/afdb_sample_results.tsv") as f:
    for l in f.readlines()[1:]:
        p=l.rstrip("\n").split("\t")
        if p[5] not in ("","ERR") and float(p[5])>=70: rows.append(p)
def genus(name): return (name or "").split()[0] if name else ""
def check(p):
    sl,acc,L,org,taxid,plddt,mid=p
    try:
        r=S.get("https://rest.uniprot.org/uniref/search", params={"query":acc,"format":"json","size":25}, timeout=60)
        clusters={res["id"].split("_")[0]:res for res in r.json().get("results",[])}
        c90=clusters.get("UniRef90")
        if not c90: return (p,"no_uniref90_cluster","","")
        cid=c90["id"]; mc=c90.get("memberCount")
        r2=S.get(f"https://rest.uniprot.org/uniref/{cid}", params={"format":"json"}, timeout=60)
        u=r2.json()
        taxids=set()
        rep=u.get("representativeMember",{})
        if rep.get("organismTaxId"): taxids.add((rep["organismTaxId"], rep.get("organismName","")))
        for m in u.get("members",[]):
            if m.get("organismTaxId"): taxids.add((m["organismTaxId"], m.get("organismName","")))
        others=[(t,n) for t,n in taxids if str(t)!=str(taxid)]
        if not others: cls="strict_singleton_or_sametaxon"
        elif all(genus(n)==genus(org) for _,n in others): cls="same_genus_mate"
        else: cls="cross_genus_mate_FAILS_orphan_test"
        return (p,cls,cid,f"memberCount={mc}; other_taxa={others[:6]}")
    except Exception as e:
        return (p,"ERROR", "", str(e)[:80])
out=open("data/uniref_check_results.tsv","w")
out.write("slice\taccession\tlength\torganism\ttaxid\tmean_pLDDT\tuniref_class\tuniref90_cluster\tdetail\n")
from collections import Counter
cnt=Counter()
with ThreadPoolExecutor(max_workers=6) as ex:
    for p,cls,cid,det in ex.map(check,rows):
        cnt[cls]+=1
        out.write("\t".join(list(p[:6])+[cls,cid,det])+"\n")
out.close()
print("total checked:", len(rows)); print(dict(cnt))
