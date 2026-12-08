# Reproducing the Georgia timeline (figures/georgia_timeline/)

For an agent that has only the two repositories: this analysis repository and the data repository (https://github.com/kevinnbass/usaid-files-data), cloned side by side as `usaid-files-analysis/` and `usaid-files-data/`. Every command below is run from the root of the analysis repository.

## What the figure shows

The Georgia timeline, "Georgia, move by move: what the USAID Files show USAID and the work it supported doing there": the activities of the catalogue recorded for Georgia that are a plain fit under their test, drawn as numbered moves in the order of the dates the documents print, each with its grade, the document's own words and its document and page; beside them, in a lane of their own, Facebook's reports of 2019 and 2020 on Georgia. One picture, 3000 x 3000 pixels. Catalogue version 2026-12-07a (versions/2026-12-07a/ and the Georgia extract figures/sources/georgia_2026-12-07a.tsv).

Published files: `georgia_timeline.png` (sha256 `345e0f9aee72b23836284aaa7178b1b75c6b6430457bbc96ff5ce4ec91b4a6ba`); `elements.tsv` (sha256 `a2c1cc0e07eb82b106cec32073036665b3c37b7ee9e5952fb9c95b2040bc1024`); `claims.tsv` (sha256 `ee03094866dbcedd09b04edb0621de5257aed0bcb1bbd899fe75f6414a01cf6d`).

## Inputs

The build reads only build/inputs/record.tsv and the fonts in build/fonts/; check_figure.py reads the published elements.tsv and claims.tsv, the record, the Georgia extract and tables of version 2026-12-07a, and the page text of the documents the figure cites (build/INPUTS.tsv lists every file with its sha256). In all, build/INPUTS.tsv lists 28 files, 10 of them in the data repository (data-v1.1). The inputs that are in neither repository were made by the drawing lane and are kept in this pack, in build/inputs/: the record and, where there are any, the lane's hand-written files; build/inputs/drawing_rules.txt holds the lane's written rules of selection and drawing, as text (the build does not read it).

| file | repository | sha256 | what it is |
|---|---|---|---|
| figures/georgia_timeline/build/inputs/record.tsv | analysis | `691e72cf4c1a86f225c14f64f3fe4c5a647fcefccf86371c33384bce9793da21` | the figure's record, from the drawing lane: one row per string drawn, with its sources (paths neutralised) |
| figures/sources/georgia_2026-12-07a.tsv | analysis | `d702c4f161e297eadbc0db8fd55249a3d247928331bfc57328f50d20ac481c9b` | the owner's Georgia extract of version 2026-12-07a: its activities, rows, pages, grades, fits and kept-apart partners |
| versions/2026-12-07a/CATALOGUE.md | analysis | `42f7f3d6ea8eb7b4793803cf08b5ad7d0f2a8f148517022251612fe880a629e9` | catalogue version 2026-12-07a: the catalogue's description |
| versions/2026-12-07a/catalogue_activities.tsv | analysis | `b9125ab17c652fc9b0ecf2611cb8f648695f22fa66163b227ea7ed0cd3b5e385` | catalogue version 2026-12-07a: the catalogue: one row per activity (label, grades and fits under the six tests, countries, umbrella_of, part_of) |
| versions/2026-12-07a/catalogue_rows.tsv | analysis | `9f64a4b07f9ba7ed6b82fe1f1ec8d787fa22ff1c0e1ec10709d2ee517557c501` | catalogue version 2026-12-07a: the catalogue: one row per quoted passage (document, page, quotation, grade, doc_status) |
| versions/2026-12-07a/cuts/CUTS.md | analysis | `014ffb70db2aae9fef65f2d7fd1ef92054dd2c88b3a86650a7ece49fdb448690` | catalogue version 2026-12-07a: the cut tables' description |
| versions/2026-12-07a/cuts/places.tsv | analysis | `4654560ab1792578910f9b64052af0749e47bbc9e21d60bdcd11da966695b9b6` | catalogue version 2026-12-07a: cut table: activities by place, with counts by grade |
| versions/2026-12-07a/figure_elements.tsv | analysis | `60b869f62cd5518d1a142cc05e0ef10706744cf59a6d7d546e6469ea88f3ca51` | catalogue version 2026-12-07a: the first figure's elements (its title with 410, its legend, grade note, foot and sources line) |
| versions/2026-12-07a/programs_and_parts.tsv | analysis | `4aa7b61b02ff69954494ed16a0f615cf9aa7d643ea86aadd5f6f42997ee05cfe` | catalogue version 2026-12-07a: programs described as a whole and their named parts (umbrella_of) |

## Software

Python 3.14.4 (CPython) with these packages: playwright 1.62.0 (with greenlet 3.5.5, pyee 13.0.1, typing_extensions 4.16.0)
and Pillow 12.3.0 (used only to read the picture's size). The browser is the Chrome Headless Shell 151.0.7922.34, Playwright's build
chromium_headless_shell-1234, the revision that playwright 1.62.0 names for chromium-headless-shell in its browsers.json; Playwright
must find it (the trial gave its folder in PLAYWRIGHT_BROWSERS_PATH). The trial machine ran Ubuntu 26.04.1 LTS on x86_64. In the
trial the browser loaded no fontconfig or FreeType library of the system (strace: of the font stack only the system's libexpat);
it read the fonts.conf the build writes to a temporary folder. The trial installed nothing from the network: it used copies of
these packages and of the browser that were already on the machine, so the way to install them is not part of this trial.

Fonts: the build gives the browser only these files (from build/fonts/; they may be kept in the repository: the SIL Open Font License 1.1 lets the fonts be redistributed with software, with the licence and copyright notice beside them, which build/fonts/LICENSE-*.txt carry).

| font | file | sha256 | licence |
|---|---|---|---|
| Inter Bold | build/fonts/Inter-Bold.otf | `9fc6261e817d0b1b2bf1953d8799bb1c837d11aeebbf83ae352e7b4d6de6425d` | SIL Open Font License 1.1 and Apache-2.0 (Debian package fonts-inter 4.1+ds-1); licence text: build/fonts/LICENSE-Inter.txt |
| Inter Regular | build/fonts/Inter-Regular.otf | `d4f2b9e148059a15f014cb0f0b8fea8cd11bfa447dd483bedf1b0adc0e2ba799` | SIL Open Font License 1.1 and Apache-2.0 (Debian package fonts-inter 4.1+ds-1); licence text: build/fonts/LICENSE-Inter.txt |
| Inter SemiBold | build/fonts/Inter-SemiBold.otf | `0a4d30778fa2dc239368d90fd854b88b27e7ede737450da72686a90eca66f02c` | SIL Open Font License 1.1 and Apache-2.0 (Debian package fonts-inter 4.1+ds-1); licence text: build/fonts/LICENSE-Inter.txt |
| Noto Sans Regular | build/fonts/NotoSans-Regular.ttf | `89c3c497f618fdaa0b2d1e98fef93582f28c71debd2c4a8cdf41f190ced2909d` | SIL Open Font License 1.1 (Debian package fonts-noto-core 20201225-2build1); licence text: build/fonts/LICENSE-Noto.txt |

## Command

From the root of the analysis repository (the output folder must not exist yet; the build refuses to write over anything):

```sh
python3 -I figures/georgia_timeline/build/build.py --out ../rebuilt/georgia_timeline
```

It writes into ../rebuilt/georgia_timeline/: georgia_timeline.png (the picture), figure.html (the page rendered) and elements.tsv (every text element with its record row, the columns of the published one). Expected: `georgia_timeline.png` sha256 `345e0f9aee72b23836284aaa7178b1b75c6b6430457bbc96ff5ce4ec91b4a6ba`; `elements.tsv` sha256 `a2c1cc0e07eb82b106cec32073036665b3c37b7ee9e5952fb9c95b2040bc1024` (the published files). The build prints the browser's version, the fonts given, and for each picture and elements.tsv whether it is EQUAL to the published one. `--system-fonts` uses the machine's fonts instead of build/fonts/.

## What the trial saw

On 2026-12-08 (06:27 UTC), in fresh copies of release/analysis-v1.2 (git 2fca7ab) and release/data-v1.1 (git 84a30e9) with this pack put in figures/georgia_timeline/, the command above, run exactly as written from a shell whose environment held only PATH, HOME and PLAYWRIGHT_BROWSERS_PATH (none naming a project folder), finished in 1.2 s without error and wrote 3 files: elements.tsv, figure.html, georgia_timeline.png. The rebuilt picture is byte for byte the published one (the same sha256, so no pixel differs), and so is elements.tsv. Run again with --system-fonts on the trial machine (packages fonts-inter 4.1+ds-1 and fonts-noto-core 20201225-2build1 installed), the picture was again byte for byte the published. check_figure.py ended `CHECK PASS 150 elements` and its control `CONTROL PASS 2 of 2 planted changes reported`. RUN.txt holds the whole trial: commands, output, files and sha256.

## Checking every element

check_figure.py needs Python 3 only (no browser). It re-reads elements.tsv and claims.tsv and checks every element that carries a source against the table cell, row quotation or page text inside the two repositories, one line per element kind, per kind of claim line and per figure-wide rule:

```sh
python3 -I figures/georgia_timeline/check_figure.py --data ../usaid-files-data
```

Expected last line: `CHECK PASS 150 elements`. The control plants one changed number and one changed word (in memory) and must report each for its own reason:

```sh
python3 -I figures/georgia_timeline/check_figure.py --data ../usaid-files-data --control
```

Expected last line: `CONTROL PASS 2 of 2 planted changes reported`.

## What the picture does not show

- Its own foot says it: the administration chose which files to post, so nothing on it is a share of USAID's work or budget; most dates are the dates of the documents that report the acts, not of the acts, moves that share a date stand in the order their document gives, and no move is drawn as the cause of another.
- 12 of the 28 Georgia activities take a passage from one document, a program review written for USAID by its contractor (publication-018; 7 of them rest on it alone: `figures/sources/georgia_2026-12-07a.tsv`), as the figure's foot says; its judgments are not USAID's statements.
- Not drawn: activities that are not a plain fit under their test, the second of each pair the catalogue keeps apart, items that name Georgia only in a list of countries, and one more campaign line from the review (p. 81).
- 8 elements (Facebook's reports and the sources line naming them) rest on saved copies of Facebook's web pages that are not in either repository: check_figure.py counts them and does not check them. 10 elements are the figure's own wording (headings, notes) with no source to check.
- The record (build/inputs/record.tsv) was written by the drawing lane from the catalogue, the page text and those saved pages; the script that wrote it is not in this pack (it reads files outside both repositories). The build draws the record; check_figure.py holds the record and the figure to the tables and pages.
