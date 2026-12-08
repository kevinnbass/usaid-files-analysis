# Rebuilding the figure "Of the 51 activities under the platforms test, 24 name Meta or its products (Facebook, Instagram, WhatsApp), 8 Google or YouTube, 4 Twitter"

For an agent or a person who has only the two public repositories: this repository (the analysis) and the data repository
(https://github.com/kevinnbass/usaid-files-data). Everything below was run in a trial on 2026-12-08 (see `RUN.txt` beside this
file); nothing here is a statement that was not tried, except where it says "not tried".

## What the figure shows

It shows the 51 activities of version 2026-12-07a under the test "asking platforms to remove, restrict or flag content", by the
company whose name (or a product of it) stands in their quoted words, each bar split by how firmly the documents show the activity.
It is drawn from the corrected table `platforms.v2.tsv` (names matched whatever their case; see `ERRATA.md` beside it).

Catalogue version: 2026-12-07a (410 activities). The picture was drawn by the drawing house's scripts of 2026-12-07 from one table,
`versions/2026-12-07a/cuts/platforms.v2.tsv`; the scripts in `build/` are those scripts, repackaged to read this repository (the
drawing code is unchanged; only where the inputs are read from, the output folder, and the removal of the text written for a post,
which is not on the picture).

## Inputs

Every input, with its repository, sha256 and what is read from it, is in `build/INPUTS.tsv`: the table, `CUTS.md` beside it (for the
counts its sentences give), `versions/2026-12-07a/programs_and_parts.tsv` and `catalogue_activities.tsv` (the foot's programs
sentence). The table's sha256 must equal its pin there, or the build stops. No input outside the two repositories.

## Command

Put the two repositories side by side as folders `usaid-files-analysis` and `usaid-files-data` (the check reads the data repository;
otherwise give it `--data <folder>`), and run from the root of `usaid-files-analysis`, with a `python3` that has the packages below:

```
python3 -I -B figures/platforms/build/build_cut3_platforms.py --final --out ../rebuilt_platforms
sha256sum ../rebuilt_platforms/cut3_platforms.png figures/platforms/platforms.png
cmp ../rebuilt_platforms/cut3_platforms.png figures/platforms/platforms.png && echo "same bytes: picture"
cmp ../rebuilt_platforms/elements.tsv figures/platforms/elements.tsv && echo "same bytes: elements.tsv"
python3 -I -B figures/platforms/check_figure.py
python3 -I -B figures/platforms/check_figure.py --control
```

`--out` must be a new folder; the build refuses the folder of the published picture and never overwrites a picture.

## What it writes, and what to expect

Into `../rebuilt_platforms/`: `cut3_platforms.png` (the published `figures/platforms/platforms.png`), `elements.tsv`,
`cut3_platforms.svg`, smaller copies `cut3_platforms_1200.png` and `cut3_platforms_560.png`, and `build.json` (paths and sha256 of
what was read and written). Only the PNG and `elements.tsv` are published. Expected:

```
9b205d78e0230b225e3b07a0249ce22c00c679a11676f39edb7edfe5ededfbad  ../rebuilt_platforms/cut3_platforms.png
```

a picture of 3000 x 3040 pixels. What the trial saw: the picture and `elements.tsv` "same bytes" as the published ones. The build
prints the sha256 of each table it reads and whether it matches its pin. It first lays the picture out on the house's square canvas;
when the sources line ends too low it prints so ("sources end at 14.90 in: too low" in the trial) and makes the canvas taller: the
drawing house's own behaviour, not a fault.

## Software

The trial ran on Ubuntu 26.04.1 LTS (x86_64): Python 3.14.4 (the system's python3.14 3.14.4-1ubuntu0.2) in a virtual environment
holding these packages (manylinux wheels installed by pip, copied into the trial's environment; installing them from PyPI was not
tried):

| package | version |
|---|---|
| matplotlib | 3.11.1 (draws with the FreeType 2.14.3 the wheel brings) |
| numpy | 2.5.3 |
| Pillow | 12.3.0 |
| shapely | 2.1.2 |
| contourpy, kiwisolver, fonttools, pyparsing, cycler, python-dateutil, packaging, six | 1.3.3, 1.5.1, 4.65.0, 3.3.2, 0.12.1, 2.9.0.post0, 26.3, 1.17.0 |

No browser is used. The version matters: under matplotlib 3.10.7 (the trial machine's system python3-matplotlib 3.10.7+dfsg1,
FreeType 2.14.2) the same command wrote a picture of 3000 x 3000 pixels (sha256
531d845057da3d383756db3dc90924986f2a1411a2ab8fb92d18f9658c433450; its sources line ends at 12.94 in, so the canvas was not made
taller), not the published one; its `elements.tsv` had the published bytes (tried; see `RUN.txt`).

Fonts: Inter 4.1 (Ubuntu package fonts-inter 4.1+ds-1), found by matplotlib among the system fonts: Inter-Regular.otf
(d4f2b9e148059a15f014cb0f0b8fea8cd11bfa447dd483bedf1b0adc0e2ba799) and Inter-SemiBold.otf
(0a4d30778fa2dc239368d90fd854b88b27e7ede737450da72686a90eca66f02c), Inter-Medium.otf
(6c222ed2c3660524dd0c14fb745e00fee65c5361ab28f60fba6730bf4e648763) for the legend and bar labels; Inter-Bold.otf only for the DRAFT
mark of a draft build. The licence is OFL-1.1 and Apache-2.0: the fonts may be redistributed with software, so they could be put in
this repository; they are not copied here. If no font named Inter is installed, `build/house.py` draws in DejaVu Sans and the
picture will not be the published one; that was not tried.

## Check

`python3 -I -B figures/platforms/check_figure.py` re-reads the published `elements.tsv` (and `claims.tsv`) and checks every element
against the two repositories with the rules of the drawing house's checker (listed in the script's header; its planted faults are
left out), and also each grade definition on the picture against `CATALOGUE.md`: one line per element kind, and a last line `CHECK
PASS 47 elements`. `python3 -I -B figures/platforms/check_figure.py --control` checks a copy with the title's first number raised by
1 and one word of a required wording changed; expected last line `CONTROL PASS 2 of 2 changes reported`. The check needs Python's
standard library only: run under the system Python with `-S`, so that neither numpy nor Pillow could be imported, it ended `CHECK PASS 47 elements`
and its control `CONTROL PASS 2 of 2 changes reported`; it passed under both Python stacks of the trial.

## What the picture does not show

As the foot says: the administration chose which files to post, so nothing here is a share of USAID's work or budget; the picture
shows which company the quoted passage names, not what the company did; an activity naming two companies counts under each; programs
and their named parts are both counted. The passages themselves are not on the picture: `claims.tsv` beside it names, for each
number on the picture, the table cell or sentence it comes from and that cell's value now. 