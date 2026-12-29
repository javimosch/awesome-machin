#!/usr/bin/env python3
"""Generate docs/index.html for awesome-machin from README.md.

The README is the source of truth — this renders it as a browsable,
searchable directory page. Re-run after editing the README:

    python3 tools/gen-site.py
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
OUT = ROOT / "docs" / "index.html"

SECTION_RE = re.compile(r"^## (.+)$")
ITEM_RE = re.compile(r"^- \*\*\[(.+?)\]\((.+?)\)\*\*(?:\s*\*\((.+?)\)\*)?\s*—\s*(.+)$")
QUOTE_RE = re.compile(r"^> (.+)$")


def inline(md: str) -> str:
    """Markdown inline subset -> HTML."""
    s = html.escape(md, quote=False)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    return s


def parse(text: str):
    intro = []
    sections = []  # (title, note, items)
    cur = None
    for line in text.splitlines():
        m = SECTION_RE.match(line)
        if m:
            cur = [m.group(1).strip(), [], []]
            sections.append(cur)
            continue
        if cur is None:
            continue
        q = QUOTE_RE.match(line)
        if q:
            cur[1].append(inline(q.group(1)))
            continue
        it = ITEM_RE.match(line)
        if it:
            name, url, paren, desc = it.groups()
            desc_html = inline(desc)
            if paren:
                desc_html = f'<span class="note">({inline(paren)})</span> ' + desc_html
            cur[2].append((html.escape(name), url, desc_html))
    return sections


def anchor(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def main() -> int:
    sections = parse(README.read_text())
    total = sum(len(s[2]) for s in sections)
    nav = "".join(
        f'<a href="#{anchor(t)}">{html.escape(t)} <span class="n">{len(items)}</span></a>'
        for t, _, items in sections if items
    )
    body = []
    for title, notes, items in sections:
        if not items and not notes:
            continue
        body.append(f'<section id="{anchor(title)}"><h2>{html.escape(title)}'
                    f' <span class="n">{len(items)}</span></h2>')
        for n in notes:
            body.append(f'<p class="secnote">{n}</p>')
        body.append('<ul class="dir">')
        for name, url, desc in items:
            body.append(
                f'<li><a class="name" href="{url}">{name}</a>'
                f'<span class="dash">—</span> <span class="desc">{desc}</span></li>')
        body.append("</ul></section>")
    page = TEMPLATE.replace("{{NAV}}", nav).replace("{{BODY}}", "\n".join(body)) \
        .replace("{{COUNT}}", str(total))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(page)
    print(f"wrote {OUT} ({total} entries, {len(sections)} sections)")
    return 0


TEMPLATE = """<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>awesome-machin — everything built with MFL, the Machine-First Language</title>
<meta name="description" content="A curated directory of apps, tools, games and services built with machin (MFL): small static binaries, no runtime, written for the AI agent that writes them.">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:title" content="awesome-machin — the MFL directory">
<meta property="og:description" content="{{COUNT}} apps, tools, games and services built with machin — the Machine-First Language.">
<meta property="og:url" content="https://javimosch.github.io/awesome-machin/">
<meta property="og:image" content="https://javimosch.github.io/awesome-machin/og.png">
<meta name="twitter:card" content="summary_large_image">
<style>
:root{
  --bg:#0a0c10; --panel:#12161d; --border:#222932; --fg:#e6edf3;
  --muted:#8b97a4; --accent:#58e1a5; --accent2:#7aa2ff; --code:#070a0e;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);
  font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
a{color:var(--accent2);text-decoration:none} a:hover{text-decoration:underline}
code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
  background:var(--code);border:1px solid var(--border);border-radius:4px;
  padding:0 4px;font-size:.88em}
.wrap{max-width:960px;margin:0 auto;padding:0 20px}
header{padding:64px 0 28px;text-align:center}
.logo{width:88px;height:88px;display:block;margin:0 auto 16px}
.badge{display:inline-block;font-size:12px;color:var(--accent);
  border:1px solid var(--border);border-radius:999px;padding:3px 12px;margin-bottom:18px}
