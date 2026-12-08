# Rebuilding the figure "86 of the 410 activities meet two or more tests, most often messaging and USAID's own image (53)"

For an agent or a person who has only the two public repositories: this repository (the analysis) and the data repository
(https://github.com/kevinnbass/usaid-files-data). Everything below was run in a trial on 2026-12-08 (see `RUN.txt` beside this
file); nothing here is a statement that was not tried, except where it says "not tried".

## What the figure shows

It shows how many of the 410 activities of version 2026-12-07a meet two or more of the six tests, and for every pair of tests how
many activities meet both.

Catalogue version: 2026-12-07a (410 activities). The picture was drawn by the drawing house's scripts of 2026-12-07 from one table,
`versions/2026-12-07a/cuts/overlaps.tsv`; the scripts in `build/` are those scripts, repackaged to read this repository (the drawing
code is unchanged; only where the inputs are read from, the output folder, and the removal of the text written for a post, which is
not on the picture).

## Inputs

Every input, with its repository, sha256 and what is read from it, is in `build/INPUTS.tsv`: the table, `CUTS.md` beside it (for the
counts its sentences give), `versions/2026-12-07a/programs_and_parts.tsv` and `catalogue_activities.tsv` (the foot's programs
sentence). The table's sha256 must equal its pin there, or the build stops. No input outside the two repositories.

## Command

Put the two repositories side by side as folders `usaid-files-analysis` and `usaid-files-data` (the check reads the data repository;
otherwise give it `--data <folder>`), and run from the root of `usaid-files-analysis`, with a `python3` that has the packages below:

```
python3 -I -B figures/overlaps/build/build_cut8_overlaps.py --final --out ../rebuilt_overlaps
sha256sum ../rebuilt_overlaps/cut8_overlaps.png figures/overlaps/overlaps.png
cmp ../rebuilt_overlaps/cut8_overlaps.png figures/overlaps/overlaps.png && echo "same bytes: picture"
cmp ../rebuilt_overlaps/elements.tsv figures/overlaps/elements.tsv && echo "same bytes: elements.tsv"
python3 -I -B figures/overlaps/check_figure.py
python3 -I -B figures/overlaps/check_figure.py --control
```

`--out` must be a new folder; the build refuses the folder of the published picture and never overwrites a picture.

## What it writes, and what to expect

Into `../rebuilt_overlaps/`: `cut8_overlaps.png` (the published `figures/overlaps/overlaps.png`), `elements.tsv`,
`cut8_overlaps.svg`, smaller copies `cut8_overlaps_1200.png` and `cut8_overlaps_560.png`, and `build.json` (paths and sha256 of what
was read and written). Only the PNG and `elements.tsv` are published. Expected:

```
d105fe5002b9c4c14b29ceec6cb7b496dc72ad6f65db02140d82c8e92bc27efc  ../rebuilt_overlaps/cut8_overlaps.png
```

a picture of 3000 x 3076 pixels. What the trial saw: the picture and `elements.tsv` "same bytes" as the published ones. The build
prints the sha256 of each table it reads and whether it matches its pin. It first lays the picture out on the house's square canvas;
when the sources line ends too low it prints so ("bottom of the sources line at 15.08 in: too low" in the trial) and makes the
canvas taller: the drawing house's own behaviour, not a fault.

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
db8e84c54c8a0cd9f9f778f8acda9e78ed57eeeab4fd20b5e407da528836d916; its sources line ends at 12.68 in, so the canvas was not made
taller), not the published one; its `elements.tsv` had the published bytes (tried; see `RUN.txt`).

Fonts: Inter 4.1 (Ubuntu package fonts-inter 4.1+ds-1), found by matplotlib among the system fonts: Inter-Regular.otf
(d4f2b9e148059a15f014cb0f0b8fea8cd11bfa447dd483bedf1b0adc0e2ba799) and Inter-SemiBold.otf
(0a4d30778fa2dc239368d90fd854b88b27e7ede737450da72686a90eca66f02c); Inter-Bold.otf only for the DRAFT mark of a draft build. The
licence is OFL-1.1 and Apache-2.0: the fonts may be redistributed with software, so they could be put in this repository; they are
not copied here. If no font named Inter is installed, `build/house.py` draws in DejaVu Sans and the picture will not be the
published one; that was not tried.

## Check

`python3 -I -B figures/overlaps/check_figure.py` re-reads the published `elements.tsv` and checks every element against the two
repositories with the rules of the drawing house's checker (listed in the script's header; its planted faults are left out), and
also each grade definition on the picture against `CATALOGUE.md`: one line per element kind, and a last line `CHECK PASS 43
elements`. `python3 -I -B figures/overlaps/check_figure.py --control` checks a copy with the title's first number raised by 1 and
one word of a required wording changed; expected last line `CONTROL PASS 2 of 2 changes reported`. The check needs Python's standard
library only: run under the system Python with `-S`, so that neither numpy nor Pillow could be imported, it ended `CHECK PASS 43 elements`
and its control `CONTROL PASS 2 of 2 changes reported`; it passed under both Python stacks of the trial.

## What the picture does not show

As the foot says: the administration chose which files to post, so nothing here is a share of USAID's work or budget; "both" means
the same activity carries both tests, not necessarily in the same passage; an activity that meets three tests is counted in each of
its three pairs; programs and their named parts are both counted. Which activities make each pair is not on the picture:
`versions/2026-12-07a/catalogue_activities.tsv` (the grade under each test) gives them. 