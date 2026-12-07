"""Revision 1 (peer review, Cancers): build manuscript_R1.md and supplementary_R1.md from the submitted markdown.
Usage: python3 -I revise_R1.py manuscript_submitted.md A5_reviewer_analyses.json TableS1_A2.md manuscript_R1.md supplementary_R1.md "<title>"
Citations are held as tokens [@n] (n = number in the submitted reference list) or [@Key] (new references) and renumbered by first appearance."""
import sys, re, json
SRC, A5J, TS1, OUTM, OUTS, TITLE = sys.argv[1:7]
L = open(SRC, encoding="utf8").read().split("\n")
A = json.load(open(A5J))
iref = L.index("## References")

# ---------------------------------------------------------------- citations -> tokens
def tok(m):
    ids = []
    for part in m.group(1).split(","):
        part = part.strip()
        if "–" in part:
            a, b = part.split("–"); ids += list(range(int(a), int(b) + 1))
        else: ids.append(int(part))
    return "[" + ",".join(f"@{i}" for i in ids) + "]"
CIT = re.compile(r"\\\[(\d+(?:[–,]\s?\d+)*)\\\]")
body = [CIT.sub(tok, x) for x in L[:iref]]
REFS = {}
for x in L[iref + 1:]:
    m = re.match(r"^(\d+)\.\s+(.*)$", x)
    if m: REFS[m.group(1)] = m.group(2)
REFS["Cheng"] = "Cheng, X.; Liu, Y.; Wang, J.; Chen, Y.; Robertson, A.G.; Zhang, X.; et al. cSurvival: A Web Resource for Biomarker Interactions in Cancer Outcomes and in Cell Lines. *Brief. Bioinform.* **2022**, *23*, bbac090. https://doi.org/10.1093/bib/bbac090"
REFS["Majd"] = "Majd, E.; Xing, L.; Zhang, X. Segmentation of Patients with Small Cell Lung Cancer into Responders and Non-Responders Using the Optimal Cross-Validation Technique. *BMC Med. Res. Methodol.* **2024**, *24*, 83. https://doi.org/10.1186/s12874-024-02185-7"
REFS["Dong"] = "Dong, Y.; Ai, H.; Yao, S.; Cao, X.; Li, K.; Dong, Y.; Zhang, X. Graph Contrastive Learning for Inferring Spatial Cell Composition from Integrated Single-Cell RNA Sequencing and Spatial Transcriptomics. *IEEE J. Biomed. Health Inform.* **2026**, 1–13. https://doi.org/10.1109/JBHI.2026.3701789"
REFS["DiLeva"] = "Di Leva, G.; Gasparini, P.; Piovan, C.; Ngankeu, A.; Garofalo, M.; Taccioli, C.; et al. MicroRNA Cluster 221-222 and Estrogen Receptor α Interactions in Breast Cancer. *J. Natl. Cancer Inst.* **2010**, *102*, 706–721. https://doi.org/10.1093/jnci/djq102"
assert REFS["40"].startswith("Zhao")
REFS["Thomo"] = "Thomo, J.; Hu, Y.; Thomo, A.; Zhang, X. Anchored Augmentation: Constructing Training Data for Deep Cellular Deconvolution from Paired Pilot Cohorts. *Trans. Mach. Learn. Res.* **2026**. Available online: https://openreview.net/forum?id=FG7PlICeut (accessed on 25 November 2026)."
REFS["Zhang"] = "Zhang, X.; Zhao, Q.; Chen, C.; Moa, B.; Gao, S. Bayesian Adaptive Design for Clinical Trials with Potential Subgroup Effects. *Stat. Methods Med. Res.* **2026**, *35*, 1395–1407. https://doi.org/10.1177/09622802261449368"

f1 = lambda x: f"{100 * x:.1f}"
def kn(v): return f"{v[0]} ({f1(v[2])}%)"
def knci(v): return f"{v[0]} ({f1(v[2])}%; {f1(v[3])}–{f1(v[4])})"
R1, R2, R3, R4, R5, R6, R7, R8 = (A[k] for k in ("R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"))
auc = lambda y, f: f"{R2['auc'][y][f]['mean']:.2f}"
aucr = lambda y, f: f"{R2['auc'][y][f]['mean']:.2f} (range {R2['auc'][y][f]['range'][0]:.2f}–{R2['auc'][y][f]['range'][1]:.2f})"
S5, G5 = R5["scanb"], R5["gse25066"]

NEW = {}          # 1-indexed line number of the submitted file -> replacement text (None = delete)
def setl(n, text): NEW[n] = text
def dele(a, b):
    for n in range(a, b + 1): NEW[n] = None

setl(1, "# " + TITLE)
setl(3, "**Article type:** Article (reproducibility and agreement study; secondary analysis of public data)")
setl(17, "Hormone therapy for breast cancer is offered when a tissue stain shows the oestrogen receptor. Tumours with a negative stain are not offered it. Gene-activity data sometimes suggest that the receptor is still at work in a stain-negative tumour; we call this \"hidden activity\". We tested how dependable that label is before anyone relies on it, using public data from 3273 Swedish tumours and a second set of 508 tumours. The two gene-activity measurements behind the label were highly repeatable when the same sample was sequenced twice. The label itself was not stable. About 1 in 12 stain-negative tumours carried it in the Swedish data and about 1 in 5 in the second set, and the number changed several-fold with the cut-off chosen. The labelled tumours were a mixed group. The label is a research finding, not yet a dependable test result. This study did not examine treatment or survival.")
setl(21, "**Background/Objectives:** Transcriptomic oestrogen-receptor (ER) activity has been proposed to identify immunohistochemically (IHC) ER-negative breast cancers with ER-related transcription. We audited whether such a \"hidden ER activity\" (HEA) call is repeatable, how it depends on definition and cohort, and what it captures.")
setl(23, "**Methods:** Reproducibility and agreement study of public data. In SCAN-B (GSE96058; RNA sequencing; 3273 tumours, 136 replicate pairs), IHC ER-negative tumours (n = 241) were called HEA when ESR1 expression and an oestrogen-response score omitting ESR1 both reached the 5th percentile of IHC ER-positive tumours. The plan was not publicly registered. An external cohort (GSE25066; microarray; 205 IHC ER-negative tumours) and analyses requested in peer review were post hoc.")
setl(25, f"**Results:** HEA was called in 20/241 SCAN-B tumours (8.3%, 95% CI 5.4–12.5). Measurements were highly repeatable (intraclass correlation ≥0.99), and the joint call agreed in 135/136 replicate pairs. No HEA tumour had a replicate, so HEA-call stability rests on simulation. The count was {S5['counts']['2.5'][0]}, 20 and {S5['counts']['10'][0]} at the 2.5th, 5th and 10th percentiles ({S5['counts']['1'][0]} at the 1st). HEA tumours were mixed (10/20 PAM50 luminal, 6/20 Normal-like). Expression-derived summaries predicted the call (AUC {auc('HEA','expression_derived_only')}); processing metadata did so weakly ({auc('HEA','metadata_only')}). In GSE25066, HEA was called in 39/205 tumours (19.0%, 14.2–24.9). On a common gene set with matched reference groups, the difference from SCAN-B was {f1(R4['by_percentile']['5']['diff_gse_minus_scanb'][0])} percentage points ({f1(R4['by_percentile']['5']['diff_gse_minus_scanb'][1])}–{f1(R4['by_percentile']['5']['diff_gse_minus_scanb'][2])}).")
setl(27, "**Conclusions:** The measurements are repeatable, but the HEA label depends on threshold, definition and cohort and is heterogeneous. It is a descriptive label, not evidence of functional ER signalling, and needs protein-level, functional and outcome validation.")
setl(29, "**Keywords:** breast neoplasms; oestrogen receptor alpha; ESR1; immunohistochemistry; RNA-seq; reproducibility; classification threshold; external validation; androgen receptor; SCAN-B")

# ---- Introduction
setl(33, "Oestrogen-receptor (ER) status, assessed by immunohistochemistry (IHC), is the main predictive biomarker for endocrine therapy in breast cancer. Since the 2010 ASCO/CAP guideline, tumours with at least 1% ER-stained invasive cells have been classified as ER-positive, and the 2020 update introduced an \"ER-low\" category for 1–10% staining [@1]. The cut-off is not uniform: Swedish guidelines define ER positivity as at least 10% stained cells [@24]. ER-low tumours account for an estimated 2–7% of breast cancers and resemble ER-negative disease in their clinicopathological features, molecular and immune profile and response to chemotherapy [@2,@3,@4,@9,@12]. Whether they benefit from endocrine therapy remains uncertain. A meta-analysis of six retrospective studies (8765 patients) associated endocrine therapy with better overall survival (hazard ratio 0.81), but the evidence is observational [@5,@6]. In a nationwide Swedish cohort of 75,211 HER2-negative patients, tumours with 10–29% ER staining had survival and molecular characteristics similar to ER-low and ER-zero tumours, which supports reporting ER as a percentage rather than a binary call [@7]. Tumours below 1% are ER-negative and are managed as triple-negative breast cancer (TNBC) when HER2 is also negative.")
setl(35, "IHC is a protein measurement with known pre-analytical and interpretive variability. Tumours near the positivity threshold behave heterogeneously [@8,@9,@10,@11]: repeat staining and RNA-based assays reclassify a substantial fraction of ER-low tumours as ER-negative [@10], and the response to endocrine therapy rises with quantitative ER expression [@11]. In the Swedish population-based SCAN-B cohort, ER-low/HER2-negative tumours were transcriptionally part of TNBC, apart from a minority of borderline cases with luminal features [@13]. Swedish real-world data show that ER-low HER2-negative tumours treated as TNBC have outcomes similar to ER-zero disease [@14].")
setl(41, body[40].replace("express FOXA1- and AR-driven luminal programmes without ESR1", "express luminal programmes associated with FOXA1 and AR without ESR1"))
dele(43, 44)
setl(45, "We therefore audited the HEA label in public data. This is a reproducibility and agreement study. It does not seek new biological mechanisms, and its results are descriptive. Earlier work showed that RNA-sequencing classifiers reproduce IHC ER status in SCAN-B with a small number of discordant tumours [@21,@22,@23], and described the transcriptional heterogeneity of ER-low and ER-zero tumours [@13]. Those studies did not examine how stable the IHC-negative, RNA-positive label itself is. We asked four questions about it: whether the measurements behind the label are repeatable; how much the number of HEA tumours changes with the threshold and with the definition; what kinds of tumour carry the label; and whether the findings hold in a second cohort.\n\nTwo datasets were used for these questions. The main cohort was the population-based SCAN-B RNA-sequencing series (GSE96058), which includes technical replicates. The external cohort was a microarray series of pre-treatment biopsies (GSE25066 [@47]), added after co-author review. Four further small datasets (two microRNA and two cell-line datasets) were examined only as exploratory background on mechanisms of ER silencing. They do not test HEA tumours and are reported in the Supplementary Materials (Supplementary Note S1).\n\nThe relevance of such an audit is analytical. Before a marker is tested for clinical validity or utility, its measurement and its classification rule need to be shown to be stable [@49]. This is not a prognostic or predictive marker study. No survival or treatment-effect claims are made, and the results cannot show whether HEA tumours respond to endocrine therapy.")

