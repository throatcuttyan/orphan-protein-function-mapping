#!/usr/bin/env python3
"""Context fallback for candidates with only an EMBL/WGS contig accession:
fetch the contig GenBank record from NCBI nuccore, parse CDS features in order,
locate the target by locus tag (UniProt Gene Names field), list +-5 neighbours."""
import requests, re, csv, time
E="https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
S=requests.Session()
meta={}
for path in ["data/phage_orphan_candidates.tsv","data/bacteria_orphan_candidates.tsv"]:
    with open(path, newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            meta[row["Entry"]]=((row.get("EMBL") or "").split(";")[0].strip(), (row.get("Gene Names") or "").strip())
done=set()
with open("data/genomic_context.tsv") as f:
    for l in f.readlines()[1:]:
        p=l.rstrip("\n").split("\t")
        if len(p)>3 and p[3]: done.add(p[0])
targets=[l.strip() for l in open("data/foldseek_targets.txt") if l.strip()]
out=open("data/genomic_context_v2.tsv","w"); out.write("accession\tcontig\ttarget_locus\tneighbors\n")
for acc in targets:
    if acc in done: print(acc,"already has context"); continue
    contig, gene = meta.get(acc,("",""))
    locus = gene.split()[0] if gene else ""
    neigh=""
    try:
        if contig:
            r=S.get(f"{E}/efetch.fcgi", params={"db":"nuccore","id":contig,"rettype":"gb","retmode":"text"}, timeout=120)
            gb=r.text; time.sleep(0.4)
            feats=re.split(r"\n {5}(?=CDS )", gb)
            cds=[]
            for ft in feats:
                lt=re.search(r'/locus_tag="([^"]+)"', ft)
                pr=re.search(r'/product="([^"]+)"', ft)
                gn=re.search(r'/gene="([^"]+)"', ft)
                if lt or pr: cds.append((lt.group(1) if lt else "", gn.group(1) if gn else "", pr.group(1) if pr else ""))
            idx=[i for i,c in enumerate(cds) if c[0]==locus or (locus and locus in c[1])]
            if idx:
                i=idx[0]
                neigh="; ".join(f"{c[0] or c[1]}:{c[2]}" for c in cds[max(0,i-5):i+6])
            else:
                neigh=f"LOCUS_NOT_FOUND (contig has {len(cds)} CDS; target locus '{locus}')"
    except Exception as ex:
        neigh="ERROR "+str(ex)[:100]
    out.write(f"{acc}\t{contig}\t{locus}\t{neigh[:1500]}\n"); out.flush()
    print(acc, contig, locus, "->", neigh[:180], flush=True)
out.close()
