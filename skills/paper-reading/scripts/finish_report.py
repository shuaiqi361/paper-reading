#!/usr/bin/env python3
"""
finish_report.py — build, audit and check a paper-reading run in one command.

    python3 finish_report.py NOTES_DIR -o OUT.html            # build + audit + ledgers
    python3 finish_report.py NOTES_DIR -o OUT.html --final    # + cold-reader verdict resolved

NOTES_DIR holds the run's working files:
    content.html      the fragment (<header> + <section>s) you wrote
    claims.md         one line per number, written while reading
    terms.md          one line per term, written while reading
    relevance.md      what the search of the user's own context found (or "nothing")
    cold_reader.json  --final only; format in references/cold-reader.md

Prints every finding, writes NOTES_DIR/run.json, and exits
    0  done (WARNs may remain: justify each in one line on handover)
    2  at least one FAIL: fix content.html / the ledgers and re-run
    1  usage error
Stdlib only, Python 3.9+.
"""
import argparse, hashlib, json, os, re, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_report    # noqa: E402
import audit_report    # noqa: E402

NUM = re.compile(r"\d+(?:\.\d+)?")


def ledger_lines(path):
    if not os.path.exists(path):
        return None
    return [l for l in open(path, encoding="utf-8").read().splitlines()
            if l.strip() and not l.lstrip().startswith("#")]


def check_ledgers(notes, fails):
    claims = ledger_lines(os.path.join(notes, "claims.md"))
    terms = ledger_lines(os.path.join(notes, "terms.md"))
    if claims is None:
        fails.append("notes/claims.md is missing — transcribe the numbers extraction into it "
                     "(one line per number: value | metric | setting | compared to | location | url)")
    elif not any(NUM.search(l) for l in claims):
        fails.append("notes/claims.md has no numbers in it")
    if terms is None:
        fails.append("notes/terms.md is missing — one term per line, every acronym and coined word "
                     "you met while reading")
    elif not terms:
        fails.append("notes/terms.md is empty")
    if not os.path.exists(os.path.join(notes, "relevance.md")):
        fails.append("notes/relevance.md is missing — record what the search of the user's own "
                     "context found, or that it found nothing")


def section(html, sid):
    m = re.search(r'<section[^>]*\bid=["\']' + re.escape(sid) + r'["\'][^>]*>(.*?)</section>',
                  html, flags=re.S | re.I)
    return m.group(1) if m else ""


def check_cold_reader(notes, report_path, fails):
    path = os.path.join(notes, "cold_reader.json")
    if not os.path.exists(path):
        fails.append("notes/cold_reader.json is missing — run the cold-reader pass "
                     "(references/cold-reader.md) and record its verdict")
        return
    try:
        v = json.load(open(path, encoding="utf-8"))
    except ValueError as e:
        fails.append(f"notes/cold_reader.json does not parse: {e}")
        return
    answers = v.get("answers") or {}
    findings = v.get("findings") or []
    if not isinstance(findings, list):
        fails.append("cold_reader.json: findings must be a list")
        return
    unanswerable = {str(f.get("item", "")).lower() for f in findings
                    if f.get("kind") == "unanswerable"}
    for key in ("problem", "method", "takeaways_new"):
        if len(str(answers.get(key) or "").split()) < 5 and key not in unanswerable:
            fails.append(f'cold_reader.json: answers.{key} is empty and there is no '
                         f'"unanswerable" finding for it — the verdict is incomplete')

    html = audit_report.strip_comments(open(report_path, encoding="utf-8").read())
    vocab = section(html, "vocab")
    defined = {audit_report.norm(audit_report.strip_tags(re.sub(r"<span.*?</span>", "", d, flags=re.S)))
               for d in re.findall(r"<dt\b[^>]*>(.*?)</dt>", vocab, flags=re.S | re.I)}
    body = audit_report.strip_tags(audit_report.strip_svg(
        re.sub(r'<section[^>]*\bid=["\'](?:vocab|provenance)["\'].*?</section>', " ", html,
               flags=re.S | re.I)))
    claims_txt = open(os.path.join(notes, "claims.md"), encoding="utf-8").read() \
        if os.path.exists(os.path.join(notes, "claims.md")) else ""
    known = set(NUM.findall(claims_txt))

    for f in findings:
        kind, item = f.get("kind", "?"), str(f.get("item", "")).strip()
        res = str(f.get("resolution", "")).strip()
        if not res:
            fails.append(f'cold-reader finding has no resolution: {kind} "{item}" — fix it and set '
                         f'resolution to "fixed: …", or "kept: <reason>"')
            continue
        if not res.lower().startswith("fixed"):
            continue
        # "fixed" is a claim the report can be checked against
        if kind == "unexplained_term":
            rx = audit_report.term_regex(item)
            if audit_report.norm(item) not in defined and rx and rx.search(body):
                fails.append(f'cold-reader term "{item}" is marked fixed but still appears in the '
                             f"body with no #vocab entry")
        elif kind == "uncheckable_number":
            for val in NUM.findall(item):
                if val not in known and re.search(r"(?<![\d.])" + re.escape(val) + r"(?![\d])", body):
                    fails.append(f'cold-reader number "{item}" is marked fixed but {val} is still in '
                                 f"the report and absent from notes/claims.md")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("notes", help="the run's notes/ directory")
    ap.add_argument("-o", "--out", required=True, help="where to write the finished report")
    ap.add_argument("--title", help="page <title>; defaults to the fragment's <h1>")
    ap.add_argument("--final", action="store_true",
                    help="also require notes/cold_reader.json with every finding resolved")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 1 if e.code else 0

    notes = a.notes
    content = os.path.join(notes, "content.html")
    fails = []
    check_ledgers(notes, fails)

    try:
        print(build_report.build(content, a.out, a.title))
    except build_report.BuildError as e:
        fails.append(f"build: {e}")
        for m in fails:
            print(f"FAIL  {m}")
        return 2

    af, aw, ai = audit_report.audit(a.out, os.path.join(notes, "terms.md")
                                    if os.path.exists(os.path.join(notes, "terms.md")) else None,
                                    os.path.join(notes, "claims.md")
                                    if os.path.exists(os.path.join(notes, "claims.md")) else None)
    if a.final:
        before = len(fails)
        check_cold_reader(notes, a.out, fails)
        if len(fails) == before:
            ai.append("cold-reader verdict complete, every finding resolved")
    audit_report.print_report(a.out, fails + af, aw, ai)

    n_fail = len(fails) + len(af)
    with open(os.path.join(notes, "run.json"), "w", encoding="utf-8") as f:
        json.dump({"out": os.path.abspath(a.out),
                   "content_sha256": hashlib.sha256(open(content, "rb").read()).hexdigest(),
                   "fails": n_fail, "warns": len(aw), "final": a.final,
                   "passed": n_fail == 0, "time": time.strftime("%Y-%m-%dT%H:%M:%S")}, f, indent=1)

    if n_fail:
        print("\nFix every FAIL in notes/ and re-run this command.")
        return 2
    if not a.final:
        print("\nnext: cold-reader pass → notes/cold_reader.json, one fix pass, then re-run with --final")
    else:
        print("\ndone: deliver the report; justify any remaining WARN in one line")
    return 0


if __name__ == "__main__":
    sys.exit(main())
