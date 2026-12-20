#!/usr/bin/env python3
"""
audit_report.py — machine-check a paper-reading HTML report.

    python3 audit_report.py report.html [--terms notes/terms.md] [--claims notes/claims.md]

Run build_report.py first; this checks the assembled file, not the fragment.

Pass the two ledgers whenever you have them. Without --terms the auditor
cannot tell that a term is UNDEFINED (only that a definition is unused), and
without --claims it cannot tell a real number from a recalled one. Those are
the two checks that catch the failures that matter most, so skipping them is
a real loss, not a formality.

FAIL = fix it.  WARN = look, then fix or justify in one line.
Stdlib only, Python 3.9+. Exit 2 if any FAIL, 1 on a usage error, 0 otherwise.
finish_report.py calls audit() with both ledgers — normally you run that, not this.
"""
import re, sys, os

REQUIRED = ["intuition", "tldr", "vocab", "what-matters", "diagram",
            "method", "results", "takeaways", "provenance"]
# reader order (report-scaffold.md); #code is optional and sits before #takeaways
ORDER = ["intuition", "tldr", "what-matters", "diagram", "method", "results",
         "code", "takeaways", "vocab", "provenance"]
PROSE_SKIP = {"provenance"}

BANNED = ["leverage", "leverages", "leveraging", "novel", "seminal", "paradigm",
          "elegant", "elegantly", "powerful", "rich", "holistic", "unlock",
          "unlocks", "delve", "delves", "crucially", "notably", "robustly",
          "seamlessly", "cutting-edge", "game-changing", "state-of-the-art"]

VAGUE_SRC = {"the paper", "paper", "source", "sources", "the repo", "repo",
             "the code", "code", "ibid", "n/a", ""}
TIERS = ["Reviewed", "Inferred from paper", "User-provided", "Not accessed"]

TAKEAWAY_PARTS = [("transfers", r"transfer|applies|applicab|where this"),
                  ("limits",    r"limit|cannot|constraint|fails|weakness"),
                  ("open",      r"open|unresolved|unanswered|still")]

REF_PAT = re.compile(
    r"(?:§|Sec\.?|Section|Tables?|Tbl\.?|Figs?\.?|Figure|Eqs?\.?|Equation|"
    r"Alg\.?|Algorithm|Appendix|App\.?|arXiv:?|v)\s*[A-Z]?\.?\d+(?:\.\d+)*", re.I)
ARXIV_PAT = re.compile(r"\b\d{4}\.\d{4,5}\b")
YEAR_PAT  = re.compile(r"\b(?:19|20)\d{2}\b")
NUM_PAT   = re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?\s*(?:%|×|x\b|[A-Za-z]{1,6}\b)?")
VALUE_PAT = re.compile(r"\d+(?:\.\d+)?")
STOP_TAIL = re.compile(r"\s+(?:in|on|of|to|at|for|and|or|the|a|an|is|was|per|from|"
                       r"with|out|over|under|by|as|that|which|when|while|than|then|but)$", re.I)

fails, warns, infos = [], [], []
FAIL = fails.append
WARN = warns.append
INFO = infos.append


def strip_comments(s): return re.sub(r"<!--.*?-->", " ", s, flags=re.S)
def strip_style(s):    return re.sub(r"<(style|script)\b.*?</\1>", " ", s, flags=re.S | re.I)
def strip_svg(s):      return re.sub(r"<svg\b.*?</svg>", " ", s, flags=re.S | re.I)


def strip_tags(s):
    s = re.sub(r"<[^>]+>", " ", s)
    for a, b in [("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&nbsp;", " "), ("\u00a0", " "),
                 ("&times;", "x"), ("&middot;", "-"), ("&mdash;", "-")]:
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def norm(t):
    """Fold case, hyphens, underscores and plurals so 'Anchor-propagation field'
    matches 'anchor propagation fields'."""
    t = re.sub(r"[\s\-_]+", " ", t.strip().lower())
    return re.sub(r"(?:es|s)$", "", t)


def term_regex(term):
    words = [re.escape(w) for w in norm(term).split()]
    if not words:
        return None
    body = r"[\s\-_]+".join(w + r"(?:e?s)?" for w in words)
    return re.compile(r"\b" + body + r"\b", re.I)


