"""Builds the site from data/YYYY-MM-DD.json. Run: python3 build.py"""
import json, re, sys
from datetime import date
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).parent
TOPICS = ["Nations and war", "Church", "Revival", "Israel", "Technology", "Health and need", "North Carolina"]
FIELDS = ["topic", "title", "news", "view", "verse", "source", "url"]

def load(path):
    day = json.loads(path.read_text(encoding="utf-8"))
    assert day["date"] == path.stem, f"{path.name}: date does not match file name"
    assert len(day["stories"]) == 15, f"{path.name}: needs exactly 15 stories"
    for s in day["stories"]:
        for f in FIELDS:
            assert s.get(f, "").strip(), f"{path.name}: missing {f} in {s.get('title')}"
        assert s["topic"] in TOPICS, f"{path.name}: unknown topic {s['topic']}"
        assert re.match(r"https?://", s["url"]), f"{path.name}: bad link in {s['title']}"
    return day

def nice(d):
    d = date.fromisoformat(d)
    return f"{d:%A, %B} {d.day}, {d.year}"

def page(title, desc, body, up):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="icon" href="{up}icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@75..125,400..900&display=swap">
<link rel="stylesheet" href="{up}style.css">
</head>
<body id="top">
{body}
<footer><div class="wrap row"><a class="name" href="{up or './'}">Lambo Show</a><a href="{up}archive.html">Past days</a><a href="#top">Back to top</a></div></footer>
</body>
</html>
"""

def edition(day, up):
    lead, rest = day["stories"][0], day["stories"][1:]
    used = [t for t in TOPICS if any(s["topic"] == t for s in rest)]
    buttons = "".join(f'<button type="button" aria-pressed="{str(t == "All stories").lower()}">{e(t)}</button>' for t in ["All stories"] + used)
    cards = "\n".join(f"""<article data-topic="{e(s['topic'])}">
<p class="topic">{e(s['topic'])}</p>
<h3>{e(s['title'])}</h3>
<p>{e(s['news'])}</p>
<div class="view"><p><strong>Commentary.</strong> {e(s['view'])}</p><p class="verse">{e(s['verse'])}</p></div>
<p><a class="src" href="{e(s['url'])}">Read it at {e(s['source'])}</a></p>
</article>""" for s in rest)
    body = f"""<header><div class="wrap">
<div class="row"><a class="name" href="{up or './'}">Lambo Show</a><nav aria-label="Main"><a href="#stories">Today's 15</a><a href="#about">How we report</a><a href="{up}archive.html">Past days</a></nav></div>
<div class="hero"><p class="date">{nice(day['date'])}</p>
<h1>Today's news, read with an open Bible</h1>
<p class="tag">Fifteen stories a day. What happened, where to read it, and what Scripture brings to mind.</p></div></div>
<svg class="sun" role="img" aria-label="Chi Rho, an early Christian symbol for Christ, inside a rising sun" viewBox="0 0 300 300"><circle cx="150" cy="150" r="150" fill="#ffe3c7"/><path d="M150 186V46H166A26 26 0 0 1 166 98H150M98 108L202 172M202 108L98 172" fill="none" stroke="#2a0f2e" stroke-width="13"/></svg>
</header>
<main>
<section class="lead" aria-label="Lead story"><div class="wrap">
<div><p class="topic">Top story · {e(lead['topic'])}</p><h2>{e(lead['title'])}</h2><p>{e(lead['news'])}</p><p><a class="btn" href="{e(lead['url'])}">Read it at {e(lead['source'])}</a></p></div>
<div class="leadview"><p class="topic">Commentary</p><p>{e(lead['view'])}</p><p class="verse">{e(lead['verse'])}</p></div>
</div></section>
<section id="stories" class="wrap"><h2 id="heading">The rest of today's 15</h2>
<div class="filters" role="group" aria-label="Filter stories by topic">{buttons}</div>
<div class="grid">
{cards}
</div></section>
<section id="about" class="wrap"><h2>How we report</h2><div class="grid">
<div><h3>Reported news only</h3><p>We choose news reports, not opinion pieces, and link every story to its source.</p></div>
<div><h3>Commentary is marked</h3><p>The shaded boxes are our reflection. Everything outside them is reporting.</p></div>
<div><h3>No date-setting</h3><p>We connect events to Scripture. We don't claim to know the day or the hour.</p></div>
</div></section>
</main>
<script>
const bs=[...document.querySelectorAll('.filters button')],as=document.querySelectorAll('article'),h=document.getElementById('heading'),all=h.textContent;
bs.forEach((b,i)=>b.onclick=()=>{{bs.forEach(x=>x.setAttribute('aria-pressed',x===b));h.textContent=i?b.textContent:all;as.forEach(a=>a.hidden=i>0&&a.dataset.topic!==b.textContent)}});
</script>"""
    return page(f"Lambo Show | {nice(day['date'])}", "Fifteen news stories a day, with sources, commentary and Scripture.", body, up)

days = [load(p) for p in sorted((ROOT / "data").glob("*.json"), reverse=True)]
if not days:
    sys.exit("No data files")
(ROOT / "archive").mkdir(exist_ok=True)
(ROOT / "index.html").write_text(edition(days[0], ""), encoding="utf-8")
for d in days:
    (ROOT / "archive" / f"{d['date']}.html").write_text(edition(d, "../"), encoding="utf-8")
items = "".join(f'<li><a href="archive/{d["date"]}.html">{nice(d["date"])}</a><br>{e(d["stories"][0]["title"])}</li>' for d in days)
(ROOT / "archive.html").write_text(page("Past days | Lambo Show", "Past daily editions.", f'<header><div class="wrap"><div class="row"><a class="name" href="./">Lambo Show</a></div></div></header><main class="wrap"><h1 class="small">Past days</h1><ul class="days">{items}</ul></main>', ""), encoding="utf-8")
print("Built", len(days), "edition(s), latest", days[0]["date"])