# ---- Methods
setl(51, "This is a reproducibility and agreement study that uses publicly available, de-identified data (a secondary analysis). It is reported following the Guidelines for Reporting Reliability and Agreement Studies (GRRAS) [@48], with the applicable items of the REMARK guidelines [@49]. Only six datasets were analysed. Two were used for the main questions (Table 1). Four were used for exploratory background and are described in Supplementary Note S1 and Table S3.")
setl(55, "**Table 1.** Datasets used for the main analyses. The four datasets used for exploratory background are listed in Table S3.")
setl(57, "| Accession | Material | Platform | Samples used | IHC ER status | Role |")
setl(58, "| --- | --- | --- | --- | --- | --- |")
setl(59, "| GSE96058 (SCAN-B) [@21] | Primary breast tumours (surgical specimens), Sweden | RNA-seq (Illumina HiSeq 2000 and NextSeq 500) | 3273 tumours + 136 technical replicates | Binary clinical value; cut-off of the deposited field not stated (Swedish standard ≥10%; Section 2.2) | Main cohort |")
setl(60, "| GSE25066 [@47] | Pre-treatment biopsies of HER2-negative breast cancer from four contributing centres or trial groups | Affymetrix HG-U133A microarray (GPL96) | 508 tumours: 205 IHC ER-negative, 297 IHC ER-positive, 6 indeterminate or missing | Binary; assessed locally; any nuclear staining counted for endocrine eligibility in the source study (Section 2.7) | External cohort (post hoc) |")
dele(61, 64)
setl(66, "An internal analysis plan was written and its SHA-256 hash recorded (889f096c…f843; 25 October 2026, 01:39 UTC) before any score was computed or any outcome was viewed. The survival variables were moved to a separate locked file when the data were loaded and were opened only after the hash was recorded. A dated amendment (A1; SHA-256 3fa02b5b…ded8) was committed before the composition-adjusted analysis and the exploratory background analyses. Four later amendments (A2–A5) cover post hoc analyses and are described below. The plan and amendments A1–A4 were not registered or posted publicly before the analyses were run, so readers cannot verify their timing independently. The words \"planned\" and \"post hoc\" in this article therefore describe the authors' own record. Amendment A5, which covers the analyses requested in peer review, was pushed with its hash to the public repository before those analyses were run. Deviations and exploratory additions were logged with dates and are identified as such below.")
setl(70, body[69] + " Swedish clinical practice defines ER positivity as at least 10% stained tumour cells [@24]. The classifier-training set of the source study was scored at 1% or more, and that study reports similar results for the present cohort at the 10% cut-off [@21]. The cut-off behind the deposited binary field is not stated in the GEO record. The IHC ER-negative group analysed here may therefore include ER-low tumours (1–9% staining) as well as ER-zero tumours.")
setl(76, "The ESR1 axis was the log2 expression of ESR1. The primary ER-activity score was a single-sample rank score [@53]. Within each sample, genes with a median log2 expression above 0 across unique tumours (13,750 genes) were ranked and the ranks scaled to 0–1. The score was the mean scaled rank of the genes in the MSigDB Hallmark Estrogen Response Early and Late sets (v7.0) [@54], with ESR1 removed so that ESR1 itself does not contribute to the activity score (276 genes). The two axes are not statistically independent (Section 3.4). Planned secondary scores were the same rank score for the Early set only (188 genes) and the Late set only (183 genes), and the mean per-gene z-score of five canonical ER targets (PGR, GREB1, TFF1, PDZK1, MYB).")
setl(78, "A tumour was \"high\" on an axis if its value was at or above the 5th percentile of the same measure among IHC ER-positive tumours. The 5th percentile was written into the analysis plan before any score was computed, as a conventional lower bound of the reference distribution. It was not tuned against any count or outcome, and it is arbitrary. The plan named the 1st and 10th percentiles as sensitivity thresholds. \"Low\" means below the reference threshold, not absent. IHC ER-negative tumours were assigned to four groups: hidden ER activity (HEA; ESR1 high, activity high), silent ESR1 (ESR1 high, activity low), activity without ESR1 (ESR1 low, activity high) and concordant ER-negative (ESR1 low, activity low; that is, negative by IHC and by both transcriptomic measures).\n\nThroughout this article, HEA means an IHC ER-negative tumour whose ESR1 expression and activity score are both at or above their reference thresholds. HEA is a descriptive transcriptomic label. It is not a measurement of ER protein or of functional ER signalling.\n\nThree kinds of comparator definition were used. The first keeps the construct and changes the signature: HEA with each secondary score in place of the primary score. The second is ESR1 high alone. The third is the pair of RNA-based ER classifiers deposited with GSE96058 [@21]. The single-gene classifier (SGC) is an ESR1 expression threshold that was chosen to maximise concordance with consensus IHC in a separate training set of 405 tumours. The multigene classifier (MGC) is a nearest-shrunken-centroid model trained on the 5000 most variable genes with the same labels; 459 genes carry non-zero weight. Both were built to predict IHC ER status, not to identify HEA, so they are different constructs from the joint definition.")
setl(80, "### 2.4. Planned Analyses")
setl(82, "The analyses in the plan were as follows.")
setl(85, "2. **Repeatability of the measurements** across the 136 replicate pairs, 36 of them sequenced on different platforms. This used the intraclass correlation coefficient (ICC; two-way, absolute agreement, single measure) with bootstrap 95% CIs (2000 resamples of pairs), together with percentage agreement and Cohen's κ for high/low calls.")
setl(90, "7. **A model planned as a technical-only negative control.** This was an L2-penalised logistic regression predicting the HEA call from two kinds of feature: processing metadata (sequencing platform and library tokens from the SCAN-B sample identifiers) and summaries derived from the expression matrix (the fraction of genes above the expression floor, median ribosomal-protein gene expression and mean expression across all genes). Performance was estimated by nested cross-validation (outer stratified 5-fold repeated 20 times; inner 5-fold tuning of the penalty). A ridge regression for the continuous activity score was fitted in the same way. In the submitted version, features were standardised on each outer training fold before the inner tuning. In this revision the penalty was tuned by an inner grid search over a pipeline, so that standardisation is fitted inside each inner training fold (amendment A5). All values reported here come from the corrected procedure unless marked.")
setl(91, "8. **A check for a normal-tissue-like signal:** the proportion of PAM50 Normal-like tumours, and a normal/adipose proxy (mean z-score of ADIPOQ, PLIN1, LEP and CIDEA), compared between HEA and concordant ER-negative tumours.")
setl(94, "PAM50 calls were taken as deposited [@21,@55,@56]. The plan specified a mitochondrial-read feature for analysis 7, but the deposited matrix contains no mitochondrially encoded genes, so this feature was dropped (logged before any model was fitted). After the model of analysis 7 gave an AUC above 0.5, four exploratory checks were added: a label-permutation null (200 permutations), a refit excluding PAM50 Normal-like tumours, univariate AUCs of each feature, and the association of mean expression with subtype.")
setl(96, "Outcome data were reported only as counts per group: patients, deaths, median follow-up (reverse Kaplan–Meier) and treatment. Hazard ratios and survival comparisons were not computed, as planned, because the groups were too small to be informative.")
setl(100, body[99] + " These scores are indirect. They index stromal and immune signal, not the fraction of tumour cells, and they do not measure normal epithelium.")
setl(106, body[105].replace("left every pre-specified analysis, threshold and group unchanged", "left every planned analysis, threshold and group unchanged"))
setl(109, "- **Stability near the thresholds.** A value was defined as near-threshold when it lay within two replicate-derived technical standard deviations (SDs) of its threshold. One SD was 0.266 log2 units for ESR1 and 0.0022 for the activity score, so the zone was ±0.53 log2 units and ±0.0044. Call agreement in replicate pairs was compared inside and outside this zone, and reclassification probabilities were summarised for near-threshold IHC ER-negative tumours.")
setl(110, body[109].replace("**Splitting the technical-only model.** The technical-only model was refitted", "**Splitting the model of analysis 7 by component.** The model was refitted"))
setl(121, "- **Thresholds.** Thresholds were re-anchored to the 5th percentile (1st and 10th as alternatives) of each measure among the cohort's own IHC ER-positive tumours. SCAN-B thresholds were not transferred, because the platforms differ. The external analysis therefore evaluates a cohort-relative procedure. It does not test the transport of a fixed classifier.")
_x = "including the single-gene ESR1 call deposited with the series"; assert body[121].count(_x) == 1
setl(122, body[121].replace(_x, _x + " (taken as deposited by the source study)"))
setl(123, body[122] + " The threefold rule had no external justification. It is reported as written, but the interpretation does not rely on it.")
A5TXT = f"""### 2.8. Analyses Requested in Peer Review (Amendment A5)

The reviewers of the submitted version requested further analyses. They were specified in a fifth amendment (A5; SHA-256 97831068…01e6; 24 November 2026, 22:34 UTC), which was pushed to the public repository before any of them was run. All are post hoc. No pass or fail rule was attached to them, and an interval for a difference that contains zero is not read as equivalence. Full results are in Table S2.

- **Observed agreement of the joint call.** For all 136 replicate pairs, of any IHC status, agreement and Cohen's κ of the joint \"both high\" call; and the same for pairs whose original library lay inside the range of the 20 HEA tumours on both axes.
- **The model of analysis 7 by feature type.** The model was fitted with all features, with processing metadata only, and with expression-derived summaries only, for the HEA call, ESR1-high, activity-high, the composition-adjusted HEA call and the continuous activity score, using the corrected cross-validation.
- **Bounds for missing IHC ER status.** HEA prevalence was recomputed under two extreme assumptions about the 200 tumours without an ER result: that every such tumour above both thresholds was ER-positive and every other one ER-negative; and the reverse.
- **Common gene universe and matched reference group.** Both cohorts were restricted to the genes present in both (the SCAN-B ranking background and the GSE25066 gene table), ranks were recomputed, and one identical signature gene list was used. For the comparison with GSE25066, which is HER2-negative by design, the SCAN-B thresholds were taken from HER2-negative IHC ER-positive tumours.
- **Operating thresholds and threshold uncertainty.** The primary definition was applied at the 1st, 2.5th, 5th, 7.5th and 10th percentiles in both cohorts. The IHC ER-positive reference was resampled with replacement (2000 times) to give intervals for the thresholds and for the HEA count among the fixed IHC ER-negative tumours; resampling both groups gave an interval for prevalence that includes threshold uncertainty.
- **Dependence between the two axes.** Spearman correlation between ESR1 and the activity score, with bootstrap 95% CIs.
- **Reclassification with uncertain thresholds and noise.** The simulations of analysis 3 and of amendment A3 were repeated inside a bootstrap (500 resamples, 2000 draws each) in which the replicate pairs and the IHC ER-positive reference were resampled, so that the technical SDs, their correlation and the thresholds were re-estimated each time.
- **Two-group bootstrap** for the difference in the normal/adipose proxy, replacing an interval in which only the HEA group had been resampled.
"""
setl(125, A5TXT.rstrip("\n") + "\n")
dele(126, 145)
setl(146, "### 2.9. Statistics, Software and Reproducibility")
setl(150, "The GSE25066 series matrix and the full GSE96058 expression file were downloaded directly from GEO. The scripts are included in the code repository.")
setl(152, "Code, the hashed analysis plan, the five amendments and the deviations log are available at github.com/MohannadBanat/er-negative-hidden-er-activity and archived on Zenodo (https://doi.org/10.5281/zenodo.24039825).")
setl(154, "### 2.10. Use of Generative AI")
setl(156, "The authors chose the research question, the datasets and the rules for analysis and reporting. They directed each step of the work, and reviewed and approved the results, figures and text before they were used. The analyses added after co-author review were requested by the authors; those added in revision were requested by the reviewers. Claude (Anthropic; models claude-opus-5-5 and claude-fable-5-2) was used as a tool under the authors' direction for the following tasks:\n\n- searching the literature;\n- writing and running the analysis code to the authors' specifications;\n- producing the figures;\n- drafting text, which the authors reviewed and edited;\n- in revision, checking the reviewers' statements against the code, running the analyses the reviewers requested, and drafting the revised text and the responses, which the authors reviewed and edited.\n\nThe authors take full responsibility for the content.")
dele(157, 161)

