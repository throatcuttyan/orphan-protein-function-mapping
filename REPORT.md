# Frontier 2 — Orphan Protein Function Mapping: FIRST RUN

**Run date:** Dec 22–23, 2026 (EST). **Worker:** subagent for Frontier 2 only.
**Brief:** `~/workspace/new_frontiers/02-orphan-protein-function-mapping.md` — its checker was followed exactly.
**Everything labelled candidate/putative** per Maan et al. 2025 (PLoS ONE 20(12): e0338891): orphan status was **re-derived against current databases in this run**, never inherited from an older list.
**Cost:** $0 — free/public APIs only (UniProt REST, AlphaFold DB API, Foldseek web server, NCBI E-utilities). No accounts, no card, no spend.

**Deliverables in this folder:**
- `atlas_tierB_ranked_targets.tsv` — the ranked target list (12 deep-dived candidates, evidence + verdicts + falsifiable hypotheses)
- `atlas_tierA_candidates.tsv` — all 254 high-confidence (pLDDT ≥ 70) re-derived candidates with UniRef90 class
- `data/` — stage files (streamed UniProt TSVs, AFDB sample results, UniRef checks, Foldseek summaries + gzipped raw Foldseek JSON, genomic-context TSVs)
- `scripts/` — every script used, re-runnable

---

## Stage counts — every number with its query/source

### Stage 0 — Universe counts (UniProt REST, `uniprotkb/search`, X-Total-Results, Dec 22, 2026)
| Query | Count |
|---|---|
| All UniProtKB (`*:*`) | 154,222,205 |
| `protein_name:"uncharacterized protein"` (all taxa) | **28,142,829** |
| — of which Bacteria (`taxonomy_id:2`) | 8,268,419 |
| — of which Eukaryota (`taxonomy_id:2759`) | 19,239,147 |
| — of which Archaea (`taxonomy_id:2157`) | 325,925 |
| — of which Viruses (`taxonomy_id:10239`) | 309,191 |
| — of which phage taxa (`taxonomy_id:2731619 OR taxonomy_id:28883`) | 276,074 |
| `protein_name:"hypothetical protein"` (all taxa) | 157,317 |

Note: a server-side `AND NOT xref:interpro` filter does **not** work in UniProt's query syntax (returned the unfiltered count), so the InterPro/Pfam subtraction below was done **locally on streamed TSV fields** (`xref_interpro`, `xref_pfam`) — the honest computational route.

### Stage 1 — Stream + subtract InterPro/Pfam/function (brief step 1)
Streamed via `uniprotkb/stream` (TSV, lean fields only; no bulk downloads):
- **Phage slice: FULL set streamed — 276,074 entries** (36 MB TSV).
  With an InterPro hit: 33,573 · with a Pfam hit: 29,935 · with any Function [CC] text: 8.
  **Survivors (no InterPro, no Pfam, no function text): 242,118** (221,124 of them ≥ 50 aa).
- **Bacterial slice: first 100,000 streamed entries as a defined tranche** (the full bacterial uncharacterized set is 8,268,419 — see Wall below).
  With InterPro: 28,226 · with Pfam: 23,508 · with Function [CC]: 533.
  **Survivors: 71,546** (64,833 ≥ 50 aa).
- Eukaryotic TRGs: counted (19,239,147) but **not streamed this run** — deferred, see Wall.

