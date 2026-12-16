"""Proof corrections on the publisher's layout file: answers every publisher comment with a threaded reply and makes the
requested corrections as tracked changes, all under one author name. Layout is not touched and no comment is deleted.
Usage: python3 -I build_proof.py <unpacked docx dir> <comment.py> <author> <initials>"""
import sys, re, copy, subprocess, datetime, pathlib
from lxml import etree
UN, CPY, AUTHOR, INIT = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"; q = lambda t: "{%s}%s" % (W, t); ns = {"w": W}
DATE = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BOLD = "The bold formatting is not necessary. It has been removed here and in all highlighted cases of the same kind."
REPLY = {
 0: "Noted. All comments have been answered and none has been deleted. The layout has not been changed. Corrections are shown with Track Changes.",
 1: "Please keep the title as it appears in this manuscript: \"Stability and Reproducibility of Transcriptomic Hidden Oestrogen Receptor Activity in ER-Negative Breast Cancer: An Agreement Study in Two Public Cohorts\". The title was revised during peer review. Please update the online record accordingly.",
 2: "Checked, with two corrections shown with Track Changes. (1) The first author's name is \"Alia Abukiwan\"; her initials in the Author Contributions are now given with full names, because they are otherwise the same as those of Areen Arabiat. (2) The postal code of Al-Ahliyya Amman University is now 19111; it has been updated in all three affiliations. All other names and affiliations are correct. Please update the online record accordingly.",
 3: "\"Manal A. Abbas\" is correct. Please update the online record accordingly.",
 6: "Confirmed.",
 7: "Noted.",
 8: "Added: Illumina, San Diego, CA, USA. Both instruments are from this manufacturer. The sequencing was performed by the source study; the present work used only its public data, and no equipment or materials were purchased.",
 9: BOLD, 10: BOLD, 11: BOLD,
 12: "Confirmed.",
 13: BOLD, 14: BOLD, 15: BOLD, 16: BOLD, 17: BOLD, 19: BOLD, 20: BOLD,
 21: "The bold formatting is necessary here. This row and the rows \"HEA under other definitions\", \"HEA on a common gene set with matched reference groups (amendment A5)\", \"PAM50 of HEA tumours\" and \"Activity without ESR1 group\" are sub-headings within the table.",
 22: "Yes. This row is a sub-heading of the table; please merge its three cells.",
 23: BOLD,
 24: "Checked. The entries listed here are the short titles of the figures, tables and note in the Supplementary Materials file and are consistent with them.",
 25: "The funder is Al-Ahliyya Amman University, Amman, Jordan. There is no grant or funding number. The statement is correct as it stands.",
 26: "Added: (accessed on 16 December 2026) for the repository link. An access date, (accessed on 10 November 2026), has also been added for the GEO accessions.",
 27: "Confirmed. No individual is named in this section; it acknowledges institutional support and the authors of the public datasets.",
 29: "Checked. The added author names in all highlighted references were compared with the publishers' records (Crossref and PubMed) and are correct, with one exception: in reference 38 (Hatzis et al.) the tenth author is \"Wang, H.\", not \"Booser, J.D.\". This has been corrected with Track Changes.",
 30: "Confirmed. The author list agrees with the PubMed record.",
 31: "This article is published online ahead of print (IEEE Early Access). As of 16 December 2026 the publisher's record gives no volume or issue, only the pages 1–13 and the DOI. Please keep the entry with the year, pages and DOI.",
}
# ---- 1. replies (comments.xml and its companion parts are written by the helper)
new = {}
for pid, text in REPLY.items():
    out = subprocess.run([sys.executable, CPY, str(UN), text, "--parent", str(pid), "--author", AUTHOR, "--initials", INIT], capture_output=True, text=True)
    m = re.search(r"Added reply id=(\d+)", out.stdout); assert m, (pid, out.stdout, out.stderr); new[pid] = m.group(1)