# ---- Results
tb = S5["threshold_bootstrap"]; gb = G5["threshold_bootstrap"]
setl(167, body[166] + f"\n\nThe Wilson interval treats the thresholds as known. They are estimates. When the IHC ER-positive reference was resampled (amendment A5), the 95% interval was {tb['ESR1'][0]:.2f}–{tb['ESR1'][1]:.2f} for the ESR1 threshold and {tb['activity'][0]:.3f}–{tb['activity'][1]:.3f} for the activity threshold, and the HEA count among the 241 tumours was {int(tb['HEA_count_fixed_negatives'][0])}–{int(tb['HEA_count_fixed_negatives'][1])}. With the IHC ER-negative tumours resampled as well, the interval for prevalence was {f1(tb['prevalence_combined_interval'][0])}–{f1(tb['prevalence_combined_interval'][1])}%.")
pr = R1["pairs_in_HEA_range"]; c7, t7 = R7["constant"], R7["tertile"]
setl(200, "### 3.2. Repeatability of the Measurements and Stability of the Calls")
setl(202, f"Three kinds of evidence need to be kept apart.\n\n**Observed repeatability of the measurements.** Both axes were almost perfectly repeatable on re-sequencing across their full range (Table 3; Figure S1). The ICC was 0.991 for ESR1 and 0.997 for the activity score across all 136 replicate pairs, and 0.996 and 0.999 across the 36 cross-platform pairs.\n\n**Observed agreement of calls in replicate pairs.** High/low calls on each axis agreed in 98.5% and 97.8% of pairs (Table 3). The joint \"both high\" call agreed in {R1['pairs'] - R1['discordant']} of {R1['pairs']} pairs (κ {R1['kappa']:.2f}, 95% CI {R1['kappa_ci'][0]:.2f}–{R1['kappa_ci'][1]:.2f}; amendment A5). In all, {pr['n']} pairs lay inside the range of the 20 HEA tumours on both axes, and all {pr['agree_n']} were both-high in both libraries. However, {pr['ihc_er_status_of_originals'].get('1', 0)} of them were IHC ER-positive tumours and the other had missing ER status. Only {R1['neg_pairs_n']} replicate pairs came from IHC ER-negative tumours (10 concordant ER-negative, 3 activity without ESR1). All 13 kept their group, but none was an HEA tumour. No HEA call was therefore re-measured directly.")
setl(204, f"**Simulated stability of the 20 HEA calls.** The replicate-derived technical SD was 0.27 log2 units for ESR1 and 0.0022 for the activity score. On simulated re-measurement, 0.82 of the 20 HEA calls were expected to change, and 18 of 20 had a reclassification probability below 10%. The two unstable calls lay at the ESR1 threshold and were both PAM50 Normal-like. The simulation estimates the probability that a call changes when the same RNA is measured again, given the observed values and additive Gaussian technical error. It does not include sampling or biological variation within a tumour. When the replicate pairs and the IHC ER-positive reference were resampled (amendment A5), so that the SDs, their correlation and the thresholds were re-estimated, the number of HEA tumours with a reclassification probability below 10% was {int(c7['robust_lt10'][0])}–{int(c7['robust_lt10'][1])} (95% interval; lowest value {c7['robust_lt10_min_max'][0]} in 500 resamples), and the expected number of changed calls was {c7['expected_flips_20'][0]:.2f}–{c7['expected_flips_20'][1]:.2f}. The expression-dependent noise model gave {int(t7['robust_lt10'][0])}–{int(t7['robust_lt10'][1])} and {t7['expected_flips_20'][0]:.2f}–{t7['expected_flips_20'][1]:.2f}.")
sc_, gc_ = S5["counts"], G5["counts"]
T4 = ["**Table 4.** HEA count under the primary definition at each threshold percentile of the IHC ER-positive reference, and the uncertainty that comes from estimating the thresholds (amendment A5; post hoc except the 1st, 5th and 10th percentiles in SCAN-B). Values are n (%; Wilson 95% CI) unless stated.", "",
      "| Threshold | SCAN-B (n = 241) | GSE25066 (n = 205) |", "| --- | --- | --- |"]
for p, lab in [("1", "1st percentile"), ("2.5", "2.5th percentile"), ("5", "5th percentile (primary)"), ("7.5", "7.5th percentile"), ("10", "10th percentile")]:
    T4.append(f"| {lab} | {knci(sc_[p])} | {knci(gc_[p])} |")
T4 += [f"| ESR1 threshold, 95% interval, reference resampled | {tb['ESR1'][0]:.2f}–{tb['ESR1'][1]:.2f} | {gb['ESR1'][0]:.2f}–{gb['ESR1'][1]:.2f} |",
       f"| HEA count at the 5th percentile, 95% interval, reference resampled | {int(tb['HEA_count_fixed_negatives'][0])}–{int(tb['HEA_count_fixed_negatives'][1])} | {int(gb['HEA_count_fixed_negatives'][0])}–{int(round(gb['HEA_count_fixed_negatives'][1]))} |",
       f"| HEA prevalence at the 5th percentile, 95% interval, both groups resampled | {f1(tb['prevalence_combined_interval'][0])}–{f1(tb['prevalence_combined_interval'][1])}% | {f1(gb['prevalence_combined_interval'][0])}–{f1(gb['prevalence_combined_interval'][1])}% |"]
