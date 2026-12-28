"""Rebuild 1-talk-script.pdf: the spoken script split by speaker, with pictures from slides/index.html.

Edit the words in TALK and BACKUP, then run: python _source/build_talk_script.py
"""
import tempfile
from pathlib import Path

from build_speaking_guide import DECK, HERE, chrome, clock

PACE = 125  # words a minute

# speaker -> list of (slide number, slide name, what to point at, paragraphs to say)
TALK = {
    "Hadi": [
        (1, "Title", "", [
            "Hi everyone. I'm Hadi, and with me are Abdallah and Ali. Our paper is from CVPR 2024, and it forecasts how green the land will be over the next 100 days."]),
        (2, "The agricultural problem", "The Inputs box, on your last sentence.", [
            "Imagine a farmer who hears that the next few weeks will be dry. What will that do to one field? The paper measures it with NDVI, a greenness score.",
            "But the same weather affects each field differently. Wheat and maize can move in opposite directions even when they grow side by side. So a model needs the past weeks and the surrounding land, as well as the weather."]),
        (3, "Earlier work and contributions", "Down the left column, then the green box.", [
            "Earlier global models use pixels so big that many fields blur into one. Field-scale models were trained to make realistic images, and an image can look real while the plants in it are wrong.",
            "Their main dataset, EarthNet2021, also missed many clouds and had no normal year to compare with. So the authors built a new dataset and a new model, and compared it with many others."]),
        (4, "The proposed AI methodology", "The grey box, along the weather bar, then the red box.", [
            "This timeline is the whole task. On the left, the model gets the last 50 days of satellite images, plus an elevation map. The weather bar runs through the next 100 days too, because the question is how green the land gets if the weather does this. The red box is that forecast.",
            "Abdallah will show you the model."]),
    ],
    "Abdallah": [
        (5, "Architecture and workflow", "The arrows in order, ending at the plus sign.", [
            "Thanks, Hadi. From the left, a vision transformer reads each image and describes every small patch along with what's around it, while a small network reads the weather. Then the model hides the cloudy patches and all the future images, but it keeps the future weather.",
            "Next, a second transformer follows each patch through its 30 dates. Space comes first because field borders don't move, so the model reads the surroundings only once per image.",
            "At the plus sign, it takes the last clear greenness value and predicts how far each future date moves away from it. Plants usually change slowly, so that works well."]),
        (6, "Datasets and evaluation metrics", "The OOD-t row, then \"Cloud mask\" on the right.", [
            "The data covers Europe, with almost 24,000 training squares. The main test uses two years the model never saw, and the other two tests move to new regions.",
            "The new cloud mask is also much better than the old one. Ali has the results."]),
    ],
    "Ali": [
        (7, "Reported results", "Row 2, the last row, the NSE column, then the last column.", [
            "Thanks, Abdallah. The second row is the climatology, or normal year: each pixel's average greenness for that time of year. The Contextformer, in the last row, beats it on every metric, and beats or ties every other model.",
            "The biggest gain is in NSE, which compares the error with always guessing the pixel's average. One is perfect, and below zero is worse than guessing. The normal year gets minus 0.34, the Contextformer 0.09.",
            "Outperformance, the last column, is how often a model beats the normal year on at least three of the four metrics. Here that's 67 percent of the squares."]),
        (8, "Three experiments", "The orange bars, then the bullets on the left.", [
            "Three experiments show where that comes from. Without the weather, the orange bars, every model they tested gets worse. When they shuffle the pixels, R squared drops from 0.62 to 0.55, so the neighbours matter.",
            "And improving the model part by part raises outperformance from 46 to 67 percent."]),
        (9, "Limitations and our topic", "Each bullet, then the green box.", [
            "It has limits, though. Harvest and mowing are hard to predict from the weather, so the later season is harder. In new regions, the lead over the normal year gets smaller. And the model was given the weather that really happened, while in real life we'd only have a forecast.",
            "Our topic is crop water stress, and we want to warn people before a field turns brown. This paper gives us the forecast, but we'd still have to build the warning."]),
        (10, "Thank you", "", ["Thank you. We're happy to take your questions."]),
    ],
}

BACKUP = [
    (12, "The paper's architecture figure", "someone asks for detail on the model", [
        "This is the same model as in our diagram, drawn by the authors. The masks, the date and the weather come in on the left. In the middle, one vision encoder reads each image, and the green transformer follows each patch along time. The decoders on the right add the predicted change to the last clear NDVI."]),
    (13, "An example forecast", "someone asks what a forecast looks like", [
        "This is one test square in Romania with several crop fields, and the model follows the season of each one. The white areas are clouds, which don't count in the score. Further ahead, the maps get smoother and lose detail."]),
    (14, "What each part adds", "someone asks which part matters most, or why not a bigger model", [
        "Training the encoder further helps most: it goes from 46.1 to 62.3 percent. Starting from the last clear value brings it to 65.1, and hiding the cloudy patches on top gives the final 66.8. The bigger model reaches 67.3, but its R squared drops a little, to 0.61."]),
    (15, "Seasons and new places", "someone asks about new regions, or 2021 against 2022", [
        "On the left are the new regions. In OOD-s the error is the same as the normal year's, 0.15, and only R squared is better. The charts on the right compare 2021 in blue with 2022 in orange. 2022 was predicted better until September, and then the order switches."]),
    (16, "Full results table", "someone asks about a model that isn't on slide 7", [
        "These are all the models, in four groups. From the top: no machine learning, one pixel at a time, the EarthNet2021 models as published, and the ones trained in this study. Prophet, in the second group, beats the normal year on 60.6 percent of the squares, but it uses six years of history per pixel."]),
]