h1{font-size:clamp(34px,6vw,56px);margin:0;letter-spacing:-1.2px}
.tag{color:var(--muted);font-size:18px;margin:12px auto 8px;max-width:640px}
.tag b{color:var(--fg)} .tag i{color:var(--accent);font-style:normal}
.cta{margin-top:22px}
.cta a{display:inline-block;margin:0 5px 8px;padding:10px 18px;border-radius:8px;
  border:1px solid var(--border);font-weight:600}
.cta a.primary{background:var(--accent);color:#04150e;border-color:var(--accent)}
nav{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 88%,transparent);
  backdrop-filter:blur(8px);border-block:1px solid var(--border);
  display:flex;gap:14px;overflow-x:auto;padding:10px 20px;justify-content:center;flex-wrap:wrap}
nav a{white-space:nowrap;font-size:14px;color:var(--muted)}
nav a .n{color:var(--accent);font-size:12px}
.search{display:block;margin:26px auto 0;max-width:420px;width:100%}
.search input{width:100%;background:var(--panel);border:1px solid var(--border);
  border-radius:8px;color:var(--fg);padding:10px 14px;font:inherit;font-size:15px}
.search input:focus{outline:none;border-color:var(--accent)}
section{padding:30px 0 8px}
h2{font-size:24px;letter-spacing:-.4px;margin:0 0 6px}
h2 .n{color:var(--accent);font-size:15px;font-weight:500}
.secnote{color:var(--muted);margin-top:0}
ul.dir{list-style:none;margin:0;padding:0}
ul.dir li{padding:10px 12px;border-left:2px solid var(--border);margin:8px 0;
  background:linear-gradient(90deg,var(--panel),transparent 65%)}
ul.dir li:hover{border-left-color:var(--accent)}
a.name{font-weight:650;color:var(--fg)}
a.name:hover{color:var(--accent)}
.dash{color:var(--muted);margin:0 2px}
.desc{color:#b8c2cc;font-size:15px}
.desc .note{color:var(--muted);font-size:13px}
footer{padding:36px 0 60px;color:var(--muted);font-size:14px;border-top:1px solid var(--border)}
.hidden{display:none}
@media (prefers-color-scheme:light){
  :root{--bg:#f6f8fa;--panel:#eef1f5;--border:#d4dbe3;--fg:#1a2430;
    --muted:#57616e;--accent:#0d8a56;--accent2:#2b56c4;--code:#e8edf2}
  .cta a.primary{color:#fff}
}
</style></head>
<body>
<header><div class="wrap">
  <img class="logo" src="icon.svg" alt="machin logo">
  <span class="badge">awesome-machin · {{COUNT}} entries</span>
  <h1>awesome-machin</h1>
  <p class="tag">Everything built with <b>machin</b> — MFL, the <i>Machine-First Language</i>:
  a terse, type-inferred, agent-friendly language compiled to native code through C.
  Small static binaries, no runtime.</p>
  <div class="cta">
    <a class="primary" href="https://github.com/javimosch/machin">machin on GitHub</a>
    <a href="https://javimosch.github.io/machin/">machin site</a>
    <a href="https://play.intrane.fr">try it in the browser</a>
    <a href="https://github.com/javimosch/awesome-machin">this list</a>
  </div>
  <div class="search"><input id="q" type="search" placeholder="filter {{COUNT}} entries… (name or text)" autofocus></div>
</div></header>
<nav>{{NAV}}</nav>
<main class="wrap">
{{BODY}}
</main>
<footer><div class="wrap">
  New machin app? Open a PR on
  <a href="https://github.com/javimosch/awesome-machin">awesome-machin</a> adding a one-line entry —
  this page is generated from the README (<code>tools/gen-site.py</code>) so it can never drift.
  Mirror: <a href="https://machin-lang.intrane.fr">machin-lang.intrane.fr</a>.
</div></footer>
<script>
const q=document.getElementById('q'),lis=[...document.querySelectorAll('ul.dir li')];
q.addEventListener('input',()=>{const s=q.value.trim().toLowerCase();
  for(const li of lis)li.classList.toggle('hidden',s&&!li.textContent.toLowerCase().includes(s));
  for(const sec of document.querySelectorAll('main section')){
    sec.classList.toggle('hidden',s&&![...sec.querySelectorAll('li')].some(li=>!li.classList.contains('hidden')));
  }});
</script>
</body></html>
"""

if __name__ == "__main__":
    sys.exit(main())