fold_s = sc_["2.5"][0] / sc_["10"][0]; fold_g = gc_["2.5"][0] / gc_["10"][0]
setl(216, "Prevalence changed far more with the definition than with re-measurement (Figure 2; Table 4). Changes of threshold within one definition are reported separately from differences between definitions that target different things.")
setl(218, f"- **Threshold, same definition.** The threshold mattered most. Between the 2.5th and 10th percentiles the HEA count fell from {kn(sc_['2.5'])} to {kn(sc_['10'])}, a {fold_s:.1f}-fold range, with {kn(sc_['5'])} at the planned 5th percentile and {kn(sc_['7.5'])} at the 7.5th. At the 1st percentile it was {kn(sc_['1'])}; that threshold lies inside the low-ESR1 tail of the IHC ER-positive group and is reported separately.")
setl(219, "- **Same construct, different signature.** The choice of activity score mattered little. HEA from the primary score agreed with HEA from the Early set (κ 0.95, 95% CI 0.85–1.00), the Late set (κ 0.97, 0.91–1.00) and the canonical targets (κ 0.92, 0.81–1.00); the counts were 20, 21 and 21.")
setl(220, "- **Different constructs.** ESR1 high alone identified 23 tumours (9.5%). The two deposited RNA classifiers called 5.0% (MGC, 12/241) and 24.9% (SGC, 60/241) of IHC ER-negative tumours ER-positive, and agreed poorly with each other (κ 0.27, 0.15–0.41). HEA agreed moderately with MGC (κ 0.73, 0.53–0.89) and weakly with SGC (κ 0.43, 0.28–0.55). All 12 MGC-positive tumours were within the HEA group, and 19 tumours were positive under the primary score, the canonical-target score and the SGC together. These classifiers were built to predict IHC ER status, so their disagreement with the HEA call reflects a different target as well as a different threshold.")
setl(223, "&#91;image: Figure 2. Proportion of IHC ER-negative tumours (n = 241) called ER-active under each definition, with Wilson 95% CIs. Definitions are grouped by the kind of change: the threshold percentile within the primary definition; the same construct with a different signature; and different constructs. Percentiles are percentiles of each measure among IHC ER-positive tumours.\\]" + "\n\n" + "\n".join(T4))
setl(227, "PAM50 subtype is assigned from gene expression and does not use the IHC result, so an IHC ER-negative tumour can carry any PAM50 subtype, including a luminal one. The HEA group was heterogeneous by this classification (Figure 3; Table 2).")
setl(230, f"- **Normal-like samples.** Six HEA tumours were PAM50 Normal-like, against 2 of 160 concordant ER-negative tumours (odds ratio 33.9, 95% CI 5.2–356). The normal/adipose proxy was higher in HEA (Hodges–Lehmann shift {R8['HL_shift']:.2f} SD; 95% CI {R8['ci_two_group_bootstrap'][0]:.2f}–{R8['ci_two_group_bootstrap'][1]:.2f}, both groups resampled).")
rs, rg = R6["scanb"], R6["gse25066"]
setl(231, f"- **Activity without ESR1.** This group was dominated by PAM50 HER2-enriched tumours (38/58) with high AR and FOXA1 expression (medians 4.00 and 5.84 log2 units, against 0.55 and 0.72 in concordant ER-negative tumours). The pattern resembles the LAR/molecular apocrine phenotype described by others [@27,@29,@31]. AR activity was not measured.\n\nThe two axes of the definition were correlated. Among IHC ER-negative tumours the Spearman correlation between ESR1 and the activity score was {rs['er_negative']['rho']:.2f} (95% CI {rs['er_negative']['ci'][0]:.2f}–{rs['er_negative']['ci'][1]:.2f}), and among IHC ER-positive tumours it was {rs['er_positive']['rho']:.2f} ({rs['er_positive']['ci'][0]:.2f}–{rs['er_positive']['ci'][1]:.2f}; amendment A5). Removing ESR1 from the signature therefore does not make the two criteria independent pieces of evidence.")
setl(235, "### 3.5. Expression-Summary and Processing-Metadata Model, and Composition Adjustment")
setl(237, f"The model planned as a technical-only negative control predicted the HEA call better than expected by chance (Table 5). It did not predict the continuous activity score. The corrected cross-validation changed the submitted values by at most 0.02.")
setl(239, f"Split by feature type (amendment A5), the three summaries derived from the expression matrix reproduced the full model (AUC {aucr('HEA','expression_derived_only')}). Processing metadata alone, that is platform and library tokens, predicted the call weakly ({aucr('HEA','metadata_only')}), and platform alone did not (univariate AUC 0.47). The strongest single feature was mean whole-transcriptome expression (AUC 0.76), which correlated with the normal/adipose proxy (Spearman ρ 0.36) but only weakly with tumour subtype (luminal versus basal AUC 0.57–0.58). Mean expression, the fraction of genes detected and ribosomal-protein expression are computed from the same matrix as the HEA call and can reflect tumour biology and cellular composition. Their predictive value therefore does not identify a technical cause.")
setl(241, f"Adjusting both axes for stromal score, immune score and the normal/adipose proxy left the HEA group largely unchanged: 22 tumours (9.1%, 6.1–13.4), of which 18 were retained from the original 20, including five Normal-like tumours. The AUC of the full model against the adjusted call was {auc('HEA_composition_adjusted','all')}. HEA tumours did not have higher stromal scores than concordant ER-negative tumours (Hodges–Lehmann shift −46, 95% CI −383 to 241). Their immune scores were lower (−611, −1041 to −135).")
r2a = R2["r2_activity_score"]["all"]
T5 = ["**Table 5.** Model planned as a technical-only negative control, and composition adjustment. AUCs are means over 20 repeats of nested cross-validation, with the range across repeats.", "",
      "| Analysis | Result | Status |", "| --- | --- | --- |",
      f"| All features, HEA call | AUC {aucr('HEA','all')} | Planned; corrected cross-validation (A5) |",
      f"| All features, continuous activity score | R² {r2a['mean']:.2f} ({r2a['p2.5_97.5'][0]:.2f} to {r2a['p2.5_97.5'][1]:.2f}) | Planned; corrected cross-validation (A5) |",
      f"| Processing metadata only, HEA call | AUC {aucr('HEA','metadata_only')} | Amendment A5 |",
      f"| Expression-derived summaries only, HEA call | AUC {aucr('HEA','expression_derived_only')} | Amendment A5 |",
      "| Label-permutation null, 200 permutations | Observed 0.68 vs. null mean 0.49 (95th percentile 0.60); p = 0.010 | Exploratory; original cross-validation |",
      "| Refit excluding PAM50 Normal-like tumours | AUC 0.69 (14 HEA among 227) | Exploratory; original cross-validation |",
      "| Univariate AUC: mean expression; fraction detected; ribosomal-protein median; platform | 0.76; 0.67; 0.61; 0.47 | Exploratory |",
      "| Composition-adjusted HEA (stromal, immune, adipose) | 22/241 (9.1%); 18 of the original 20 retained | Amendment A1 |",
      f"| All features, composition-adjusted call | AUC {aucr('HEA_composition_adjusted','all')} | Amendment A1; corrected cross-validation (A5) |"]
setl(243, "\n".join(T5)); dele(244, 253)
setl(257, "As planned, outcomes were reported only as counts. In the HEA group, 19 of 20 patients received chemotherapy, 1 received endocrine therapy and none died during a median follow-up of 3.9 years. In comparison, 23 of 160 concordant ER-negative patients and 11 of 58 with activity without ESR1 died. These numbers are small, follow-up is short and no comparison was made. They do not support any inference about prognosis or endocrine benefit in the HEA group, in either direction.")
setl(259, "### 3.7. Post Hoc Checks (Amendments A2 and A3)")
setl(261, "All five checks were exploratory; full results are given in Table S1, and the related results of amendment A5 in Table S2.")
setl(265, f"- **Model of analysis 7 by component.** The full feature set predicted ESR1-high (mean AUC {aucr('ESR1_high','all')}) but not activity-high ({aucr('activity_high','all')}); the submitted values, before the correction of the cross-validation, were 0.66 and 0.52. The rule stated in amendment A2 was met for ESR1-high only. As with the HEA call, the prediction came from the expression-derived summaries ({auc('ESR1_high','expression_derived_only')}) and not from processing metadata ({auc('ESR1_high','metadata_only')}). This result therefore does not locate a technical artefact on the ESR1 axis (amendment A5).")
setl(267, body[266] + f" Under the two extreme assumptions about these 200 tumours (Section 2.8), HEA prevalence among IHC ER-negative tumours would lie between {f1(R3['lower_bound'][2])}% ({R3['lower_bound'][0]}/{R3['lower_bound'][1]}) and {f1(R3['upper_bound'][2])}% ({R3['upper_bound'][0]}/{R3['upper_bound'][1]}).")
b5 = R4["by_percentile"]["5"]; b1 = R4["by_percentile"]["1"]; b10 = R4["by_percentile"]["10"]; d2 = lambda b: f"{f1(b['diff_gse_minus_scanb'][0])} points, {f1(b['diff_gse_minus_scanb'][1])}–{f1(b['diff_gse_minus_scanb'][2])}"; d = lambda b: f"{f1(b['diff_gse_minus_scanb'][0])} points ({f1(b['diff_gse_minus_scanb'][1])}–{f1(b['diff_gse_minus_scanb'][2])})"
setl(271, f"In GSE25066, the 5th-percentile ESR1 threshold among IHC ER-positive tumours was 9.34 log2 units. Among the 205 IHC ER-negative tumours, 39 were called HEA (19.0%, 95% CI 14.2–24.9; Table 6). The thresholds rest on 297 reference tumours and are imprecise: when that reference was resampled, the ESR1 threshold was {gb['ESR1'][0]:.2f}–{gb['ESR1'][1]:.2f} and the HEA count {int(gb['HEA_count_fixed_negatives'][0])}–{int(round(gb['HEA_count_fixed_negatives'][1]))} (95% intervals; Table 4). The three decision rules of amendment A4 are reported below as they were written, together with the analyses of amendment A5.")
setl(273, f"- **Prevalence: higher than in SCAN-B.** HEA prevalence was 12.4 percentage points higher than in the SCAN-B HER2-negative stratum (95% CI 5.5–19.0) and 10.7 points higher than in all SCAN-B IHC ER-negative tumours (4.4–17.3). By the rule of amendment A4 it was not consistent with SCAN-B. The difference remained on a common universe of {R4['common_universe']} genes ({R4['common_signature_genes']} signature genes) with the SCAN-B thresholds taken from HER2-negative IHC ER-positive tumours (n = {R4['scanb_reference_HER2neg_ERpos']}): HEA was called in {b5['scanb'][0]} of {b5['scanb'][1]} SCAN-B tumours ({f1(b5['scanb'][2])}%, {f1(b5['scanb'][3])}–{f1(b5['scanb'][4])}) and in {b5['gse25066'][0]} of {b5['gse25066'][1]} GSE25066 tumours ({f1(b5['gse25066'][2])}%, {f1(b5['gse25066'][3])}–{f1(b5['gse25066'][4])}), a difference of {d(b5)}. It was also present at the 1st percentile ({d2(b1)}) and the 10th ({d2(b10)}). The common-universe call agreed with the original call at κ {R4['kappa_common_vs_original_call']['scanb']:.2f} in SCAN-B and {R4['kappa_common_vs_original_call']['gse25066']:.2f} in GSE25066. The activity-without-ESR1 group was also larger in GSE25066 (37.6% against 24.1%), and the concordant ER-negative group was smaller (37.1% against 66.4%).")
setl(274, f"- **Dependence on definition: present in both cohorts.** Between the 2.5th and 10th percentiles the HEA count fell from {kn(gc_['2.5'])} to {kn(gc_['10'])}, a {fold_g:.1f}-fold range; at the 1st percentile it was {kn(gc_['1'])} (Table 4). The threefold rule of amendment A4 was met, but that rule was arbitrary. The single-gene ESR1 call deposited with the series classified 25 IHC ER-negative tumours (12.2%) as ESR1-positive; its agreement with the primary HEA call was κ 0.67. As in SCAN-B, the alternative activity scores changed the count little (39–43), and the threshold percentile changed it most.")
setl(275, f"- **Composition: partly similar.** The first condition of amendment A4 was met: 20 of the 39 HEA tumours were PAM50 luminal (10) or Normal-like (10), against 3 of 76 concordant ER-negative tumours (none luminal, 3 Normal-like). However, 16 HEA tumours (41%) were Basal-like, against 2 of 20 in SCAN-B. The second condition was not met: AR expression was not clearly higher in the activity-without-ESR1 group than in the concordant ER-negative group (medians 7.85 and 7.73 log2 units; rank-biserial correlation 0.14; p = 0.13), and FOXA1 gave a similar result (p = 0.19). Only 13 of 77 tumours in this group were PAM50 HER2-enriched, against 38 of 58 in SCAN-B. By the rule, composition was not replicated in full. ESR1 and the activity score were correlated among IHC ER-negative tumours here too (ρ {rg['er_negative']['rho']:.2f}, {rg['er_negative']['ci'][0]:.2f}–{rg['er_negative']['ci'][1]:.2f}).")
setl(279, body[278].replace("**Table 5.**", "**Table 6.**"))
dele(304, 344)

