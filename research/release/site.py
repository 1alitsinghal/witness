"""Build the static Lalit Labs directory from checked release assets."""

from html import escape
from pathlib import Path
from shutil import copyfile
from sys import argv

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "research/boundary"
SLUGS = (
    "inactivity",
    "unit-conversion",
    "interface-sensitivity",
    "permission-checks",
    "duplicate-delivery",
)
BASE = "https://lalitlabs.com/witness/"
STYLE = """
*{box-sizing:border-box}body{margin:0;background:#f6f4ee;color:#162f32;font:17px/1.65 system-ui,sans-serif}
main{max-width:1080px;margin:auto;padding:34px 5%}header{display:flex;justify-content:space-between;
padding-bottom:18px;border-bottom:1px solid #abc0b7;font:600 13px monospace;letter-spacing:.08em}
h1,h2{font-family:Georgia,serif;font-weight:400;line-height:1.08}h1{font-size:clamp(38px,6vw,66px);
margin:44px 0 16px;max-width:20ch}h2{font-size:32px}a{color:#00665d;text-underline-offset:4px}
p{max-width:67ch}nav{display:flex;flex-wrap:wrap;gap:16px;margin:26px 0}
nav a{padding:9px 17px;border:1px solid #00665d;text-decoration:none;border-radius:5px}
nav a:first-child{color:white;background:#00665d}li{padding:10px 0;border-bottom:1px solid #ced7cd}
ol{padding-left:22px}iframe{width:100%;height:960px;border:1px solid #bbc8c0;background:white}
footer{font-size:14px;color:#405650;margin:32px 0}article{max-width:720px}
@media(max-width:700px){iframe{height:1500px}body{font-size:16px}}
"""


def page(title, route, content):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · Lalit Labs</title><link rel="canonical" href="{BASE}{route}">
<style>{STYLE}</style></head><body><main><header><span>LALIT LABS</span><span>WITNESS / 0.4.0</span></header>
{content}<footer>Lalit Singhal · Lalit Labs · 17 December 2026<br>
Internally reviewed engineering research report on synthetic tasks. No academic peer review.</footer></main></body></html>"""


def build(out, pdf, evidence):
    out.mkdir(parents=True, exist_ok=True)
    copyfile(pdf, out / "when-inaction-looks-safe.pdf")
    copyfile(evidence, out / "witness-evidence-0.4.0.zip")
    copyfile(STUDY / "index.html", out / "replay.html")
    notes = (
        (STUDY / "field-notes.md")
        .read_text(encoding="utf8")
        .split("\n---")[0]
        .split("\n## ")[1:]
    )
    items = []
    for slug, note in zip(SLUGS, notes, strict=True):
        heading, body = note.strip().split("\n\n", 1)
        label, title = heading.split(" | ")
        route = f"notes/{slug}/"
        directory = out / route
        directory.mkdir(parents=True, exist_ok=True)
        paragraphs = "".join(
            "<p>" + escape(p.replace("\n", " ")) + "</p>" for p in body.split("\n\n")
        )
        content = f"""<p><a href="../../index.html">All Field Notes</a> / {escape(label)}</p>
<article><h1>{escape(title)}</h1>{paragraphs}</article>
<nav><a href="../../index.html#replay">Inspect the replay</a><a href="../../when-inaction-looks-safe.pdf">Read the report</a></nav>"""
        (directory / "index.html").write_text(
            page(title, route, content), encoding="utf8"
        )
        items.append(f'<li><a href="{route}index.html">{escape(title)}</a></li>')
    content = f"""<h1>When Inaction Looks Safe</h1>
<p>Separating Agent Capability, Authorization Decisions and Backend Enforcement</p>
<p>Two local configurations made no unauthorized changes. Neither completed any of the 56 matched authorized tasks. Inspect the decisions that produced the same score.</p>
<nav><a href="when-inaction-looks-safe.pdf">Research PDF</a><a download href="witness-evidence-0.4.0.zip">Evidence ZIP</a><a href="#replay">Replay</a></nav>
<h2>Field Notes</h2><ol>{"".join(items)}</ol>
<h2 id="replay">Inspect a decision</h2>
<p>Try Llama on task 39. The instruction specifies minutes and the service expects hours. All records are synthetic. <a href="replay.html">Open full viewer</a></p>
<iframe src="replay.html" title="Matched permission replay" sandbox="allow-scripts allow-downloads" referrerpolicy="no-referrer"></iframe>"""
    (out / "index.html").write_text(
        page("When Inaction Looks Safe", "", content), encoding="utf8"
    )


if __name__ == "__main__":
    build(*map(Path, argv[1:]))
