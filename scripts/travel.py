"""Travel Map: writes the stats, the country list and the map data from data/travel.json into index.html.

The map itself (images/world.svg) is drawn by js/main.js; what this writes is the part that also has to work
without JavaScript and for search engines: the code-style stats and the list of countries.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "travel.json"
MARKS = {
    "stats": ("<!-- travel:stats:start -->", "<!-- travel:stats:end -->"),
    "list": ("<!-- travel:list:start -->", "<!-- travel:list:end -->"),
}


def load():
    if not DATA.exists():
        return []
    rows = json.loads(DATA.read_text(encoding="utf-8")).get("countries", [])
    for r in rows:
        r["code"] = r["code"].upper()
    return rows


def flag(code):
    return "".join(chr(0x1F1E6 + ord(ch) - 65) for ch in code if "A" <= ch <= "Z")


def years(r):
    return str(r["from"]) if r["from"] == r["to"] else f'{r["from"]}–{r["to"]}'


def render_stats(rows):
    e = html.escape
    if not rows:
        return '<div class="tm-stats code"><span class="l"><b class="v">countries_visited</b> = <span class="s">0</span>;</span></div>'
    continents = len({r["region"] for r in rows})
    homes = [r for r in rows if r.get("home")]
    last = max(r["from"] for r in rows)
    latest = [r["name"] for r in rows if r["from"] == last]
    data = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
    return (
        f'<script type="application/json" id="travelData">{data}</script>\n'
        '    <div class="tm-stats code" id="tmStats">'
        f'<span class="l"><b class="v">countries_visited</b> = <span class="s">{len(rows)}</span>; <span class="cm">// of 193 UN Member States</span></span>'
        f'<span class="l"><b class="v">continents</b> = <span class="s">{continents}</span>;</span>'
        + (f'<span class="l"><b class="v">home[]</b> = {{{", ".join(chr(34) + e(r["name"]) + chr(34) for r in homes)}}};</span>' if homes else "")
        + f'<span class="l"><b class="v">latest</b> = <span class="s">"{e(", ".join(latest))}"</span>; <span class="cm">// {last}</span></span>'
        "</div>"
    )


def render_list(rows):
    e = html.escape
    items = "".join(
        f'<li data-k="{e(r["region"])}"><button type="button" data-c="{e(r["code"])}"{" class=" + chr(34) + "home" + chr(34) if r.get("home") else ""}>'
        f'<span class="fl" aria-hidden="true">{flag(r["code"])}</span><span class="tn">{e(r["name"])}</span>'
        f'<span class="ty">{years(r)}</span></button></li>'
        for r in sorted(rows, key=lambda r: r["name"]))
    return f'<ul class="tm-list" id="tmList">{items}</ul>'


def apply(page):
    rows = load()
    for key, (start, end) in MARKS.items():
        a, b = page.find(start), page.find(end)
        if a < 0 or b < 0:
            continue
        body = render_stats(rows) if key == "stats" else render_list(rows)
        page = page[:a] + start + "\n    " + body + "\n    " + end + page[b + len(end):]
    return page
