# Reproducing the messaging figure (61 activities, two images)

For an agent that has only the two repositories: this analysis repository (here called ANALYSIS; this folder stands in it as
`posted/messaging_61/`) and the data repository (DATA, release data-v1.2, whose `text/` folder holds the page texts; the check
reads it, the build does not).

## What the figure shows

Two images, `messaging_61_1.png` (3000 x 6965) and `messaging_61_2.png` (3000 x 6792), read from version **2026-12-07c** of the
catalogue (`versions/2026-12-07c/`).

- The 61 activities whose grade under the catalogue's test 3, "Paid or unattributed messaging to shift what audiences believe", is
  "paid for" and whose fit is "plain", of the 214 under the test. Every one is a row: its place, a stretch of 25 words or fewer from
  the quotation of one of its T3 rows graded "paid for", the document's title and page.
- The rows are grouped by what the quoted words name (seven classes, defined on the images and in `build/inputs/selection_rule.md`):
  image 1 draws ads and boosted posts, influencers and content creators, media and broadcasts; image 2 the rest.
- Image 1 has strips on top: all 214 under the test by grade and fit, the 61, the classes, the countries named, and a small strip
  of what the passages say of the source (6, 0, 55), with one sentence on each image's foot in the data owner's words.

Every string is a line of `elements.tsv`; `claims.tsv` gives each with its activity, row, document, page, grade and source.

## Inputs

Every file the build and the check open, with its sha256, is listed in `build/INPUTS.tsv` (34 entries). In short:

| path | repository | sha256 |
|---|---|---|
| `versions/2026-12-07c/catalogue_activities.tsv` | analysis | `e1d9857b677701cc0b4a3f68ecdd290047c1afb06465be05427ae86fe725b9d0` |
| `versions/2026-12-07c/catalogue_rows.tsv` | analysis | `e0c249ea1603527b5acb575c6a69f0e63cd6107dc721e26381b1e199c7b164bc` |
| `versions/2026-12-07c/CATALOGUE.md` | analysis | `31579e6b97bcabbadcb1c208cedca67fcbc813dc57ccef946223efa9a4b3b634` |
| `versions/2026-12-07c/cuts/CUTS.md` | analysis | `89c87b5386e39bd5881ea1225118a597515a71b5a210fcd223977aa5f4f39cb0` |
| `versions/2026-12-07c/cuts/audience.tsv` | analysis | `88fb26e44b3b45a23a9ae33ad1968ddef553a4d3c91328f8a4267a844dcf68df` |
| `row_tests.tsv` | analysis | `32d10e2ea2f9ff4a61c1eb7885936fe36fafc946813b2cbccd31af04c749ce25` |
| `method/checks/place_mapping.tsv` | analysis | `887a232f5625246b5f7170c98ea8c83be1e3fe19769dd163ac046feac3ebe151` |
| `posted/messaging_61/build/inputs/spec.tsv` | this pack | `32de9795dbb5234be813cfa605cfe1b84ae3ac9690a79fb0581a876ba6a519af` |
| `posted/messaging_61/build/inputs/texts.tsv` | this pack | `a98e93dcd7f9d044dc791e28538680fcfd451741a020a1098178ac5555a34898` |
| `posted/messaging_61/build/inputs/selection_rule.md` | this pack | `d72d1279b89e2635c3c0c22d139585e954654bef50e2d07dc07548eeaeec73eb` |
| `posted/messaging_61/build/inputs/record.tsv` | this pack | `b06db9afd65b28839f75265aae87dd074e67cfbbc5f9abfe13e412296827e1dd` |
| `text/<document>.txt`, 23 documents | data | each in `build/INPUTS.tsv` (check only) |

- `spec.tsv` holds the choice per activity (its row, the drawn stretch, the classes with the words that decided each, a note) and
  `texts.tsv` every other string; `build_record.py` checks every choice against the catalogue and stops on a fault.
- `record.tsv` is the output of the first command below, kept so that the drawing can be redone without it.
- The scripts pin the catalogue files by sha256 and stop if one differs.

## The command

Set `ANALYSIS`, `DATA` and `OUT` (a folder that does not exist yet; nothing is ever overwritten), then run:

```sh
cd "$ANALYSIS"
python3 -I -B posted/messaging_61/build/build_record.py --analysis "$ANALYSIS" --out "$OUT/record/record.tsv"
python3 -I -B posted/messaging_61/build/build.py --record "$OUT/record/record.tsv" --browser chrome --out "$OUT/figure"
sha256sum "$OUT"/record/* "$OUT"/figure/*
```

What each step does:
- `build_record.py` recounts every number from the tables, checks every quotation inside its row, and writes every string with its
  source.
- `build.py` lays the strings out as HTML. The browser draws each image 1250 CSS pixels wide at device scale 2.4, full page, and the
  screenshot is saved as it comes from the browser.

Without `--record`, the drawing step reads `build/inputs/record.tsv`.

## Outputs and their expected sha256