# ---- 2. document.xml
dp = UN / "word/document.xml"; parser = etree.XMLParser(remove_blank_text=False); tree = etree.parse(str(dp), parser); doc = tree.getroot()
_id = [91000]
def rev(tag):
    e = etree.Element(q(tag)); _id[0] += 1; e.set(q("id"), str(_id[0])); e.set(q("author"), AUTHOR); e.set(q("date"), DATE); return e
tx = lambda e: "".join(t.text or "" for t in e.iter(q("t")))
def find1(xp):
    r = doc.xpath(xp, namespaces=ns); assert len(r) == 1, (xp, len(r)); return r[0]
for pid, nid in new.items():
    s = find1(f'.//w:commentRangeStart[@w:id="{pid}"]'); e = find1(f'.//w:commentRangeEnd[@w:id="{pid}"]'); ref = find1(f'.//w:commentReference[@w:id="{pid}"]')
    ns_ = etree.Element(q("commentRangeStart")); ns_.set(q("id"), nid); s.addnext(ns_)
    ne = etree.Element(q("commentRangeEnd")); ne.set(q("id"), nid); e.addprevious(ne)
    rr = ref.getparent(); assert rr.tag == q("r")
    nr = etree.Element(q("r")); rp = etree.SubElement(nr, q("rPr")); st = etree.SubElement(rp, q("rStyle")); st.set(q("val"), "CommentReference")
    cr = etree.SubElement(nr, q("commentReference")); cr.set(q("id"), nid); rr.addnext(nr)
def mkrun(src, text, kind):
    r = etree.Element(q("r")); rp = src.find(q("rPr"))
    if rp is not None: r.append(copy.deepcopy(rp))
    t = etree.SubElement(r, q("delText" if kind == "del" else "t")); t.text = text; t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    if kind in ("ins", "del"):
        w = rev(kind); w.append(r); return w
    return r
def tracked(run, old, new_):
    """replace old by new_ inside one run, as a tracked deletion and insertion; either may be empty"""
    ts = run.findall(q("t")); assert len(ts) == 1 and run.find(q("delText")) is None, tx(run); t = ts[0].text
    assert t.count(old) == 1 if old else True, (old, t); i = t.index(old) if old else len(t)
    parts = []
    if t[:i]: parts.append(mkrun(run, t[:i], None))
    if old: parts.append(mkrun(run, old, "del"))
    if new_: parts.append(mkrun(run, new_, "ins"))
    if t[i + len(old):]: parts.append(mkrun(run, t[i + len(old):], None))
    for p_ in parts: run.addprevious(p_)
    run.getparent().remove(run)
def run_in(par_start, needle):
    ps = [p for p in doc.iter(q("p")) if tx(p).strip().startswith(par_start)]; assert len(ps) == 1, (par_start, len(ps))
    rs = [r for r in ps[0].iter(q("r")) if needle in tx(r)]; assert len(rs) == 1, (needle, len(rs)); return rs[0]
done = []
# corrections requested by the corresponding author (M.A.A.)
tracked(run_in("Alia Abu Kiwan", "Abu Kiwan"), "Abu Kiwan", "Abukiwan"); done.append("name")
for k in ("1Department", "2Department", "3Department"): tracked(run_in(k, "19328"), "19328", "19111")
done.append("postal code x3")
tracked(run_in("A model planned as a technical-only", "kinds of feature:"), "kinds of feature:", "kinds of features:"); done.append("features")
def tracked_multi(run, rx, fn):
    ts = run.findall(q("t")); assert len(ts) == 1, tx(run); t = ts[0].text; pos = 0; parts = []; n = 0
    for m in re.finditer(rx, t):
        if t[pos:m.start()]: parts.append(mkrun(run, t[pos:m.start()], None))
        parts.append(mkrun(run, m.group(0), "del")); parts.append(mkrun(run, fn(m.group(0)), "ins")); pos = m.end(); n += 1
    if t[pos:]: parts.append(mkrun(run, t[pos:], None))
    for p_ in parts: run.addprevious(p_)
    run.getparent().remove(run); return n
