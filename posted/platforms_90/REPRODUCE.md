# Reproducing the platforms figure (two images)

For an agent that has only the two repositories: this analysis repository (here called ANALYSIS; this folder stands in it as
`posted/platforms_90/`) and the data repository (DATA, whose `text/` folder holds the page texts): release data-v1.2, the release this analysis release pins (`DATA_PIN.txt`) and on which
`RUN.txt`, the trial at this place, ran. The pack was first tried with release data-v1.1 (`RUN.figures-trial.txt`); the 26 page texts it reads have
the same sha256 in both (`build/INPUTS.tsv`).

## Where this pack stands

This pack was built and first tried as `figures/platforms_90/` of release analysis-v1.2, with data-v1.1; that trial is kept as `RUN.figures-trial.txt`. Since release v1.3 the picture stands at `posted/platforms_90/`, so the pack stands there too: every path `figures/platforms_90/` in its texts, tables and scripts was changed to `posted/platforms_90/` (`PACK.tsv` names each file so changed), as were the names of the compiler's messages (below), and `RUN.txt` is the trial at this place, in analysis release v1.4 with data release v1.2, run as written below. An earlier trial at this place, started 2026-12-08T07:12:34Z on an earlier build of release v1.4, before the compiler's messages were named `owner-message-<time>-<subject>.txt` in this pack, is kept as `RUN.posted-trial-20261208T071233Z.txt`, with the names in it written as in the rest of the pack. The `record.tsv` that trial wrote (sha256 `2072202703a65da2...`, as that record prints it) differs from this pack's `build/inputs/record.tsv` only in the names of the 5 messages it cites, in 16 places: with the names written as here, it has the same bytes (compared for release v1.7 on that trial's output, which is not in the repositories).

The picture's `claims.tsv` and `elements.tsv` beside it are the tables published with release v1.3 (commit b9febda of this repository; made by the compiler's staging script, which is not in the repositories, from the drawing's own tables when the picture was first added) and stay as they were (`claims.tsv` but for the names of the compiler's messages, which this release writes `owner-message-<time>-<subject>.txt`). This pack's own `build/claims.tsv` and `build/elements.tsv`, which `check_figure.py` reads, were made separately, by the builder of this pack, in the columns its check reads. How they differ:
- `build/claims.tsv` against `claims.tsv`: here 279 lines in the columns claim, value_or_quotation, activity_id, row, document, page, grade, test, fit, where, element, source, source_words, note; published 279 lines in the columns claim, value_or_quotation, activity_id, row, document, page, grade, test, fit, where, element, source, source_words.
- `build/elements.tsv` against `elements.tsv`: the same columns and lines; they differ in `image` in 279 of 279 lines (for example `platforms_90_1.png` here, `figure.png` published).

## What the figure shows

Two images, 2600 pixels wide. Image 1 (`platforms_90_1.png`, 2600 x 3802) counts the 90 activities that meet the test "Asking
platforms to remove, restrict or flag content", counting every fit, in version **2026-12-07c** of the catalogue
(`versions/2026-12-07c/`), and splits them by the company their quoted words name (Facebook, Instagram or WhatsApp 41; Google or
YouTube 12; Twitter 5; no company named 38). It then draws a card for 15 of the 21 plain-fit activities whose quoted words name
Facebook, Instagram or WhatsApp (the other 6 are each kept apart from a drawn one: `build/inputs/not_drawn.tsv`): place, date, grade, the quoted words with document and page. Image 2 (`platforms_90_2.png`,
2600 x 4152) draws the 17 cards under the other three heads. 32 cards in all; the rule that chose them is
`build/inputs/card_rule.md` (by its first line, the rule "as its drawing lane wrote it before choosing", copied from the lane's notes, which are
not in the repositories). Every string on both images is a line of `build/elements.tsv`; `build/claims.tsv` gives
each with its activity, row, document, page, grade and source.

## Inputs

Every file the build and the check open, with its sha256, is listed in `build/INPUTS.tsv` (44 entries). In short:

