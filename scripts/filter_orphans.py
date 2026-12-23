#!/usr/bin/env python3
"""Filter streamed UniProt TSVs: orphan candidate = NO InterPro xref AND NO Pfam xref.
Also drop entries with any cc_function text (already functionally annotated)."""
import csv, sys
csv.field_size_limit(10**9)
for label, path in [("phage","data/phage_unchar.tsv"),("bacteria","data/bacteria_unchar_tranche.tsv")]:
    total=kept=with_ip=with_pf=with_fn=0
    out=open(f"data/{label}_orphan_candidates.tsv","w",newline="")
    w=None
    with open(path, newline="") as f:
        r=csv.DictReader(f, delimiter="\t")
        w=csv.DictWriter(out, fieldnames=r.fieldnames, delimiter="\t"); w.writeheader()
        for row in r:
            total+=1
            ip=(row.get("InterPro") or "").strip(); pf=(row.get("Pfam") or "").strip(); fn=(row.get("Function [CC]") or "").strip()
            if ip: with_ip+=1
            if pf: with_pf+=1
            if fn: with_fn+=1
            if not ip and not pf and not fn:
                kept+=1; w.writerow(row)
    out.close()
    print(f"{label}: streamed={total} with_InterPro={with_ip} with_Pfam={with_pf} with_function_CC={with_fn} SURVIVORS(no IP/Pfam/function)={kept}")
