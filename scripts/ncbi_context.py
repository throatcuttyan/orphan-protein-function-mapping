#!/usr/bin/env python3
"""Genomic context via NCBI E-utilities: candidate RefSeq protein -> coded_by
nucleotide locus -> GenBank window (+-6 kb) -> neighboring CDS products (operon context)."""
import requests, re, csv, sys, time
E="https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
S=requests.Session()
def get(url, params):
    r=S.get(url, params=params, timeout=90); r.raise_for_status(); time.sleep(0.4); return r.text
# map accession -> refseq/embl from candidate files
meta={}
for path in ["data/phage_orphan_candidates.tsv","data/bacteria_orphan_candidates.tsv"]:
    with open(path, newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            meta[row["Entry"]]=(row.get("RefSeq") or "", row.get("EMBL") or "", row.get("Gene Names") or "")
targets=[l.strip() for l in open("data/foldseek_targets.txt") if l.strip()]
out=open("data/genomic_context.tsv","w")
out.write("accession\trefseq\tnucleotide_locus\tneighbors (product @ offset)\n")
for acc in targets:
    refseq, embl, gene = meta.get(acc,("","",""))
    prot = (refseq or "").split(";")[0].strip()
    line=[acc, prot, "", ""]
    try:
        if prot:
            gp=get(f"{E}/efetch.fcgi", {"db":"protein","id":prot,"rettype":"gp","retmode":"text"})
            m=re.search(r"/coded_by=\"(?:complement\()?([A-Z0-9_.]+):(\d+)\.\.(\d+)", gp)
            if m:
                nuc, s, e = m.group(1), int(m.group(2)), int(m.group(3))
                lo, hi = max(1,s-6000), e+6000
                gb=get(f"{E}/efetch.fcgi", {"db":"nuucleotide" if False else "nuccore","id":nuc,"rettype":"gb","retmode":"text","seq_start":lo,"seq_stop":hi})
                prods=re.findall(r'/product="([^"]+)"', gb)
                genes=re.findall(r'/gene="([^"]+)"', gb)
                neigh="; ".join(f"{g}:{p}" for g,p in zip(genes,prods))
                line=[acc, prot, f"{nuc}:{s}..{e}", neigh[:1500]]
    except Exception as ex:
        line=[acc, prot, "ERROR", str(ex)[:100]]
    out.write("\t".join(line)+"\n"); out.flush()
    print(line[0], "->", line[2], "|", line[3][:160], flush=True)
out.close()
