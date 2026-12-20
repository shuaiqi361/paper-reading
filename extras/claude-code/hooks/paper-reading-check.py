#!/usr/bin/env python3
"""Claude Code Stop hook for the paper-reading skill (optional; not part of the skill bundle).

If the session's working directory holds a paper-reading run (notes/content.html written in
the last PAPER_READING_HOOK_HOURS hours, default 12), refuse to stop until
scripts/finish_report.py --final passes on the current content. Exit 2 sends the findings
back to the model; exit 0 lets the stop through.

    PAPER_READING_SKILL_DIR   skill location (default ~/.claude/skills/paper-reading)

It blocks a given stop at most once (stop_hook_active), so a FAIL the model cannot fix ends
up in front of the user instead of looping. Stdlib only, Python 3.9+.
"""
import hashlib, json, os, subprocess, sys, time


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        event = {}
    if event.get("stop_hook_active"):
        return 0
    notes = os.path.join(event.get("cwd") or os.getcwd(), "notes")
    content = os.path.join(notes, "content.html")
    hours = float(os.environ.get("PAPER_READING_HOOK_HOURS", "12"))
    if not os.path.exists(content) or time.time() - os.path.getmtime(content) > hours * 3600:
        return 0

    run_path = os.path.join(notes, "run.json")
    if not os.path.exists(run_path):
        print("paper-reading: notes/content.html exists but finish_report.py has never run on it. "
              "Run SKILL_DIR/scripts/finish_report.py notes -o OUT/short_name.html, then the "
              "cold-reader pass, then the same command with --final.", file=sys.stderr)
        return 2
    run = json.load(open(run_path, encoding="utf-8"))
    sha = hashlib.sha256(open(content, "rb").read()).hexdigest()
    if run.get("passed") and run.get("final") and run.get("content_sha256") == sha:
        return 0

    skill = os.path.expanduser(os.environ.get("PAPER_READING_SKILL_DIR",
                                              "~/.claude/skills/paper-reading"))
    script = os.path.join(skill, "scripts", "finish_report.py")
    if not os.path.exists(script):
        return 0          # skill not where we expected: never block on our own misconfiguration
    p = subprocess.run([sys.executable, script, notes, "-o", run["out"], "--final"],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    if p.returncode == 0:
        return 0
    print("paper-reading: the report is not finished — finish_report.py --final says:\n" +
          p.stdout[-4000:], file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
