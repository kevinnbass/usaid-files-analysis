# Reproducing the monitoring figure (67 activities, two images)

For an agent that has only the two repositories: this analysis repository (here called ANALYSIS; this folder stands in it as
`posted/monitoring_67/`) and the data repository (DATA, release data-v1.2, whose `text/` folder holds the page texts).

## What the figure shows

Two images, `monitoring_67_1.png` (3000 x 7354) and `monitoring_67_2.png` (3000 x 7015), read from version **2026-12-07c** of
the catalogue (`versions/2026-12-07c/`).

They draw every activity that meets the catalogue's test "Monitoring what people, pages and outlets say" (test 2) with the grade
"paid for" and a plain fit: 67 of the 235 activities under the test.

- A strip on top counts the 235 by grade (92 paid for, 52 done, 79 proposed, 12 discussed) and fit (131 a plain fit, 70 strained,
  34 split), gives the 67, ranks what was watched by class, and ranks the 28 countries the 67 name.
- Every one of the 67 is a row: its place, a stretch of its quotation (25 words or fewer), its document and page. Rows are grouped
  by what the quoted words say was watched (eight classes, each defined on the figure), largest first. Image 1 holds social media
  (26) and news media (10); image 2 the other 31.
- Three rows are marked red: the same passage says accounts or pages were removed, disabled or deactivated.
- Under Kenya's quotation (activity c1_01-a028), whose drawn row is graded done, a line set at the data owner's check gives the
  words of the activity's paid-for row x1_05-038.

Every string is a line of `elements.tsv`; `claims.tsv` gives each with its activity, row, document, page, grade and source.
`build/inputs/selection_rule.md` is the written rule: which activities, what each row draws, the classes and their order.

## Inputs

Every file the build and the check open, with its sha256, is listed in `build/INPUTS.tsv` (36 entries). In short:

| path | repository | sha256 |
|---|---|---|
| `versions/2026-12-07c/catalogue_activities.tsv` | analysis | `e1d9857b677701cc0b4a3f68ecdd290047c1afb06465be05427ae86fe725b9d0` |
| `versions/2026-12-07c/catalogue_rows.tsv` | analysis | `e0c249ea1603527b5acb575c6a69f0e63cd6107dc721e26381b1e199c7b164bc` |
| `versions/2026-12-07c/CATALOGUE.md` | analysis | `31579e6b97bcabbadcb1c208cedca67fcbc813dc57ccef946223efa9a4b3b634` |
| `versions/2026-12-07c/cuts/CUTS.md` | analysis | `89c87b5386e39bd5881ea1225118a597515a71b5a210fcd223977aa5f4f39cb0` |
| `method/checks/place_mapping.tsv` | analysis | `887a232f5625246b5f7170c98ea8c83be1e3fe19769dd163ac046feac3ebe151` |
| `text/<document>.txt`, 26 documents | data | each in `build/INPUTS.tsv` (read by the check only) |
| `posted/monitoring_67/build/inputs/spec.tsv` | this pack | `d9834318dc0d54cd74f46f3cb2913c7c73871743f8260936a7b2d0d09ce03573` |
| `posted/monitoring_67/build/inputs/texts.tsv` | this pack | `96f27a20e883db3b75606064d6a42f4c1edc5a485def9a2d175081283bf3c902` |
| `posted/monitoring_67/build/inputs/owner_lines.tsv` | this pack | `9841baa8fa359285b15658f987193c32e7476482fdc56b6b6c624bdd87fb5215` |
| `posted/monitoring_67/build/inputs/record.tsv` | this pack | `c8ae27cefd75dfe0a3cc3d31dbcc80f58dd07609748318d6cb5dd4ac8c23888b` |

Notes on the pack's inputs:
- `spec.tsv` holds, for each of the 67, the choices the rule leaves to a reader: the one T2 row drawn, the stretch of its quotation,
  a second line from the same quotation, the classes and the words that decided them, a note. `build_record.py` checks every choice
  against the catalogue and stops on a fault.
- `texts.tsv` holds every other string, with placeholders that `build_record.py` fills from its counts.
- `owner_lines.tsv` holds the line under Kenya's quotation and the row it quotes.
- `record.tsv` is the output of the first command below, kept so that the drawing can be redone without it.
- The scripts pin the five analysis files by sha256 and stop if one differs.

