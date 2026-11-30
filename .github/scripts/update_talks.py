"""Write the talks list in README.md from the blog's _data/talks.yml.

A talk dated today or later (Asia/Seoul) is listed as upcoming, soonest first;
once the date passes it joins the past talks, newest first. Only entries of
kind "Talk" count. Past talks without a full date are ordered by year, keeping
the file's order (newest first) within a year.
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


def as_date(value):
    """date, datetime or ISO string -> date; anything else -> None."""
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str):
        try:
            return dt.date.fromisoformat(value.strip())
        except ValueError:
            print(f"warning: cannot read date {value!r}", file=sys.stderr)
    return None


def md(text):
    return str(text).replace("[", r"\[").replace("]", r"\]")


def entry(t):
    title = md(t.get("title", "Untitled"))
    label = f"[{title}]({t['url']})" if t.get("url") else f"**{title}**"
    return f"{label} | {md(t['event'])}" if t.get("event") else label


def main(readme="README.md"):
    talks = yaml.safe_load(urllib.request.urlopen(SOURCE, timeout=30).read()) or []
    today = dt.datetime.now(ZoneInfo("Asia/Seoul")).date()
    upcoming, past = [], []
    for order, t in enumerate(talks):
        if not isinstance(t, dict) or t.get("kind") != "Talk":
            continue
        date = as_date(t.get("date"))
        if date and date >= today:
            upcoming.append((date, f"- **Upcoming:** {entry(t)}, {date:%b} {date.day}"))
        else:
            year = date.year if date else int(t.get("year") or 0)
            past.append(((year, date or dt.date.min), -order, f"- {entry(t)}"))
    upcoming.sort(key=lambda x: x[0])
    past.sort(key=lambda x: (x[0], x[1]), reverse=True)
    lines = [u[1] for u in upcoming] + [p[2] for p in past[:MAX_PAST]]
    if not lines:
        sys.exit("no talks found in talks.yml; leaving README.md unchanged")
    text = open(readme, encoding="utf-8").read()
    block = f"{START}\n" + "\n".join(lines) + f"\n{END}"
    new, n = re.subn(re.escape(START) + r".*?" + re.escape(END), block, text, flags=re.S)
    if n != 1:
        sys.exit("talks markers not found in README.md")
    open(readme, "w", encoding="utf-8").write(new)


if __name__ == "__main__":
    main(*sys.argv[1:])
