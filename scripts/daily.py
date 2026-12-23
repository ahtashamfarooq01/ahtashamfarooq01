"""Puts today's quote in README.md. Runs every night on GitHub Actions."""
import datetime as dt
import re
import sys
from pathlib import Path

from quotes import QUOTES

README = Path(__file__).resolve().parent.parent / "README.md"
PAKISTAN = dt.timezone(dt.timedelta(hours=5))

# optional argument: a date such as 2026-12-31, to preview that day
day = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.datetime.now(PAKISTAN).date()
text, by = QUOTES[day.toordinal() % len(QUOTES)]
block = f"<!-- quote -->\n> {text}<br>\n> {by}\n<!-- /quote -->"
readme, found = re.subn(r"<!-- quote -->.*?<!-- /quote -->", lambda _: block, README.read_text(encoding="utf-8"), flags=re.S)
if found != 1:
    raise SystemExit("README.md must contain the quote markers exactly once")
README.write_text(readme, encoding="utf-8", newline="\n")
print(f"{day}: {text} ({by})")
