# Reproducing the places figure (68 countries and territories)

For an agent that has only the two repositories: this analysis repository (here called ANALYSIS; this folder stands in it as
`posted/places_68/`) and the data repository (DATA, whose `text/` folder holds the page texts): release data-v1.2, the release this analysis release pins (`DATA_PIN.txt`) and on which
`RUN.txt`, the trial at this place, ran. The pack was first tried with release data-v1.1 (`RUN.figures-trial.txt`); the 91 page texts it reads have
the same sha256 in both (`build/INPUTS.tsv`).

## Where this pack stands

This pack was built and first tried as `figures/places_68/` of release analysis-v1.2, with data-v1.1; that trial is kept as `RUN.figures-trial.txt`. Since release v1.3 the picture stands at `posted/places_68/`, so the pack stands there too: every path `figures/places_68/` in its texts, tables and scripts was changed to `posted/places_68/` (`PACK.tsv` names each file so changed), as were the names of the compiler's messages (below), and `RUN.txt` is the trial at this place, in analysis release v1.4 with data release v1.2, run as written below. An earlier trial at this place, started 2026-12-08T07:12:37Z on an earlier build of release v1.4, before the compiler's messages were named `owner-message-<time>-<subject>.txt` in this pack, is kept as `RUN.posted-trial-20261208T071233Z.txt`, with the names in it written as in the rest of the pack. The `record.tsv` that trial wrote (sha256 `b373e78a669924f1...`, as that record prints it) differs from this pack's `build/inputs/record.tsv` only in the name of the 1 message it cites: with the names written as here, it has the same bytes (compared for release v1.7 on that trial's output, which is not in the repositories).

The picture's `claims.tsv` beside it is the table published with release v1.3 (commit b9febda of this repository; made by the compiler's staging script, which is not in the repositories, from the drawing's own tables when the picture was first added) and stays as it was, but for the names of the compiler's messages, which this release writes `owner-message-<time>-<subject>.txt`. This pack's own `build/claims.tsv`, which `check_figure.py` reads, was made separately, by the builder of this pack, in the columns its check reads. How it differs:
- `build/claims.tsv` against `claims.tsv`: the same columns and lines; they differ in `where` in 230 of 230 lines (for example `places_68.png` here, `figure` published); `source` in 223 of 230 lines (for example `N:68: versions/2026-12-07c/cuts/places.tsv, kind country or ` here, `N:68: cuts/places.tsv, kind country or territory; cuts/CUTS.` published).

## What the figure shows

One image, `places_68.png`, 2600 x 4144, read from version **2026-12-07c** of the catalogue (`versions/2026-12-07c/`).

It counts every country and territory named in the quoted passages of the 610 activities that meet at least one of the six
tests, counting every fit. There are 68, ranked by how many activities name each.

- A strip splits the 610: 327 name a country or territory, 47 name only a region, a group or "global", and 236 name no place.
- Each of the 12 places named by 10 or more activities gets:
  - a bar split by each activity's strongest grade;
  - one quoted line from the documents, with its document, page and grade.
- The places named by 3 to 9 activities (27) and by 1 or 2 (29) are listed with their counts.
- So are the regions, the groups and "global".

Every string is a line of `elements.tsv`; `build/claims.tsv` gives each with its activities, row, document, page, grade and source.

## Inputs

Every file the build and the check open, with its sha256, is listed in `build/INPUTS.tsv` (120 entries). In short:

| path | repository | sha256 |
|---|---|---|
| `activities/pairs_kept_apart_or_merged.tsv` | analysis | `e93e0386d76a5de1a27733b41e820fcf28c264c09da22b3710bffbd7b80b5dbe` |
| `method/checks/place_mapping.tsv` | analysis | `887a232f5625246b5f7170c98ea8c83be1e3fe19769dd163ac046feac3ebe151` |
| `versions/2026-12-07c/CATALOGUE.md` | analysis | `31579e6b97bcabbadcb1c208cedca67fcbc813dc57ccef946223efa9a4b3b634` |
| `versions/2026-12-07c/catalogue_activities.tsv` | analysis | `e1d9857b677701cc0b4a3f68ecdd290047c1afb06465be05427ae86fe725b9d0` |
| `versions/2026-12-07c/catalogue_rows.tsv` | analysis | `e0c249ea1603527b5acb575c6a69f0e63cd6107dc721e26381b1e199c7b164bc` |
| `versions/2026-12-07c/cuts/CUTS.md` | analysis | `89c87b5386e39bd5881ea1225118a597515a71b5a210fcd223977aa5f4f39cb0` |
| `versions/2026-12-07c/cuts/places.tsv` | analysis | `faa9cd2bc8078d978b72885ad5200d54370490621c2b8c6d11d73ef37d00453c` |
| `versions/2026-12-07c/figure_elements.tsv` | analysis | `31dc0de0a7a5eb133ab66c64d702b70dba3881d7c5c043ec9fe7395835bf248b` |
| `versions/2026-12-07c/figure_elements_plain_fit.tsv` | analysis | `8ed134c2616c5b3c33fa79bcb3f6bfc96622d6657c7b5a05be3e6d0246052eb0` |
| `versions/2026-12-07c/figure_table.tsv` | analysis | `0c29504dfe94ccdf6d47a7b380a0f1e0ec533b5a41b60f07cc6d322b38210425` |
| `versions/2026-12-07c/figure_table_plain_fit.tsv` | analysis | `d42116e7d716a2e1b59279deeee9e0c87b8af6fd9d23be1689ee5857655389cd` |
| `text/<document>.txt`, 91 documents | data | each in `build/INPUTS.tsv` |
| `posted/places_68/build/inputs/line_end_joins.tsv` | this pack | `782e7bd3a098e125474dd177994917fac0bd8254e53d3cc87bdca98767af912b` |
| `posted/places_68/build/inputs/quoted_lines.tsv` | this pack | `83e9cda1167a5003663e4ab94e194add4948a267d68bef94912d1482dbf3c671` |
| `posted/places_68/build/inputs/selection_log.tsv` | this pack | `f96b367a6a33fac5450939db891b6c6a020a9ee095f028127b2d2123c1c37e37` |
| `posted/places_68/build/inputs/record.tsv` | this pack | `490de85249cd47b45304f35d0edfb9bacd7d172d0ec0059c5c8ff95a3e41c5cc` |
| `posted/places_68/build/inputs/selection_rule.md` | this pack | `91771f41ae875f923e4fa718d8d1e6bb72bf54d9022cbdcb05eef74732cf11f3` |