## The command

Set `ANALYSIS`, `DATA` and `OUT` (a folder that does not exist yet; nothing is ever overwritten), then run:

```sh
cd "$ANALYSIS"
python3 -I -B posted/monitoring_67/build/build_record.py --out "$OUT/record"
python3 -I -B posted/monitoring_67/build/build.py --record "$OUT/record/record.tsv" --browser chrome --out "$OUT/figure"
sha256sum "$OUT"/record/* "$OUT"/figure/*
```

What each step does:
- `build_record.py` checks every choice of `spec.tsv` against the catalogue, recounts every number, and writes every string with
  its source to `record.tsv`.
- `build.py` lays the strings out as HTML. The browser draws each image 1250 CSS pixels wide at device scale 2.4 (3000 pixels),
  full page, and Playwright saves the screenshot. It also writes `elements.tsv` (columns image, element, text, record_id, part);
  the published `elements.tsv` beside this file holds the same elements in the columns of the other figures (image, element, kind,
  text, record_id, draft_basis).

Without `--record`, the drawing step reads `build/inputs/record.tsv`.

## Outputs and their expected sha256

| file | sha256 |
|---|---|
| `$OUT/record/record.tsv` | `c8ae27cefd75dfe0a3cc3d31dbcc80f58dd07609748318d6cb5dd4ac8c23888b` (= `build/inputs/record.tsv`) |
| `$OUT/figure/monitoring_67_1.png` | `e8f7815a8459e6f5e54e32cfdb028b3b342f68eb0ea1fb4091d0704cb5c2b93c` (= `monitoring_67_1.png`) |
| `$OUT/figure/monitoring_67_2.png` | `d33aca1cb75011da75e9fe1800e9a7a5f6725758ac91f8e04bb31a7316f881ae` (= `monitoring_67_2.png`) |
| `$OUT/figure/monitoring_67_1.html` | `148cce85d6a3b1fcec005f5d2cc07e6cee0fef605edb8bbc3156a4c1a5a9f3e5` |
| `$OUT/figure/monitoring_67_2.html` | `79d14cfd28d74e19c3e8d1961f21dd3ca22f51fdb8fe085d49df6735bc9b04e2` |
| `$OUT/figure/elements.tsv` | `aa7ad70e0f8469270bdb53baf22ed3ea6d1f66470672dcd2509b4a3f8ba735df` |

## Software

