#!/usr/bin/env python3
"""Assemble the ranked atlas.
Tier A: the 254 pLDDT>=70 candidates with UniRef90 re-derivation class.
Tier B: the 12 deep-dived targets with structure + context evidence and checker verdicts.
Rank score (brief): (pLDDT/100) x best characterized structural-neighbour prob x context factor
(agree=1.0, neutral=0.5, none/weak=0.3)."""
import csv
# Tier A
rows=[]
with open("data/uniref_check_results.tsv") as f:
    for l in f.readlines()[1:]:
        p=l.rstrip("\n").split("\t")
        rows.append(p)
with open("atlas_tierA_candidates.tsv","w") as o:
    o.write("slice\taccession\tlength\torganism\ttaxid\tmean_pLDDT\tuniref90_class\tuniref90_cluster\n")
    for p in sorted(rows, key=lambda x: -float(x[5])):
        o.write("\t".join(p[:8])+"\n")
print("TierA rows:", len(rows))
# Tier B: hand-curated evidence assessments from foldseek_summary.tsv + genomic context files
B=[
 # acc, best characterized structural neighbour, prob, context summary, context_factor, verdict, hypothesis
 ("E3SJG6","HNH endonuclease (AFDB50 prob 1.0, eval 9.5e-10); Cas9 HNH domain (Swiss-Prot prob 0.994; PDB 8f43 prob 1.0)",1.0,
  "AGREE: neighbours SbcC-like + SbcD-like DNA end-processing subunits, late sigma factor (phage DNA-processing cassette)",1.0,
  "PASS - hypothesis-grade (2 independent lines agree)",
  "HNH-family endonuclease that cleaves DNA. Falsifiable: purified protein shows metal-dependent DNA cleavage in vitro; mutation of the HNH His/Asn catalytic residues abolishes it."),
 ("A0A062XN14","FABP family protein (AFDB50 prob 1.0, eval 4.5e-18, 55% seqId); phycocyanobilin lyase CpcS (Swiss-Prot prob 1.0); nitrobindin (PDB prob 1.0) - all lipocalin-like beta-barrels",1.0,
  "NEUTRAL: aldehyde dehydrogenase 2 genes upstream; other neighbours hypothetical",0.5,
  "SPECULATION (strong, structure-only)",
  "Lipocalin/FABP-like beta-barrel binding a hydrophobic small-molecule ligand. Falsifiable: fluorescent fatty-acid-analogue (DAUDA) binding/displacement assay on purified protein."),
 ("A0A085W3P1","N-acetyltransferase C1271.07c (Swiss-Prot prob 1.0); N-acetyltransferase domain protein (BFVD prob 1.0); lysine acetyltransferase Rv0998 (PDB prob 1.0) - GNAT fold",1.0,
  "NEUTRAL: MotB flagellar motor protein and metallo-beta-lactamase-family protein nearby; no direct agreement",0.5,
  "SPECULATION (strong, structure-only)",
  "GNAT-family acetyltransferase using acetyl-CoA on a small-molecule or protein substrate. Falsifiable: acetyl-CoA-dependent acetylation screen (DTNB CoA-release assay) against candidate substrates."),
 ("Q1A0C5","Elongation factor P (Swiss-Prot prob 1.0, eval 0.009); EarP-bound EF-P domain I (PDB 5wxk prob 1.0)",1.0,
  "NEUTRAL: ParB-like nuclease-domain protein 2 genes upstream; other neighbours hypothetical (phage genome)",0.5,
  "SPECULATION (structure-only)",
  "EF-P-like tRNA-mimic protein supporting host translation during phage infection. Falsifiable: binds ribosomes / rescues polyproline-stall reporter in an efp-deletion host."),
 ("A0A069PI68","CPSF30 YTH domain (PDB 5zuu prob 0.949, eval 0.017); CPSF30 (Swiss-Prot prob 0.663); RelA/SpoT-family hit in BFVD (prob 0.663)",0.949,
  "NEUTRAL: RecA, DNA polymerase, histidine kinase neighbours (DNA-repair island); no direct agreement with RNA binding",0.5,
  "SPECULATION (structure-only)",
  "YTH-like RNA-binding domain protein, candidate m6A or RNA substrate reader. Falsifiable: RNA pull-down / fluorescence polarisation binding assay with methylated vs unmethylated RNA oligos."),
 ("A0A058ZI84","EXPERA domain-containing protein (AFDB50 prob 1.0, eval 1.3e-12, 50% seqId) - family itself functionally uncharacterised; Swiss-Prot/PDB hits not significant",0.5,
  "CONTEXT HINT ONLY: sits beside histidine-biosynthesis genes (hisE phosphoribosyl-ATP pyrophosphatase, imidazole-glycerol-phosphate synthase region); EXPERA family assignment does not itself predict His function",0.3,
  "SPECULATION (weak)",
  "EXPERA-domain protein encoded in/near the histidine operon. Falsifiable: deletion/knockdown changes histidine prototrophy or his-operon expression; purified protein tested for His-pathway intermediate binding."),
 ("A0A090CYD7","No characterised structural neighbour (best Swiss-Prot prob 0.098 = noise); AFDB50 hit is an uncharacterised homologue (52% seqId)",0.098,
  "CONTEXT ONLY: embedded in the rpsO/pnp region - polyribonucleotide nucleotidyltransferase (PNPase) and 30S ribosomal protein S15 neighbours",0.3,
  "SPECULATION (context-only)",
  "Small RNA-metabolism-associated protein acting with the PNPase/S15 machinery. Falsifiable: co-purification/pull-down with PNPase or S15; RNA-binding assay."),
 ("A0A1W6JQ52","No characterised structural neighbour (best prob 0.254 = noise); BFVD self-hit only",0.254,
  "CONTEXT ONLY: phage replication module - DNA-modification methyltransferase immediately upstream, endonuclease and dUTPase downstream, replication initiation/helicase cassette further upstream",0.3,
  "SPECULATION (context-only, weak)",
  "Replication-associated phage protein supporting DNA synthesis/modification. Falsifiable: knockout/knockdown phage shows replication or burst-size defect; pull-down against the neighbouring methyltransferase/helicase."),
 ("A0A090EA28","Weak NusB-like hit only (Swiss-Prot prob 0.772, eval 3.3 = not significant)",0.772,
  "NONE: all neighbours hypothetical/conserved hypothetical",0.3,
  "UNRESOLVED",
  "No assignment. High-confidence fold (pLDDT 95.25) with no characterised neighbour - novel-fold candidate for experimental triage."),
 ("A0A068NQ80","No characterised structural neighbour (best prob 0.09 = noise); AFDB50 self-hit only",0.09,
  "WEAK: UDP-glucose 4-epimerase 3 genes upstream in an otherwise hypothetical island",0.3,
  "UNRESOLVED (novel-fold priority)",
  "No assignment. pLDDT 94.62 singleton at UniRef50 with zero characterised structural neighbours - among the most novel folds in this run."),
 ("A0A017T2W3","No characterised structural neighbour (0 hits in Swiss-Prot/PDB); AFDB50 hit is an uncharacterised protein (prob 0.956, 43% seqId)",0.0,
  "NONE: all-hypothetical island (CAP_6321-6326+)",0.3,
  "UNRESOLVED (novel-fold priority)",
  "No assignment. pLDDT 96.19, UniRef50 singleton, no characterised neighbour in any database searched."),
 ("A0A085ZXH2","No characterised structural neighbour (best prob 0.126 = noise); AFDB50 hit is an uncharacterised homologue (66.5% seqId, eval 8.7e-34)",0.126,
  "WEAK: a nuclease gene ~5 genes upstream; other neighbours hypothetical",0.3,
  "UNRESOLVED",
  "No assignment. A cross-genus homologue family exists (UniRef50 mates in Flavobacterium/Chryseobacterium) but every member is uncharacterised."),
]
meta={}
with open("data/uniref_check_results.tsv") as f:
    for l in f.readlines()[1:]:
        p=l.rstrip("\n").split("\t"); meta[p[1]]=p