| file | sha256 |
|---|---|
| `$OUT/record/record.tsv` | `b06db9afd65b28839f75265aae87dd074e67cfbbc5f9abfe13e412296827e1dd` (= `build/inputs/record.tsv`) |
| `$OUT/figure/messaging_61_1.png` | `547addb3b0c8aaaf591093e8421e3bc280342768c013e5c000a260fde1398424` (= `messaging_61_1.png`) |
| `$OUT/figure/messaging_61_2.png` | `a8ad65663f125b43a8b5d5a8447377d6fa49e014bac764da77241b6c149f4bad` (= `messaging_61_2.png`) |
| `$OUT/figure/messaging_61_1.html` | `299145d0bbd0ee40438ffa889668e4dfe0bce3277adf31ef8f25291d5c540c93` |
| `$OUT/figure/messaging_61_2.html` | `7168cc606a6685c950f6f5f64729e3d6af7c66920cc6efd6449df3cd7dcfd5b0` |
| `$OUT/figure/elements.tsv` | `7bffeee400a3830756b06d15504b03e5ff9c9406f90572000824d7a1f06448a0` (its texts are those of `elements.tsv`) |

## Software

As tested (Ubuntu, x86_64: the author's record of the machine; `RUN.txt` records the Python packages and the browser):
- Python 3.14.4, with playwright 1.62.0 (and its greenlet 3.5.5, pyee 13.0.1, typing_extensions 4.16.0) and Pillow 12.3.0.
- Google Chrome 158.0.8127.88, which Playwright starts with `--browser chrome`. The default of Playwright's own Chromium
  (`--browser chromium`) was not tested.
- Fontconfig 2.17.1 (the author's record of the machine; not in `RUN.txt`).

Fonts: the page asks for `Inter, sans-serif`, at weights 400 to 820 (the text that sets no weight is drawn at 400; headings and labels at 650 to 820: the CSS of `build/build.py`) and in italic for the notes. By the author's record of the machine (not in `RUN.txt`), it had Debian's package fonts-inter 4.1+ds-1; its faces nearest those weights, with their sha256 (the same files, with the same sha256, stand in `figures/amounts/build/fonts/`):

| file | sha256 |
|---|---|
| `Inter-Regular.otf` | `d4f2b9e148059a15f014cb0f0b8fea8cd11bfa447dd483bedf1b0adc0e2ba799` |
| `Inter-Medium.otf` | `6c222ed2c3660524dd0c14fb745e00fee65c5361ab28f60fba6730bf4e648763` |
| `Inter-SemiBold.otf` | `0a4d30778fa2dc239368d90fd854b88b27e7ede737450da72686a90eca66f02c` |
| `Inter-Bold.otf` | `9fc6261e817d0b1b2bf1953d8799bb1c837d11aeebbf83ae352e7b4d6de6425d` |
| `Inter-ExtraBold.otf` | `db2643a54b9c2492e99cd70f73702906d1677aedde969f63bffd4cbc3789ad6d` |
| `Inter-Italic.otf` | `3bdf49f72ad2f2959a2619ceef700784504f6d17f502e2e2bc6edce5d43ca631` |

Which of the package's faces the browser chose for each element was not recorded. Their licence, as the package's copyright file (`/usr/share/doc/fonts-inter/copyright`) states it: "License: OFL-1.1 and Apache-2.0" (`figures/amounts/build/fonts/LICENSE-Inter.txt` gives that file's words); under the SIL Open Font License 1.1 the fonts may be copied into a repository with their licence. They are not copied into this pack: install Inter so that fontconfig finds it under the name "Inter".

## What was seen when it ran

Three trials, each from new copies of release analysis-v1.3 (whole) and of the `text/` folder of release data-v1.2, with this pack
placed at `posted/messaging_61/`, the copies read-only, the commands above run exactly as written with `bash -e` from a shell whose
environment held only PATH, HOME, ANALYSIS, DATA and OUT, and a virtual environment holding only the packages named above. In each,
the record and both pictures came out byte for byte as listed above, the element texts were identical, nothing in the copies of the
two repositories was written or changed, and the check below passed with its control. The log of the first trial is `RUN.pack-trial.txt`; `RUN.txt` is the trial of this pack at its place in this repository, on copies of releases analysis-v1.5 and data-v1.2 (its third line).

## How to check every element

```sh
cd "$ANALYSIS"
python3 -I -B posted/messaging_61/check_figure.py --analysis "$ANALYSIS" --data "$DATA"
python3 -I -B posted/messaging_61/check_figure.py --analysis "$ANALYSIS" --data "$DATA" --control
```

Expected last lines: `CHECK PASS 363 elements`, then, with `--control`, `CONTROL PASS: 2 of 2 changes reported`. The check reads
`elements.tsv`, `claims.tsv` and `build/inputs/record.tsv` and checks every element against the table cell, row quotation or page
text it names (what it checks is listed at the top of `check_figure.py`). All 61 drawn quotations are found as word sequences on
their pages in the data repository.

## What the figure does not show

- That any message ran, or whom it reached: a passage shows what a document says was paid for.
- That any of the 61 was signed with another name or kept from its audience. The catalogue has no passage showing an audience was
  not told; for 55 of the 61 the passages do not address it, which is not a finding that the source was hidden.
- A share of USAID's work or budget: the administration chose which files to post.
- Programs and their parts are counted as the catalogue counts them (5 programs and 20 parts among the 61); two Kenya activities
  (c1_01-a028 and c1_01-a029) may describe one campaign and are drawn as two, as the catalogue lists them.
- The classes are this figure's reading of the drawn words, not the catalogue's.