# ---- Discussion
setl(347, f"In a population-based cohort of 241 IHC ER-negative breast cancers, a transcriptomic hidden-ER-activity label was carried by about 1 in 12 tumours. The two measurements behind the label were highly repeatable on re-sequencing. The label was much less stable. Its count changed {fold_s:.1f}-fold between the 2.5th and 10th percentile thresholds, and in an external microarray cohort it was more than twice as common (19%). The tumours it captured were mixed: tumours with a luminal expression profile despite a negative IHC result, and samples with a normal-breast-like profile. A neighbouring group showed oestrogen-response gene expression without ESR1, together with high AR and FOXA1 expression in SCAN-B. No outcome, protein-level or functional data were available to validate the label.\n\nThis study adds an audit to earlier work, not a new biological finding. Brueffer et al. showed that RNA-sequencing classifiers reproduce IHC ER status in SCAN-B and that discordant cases exist in both directions [@21]. Kimbung et al. described the transcriptional heterogeneity of ER-low and ER-zero tumours in a larger SCAN-B series [@13]. Neither study examined the stability of the IHC-negative, RNA-positive label itself. The present analysis establishes four things about that label: the repeatability of its two measurements in replicate libraries; the size of the change in its count across thresholds and across constructs; the uncertainty contributed by estimating the thresholds; and its dependence on the cohort under a cohort-relative procedure. All four are descriptive. The findings on composition are associations in bulk expression data and are stated as hypotheses.")
setl(349, f"The central finding is that the repeatability of the measurements and the stability of the classification differ. The intraclass correlations of 0.99 or above, including across platforms, show that the RNA-seq measurements themselves are not the problem. This agrees with other reproducibility studies. PAM50 calls agreed in 90% of technical replicates [@25], and mRNA-based ESR1 testing was concordant across five European laboratories [@16]. Both studies located the residual disagreement elsewhere: in spatial heterogeneity within the tumour [@25] and in results close to assay cut-offs [@16]. The evidence for the HEA calls themselves is weaker than the evidence for the measurements. The joint call agreed in 135 of 136 replicate pairs, but the pairs that were high on both axes were almost all IHC ER-positive tumours, and no IHC ER-negative HEA tumour was sequenced twice. For the 20 HEA calls there is only a simulation, which assumes Gaussian technical error and leaves out sampling within the tumour. Under it, {int(c7['robust_lt10'][0])}–{int(c7['robust_lt10'][1])} of the 20 calls were stable once the uncertainty in the thresholds and in the noise estimates was included. Disagreement arose where the line is drawn: in a post hoc check, every replicate disagreement on the activity call occurred within two technical SDs of its threshold. Measurement noise was larger at low ESR1 expression, but allowing for this left the HEA calls as robust as before; it mainly added uncertainty for tumours with low ESR1 expression that were not called HEA. Sampling adds a further layer that a single specimen cannot capture: in SCAN-B, almost half of tumours called ER-negative by gene expression on the core biopsy were ER-positive on the surgical specimen [@26].\n\nThe threshold was the largest single influence on the count. The 5th percentile was fixed in advance, but it is arbitrary. Between the 2.5th and 10th percentiles the count varied {fold_s:.1f}-fold in SCAN-B and {fold_g:.1f}-fold in GSE25066. At the 1st percentile of IHC ER-positive tumours the call is not interpretable, because the IHC ER-positive group itself contains tumours with low ESR1, as the Basal-like ER-positive SCAN-B tumours illustrate [@24]. The thresholds are also estimates, and the usual confidence interval for prevalence ignores this; with the reference resampled, the interval widened to {f1(tb['prevalence_combined_interval'][0])}–{f1(tb['prevalence_combined_interval'][1])}% in SCAN-B and {f1(gb['prevalence_combined_interval'][0])}–{f1(gb['prevalence_combined_interval'][1])}% in GSE25066. A joint definition has two cut-offs. Tools built to explore two-dimensional cut-offs for pairs of genomic predictors show how strongly subgroup membership can depend on both [@Cheng], and work on data-driven cut-off selection shows that a chosen cut-off needs to be evaluated in separate data [@Majd]. Differences between constructs are a separate matter. The two classifiers deposited with GSE96058 were built to predict IHC ER status, and they agree with each other only at κ 0.27 among IHC ER-negative tumours. Any study reporting \"ER-positive by RNA, ER-negative by IHC\" tumours should therefore report the threshold, its anchor and the sensitivity of the count to both. Anchoring RNA thresholds to IHC, as we did, is the approach also taken by pan-tumour RNA-seq biomarker studies [@15].")
setl(351, body[350] + " Their ER-zero group was defined from the staining percentage, which the public deposit does not provide.")
setl(353, f"The external cohort gave a higher figure. With the same definition and thresholds re-anchored to its own IHC ER-positive tumours, 19.0% of IHC ER-negative tumours in GSE25066 were called HEA, against 6.7% of HER2-negative tumours in SCAN-B. The difference remained on a common gene set with matched reference groups ({f1(b5['gse25066'][2])}% against {f1(b5['scanb'][2])}%). We did not predict this. The comparison has limits. Thresholds were re-estimated in each cohort, so the analysis tests a cohort-relative procedure and not a fixed classifier, which the change of platform does not allow. The GSE25066 thresholds rest on 297 reference tumours and are imprecise. The two cohorts may also not define \"IHC ER-negative\" in the same way. Swedish practice uses a 10% cut-off [@24], and the cut-off behind the deposited SCAN-B field is not stated [@21], so the SCAN-B group may include ER-low tumours. The GSE25066 source study treated any nuclear ER immunostaining as grounds for endocrine therapy [@47], although its deposited ER field is binary and its exact definition is not given. A lower cut-off in GSE25066 would be expected to leave fewer ER-expressing tumours in its ER-negative group, not more, so this difference does not explain the excess; it does mean that the two groups are not the same population. GSE25066 is also a multi-centre neoadjuvant series of pre-treatment fine-needle aspirates and core biopsies, which contain less tissue than the surgical specimens of a population-based cohort, and its ESR1 values come from a single microarray probe set. The data cannot separate these explanations. The external validation is also asymmetric. GSE25066 has no technical replicates and no processing variables, so it could test prevalence, dependence on definition and composition, but not the repeatability of the measurements or the model of Section 3.5. Whatever the cause, the practical conclusion is the same as for the threshold: a prevalence of \"hidden ER activity\" is a property of the definition, the platform and the cohort together, and a single figure should not be carried from one setting to another. The figure is of the same order as the 16% overall subtype discordance between transcriptomic classification and IHC in the Copenhagen cohort [@20]. It is likewise consistent with the moderate agreement between IHC surrogates and PAM50 in other Swedish cohorts [@19], given that single-marker ER concordance between IHC and expression can exceed 95% [@16,@18].")
setl(355, f"The composition of the HEA group suggests hypotheses, not mechanisms. About half of the group consisted of luminal A/B tumours whose ESR1 expression lay in the middle of the IHC ER-positive range. These could reflect false-negative staining, ER-low tumours recorded as negative under a 10% cut-off, sampling of an ER-heterogeneous tumour [@25,@34] or registry error, and the deposited data cannot distinguish them. In Copenhagen, subtype–IHC discordance was prognostically relevant among IHC-luminal patients [@20], so discordant tumours cannot simply be assumed to be noise, even if they are few. A further third were PAM50 Normal-like, sat at the ESR1 threshold and had a higher normal/adipose proxy. This pattern is compatible with admixed normal breast tissue, but neither the Normal-like label, which is itself contested [@36], nor an adipose-gene proxy identifies the cellular source of the ESR1 signal. Adjustment for stromal and immune scores did not remove these calls, and that adjustment is limited. The scores were used as continuous covariates and not as purity estimates, because the ESTIMATE purity formula was calibrated on another platform; they index stroma and immune cells and say nothing about normal epithelium, which deconvolution methods tend to misassign as cancer epithelium [@35]. Locating the signal would need a breast-specific purity estimator [@37], or single-cell-informed and spatial methods that assign expression to tissue compartments [@Dong]. Deconvolution of the bulk profiles against a single-cell reference is a further option, but its accuracy falls when the reference does not match the target cohort [@Thomo], and neither public deposit includes matched single-cell data. Finally, the larger \"activity without ESR1\" group was dominated in SCAN-B by HER2-enriched tumours with high AR and FOXA1 expression, which resembles the LAR/molecular apocrine entity [@27,@29,@31]. That entity is common enough to matter: about 11% of a neoadjuvant trial population [@30], and approximated by AR immunostaining [@28]. The link is an association. AR activity was not measured, Hallmark oestrogen-response expression does not by itself establish ER signalling, and AR acts differently in ER-negative than in ER-positive disease [@32]; the same scores are informative in ER-positive tumours [@33]. The association was not seen in GSE25066, a cohort selected for HER2-negative disease in which half of the HEA tumours were again luminal or Normal-like but two-fifths were Basal-like. The two axes of the definition are also correlated (ρ {rs['er_negative']['rho']:.2f} among IHC ER-negative tumours), so \"ESR1 high and activity high\" is less than two independent confirmations. The composition of these groups therefore varies between cohorts, and each of these explanations remains a hypothesis.")
setl(357, f"The model planned as a technical-only negative control needs a more careful reading than we gave it in the submitted version. It predicted the HEA call above chance (AUC {auc('HEA','all')}), and this persisted after composition adjustment and after removing Normal-like tumours. However, the prediction came from three summaries computed from the expression matrix itself. Processing metadata alone predicted the call only weakly ({auc('HEA','metadata_only')}), and platform did not. Mean expression, gene-detection rate and ribosomal-protein expression can carry tumour biology and cellular composition as well as RNA quality. The result shows that the call is associated with global properties of the expression profile. It does not show a technical cause, and our earlier statement that it placed an artefact on the ESR1 axis is withdrawn. We still recommend that studies of transcriptomic reclassification report such controls, with processing variables kept separate from expression-derived ones.")
dele(359, 360)
LIM = f"""- **No HEA tumour was measured twice.** The repeatability results concern the two measurements across their range and calls in replicate pairs that were almost all IHC ER-positive. The stability of the 20 HEA calls is a simulation result.
- **No functional or protein-level validation.** The study is entirely computational. HEA was not tested against quantitative ER protein, ER binding to chromatin, or the response to oestrogen or anti-oestrogens, and it is not evidence of functional ERα activity. Functional work in cell models, tumour explants or patient-derived organoids chosen for IHC-negative, RNA-positive status is the necessary next step.
- **ER cut-off and no ER percentage.** ER-zero and ER-low tumours could not be separated in either cohort, the cut-off behind the SCAN-B field is not stated, and the two cohorts may use different cut-offs. This matters because survival and molecular features change across the whole 1–59% range [@7], and because ER-low tumours could account for part of the apparent discordance.
- **External cohort.** The external cohort was added post hoc and differs from SCAN-B in platform, population, specimen type and IHC practice. Thresholds were re-estimated within it. It has no replicate pairs or processing variables, so the repeatability analysis and the model of Section 3.5 were tested in SCAN-B only. Its difference in prevalence cannot be assigned to any one of these factors.
- **Composition adjustment.** Stromal and immune scores were used as continuous covariates, not as purity estimates, and normal-epithelial content could not be measured. The description of the HEA group as a mixture rests on PAM50 labels and an adipose-gene proxy, not on a measurement of cell types.
- **Missing IHC ER status.** The 200 tumours without an IHC ER result resembled ER-negative tumours by PAM50 subtype, so missingness was not random and the analysed ER-negative set is probably incomplete. Their true ER status is unknown and could differ between tumours above and below the thresholds. Under extreme assumptions the prevalence would lie between {f1(R3['lower_bound'][2])}% and {f1(R3['upper_bound'][2])}%, so we cannot say that their exclusion had little effect.
- **No outcome inference.** Endocrine therapy was given to only 11 IHC ER-negative patients and to one HEA patient, with no deaths in the HEA group, so no predictive or prognostic inference is possible.
- **Analysis plan not publicly registered.** The plan and amendments A1–A4 were hashed internally. Their hashes, timestamps and the deviations log are released with the code, but their timing cannot be verified independently, so the distinction between planned and post hoc analyses rests on the authors' record. The analyses of amendments A2–A5 were added after the main results were known. Amendment A5 was made public before its analyses were run.
- **Exploratory background analyses.** The microRNA and cell-line analyses in Supplementary Note S1 do not test HEA tumours and are limited by small numbers and by the data types available."""
setl(363, LIM + "\n"); dele(364, 372)
setl(373, "These results bear on how such an assay result should be interpreted. They do not bear on how patients should be treated, because the study has no outcome data. The question is not academic: endocrine therapy may benefit some ER-low patients [@5,@6], and gene-expression ER status predicted tamoxifen benefit as well as IHC in a randomised trial [@17]. Both observations, however, concern tumours with measurable ER protein or clearly bimodal ESR1 expression. They do not extend to IHC ER-negative tumours labelled ER-active only by a transcriptomic score. Studies that propose such a label as a biomarker should establish that the definition is stable, show that it transfers between cohorts and platforms, report controls with processing variables kept separate from expression-derived ones, account for sample composition, and check whether the \"ER activity\" could be AR-related before claiming a clinically relevant subgroup. If such a subgroup is proposed, it will need prospective evaluation; adaptive designs that allow for uncertainty about a biomarker-defined subgroup are one option [@Zhang]. A discordant RNA result is a reason to re-examine the IHC, for example by repeat staining on a different block and quantitative reporting, as reviews of ER-low disease also recommend [@2,@3,@4]. For populations such as those in the Middle East and North Africa, where breast cancer often presents younger and at a more advanced stage [@44], cohorts with RNA, quantitative IHC and treatment data are needed to test whether an endocrine-responsive subset exists. Existing regional data on IHC–expression concordance and ESR1 methylation [@18,@46] are small.")
setl(377, "In IHC ER-negative breast cancer, a transcriptomic hidden-ER-activity label was carried by about 8% of tumours in a population-based RNA-sequencing cohort and by 19% in an external microarray cohort. The two measurements behind the label were highly repeatable, but the label depended on the threshold, the definition and the cohort, and the tumours it captured were heterogeneous. Whether individual HEA calls are stable was estimated by simulation only. The label is a descriptive transcriptomic finding. It should not be read as evidence of functional ER signalling or of endocrine sensitivity, neither of which this study examined. Its use as a biomarker would require quantitative IHC, functional validation, outcome data and evidence that a fixed definition transfers between cohorts.")
setl(381, "Figure S1: Technical replicate agreement for ESR1 and the ER-activity score (136 replicate pairs, 36 of them cross-platform); Figure S2: Paired tumour-minus-normal differences for five ESR1-targeting microRNAs in two TNBC datasets; Figure S3: Chromatin accessibility and expression at the ESR1 and AR loci in eight TNBC cell lines; Table S1: Post hoc checks requested during co-author review (amendments A2 and A3); Table S2: Analyses requested in peer review (amendment A5); Table S3: Datasets used for exploratory background; Table S4: ESR1-targeting microRNAs, tumour versus paired normal tissue; Table S5: Expression and accessibility in eight TNBC cell lines; Supplementary Note S1: Exploratory background on mechanisms of ER silencing (methods, results and references).")
setl(383, None)
setl(393, body[392].replace("the four amendments", "the five amendments"))
setl(395, body[394].replace("(Anthropic; model claude-opus-5-5) for literature searching, writing and running analysis code, producing figures and drafting text.", "(Anthropic; models claude-opus-5-5 and claude-fable-5-2), under their direction, for literature searching, writing and running analysis code, producing figures and drafting text, in the original version and in this revision, including the responses to the reviewers. The authors directed this work at each step."))

