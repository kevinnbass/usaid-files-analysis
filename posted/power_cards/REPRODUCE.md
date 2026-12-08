# Reproducing the Samantha Power cards (`posted/power_cards/`)

Ten cards on one person's dealings: Samantha Power's, as USAID's Administrator, as 98 of the 459 files usaid.gov posted as the
"USAID Files" show them (build power-v10). They do not read the catalogue of activities in any version (not `CATALOGUE.md` or
`activities/` of this repository, not `versions/2026-12-07a/` or `versions/2026-12-07c/`): they rest on their own reading of the
pages that name her or her office, 365 checked rows forming 325 passages (`data/`). The one thing the build takes from the
catalogue's rows is a list of place and organisation words for its check that no other person is named (check N1; `rows.jsonl` of
the data repository).
What they do not show, in card 10's words: "The administration chose which files to post, so nothing here is a share of her work or
the agency’s." "A document prepared for her does not show she used it." "A meeting request does not show a meeting." "A plan does
not show that it happened."
The readers who wrote the rows, the auditors who checked them and the lanes that audited the cards were AI models; which model ran each is the author's record (`method/models.tsv` lists the models of the catalogue's waves, not these).
The author posted the ten cards on X on Dec 8, 2026 (1:26 AM US Central time; `POSTED.md` of this repository gives the post and the match of each picture X served); this pack publishes them as posted. Card 10 carries one
inexact sentence; the corrected card stands in `corrected/` (`corrected/README.md`).

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as
`posted/power_cards/`) and the data repository (DATA, release data-v1.2, whose `text/` holds the page texts).

## The pictures
Byte for byte the pictures of build power-v10 (`card-1.png` … `card-10.png`, `set-long.png`), under the names the author has them
(he posted the ten cards, not `power_cards_all_in_one.png`);
each is 1290 pixels wide (430 CSS pixels at scale 3).

| file | build's name | pixels | sha256 | the card |
|---|---|---|---|---|
| `power_card_01.png` | card-1.png | 1290 x 1884 | `a2de8159980bf03aab3984df5a2608c15515dcebf1126963de1418ea8523bd10` | 3 meetings with YouTube's two chief executives and Meta's Nick Clegg are reported as held in the files |
| `power_card_02.png` | card-2.png | 1290 x 2544 | `c9cf3259af46b0e3f5b7243baa399f7d36440eb6696165e2cd80fbd29ebfaf0f` | No readout for the Administrator's meeting with Meta's President of Global Affairs |
| `power_card_03.png` | card-3.png | 1290 x 2295 | `dbc7647075f617f3c0cd3df5d89399c155a0c94daa70db910932c90fd8936d70` | Before her call with Meta's Nick Clegg |
| `power_card_04.png` | card-4.png | 1290 x 2622 | `22e34a9121187afc5eab412bd4c430a870e3205283fd65abf8dfd9da10667733` | After she met YouTube's CEO: "trusted flagger" programs |
| `power_card_05.png` | card-5.png | 1290 x 2409 | `52ae6a177df36e9f755af132687ab2f7ddc3a162f8e33c3a14beccffb75097d4` | At Davos, YouTube's CEO Neal Mohan |
| `power_card_06.png` | card-6.png | 1290 x 1614 | `b7203b336f4aab3dc80bc42b37f96a064763dd202918c2cab243a514ccfbc112` | Facebook and threats to a Guatemalan judge |
| `power_card_07.png` | card-7.png | 1290 x 2190 | `9c2d14d76367c12de0870623c29f9c6261df71a8a3d5a6edb9bb0a7281ba7525` | "reputational communication campaigns" |
| `power_card_08.png` | card-8.png | 1290 x 2223 | `ae8a04f5d83dc2f957bb2525cd58425f403b98ce5793634afcd0d2c43e274f4c` | Before her confirmation: "draw on DHS expertise" |
| `power_card_09.png` | card-9.png | 1290 x 3099 | `f60c2e9851ef21cee29d46ce2206c5f20e9e12ad8b3a1d670c7b9a7e2265669a` | Ten of her dealings with platforms and outside bodies, chosen by the author |
| `power_card_10.png` | card-10.png | 1290 x 2433 | `1aeb556f47b81906195160cc5ee573ae0341715dbaf37bea4dfb979dcda48c22` | What was read, and what this does not show |
| `power_cards_all_in_one.png` | set-long.png | 1290 x 23637 | `3060dcdac94465577c303e77dec4a05607ec4533e68f67870cd1f99ef2bf0c86` | the ten cards one under the other |