| path | repository | sha256 |
|---|---|---|
| `activities/pairs_kept_apart_or_merged.tsv` | analysis | `e93e0386d76a5de1a27733b41e820fcf28c264c09da22b3710bffbd7b80b5dbe` |
| `figures/ukraine_timeline/claims.tsv` | analysis | `d7855f482dd92909ccd4fd0a94567b6207ba729256f70a13ac90be49b7d65332` |
| `figures/ukraine_timeline/elements.tsv` | analysis | `310d1176dcdf2600e1b94c0299aaa526f2f9b01e46a1f9ec74aa50c643a39ef7` |
| `row_tests.tsv` | analysis | `32d10e2ea2f9ff4a61c1eb7885936fe36fafc946813b2cbccd31af04c749ce25` |
| `versions/2026-12-07c/CATALOGUE.md` | analysis | `31579e6b97bcabbadcb1c208cedca67fcbc813dc57ccef946223efa9a4b3b634` |
| `versions/2026-12-07c/catalogue_activities.tsv` | analysis | `e1d9857b677701cc0b4a3f68ecdd290047c1afb06465be05427ae86fe725b9d0` |
| `versions/2026-12-07c/catalogue_rows.tsv` | analysis | `e0c249ea1603527b5acb575c6a69f0e63cd6107dc721e26381b1e199c7b164bc` |
| `versions/2026-12-07c/cuts/CUTS.md` | analysis | `89c87b5386e39bd5881ea1225118a597515a71b5a210fcd223977aa5f4f39cb0` |
| `versions/2026-12-07c/cuts/audience.tsv` | analysis | `88fb26e44b3b45a23a9ae33ad1968ddef553a4d3c91328f8a4267a844dcf68df` |
| `versions/2026-12-07c/cuts/overlaps.tsv` | analysis | `f1a6e925060ac57a2ba391082f292787c217e56b02aa75cce9cfe9dfe74460f4` |
| `versions/2026-12-07c/cuts/platforms.tsv` | analysis | `6394ff2b4898bda5da3482ca03443c975d2ab4e6be97ccd4c595f47389ea494c` |
| `versions/2026-12-07c/figure_table.tsv` | analysis | `0c29504dfe94ccdf6d47a7b380a0f1e0ec533b5a41b60f07cc6d322b38210425` |
| `versions/2026-12-07c/figure_table_plain_fit.tsv` | analysis | `d42116e7d716a2e1b59279deeee9e0c87b8af6fd9d23be1689ee5857655389cd` |
| `text/<document>.txt`, 26 documents | data | each in `build/INPUTS.tsv` |
| `posted/platforms_90/build/inputs/record.tsv` | this pack | `a36ef7ce5e5cd4cca36730d29e27218f2087603f13ef51aab9e43ee5b6ced472` |
| `posted/platforms_90/build/inputs/cards_selected.tsv` | this pack | `8643f7e651152c4b0b08cbf3a821deaed92db2aa7c83c80f5a26e36e39be07bc` |
| `posted/platforms_90/build/inputs/not_drawn.tsv` | this pack | `44e81584996f8e451864f73922fbdb3af172320fb056c4f26ea88a7edbaa0937` |
| `posted/platforms_90/build/inputs/card_rule.md` | this pack | `9b8456f5822a09e14d3fe6ca356fb4f8c491284cb13e82eb93165822eb591bc2` |

