# Reproducing the quotation card "Facebook credited the USAID-supported ..."

For an agent that has only the two repositories: this analysis repository (here called ANALYSIS; this folder stands in it as
`posted/quote_card_facebook/`) and the data repository (DATA, whose `text/` folder holds the page texts): release data-v1.2, the release this analysis release pins (`DATA_PIN.txt`) and on which
`RUN.txt`, the trial at this place, ran. The pack was first tried with release data-v1.1 (`RUN.figures-trial.txt`); the 3 page texts it reads have
the same sha256 in both (`build/INPUTS.tsv`).

## Where this pack stands

This pack was built and first tried as `figures/quote_card_facebook/` of release analysis-v1.2, with data-v1.1; that trial is kept as `RUN.figures-trial.txt`. Since release v1.3 the picture stands at `posted/quote_card_facebook/`, so the pack stands there too: every path `figures/quote_card_facebook/` in its texts, tables and scripts was changed to `posted/quote_card_facebook/` (`PACK.tsv` names each file so changed), and `RUN.txt` is the trial at this place, in analysis release v1.4 with data release v1.2, run as written below.

The picture's `claims.tsv` and `elements.tsv` beside it are the tables published with release v1.3 (commit b9febda of this repository; made by the compiler's staging script, which is not in the repositories, from the card's own markup and the catalogue of version 2026-12-07c when the picture was first added) and stay as they were. This pack's own `build/claims.tsv` and `build/elements.tsv`, which `check_figure.py` reads, were made separately, by the builder of this pack, in the columns its check reads. How they differ:
- `build/claims.tsv` against `claims.tsv`: here 26 lines in the columns claim, value_or_quotation, activity_id, row, document, page, grade, test, fit, where; published 6 lines in the columns id, claim, value_or_quotation, activity_id, row, document, page, grade, test, fit, where, element, source.
- `build/elements.tsv` against `elements.tsv`: here 29 lines in the columns element, kind, text, source; published 29 lines in the columns element, kind, text, record_id; the `text` of 29 of the 29 lines is the same, line by line.

## What the card shows

