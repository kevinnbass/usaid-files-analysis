# Reproducing the two images of the amounts (figures/amounts/)

For an agent that has only the two repositories: this analysis repository and the data repository (https://github.com/kevinnbass/usaid-files-data), cloned side by side as `usaid-files-analysis/` and `usaid-files-data/`. Every command below is run from the root of the analysis repository.

## What the figure shows

Two images posted together, "The dollar amounts the USAID Files print, in the documents' own words": image 1 (2625 x 4060 pixels) the activities with an amount the documents show paid for, image 2 (2625 x 2418 pixels) those whose amounts are all printed in a plan, draft, recommendation or funding request. Each line is one amount exactly as printed, with its badge (the grade of the passage that prints it), whose amount it is, the document's own words for what it is for, and the document and page. Catalogue version 2026-12-07c (versions/2026-12-07c/, its cut table cuts/amounts.v2.tsv and activities/pairs_kept_apart_or_merged.tsv).

Published files: `amounts_1_paid_for.png` (sha256 `5505575623823d96e5ddee939a9583a65372fa96baf3f418fafe8902d930a059`); `amounts_2_proposed.png` (sha256 `9c02c5cfc34db0bb7417fb231085367a407286d48c074898129b483fae1306be`); `elements.tsv` (sha256 `7a9a14979e9aed527aad18416f6e8c0f79dd6647a066c7afc142a4e6c3a7f18a`); `claims.tsv` (sha256 `d64388a6bb773ea3fd7fa9ea54c365cb24b0af69f074bf8134d89b4d31792c28`).

## Inputs

The build reads build/inputs/record.tsv and the drawing lane's hand-written files beside it (quotes.tsv, fold.tsv, scope_reasons.tsv, left_out_lines.tsv), the tables of version 2026-12-07c (their pins are checked first), the kept-apart pairs, the page text of the 37 documents that print an amount (from the data repository, --data) and the fonts in build/fonts/; check_figure.py reads the same and the published elements.tsv and claims.tsv (build/INPUTS.tsv lists every file with its sha256). In all, build/INPUTS.tsv lists 67 files, 37 of them in the data repository (data-v1.1). The inputs that are in neither repository were made by the drawing lane and are kept in this pack, in build/inputs/: the record and, where there are any, the lane's hand-written files; build/inputs/drawing_rules.txt holds the lane's written rules of selection and drawing, as text (the build does not read it).

| file | repository | sha256 | what it is |
|---|---|---|---|
| figures/amounts/build/inputs/fold.tsv | analysis | `ec03ebabb9f579d942ebcb04f6bf68053fd8672f7679781cab7d282b8f7b80e2` | the owner's rule 8: amount strings a reader joined, folded into the string their page prints |
| figures/amounts/build/inputs/left_out_lines.tsv | analysis | `a4180299164083852d3f3e82e067fb825570a51d41cbc356e2dbefe98a5ba446` | the drawing lane's list of amount rows not drawn, with the reason read on the page (no rows) |
| figures/amounts/build/inputs/quotes.tsv | analysis | `f8c830f1dc8aac13cc75c82a8a1fb33020bdc49307c60067e5df738dbe2b75ca` | the drawing lane's reading of each page: the cut quotation drawn for each amount row, and its flag |
| figures/amounts/build/inputs/record.tsv | analysis | `15fef9a29d69a983b403bfe2b21cd318d1259809dc335f765db9beac4681d93a` | the figure's record, from the drawing lane: one row per string drawn, with its sources (paths neutralised) |
| figures/amounts/build/inputs/scope_reasons.tsv | analysis | `336945e776b00cf06883625aa5a351c5790b68fb03c2447886800711bcd3da51` | a few words from scope_note for the amounts of scope "own, one of several figures" |
| activities/pairs_kept_apart_or_merged.tsv | analysis | `e93e0386d76a5de1a27733b41e820fcf28c264c09da22b3710bffbd7b80b5dbe` | the pairs of activities kept apart or merged (the merge decisions of version 2026-12-07c, byte for byte) |
| versions/2026-12-07c/CATALOGUE.md | analysis | `31579e6b97bcabbadcb1c208cedca67fcbc813dc57ccef946223efa9a4b3b634` | catalogue version 2026-12-07c: the catalogue's description |
| versions/2026-12-07c/catalogue_activities.tsv | analysis | `e1d9857b677701cc0b4a3f68ecdd290047c1afb06465be05427ae86fe725b9d0` | catalogue version 2026-12-07c: the catalogue: one row per activity (label, grades and fits under the six tests, countries, umbrella_of, part_of) |
| versions/2026-12-07c/catalogue_rows.tsv | analysis | `e0c249ea1603527b5acb575c6a69f0e63cd6107dc721e26381b1e199c7b164bc` | catalogue version 2026-12-07c: the catalogue: one row per quoted passage (document, page, quotation, grade, doc_status) |
| versions/2026-12-07c/cuts/CUTS.md | analysis | `89c87b5386e39bd5881ea1225118a597515a71b5a210fcd223977aa5f4f39cb0` | catalogue version 2026-12-07c: the cut tables' description |
| versions/2026-12-07c/cuts/ERRATA.md | analysis | `bd5be4ae3b984457d10ab81a2b0c35fe52094c3d1765892699211a69799d9546` | catalogue version 2026-12-07c: the errata of the cut tables (pinned) |
| versions/2026-12-07c/cuts/amounts.tsv | analysis | `b166402a794129f4141ce29328537be884443538ed5e96e5c377caf46489728c` | catalogue version 2026-12-07c: cut table: every printed amount (amount_as_printed, scope, page) |
| versions/2026-12-07c/cuts/amounts.v2.tsv | analysis | `303fbfdd7f40b564551357125abb41130887f87085cb714753c5eaa995fae7ee` | catalogue version 2026-12-07c: cut table: the corrected amounts table the figure is built from (scope_for_the_catalogue_activity, page_of_the_for_words) |
| versions/2026-12-07c/figure_elements_plain_fit.tsv | analysis | `8ed134c2616c5b3c33fa79bcb3f6bfc96622d6657c7b5a05be3e6d0246052eb0` | catalogue version 2026-12-07c: the plain-fit figure's elements (its grade definitions and counts) |
| versions/2026-12-07c/figure_table_plain_fit.tsv | analysis | `d42116e7d716a2e1b59279deeee9e0c87b8af6fd9d23be1689ee5857655389cd` | catalogue version 2026-12-07c: the plain-fit figure's table (pinned) |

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
| Inter ExtraBold | build/fonts/Inter-ExtraBold.otf | `db2643a54b9c2492e99cd70f73702906d1677aedde969f63bffd4cbc3789ad6d` | SIL Open Font License 1.1 and Apache-2.0 (Debian package fonts-inter 4.1+ds-1); licence text: build/fonts/LICENSE-Inter.txt |
| Inter Italic | build/fonts/Inter-Italic.otf | `3bdf49f72ad2f2959a2619ceef700784504f6d17f502e2e2bc6edce5d43ca631` | SIL Open Font License 1.1 and Apache-2.0 (Debian package fonts-inter 4.1+ds-1); licence text: build/fonts/LICENSE-Inter.txt |
| Inter Medium | build/fonts/Inter-Medium.otf | `6c222ed2c3660524dd0c14fb745e00fee65c5361ab28f60fba6730bf4e648763` | SIL Open Font License 1.1 and Apache-2.0 (Debian package fonts-inter 4.1+ds-1); licence text: build/fonts/LICENSE-Inter.txt |
| Inter Regular | build/fonts/Inter-Regular.otf | `d4f2b9e148059a15f014cb0f0b8fea8cd11bfa447dd483bedf1b0adc0e2ba799` | SIL Open Font License 1.1 and Apache-2.0 (Debian package fonts-inter 4.1+ds-1); licence text: build/fonts/LICENSE-Inter.txt |
| Inter SemiBold | build/fonts/Inter-SemiBold.otf | `0a4d30778fa2dc239368d90fd854b88b27e7ede737450da72686a90eca66f02c` | SIL Open Font License 1.1 and Apache-2.0 (Debian package fonts-inter 4.1+ds-1); licence text: build/fonts/LICENSE-Inter.txt |
| Noto Sans Regular | build/fonts/NotoSans-Regular.ttf | `89c3c497f618fdaa0b2d1e98fef93582f28c71debd2c4a8cdf41f190ced2909d` | SIL Open Font License 1.1 (Debian package fonts-noto-core 20201225-2build1); licence text: build/fonts/LICENSE-Noto.txt |
| Noto Serif Regular | build/fonts/NotoSerif-Regular.ttf | `9d7583b7dc9e812afd32a14280c5cac3160012efe50c8d08938f4fea266ff67f` | SIL Open Font License 1.1 (Debian package fonts-noto-core 20201225-2build1); licence text: build/fonts/LICENSE-Noto.txt |

## Command

From the root of the analysis repository (the output folder must not exist yet; the build refuses to write over anything):

```sh
python3 -I figures/amounts/build/build.py --data ../usaid-files-data --out ../rebuilt/amounts
```

It writes into ../rebuilt/amounts/: amounts_1_paid_for.png and amounts_2_proposed.png (the pictures), amounts_1_paid_for.html and amounts_2_proposed.html (the pages rendered), amounts_1_paid_for_dom.json and amounts_2_proposed_dom.json (each element's text and boxes as rendered) and elements.tsv (every text element and mark of the two images with its record row, that row's source and the image, the columns of the published one). Expected: `amounts_1_paid_for.png` sha256 `5505575623823d96e5ddee939a9583a65372fa96baf3f418fafe8902d930a059`; `amounts_2_proposed.png` sha256 `9c02c5cfc34db0bb7417fb231085367a407286d48c074898129b483fae1306be`; `elements.tsv` sha256 `7a9a14979e9aed527aad18416f6e8c0f79dd6647a066c7afc142a4e6c3a7f18a` (the published files). The build prints the browser's version, the fonts given, and for each picture and elements.tsv whether it is EQUAL to the published one. `--system-fonts` uses the machine's fonts instead of build/fonts/.

## What the trial saw

On 2026-12-08 (06:27 UTC), in fresh copies of release/analysis-v1.2 (git 2fca7ab) and release/data-v1.1 (git 84a30e9) with this pack put in figures/amounts/, the command above, run exactly as written from a shell whose environment held only PATH, HOME and PLAYWRIGHT_BROWSERS_PATH (none naming a project folder), finished in 1.3 s without error and wrote 7 files: amounts_1_paid_for.html, amounts_1_paid_for.png, amounts_1_paid_for_dom.json, amounts_2_proposed.html, amounts_2_proposed.png, amounts_2_proposed_dom.json, elements.tsv. Both rebuilt pictures are byte for byte the published ones (the same sha256, so no pixel differs), and so is elements.tsv. Run again with --system-fonts on the trial machine (packages fonts-inter 4.1+ds-1 and fonts-noto-core 20201225-2build1 installed), the pictures were again byte for byte the published. check_figure.py ended `CHECK PASS 548 elements` and its control `CONTROL PASS 2 of 2 planted changes reported`. RUN.txt holds the whole trial: commands, output, files and sha256.

## Checking every element

check_figure.py needs Python 3 only (no browser). It re-reads elements.tsv and claims.tsv and checks every element that carries a source against the table cell, row quotation or page text inside the two repositories, one line per element kind, per kind of claim line and per figure-wide rule:

```sh
python3 -I figures/amounts/check_figure.py --data ../usaid-files-data
```

Expected last line: `CHECK PASS 548 elements`. The control plants one changed number and one changed word (in memory) and must report each for its own reason:

```sh
python3 -I figures/amounts/check_figure.py --data ../usaid-files-data --control
```

Expected last line: `CONTROL PASS 2 of 2 planted changes reported`.

## What the picture does not show

- Its own foot says it: the administration chose which files to post, so nothing on it is a share of USAID's work or budget; it is a list, not a total: amounts are of different kinds and years, lines in grey are the budget of a larger program or award, and no sum is given; the order (largest first) is not a ranking of what was spent; the same money can stand on more than one line (a program and its part, a pair kept apart, a total and its pieces).
- Not named: 9 activities that print an amount but are a strained or split fit under every test, and 1 plain fit whose one amount the readers could not tie to it or to a larger program.
- 51 elements are the figures' own wording (headings, notes, the foot) with no source to check; 4 lines of the claim table state the drawing rules in words.
- The record (build/inputs/record.tsv) was written by the drawing lane; the script that wrote it is not in this pack. The build rebuilds every line, its order and its marks from the tables (build/lib.py) and draws the record's words; check_figure.py holds both to the tables and pages.