out = []
for n, x in enumerate(body, start=1):
    if n in NEW:
        if NEW[n] is not None: out.append(NEW[n])
    else: out.append(x)
txt = "\n".join(out)
txt = txt.replace("**Table 4.** Technical-only", "**Table 5.** Technical-only")
for a, b in [("Pre-Specified", "Planned"), ("pre-specified technical-only model", "model of analysis 7"), ("As pre-specified", "As planned"), ("as pre-specified", "as planned"), ("pre-specified", "planned"), ("Pre-specified", "Planned"),
             ("technical-only model", "model of analysis 7"), ("The technical features predicted", "The features predicted")]:
    txt = txt.replace(a, b)
txt = re.sub(r"\n{3,}", "\n\n", txt)

# ---------------------------------------------------------------- supplementary source
old = lambda a, b: "\n".join(body[a - 1:b])
t6 = old(314, 322).replace("**Table 6.**", "**Table S4.**"); t7_ = old(332, 343).replace("**Table 7.**", "**Table S5.**")
ts1 = open(TS1, encoding="utf8").read().strip().replace("(amendments A2 and A3; all exploratory).", "(amendments A2 and A3; all exploratory). The E7 values come from the original cross-validation; corrected values are in Table S2.")
rows = []
def row(a, b, c): rows.append(f"| {a} | {b} | {c} |")
row("Joint call in replicate pairs (Reviewer 1, comment 2)", "All 136 pairs: agreement; κ (95% CI)", f"{R1['pairs'] - R1['discordant']}/{R1['pairs']} ({f1(R1['agree'])}%); κ {R1['kappa']:.2f} ({R1['kappa_ci'][0]:.2f}–{R1['kappa_ci'][1]:.2f}); both-high in {R1['joint_both_high_orig']} originals and {R1['joint_both_high_repl']} replicates")
row("Joint call in replicate pairs", "Pairs inside the HEA range on both axes", f"{pr['n']} pairs ({pr['ihc_er_status_of_originals'].get('1', 0)} IHC ER-positive, {pr['n'] - pr['ihc_er_status_of_originals'].get('1', 0)} missing ER status); {pr['agree_n']}/{pr['n']} agree; all both-high")
row("Joint call in replicate pairs", "IHC ER-negative pairs", f"{R1['neg_pairs_n']} pairs; {R1['neg_pairs_HEA']} HEA")
for y, yl in [("HEA", "HEA call"), ("ESR1_high", "ESR1-high"), ("activity_high", "Activity-high"), ("HEA_composition_adjusted", "Composition-adjusted HEA call")]:
    row("Model by feature type (Reviewer 1, comments 3 and 8)", f"{yl} ({R2['auc'][y]['n_pos']} of 241): AUC, mean (range over 20 repeats)", f"all features {aucr(y, 'all')}; processing metadata only {aucr(y, 'metadata_only')}; expression-derived only {aucr(y, 'expression_derived_only')}")
rr = R2["r2_activity_score"]
row("Model by feature type", "Continuous activity score: R², mean (2.5th–97.5th percentile over repeats)", "; ".join(f"{lab} {rr[k]['mean']:.2f} ({rr[k]['p2.5_97.5'][0]:.2f} to {rr[k]['p2.5_97.5'][1]:.2f})" for k, lab in [("all", "all features"), ("metadata_only", "metadata only"), ("expression_derived_only", "expression-derived only")]))
row("Missing IHC ER status (Reviewer 1, comment 4)", f"Bounds for HEA prevalence ({R3['missing_n']} tumours missing; {R3['missing_both_high']} above both thresholds)", f"lower {R3['lower_bound'][0]}/{R3['lower_bound'][1]} ({f1(R3['lower_bound'][2])}%); observed 20/241 (8.3%); upper {R3['upper_bound'][0]}/{R3['upper_bound'][1]} ({f1(R3['upper_bound'][2])}%)")
row("Common gene universe (Reviewer 1, comment 5)", "Universe; signature; SCAN-B reference", f"{R4['common_universe']} genes; {R4['common_signature_genes']} signature genes; {R4['scanb_reference_HER2neg_ERpos']} HER2-negative IHC ER-positive tumours")
for p, lab in [("1", "1st"), ("5", "5th"), ("10", "10th")]:
    b = R4["by_percentile"][p]
    row("Common gene universe", f"HEA at the {lab} percentile: SCAN-B HER2-negative; GSE25066; difference (Newcombe 95% CI)", f"{knci(b['scanb'])} of {b['scanb'][1]}; {knci(b['gse25066'])} of {b['gse25066'][1]}; {d(b)}")