def svg_label_text(html):
    """Only <text>/<title> contents from SVGs — never coordinates."""
    out = []
    for svg in re.findall(r"<svg\b.*?</svg>", html, flags=re.S | re.I):
        out += [strip_tags(m) for m in
                re.findall(r"<(?:text|title|tspan)\b[^>]*>(.*?)</(?:text|title|tspan)>",
                           svg, flags=re.S | re.I)]
    return " ".join(out)


def split_sections(html):
    """Returns (sections, stray). Content outside any <section> — stray figures
    between sections — becomes its own bucket, so a finding is never blamed on
    the wrong section."""
    secs, spans = {}, []
    for m in re.finditer(r'<section[^>]*\bid=["\']([^"\']+)["\'][^>]*>(.*?)</section>',
                         html, flags=re.S | re.I):
        secs[m.group(1)] = m.group(2)
        spans.append((m.start(), m.end()))
    stray, prev = [], 0
    for a, b in spans:
        stray.append(html[prev:a])
        prev = b
    stray.append(html[prev:])
    joined = " ".join(stray)
    # the <head> and the page <header> carry the paper's own title; a method
    # name there is not a jargon violation
    joined = re.sub(r"<head\b.*?</head>", " ", joined, flags=re.S | re.I)
    return secs, re.sub(r"<header\b.*?</header>", " ", joined, flags=re.S | re.I)


def read_terms(path):
    terms = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith(("#", "|--", "---")):
            continue
        line = re.sub(r"^[-*+]\s+|^\d+[.)]\s+", "", line)
        line = re.split(r"\s+[-|:]\s+|\s*\|\s*", line)[0]
        line = strip_tags(line).strip(" *_`")
        if 1 < len(line) < 60:
            terms.append(line)
    return terms


def scan_numbers(sid, html, out):
    h = strip_svg(html)
    h = re.sub(r'<span class="num".*?</span>\s*</span>', " ", h, flags=re.S)
    h = re.sub(r'<span class="num".*?</span>', " ", h, flags=re.S)
    for tb in re.findall(r"<table.*?</table>", h, flags=re.S | re.I):
        if "srccol" in tb or re.search(r"<th[^>]*>\s*Source", tb, re.I):
            h = h.replace(tb, " ")
    h = re.sub(r"<(code|pre)\b.*?</\1>", " ", h, flags=re.S | re.I)
    for wk in re.findall(r'<div class="worked".*?</div>', h, flags=re.S | re.I):
        if ('class="src"' not in wk and not re.search(r"illustrativ", wk, re.I)
                and "data-no-worked-example" not in wk):
            FAIL(f"#{sid}: the worked example's numbers are neither source-chipped "
                 f"nor labelled illustrative — do one or the other")
        h = h.replace(wk, " ")
    h = re.sub(r'<[^>]*\b(?:href|src|title|id|class|viewBox|d)=["\'][^"\']*["\'][^>]*>', " ", h)
    txt = strip_tags(h)
    txt = YEAR_PAT.sub(" ", ARXIV_PAT.sub(" ", REF_PAT.sub(" ", txt)))
    hits = [STOP_TAIL.sub("", m.group(0)).strip() for m in NUM_PAT.finditer(txt)]
    # bare single digits are usually counts ("three stages"); 10+ is a measurement
    hits = [x for x in hits if not re.fullmatch(r"\d+", x) or int(x) >= 10]
    if hits:
        out[sid] = sorted(set(hits))[:12]


