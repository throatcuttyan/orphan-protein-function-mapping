#!/usr/bin/env python3
"""Parse saved Foldseek web-server result JSONs: best hit per database per query.
Characterized-neighbor = top hit in afdb_swissprot or pdb100 with prob>=0.9 (strong)
or 0.5-0.9 (weak); afdb50/bfvd hits to 'Uncharacterized protein' give no function."""
import json, os, glob
out=open("data/foldseek_summary.tsv","w")
out.write("accession\tdb\tn_hits\ttop_target\ttop_prob\ttop_eval\ttop_seqId_pct\talnLen\tover_qLen\n")
for path in sorted(glob.glob("data/foldseek/*.json")):
    acc=os.path.basename(path)[:-5]
    d=json.load(open(path))
    for item in d["results"]:
        groups=item.get("alignments") or []
        alns=[a for g in groups for a in (g if isinstance(g,list) else [g])]
        if not alns:
            out.write(f"{acc}\t{item.get('db')}\t0\t\t\t\t\t\t\n"); continue
        best=max(alns, key=lambda a: a.get("prob",0))
        out.write(f"{acc}\t{item.get('db')}\t{len(alns)}\t{best.get('target')}\t{best.get('prob')}\t{best.get('eval')}\t{best.get('seqId')}\t{best.get('alnLength')}\t{best.get('qEndPos')}/{best.get('qLen')}\n")
out.close()
print(open("data/foldseek_summary.tsv").read())