Notes on the pack's inputs:
- `selection_rule.md` is the written rule for the quoted lines, with its four amendments. The rule's earlier versions are kept as
  text, each with the lines it chose and its full selection log: `build_select.rule_v1.py.txt` to `rule_v4`,
  `quoted_lines.rule_v1.tsv` to `v4`, and `selection_log.rule_v1.tsv` to `v4`. Their sha256 are in `build/INPUTS.tsv`. They are
  records and are not run by the command below.
- `line_end_joins.tsv` stands in for the machine word list the drawing lane's `dehyph.py` read. It lists 396 words broken at a
  line end in a quotation or on a page, joined, and whether that word list held each (32 yes, 364 no). `build/dehyph.py` reads it
  and stops on a join it does not list.
- `quoted_lines.tsv`, `selection_log.tsv` and `record.tsv` are outputs of the commands below, kept so that the drawing can be redone
  without them.

- `owner_hashes.tsv` is the drawing lane's own list of what it read, with sha256. Beside each file it names the repository file
  with the same bytes, or says it is in neither repository (the compiler's messages, an earlier `build_cuts.py`, a draft README and
  one file outside the project).

The scripts pin the catalogue files by sha256 and stop if one differs.

## The command

Set `ANALYSIS`, `DATA` and `OUT` (a folder that does not exist yet; nothing is ever overwritten), then run:

```sh
cd "$ANALYSIS"
python3 -I -B posted/places_68/build/build_select.py --data "$DATA" --out "$OUT/selection"
python3 -I -B posted/places_68/build/build_record.py --data "$DATA" --quoted-lines "$OUT/selection/quoted_lines.tsv" --out "$OUT/record"
python3 -I -B posted/places_68/build/build.py --record "$OUT/record/record.tsv" --browser chrome --out "$OUT/figure"
sha256sum "$OUT"/selection/* "$OUT"/record/* "$OUT"/figure/*
```

What each step does:
- `build_select.py` applies the written rule: one quoted line for each place named by 10 or more activities.
- `build_record.py` recounts every number from the tables and writes every string with its source.
- `build.py` lays the strings out as HTML. The browser draws it 2600 CSS pixels wide at device scale 1, full page, and Pillow saves
  the screenshot as RGB with `optimize=True`.

Without `--quoted-lines`, the record step reads `build/inputs/quoted_lines.tsv`; without `--record`, the drawing step reads
`build/inputs/record.tsv`.

## Outputs and their expected sha256

| file | sha256 |
|---|---|
| `$OUT/selection/quoted_lines.tsv` | `83e9cda1167a5003663e4ab94e194add4948a267d68bef94912d1482dbf3c671` (= `build/inputs/quoted_lines.tsv`) |
| `$OUT/selection/selection_log.tsv` | `f96b367a6a33fac5450939db891b6c6a020a9ee095f028127b2d2123c1c37e37` (= `build/inputs/selection_log.tsv`) |
| `$OUT/record/record.tsv` | `490de85249cd47b45304f35d0edfb9bacd7d172d0ec0059c5c8ff95a3e41c5cc` (= `build/inputs/record.tsv`) |
| `$OUT/figure/places_68.png` | `4832df3368dd49c4ae9dacfacab16fa7fc3c8bfc9e9c96109d05603b38b97d07` (= `places_68.png`, the picture as placed) |
| `$OUT/figure/places_68.html` | `3907b3ef634c735240ea8bf24af6f090d8c92c6079e4b74b27fb2799817bcad3` |
| `$OUT/figure/elements.tsv` | `498c918f4e7daff5c7c871964dc1172109a11c87c416059c5c2f93de22e1e52e` (= `elements.tsv`) |