One square image, `quote_card_facebook.png`, 3000 x 3000. Its strings rest on version **2026-12-07a** of the catalogue
(`versions/2026-12-07a/`; the drawing lane pinned that version's files, see `build/inputs/catalogue_hashes.tsv`), and every one is
checked against that version.

The headline quotes a USAID memo of 2022: "In Georgia, Facebook credited the USAID-supported International Society for Fair
Elections and Democracy for its removal of more than 500 pages, 100 Facebook accounts and 120 groups, and 56 Instagram accounts
that were spreading disinformation."

The quotation is on page 24 of `text/publication-003.txt` (row x1_27-056). The year is the memo's date, "February 22, 2022", on its
page 1.

Below the headline are four rows. Each gives the place, what the activity is and the catalogue's grade under the platforms test, then
the document's words with their title and page, and in red a few of those words:

| place | activity | grade | document, page | red words |
|---|---|---|---|---|
| Georgia | c1_01-a021 | Paid for | publication-003, p. 24 | more than 500 pages |
| Kyrgyz Republic | c1_03-a006 | Paid for | publication-003, p. 44 | hundreds of troll accounts |
| Libya | c1_01-a051 | Paid for | publication-018, p. 108 | 23 posts |
| No country named | c1_06-a012 | Done | publication-213, p. 1 | Trusted Flagger |

Every string is a line of `build/elements.tsv`, with its source; `build/claims.tsv` gives each value with its activity, row, document, page, grade,
test and fit (its columns: `claim`, `value_or_quotation`, `activity_id`, `row`, `document`, `page`, `grade`, `test`, `fit`, `where`).

## Inputs

| path | repository | sha256 |
|---|---|---|
| `posted/quote_card_facebook/build/inputs/card_spec.json` | this pack | `b640c652173824574fd096be46a13c3858661e18246204246897727afadd5bd0` |

The drawing reads only this file. It is the card's specification as the drawing lane's build made it (its item W1): every string,
each row's activity, row, document and page, and the type sizes.

`build/inputs/catalogue_hashes.tsv` is the drawing lane's list of the catalogue files it pinned. All five have the same bytes as
files of `versions/2026-12-07a/`.

The check reads the repositories. These files, with their sha256, are in `build/INPUTS.tsv`:
- `versions/2026-12-07a/catalogue_activities.tsv` (`b9125ab17c652fc9b0ecf2611cb8f648695f22fa66163b227ea7ed0cd3b5e385`);
- `versions/2026-12-07a/catalogue_rows.tsv` (`9f64a4b07f9ba7ed6b82fe1f1ec8d787fa22ff1c0e1ec10709d2ee517557c501`);
- `versions/2026-12-07a/CATALOGUE.md`, `figure_table.tsv` and `figure_table_plain_fit.tsv` (pinned);
- `activities/pairs_kept_apart_or_merged.tsv`;
- `text/publication-003.txt`, `text/publication-018.txt` and `text/publication-213.txt` of the data repository.

## The command

Set `ANALYSIS`, `DATA` and `OUT` (a folder that does not exist yet; nothing is ever overwritten), then run:

```sh
cd "$ANALYSIS"
python3 -I -B posted/quote_card_facebook/build/build.py --browser chrome --out "$OUT/figure"
sha256sum "$OUT"/figure/*
```

`build.py` first confirms that the specification's headline markup is the one `cardlib.py` makes from its headline. Then
`cardlib.py` lays the card out as HTML and the browser draws it in a 1500 x 1500 CSS-pixel window at device scale 2, clipped to the
square. Without `--spec`, it reads `build/inputs/card_spec.json`.

## Outputs and their expected sha256

| file | sha256 |
|---|---|
| `$OUT/figure/quote_card_facebook.png` | `ce9424318c06cff07567eddf92fb13b382d82488f17d3141e3c6fa96b36985fa` (= `quote_card_facebook.png`, the card as placed) |
| `$OUT/figure/quote_card_facebook.html` | `d2a54a9d8bc7d8ee56e8f34fe931bced48e930fa982b898aee62623fbfe7705b` |

## Software

As tested (Ubuntu 26.04.1, x86_64):
- Python 3.14.4, with playwright 1.62.0 (and its greenlet 3.5.5, pyee 13.0.1, typing_extensions 4.16.0) and Pillow 12.3.0.
- Google Chrome 158.0.8127.88, which Playwright starts with `--browser chrome`.
  The default `--browser chromium` (Playwright's own Chromium build) was not tested: that build was not installed on the machine.
- Fontconfig 2.17.1.

The page asks for `Inter, sans-serif`. A DevTools font report of the page as the pack's builder drew it (`build/font_report.json`, written by `build/font_report.py`:
Chrome's `CSS.getPlatformFontsForNode` on every element; the page it read has the sha256 given above for `$OUT/figure/quote_card_facebook.html`) found every glyph drawn in Inter (Regular, SemiBold, Bold, ExtraBold)
and none in another font; the report does not name the browser's version. The faces come from Debian's package fonts-inter 4.1+ds-1:

| file | sha256 |
|---|---|
| `Inter-Regular.otf` | `d4f2b9e148059a15f014cb0f0b8fea8cd11bfa447dd483bedf1b0adc0e2ba799` |
| `Inter-SemiBold.otf` | `0a4d30778fa2dc239368d90fd854b88b27e7ede737450da72686a90eca66f02c` |
| `Inter-Bold.otf` | `9fc6261e817d0b1b2bf1953d8799bb1c837d11aeebbf83ae352e7b4d6de6425d` |
| `Inter-ExtraBold.otf` | `db2643a54b9c2492e99cd70f73702906d1677aedde969f63bffd4cbc3789ad6d` |

Their licence, as that package's copyright file (`/usr/share/doc/fonts-inter/copyright`) states it: "License: OFL-1.1 and Apache-2.0"
(the texts of both, as that file gives them, stand in `figures/amounts/build/fonts/LICENSE-Inter.txt` of this repository). They are
not copied into this pack: install Inter so that fontconfig finds it under the name "Inter".

I did not test another browser version or other font files. If the bytes differ, compare the strings of `build/elements.tsv` with the
specification.

## What I saw when I ran it

`build.py` printed one line, `render ok: quote_card_facebook.png 3000 x 3000; no overflow; Inter; browser 158.0.8127.88; sha256
ce9424318c06...; written to ...`. The picture equalled the placed card byte for byte, and the HTML gave the sha256 above.

`RUN.txt` is the trial: copies of the two repositories with this pack in place, and the command run as written above from a shell
whose environment held no other paths.

## How to check every element

```sh
cd "$ANALYSIS"
python3 -I -B posted/quote_card_facebook/check_figure.py --data "$DATA"
python3 -I -B posted/quote_card_facebook/check_figure.py --data "$DATA" --control
```

The first command prints one line per element kind (9 kinds, 0 failures each). Its last line is `CHECK PASS 29 elements`.

It re-reads `build/elements.tsv`, `build/claims.tsv` and the specification, and checks each element against the two repositories only. Its
rules are those of the drawing lane's check:
- Each row's activity is a plain fit with that grade under the platforms test.
- The words stand on the cited page.
- The citation is the catalogue's title and page.
- The red words are inside the row's words.
- The place is the activity's country.
- Each number in the description is in the catalogue's label.
- The headline's quotation stands on its page, and its year is on the memo's first page.
- No two rows are a kept-apart pair.
- The foot carries the selection sentence.
- There is no curly mark and no person's name.
- The picture is 3000 x 3000.

The second command changes, in copies in memory, "23 posts" to "24 posts" in the Libya row and "Facebook credited" to "Facebook
praised" in the Georgia row. It must report both. Its last line is `CONTROL PASS: 2 of 2 changes reported`.

## What the card does not show

- The administration chose which files to post, so nothing here is a share of USAID's work or budget.
- Each row is one passage of one document. A row does not give the activity's other documents, or the rest of the page.
- The red words are the document's own, credited as the document credits them. No string on the card says that USAID itself
  removed anything (the check tests this).
- The card is drawn from version 2026-12-07a and carries nothing of a later reading of the catalogue.
