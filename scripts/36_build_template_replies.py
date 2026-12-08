"""Write one reply per reviewer in the layout of MDPI's example ("Response to Reviewer X Comments"):
1. Summary; 2. Questions for General Evaluation; 3. Point-by-point response; 4. Quality of English Language; 5. Additional clarifications.
Responses are taken from the combined response file; each reviewer's comment is pasted in full from the review reports.
Usage: python3 -I build_template_replies.py response_R1.md reviewer_reports.txt outdir"""
import sys, re, pathlib
SRC, REP, OUT = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
t = open(SRC, encoding="utf8").read(); body = t.split("---\n", 2)[2]
ix = {k: body.index(k) for k in ["## Summary of the main changes", "## Use of generative AI in this revision", "# Reviewer 1", "# Reviewer 2", "# Reviewer 3"]}
head = body[:ix["## Summary of the main changes"]]
summ = body[ix["## Summary of the main changes"]:ix["## Use of generative AI in this revision"]].replace("## Summary of the main changes", "").strip()
ai_full = body[ix["## Use of generative AI in this revision"]:ix["# Reviewer 1"]].replace("## Use of generative AI in this revision", "").strip().replace("Reviewer 3 asked for a complete statement, and we give it here in full.", "The reviewer asked for a complete statement, and we give it here in full.")
SEC = {1: body[ix["# Reviewer 1"]:ix["# Reviewer 2"]], 2: body[ix["# Reviewer 2"]:ix["# Reviewer 3"]], 3: body[ix["# Reviewer 3"]:]}
ms = [l for l in head.strip().split("\n\n") if l.startswith("**Manuscript") or l.startswith("**Previous") or l.startswith("**Journal")]
def blocks(sec):
    out = {}
    for b in re.split(r"\n(?=\*\*(?:Comments? |Quality of English|Figures and tables))", sec):
        m = re.match(r"\*\*(Comments? [\d and]+|Quality of English|Figures and tables)", b)
        if not m: continue
        key = m.group(1).strip(); resp = b[b.index("**Response.**") + len("**Response.**"):].strip(); out[key] = resp
    return out
B = {n: blocks(SEC[n]) for n in (1, 2, 3)}

# ---- the reviewers' comments, in full
rep = open(REP, encoding="utf8").read().replace("﻿", "")
r1 = rep[rep.index("Reviewer 1 Round 1:"):rep.index("Reviewer 2 Round 1:")]
C = {1: {}, 2: {}, 3: {}}
for n in range(1, 9):
    C[1][n] = re.search(rf"^{n}\. (.*)$", r1, flags=re.M).group(1).strip()
C[1][9] = ("The literature discussion could better connect classification, composition and clinical validation. Please enrich the discussion of joint molecular classification, cutoff selection, cellular composition and prospective biomarker validation. The following papers are some examples of recent studies:\n\n"
  "Cheng et al., 2022. DOI: 10.1093/bib/bbac090. cSurvival examines joint genomic predictors, gene-set measurements and two-dimensional cutoffs. It is relevant to the joint ESR1/activity definition and its dependence on both thresholds.\n\n"
  "Dong et al., 2026. DOI: 10.1109/JBHI.2026.3701789. GCIRS infers spatial cell composition by integrating single-cell and spatial transcriptomics. It is relevant to future studies seeking to localise ER-associated expression to particular tissue compartments.\n\n"
  "Zhang et al., 2026. DOI: 10.1177/09622802261449368. This study develops adaptive trials with uncertain biomarker-defined subgroup effects. It is relevant to prospective evaluation of endocrine-treatment benefit in a proposed HEA subgroup.")
r2 = rep[rep.index("Major comments"):rep.index("Reviewer 3 Round 1:")]
parts = [p.strip() for p in re.split(r"^1\. ", r2, flags=re.M)[1:]]; assert len(parts) == 10, len(parts)
for n, p in enumerate(parts, 1):
    lines = [l.strip() for l in p.replace("﻿", "").split("\n") if l.strip() and l.strip() != "﻿"]
    C[2][n] = "\n\n".join([lines[0] + "."] + [("- " + l[1:].strip()) if l.startswith("*") else l for l in lines[1:]])