As tested (Ubuntu, x86_64, GNU libc 2.43: the author's record of the machine; `RUN.txt` records the Python packages and the browser):
- Python 3.14.4, with playwright 1.62.0 (and its greenlet 3.5.5, pyee 13.0.1, typing_extensions 4.16.0) and Pillow 12.3.0, in a new
  virtual environment holding only those packages.
- Google Chrome 158.0.8127.88, which Playwright starts with `--browser chrome` (the default). `--browser chromium` starts
  Playwright's own Chromium; it was not used in the trials.
- Fontconfig 2.17.1; the system zlib 1.3.1 (Ubuntu zlib1g 1:1.3.dfsg+really1.3.1-1ubuntu3.2); both the author's record of the machine, not in `RUN.txt`.

Fonts: the page asks for `Inter, sans-serif`, at weights 400 to 820 and one italic. By the author's record of the machine (not in `RUN.txt`), Inter was installed from Debian's package fonts-inter 4.1+ds-1, and fontconfig matches the name "Inter" to `Inter-Regular.otf`. Which faces Chrome chose for each weight was
not recorded. The package's faces for those weights, with their sha256 as the author recorded them on that machine (the first six, with the same sha256, stand in `figures/amounts/build/fonts/`; `Inter-Black.otf` is in neither repository):

| file | sha256 |
|---|---|
| `Inter-Regular.otf` | `d4f2b9e148059a15f014cb0f0b8fea8cd11bfa447dd483bedf1b0adc0e2ba799` |
| `Inter-Italic.otf` | `3bdf49f72ad2f2959a2619ceef700784504f6d17f502e2e2bc6edce5d43ca631` |
| `Inter-Medium.otf` | `6c222ed2c3660524dd0c14fb745e00fee65c5361ab28f60fba6730bf4e648763` |
| `Inter-SemiBold.otf` | `0a4d30778fa2dc239368d90fd854b88b27e7ede737450da72686a90eca66f02c` |
| `Inter-Bold.otf` | `9fc6261e817d0b1b2bf1953d8799bb1c837d11aeebbf83ae352e7b4d6de6425d` |
| `Inter-ExtraBold.otf` | `db2643a54b9c2492e99cd70f73702906d1677aedde969f63bffd4cbc3789ad6d` |
| `Inter-Black.otf` | `da79284ab25b9630e62d967d84fe1c3a1766fa2d7eb39314849ceb3b0759c362` |

The package's copyright file gives their licence as OFL-1.1 and Apache-2.0; under the SIL Open Font License 1.1 the fonts may be
copied into a repository with their licence. They are not copied into this pack: install Inter so that fontconfig finds it under
the name "Inter".

No other browser version, font files or zlib were tried. If the bytes differ, the strings can still be compared
(`$OUT/figure/elements.tsv` against the elements of `elements.tsv`).

## What I saw when I ran it

`RUN.pack-trial.txt` is the record of the first of three trials; `RUN.txt` is the trial of this pack at its place in this repository, on copies of releases analysis-v1.5 and data-v1.2 (its third line). Each trial copied release analysis-v1.3 (every file checked against its
`MANIFEST.sha256`) and the `text/` folder of release data-v1.2 (checked the same way), put this pack in place, made both copies
read-only, and ran the command above as written from a shell whose environment held only PATH, HOME, ANALYSIS, DATA and OUT.
- `build_record.py` printed `record rows 547`, then each count (610; 235 = 92 + 52 + 79 + 12; 131, 70, 34; 67; 28 countries,
  Ukraine 15, Georgia 10) and the sha256 of `record.tsv`.
- `build.py` printed each image's size (3000 x 7354 and 3000 x 7015), no overflowing element, 379 elements and the browser
  158.0.8127.88.

Every output equalled the sha256 above in each trial, both pictures byte for byte the pictures of this pack; nothing in the
copies of the two repositories was written or changed.

## How to check every element

```sh
cd "$ANALYSIS"
python3 -I -B posted/monitoring_67/check_figure.py --data "$DATA"
python3 -I -B posted/monitoring_67/check_figure.py --data "$DATA" --control
```

The first command prints one line per element kind (17 kinds, 0 failures each), a line for the counts and wording of the whole
figure (0 failures), the number of quotations placed on their page (74 of 74), and its last line is `CHECK PASS 379 elements`.
It re-reads `elements.tsv`, `claims.tsv` and `build/inputs/record.tsv` and checks each element against the two repositories only:
- Every count is recounted from `catalogue_activities.tsv`, and the test's counts a second time from its section of
  `CATALOGUE.md` (the header's counts and the entries paid for and not strained).
- Every country line is recounted through the place mapping.
- Every quotation must be inside its row's quotation, in order, in a T2 row of its activity, 25 words or fewer, with no dollar
  sum, its document title and page the row's, and is looked for on its page in `text/`.
- Every class must rest on words inside the drawn words; social-media words in the activity's T2 passages must agree with the
  class (one exception, c1_01-a049, named in the rule).
- The line under Kenya's quotation must quote row x1_05-038 (paid for, T2, the same activity) and its page, and stand directly
  under the quotation.
- The required sentences must stand once on each image.
- There must be no forbidden wording, person's name or curly mark.
- Each picture must have its size.

The second command changes, in copies in memory, Ukraine's count from 15 to 16 and the quoted words "social media monitoring
reports" to "social media monitoring notes". It must report both, and its last line is `CONTROL PASS: 2 of 2 changes reported`.

## What the picture does not show

- The administration chose which files to post: nothing here is a share of USAID's work or budget.
- A passage shows what a document says was paid for, not what was then done with what was watched.
- 11 of the 610 activities are programs described as a whole whose 45 named parts are also counted; of the 67, 5 are programs
  described as a whole and 9 are named parts of a program (8 of them parts of a program also drawn).
- None of the 67 meets the catalogue's sixth test, "Reaching or concerning audiences in the United States".
- The classes are this figure's, read from the drawn words only; one stretch stands for each activity and is not a summary of it.
- An activity that names two countries counts under each (one activity names ten).
- At least two independent readers, all of them AI models, judged every activity; a third reader still missed about one known
  passage in five, so the files hold more than any version lists.
