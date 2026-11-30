"""Write the talks list in README.md from the blog's _data/talks.yml.

A talk with a date in the future (Asia/Seoul) is listed as upcoming; once the
date passes it moves into the past talks. Only entries of kind "Talk" count.
"""
import datetime as dt
import re
import sys
import urllib.request
from zoneinfo import ZoneInfo

import yaml

SOURCE = "https://raw.githubusercontent.com/bzantium/bzantium.github.io/main/_data/talks.yml"
MAX_PAST = 3
START, END = "<!-- TALKS-LIST:START -->", "<!-- TALKS-LIST:END -->"


def main(readme="README.md"):
    talks = yaml.safe_load(urllib.request.urlopen(SOURCE, timeout=30).read())
    today = dt.datetime.now(ZoneInfo("Asia/Seoul")).date()
    upcoming, past = [], []
    for t in talks:
        if t.get("kind") != "Talk":
            continue
        date = t.get("date")
        line = f"[{t['title']}]({t['url']}) | {t['event']}"
        if isinstance(date, dt.date) and date >= today:
            upcoming.append(f"- **Upcoming:** {line}, {date:%b} {date.day}")
        else:
            past.append(f"- {line}")
    lines = upcoming + past[:MAX_PAST]
    text = open(readme, encoding="utf-8").read()
    block = f"{START}\n" + "\n".join(lines) + f"\n{END}"
    new, n = re.subn(re.escape(START) + r".*?" + re.escape(END), block, text, flags=re.S)
    if n != 1:
        sys.exit("talks markers not found in README.md")
    open(readme, "w", encoding="utf-8").write(new)


if __name__ == "__main__":
    main(*sys.argv[1:])
