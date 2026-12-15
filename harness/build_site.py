#!/usr/bin/env python3
"""Build the one-page site from the play and the results.

  python3 harness/build_site.py --play scenes/a/round-0.md --out site/index.html

Reads the play markdown, the hero figure (SVG if present), and a small JSON of
numbers (results/site-numbers.json, written by hand from REPORT.md), and emits a
single self-contained HTML page: no framework, no JavaScript.
"""
import argparse
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
HEAD = re.compile(r"(?m)^(?:#+\s*)?(?:ACT\s+[IVX]+[.,]?\s*)?(?:SCENE|Scene)\s+(\d+)\b.*$")
HAND = re.compile(r"^\s*\[(S\+F|S|F)\]\s*(?:[-\u2014:]\s*(.*))?$", re.M)

CSS = """
:root{--ink:#1b1a17;--paper:#f7f4ec;--faded:#6b6459;--rule:#d9d2c2;--s:#7a2e2e;--f:#2e4a7a;--sf:#5a4a7a}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.6 Georgia,'Iowan Old Style',serif}
main{max-width:760px;margin:0 auto;padding:64px 24px 96px}
h1{font-size:44px;line-height:1.05;margin:0 0 8px;letter-spacing:-.01em}
.sub{color:var(--faded);font-style:italic;margin:0 0 40px}
.label{display:inline-block;border:1px solid var(--rule);border-radius:999px;padding:2px 10px;font-size:12px;
  letter-spacing:.08em;text-transform:uppercase;color:var(--faded);font-family:ui-sans-serif,system-ui,sans-serif}
.note{background:#fffdf6;border:1px solid var(--rule);padding:16px 20px;margin:24px 0;font-size:15px}
.stats{display:flex;flex-wrap:wrap;gap:28px;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);
  padding:20px 0;margin:32px 0}
.stat b{display:block;font-size:26px;line-height:1.1}
.stat span{color:var(--faded);font-size:13px;font-family:ui-sans-serif,system-ui,sans-serif}
figure{margin:40px 0}
figure svg,figure img{width:100%;height:auto}
figcaption{color:var(--faded);font-size:14px;margin-top:8px}
.scene{margin:56px 0 0;padding-top:8px}
.scene h2{font-size:15px;letter-spacing:.14em;text-transform:uppercase;color:var(--faded);
  font-family:ui-sans-serif,system-ui,sans-serif;font-weight:600;border-top:1px solid var(--rule);padding-top:20px}
.hand{font-family:ui-sans-serif,system-ui,sans-serif;font-size:12px;letter-spacing:.06em;padding:2px 8px;border-radius:4px;
  color:#fff;margin-left:8px;vertical-align:2px}
.hand.S{background:var(--s)}.hand.F{background:var(--f)}.hand.SF{background:var(--sf)}
.verse{white-space:pre-wrap}
.verse p{margin:0}
.prose{white-space:normal}
.prose p{margin:0 0 1em}
.speech{direction:ltr}
footer{border-top:1px solid var(--rule);margin-top:72px;padding-top:24px;color:var(--faded);font-size:14px}
a{color:inherit}
"""


def split_scenes(text):
    heads = [(m.start(), m.group(0).strip()) for m in HEAD.finditer(text)]
    out = []
    for i, (pos, head) in enumerate(heads):
        end = heads[i + 1][0] if i + 1 < len(heads) else len(text)
        out.append((head, text[pos:end]))
    return out or [("The play", text)]


def render_scene(head, body):
    m = HAND.search(body)
    hand = m.group(1) if m else ""
    why = (m.group(2) or "").strip() if m else ""
    body = HAND.sub("", body)
    badge = f'<span class="hand {hand.replace("+", "")}">{html.escape(hand)}</span>' if hand else ""
    # verse keeps its line breaks, prose is joined into paragraphs
    lines = body.strip().split("\n")
    long_lines = sum(1 for l in lines if len(l) > 72)
    cls = "prose" if long_lines > len(lines) / 2 else "verse"
    return (f'<section class="scene"><h2>{html.escape(head)}{badge}</h2>'
            f'<div class="{cls}">{html.escape(body.strip())}</div>'
            + (f'<p class="sub" style="font-size:14px">- {html.escape(why)}</p>' if why else "")
            + "</section>")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--play", required=True)
    ap.add_argument("--out", default="site/index.html")
    ap.add_argument("--figure", default="results/hero.svg")
    ap.add_argument("--numbers", default="results/site-numbers.json")
    a = ap.parse_args()

    play = pathlib.Path(a.play).read_text()
    fig = pathlib.Path(a.figure)
    nums = pathlib.Path(a.numbers)
    numbers = json.loads(nums.read_text()) if nums.exists() else []
    figure_html = ""
    if fig.exists():
        inner = fig.read_text()
        inner = inner[inner.find("<svg"):] if "<svg" in inner else f'<img src="{fig.name}" alt="">'
        figure_html = f'<figure>{inner}<figcaption>{html.escape(str(numbers[0]["caption"]) if numbers else "")}</figcaption></figure>'

    stats = "".join(f'<div class="stat"><b>{html.escape(str(n["value"]))}</b>'
                    f'<span>{html.escape(str(n["label"]))}</span></div>' for n in numbers[1:])

    scenes = "\n".join(render_scene(h, b) for h, b in split_scenes(play))
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cardenio - a stylometrically audited reconstruction</title>
<style>{CSS}</style></head>
<body><main>
<span class="label">SubQ Contextmaxxing - Built with Savant</span>
<h1>Cardenio</h1>
<p class="sub">A stylometrically audited AI reconstruction of the lost 1613 play by Shakespeare and Fletcher.</p>
<div class="note"><strong>This is an AI reconstruction.</strong> It is not Shakespeare's or
Fletcher's text. The scenes were written by a machine reading their works; the hand labels
are its judgement, tested with the same stylometry scholars use on <em>Henry VIII</em>.</div>
<div class="stats">{stats}</div>
{figure_html}
{scenes}
<footer><p><a href="./blind.html">Blind test: which of these three is Shakespeare?</a></p>
Corpus in one request: Shakespeare, the Beaumont and Fletcher canon, Shelton's 1612
<em>Don Quixote</em>, Theobald's <em>Double Falshood</em>. Model: SubQ Savant 1.4.
</main></body></html>"""
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page)
    print(f"wrote {out} ({len(page):,} bytes)")


if __name__ == "__main__":
    main()
