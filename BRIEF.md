# Frontier 2 — Orphan Protein Function Mapping

*Scoping brief — set up Dec 22, 2026. Scoping only; no downloads or compute runs started.*
*Scope rule (Shane, Dec 22): start at the top — the complete orphan sets across all catalogued genomes, not a sample organism.*

## The precise question

Across all catalogued genomes, which proteins have **no detectable homolog anywhere else in biology and no functional annotation** (orphan genes / ORFans / taxonomically restricted genes — the "dark genome") — and what do they most likely *do*, inferred from predicted 3D structure, genomic neighborhood, and expression context?

Every genome carries a slice of code that is uniquely its own and completely unread. These genes are repeatedly implicated in the traits that make a species itself — virulence, environmental adaptation, speciation. Nobody has mapped them as a whole.

## Proven precedent — VERIFIED (the gap is documented, the tools exist)

- **Maan, Butzin, Ge & Butzin, "Candidate orphan genes: Reassessing uniqueness," *PLoS ONE* 20(12): e0338891, published Dec 31, 2025.** Re-analyzed a 2023 orphan-gene dataset spanning **80,000+ bacterial species**. Key findings that shape this brief:
  - Most orphan genes remain functionally unannotated "due to the absence of detectable evolutionary history" — they are the bulk of the so-called **dark genome**.
  - Database growth alone shrank the orphan count **81% in two years** — meaning "orphan" status is partly a sampling artifact, and any honest map must be re-run against *current* databases and label entries "candidate/putative," exactly as that paper recommends.
  - High-confidence AlphaFold models are a valid prioritization filter for which candidates most likely encode real, functional proteins.
- **Experimental proof that ORFans do real, characterizable work:** a 2026 *microLife* (Oxford Academic) study gave the **first experimental characterization** of a phage ORFan protein (phiKMV gp05 in *Pseudomonas aeruginosa*) — a nucleic-acid-binding protein found by phenotyping, after sequence- and structure-based annotation had failed. ORFans are not junk; they are uncharacterized machinery.
- **Tool precedent:** AlphaFold DB worked examples (EMBL-EBI training materials) show uncharacterized proteins assigned plausible molecular function by structural resemblance (e.g., a kinase-like fold called by DeepFRI) — structure-first annotation is an established route, and Foldseek/Dali structural search makes it scalable.

**Verdict: precedent verified** — not as a finished result, but as a documented open problem with working tools. This frontier is earlier-stage than Frontier 1: the discovery is the map itself plus the prioritized target list.

## Data sources — all public/free (verified access routes)

| Source | What it holds | Access |
|---|---|---|
| **UniProt (incl. UniRef clusters)** | All catalogued protein sequences + annotation status ("uncharacterized" / hypothetical) | Free FTP + REST API |
| **AlphaFold DB** | 200M+ predicted structures with per-residue confidence (pLDDT), CC BY 4.0 | API keyed by UniProt accession, FTP, Google Cloud Public Datasets |
| **NCBI Genomes / RefSeq** | Genomic context — the neighbors of each orphan gene (operon structure is functional evidence) | Free, E-utilities API |
| **Foldseek (open source)** | Fast structural similarity search against AlphaFold DB / PDB | Open-source tool, runs locally |
| **InterPro / Pfam** | Domain signatures — the negative space defines true orphans | Free |

## Full-scale scope (the top, not a pilot)

- Start from **all** UniProt entries annotated uncharacterized, across **all** taxa — not one model organism.
- Define orphans rigorously and re-derive the set against the *current* database (per the 2025 reassessment: last year's orphan list is stale by ~81%).
- Target slice with the highest discovery density: **phage ORFans** (the least annotated, most functionally novel population known) and bacterial dark-genome proteins, then eukaryotic taxonomically restricted genes.
- Output: a complete, versioned, re-runnable orphan atlas — sequence, structure, structural neighbors, genomic context, ranked function hypotheses.

## First concrete executable step (with assets we already have)

1. Build the orphan set computationally: take UniProt uncharacterized entries, subtract anything with an InterPro/Pfam hit or a UniRef cluster mate outside its own lineage. Pure CPU/API work — no GPU needed, runs on the VM and free tiers.
2. For every survivor with an AlphaFold model at usable confidence (mean pLDDT ≥ 70), run **Foldseek** structural search against the full AlphaFold DB + PDB. A structural neighbor with known function = a testable function hypothesis.
3. Layer genomic context (NCBI neighborhoods): an orphan sitting inside a known operon inherits a strong contextual hypothesis.
4. Rank the atlas: (structure confidence × structural-neighbor annotation strength × context agreement) → the top of the list is the validation target list.

## The checker — real finding vs noise

A function assignment counts as a **real finding** (hypothesis-grade) only if:
1. The protein survives the *current-database* orphan test (re-derived, not inherited from an old list) — the 81% shrinkage lesson.
2. Its AlphaFold model is high-confidence over the functionally relevant region (low pLDDT = likely disordered or mispredicted; such entries are labeled "unresolved," never assigned).
3. **Two independent evidence lines agree** — e.g., structural neighbor + genomic context point to the same functional family. One line alone = speculation, labeled as such.
4. The assignment is stated as a falsifiable prediction (specific activity/binding), not a vague category.

Everything else stays in the atlas as honestly unannotated. The atlas being *mostly* unresolved at first is expected and is not failure — the deliverable is the ranked, checkable target list.

## Honest risks & the real bottleneck

- **AlphaFold is weakest exactly here.** EMBL-EBI's own guidance: AlphaFold struggles with orphan proteins because it leans on evolutionary relatives — few relatives → shallow alignments → low-confidence models. A large fraction of true orphans will have unusable predicted structures. Mitigations exist (single-sequence predictors like ESMFold-style models, which sit in our model-vault lane), but the honest expectation: structure will resolve a minority; context and clustering carry the rest.
- **"Orphan" is a moving target.** Databases grow monthly; today's orphan is tomorrow's homolog-found gene. The atlas must be versioned and re-derived on a rhythm, or it rots.
- **THE BOTTLENECK IS EXPERIMENTAL VALIDATION — same as Frontier 1.** A function hypothesis becomes a finding only when a lab expresses the protein and assays it (the phiKMV gp05 precedent took a dedicated phenotyping platform). Our output is the best-ranked target list in the field; confirmation needs a wet-lab partner. Say it plainly: we produce the map and the targets, not the proof.
- False-positive annotation is a known plague in genomics (one bad annotation propagates by homology). Our two-evidence-line rule exists precisely to avoid adding to it.

## Sources

- Maan et al. 2025, *PLoS ONE*: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0338891
- Phage ORFan characterization, *microLife* (Oxford Academic): https://academic.oup.com/microlife/article/doi/10.1093/femsml/uqag043/9211941
- EMBL-EBI AlphaFold training — strengths & limitations (orphan-protein caveat, DeepFRI example): https://www.ebi.ac.uk/training/online/courses/alphafold/an-introductory-guide-to-its-strengths-and-limitations/strengths-and-limitations-of-alphafold/