u50={}
with open("data/uniref50_targets.tsv") as f:
    for l in f.readlines()[1:]:
        p=l.rstrip("\n").split("\t"); u50[p[0]]=p
scored=[]
for acc,neigh,prob,ctx,cf,verdict,hyp in B:
    m=meta[acc]; plddt=float(m[5]); score=(plddt/100.0)*prob*cf
    scored.append((score,acc,m,neigh,prob,ctx,verdict,hyp,u50.get(acc,["","","","","",""])))
scored.sort(reverse=True)
with open("atlas_tierB_ranked_targets.tsv","w") as o:
    o.write("rank\taccession\tslice\torganism\tlength\tmean_pLDDT\tuniref90_class\tuniref50_cluster\tuniref50_memberCount\trank_score\tbest_characterised_structural_neighbour\tcontext_evidence\tchecker_verdict\tfalsifiable_hypothesis\n")
    for i,(score,acc,m,neigh,prob,ctx,verdict,hyp,u) in enumerate(scored,1):
        o.write("\t".join([str(i),acc,m[0],m[3],m[2],m[5],m[6],u[3] if len(u)>3 else "",u[4] if len(u)>4 else "",f"{score:.3f}",neigh,ctx,verdict,hyp])+"\n")
print("TierB rows:", len(scored))
for s in scored: print(f"{s[0]:.3f} {s[1]} {s[6]}")
