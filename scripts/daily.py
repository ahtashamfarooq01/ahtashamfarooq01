"""Paints today's quote and date on the truck. Runs every night on GitHub Actions."""
import datetime as dt
import json
import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAKISTAN = dt.timezone(dt.timedelta(hours=5))


def main():
    # optional argument: a date such as 2026-12-31, to preview that day
    day = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.datetime.now(PAKISTAN).date()
    lettering = json.loads((ROOT / "art/lettering.json").read_text(encoding="utf-8"))
    quotes = lettering["quotes"]
    quote = quotes[day.toordinal() % len(quotes)]
    label = escape(f'Ahtasham Farooq. Quote of the day: "{quote["text"]}" {quote["by"]}', quote=True)

    truck = (ROOT / "art/template.svg").read_text(encoding="utf-8")
    truck = truck.replace("{LABEL}", label).replace("<!--QUOTE-->", quote["art"])
    truck = truck.replace("<!--DATE-->", lettering["dates"][f"{day.month}-{day.day}"])
    (ROOT / "art/truck.svg").write_text(truck, encoding="utf-8", newline="\n")

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    text, found = re.subn(r'(src="art/truck\.svg" alt=")[^"]*', lambda m: m[1] + label, text)
    if found != 1:
        raise SystemExit("README.md must contain the truck image exactly once")
    readme.write_text(text, encoding="utf-8", newline="\n")
    print(f'{day}: {quote["text"]} ({quote["by"]})')


if __name__ == "__main__":
    main()