### Stage 2 — AlphaFold confidence filter (brief step 2, sampling)
Seeded random sample (seed 20261222), length ≥ 50 aa, 400 per slice, queried against the **AlphaFold DB API** (`alphafold.ebi.ac.uk/api/prediction/<acc>`, mean pLDDT = `globalMetricValue`):
- Phage: 400 sampled → **75 have any AF model (18.8%)** → **43 at mean pLDDT ≥ 70**.
  (Exactly the brief's predicted bottleneck: AlphaFold coverage is weakest for phage ORFans.)
- Bacteria: 400 sampled → **399 have a model (99.8%)** → **211 at mean pLDDT ≥ 70 (52.8%)**.
- **254 candidates** entered orphan re-derivation at pLDDT ≥ 70.

### Stage 3 — Orphan re-derivation against UniRef (the Maan et al. step)
Each of the 254 was checked against its **UniRef90** cluster (UniProt UniRef REST: search by accession → cluster record → member taxa):
- **195 strict** — cluster singleton or mates only within the same taxon (76.8%)
- **49 putative** — mates only within the same genus
- **10 FAIL the orphan test** — cross-genus UniRef90 mates exist *today* (3.9% of high-confidence candidates were not orphans anymore on re-check — the 81%-shrinkage lesson operating at small scale, in one run)

For the 12 deep-dive targets, an additional **UniRef50** check: **8 of 12 are singletons even at 50% identity**; 4 have cross-taxon UniRef50 mates (all themselves uncharacterized) and are demoted to candidate/putative.

### Stage 4 — Structural search (brief step 2, Foldseek)
Top 12 strict candidates by pLDDT (≥ 75 aa) were searched with **Foldseek (web server API, search.foldseek.com, mode 3diaa)** against **AFDB50, AlphaFold/Swiss-Prot, PDB100, and BFVD v3**.
- Route note: the Foldseek web API initially failed (wrong database identifiers — the API wants the database *paths* listed by `GET /api/databases`); a local Foldseek install was also stood up, but its CATH50/Swiss-Prot database downloads ran at ~300 KB/s (967 MB ≈ 55+ min) and were abandoned once the corrected web route delivered. **All 12 searches completed via the web server.** Raw result JSONs are saved (gzipped) in `data/foldseek/`.
- Characterized structural neighbour found (prob ≥ 0.9 in a characterized database, or a named-family AFDB50 hit): **4 strong** (E3SJG6, A0A062XN14, A0A085W3P1, Q1A0C5), **2 moderate/family-level** (A0A069PI68, A0A058ZI84), 1 weak/non-significant (A0A090EA28), **5 with no characterized neighbour at all** — including two pLDDT > 94 UniRef50 singletons whose folds match nothing characterized in any database searched (A0A068NQ80, A0A017T2W3). Those are the run's most novel folds.

### Stage 5 — Genomic context (brief step 3, NCBI E-utilities)
Operon neighbourhoods were retrieved for **all 12 targets** (RefSeq `coded_by` loci where available; EMBL/WGS contig CDS parsing by locus tag otherwise). Context was informative in 9 of 12 (named neighbours), all-hypothetical islands in 3.

### Stage 6 — Checker verdicts (brief's two-evidence-line rule)
Rank score = (mean pLDDT / 100) × best characterized structural-neighbour probability × context factor (agree 1.0 / neutral 0.5 / none-or-hint-only 0.3). **The verdict column, not the score, governs**: a hypothesis counts only with two independent evidence lines agreeing.

- **PASS (hypothesis-grade): 1 of 12** — E3SJG6.
- **SPECULATION (one evidence line only, labelled as such): 7 of 12.**
- **UNRESOLVED (no assignment made): 4 of 12** — per the brief, low/absent evidence = unresolved, never assigned. (A0A090EA28's numeric score is inflated by a non-significant NusB-like hit, eval 3.3; its verdict is UNRESOLVED and the score should be ignored for it.)

---

## Top-ranked targets (full detail in `atlas_tierB_ranked_targets.tsv`)

1. **E3SJG6 — Synechococcus phage S-ShM2, 129 aa, pLDDT 92.97, UniRef50 singleton. ✅ PASS.**
   Structure: HNH endonuclease (AFDB50 prob 1.0, eval 9.5e-10), Cas9 HNH domain (Swiss-Prot prob 0.994; PDB 8f43 prob 1.0). Context: sits in a phage DNA-processing cassette beside SbcC-like/SbcD-like end-processing subunits. Two independent lines agree.
   **Prediction: an HNH-family DNA endonuclease. Falsifiable: purified protein cleaves DNA in a metal-dependent manner in vitro; mutating the HNH catalytic His/Asn abolishes cleavage.**
2. **A0A062XN14 — Thermoanaerobaculum aquaticum, 149 aa, pLDDT 93.5. SPECULATION (strong, structure-only).**
   FABP-family hit (prob 1.0, eval 4.5e-18), CpcS bilin lyase (Swiss-Prot prob 1.0), nitrobindin (PDB prob 1.0) — all lipocalin-like β-barrels. Prediction: hydrophobic-ligand-binding lipocalin-like protein; test by DAUDA fluorescent fatty-acid binding assay. Context neutral. ⚠️ Caveat: UniRef50 calls it a singleton, yet the AFDB50 hit shares 55% sequence identity — a clustering-representative artefact; treat orphan status as **candidate**, not strict.
3. **A0A085W3P1 — Hyalangium minutum, 267 aa, pLDDT 93.56. SPECULATION (strong, structure-only).**
   Three databases converge on a **GNAT-family acetyltransferase** (Swiss-Prot C1271.07c, BFVD N-acetyltransferase, PDB lysine acetyltransferase Rv0998; all prob 1.0). Prediction: acetyl-CoA-dependent acetyltransferase; test by DTNB CoA-release acetylation screen. UniRef50 family of 37 exists across myxobacteria — candidate, not strict orphan.
4. **Q1A0C5 — Mycobacterium phage Che12, 78 aa, pLDDT ≥ 70 set. SPECULATION.** EF-P-like tRNA-mimic fold (Swiss-Prot EF-P prob 1.0; PDB EarP–EF-P prob 1.0). Prediction: supports host translation during infection; test in an efp-deletion host with a polyproline-stall reporter.
5. **A0A069PI68 — Caballeronia glathei, 167 aa, pLDDT 92.75. SPECULATION.** YTH-like RNA-binding domain (PDB CPSF30-YTH prob 0.949). Prediction: RNA (possibly m6A) reader; test by RNA pull-down/binding assay.
6. **A0A058ZI84 — Actibacterium atlanticum, 158 aa, pLDDT 92.88, UniRef50 singleton. SPECULATION (weak).** Matches the EXPERA domain family (itself functionally uncharacterised) and sits beside the histidine-biosynthesis operon. Test: his-operon expression/prototrophy on knockdown.
7. **A0A090CYD7 — Candidatus Criblamydia sequanensis, 79 aa, pLDDT 94.56. SPECULATION (context-only).** No characterised structural neighbour; embedded in the rpsO/pnp (S15/PNPase) region. Prediction: RNA-metabolism-associated; test by PNPase/S15 pull-down.
8. **A0A1W6JQ52 — Staphylococcus virus IME1354_01, 102 aa, pLDDT 94.3, UniRef50 singleton. SPECULATION (context-only, weak).** No structural neighbour; sits in the phage replication module (methyltransferase upstream, endonuclease/dUTPase downstream). Prediction: replication-associated; test by phage knockdown replication/burst assay.

**Novel-fold priorities (UNRESOLVED, flagged for the atlas, not assigned):** A0A068NQ80 (Fimbriimonas ginsengisoli, pLDDT 94.62) and A0A017T2W3 (Chondromyces apiculatus, pLDDT 96.19) — UniRef50 singletons with high-confidence folds matching **nothing characterized** in AFDB50, Swiss-Prot, PDB100 or BFVD. If anything in this run is a genuinely new fold family, it is these two.

---

## Honest limits of this run

- **Sampling, not exhaustion, below Stage 1.** The phage candidate set is complete (242,118); the bacterial set is a 100,000-entry streamed tranche of 8,268,419 uncharacterized entries, and AFDB/UniRef checks ran on seeded random samples (400/slice; 254 at pLDDT ≥ 70). Sample rates are stated wherever used; nothing sampled is presented as a full-set count.
- **UniRef member lists** are read from the cluster record; for very large clusters the returned member list can be truncated — strict-singleton calls here had memberCount verified small (finalists individually re-checked at UniRef50).
- **Foldseek web server** is a shared public queue (~3–6 min/search tonight); its result caps at 1,000 alignments per database. Local Foldseek against a downloaded CATH50/PDB database is the fallback and was stood up but not needed.
- **The AFDB50-vs-UniRef50 discrepancy** (A0A062XN14, A0A017T2W3: ≥ 43% identity AFDB50 hits despite UniRef50-singleton status) shows cluster-representative artefacts cut both ways — one more reason every label here is candidate/putative.
- **Eukaryotic TRGs (19.2M entries) untouched** beyond the Stage-0 count.

## The wall + named next step

- **WALL (compute/time, not money):** full-set processing of the 8.27M bacterial and 19.24M eukaryotic uncharacterized entries, and Foldseek searching of more than a dozen targets, exceeds what this 1.5-CPU/6 GB VM plus the shared Foldseek web queue can do in one run. The free lane that carries it: **Kaggle free GPU/CPU notebooks (30 hrs/week, no card — per `~/workspace/oracle_lab/FREE-COMPUTE-STACK.md`) running local Foldseek against the CATH50 + PDB databases, fed by the streamed candidate TSVs this run produced**; or simply more overnight runs of the same API pipeline (scripts are re-runnable and resumable — Foldseek targets are just "next N accessions from `atlas_tierA_candidates.tsv`").
- **THE bottleneck is unchanged from the brief: experimental validation.** E3SJG6's HNH-endonuclease prediction is specific and cheap to test (express, purify, DNA-cleavage assay ± HNH-motif mutant) but needs a wet-lab partner; we produce the map and the targets, not the proof.
- **Named next step (no new approval needed, all free):** extend the deep-dive from 12 to the top 100 of `atlas_tierA_candidates.tsv` in the next run, and stream the next bacterial tranche (entries 100,001–300,000) so the tranche boundary advances instead of restarting.