C[2][10] = re.sub(r"\n\n- ", "\n- ", C[2][10]).replace("we recommend:\n- ", "we recommend:\n\n- ")
C[3] = {
 1: "HEA prevalence in SCAN-B (roughly 8% of IHC ER-negative tumours) is stated in the Simple Summary, but the external cohort shows more than double that figure. Please check your abstract and discussion for this case.",
 2: "If the respected authors use AI for answering the comments posted here, they should completely clarify about this case. During evaluation of the revised version, I will check this case again to know how the respected authors correctly answered to my comments.",
 3: "If the respected authors used AI tools for preparing the first draft of paper, please clarify about it.",
 4: "Please check all references and make sure problematic papers were not cited within your references.",
 5: "Please report the actual counts across all three thresholds prominently (not only as a sensitivity note), and clarify how the primary threshold was chosen before analysis.",
 6: "The limitations of using continuous covariates rather than purity estimates should be stated explicitly, and the claim that HEA \"grouped together different things\" should be carefully reevaluated.",
 7: "GSE25066 is microarray-based, lacks technical replicates, has binary ER status and no ER percentage. The re-anchoring of thresholds to the cohort's own ER-positive tumours is appropriate, but the absence of reproducibility analysis in this cohort means external validation covers only prevalence and composition, not technical reproducibility. This asymmetry should be acknowledged in the Discussion.",
 8: "Lines 32-33: The analysis plan was never publicly registered, so the \"pre-specified\" label is unverifiable. Without public registration, the confirmatory/explanatory distinction is rhetorical, not methodological.",
 9: "Yet the Simple Summary and Conclusions both instruct that HEA \"should not be used alone to guide endocrine therapy.\" That is a clinical recommendation, and it is being made without any outcome data in this study. The recommendation may be correct, but it is not supported by the analyses presented and should be reframed as a caution about assay interpretation, not as guidance on treatment."}

# ---- responses
RESP = {n: {} for n in (1, 2, 3)}
for n in (1, 2):
    for k in C[n]: RESP[n][k] = B[n][f"Comment {k}"]
a = "While checking the references for Reviewer 3, we found that one reference used in this part had been retracted. It has been replaced (see our response to Reviewer 3, comment 4)."
assert a in RESP[2][8]
RESP[2][8] = RESP[2][8].replace(a, "While checking all references in this revision, we found that the reference we had used for miR-221/222 (Zhao et al., *J. Biol. Chem.* 2008) was retracted in 2016. It has been removed and replaced by an independent study (Di Leva et al., *J. Natl. Cancer Inst.* 2010), and the Supplementary Note says so. Neither microRNA differed between tumour and normal tissue, so no result depended on it.")
th2 = "We thank the reviewer for the clear and constructive report. Its central point, that the objectives, the analyses and the conclusions must line up, guided the restructuring of the manuscript. Each comment is answered below with the place where the change can be found."
for k in (1, 4, 5, 6, 7, 8, 9): RESP[3][k] = B[3][f"Comment {k}"]
RESP[3][2] = "Yes, and we state it openly. Generative AI was used as an assistant in preparing this revision and these responses. The authors defined the scope of each task and supplied its context, and the tool worked within that scope. The decisions were the authors': which of the tool's suggestions to accept, what to change in the manuscript and what each reply says. The authors reviewed and edited the replies before submission and are responsible for them. The complete statement is given in Section 5 of this letter."
RESP[3][3] = "Yes. Generative AI was used as an assistant in preparing the first draft, on the authors' instructions: to search the literature, to write and run analysis code to the authors' specifications, to draw the figures and to prepare draft wording, which the authors reviewed and edited. This was declared in the Methods and Acknowledgments of the submitted version. Section 2.10 and the Acknowledgments of the revised manuscript now describe it in full, and the complete statement is repeated in Section 5 of this letter."

THANKS = {1: "The reviewer examined our public code and results, and every statement of fact in the report that we could check was correct. We have corrected the manuscript accordingly, and we say plainly below where our submitted text claimed more than the data support.",
          2: "The report's central point, that the objectives, the analyses and the conclusions must line up, guided the restructuring of the manuscript. Each comment is answered below with the place where the change can be found.",
          3: "The requests to check the references and to clarify the status of the analysis plan each led to a correction that we would not otherwise have made."}