row("Common gene universe", "Agreement of the common-universe call with the original call (κ)", f"SCAN-B {R4['kappa_common_vs_original_call']['scanb']:.2f}; GSE25066 {R4['kappa_common_vs_original_call']['gse25066']:.2f}")
row("Common gene universe", "SCAN-B HER2-negative, common universe, reference = all IHC ER-positive tumours", f"{knci(R4['scanb_common_universe_all_ERpos_reference'])} of 165")
for k, lab, n_ in [("scanb", "SCAN-B", 241), ("gse25066", "GSE25066", 205)]:
    x = R5[k]; bt = x["threshold_bootstrap"]
    row("Thresholds (Reviewer 1, comment 6; Reviewer 3)", f"{lab}: HEA count at the 1st, 2.5th, 5th, 7.5th and 10th percentiles (n = {n_})", "; ".join(kn(x["counts"][p]) for p in ("1", "2.5", "5", "7.5", "10")))
    row("Thresholds", f"{lab}: reference resampled (2000 times), 95% intervals", f"ESR1 threshold {bt['ESR1'][0]:.2f}–{bt['ESR1'][1]:.2f}; activity threshold {bt['activity'][0]:.3f}–{bt['activity'][1]:.3f}; HEA count {int(bt['HEA_count_fixed_negatives'][0])}–{int(round(bt['HEA_count_fixed_negatives'][1]))} (minimum {bt['HEA_count_min_max'][0]}, maximum {bt['HEA_count_min_max'][1]}); prevalence with both groups resampled {f1(bt['prevalence_combined_interval'][0])}–{f1(bt['prevalence_combined_interval'][1])}%")
for k, lab in [("scanb", "SCAN-B"), ("gse25066", "GSE25066")]:
    x = R6[k]
    row("Dependence between axes (Reviewer 1, comment 7)", f"{lab}: Spearman ρ of ESR1 with the activity score (95% CI)", "; ".join(f"{l2} {x[g]['rho']:.2f} ({x[g]['ci'][0]:.2f}–{x[g]['ci'][1]:.2f}), n = {x[g]['n']}" for g, l2 in [("er_negative", "IHC ER-negative"), ("er_positive", "IHC ER-positive"), ("all", "all")]))
for mdl, lab in [("constant", "Constant SD"), ("tertile", "Expression-dependent SD (tertiles)")]:
    x = R7[mdl]
    row("Reclassification with uncertain thresholds and noise (Reviewer 1, comment 8)", f"{lab}: 95% intervals over 500 resamples", f"HEA tumours with probability <10%: {int(x['robust_lt10'][0])}–{int(x['robust_lt10'][1])} of 20 (minimum {x['robust_lt10_min_max'][0]}); expected changed HEA calls {x['expected_flips_20'][0]:.2f}–{x['expected_flips_20'][1]:.2f}; of the 20, still HEA under the resampled thresholds {int(x['still_HEA_under_boot_thresholds'][0])}–{int(x['still_HEA_under_boot_thresholds'][1])}")
row("Reclassification with uncertain thresholds and noise", "Noise parameters, 95% intervals", f"SD of ESR1 {R7['sd_ESR1_interval'][0]:.2f}–{R7['sd_ESR1_interval'][1]:.2f}; SD of activity score {R7['sd_activity_interval'][0]:.4f}–{R7['sd_activity_interval'][1]:.4f}; correlation {R7['rho_interval'][0]:.2f}–{R7['rho_interval'][1]:.2f}")
row("Adipose-proxy shift (Reviewer 1, comment 8)", "Hodges–Lehmann shift, HEA minus concordant ER-negative (95% CI)", f"{R8['HL_shift']:.2f} SD ({R8['ci_two_group_bootstrap'][0]:.2f}–{R8['ci_two_group_bootstrap'][1]:.2f}), both groups resampled; previously {R8['previous_ci_HEA_only'][0]:.2f}–{R8['previous_ci_HEA_only'][1]:.2f} with the HEA group only resampled")
ts2 = "**Table S2.** Analyses requested in peer review (amendment A5; all post hoc). The amendment and its hash were made public before the analyses were run. Random seed 20261025.\n\n| Request | Measure | Result |\n| --- | --- | --- |\n" + "\n".join(rows)
ts3 = "**Table S3.** Datasets used for exploratory background (Supplementary Note S1).\n\n| Accession | Material | Platform | Samples used | Role |\n| --- | --- | --- | --- | --- |\n" + old(61, 64).replace("Exploratory context: ", "")
SUPP = f"""[image: Figure S1. Technical replicate agreement for ESR1 (left) and the ER-activity score (right). Triangles mark cross-platform pairs; dashed lines mark the 5th-percentile thresholds.]

{ts1}

{ts2}

## Supplementary Note S1. Exploratory Background on Mechanisms of ER Silencing

These analyses were part of the submitted main text. They were moved here in revision because they do not test HEA tumours and are not part of the study's main question. They use other samples and are exploratory background on mechanisms that could separate ESR1 transcription from ER protein. They were specified in amendment A1 before they were run.

### S1.1. Rationale

{body[42]}

### S1.2. Methods

{ts3}

{old(129, 135)}

{old(139, 144)}

GSE38167 values, GSE337499 FPKM rows and GSE337500 bigWig windows were read in a web browser by HTTP range requests, because the computing environment could not reach GEO at that time. The extraction scripts are included in the code repository. Checksums of the extracted GSE38167 values matched those recomputed from the saved files.

### S1.3. Results: ESR1-Targeting MicroRNAs in TNBC

{old(306, 310).replace("(Figure 4; Table 6)", "(Figure S2; Table S4)").replace("pre-specified", "planned")}

[image: Figure S2. Paired tumour-minus-normal differences for five ESR1-targeting microRNAs in two TNBC datasets. Light points are individual pairs; large points and whiskers are medians with bootstrap 95% CIs; q-values are Benjamini–Hochberg-adjusted within each dataset.]

{t6}

### S1.4. Results: The ESR1 Locus in TNBC Cell Lines

{old(326, 328).replace("(Table 7)", "(Table S5)").replace("Figure 5)", "Figure S3)")}

[image: Figure S3. TSS accessibility (ATAC-seq, relative to GAPDH) against expression for (**a**) ESR1 and (**b**) AR in eight TNBC cell lines. Cell lines with no detectable expression are labelled as a group; Spearman ρ is given in each panel.]

{t7_}

### S1.5. Interpretation and Limits

{body[358].replace("The microRNA and cell-line analyses are exploratory context and do not test HEA tumours.", "These analyses do not test HEA tumours.")}

The microRNA analysis used precursor-level counts in GSE40049 and formalin-fixed array data in GSE38167, and the cell-line panel had eight lines without an ER-positive comparator. These values were read from GEO through a browser and checked against the source.
"""

SUPP = SUPP.replace("@40", "@DiLeva")
_a = "miR-221 and miR-222 [@DiLeva]."; assert SUPP.count(_a) == 1, SUPP.count(_a)
SUPP = SUPP.replace(_a, _a + " The reference used for miR-221 and miR-222 when the candidates were fixed (Zhao et al., *J. Biol. Chem.* 2008, 283, 31079–31087) was retracted in 2016. We found this during revision and no longer cite it as support; an independent study reports the same targeting [@DiLeva]. Neither microRNA differed between tumour and normal tissue in the present data, so no result depends on that reference.")
# ---------------------------------------------------------------- renumber
TOK = re.compile(r"\[(@[\w]+(?:,@[\w]+)*)\]")
def renumber(text, label=""):
    order = []
    for m in TOK.finditer(text):
        for k in m.group(1).split(","):
            k = k[1:]
            if k not in order: order.append(k)
    num = {k: i + 1 for i, k in enumerate(order)}
    def fmt(m):
        ns = sorted({num[k[1:]] for k in m.group(1).split(",")}); parts = []; i = 0
        while i < len(ns):
            j = i
            while j + 1 < len(ns) and ns[j + 1] == ns[j] + 1: j += 1
            parts.append(str(ns[i]) if j == i else (f"{ns[i]},{ns[j]}" if j == i + 1 else f"{ns[i]}–{ns[j]}")); i = j + 1
        return "\\[" + ",".join(parts) + "\\]"
    return TOK.sub(fmt, text), order

# ---------------------------------------------------------------- methods corrections, 7 December 2026 (wording only; no number changes)
def rep(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:60]); return s.replace(a, b)
txt = rep(txt, "as implemented in tidyestimate (single-sample GSEA on within-sample ranks, weight 0.25;",
          "re-implemented in Python following the procedure and gene list of the tidyestimate package (single-sample GSEA on within-sample ranks, weight 0.25;")
txt = rep(txt, "Because the ESTIMATE purity formula was calibrated on Affymetrix data,",
          "The implementation was checked against the scores that the package publishes for its own example data (10 tumours): the two agreed to within one score unit on scores that range over about 2900 units (Pearson r above 0.999999), with 10,366 genes passing our replication of the package's gene filter against the package's 10,364. Because the ESTIMATE purity formula was calibrated on Affymetrix data,")
txt = rep(txt, "Analyses used Python 3.13 (pandas, NumPy, SciPy, statsmodels, scikit-learn), with random seed 20261025.",
          "Analyses used Python 3.13 with pandas 3.0.5, NumPy 2.5.3, SciPy 1.18.1, statsmodels 0.15.0, scikit-learn 1.9.1, pyreadr 0.5.8, pyarrow 26.0.0 and Matplotlib 3.11.2, with random seed 20261025.")
txt = rep(txt, "Tumours with missing ER status (n = 200) were excluded.",
          "Tumours with missing ER status (n = 200) were excluded. The sample size was fixed by the public deposit: every eligible tumour and every replicate pair was used, and no sample-size calculation was made.")
txt = rep(txt, "with the applicable items of the REMARK guidelines",
          "with a completed checklist in Table S6, and with the applicable items of the REMARK guidelines")
txt = rep(txt, "24 November 2026, 22:34 UTC), which was pushed",
          "24 November 2026, 22:34 UTC, which was 25 November in Amman, the date in the file name), which was pushed")
