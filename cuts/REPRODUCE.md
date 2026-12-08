# Rebuilding the cut tables

For an agent or a person who has only the two public repositories: this repository (the analysis) and the data repository
(https://github.com/kevinnbass/usaid-files-data). Everything below was run in a trial on 2026-12-08 (see `RUN.txt` beside this
file); nothing here is a statement that was not tried, except where it says "not tried".

## What the tables show

The cuts are tables, not pictures: the catalogue's activities counted along one question each. `CUTS.md` beside them gives every
counting rule. They exist for two frozen versions of the catalogue: 2026-12-07a (410 activities, in `versions/2026-12-07a/cuts/`)
and 2026-12-07c (610 activities, in `cuts/`, the same bytes as `versions/2026-12-07c/cuts/`).

| table | counts | versions |
|---|---|---|
| `places.tsv` | activities by each place their rows name | a, c |
| `overlaps.tsv` | activities by how many tests they meet, and for every pair of tests | a, c |
| `platforms.tsv` | activities under the platforms test by the company their quoted words name | a (names as printed), c |
| `platforms.v2.tsv` | the same, names matched whatever their case (the corrected table; see `ERRATA.md` beside it) | a |
| `kinds.tsv` | rows (not activities) by the kind of activity the reader recorded | a, c |
| `audience.tsv` | activities under the messaging test: audience told, said to be hidden, not stated | c |
| `amounts.tsv`, `amounts.v2.tsv` | the amounts the documents print, with the field check and two readers' judgment of their scope | c |

## The route, step by step (as run in the trial)

1. **Rows.** Version c: the data repository's `rows.tsv` (uid, document, activity code, grade): 4,491 rows. Version a: neither
   repository holds that version's rows, so `build/inputs/rows_2026-12-07a.tsv` holds the same fields of its 4,458 rows (extracted
   from the compiler's rows file, whose sha256 the version's pins name; no quotation).
2. **Tests.** Version c: each row's tests from this repository's `row_tests.tsv`, joined by uid; a row not listed there has no test
   (1,039 rows with a test). Version a: the tests column of the same input (756 rows with a test).
3. **Activities.** `versions/<V>/catalogue_activities.tsv` (one line per activity: its grade under each test, the places its rows
   name, its strongest grade) and `versions/<V>/catalogue_rows.tsv` (the rows of each activity, with their quotations and tests).
   Their sha256 must equal the version's pins (`build/inputs/pins_<V>.tsv`), or nothing is built. The script does not group rows
   into activities again: the grouping is the catalogue's own.
4. **Cuts.** `places.tsv` from the activities' places, joined through `method/checks/place_mapping.tsv`; `overlaps.tsv` from the
   grades; `platforms.tsv` from the quotations of each activity's rows under the platforms test; `kinds.tsv` from the rows of steps 1
   and 2; for version c also `audience.tsv` (with `method/checks/fieldcheck_attribution.tsv`), `amounts.tsv`
   (`method/checks/fieldcheck_amounts.tsv`), then `amounts.v2.tsv` and `ERRATA.md` (the two scope readers, the supervisor's
   decisions, the note corrections, and `activities/pairs_kept_apart_or_merged.tsv`); and `CUTS.md`.

Every input, with its repository, sha256 and what is read from it, is in `build/INPUTS.tsv`. The three files in `build/inputs/`:

| file | sha256 |
|---|---|
| `rows_2026-12-07a.tsv` | 53d2ed53057c412cc97622fb36d00136a4afd4f1399b8a23792bfe72bfc7b3e8 |
| `pins_2026-12-07a.tsv` | 3a4d5708fa0ff46e9e7de8a52960fdcb0dd02e0c37ad4e690769bd71f24b3a13 |
| `pins_2026-12-07c.tsv` | 36fe266d27ff1621ffd78deac5bd4512037b6dcbfb2dbaf4ef66e425a3ad2adb |

The compiler's script changed during 2026-12-07; `build/rebuild_cuts.py` applies, for each file, the rule it was built with (its
header says which): version a's `platforms.tsv` (and its sentence in version a's `CUTS.md`) matches company names as printed;
version a's `platforms.v2.tsv` and version c's `platforms.tsv` match them whatever their case.

## Command

Put the two repositories side by side as folders `usaid-files-analysis` and `usaid-files-data` (or give `--data <folder>`), and run
from the root of `usaid-files-analysis`:

```
python3 -I cuts/build/rebuild_cuts.py --out ../rebuilt_cuts
for f in ../rebuilt_cuts/2026-12-07c/*; do cmp -s "$f" "cuts/${f##*/}" && cmp -s "$f" "versions/2026-12-07c/cuts/${f##*/}" && echo "same bytes: $f" || echo "DIFFERENT: $f"; done
for f in ../rebuilt_cuts/2026-12-07a/*; do cmp -s "$f" "versions/2026-12-07a/cuts/${f##*/}" && echo "same bytes: $f" || echo "DIFFERENT: $f"; done
diff ../rebuilt_cuts/2026-12-07a/CUTS.md versions/2026-12-07a/cuts/CUTS.md
```

`--out` must be a new folder outside the repository; nothing is overwritten.

## What it writes, and what to expect

`../rebuilt_cuts/2026-12-07c/`: `CUTS.md ERRATA.md amounts.tsv amounts.v2.tsv audience.tsv kinds.tsv overlaps.tsv places.tsv
platforms.tsv`; `../rebuilt_cuts/2026-12-07a/`: `CUTS.md kinds.tsv overlaps.tsv places.tsv platforms.tsv platforms.v2.tsv`. The
script prints the totals a checker should find again (version a: 410 activities, 58 countries and territories, 248 activities name
one, 86 meet two or more tests; version c: 610, 68, 327, 135).

What the trial saw: every file of version c, and every table of version a, "same bytes". Version a's `CUTS.md` prints "DIFFERENT",
and the `diff` (exit status 1) shows only the six lines of its last section, "## Check of these tables", which the compiler wrote by
hand after an independent recount; the rest of the file is the same. The comparison is the check of this pack: there is no picture,
so there is no `check_figure.py`.

Not rebuilt (written by hand, not by a script): `versions/2026-12-07a/cuts/ERRATA.md`, that last section of its `CUTS.md`, and
`versions/2026-12-07a/cuts/CUTS.v1.md` (the first wording of `CUTS.md`, from a script that is not kept). `CUTS.md` names the sha256 of
the compiler's rows file (it comes from the pins); that file is in neither repository.

## Software

Python's standard library only. The trial ran Python 3.14.4 (Ubuntu 26.04.1 LTS, python3.14 3.14.4-1ubuntu0.2). No fonts, no
browser.

## What the tables do not show

`CUTS.md` says what each table may and may not be read as: the administration chose which files to post, so nothing is a share of
USAID's work or budget; a place line is the countries named in the quoted passages, not USAID's presence, programs or spending
there; `platforms.tsv` shows which company the quoted passage names, not what the company did; `kinds.tsv` counts rows, not activities.