CSS = """
@page { size: A4; margin: 15mm 18mm 13mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; color: #1b1d21; font: 10.4pt/1.5 "IBM Plex Sans", "Segoe UI", sans-serif; }
p { margin: 0; }
.tag { color: #96122b; font-weight: 600; font-size: 9.5pt; }
h1 { font-size: 22pt; line-height: 1.25; margin: 0 0 3mm; font-weight: 600; }
.page { break-before: page; }
.meta { color: #3a3f46; margin-bottom: 5mm; }
table { width: 100%; border-collapse: collapse; font-size: 12pt; margin: 5mm 0 7mm; }
th { font-size: 9.5pt; text-align: left; padding: 2mm 0; border-bottom: .4mm solid #1b1d21; }
td { padding: 3mm 0; border-bottom: .3mm solid #d9d6cf; }
td:first-child { color: #96122b; font-weight: 600; }
ol { margin: 2mm 0 0; padding-left: 6mm; font-size: 11.5pt; } li { margin-bottom: 2mm; }
h2 { font-size: 13pt; margin: 0 0 2.5mm; font-weight: 600; display: flex; justify-content: space-between; }
h2 span { font-size: 10.4pt; color: #96122b; }
section { display: grid; grid-template-columns: 50mm 1fr; gap: 0 6mm; break-inside: avoid; margin-bottom: 2.5mm; }
section h2 { grid-column: 1 / 3; border-top: .3mm solid #d9d6cf; padding-top: 2.5mm; }
img { display: block; width: 100%; border: .3mm solid #d9d6cf; border-radius: 1mm; }
.cue { margin-top: 2mm; font-size: 9.5pt; line-height: 1.4; } .cue b { color: #96122b; }
.say { font: 12.4pt/1.38 "Source Serif 4", Georgia, serif; margin-bottom: 2mm; }
"""


def main():
    tmp = Path(tempfile.mkdtemp())

    def block(n, name, cue, paras, right=""):
        chrome("--window-size=1280,720", "--force-device-scale-factor=1.5",
               f"--screenshot={tmp / f'{n}.png'}", f"{DECK.as_uri()}#/{n}")
        cue = f'<p class="cue">{cue}</p>' if cue else ""
        img = "" if name == "Thank you" else f'<img src="{n}.png" alt="">'  # keeps the last speaker on one page
        say = "".join(f'<p class="say">{p}</p>' for p in paras)
        return f'<section><h2>Slide {n}. {name}<span>{right}</span></h2><div>{img}{cue}</div><div>{say}</div></section>'

    rows, pages, start = "", "", 0
    for who, slides in TALK.items():
        begin, body = start, ""
        for n, name, cue, paras in slides:
            secs = round(len(" ".join(paras).split()) * 60 / PACE)
            body += block(n, name, cue and f"<b>Point at</b> {cue}", paras, f"{secs} s, starts at {clock(start)}")
            start += secs
        span = f"{slides[0][0]} to {slides[-1][0]}"
        rows += f"<tr><td>{who}</td><td>{span}</td><td>{clock(begin)}</td><td>{clock(start - begin)}</td></tr>"
        pages += f'<h1 class="page">{who}</h1><p class="meta">Slides {span}. You start at {clock(begin)} and speak for {clock(start - begin)}.</p>{body}'
    back = "".join(block(n, name, f"<b>Open it if</b> {cue}.", paras) for n, name, cue, paras in BACKUP)

    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Talk script</title>
<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,400&family=IBM+Plex+Sans:wght@400;600&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<p class="tag">Paper presentation: GreenEarthNet and Contextformer</p>
<h1>Talk script</h1>
<p class="meta">Find your name and turn to your page. The words in the large type are what you say.</p>
<table><tr><th>Speaker</th><th>Slides</th><th>Starts at</th><th>Speaks for</th></tr>{rows}
<tr><td>Everyone</td><td>12 to 16, backup</td><td>Questions only</td><td></td></tr></table>
<h2>To rehearse</h2>
<ol><li>Read your part aloud once with a timer.</li>
<li>Learn your first and last sentence by heart. Those are the handovers.</li>
<li>Run the whole talk together. It should take about {clock(start)} at {PACE} words a minute.</li></ol>
{pages}
<h1 class="page">Everyone: backup slides</h1>
<p class="meta">Skip these in the talk. If a question needs one, press O in the deck and pick it. Whoever answers says the text.</p>
{back}</body></html>"""
    (tmp / "script.html").write_text(page, encoding="utf-8")
    chrome("--no-pdf-header-footer", f"--print-to-pdf={HERE / '1-talk-script.pdf'}", (tmp / "script.html").as_uri())
    print("1-talk-script.pdf:", clock(start))


if __name__ == "__main__":
    main()