txt = rep(txt, "Supplementary Note S1: Exploratory background", "Table S6: GRRAS reporting checklist; Supplementary Note S1: Exploratory background")
SUPP = SUPP.rstrip("\n") + """

**Table S6.** Reporting checklist: Guidelines for Reporting Reliability and Agreement Studies (GRRAS). Section numbers refer to the main text. The "raters" of the guideline correspond here to repeated sequencing libraries of the same tumour.

| Item | GRRAS recommendation | Where reported |
| --- | --- | --- |
| 1 | Title and abstract identify the study as one of reliability or agreement | Title; Abstract (Methods) |
| 2 | Name and describe the measurement of interest | Sections 1 and 2.3 |
| 3 | Specify the subject population of interest | Sections 2.1, 2.2 and 2.7; Table 1 |
| 4 | Specify the rater population of interest | Not applicable: no human raters. Replicate libraries and sequencing platforms are described in Sections 2.2 and 2.4 |
| 5 | Describe what is already known about reliability and agreement, and give a rationale | Section 1 |
| 6 | Explain how the sample size was chosen; state the number of subjects and of replicate observations | Section 2.2 (fixed by the public deposit; no calculation) |
| 7 | Describe the sampling method | Sections 2.2 and 2.7 (all eligible tumours in each public series) |
| 8 | Describe the measurement process | Sections 2.2 to 2.4 |
| 9 | State whether measurements were made independently | Section 2.2 (separate libraries of the same tumour, as deposited by the source study) |
| 10 | Describe the statistical analysis | Sections 2.4 to 2.9 |
| 11 | State the actual number of subjects and replicate observations included | Sections 3.1 and 3.2; Table 3 |
| 12 | Describe the characteristics of the sample | Table 2; Table 6 |
| 13 | Report estimates of reliability and agreement with measures of uncertainty | Section 3.2; Table 3; Table S2 |
| 14 | Discuss the practical relevance of the results | Section 4 |
| 15 | Provide detailed results where possible | Tables S1 and S2; public code and results files (Section 2.9) |
"""

# ---------------------------------------------------------------- co-author round and second check, 7 December 2026 (no number changes)
# co-author edits (M.A.A.)
txt = rep(txt, 'Hormone therapy for breast cancer is offered when a tissue stain shows the oestrogen receptor. Tumours with a negative stain are not offered it. Gene-activity data sometimes suggest that the receptor is still at work in',
          'Hormone (endocrine) therapy for breast cancer is recommended when a tissue stain shows the oestrogen receptor. Tumours with a negative stain are considered ineligible for it. Gene-activity data sometimes suggest that the receptor is still active in')
txt = rep(txt, "Transcriptomic oestrogen-receptor (ER) activity", "Transcriptomic oestrogen receptor (ER) activity")
txt = rep(txt, "Oestrogen-receptor (ER) status, assessed", "Oestrogen receptor (ER) status, assessed")
txt = rep(txt, "(TNBC) when HER2 is also negative.", "(TNBC) when progesterone receptor (PR) and HER2 are also negative.")
txt = rep(txt, "Normal breast luminal epithelium expresses ER,", "A subset of normal breast luminal epithelium expresses ER,")
txt = rep(txt, "A.A., M.B. and M.A.;", "A.A., M.B. and M.A.A.;")
txt = rep(txt, "and a second set of 508 tumours.", "and a second set of 508.")
txt = rep(txt, "the joint call agreed in 135/136 replicate pairs. No HEA", "the joint call agreed in 135/136 pairs. No HEA")
txt = rep(txt, "the difference from SCAN-B was 15.0 percentage points (8.3–21.6).", "the difference from SCAN-B was 15.0 points (8.3–21.6).")
# Section 3.1: the paragraph on threshold uncertainty belongs after the list it had split
_m = re.search(r"The Wilson interval treats the thresholds as known\..*?\n\n", txt, flags=re.S); assert _m
_p = _m.group(0); txt = txt.replace(_p, "")
_a = re.search(r"- \*\*concordant ER-negative:\*\*[^\n]*\n\n", txt); assert _a
txt = txt[:_a.end()] + _p + txt[_a.end():]
# one value, two simulation runs
txt = rep(txt, "(constant: 0.81; quintile model: 1.02)", "(constant: 0.81, against 0.82 in the original run of Section 3.2, which used other random draws; quintile model: 1.02)")
# Reviewer 1, comment 7
txt = rep(txt, "On RNA these nine were indistinguishable from ER-positive disease (Figure 1).", "By ESR1 expression these nine lay within the main range of IHC ER-positive tumours (Figure 1).")
# Reviewer 1, comment 9: only the three papers listed in the report are cited
txt = rep(txt, ", and work on data-driven cut-off selection shows that a chosen cut-off needs to be evaluated in separate data [@Majd].", ".")
txt = rep(txt, " Deconvolution of the bulk profiles against a single-cell reference is a further option, but its accuracy falls when the reference does not match the target cohort [@Thomo], and neither public deposit includes matched single-cell data.", "")
# English
txt = rep(txt, "**Methods:** Reproducibility and agreement study of public data.", "**Methods:** This was a reproducibility and agreement study of public data.")
txt = rep(txt, "We audited whether such a ", "We audited whether a ")
txt = rep(txt, "HEA was called in 20/241 SCAN-B tumours (8.3%", "HEA was called in 20/241 tumours (8.3%")
txt = rep(txt, "During the preparation of this manuscript/study,", "During the preparation of this manuscript,")
txt, _n = re.subn(r" \(range ([^()]+)\)\)", r"; range \1)", txt); assert _n >= 4, _n
txt = rep(txt, "R² -0.02 (-0.05 to 0.00)", "R² −0.02 (−0.05 to 0.00)")
txt = rep(txt, " We did not predict this. The comparison has limits.", " We did not predict this.\n\nThe comparison has limits.")
txt = rep(txt, " The external validation is also asymmetric.", "\n\nThe external validation is also asymmetric.")
txt = rep(txt, " Finally, the larger \"activity without ESR1\" group", "\n\nThe larger \"activity without ESR1\" group")
# Reviewer 1, comment 5: the common-gene-set comparison is shown in Table 6 as well
txt = rep(txt, "| **PAM50 of HEA tumours** |  |  |",
          "| **HEA on a common gene set with matched reference groups (amendment A5)** |  |  |\n| 9232 common genes; SCAN-B restricted to HER2-negative tumours | 42/205 (20.5%; 15.5–26.5) | 9/165 (5.5%; 2.9–10.0) |\n| Difference, percentage points (Newcombe 95% CI) | 15.0 (8.3–21.6) |  |\n| **PAM50 of HEA tumours** |  |  |")
# use of generative AI: the authors' role is stated first and in full
_ai0 = txt[txt.index("The authors chose the research question, the datasets and the rules for analysis and reporting. They directed each step"):txt.index("The authors take full responsibility for the content.")]
txt = txt.replace(_ai0, """Generative AI was used in this work as an assistant that carried out tasks set by the authors. The authors conceived the study and chose the research question and the datasets. They set the rules for analysis and reporting, decided which analyses were run, interpreted the results, and decided what the article claims. Each task was given to the tool as a specific instruction from the authors. The tool took no decision on the design, the conduct or the conclusions of the study, and nothing it produced was used until the authors had reviewed and approved it. The analyses added after co-author review were requested by the authors; those added in revision were requested by the reviewers.

Claude (Anthropic; models claude-opus-5-5 and claude-fable-5-2) was used, on the authors' instructions, for the following tasks:

- searching the literature;
- writing and running analysis code to the authors' specifications;
- drawing the figures to the authors' specifications;
- preparing draft wording, which the authors reviewed and edited;
- in revision, checking the reviewers' statements against the code, running the analyses the reviewers requested, and preparing draft wording for the revised text and the responses, which the authors reviewed and edited.

""")
txt = rep(txt, "the authors used Claude (Anthropic; models claude-opus-5-5 and claude-fable-5-2), under their direction, for literature searching, writing and running analysis code, producing figures and drafting text, in the original version and in this revision, including the responses to the reviewers. The authors directed this work at each step. The authors have reviewed",
          "the authors used Claude (Anthropic; models claude-opus-5-5 and claude-fable-5-2) as an assistant, on their instructions, for literature searching, writing and running analysis code, drawing figures and preparing draft wording, in the original version and in this revision, including the responses to the reviewers. The authors took every decision on the design, conduct and conclusions of the study (Section 2.10). The authors have reviewed")
main, order = renumber(txt)
main = main.rstrip("\n") + "\n\n## References\n\n" + "\n".join(f"{i + 1}. {REFS[k]}" for i, k in enumerate(order)) + "\n"
supp, sorder = renumber(SUPP)
supp = supp.rstrip("\n") + "\n\n## References for Supplementary Note S1\n\n" + "\n".join(f"{i + 1}. {REFS[k]}" for i, k in enumerate(sorder)) + "\n"
main = main.replace("[image:", "&#91;image:"); supp = supp.replace("[image:", "&#91;image:")
main = main.replace("&#91;&#91;image:", "&#91;image:").replace("&&#91;image:", "&#91;image:")
# descriptive group label (Reviewer 1, comment 7); Table 6 columns in the order of Table 4
def relabel(s): return s.replace("Silent ESR1", "ESR1 without activity").replace("silent ESR1", "ESR1 without activity")
main, supp = relabel(main), relabel(supp)
_i = main.index("**Table 6.**"); _j = main.index("\n\n", main.index("| Measure |", _i)); _blk = main[_i:_j]; _rows = []
for _l in _blk.split("\n"):
    if _l.startswith("|"):
        _c = [c.strip() for c in _l.strip().strip("|").split("|")]
        if _c[0].startswith("Difference, percentage points"): _c[2], _c[1] = "", _c[1]
        else: _c[1], _c[2] = _c[2], _c[1]
        _l = "| " + " | ".join(_c) + " |"
    _rows.append(_l)
_blk2 = "\n".join(_rows).replace("External cohort (GSE25066) beside SCAN-B.", "SCAN-B beside the external cohort (GSE25066).")
assert "SCAN-B beside the external cohort" in _blk2
main = main.replace(_blk, _blk2)
open(OUTM, "w", encoding="utf8").write(main); open(OUTS, "w", encoding="utf8").write(supp)
dropped = [k for k in REFS if k not in order]
print("main refs:", len(order), "| supp refs:", len(sorder), "| submitted refs no longer in main:", dropped)
print("in neither:", [k for k in REFS if k not in order and k not in sorder])
