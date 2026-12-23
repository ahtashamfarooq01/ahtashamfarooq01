"""Updates the daily quote and pushes it to GitHub. Started by the Windows task "GitHub daily quote".

Safe to run many times a day: it only commits when the quote has changed.
The result of the latest run is in daily.log.
"""
import datetime as dt
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# never wait for a sign-in window; fail and try again next hour
ENV = os.environ | {"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never", "PYTHONIOENCODING": "utf-8"}


def run(*cmd):
    r = subprocess.run(cmd, cwd=ROOT, env=ENV, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL,
                       capture_output=True, timeout=120, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if r.returncode:
        raise RuntimeError(f"{' '.join(cmd[:2])} failed: {(r.stderr or r.stdout).strip()}")
    return r.stdout.strip()


def publish():
    if run("git", "branch", "--show-current") != "main":
        raise RuntimeError("the folder is not on the main branch")
    run("git", "pull", "--rebase", "--autostash", "origin", "main")
    result = run(sys.executable, "scripts/daily.py")
    if run("git", "status", "--porcelain", "README.md"):
        run("git", "commit", "-m", "Update daily quote", "--", "README.md")
    if run("git", "rev-list", "origin/main..main"):
        run("git", "push", "origin", "main")
        return "published " + result
    return "already up to date " + result


try:
    message, code = publish(), 0
except Exception as e:
    message, code = f"ERROR {e}", 1
(ROOT / "daily.log").write_text(f"{dt.datetime.now():%Y-%m-%d %H:%M} {message}\n", encoding="utf-8")
sys.exit(code)
