#!/usr/bin/env python3
"""End-to-end tests for the paper-reading scripts on a small but complete fixture.

    python3 tests/test_pipeline.py          # from the repo root; any Python 3.9+

Each case copies tests/fixture/notes to a temp dir, optionally breaks it, runs a
script, and checks the exit code (and, where it matters, a line of output).
"""
import json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "skills", "paper-reading", "scripts")
FIX = os.path.join(ROOT, "tests", "fixture", "notes")
PY = sys.executable


def run(script, *args):
    p = subprocess.run([PY, os.path.join(S, script)] + list(args),
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    return p.returncode, p.stdout


def notes_copy(tmp):
    d = os.path.join(tmp, "notes")
    shutil.copytree(FIX, d)
    for junk in ("run.json",):
        if os.path.exists(os.path.join(d, junk)):
            os.remove(os.path.join(d, junk))
    return d


def edit(path, old, new):
    s = open(path, encoding="utf-8").read()
    assert old in s, f"fixture text not found: {old[:40]}"
    open(path, "w", encoding="utf-8").write(s.replace(old, new, 1))


def case_pass(tmp, n):
    rc, out = run("finish_report.py", n, "-o", os.path.join(tmp, "r.html"))
    return rc == 0 and "0 fail - 0 warn" in out and json.load(open(os.path.join(n, "run.json")))["passed"], out


def case_pass_final(tmp, n):
    rc, out = run("finish_report.py", n, "-o", os.path.join(tmp, "r.html"), "--final")
    return rc == 0 and "0 fail" in out, out


def case_final_no_verdict(tmp, n):
    os.remove(os.path.join(n, "cold_reader.json"))
    rc, out = run("finish_report.py", n, "-o", os.path.join(tmp, "r.html"), "--final")
    return rc == 2 and "cold_reader.json is missing" in out, out


def case_final_unresolved(tmp, n):
    p = os.path.join(n, "cold_reader.json")
    v = json.load(open(p)); v["findings"][0]["resolution"] = ""
    json.dump(v, open(p, "w"))
    rc, out = run("finish_report.py", n, "-o", os.path.join(tmp, "r.html"), "--final")
    return rc == 2 and "has no resolution" in out, out


def case_final_false_fix(tmp, n):
    p = os.path.join(n, "cold_reader.json")
    v = json.load(open(p)); v["findings"][0]["resolution"] = "fixed: added it"
    json.dump(v, open(p, "w"))
    rc, out = run("finish_report.py", n, "-o", os.path.join(tmp, "r.html"), "--final")
    return rc == 2 and '"Sintel" is marked fixed' in out, out


def case_final_empty_answer(tmp, n):
    p = os.path.join(n, "cold_reader.json")
    v = json.load(open(p)); v["answers"]["method"] = ""
    json.dump(v, open(p, "w"))
    rc, out = run("finish_report.py", n, "-o", os.path.join(tmp, "r.html"), "--final")
    return rc == 2 and "answers.method is empty" in out, out


def case_missing_beat_and_chip(tmp, n):
    c = os.path.join(n, "content.html")
    edit(c, '<div class="beat">\n    <h3>Background</h3>', '<div class="nobeat">\n    <h3>Background</h3>')
    edit(c, "running <span", "running 17 times faster, <span")
    rc, out = run("finish_report.py", n, "-o", os.path.join(tmp, "r.html"))
    return rc == 2 and "3 <div class=\"beat\">" in out and "no source chip" in out, out


def case_recalled_number(tmp, n):
    edit(os.path.join(n, "content.html"), ">1.92<span", ">1.87<span")
    rc, out = run("finish_report.py", n, "-o", os.path.join(tmp, "r.html"))
    return rc == 2 and "1.87 is chipped" in out, out


def case_missing_ledger(tmp, n):
    os.remove(os.path.join(n, "terms.md"))
    rc, out = run("finish_report.py", n, "-o", os.path.join(tmp, "r.html"))
    return rc == 2 and "terms.md is missing" in out, out


def case_shell_retyped(tmp, n):
    c = os.path.join(n, "content.html")
    s = open(c).read(); open(c, "w").write("<!doctype html>\n" + s)
    rc, out = run("finish_report.py", n, "-o", os.path.join(tmp, "r.html"))
    rc2, _ = run("build_report.py", c, "-o", os.path.join(tmp, "r2.html"))
    return rc == 2 and rc2 == 2 and "<!doctype>" in out, out


def case_order_warn(tmp, n):
    c = os.path.join(n, "content.html")
    s = open(c).read()
    a, b = s.index('<section id="code">'), s.index('<section id="takeaways"')
    s = s[:a] + s[b:s.index('<section id="vocab">')] + s[a:b] + s[s.index('<section id="vocab">'):]
    open(c, "w").write(s)
    rc, out = run("finish_report.py", n, "-o", os.path.join(tmp, "r.html"))
    return rc == 0 and "not in reader order" in out, out


def case_audit_direct(tmp, n):
    run("finish_report.py", n, "-o", os.path.join(tmp, "r.html"))
    rc_ok, _ = run("audit_report.py", os.path.join(tmp, "r.html"),
                   "--terms", os.path.join(n, "terms.md"), "--claims", os.path.join(n, "claims.md"))
    open(os.path.join(n, "terms.md"), "a").write("Optical flow\n")
    rc_bad, out = run("audit_report.py", os.path.join(tmp, "r.html"),
                      "--terms", os.path.join(n, "terms.md"), "--claims", os.path.join(n, "claims.md"))
    rc_use, _ = run("audit_report.py")
    return (rc_ok, rc_bad, rc_use) == (0, 2, 1), out


def case_usage(tmp, n):
    rc, out = run("finish_report.py")
    return rc == 1, out


CASES = [v for k, v in list(globals().items()) if k.startswith("case_")]

if __name__ == "__main__":
    bad = 0
    for c in CASES:
        tmp = tempfile.mkdtemp(prefix="pr-test-")
        try:
            ok, out = c(tmp, notes_copy(tmp))
        except Exception as e:
            ok, out = False, repr(e)
        finally:
            pass
        print(f"{'PASS' if ok else 'FAIL'}  {c.__name__[5:]}")
        if not ok:
            bad += 1
            print("      " + out.replace("\n", "\n      ")[-2500:])
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"\n{len(CASES) - bad}/{len(CASES)} passed ({sys.version.split()[0]})")
    sys.exit(1 if bad else 0)
