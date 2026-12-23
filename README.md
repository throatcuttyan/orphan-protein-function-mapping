# Orphan Protein Function Mapping — Frontier 2, First Run

**Question:** across all catalogued genomes, which proteins have no detectable homolog anywhere else in biology and no functional annotation (orphan genes / ORFans — the "dark genome") — and what do they most likely *do*, inferred from predicted 3D structure and genomic neighbourhood?

**First run, December 22–23, 2026. Preliminary, and labelled as such.** Everything here is candidate/putative, per Maan et al. 2025 (*PLoS ONE* 20(12): e0338891): orphan status was **re-derived against current databases in this run**, never inherited from an older list. No function is claimed as proven — validation needs a laboratory.

## The headline result, stated exactly

- **254** high-confidence (AlphaFold mean pLDDT ≥ 70) candidates were re-derived against UniRef90: **195 strict, 49 putative, and 10 FAILED the orphan test outright** — cross-genus relatives exist today. Database growth erasing "orphans" (Maan et al.'s warning) confirmed live, in one run.
- **12** top candidates were deep-dived with two independent evidence lines: Foldseek structural search (AFDB50, AlphaFold/Swiss-Prot, PDB100, BFVD) and NCBI genomic context.
- **Exactly ONE passed the two-evidence-line checker — E3SJG6**, a 129-aa protein from *Synechococcus* phage S-ShM2 (pLDDT 92.97, UniRef50 singleton). Its structure matches the HNH endonuclease family (AFDB50 prob 1.0) and it sits in a phage DNA-processing cassette beside SbcC-like/SbcD-like subunits. **Hypothesis (falsifiable, not proven): an HNH-family DNA endonuclease** — purified protein should cleave DNA in a metal-dependent manner; mutating the HNH catalytic His/Asn should abolish cleavage.
- **7 of 12 are SPECULATION** (one evidence line only, labelled as such in the atlas).
- **4 of 12 are UNRESOLVED** — no assignment made. Two of them (**A0A068NQ80**, pLDDT 94.62; **A0A017T2W3**, pLDDT 96.19) are UniRef50 singletons whose folds match **nothing characterised** in any database searched: novel folds, function unknown.

## Contents

- `REPORT.md` — the full first-run report: every stage count with its query/source, the ranked targets, honest limits, and the named next step.
- `atlas_tierB_ranked_targets.tsv` — the 12 deep-dived candidates: evidence, checker verdicts, falsifiable hypotheses.
- `atlas_tierA_candidates.tsv` — all 254 re-derived candidates at pLDDT ≥ 70, with UniRef90 class.
- `BRIEF.md` — the scoping brief and the checker definition this run followed.
- `scripts/` — every script used; re-runnable. Free/public APIs only (UniProt REST, AlphaFold DB API, Foldseek web server, NCBI E-utilities). Cost: $0.

## Honest limits

Sampling, not exhaustion, below Stage 1: the phage candidate set is complete (242,118 survivors of 276,074 streamed); the bacterial set is a 100,000-entry streamed tranche of 8,268,419 uncharacterized entries; AlphaFold/UniRef checks ran on seeded random samples (400/slice; 254 at pLDDT ≥ 70). Eukaryotic taxonomically restricted genes (19,239,147 entries) were counted, not streamed, in this run. Full detail in `REPORT.md`.

## The bottleneck

Experimental validation. This run produces the map and the ranked targets, not the proof. E3SJG6's prediction is specific and cheap to test (express, purify, DNA-cleavage assay ± HNH-motif mutant) but needs a wet-lab partner.

## License

MIT — see `LICENSE`.
