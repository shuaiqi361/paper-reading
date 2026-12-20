#!/usr/bin/env python3
"""
build_report.py — wrap a content fragment in the report shell.

    python3 build_report.py content.html -o /mnt/user-data/outputs/report.html

`content.html` holds ONLY the page content: a <header> block followed by the
<section> elements, in the order the scaffold reference gives. No doctype, no
<head>, no <style>, no <main>, no <body>. This script supplies all of that and
inlines assets/report.css, so the stylesheet never has to be retyped and the
result is still a single self-contained file.

The title comes from the fragment's <h1>; pass --title to override it.
Stdlib only, Python 3.9+. Exit 2 on a problem worth stopping for.
finish_report.py imports build() — normally you run that, not this.
"""
import argparse, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CSS = os.path.join(os.path.dirname(HERE), "assets", "report.css")

SHELL = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
{css}
</style>
</head>
<body>
<main>
{content}
</main>
</body>
</html>
"""


class BuildError(Exception):
    pass


def build(content_path, out, title=None, css_path=CSS):
    """Write the finished report. Returns a one-line summary; raises BuildError."""
    if not os.path.exists(content_path):
        raise BuildError(f"no such file: {content_path}")
    if not os.path.exists(css_path):
        raise BuildError(f"stylesheet not found: {css_path}")

    content = open(content_path, encoding="utf-8").read().strip()
    css = open(css_path, encoding="utf-8").read().strip()

    # The fragment is content only. Catching a hand-built shell here is the whole
    # point of the script: it means the boilerplate got retyped anyway. SVGs carry
    # their own <defs><style>, which is correct and must not trip the check.
    outside_svg = re.sub(r"<svg\b.*?</svg>", " ", content, flags=re.S | re.I)
    for pat, msg in [
        (r"<!doctype", "a <!doctype> — the fragment is content only, the shell is added here"),
        (r"<html\b", "an <html> tag"),
        (r"<body\b", "a <body> tag"),
        (r"<main\b", "a <main> tag"),
        (r"<style\b", "a page-level <style> block — report.css is inlined for you "
                      "(a <style> inside an <svg> is fine and is not what tripped this)"),
    ]:
        if re.search(pat, outside_svg, re.I):
            raise BuildError(f"the content file contains {msg}. Strip it and re-run — "
                             f"everything outside <header> and <section> is this script's job.")

    if not title:
        m = re.search(r"<h1\b[^>]*>(.*?)</h1>", content, re.S | re.I)
        title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else "Paper reading"

    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    body = SHELL.format(title=title, css=css, content=content)
    with open(out, "w", encoding="utf-8") as f:
        f.write(body)

    n_svg = len(re.findall(r"<svg\b", content, re.I))
    n_sec = len(re.findall(r"<section\b", content, re.I))
    return f"built {out}  ({len(body):,} bytes · {n_sec} sections · {n_svg} visuals)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("content", help="the fragment: <header> + <section> elements")
    ap.add_argument("-o", "--out", required=True, help="where to write the finished report")
    ap.add_argument("--title", help="page <title>; defaults to the fragment's <h1>")
    ap.add_argument("--css", default=CSS, help="stylesheet to inline (default: the skill's)")
    a = ap.parse_args()
    try:
        print(build(a.content, a.out, a.title, a.css))
    except BuildError as e:
        print(f"build_report: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
