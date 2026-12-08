# Rebuilding the two main figures

For an agent or a person who has only the two public repositories: this repository (the analysis) and the data repository
(https://github.com/kevinnbass/usaid-files-data). Everything below was run in a trial on 2026-12-08 (see `RUN.txt` beside this
file); nothing here is a statement that was not tried, except where it says "not tried".

## What the figures show

Each main figure counts the distinct activities the catalogue finds in the "USAID Files" (the files usaid.gov posted in late
November and early December 2026), one bar per test (`TESTS.md`), each bar split by how firmly the documents show the activity
(paid for, done, proposed, discussed), with six quoted examples under the bar labels and, on the right, the purposes that a YouGov
poll of February 2025 asked Americans about. Each version has two pictures: every activity, and only the activities that all their
readers called a plain fit under at least one test (`_plain_fit`).

| catalogue version | where the published pictures stand | activities with a test |
|---|---|---|
| 2026-12-07c | `figure/` (the same bytes as `versions/2026-12-07c/`) | 610 (plain fits: 363) |
| 2026-12-07a | `versions/2026-12-07a/` | 410 (plain fits: 323) |

## Inputs

Every input, with its repository, sha256 and what is read from it, is listed in `build/INPUTS.tsv`. From the analysis repository:
`versions/<V>/catalogue_activities.tsv` and `catalogue_rows.tsv`, `activities/activity_fit.tsv` (order only),
`activities/pairs_kept_apart_or_merged.tsv` and `baseline/polls.tsv`. From the data repository: `documents.tsv` and `rows.tsv`.
Three inputs stand in neither repository's tables and are kept in `build/inputs/`:

| file | sha256 | what |
|---|---|---|
| `examples.tsv` | ea164866d838825e27552d33637af15107711c56696bb5db2af986c46abd2809 | the six examples under the bar labels |
| `merge_decisions_2026-12-07a.tsv` | 855c8a513b2627c64c8cfee03f47c6585ad20923565760d591b61cd1b0bbc396 | the merge decisions in force when version a was drawn (its footer's count "if every doubtful pair is one") |
| `polls_page_file.tsv` | a5ac4b6e84b65e3ea2932c02531abdbb018613735a8fc59618d3a0bac04e8473 | the poll page each baseline row was read from (the poll note's "19 poll reports") |

The check also reads `TESTS.md`, the data repository's `README.md` (first-capture dates of the two batches) and its `text/` folder.

## Command

Put the two repositories side by side as folders `usaid-files-analysis` and `usaid-files-data` (the scripts find the data
repository there; otherwise give `--data <folder>`), and run from the root of `usaid-files-analysis`:

```
python3 -I figure/build/build_figure.py --version 2026-12-07c --fit all --out ../rebuilt_figure
python3 -I figure/build/build_figure.py --version 2026-12-07c --fit plain --out ../rebuilt_figure
python3 -I figure/build/build_figure.py --version 2026-12-07a --fit all --out ../rebuilt_figure_2026-12-07a
python3 -I figure/build/build_figure.py --version 2026-12-07a --fit plain --out ../rebuilt_figure_2026-12-07a
sha256sum ../rebuilt_figure/*.png ../rebuilt_figure_2026-12-07a/*.png
for f in ../rebuilt_figure/*; do cmp -s "$f" "figure/${f##*/}" && echo "same bytes: $f" || echo "DIFFERENT: $f"; done
for f in ../rebuilt_figure_2026-12-07a/*; do cmp -s "$f" "versions/2026-12-07a/${f##*/}" && echo "same bytes: $f" || echo "DIFFERENT: $f"; done
python3 -I figure/build/compare_svg.py ../rebuilt_figure/usaid_files_figure.svg figure/usaid_files_figure.svg
python3 -I figure/build/compare_svg.py ../rebuilt_figure/usaid_files_figure_plain_fit.svg figure/usaid_files_figure_plain_fit.svg
python3 -I figure/build/compare_svg.py ../rebuilt_figure_2026-12-07a/usaid_files_figure.svg versions/2026-12-07a/usaid_files_figure.svg
python3 -I figure/build/compare_svg.py ../rebuilt_figure_2026-12-07a/usaid_files_figure_plain_fit.svg versions/2026-12-07a/usaid_files_figure_plain_fit.svg
python3 -I figure/check_figure.py
python3 -I figure/check_figure.py --control
```

The build never writes into a folder of the published figures and never overwrites a file: to run it again, give new `--out` folders.

## What it writes, and what to expect

Into each `--out` folder: `usaid_files_figure.png` and `.svg`, `figure_table.tsv`, `figure_elements.tsv`, `figure_rows.tsv`, and the
same five with `_plain_fit`. The pictures are 2800 x 1989 pixels. Expected sha256 (the published pictures):

```
bcdbef4e747708ecae6753fc8742c90920ba27b0ec5f7b40b5a38508e6a8efba  ../rebuilt_figure/usaid_files_figure.png
b77a253e647a05b28abb63a12d74a6b8e5fe0a077c9b26502f327eca0241c3fe  ../rebuilt_figure/usaid_files_figure_plain_fit.png
7006b71dd120acc15a1223cf2adc935e751cd401d11d41980ac27ff6260256bf  ../rebuilt_figure_2026-12-07a/usaid_files_figure.png
7a6b3dcc6136f2da64cacfa43eadee8361c1b17cf32ca56d9c538f3d21a5cbc0  ../rebuilt_figure_2026-12-07a/usaid_files_figure_plain_fit.png
```

What the trial saw: the four PNG pictures and all twelve tables had the published bytes ("same bytes"). The four SVG files printed
"DIFFERENT", as they will in any new build: matplotlib writes the time of the build into each SVG (`<dc:date>`) and names two clipping paths with
a random suffix. `build/compare_svg.py` sets those two things aside; for each of the four SVGs it printed "equal after the date and
the clip-path ids are set aside".
Each build prints one line of counts, e.g. for version c, all activities:
`activities with a test 610 (574 with a test other than T4); T2 235 · T3 214 · T5 141 · T1 90 · T4 49 · T6 30`, and the font files
it drew with.

## Software

The trial ran on Ubuntu 26.04.1 LTS (x86_64) with the system Python and the system packages of that release; no browser is used.

| | version (Ubuntu package) |
|---|---|
| Python | 3.14.4 (python3.14 3.14.4-1ubuntu0.2) |
| matplotlib | 3.10.7 (python3-matplotlib 3.10.7+dfsg1-2build1), drawing with the system FreeType 2.14.2 (libfreetype6 2.14.2+dfsg-1ubuntu0.2) |
| numpy | 2.3.5 (python3-numpy 1:2.3.5+ds-3ubuntu1) |
| Pillow | 12.1.1 (python3-pil 12.1.1-2ubuntu1.6) |
| contourpy, kiwisolver, fonttools, pyparsing, cycler, dateutil, packaging | 1.3.3, 1.4.10~rc0, 4.61.1, 3.3.2, 0.12.1, 2.9.0, 26.0 (Ubuntu packages) |

The version matters. Under matplotlib 3.11.1 (a manylinux wheel installed by pip, which brings its own FreeType 2.14.3) the build's
layout check finds 3 or 4 faults in each picture (label blocks too close, texts overlapping) and saves nothing (tried; see `RUN.txt`). Installing these packages on a fresh
machine was not tried: the trial used a machine where they were installed.

Fonts: Inter 4.1 (Ubuntu package fonts-inter 4.1+ds-1), found by matplotlib among the system fonts. Files drawn with:

| file | sha256 |
|---|---|
| Inter-Regular.otf | d4f2b9e148059a15f014cb0f0b8fea8cd11bfa447dd483bedf1b0adc0e2ba799 |
| Inter-Medium.otf | 6c222ed2c3660524dd0c14fb745e00fee65c5361ab28f60fba6730bf4e648763 |
| Inter-SemiBold.otf | 0a4d30778fa2dc239368d90fd854b88b27e7ede737450da72686a90eca66f02c |

(Inter-Bold.otf, 9fc6261e817d0b1b2bf1953d8799bb1c837d11aeebbf83ae352e7b4d6de6425d, only for the mark of a draft.) The licence is
OFL-1.1 and Apache-2.0: the fonts may be redistributed with software, so they could be put in this repository; they are not copied
here. If no font named Inter is installed, the script draws in DejaVu Sans (`build/build_figure.py`, where it picks the family) and
the picture will not be the published one; that was not tried.

## Check

`python3 -I figure/check_figure.py` re-reads the published `figure_elements`, `figure_table` and `figure_rows` files of both
versions and checks every element against the two repositories (the rules are in the script's header): one line per element kind
per picture, and a last line `CHECK PASS 328 elements`. `python3 -I figure/check_figure.py --control` checks a copy with one number
raised by 1 and one quoted word changed; expected last line `CONTROL PASS 2 of 2 changes reported`. The check needs only Python's
standard library.

## What the pictures do not show

Each picture's footer says it: the administration chose which files to post, so nothing is a share of USAID's work or budget;
counts are activities, not dollars; a program described as a whole and its named parts are both counted (version c); and how many
activities were called a strained fit. The quoted passages behind each count are not on the picture: `figure_rows.tsv` lists, for
every bar segment, the activity ids and row uids, and the rows' words are in the data repository's `rows.tsv`.

Not rebuilt here: `versions/<V>/usaid_files_figure.v1-layout-fault.png` (an earlier layout, kept by the compiler). Not repeated
here: the compiler's build also ran a gate over its gap matrix and found every baseline quotation again in the saved poll pages;
neither the gate nor the saved pages are in the two repositories.
