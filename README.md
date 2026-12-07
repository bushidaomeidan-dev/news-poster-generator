# News Poster Generator

A data-driven broadsheet poster that sums up one day's world news in a
single image.

![The 5 December 2026 poster](entry.png)

`poster.py` renders a newspaper-style front page from a structured JSON
file of the day's stories: a lead story with a key statistic and a small
bar chart, a grid of six further stories across regions, and a markets
strip. Layout, wrapping, and type sizing are computed from the data, so a
new day only needs a new JSON file — no drawing code changes.

## How it works

- **Input:** `stories-20261205.json` — date line, lead story (headline,
  summary, big stat, chart bars), six grid stories, and market closes.
  Headlines are paraphrased and each story carries its source attribution.
- **Rendering:** Pillow (`PIL`) only — serif display type for headlines,
  sans for summaries and labels, drawn at 2× and downscaled for clean
  edges. Text is wrapped and shrunk to fit its column automatically.
- **Deterministic output:** the same JSON always produces the same PNG.
  Re-running the command below reproduces the committed `entry.png`
  byte-for-byte (SHA-256
  `5966ea6cc3939fedff6b6b30fb897b5a098c70fe2be04bb2e5d64eb1f03b61f2`).

## Run it

```bash
pip install Pillow
python3 poster.py stories-20261205.json entry.png
```

To make a poster for another day, copy `stories-20261205.json`, replace
the stories and market figures, and point `poster.py` at the new file.

`main.py` is the contest harness entry point: it copies the rendered
`entry.png` to the output directory (or writes a minimal fallback PNG if
the poster is missing) and checks the size and dimensions.

## About this piece

Built for the make.fun `news-image-20261205` contest ("Sum up 5
December's world news in one image", $100 pool), submitted as entry
`01a24c2f-3431-754b-9f74-fc7718bb1514` (commit `b3b87bf`). The contest
closed on 2026-12-07. Final result: **rank 15469 of 21317** (final
judging completed 2026-12-07; the paid places were the top 50, so this
entry finished outside the prize places).

## Layout

- `poster.py` — the generator: JSON in, broadsheet PNG out.
- `stories-20261205.json` — the 5 December 2026 story data.
- `entry.png` — the rendered poster (1024×1024).
- `main.py` — contest harness entry point.
- `LICENSE` — MIT.