(The last column abridges each card's headline; `elements.tsv` has every string whole.)

## What is in this pack
| path | what it is |
|---|---|
| the 11 pictures | above |
| `elements.tsv` | every string drawn on the cards (259): `element`, `kind`, `text`, `record_id` (the claims it rests on) |
| `claims.tsv` | one line per claim (278): `id`, `claim`, `value_or_quotation`, `activity_id` (empty: the cards read no catalogue), `row`, `document`, `page`, `grade` (empty), `test` (empty), `fit` (empty), `where` (the picture the element is on), `element`, `source` (the row and page, or the count's rule over `data/rows_checked.jsonl`, or the field of `data/story.tsv` or `data/person.json` the words come from) |
| `data/` | the rows, the rows left out, episodes and roles, settled dates, how rows form passages, the cards' specification and the person file; columns in `data/FIELDS.md` |
| `checks/` | the three audits of the cards (power-v8, power-v9, power-v10), the planted faults and scores, the dispositions, the finding of the pack's builder after the third audit (`cardcheck_findings.pack.tsv`), and `recount_checks.py`; `checks/README.md` |
| `corrected/` | card 10 and the long image with card 10's one inexact sentence corrected (build power-v12), the `story.tsv` they were drawn from, and `README.md` (the sentence as posted and as corrected, and why) |
| `build/` | the row maker and the card builder repackaged to run from these two repositories, the browser capture, `build/inputs/` (inputs in neither repository before this pack), `build/INPUTS.tsv` (every input with its sha256), `build/EXPECTED.sha256` (what the command below must write) |
| `check_figure.py` | checks every element of `elements.tsv` against its claims, the rows and the page texts |
| `RUN.txt`, `PACK.tsv` | the trial of this file's commands on copies of the two repositories; the list of the pack's files |

`elements.tsv` and `claims.tsv` were made from the build's own `elements.tsv` and `record.tsv`, the rows, `data/story.tsv` and
`data/person.json` by the project's `scripts/make_power_cards_pack.py`, which is not in this repository; `check_figure.py` checks
every line of them against the rows and the pages.

## Inputs
Every input, with its sha256, is a line of `build/INPUTS.tsv`. The row maker reads `build/inputs/person_rows_joined.frozen.jsonl`
(the two readings, joined), `build/inputs/RESULTS_rows.tsv` (the two audits of every joined row), `data/episodes.tsv`,
`data/date_settlements.tsv` and DATA's `documents.tsv`. The card builder reads the rows the row maker writes, `data/story.tsv` (the specification the posted build was made from),
`data/person.json`, `build/inputs/INVENTORY_pages.tsv` (the search of all pages for her name and office) and from DATA
`documents.tsv` (posted titles), `text/<doc_id>.txt` (the page texts, all 459) and `rows.jsonl` (check N1 only).

## Software
- Python 3 (tested: 3.14.4) with playwright 1.62.0 (with greenlet 3.5.5, pyee 13.0.1, typing_extensions 4.16.0), Pillow 12.3.0 and
  python-dateutil 2.9.0.post0 (with six 1.17.0). The row maker needs only Python and python-dateutil.
- A Chromium-family browser. By the author's record, build power-v10 was captured with Playwright's own Chromium (its `BUILD.md`, which is not in the repositories: "captured 10 cards with playwright-chromium"; for Playwright 1.62.0 that is Chromium 151.0.7922.34, the version `figures/amounts/RUN.txt` records for its trial under stack 3 of `AGENTS.md`, playwright 1.62.0). The command below uses Google Chrome 158.0.8127.88
  through Playwright's channel "chrome" (`--browser chrome`), which gave every picture byte for byte (`RUN.txt`).
- The cards are HTML; the capture loads each card, waits for its fonts, measures its height, and takes a screenshot of 430 CSS
  pixels at scale 3; `set-long.png` joins the ten with Pillow (36 pixels between cards).

## Fonts
The cards' HTML names six font files by their paths in the Debian and Ubuntu packages `fonts-inter` and `fonts-noto-core` (tested, by the author's record of the machine: 4.1+ds-1 and 20201225-2build1; `RUN.txt` names the packages, not their versions); install those packages so that the files stand at these paths. A DevTools font report
of the ten cards in Google Chrome 158.0.8127.88 (`build/font_report.txt`, written by `build/font_report.py` with `CSS.getPlatformFontsForNode`
on every element; the report does not record which build's cards it read) found every glyph drawn in the six faces the cards' HTML loads
from these six files (Inter Regular, Medium, SemiBold and Bold; Noto Serif Regular and Bold) and none in another font.

| font | file | sha256 | licence | may the file go into a repository |
|---|---|---|---|---|
| Inter Regular | `/usr/share/fonts/opentype/inter/Inter-Regular.otf` | `d4f2b9e148059a15f014cb0f0b8fea8cd11bfa447dd483bedf1b0adc0e2ba799` | OFL-1.1 and Apache-2.0 (the package's copyright file) | yes, with its copyright notice and licence; not done |
| Inter Medium | `/usr/share/fonts/opentype/inter/Inter-Medium.otf` | `6c222ed2c3660524dd0c14fb745e00fee65c5361ab28f60fba6730bf4e648763` | the same | the same |
| Inter SemiBold | `/usr/share/fonts/opentype/inter/Inter-SemiBold.otf` | `0a4d30778fa2dc239368d90fd854b88b27e7ede737450da72686a90eca66f02c` | the same | the same |
| Inter Bold | `/usr/share/fonts/opentype/inter/Inter-Bold.otf` | `9fc6261e817d0b1b2bf1953d8799bb1c837d11aeebbf83ae352e7b4d6de6425d` | the same | the same |
| Noto Serif Regular | `/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf` | `9d7583b7dc9e812afd32a14280c5cac3160012efe50c8d08938f4fea266ff67f` | OFL-1.1 | yes, with its copyright notice and licence; not done |
| Noto Serif Bold | `/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf` | `0af0ff2be8f84910fb21ec5fe1b6b7395e3073250502a334baf6ca2f860c88fe` | OFL-1.1 | the same |

The SIL Open Font License 1.1 lets the font files be copied and redistributed with software, provided each copy carries the
copyright notice and the licence, and not sold by themselves. This pack does not carry them: the packages give them.

## The command
Set ANALYSIS (this repository), DATA (the data repository) and OUT (a folder that does not exist yet), with a `python3` on PATH that
has the packages above. From any folder:

```sh
P="$ANALYSIS/posted/power_cards"
python3 -I -B "$P/build/make_person_rows_checked.py" --data "$DATA" --out-dir "$OUT/rows" --write
python3 -I -B "$P/build/build_person_cards.py" --build-id power-v10 --data "$DATA" --rows "$OUT/rows/rows_checked.jsonl" --out "$OUT/cards" --png --browser chrome
cd "$OUT"
sha256sum -c "$P/build/EXPECTED.sha256"
for i in 1 2 3 4 5 6 7 8 9 10; do cmp "cards/card-$i.png" "$P/power_card_$(printf %02d $i).png"; done
cmp cards/set-long.png "$P/power_cards_all_in_one.png"
```

The first line rebuilds the rows from the two readings and the two audits (`rows_checked.jsonl`, `rows_not_used.tsv`,
`passages_report.tsv`); the second draws the ten cards from those rows, runs every check of the builder and captures them; `sha256sum -c` then compares the 26 files written with `build/EXPECTED.sha256`, and `cmp` the pictures
with this pack's.
What to expect: the rows, the ten HTML cards and the builder's `elements.tsv` equal the files of build power-v10 byte for byte; its
`record.tsv` differs from power-v10's in three cells only (`how` of `10:src.files` and `10:src.pages_named`, which here name the files
of the two repositories, and `how` of `1:office`, which quotes `office.source` of `data/person.json`, reworded for publication after
power-v10 was built; no card prints it), and `build/EXPECTED.sha256` gives the repackaged one. The pictures equal this pack's on the software and
fonts above (`RUN.txt`). With another browser version or another build of the fonts the pixels may differ while the HTML, and so
every string, stays the same: compare the HTML first, then the pictures.

## The corrected card 10 (`corrected/`)
`corrected/power_card_10.png` and `corrected/power_cards_all_in_one.png` are card 10 and the long image of build power-v12, drawn by
the project's builder from `corrected/story.tsv`; cards 1 to 9 of power-v12 have the bytes of power-v10 (picture and HTML), and of
the 259 elements only `c10.read_line02` differs. `elements.tsv`, `claims.tsv` and `check_figure.py` are those of the posted cards.

## How to check every element
```sh
P="$ANALYSIS/posted/power_cards"
python3 -I -B "$P/check_figure.py" --data "$DATA"
python3 -I -B "$P/check_figure.py" --data "$DATA" --control
python3 -I -B "$P/checks/recount_checks.py"
python3 -I -B "$P/build/build_person_cards.py" --check "$OUT/cards" --data "$DATA"
```

`check_figure.py` (Python only) re-reads `elements.tsv` and `claims.tsv`: every quotation against its row and against the page text
of the data repository (file and page), every count against the rows by the rule its claim line gives (two routes: Python and
SQLite), every unit word beside a number, every date against its row and its page, every label, note, speaker, title and key
against the row and the builder's fixed words, and that no card says "held", "met" or "took place" of a dealing without rows of role
`held`. It prints one line per kind of element and ends `CHECK PASS 259 elements`. With `--control` it changes, in memory, one
number (card 1), one word of a quotation (card 3) and one label (card 9, so that it says a dinner took place) and must report each
by its own rule; it ends `CONTROL PASS: 3 of 3 changes reported`. `recount_checks.py` recounts the three audits from `checks/` and
ends `RECOUNT AGREES`. The builder's `--check` re-runs all its own checks on the cards just built and ends `CHECKS PASS`.