FIG = {n: B[n]["Figures and tables"].replace("\n\n- ", " ").replace("\n- ", " ").replace("\n\n", " ").replace("\n", " ") for n in (1, 2, 3)}
RATE = {1: "Must be improved", 2: "Can be improved", 3: "Can be improved"}
GEN = {1: ["Revised. The Introduction and Discussion now state what earlier studies established and what this audit adds, and the three suggested papers are cited (Comments 1 and 9).",
           "Revised. Eight analyses requested by the reviewer were added under a dated amendment that was made public before they were run, including a common gene set with matched reference groups (Comments 5, 6 and 8).",
           "Revised. The cut-off of each cohort, the estimand of the simulation, the thresholds and the classifiers are now specified, and the implementation errors the reviewer found were corrected (Comments 4 and 8).",
           "Revised. Observed agreement is separated from simulated stability, and sensitivity to the threshold from differences between definitions (Comments 2 and 6).",
           "Revised. The title no longer asserts reproducibility, the claim of an artefact on the ESR1 axis is withdrawn, and mechanisms are presented as hypotheses (Comments 2, 3 and 7)."],
       2: ["Revised. The repetition on ER classification was removed and the cohorts and datasets are named at the outset (Comments 4 and 5).",
           "Revised. The four exploratory datasets moved to the Supplementary Materials, so that every analysis in the main text answers the study question (Comment 2).",
           "Revised. One definition of HEA is used throughout, and the thresholds and classifiers are specified in Section 2.3 (Comments 6 and 9).",
           "Revised. Section 3.4 was clarified, Section 3.6 is qualified and the microRNA results have an explicit conclusion (Comments 6, 7 and 8).",
           "Revised. The relevance of the study is stated, HEA is not presented as functional ER activity, and the lack of experimental validation is a stated limitation (Comments 3 and 10)."],
       3: ["Revised. Every reference was checked and one retracted reference was replaced (Comment 4).",
           "Revised. The status of the analysis plan is stated, and \"pre-specified\" has been replaced by \"planned\" (Comment 8).",
           "Revised. The choice of the primary threshold and the limits of the composition covariates are stated (Comments 5 and 6).",
           "Revised. Both prevalence figures are given together, and the counts at every threshold are in the Abstract and Table 4 (Comments 1 and 5).",
           "Revised. The conclusion is a caution about interpreting an assay and not guidance on treatment, and the asymmetry of the external validation is acknowledged (Comments 7 and 9)."]}
Q = ["Does the introduction provide sufficient background and include all relevant references?", "Is the research design appropriate?", "Are the methods adequately described?",
     "Are the results clearly presented?", "Are the conclusions supported by the results?", "Are all figures and tables clear and well-presented?"]
AI_SHORT = "Generative AI (Claude, Anthropic) was used as an assistant that carried out tasks set by the authors, in the first draft and in this revision, including the preparation of draft wording for these responses. The authors decided the content of each response, reviewed and edited the wording, and take full responsibility for it. The complete statement is in Section 2.10 and the Acknowledgments of the revised manuscript."
ENG = {1: ("The English could be improved to more clearly express the research.", B[1]["Quality of English"]),
       2: ("No comment on the quality of English was raised.", "The text was nevertheless revised throughout for clarity, with shorter sentences and one term for each concept."),
       3: ("No comment on the quality of English was raised.", "The text was nevertheless revised throughout for clarity, with shorter sentences and one term for each concept.")}
def quote(c): return "\n\n".join(("*" + p + "*") if not p.startswith("- ") else "\n".join("- *" + l[2:] + "*" for l in p.split("\n")) for p in c.split("\n\n"))
for n in (1, 2, 3):
    d = [f"---\ntitle: \"Response to Reviewer {n} Comments\"\n---", *ms, "## 1. Summary",
         "Thank you very much for taking the time to review this manuscript. " + THANKS[n] + " Please find the detailed responses below. The corresponding revisions are shown with Track Changes in the re-submitted files.",
         "The main changes in this revision are as follows.", summ, "## 2. Questions for General Evaluation",
         "| Question | Reviewer's evaluation | Response and revisions |\n|:--------------------------|:-----------------|:-----------------------------------------|\n" + "\n".join(f"| {q} | {RATE[n]} | {r} |" for q, r in zip(Q, GEN[n] + [FIG[n]])),
         "## 3. Point-by-point response to Comments and Suggestions for Authors"]
    for k in sorted(C[n]):
        d += [f"**Comments {k}:** " + quote(C[n][k]), f"**Response {k}:** " + RESP[n][k]]
    d += ["## 4. Response to Comments on the Quality of English Language", f"**Point 1:** *{ENG[n][0]}*", f"**Response 1:** {ENG[n][1]}",
          "## 5. Additional clarifications",
          "**Title.** The title has changed in response to the reviewers' comments. The previous and the new title are given at the top of this letter.",
          "**Location of the changes.** Changes are located by section, table and figure number of the revised manuscript. These do not depend on pagination, which differs between the clean and the marked copy.",
          "**Use of generative AI.** " + (ai_full if n == 3 else AI_SHORT)]
    doc = "\n\n".join(d) + "\n"
    for m in (1, 2, 3):
        if m != n: assert f"Reviewer {m}" not in doc, (n, m)
    assert "**Response.**" not in doc and "[…]" not in doc
    open(OUT / f"response_R1_reviewer{n}.md", "w", encoding="utf8").write(doc); print(n, len(doc.split()))
