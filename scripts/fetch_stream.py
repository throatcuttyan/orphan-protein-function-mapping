#!/usr/bin/env python3
"""Stream UniProt uncharacterized entries (cursor pagination, TSV, lean fields).
Usage: fetch_stream.py <label> <query> <max_rows> <outfile>
Every stage count is written to stdout for the report."""
import requests, sys, time
label, query, max_rows, outfile = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
BASE = "https://rest.uniprot.org/uniprotkb/stream"
FIELDS = "accession,id,protein_name,organism_name,organism_id,length,xref_interpro,xref_pfam,xref_refseq,xref_embl,gene_names,ft_signal,cc_function"
params = {"query": query, "format": "tsv", "fields": FIELDS}
n = 0
with requests.get(BASE, params=params, stream=True, timeout=300) as r:
    r.raise_for_status()
    total = r.headers.get("X-Total-Results")
    print(f"[{label}] X-Total-Results for query = {total}")
    with open(outfile, "wb") as f:
        header = True
        for chunk in r.iter_content(chunk_size=1 << 20):
            if header:
                f.write(chunk); header = False; continue
            # count rows in chunk approx by newlines after first chunk handled simply:
            f.write(chunk)
            n += chunk.count(b"\n")
            if n >= max_rows:
                break
print(f"[{label}] rows streamed (approx, capped at {max_rows}): {n}")
