# Reproducing the Ukraine timeline (figures/ukraine_timeline/)

For an agent that has only the two repositories: this analysis repository and the data repository (https://github.com/kevinnbass/usaid-files-data), cloned side by side as `usaid-files-analysis/` and `usaid-files-data/`. Every command below is run from the root of the analysis repository.

## What the figure shows

The Ukraine timeline, "Ukraine, move by move: what the USAID Files show USAID and the work it supported doing there": the activities of the catalogue recorded for Ukraine that are a plain fit under their test, drawn as numbered moves in the order of the dates the documents print, each with its grade, the document's own words, amounts where the amounts table prints them, and its document and page, with a marker for the invasion of February 24, 2022. One picture, 3000 x 3000 pixels. Catalogue version 2026-12-07c (versions/2026-12-07c/, the Ukraine extract figures/sources/ukraine_2026-12-07c.tsv and activities/pairs_kept_apart_or_merged.tsv).

Published files: `ukraine_timeline.png` (sha256 `558790a971a0494e20a2f2f62f4c05d9666c173f691378d28e3130c8afdd17f5`); `elements.tsv` (sha256 `310d1176dcdf2600e1b94c0299aaa526f2f9b01e46a1f9ec74aa50c643a39ef7`); `claims.tsv` (sha256 `d7855f482dd92909ccd4fd0a94567b6207ba729256f70a13ac90be49b7d65332`).

## Inputs

The build reads only build/inputs/record.tsv and the fonts in build/fonts/; check_figure.py reads the published elements.tsv and claims.tsv, the record, the Ukraine extract, the tables of version 2026-12-07c, the kept-apart pairs and the page text of the documents the figure cites (build/INPUTS.tsv lists every file with its sha256). In all, build/INPUTS.tsv lists 28 files, 11 of them in the data repository (data-v1.1). The inputs that are in neither repository were made by the drawing lane and are kept in this pack, in build/inputs/: the record and, where there are any, the lane's hand-written files; build/inputs/drawing_rules.txt holds the lane's written rules of selection and drawing, as text (the build does not read it).

| file | repository | sha256 | what it is |
|---|---|---|---|
| figures/ukraine_timeline/build/inputs/record.tsv | analysis | `1f9b1cb13d7411051d1e62c674b5a3dcfe97011141694fa306d82fbf3cb704df` | the figure's record, from the drawing lane: one row per string drawn, with its sources (paths neutralised) |
| activities/pairs_kept_apart_or_merged.tsv | analysis | `e93e0386d76a5de1a27733b41e820fcf28c264c09da22b3710bffbd7b80b5dbe` | the pairs of activities kept apart or merged (the merge decisions of version 2026-12-07c, byte for byte) |
| figures/sources/ukraine_2026-12-07c.tsv | analysis | `398ab6c4f353faa4cff8e4e2f016150dab0e1fdc433c4b2f542118bfb3ba2352` | the owner's Ukraine extract of version 2026-12-07c: its activities, rows, pages, grades, fits and kept-apart partners |
| versions/2026-12-07c/CATALOGUE.md | analysis | `31579e6b97bcabbadcb1c208cedca67fcbc813dc57ccef946223efa9a4b3b634` | catalogue version 2026-12-07c: the catalogue's description |
| versions/2026-12-07c/catalogue_activities.tsv | analysis | `e1d9857b677701cc0b4a3f68ecdd290047c1afb06465be05427ae86fe725b9d0` | catalogue version 2026-12-07c: the catalogue: one row per activity (label, grades and fits under the six tests, countries, umbrella_of, part_of) |
| versions/2026-12-07c/cuts/CUTS.md | analysis | `89c87b5386e39bd5881ea1225118a597515a71b5a210fcd223977aa5f4f39cb0` | catalogue version 2026-12-07c: the cut tables' description |
| versions/2026-12-07c/cuts/amounts.tsv | analysis | `b166402a794129f4141ce29328537be884443538ed5e96e5c377caf46489728c` | catalogue version 2026-12-07c: cut table: every printed amount (amount_as_printed, scope, page) |
| versions/2026-12-07c/cuts/places.tsv | analysis | `faa9cd2bc8078d978b72885ad5200d54370490621c2b8c6d11d73ef37d00453c` | catalogue version 2026-12-07c: cut table: activities by place, with counts by grade |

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
python3 -I figures/ukraine_timeline/build/build.py --out ../rebuilt/ukraine_timeline
```

It writes into ../rebuilt/ukraine_timeline/: ukraine_timeline.png (the picture), figure.html (the page rendered) and elements.tsv (every text element with its record row, the columns of the published one). Expected: `ukraine_timeline.png` sha256 `558790a971a0494e20a2f2f62f4c05d9666c173f691378d28e3130c8afdd17f5`; `elements.tsv` sha256 `310d1176dcdf2600e1b94c0299aaa526f2f9b01e46a1f9ec74aa50c643a39ef7` (the published files). The build prints the browser's version, the fonts given, and for each picture and elements.tsv whether it is EQUAL to the published one. `--system-fonts` uses the machine's fonts instead of build/fonts/.

## What the trial saw

On 2026-12-08 (06:27 UTC), in fresh copies of release/analysis-v1.2 (git 2fca7ab) and release/data-v1.1 (git 84a30e9) with this pack put in figures/ukraine_timeline/, the command above, run exactly as written from a shell whose environment held only PATH, HOME and PLAYWRIGHT_BROWSERS_PATH (none naming a project folder), finished in 1.1 s without error and wrote 3 files: elements.tsv, figure.html, ukraine_timeline.png. The rebuilt picture is byte for byte the published one (the same sha256, so no pixel differs), and so is elements.tsv. Run again with --system-fonts on the trial machine (packages fonts-inter 4.1+ds-1 and fonts-noto-core 20201225-2build1 installed), the picture was again byte for byte the published. check_figure.py ended `CHECK PASS 153 elements` and its control `CONTROL PASS 2 of 2 planted changes reported`. RUN.txt holds the whole trial: commands, output, files and sha256.

## Checking every element

check_figure.py needs Python 3 only (no browser). It re-reads elements.tsv and claims.tsv and checks every element that carries a source against the table cell, row quotation or page text inside the two repositories, one line per element kind, per kind of claim line and per figure-wide rule:

```sh
python3 -I figures/ukraine_timeline/check_figure.py --data ../usaid-files-data
```

Expected last line: `CHECK PASS 153 elements`. The control plants one changed number and one changed word (in memory) and must report each for its own reason:

```sh
python3 -I figures/ukraine_timeline/check_figure.py --data ../usaid-files-data --control
```

Expected last line: `CONTROL PASS 2 of 2 planted changes reported`.

## What the picture does not show

- Its own foot says it: the administration chose which files to post, so nothing on it is a share of USAID's work or budget; a date that begins "Reported in", "Listed in" or "Proposed in" is the date of the document that reports the act, not of the act; moves that share a date stand in the order their document gives; a year without a month comes after the dated moves of that year; no move is drawn as the cause of another.
- 13 of the 36 Ukraine activities take a passage from one memo (a cover memo of February 22, 2022 with an attached memo of February 14, 2022); its moves are dated from their own page or the attached memo, never from the cover.
- Not drawn: activities that are not a plain fit under their test, the second of each pair the catalogue keeps apart, items that name Ukraine only in a list of countries, and, for room, the memo's line on thirty years of media support and other partners on the list of moves 11 and 12.
- 2 elements rest on a ruling of the compiler on wording (a working file, not in either repository) and 9 are the figure's own wording: check_figure.py counts them and does not check them.
- The record (build/inputs/record.tsv) was written by the drawing lane; the script that wrote it is not in this pack (it reads files outside both repositories). The build draws the record; check_figure.py holds the record and the figure to the tables and pages.