_ac = [p for p in doc.iter(q("p")) if tx(p).strip().startswith("Author Contributions")]; assert len(_ac) == 1
_n = 0
for r in [r for r in _ac[0].iter(q("r")) if "A.A." in tx(r)]:
    _n += tracked_multi(r, r"A\.A\.K\.|(?<![A-Z]\.)A\.A\.(?!K\.)", lambda s_: "A.A. (Alia Abukiwan)" if s_ == "A.A.K." else "A.A. (Areen Arabiat)")
assert _n == 8, _n; done.append("initials x8")
# list items where a colon became a full stop: the next word needs a capital
tracked(run_in("Definition agreement.", "pairwise"), "pairwise", "Pairwise"); done.append("Pairwise")
tracked(run_in("Platform split.", "prevalence by"), "prevalence", "Prevalence"); done.append("Prevalence")
tracked(run_in("A check for a normal-tissue-like signal.", "the proportion"), "the proportion", "The proportion"); done.append("The proportion")
# manufacturer, city and country of the sequencing instruments
tracked(run_in("RNA-seq (Illumina", "500"), "", "; Illumina, San Diego, CA, USA"); tracked(run_in("RNA-seq (Illumina", "Illumina "), "Illumina ", ""); done.append("manufacturer")
# reference 38
tracked(run_in("Hatzis, C.; Pusztai, L.", ", J.D.; et al."), "J.D.", "H."); tracked(run_in("Hatzis, C.; Pusztai, L.", ", E.; Booser"), "Booser", "Wang"); done.append("Hatzis")
# access date of the GEO accessions (the date given in Section 2.2), inserted inside the run, after the last accession
def insert_after(run, anchor, text):
    ts = run.findall(q("t")); assert len(ts) == 1, tx(run); t = ts[0].text; assert t.count(anchor) == 1, t; i = t.index(anchor) + len(anchor)
    parts = [mkrun(run, t[:i], None), mkrun(run, text, "ins")] + ([mkrun(run, t[i:], None)] if t[i:] else [])
    for p_ in parts: run.addprevious(p_)
    run.getparent().remove(run)
insert_after(run_in("Data Availability Statement", "GSE337500"), "GSE337500", " (accessed on 10 November 2026)"); done.append("GEO access date")
# access date of the repository
tracked(run_in("Data Availability Statement", "https://github.com/MohannadBanat/er-negative-hidden-er-activity"), "", "(accessed on 16 December 2026) "); done.append("accessed")
# bold removed from the highlighted run-in headings (tracked formatting change); table sub-headings and section labels keep their bold
KEEP = ("Table", "Supplementary Materials", "Funding", "Acknowledgements", "Groups (primary definition)", "HEA under other definitions", "HEA on a common gene set with matched reference groups (amendment A5)", "PAM50 of HEA tumours", "Activity without ESR1 group")
nfmt = 0
for p in doc.iter(q("p")):
    pt = tx(p).strip()
    for r in p.iter(q("r")):
        rp = r.find(q("rPr"))
        if rp is None or rp.find(q("highlight")) is None or rp.find(q("b")) is None or rp.find(q("b")).get(q("val")) in ("0", "false"): continue
        if not tx(r).strip(): continue
        if pt in KEEP[4:] or any(tx(r).strip().startswith(k) for k in KEEP[:4]): continue
        old = copy.deepcopy(rp); b = rp.find(q("b")); idx = list(rp).index(b)
        for tag in ("b", "bCs"):
            for x in rp.findall(q(tag)): rp.remove(x)
        for x in old.findall(q("rPrChange")): old.remove(x)
        ch = rev("rPrChange"); ch.append(old); rp.append(ch); nfmt += 1
tree.write(str(dp), xml_declaration=True, encoding="UTF-8", standalone=True)
# ---- 3. people.xml: add the author
pp = UN / "word/people.xml"; s = pp.read_text(encoding="utf8")
if f'w15:author="{AUTHOR}"' not in s:
    s = s.replace("</w15:people>", f'<w15:person w15:author="{AUTHOR}"><w15:presenceInfo w15:providerId="None" w15:userId="{AUTHOR}"/></w15:person></w15:people>'); pp.write_text(s, encoding="utf8")
print("replies", len(new), "| text corrections", done, "| bold removed, runs", nfmt)
