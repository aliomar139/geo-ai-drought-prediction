"""Rebuild 2-speaking-guide.pdf from the notes and slides in slides/index.html.

Run: python _source/build_speaking_guide.py   (needs Google Chrome and a connection for the fonts)
"""
import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]  # the test_human folder
DECK = HERE / "slides" / "index.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

CSS = """
@page { size: A4; margin: 16mm 18mm 14mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; color: #1b1d21; font: 10.4pt/1.5 "IBM Plex Sans", "Segoe UI", sans-serif; }
p { margin: 0; }
.tag { color: #96122b; font-weight: 600; font-size: 9.5pt; }
h1 { font-size: 22pt; line-height: 1.25; margin: 0 0 3mm; font-weight: 600; }
h2 { font-size: 13pt; margin: 0 0 2mm; font-weight: 600; display: flex; justify-content: space-between; align-items: baseline; }
h2 span { font-size: 10.4pt; color: #96122b; }
.lead { font: 12.5pt/1.5 "Source Serif 4", Georgia, serif; max-width: 160mm; margin-bottom: 5mm; }
table { width: 100%; border-collapse: collapse; font-size: 11pt; margin-bottom: 5mm; }
th { font-size: 9.5pt; text-align: left; padding: 2mm 0; border-bottom: .4mm solid #1b1d21; white-space: nowrap; }
td { padding: 2.25mm 0; border-bottom: .3mm solid #d9d6cf; vertical-align: top; }
td:first-child { color: #96122b; font-weight: 600; width: 12mm; }
th:first-child { padding-right: 4mm; }
th:nth-child(n+3), td:nth-child(n+3) { text-align: right; width: 20mm; }
section { break-inside: avoid; }
.page { break-before: page; }
.side { display: flex; gap: 6mm; margin-top: 8mm; flex-wrap: wrap; }
.side h2 { width: 100%; margin: 0 0 -3mm; }
.side img { width: 62mm; }
.side div { flex: 1; }
img { display: block; width: 150mm; border: .3mm solid #d9d6cf; border-radius: 1mm; }
.say { font: 13.4pt/1.5 "Source Serif 4", Georgia, serif; margin-top: 3.5mm; }
.side .say { margin-top: 0; }
.point { margin-top: 4mm; }
.point b { color: #96122b; margin-right: 2mm; }
.real { background: #fbf1dc; border-radius: 1mm; padding: 2.5mm 3.5mm; margin-top: 2.5mm; }
.real b { color: #7a4b00; margin-right: 2mm; }
.ask { margin: 4mm 0 0; }
.ask h3 { font-size: 10.4pt; margin: 0; }
dl { margin: 0; }
dt { font-weight: 600; margin-top: 2mm; }
dd { margin: 0; color: #3a3f46; }
.tight .say { margin-top: 2.5mm; font-size: 12.8pt; line-height: 1.42; }
.tight img { width: 132mm; }
.tight dt { margin-top: 1.2mm; }
.tight dl, .tight .real { line-height: 1.42; }
.backup { margin-bottom: 8mm; }
.backup .say { font-size: 11.4pt; margin-top: 2.5mm; }
"""


def clock(seconds):
    return f"{seconds // 60}:{seconds % 60:02d}"


def chrome(*args):
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--virtual-time-budget=8000", *args],
                   check=True, capture_output=True)


def main():
    html = DECK.read_text(encoding="utf-8")
    tmp = Path(tempfile.mkdtemp())
    rows, talk, backup, start = "", "", "", 0

    for n, sec in enumerate(re.findall(r"<section.*?</section>", html, re.S), 1):
        label = re.search(r'data-label="(.*?)"', sec)[1].removeprefix("Backup: ")
        secs = round(float(re.search(r'data-minutes="(.*?)"', sec)[1]) * 60)
        note = re.search(r"<template data-notes>(.*?)</template>", sec, re.S)[1]

        def part(cls):
            return re.findall(rf'<p class="{cls}">(.*?)</p>', note, re.S)

        if label == "Backup slides":
            continue
        chrome("--window-size=1280,720", "--force-device-scale-factor=1.5",
               f"--screenshot={tmp / f'{n}.png'}", f"{DECK.as_uri()}#/{n}")
        img = f'<img src="{n}.png" alt="">'
        say = "".join(f'<p class="say">{p}</p>' for p in part("say"))
        if not secs:
            title = label[0].upper() + label[1:]
            head = f"<h2>Slide {n}. {title}</h2>"
            backup += f'<section class="backup">{head}{img}{say}</section>'
            continue

        rows += f"<tr><td>{n}</td><td>{part('one')[0]}</td><td>{secs} s</td><td>{clock(start)}</td></tr>"
        start += secs
        head = f"<h2>Slide {n}. {label}<span>{secs} seconds</span></h2>"
        ask = re.search(r'<dl class="ask">(.*?)</dl>', note, re.S)
        if not ask:  # title and thank-you slides: small picture beside the words
            talk += f'<section class="side">{head}{img}<div>{say}</div></section>'
            continue
        extra = "".join(f'<p class="point"><b>Point at</b>{p}</p>' for p in part("point"))
        extra += "".join(f'<p class="real"><b>On the real slide</b>{p}</p>' for p in part("real"))
        extra += f'<div class="ask"><h3>If they ask</h3><dl>{ask[1]}</dl></div>'
        tight = " tight" if ask[1].count("<dt>") > 3 else ""
        talk += f'<section class="page{tight}">{head}{img}{say}{extra}</section>'

    near = round(start, -1)
    total = f"{near // 60} minutes {near % 60} seconds"
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Speaking guide</title>
<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,400&family=IBM+Plex+Sans:wght@400;600&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<p class="tag">Paper presentation: GreenEarthNet and Contextformer</p>
<h1>Speaking guide: the talk on one page</h1>
<p class="lead">Learn the ten lines below first. If you lose your place during the talk, say the line for that slide and move on.</p>
<table><tr><th>Slide</th><th>In one line</th><th>Time</th><th>Starts at</th></tr>{rows}</table>
<p>The full script on the next pages takes about {total} at a calm pace (125 words a minute). The slides follow the same order as the real deck. A yellow note marks a place where the real slide says something you should not repeat as it stands.</p>
{talk}
<h1 class="page" style="font-size:17pt">Backup slides</h1>
<p style="margin-bottom:4mm">Only for questions. Press O in the deck to jump to one.</p>
{backup}</body></html>"""
    (tmp / "guide.html").write_text(page, encoding="utf-8")
    chrome("--no-pdf-header-footer", f"--print-to-pdf={HERE / '2-speaking-guide.pdf'}", (tmp / "guide.html").as_uri())
    print("2-speaking-guide.pdf:", total)


if __name__ == "__main__":
    main()