## Software

As tested (Ubuntu 26.04.1, x86_64):
- Python 3.14.4, with playwright 1.62.0 (and its greenlet 3.5.5, pyee 13.0.1, typing_extensions 4.16.0) and Pillow 12.3.0.
- Pillow wrote the PNG through the system zlib 1.3.1 (Ubuntu zlib1g 1:1.3.dfsg+really1.3.1-1ubuntu3.2).
- Google Chrome 158.0.8127.88, which Playwright starts with `--browser chrome`. The default `--browser chromium` (Playwright's own
  Chromium build) was not tested: that build was not installed on the machine.
- Fontconfig 2.17.1.

Fonts: the page asks for `Inter, sans-serif`. A DevTools font report of the page as the pack's builder drew it (`build/font_report.json`, written by `build/font_report.py`:
Chrome's `CSS.getPlatformFontsForNode` on every element; the page it read has the sha256 given above for `$OUT/figure/places_68.html`) found every glyph drawn in Inter (Regular, Medium, SemiBold, Bold, ExtraBold)
and none in another font; the report does not name the browser's version. The five faces, from Debian's package fonts-inter 4.1+ds-1:

| file | sha256 |
|---|---|
| `Inter-Regular.otf` | `d4f2b9e148059a15f014cb0f0b8fea8cd11bfa447dd483bedf1b0adc0e2ba799` |
| `Inter-Medium.otf` | `6c222ed2c3660524dd0c14fb745e00fee65c5361ab28f60fba6730bf4e648763` |
| `Inter-SemiBold.otf` | `0a4d30778fa2dc239368d90fd854b88b27e7ede737450da72686a90eca66f02c` |
| `Inter-Bold.otf` | `9fc6261e817d0b1b2bf1953d8799bb1c837d11aeebbf83ae352e7b4d6de6425d` |
| `Inter-ExtraBold.otf` | `db2643a54b9c2492e99cd70f73702906d1677aedde969f63bffd4cbc3789ad6d` |

Their licence, as that package's copyright file (`/usr/share/doc/fonts-inter/copyright`) states it: "License: OFL-1.1 and Apache-2.0"
(the texts of both, as that file gives them, stand in `figures/amounts/build/fonts/LICENSE-Inter.txt` of this repository). They are
not copied into this pack: install Inter so that fontconfig finds it under the name "Inter".

I did not test another browser version, other font files, or another zlib. If the bytes differ, the strings can still be compared
(`elements.tsv` against `$OUT/figure/elements.tsv`).

## What I saw when I ran it

- `build_select.py` printed one line for each of the 12 leading places (place, count, activity, row, document, page, grade, the
  line), then `leading places 12; chosen 12; candidates logged 507`.
- `build_record.py` printed `record rows 641; places 89 lines recounted equal; 327=327 283=283 236=236 only region 20 only group 6
  only global 21; 418=418; 391=391`.
- `build.py` printed one line giving the size (2600, 4144), no layout faults, the browser 158.0.8127.88 and the PNG's sha256.

Every output equalled the sha256 above, the picture byte for byte the placed one. `RUN.txt` is the trial: copies of the two
repositories with this pack in place, and the command run as written above from a shell whose environment held no other paths.

## How to check every element

```sh
cd "$ANALYSIS"
python3 -I -B posted/places_68/check_figure.py --data "$DATA"
python3 -I -B posted/places_68/check_figure.py --data "$DATA" --control
```

The first command prints one line per element kind (21 kinds, 0 failures each), and its last line is `CHECK PASS 161 elements`.
It re-reads `elements.tsv` and `build/claims.tsv` and checks each element against the two repositories only. Its rules are the drawing
lane's check:
- Every place count is recounted from the activities and the place mapping and must equal `cuts/places.tsv`.
- Every headline number is recounted, including 391 from the kept-apart pairs.
- Every quoted line must be inside its row's quotation and on its page, with the grade word, title and page of the row.
- No two quoted activities may be a kept-apart pair.
- The required sentences must appear once.
- There must be no forbidden wording, curly mark or person's name.
- The picture must have the right size.

The second command changes, in copies in memory, Ukraine's count from 36 to 37 and the quoted words "Serbian youth" to "Serbian
voters". It must report both, and its last line is `CONTROL PASS: 2 of 2 changes reported`.

## What the picture does not show

- The administration chose which files to post, so nothing here is a share of USAID's work or budget.
- A count is of activities documented in the posted files, not of USAID's presence, programs or spending in a country.
- These are countries named in the quoted passages. An activity that names two counts under each, so the 68 rows add up to 418,
  not 327.
- A place counts where an activity's rows print it as where the activity takes place or whom it concerns.
- 11 of the 610 activities are programs described as a whole whose 45 named parts are also counted.
- Parts of a country (Crimea, Donbas) are counted under the country.
- The United States line holds activities whose rows say they concern the United States. It is not the same as the U.S.-audiences
  test.
- One quoted line stands for each leading place. It is not a summary of that place's activities.
