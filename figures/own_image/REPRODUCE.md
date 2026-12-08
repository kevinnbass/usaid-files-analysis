# Reproducing the figure on USAID's own image (figures/own_image/)

For an agent that has only the two repositories: this analysis repository and the data repository (https://github.com/kevinnbass/usaid-files-data), cloned side by side as `usaid-files-analysis/` and `usaid-files-data/`. Every command below is run from the root of the analysis repository.

## What the figure shows

The figure "The USAID Files: 109 activities under the test "promoting USAID's own image"; 85 are a plain fit": what USAID's own website said the agency was for (two sentences, as the Internet Archive captured usaid.gov), beside the count of activities under the test by grade, two priced proposals in the documents' words, and the 85 activities that are a plain fit, by name, in grade groups, with numbers joining kept-apart groups. One picture, 2625 x 3000 pixels. Catalogue version 2026-12-07a (versions/2026-12-07a/ and the extract for the test, figures/sources/T5_2026-12-07a.tsv).

Published files: `own_image.png` (sha256 `719f2235ac866f27b1ece316e7fa12bfce6ac70e6d04b47ef2f8329bb460d8b5`); `elements.tsv` (sha256 `d793c07b298090958565d920beafd94d4dec6b3eed73e78f106c93e03bde320d`); `claims.tsv` (sha256 `e9ef8e6357584c8eece6a730e2d9a3960623a11bb77d00e6e16566120c246cff`).

## Inputs

The build reads build/inputs/record.tsv, the extract figures/sources/T5_2026-12-07a.tsv (the roster's order, its grade groups and kept-apart groups) and the fonts in build/fonts/; check_figure.py reads the published elements.tsv and claims.tsv, the record, the extract, the tables of version 2026-12-07a, the table of USAID's own sentences figures/sources/baseline_usaid_own_statements.tsv and the page text of the documents the figure quotes (build/INPUTS.tsv lists every file with its sha256). In all, build/INPUTS.tsv lists 26 files, 8 of them in the data repository (data-v1.1). The inputs that are in neither repository were made by the drawing lane and are kept in this pack, in build/inputs/: the record and, where there are any, the lane's hand-written files; build/inputs/drawing_rules.txt holds the lane's written rules of selection and drawing, as text (the build does not read it).

| file | repository | sha256 | what it is |
|---|---|---|---|
| figures/own_image/build/inputs/record.tsv | analysis | `f70bf7758fc7158e1630d26c6e19405076fdb5438a3c8146f1799ccaf3905a83` | the figure's record, from the drawing lane: one row per string drawn, with its sources (paths neutralised) |
| figures/sources/T5_2026-12-07a.tsv | analysis | `6b70e52ab3c552472e62bf1b1f002b6656f7672f4151453a92b88cbe45499653` | the owner's extract for the test "promoting USAID's own image" (T5) of version 2026-12-07a: its activities, rows, pages, grades, fits and kept-apart partners |
| figures/sources/baseline_usaid_own_statements.tsv | analysis | `071477e9bc9c6533839a11654b7082bbfed9044ff2467678bfc6c363d473d817` | USAID's own sentences on usaid.gov as the Internet Archive captured them (quote_exact, source, capture) |
| versions/2026-12-07a/figure_elements.tsv | analysis | `60b869f62cd5518d1a142cc05e0ef10706744cf59a6d7d546e6469ea88f3ca51` | catalogue version 2026-12-07a: the first figure's elements (its title with 410, its legend, grade note, foot and sources line) |
| versions/2026-12-07a/figure_table.tsv | analysis | `0e0080580237535c4b2af8dca19d8925d2d856c0932fd167d16a60e0fef49c54` | catalogue version 2026-12-07a: the first figure's table: activities by test and grade |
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
| Inter Italic | build/fonts/Inter-Italic.otf | `3bdf49f72ad2f2959a2619ceef700784504f6d17f502e2e2bc6edce5d43ca631` | SIL Open Font License 1.1 and Apache-2.0 (Debian package fonts-inter 4.1+ds-1); licence text: build/fonts/LICENSE-Inter.txt |
| Inter Regular | build/fonts/Inter-Regular.otf | `d4f2b9e148059a15f014cb0f0b8fea8cd11bfa447dd483bedf1b0adc0e2ba799` | SIL Open Font License 1.1 and Apache-2.0 (Debian package fonts-inter 4.1+ds-1); licence text: build/fonts/LICENSE-Inter.txt |
| Inter SemiBold | build/fonts/Inter-SemiBold.otf | `0a4d30778fa2dc239368d90fd854b88b27e7ede737450da72686a90eca66f02c` | SIL Open Font License 1.1 and Apache-2.0 (Debian package fonts-inter 4.1+ds-1); licence text: build/fonts/LICENSE-Inter.txt |
| Noto Sans Regular | build/fonts/NotoSans-Regular.ttf | `89c3c497f618fdaa0b2d1e98fef93582f28c71debd2c4a8cdf41f190ced2909d` | SIL Open Font License 1.1 (Debian package fonts-noto-core 20201225-2build1); licence text: build/fonts/LICENSE-Noto.txt |
| Noto Serif Bold | build/fonts/NotoSerif-Bold.ttf | `0af0ff2be8f84910fb21ec5fe1b6b7395e3073250502a334baf6ca2f860c88fe` | SIL Open Font License 1.1 (Debian package fonts-noto-core 20201225-2build1); licence text: build/fonts/LICENSE-Noto.txt |
| Noto Serif Regular | build/fonts/NotoSerif-Regular.ttf | `9d7583b7dc9e812afd32a14280c5cac3160012efe50c8d08938f4fea266ff67f` | SIL Open Font License 1.1 (Debian package fonts-noto-core 20201225-2build1); licence text: build/fonts/LICENSE-Noto.txt |

## Command

From the root of the analysis repository (the output folder must not exist yet; the build refuses to write over anything):

```sh
python3 -I figures/own_image/build/build.py --out ../rebuilt/own_image
```

It writes into ../rebuilt/own_image/: own_image.png (the picture), figure.html (the page rendered), figure_dom.json (each element's text and boxes as rendered) and elements.tsv (every text element and mark with its record row and that row's source, the columns of the published one). Expected: `own_image.png` sha256 `719f2235ac866f27b1ece316e7fa12bfce6ac70e6d04b47ef2f8329bb460d8b5`; `elements.tsv` sha256 `d793c07b298090958565d920beafd94d4dec6b3eed73e78f106c93e03bde320d` (the published files). The build prints the browser's version, the fonts given, and for each picture and elements.tsv whether it is EQUAL to the published one. `--system-fonts` uses the machine's fonts instead of build/fonts/.

## What the trial saw

On 2026-12-08 (06:27 UTC), in fresh copies of release/analysis-v1.2 (git 2fca7ab) and release/data-v1.1 (git 84a30e9) with this pack put in figures/own_image/, the command above, run exactly as written from a shell whose environment held only PATH, HOME and PLAYWRIGHT_BROWSERS_PATH (none naming a project folder), finished in 0.9 s without error and wrote 4 files: elements.tsv, figure.html, figure_dom.json, own_image.png. The rebuilt picture is byte for byte the published one (the same sha256, so no pixel differs), and so is elements.tsv. Run again with --system-fonts on the trial machine (packages fonts-inter 4.1+ds-1 and fonts-noto-core 20201225-2build1 installed), the picture was again byte for byte the published. check_figure.py ended `CHECK PASS 294 elements` and its control `CONTROL PASS 2 of 2 planted changes reported`. RUN.txt holds the whole trial: commands, output, files and sha256.

## Checking every element

check_figure.py needs Python 3 only (no browser). It re-reads elements.tsv and claims.tsv and checks every element that carries a source against the table cell, row quotation or page text inside the two repositories, one line per element kind, per kind of claim line and per figure-wide rule:

```sh
python3 -I figures/own_image/check_figure.py --data ../usaid-files-data
```

Expected last line: `CHECK PASS 294 elements`. The control plants one changed number and one changed word (in memory) and must report each for its own reason:

```sh
python3 -I figures/own_image/check_figure.py --data ../usaid-files-data --control
```

Expected last line: `CONTROL PASS 2 of 2 planted changes reported`.

## What the picture does not show

- Its own foot says it: the administration chose which files to post, so nothing on it is a share of USAID's work or budget; the 109 activities would be 83 if every kept-apart pair were one, and the 85 named would be 64 if every numbered group were one; 3 of the lines are programs whose 11 campaigns are also listed; the length of the list is not a count of separate campaigns; amounts appear only where a document prints them and none is added to another.
- USAID's own sentences are checked against the table of its statements in this repository (quote_exact and capture); the saved usaid.gov pages behind that table are not in either repository.
- 19 elements are the figure's own wording or marks (headings, notes, the marks (i) and (ii)) with no source to check.
- The record (build/inputs/record.tsv) also holds rows that are not drawn (facts for a caption, dates, page numbers); check_figure.py checks the drawn elements and the claim table, not those rows. The record was written by the drawing lane from the original PDF files and saved web pages; the script that wrote it is not in this pack.