The scripts pin the catalogue files by sha256 and stop if one differs. `record.tsv`, `cards_selected.tsv` and `not_drawn.tsv` are
outputs of the first command below; they are in the pack so that the drawing can be redone without it and the selection read
without running anything. `build/inputs/sources_sha256.tsv` is the drawing lane's own list of what it read, with sha256; beside
each file it names the repository file with the same bytes, or says it is in neither repository (the compiler's messages, the
lane's row file and an earlier `build_cuts.py`).

## The command

Set `ANALYSIS`, `DATA` and `OUT` (a folder that does not exist yet; nothing is ever overwritten), then run:

```sh
cd "$ANALYSIS"
python3 -I -B posted/platforms_90/build/build_record.py --data "$DATA" --out "$OUT/record"
python3 -I -B posted/platforms_90/build/build.py --record "$OUT/record/record.tsv" --browser chrome --out "$OUT/figure"
sha256sum "$OUT"/record/* "$OUT"/figure/*
```

`build_record.py` chooses the cards by the rule (`build/select_cards.py`, which can also be run alone) and writes every string of
both images with its source; `build.py` lays the strings out as HTML and has the browser draw each image at 1300 CSS pixels wide,
device scale 2, full page. Without `--record` it draws from `build/inputs/record.tsv`.

## Outputs and their expected sha256

| file | sha256 |
|---|---|
| `$OUT/record/record.tsv` | `a36ef7ce5e5cd4cca36730d29e27218f2087603f13ef51aab9e43ee5b6ced472` (= `build/inputs/record.tsv`) |
| `$OUT/record/cards_selected.tsv` | `8643f7e651152c4b0b08cbf3a821deaed92db2aa7c83c80f5a26e36e39be07bc` (= `build/inputs/cards_selected.tsv`) |
| `$OUT/record/not_drawn.tsv` | `44e81584996f8e451864f73922fbdb3af172320fb056c4f26ea88a7edbaa0937` (= `build/inputs/not_drawn.tsv`) |
| `$OUT/figure/platforms_90_1.png` | `e87e36e6b5283b687894f8c6714decfcffd971570f036a88a5316194ec1e152d` (= `platforms_90_1.png`, the picture as placed) |
| `$OUT/figure/platforms_90_2.png` | `f275395500535977a267887f5bf5b0b51bb72761cea972bbb98f4913beff5628` (= `platforms_90_2.png`) |
| `$OUT/figure/platforms_90_1.html` | `ea646577871259c4751494c4aebcb1ddf111d8e6cfaa8ab5e2b2534e6545a601` |
| `$OUT/figure/platforms_90_2.html` | `0cfd43b931297960d886d4f84bb3c0e67409a4e3395c3a258177fe5a71bfb546` |
| `$OUT/figure/elements.tsv` | `7e367eb3a5ba1d1acafa66d31def22535da0498a8dbde35f0e9dfd6798178180` (= `build/elements.tsv`) |

## Software

As tested (Ubuntu 26.04.1, x86_64):
- Python 3.14.4, with playwright 1.62.0 (and its greenlet 3.5.5, pyee 13.0.1, typing_extensions 4.16.0) and Pillow 12.3.0.
- Google Chrome 158.0.8127.88, which Playwright starts with `--browser chrome` (its channel "chrome").
  The default `--browser chromium` (Playwright's own Chromium build) was not tested: that build was not installed on the machine.
- Fontconfig 2.17.1. The page asks for `Inter, sans-serif`. A DevTools font report of the pages as the pack's builder drew them (`build/font_report.json`, written by `build/font_report.py`:
  Chrome's `CSS.getPlatformFontsForNode` on every element; the pages it read have the sha256 given above for `$OUT/figure/platforms_90_1.html` and `$OUT/figure/platforms_90_2.html`) found every glyph drawn in Inter (image 1: Regular, Medium, SemiBold, Bold, ExtraBold; image 2: Regular, Medium, SemiBold, Bold)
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
  I did not test another browser version or other font files. If the bytes differ, the strings can still be compared
  (`build/elements.tsv` against `$OUT/figure/elements.tsv`).

## What I saw when I ran it

`build_record.py` printed a summary line beginning `record.tsv: 311 rows; cards 32 (paid for or done: 20, proposed: 12); counts
610=610 90=90 ...`, with every count recounted from the tables equal to the cut's.

It then printed four sentences under "not compared here (4)". Each is drawn on the figure (c01.x1, c17.x2, c23.x1, c25.x2), and
its only source is a check message of the catalogue's compiler that is in neither repository.

`build.py` printed one line per image (size, browser 158.0.8127.88, the sha256), then `elements: 279`. Every output equalled the
sha256 above: both pictures byte for byte the placed ones, and the record and the selection files equal to the pack's copies.
`RUN.txt` is the trial: copies of the two repositories with this pack in place, the command run as written above from a shell
whose environment held no other paths.

## How to check every element

```sh
cd "$ANALYSIS"
python3 -I -B posted/platforms_90/check_figure.py --data "$DATA"
python3 -I -B posted/platforms_90/check_figure.py --data "$DATA" --control
```

The first prints one line per element kind (13 kinds, 0 failures each) and the last line `CHECK PASS 279 elements`. It re-reads
`build/elements.tsv` and `build/claims.tsv` and checks each element against the two repositories only. Its rules are those of the drawing
lane's check:
- the counts are recounted from the catalogue and its cuts;
- every quotation is on its row and page;
- the dates and actors are on the cited pages;
- the grades and badges are the catalogue's;
- no two cards are a kept-apart pair;
- the required sentences appear once per image;
- no forbidden wording, curly mark or person's name;
- the sizes of the pictures are right.

The second changes, in copies in memory, the Meta count 41 to 42 and the quoted word "inauthentic accounts" to "suspicious
accounts". It must report both; its last line is `CONTROL PASS: 2 of 2 changes reported`. The wordings the compiler required are
not compared by the check (their messages are in neither repository); `build/claims.tsv` names 18 elements whose source column cites
such a message.

## What the picture does not show

- It shows which company the quoted passage names, not what the company did; no quoted passage shows USAID itself removing
  anything.
- The administration chose which files to post, so no count is a share of USAID's work or budget.
- 58 of the 90 activities are not drawn. Each is in `build/inputs/not_drawn.tsv` with the reason:
  - fit strained 35;
  - fit split 8;
  - graded discussed 3;
  - kept apart from a drawn activity 12 (the catalogue keeps the two apart as possibly the same one).
- It shows what the quoted pages say, not whether a platform acted on any request.
- The catalogue version is 2026-12-07c; nothing drawn is from a later reading.
