# Study and rehearsal files

For learning the paper and practising the talk. The versions we submit are in [output/](../output/).

| Open | When you want to |
|---|---|
| [1-talk-script.pdf](1-talk-script.pdf) | rehearse: the words to say, one page per speaker, then the backup slides |
| [2-speaking-guide.pdf](2-speaking-guide.pdf) | prepare for questions: what to point at and an answer for each likely question |
| [3-summary.pdf](3-summary.pdf) | understand the report: same sections, simpler words, 4 pages |
| [4-fixes-for-submitted-version.md](4-fixes-for-submitted-version.md) | correct the report and slides before submitting |
| [slides/index.html](slides/index.html) | show the slides (O lists them, P opens the presenter view) |

## Changing something

The files that make the PDFs are in `_source/`. Run these from this folder:

| To change | Edit | Then run |
|---|---|---|
| the talk script | `_source/build_talk_script.py` | `python _source/build_talk_script.py` |
| the speaking guide | the notes in `slides/index.html` | `python _source/build_speaking_guide.py` |
| the summary | `_source/3-summary.tex` | any LaTeX compiler, then move the PDF here |

If you change how a slide looks, run both Python commands, because both PDFs contain pictures of the slides.

`_source/summary-html-version/` holds the first version of the summary, made as a web page. `3-summary.pdf` replaces it.