def audit(path, terms_path=None, claims_path=None):
    """Return (fails, warns, infos) for one built report. Safe to call repeatedly."""
    del fails[:], warns[:], infos[:]
    raw = strip_style(open(path, encoding="utf-8").read())
    clean = strip_comments(raw)                      # comments gone BEFORE counting anything
    secs, stray = split_sections(clean)

    # ---------- structure ----------
    for sid in REQUIRED:
        if sid not in secs:
            FAIL(f"missing required section  #{sid}")
    if "code" not in secs:
        INFO("no #code section — fine only if the paper has no public repo "
             "(say so in #provenance)")

    for ph, label in [(r"\[Paper Title\]", "[Paper Title]"),
                      (r">>>", ">>> instruction comments")]:
        if re.search(ph, clean):
            FAIL(f"template placeholder left in output: {label}")
    n_ell = len(re.findall(r">\s*…\s*<", clean))
    if n_ell:
        FAIL(f"template placeholder left in output: {n_ell} element(s) whose entire "
             f"content is an ellipsis (an elided quotation inside a sentence is fine)")

    # ---------- visuals ----------
    svgs = len(re.findall(r"<svg\b", clean, re.I))
    if svgs < 2:
        FAIL(f"only {svgs} rendered visual(s); 2 or more required — one picture of the "
             f"problem, one of the method. SVGs inside HTML comments do not count.")
    else:
        INFO(f"{svgs} rendered visuals")

    tldr_at = clean.find('id="tldr"')
    first_svg = clean.lower().find("<svg")
    if svgs and tldr_at != -1 and first_svg > tldr_at:
        FAIL("no visual before #tldr — the picture of the problem belongs in or beside "
             "#intuition, which is where it is most often skipped")
    if not any("<svg" in secs.get(s, "").lower() for s in ("diagram", "method")):
        FAIL("neither #diagram nor #method contains a visual — the method picture is missing")
    for fig in re.findall(r"<figure\b.*?</figure>", clean, flags=re.S | re.I):
        cap = re.search(r"<figcaption\b[^>]*>(.*?)</figcaption>", fig, flags=re.S | re.I)
        if not cap or len(strip_tags(cap.group(1))) < 15:
            FAIL("a <figure> has a missing or near-empty <figcaption> — every visual needs "
                 "a caption saying what it shows and where it came from")
            break

    # ---------- vocabulary ----------
    vocab = secs.get("vocab", "")
    dts = re.findall(r"<dt\b([^>]*)>(.*?)</dt>", vocab, flags=re.S | re.I)
    terms, ids, exempt, term_ids = [], set(), set(), {}
    for attrs, inner in dts:
        tid = re.search(r'id=["\']([^"\']+)["\']', attrs)
        name = strip_tags(re.sub(r"<span.*?</span>", "", inner, flags=re.S | re.I))
        if not name:
            continue
        terms.append(name)
        if tid:
            ids.add(tid.group(1))
            term_ids[name] = tid.group(1)
        else:
            FAIL(f'vocabulary entry "{name}" has no id= — body links cannot reach it')
        if "data-ok-in-intuition" in attrs:
            exempt.add(norm(name))

    if 'class="prereq"' not in vocab:
        WARN('#vocab has no <p class="prereq"> — the shelf opens with the two or three '
             "sentences of background a reader needs going in")
    if not terms:
        FAIL("#vocab has no <dt> entries — every report defines its terms")
    else:
        INFO(f"{len(terms)} vocabulary entries: " + ", ".join(terms[:8]) +
             (" ..." if len(terms) > 8 else ""))

    anchors = ids | set(secs.keys())
    for href in set(re.findall(r'href=["\']#([^"\']+)["\']', clean)):
        if href not in anchors:
            FAIL(f'link href="#{href}" resolves to nothing — no vocabulary entry or '
                 f"section carries that id")
    body_minus_vocab = "".join(v for k, v in secs.items() if k != "vocab") + stray
    for name, tid in term_ids.items():
        if f"#{tid}" not in body_minus_vocab:
            WARN(f'vocabulary entry "{name}" is never linked from the body — link its first use')

    # ---------- reader order ----------
    present = [s for s in ORDER if f'id="{s}"' in clean]
    pos = [clean.find(f'id="{s}"') for s in present]
    if pos != sorted(pos):
        actual = [s for _, s in sorted(zip(pos, present))]
        WARN("sections are not in reader order — expected " + " > ".join(present) +
             ", found " + " > ".join(actual) + " (references/report-scaffold.md)")

    # ---------- provenance footer ----------
    prov = secs.get("provenance", "")
    if prov and not re.search(r'href=["\']https?://', prov):
        WARN("#provenance has no link to the paper")
    if prov and not any(t.lower() in prov.lower() for t in TIERS):
        WARN("#provenance does not state the code access tier (Reviewed / Inferred from paper "
             "/ User-provided / Not accessed)")

    # ---------- the shelf sits at the END ----------
    vocab_at, method_at = clean.find('id="vocab"'), clean.find('id="method"')
    if vocab_at != -1 and method_at != -1 and vocab_at < method_at:
        FAIL("#vocab appears before #method — the shelf belongs after #takeaways. A wall of "
             "definitions before the reader has been told anything is the thing it is there "
             "to prevent; inline glosses plus links are what keep the body readable.")

    # first use of a term should carry a gloss in the line, not only a link
    unglossed = []
    for name, tid in term_ids.items():
        m = re.search(r'href=["\']#' + re.escape(tid) + r'["\']', body_minus_vocab)
        if not m:
            continue
        # the gloss has to open right where the term closes; searching a wide window
        # just finds the NEXT term's gloss and calls this one covered
        close = body_minus_vocab.find("</a>", m.end())
        if close == -1:
            continue
        after = strip_tags(body_minus_vocab[close + 4:close + 204]).lstrip()
        if not re.match(r"\(.{12,}|[—–].{12,}|--.{12,}|,\s+(?:a|an|the|which|meaning)\s+.{10,}",
                        after):
            unglossed.append(name)
    if unglossed:
        WARN("first use carries a link but no inline gloss: " + ", ".join(unglossed[:6]) +
             " — a reader who does not click should still get a clause saying what it is")

    # ---------- body -> vocabulary: the undefined-term check ----------
    if terms_path:
        listed = read_terms(terms_path)
        defined = {norm(t) for t in terms}
        for t in listed:
            if norm(t) not in defined:
                FAIL(f'"{t}" is in {os.path.basename(terms_path)} but has no #vocab entry '
                     f"— that is a term the reader is left to guess")
        INFO(f"{len(listed)} terms in the reading ledger, {len(defined)} defined")

        body_order = "".join(secs.get(s, "") for s in
                             ["tldr", "what-matters", "diagram", "method",
                              "results", "code", "takeaways"])
        for name, tid in term_ids.items():
            rx = term_regex(name)
            if not rx:
                continue
            linked = re.search(r'href=["\']#' + re.escape(tid) + r'["\']', body_order)
            if not linked:
                continue
            if rx.search(strip_tags(strip_svg(body_order[:linked.start()]))):
                WARN(f'"{name}" is used in the body before the link to its definition '
                     f"— link the FIRST occurrence")
    else:
        WARN("no --terms ledger given: the auditor checked that definitions are used, but "
             "could NOT check that every term used is defined — the failure that matters most")

    # ---------- Principle 1: #intuition is jargon-free ----------
    intro_html = secs.get("intuition", "")
    intro_txt = strip_tags(strip_svg(intro_html)) + " " + svg_label_text(intro_html)
    stray_txt = strip_tags(strip_svg(stray)) + " " + svg_label_text(stray)
    for t in terms:
        if norm(t) in exempt:
            continue
        rx = term_regex(t)
        if not rx:
            continue
        if rx.search(intro_txt):
            FAIL(f'#intuition uses the vocabulary term "{t}" — that section must explain the '
                 f"paper without it (or mark its <dt> data-ok-in-intuition if it is only the "
                 f"method's name)")
        elif rx.search(stray_txt):
            WARN(f'the vocabulary term "{t}" appears in a caption or SVG label outside any '
                 f"section — if that visual is the problem picture, reword it")
    n_intro = len(strip_tags(strip_svg(intro_html)).split())
    if n_intro < 120:
        WARN(f"#intuition is {n_intro} words — it has four beats to cover (background, what "
             f"broke, what a fix needs, what they did); under ~120 usually means one is missing")
    # the ceiling is on the beats: the nutshell and the analogy are the compressed
    # parts, so counting them would punish exactly the wrong thing
    n_beat_words = sum(len(strip_tags(b).split()) for b in
                       re.findall(r'<div class="beat".*?</div>', intro_html, flags=re.S | re.I))
    if n_beat_words > 400:
        WARN(f"the beats run {n_beat_words} words — they are meant to be four short moves, not "
             f"four essays. Background needed only for completeness belongs on the shelf in "
             f"#vocab, not in front of the reader.")

    # ---------- Principle 1: nutshell, beats, analogy, gist ----------
    nut = re.search(r'<div class="nutshell".*?</div>', intro_html, flags=re.S | re.I)
    if not nut:
        FAIL('#intuition has no <div class="nutshell"> — the two jargon-free sentences a reader '
             "could repeat an hour later are the first thing the section owes them")
    else:
        n_nut = len(strip_tags(nut.group(0)).split())
        if n_nut > 110:
            WARN(f"the nutshell is {n_nut} words — it is two sentences, not a summary; "
                 f"write it last, when you can be brief")
        elif n_nut < 15:
            FAIL(f"the nutshell is {n_nut} words — too short to name both the broken thing "
                 f"and the fix")

    n_beats = len(re.findall(r'<div class="beat"', intro_html, re.I))
    if n_beats < 4:
        FAIL(f"#intuition has {n_beats} <div class=\"beat\"> block(s), needs 4: background, "
             f"what went wrong, what a fix would need, what they did and why it works. Named "
             f"beats, not one block of prose — the reader is orienting and labels let them.")

    ana = re.search(r'<div class="analogy"([^>]*)>(.*?)</div>', clean, flags=re.S | re.I)
    if not ana:
        FAIL('no <div class="analogy"> — reach for one, then say where it breaks. If none is '
             'honest, say so in <div class="analogy" data-no-analogy="reason">.')
    elif "data-no-analogy" not in ana.group(1) and "breaks" not in ana.group(2):
        FAIL('the analogy has no "breaks" clause — an analogy without its breaking point '
             "quietly misleads, which is worse than no analogy")

    meth = secs.get("method", "")
    meth_minus_worked = re.sub(r'<div class="worked".*?</div>', " ", meth, flags=re.S | re.I)
    n_h3 = len(re.findall(r"<h3\b", meth_minus_worked, re.I))
    n_gist = len(re.findall(r'class="gist"', meth_minus_worked, re.I))
    if n_h3 and n_gist < n_h3:
        FAIL(f'#method has {n_h3} step heading(s) but {n_gist} <p class="gist"> line(s) — every '
             f"step opens in plain words before the precise version. A reader lost at step 2 is "
             f"lost for the rest of the report, and it is the formal statement that loses them.")
    elif not n_h3 and n_gist == 0:
        WARN('#method has no <h3> steps and no .gist line — if the method is one block, it still '
             "owes the reader a plain-words sentence before the notation")

    # ---------- Principle 4: numbers ----------
    unsourced = {}
    for sid, html in secs.items():
        if sid in ("provenance", "vocab"):
            continue
        scan_numbers(sid, html, unsourced)
    scan_numbers("(figure outside any section)", stray, unsourced)
    for sid, hits in unsourced.items():
        label = sid if sid.startswith("(") else "#" + sid
        FAIL(f"{label}: number(s) with no source chip — {', '.join(hits)}")

    chips = re.findall(r'<span class="src"[^>]*title=["\']([^"\']*)["\'][^>]*>(.*?)</span>',
                       clean, flags=re.S | re.I)
    for title, inner in chips:
        if title.strip().lower() in VAGUE_SRC or strip_tags(inner).lower() in VAGUE_SRC:
            FAIL(f'source chip is not specific enough: title="{title}" '
                 f'text="{strip_tags(inner)}" — name a table, section, figure or file')
    INFO(f"{len(chips)} source chips")

    if claims_path:
        known = set(VALUE_PAT.findall(open(claims_path, encoding="utf-8").read()))
        missing = []
        for m in re.finditer(r'<span class="num"[^>]*>(.*?)<span class="src"', clean, flags=re.S):
            for v in VALUE_PAT.findall(strip_tags(m.group(1))):
                if v not in known and v.rstrip("0").rstrip(".") not in known:
                    missing.append(v)
        for v in sorted(set(missing)):
            FAIL(f"the figure {v} is chipped in the report but absent from "
                 f"{os.path.basename(claims_path)} — you did not read it, you recalled it")
        INFO(f"claims ledger: {len(known)} recorded values")
    else:
        WARN("no --claims ledger given: chips were checked for shape, but no number was "
             "checked against something you actually read")

    # ---------- code tier ----------
    if "code" in secs and not any(t.lower() in secs["code"].lower() for t in TIERS):
        FAIL("#code has no access-tier label (Reviewed / Inferred from paper / "
             "User-provided / Not accessed)")

    # ---------- Principle 5: takeaways has three real parts ----------
    tk = secs.get("takeaways", "")
    heads = [strip_tags(h) for h in re.findall(r"<h3\b[^>]*>(.*?)</h3>", tk, flags=re.S | re.I)]
    for label, pat in TAKEAWAY_PARTS:
        if not any(re.search(pat, h, re.I) for h in heads):
            FAIL(f'#takeaways has no "{label}" part — it needs all three: where this '
                 f"transfers, limits, and what is still open")
    n_tk = len(strip_tags(tk).split())
    if n_tk < 120:
        FAIL(f"#takeaways is {n_tk} words — this is the section only you can write; a "
             f"one-liner means the judgment was skipped")
    if len(re.findall(r"<li\b", tk)) < 2:
        WARN('#takeaways "still open" should carry 2-4 bullets')

    whos = re.findall(r'<span class="who"[^>]*data-who=["\']([^"\']+)["\']', tk, re.I)
    if len(whos) < 3:
        FAIL(f'#takeaways tags {len(whos)} limit(s) with <span class="who" data-who="…">, '
             f"needs at least 3 — each limit says whether the paper admits it or you found it")
    if "ours" not in [w.lower() for w in whos]:
        FAIL('no limit is tagged data-who="ours" — at least one has to be yours. A limitation '
             "the authors list took no reading to find; the one you found is why the reader "
             "came to you. Look for an assumption that only holds on their data, a cost hidden "
             "in preprocessing, a baseline that is not apples-to-apples, a knob tuned per "
             "dataset and never ablated.")

    # ---------- Principle 2: flourish ----------
    prose_html = "".join(v for k, v in secs.items() if k not in PROSE_SKIP) + stray
    prose = strip_tags(strip_svg(prose_html))
    low = prose.lower()
    # the shelf is reference material, so it is read for flourish but not counted
    # against the prose budget
    counted = strip_tags(strip_svg(
        "".join(v for k, v in secs.items() if k not in PROSE_SKIP | {"vocab"}) + stray))
    for w in BANNED:
        hits = list(re.finditer(r"\b" + re.escape(w) + r"\b", low))
        for m in hits[:3]:
            WARN(f'flourish word "{w}" - ...{prose[max(0, m.start()-40):m.start()+len(w)+40]}...')
        if len(hits) > 3:
            WARN(f'flourish word "{w}" - and {len(hits)-3} more occurrence(s)')
    for m in list(re.finditer(r"\bsignificantl?y\b", low))[:3]:
        if not re.match(r"[\s,]*(?:by\s*)?[\(\d]", low[m.end():m.end() + 30]):
            WARN(f'"significantly" without a number - '
                 f'...{prose[max(0, m.start()-40):m.start()+60]}...')

    # ---------- length ----------
    n = len(counted.split())
    if n < 650:
        WARN(f"{n} words of prose — thin unless this is a workshop paper (aim 900-1500)")
    elif n > 1800:
        WARN(f"{n} words of prose — over budget (aim 900-1500); replace paragraphs with a "
             f"visual or a worked example, or move background to the shelf in #vocab, rather "
             f"than deleting explanation")
    else:
        INFO(f"{n} words of prose (aim 900-1500)")

    if "worked" not in clean:
        FAIL("no .worked example block — trace one concrete input through the method. If the "
             'method genuinely cannot be traced, say why in a <div class="worked" '
             'data-no-worked-example="reason"> block.')
    return list(fails), list(warns), list(infos)


def print_report(path, fails, warns, infos):
    w = max(len(os.path.basename(path)) + 14, 52)
    print("=" * w)
    print(f"  audit: {os.path.basename(path)}")
    print("=" * w)
    for m in fails: print(f"FAIL  {m}")
    for m in warns: print(f"WARN  {m}")
    for m in infos: print(f"ok    {m}")
    print("-" * w)
    print(f"{len(fails)} fail - {len(warns)} warn")


def main(path, terms_path=None, claims_path=None):
    f, w, i = audit(path, terms_path, claims_path)
    print_report(path, f, w, i)
    if f:
        print("\nFix every FAIL in notes/content.html and re-run.")
    return 2 if f else 0


if __name__ == "__main__":
    argv = sys.argv[1:]
    pos, opts, i = [], {}, 0
    while i < len(argv):
        if argv[i].startswith("--"):
            key = argv[i][2:]
            if "=" in key:
                k, v = key.split("=", 1)
                opts[k] = v
            elif i + 1 < len(argv):
                opts[key] = argv[i + 1]
                i += 1
        else:
            pos.append(argv[i])
        i += 1
    if not pos:
        print(__doc__)
        sys.exit(1)
    sys.exit(main(pos[0], opts.get("terms"), opts.get("claims")))
