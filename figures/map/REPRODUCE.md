# Rebuilding the figure "The USAID Files' activities name 58 countries and territories; Georgia and Ukraine lead, with 28 each"

For an agent or a person who has only the two public repositories: this repository (the analysis) and the data repository
(https://github.com/kevinnbass/usaid-files-data). Everything below was run in a trial on 2026-12-08 (see `RUN.txt` beside this
file); nothing here is a statement that was not tried, except where it says "not tried".

## What the figure shows

It shows a world map of the countries and territories named in the quoted passages of the 410 activities of version 2026-12-07a,
shaded by how many activities name each, with the twelve named most listed beside it (and how many of them the documents show paid
for), and the places that are not countries counted apart.

Catalogue version: 2026-12-07a (410 activities). The picture was drawn by the drawing house's scripts of 2026-12-07 from one table,
`versions/2026-12-07a/cuts/places.tsv`; the scripts in `build/` are those scripts, repackaged to read this repository (the drawing
code is unchanged; only where the inputs are read from, the output folder, and the removal of the text written for a post, which is
not on the picture).

## Inputs

Every input, with its repository, sha256 and what is read from it, is in `build/INPUTS.tsv`: the table, `CUTS.md` beside it (for the
counts its sentences give), `versions/2026-12-07a/programs_and_parts.tsv` and `catalogue_activities.tsv` (the foot's programs
sentence). The table's sha256 must equal its pin there, or the build stops. The map's shapes are not in the tables:
`build/inputs/naturalearth_lowres/` holds Natural Earth's 1:110m countries (public domain; the five files of the layer, sha256 in
`build/INPUTS.tsv`), and `build/inputs/shape_names.tsv` (87f1c9bd883c6d8b830a171bd82666c435f8f6e160264468a2917a01d92346aa) joins 7
place names of `places.tsv` to the names in the shapes file.

## Command

Put the two repositories side by side as folders `usaid-files-analysis` and `usaid-files-data` (the check reads the data repository;
otherwise give it `--data <folder>`), and run from the root of `usaid-files-analysis`, with a `python3` that has the packages below:

```
python3 -I -B figures/map/build/build_cut1_map.py --final --out ../rebuilt_map
sha256sum ../rebuilt_map/cut1_map.png figures/map/map.png
cmp ../rebuilt_map/cut1_map.png figures/map/map.png && echo "same bytes: picture"
cmp ../rebuilt_map/elements.tsv figures/map/elements.tsv && echo "same bytes: elements.tsv"
python3 -I -B figures/map/check_figure.py
python3 -I -B figures/map/check_figure.py --control
```

`--out` must be a new folder; the build refuses the folder of the published picture and never overwrites a picture.

## What it writes, and what to expect

Into `../rebuilt_map/`: `cut1_map.png` (the published `figures/map/map.png`), `elements.tsv`, `cut1_map.svg`, smaller copies
`cut1_map_1200.png` and `cut1_map_560.png`, and `build.json` (paths and sha256 of what was read and written). Only the PNG and
`elements.tsv` are published. Expected:

```
bd1d01fecdb51adc9e5d65b7419f02a05920586c6ab5fec17ab09900efa742ad  ../rebuilt_map/cut1_map.png
```

a picture of 3000 x 3124 pixels. What the trial saw: the picture and `elements.tsv` "same bytes" as the published ones. The build
prints the sha256 of each table it reads and whether it matches its pin. The map sets its own height (the trial printed "sources end
about 15.38 of 15.62 in").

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

No browser is used. Whether the map comes out the same under matplotlib 3.10.7 was not tried (see shapely below); the other two cut
pictures of this set came out at another size under it (see their `RUN.txt`). The map needs shapely as well: under the system Python
of the trial machine, which has no shapely, the build stops with `ModuleNotFoundError: No module named 'shapely'` (tried).

Fonts: Inter 4.1 (Ubuntu package fonts-inter 4.1+ds-1), found by matplotlib among the system fonts: Inter-Regular.otf
(d4f2b9e148059a15f014cb0f0b8fea8cd11bfa447dd483bedf1b0adc0e2ba799) and Inter-SemiBold.otf
(0a4d30778fa2dc239368d90fd854b88b27e7ede737450da72686a90eca66f02c); Inter-Bold.otf only for the DRAFT mark of a draft build. The
licence is OFL-1.1 and Apache-2.0: the fonts may be redistributed with software, so they could be put in this repository; they are
not copied here. If no font named Inter is installed, `build/house.py` draws in DejaVu Sans and the picture will not be the
published one; that was not tried.

## Check

`python3 -I -B figures/map/check_figure.py` re-reads the published `elements.tsv` and checks every element against the two
repositories with the rules of the drawing house's checker (listed in the script's header; its planted faults are left out), and
also each grade definition on the picture against `CATALOGUE.md`: one line per element kind, and a last line `CHECK PASS 135
elements`. `python3 -I -B figures/map/check_figure.py --control` checks a copy with the title's first number raised by 1 and one
word of a required wording changed; expected last line `CONTROL PASS 2 of 2 changes reported`. The check needs Python's standard
library and numpy (it imports the build's step rule); it passed under both Python stacks of the trial.

## What the picture does not show

As the foot says: the administration chose which files to post, so nothing here is a share of USAID's work or budget; counts are
activities, by the countries named in their quoted passages, not USAID's presence, programs or spending in a country; an activity
naming two countries counts under each; the United States line is not the U.S.-audiences test; programs and their named parts are
both counted. The picture does not show which activities or passages name a country: `versions/2026-12-07a/catalogue_activities.tsv`
(column `countries`) and `method/checks/place_mapping.tsv` do. 