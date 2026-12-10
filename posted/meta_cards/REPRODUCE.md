# Reproducing the Meta cards (ten cards and their long image)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as
`posted/meta_cards/`) and the data repository (DATA, release data-v1.2, whose `usaid_files.sqlite` holds the page texts and the rows).

## What the figure shows

Ten cards on USAID's dealings with Meta as the files show them, by date: the e-mails, chat and meeting notes of January 6, 2022 to
October 21, 2023 that the cards quote. Card 1 is a timeline of the dealings; cards 2 to 9 give the exchanges, each quotation with the date
its message prints and its file and page, the grade its row of the data repository gives, and a line on what the page does not show;
card 10 says what was read and what the cards do not show.

The cards read the data repository and no catalogue version: not `CATALOGUE.md` or `activities/` of this repository, not
`versions/2026-12-07a/` or `versions/2026-12-07c/`. They draw from the data repository's `usaid_files.sqlite` (the page texts, the
rows' grades and quotations, the posted titles and the number of files) and from this folder's own `data/` (the cards' specification,
the scenes, the quotations and the people they name).
The figure was posted on X on Dec 9, 2:40 PM US Central time (2026-12-09T20:40:05Z): https://x.com/kevinnbass/status/2130764442975469764.
What they do not show, in card 10's words: "The administration chose which files to post, so nothing here is a share of USAID's
dealings with Meta." "An offer, a plan or a question does not show the thing was done."

## The pictures

Byte for byte the pictures the build writes (`card-1.png` … `card-10.png`, `set-long.png`), under the names this pack gives them;
each is 1290 pixels wide (430 CSS pixels at scale 3); `meta_cards_all_in_one.png` is the ten one under the other, 36 pixels apart.

| file | build's name | pixels | sha256 | the card (kicker; headline abridged) |
|---|---|---|---|---|
| `meta_card_01.png` | card-1.png | 1290 x 3876 | `81ba72edf5e82571a71fa475387028745ac522972d130c9d5ffafe5cd30244cf` | Date by date, in the agency's own files; USAID and Meta, 2022 to 2023 |
| `meta_card_02.png` | card-2.png | 1290 x 3402 | `b59773446686ba5bcdd7893cc137f53146c316795f300db55d6bc4906791f262` | The e-mail of January 6, 2022; USAID offered Meta cooperation on "expanding content moderation" |
| `meta_card_03.png` | card-3.png | 1290 x 2034 | `c91d7819454fd2f0293a2a282d4951794313644b0bf78f600da4509cc7bec2ef` | The e-mail of February 18, 2022; Facebook had taken down USAID's own youth page |
| `meta_card_04.png` | card-4.png | 1290 x 1803 | `c9a31fe1e9497e988745f32fcb8c4ecb15f4e1cdea2c5866ad96ec419262e88d` | The e-mail of April 26, 2022; "an increasing number of conversations between USAID and Meta" |
| `meta_card_05.png` | card-5.png | 1290 x 3480 | `1bb43f44df10e1efa6a4b476e818838e4d905357ee2ef4fb22a2dfb674994a2f` | USAID's Latin America bureau and Meta, 2022 |
| `meta_card_06.png` | card-6.png | 1290 x 4518 | `b788ca3899b37ea797beaca9b3dbe2fca9e26167f11d2cc2ef804809c833480b` | June to October 2022; a follow-on e-mail, "a list of priority elections" |
| `meta_card_07.png` | card-7.png | 1290 x 1719 | `56c951c4eab5346d7cdc6cbe67dd0c3f0c54be527ef87cf5192ecd77757e1eed` | The e-mail of October 28, 2022; "the trusted list from our Moldova mission" |
| `meta_card_08.png` | card-8.png | 1290 x 2016 | `115272518f454365d771713b0177c58f8e338eb6ff7c041f410e93883376b1ae` | The e-mail of December 17, 2022; questions put forward for a call with Meta |
| `meta_card_09.png` | card-9.png | 1290 x 2316 | `a53e9a39ca6f866bd96af06106297555f953f6729982223a7c0f20d3957d9e25` | The e-mail of October 21, 2023; "GC approval" for a meeting with Meta |
| `meta_card_10.png` | card-10.png | 1290 x 4149 | `2c5761aa8c9076900d4107eea4c1d26aec98b54b87d34c72b37d01b386640c32` | The last card; What was read, and what this does not show |
| `meta_cards_all_in_one.png` | set-long.png | 1290 x 29637 | `4f386ea6bcb2e3cd675f4afa80bab3a0898e04363a0845d4d3730ad49fd2d6c7` | the ten cards one under the other |

(The last column abridges each card's kicker and headline; `elements.tsv` has every string whole.)

## What is in this pack

| path | what it is |
|---|---|
| the 11 pictures | above |
| `elements.tsv` | every string drawn on the cards (244): `element`, `card`, `kind`, `text`, `claims` (the claims it rests on) |
| `claims.tsv` | one line per claim (173): `id`, `kind`, `value`, `row`, `document`, `page`, `page_source`, `header_line`, `nature`, `split`, `basis`; the kinds are listed in `data/FIELDS.md` |
| `data/` | the cards' specification (`story.tsv`), the scenes (`scenes.tsv`), every quotation (`quotes.tsv`), the masthead, fixed lines and the lists the check uses (`company.json`), the people the cards draw (`NAMES_HELD.tsv`); columns in `data/FIELDS.md` |
| `build/` | the card builder (`build_company_cards.py`), its CSS and fonts (`power_style.py`, copied from `posted/power_cards/build/build_person_cards.py`), the browser capture (`capture_company_cards.py`, the Power cards' `capture_person_cards.py` unchanged), `build/INPUTS.tsv` (every input with its sha256), `build/EXPECTED.sha256` (the 23 files the command below must write) |
| `check_figure.py` | checks every element of `elements.tsv` against its claims, the rows and the page texts (Python only) |
| `RUN.txt`, `PACK.tsv` | the trial of this file's commands on copies of the two repositories; the list of the pack's files |

`elements.tsv` and `claims.tsv` are the builder's own, byte for byte: the command below writes them again (`$OUT/cards/elements.tsv`,
`$OUT/cards/claims.tsv`) and `build/EXPECTED.sha256` gives their sha256.

## Inputs

Every input, with its sha256, is a line of `build/INPUTS.tsv`:

| input | sha256 |
|---|---|
| `data/story.tsv` (this pack) | `53b3a750f6658c5582eaa1a4094d866f5f99e7170370c5d2cb7d580a7c6d35c9` |
| `data/scenes.tsv` (this pack) | `018e6e8ac857b2b89588c395593d9bce786b7b2796d12e7fd312eecd565f19c0` |
| `data/quotes.tsv` (this pack) | `27da2c7ce85903432ede3f6256e995e292a05a2258eebfa51f0479e04306c74a` |
| `data/company.json` (this pack) | `fd561dfc556094951415f58699cfad4e85a05a1262be8c78665aadaeff802c85` |
| `data/NAMES_HELD.tsv` (this pack) | `7b52bcc1d1a5d250066cc5e5498ddc106cfed9519efc780f656b6346c0283c03` |
| `build/build_company_cards.py` (this pack) | `b754f023363cb8b0608f227a490b536f509db21f68f3b30c5871763c80dd9d0e` |
| `build/power_style.py` (this pack) | `5f22510a624210c0854bbe660d4113d4e8618fa879918650c77d32647cd263b8` |
| `build/capture_company_cards.py` (this pack) | `1f5515dcc8b0e8c488dbb275dc9a845c146194cdc067419e70b30bb575dca203` |
| DATA's `usaid_files.sqlite` (release data-v1.2), opened read-only: tables `pages`, `rows`, `documents` | `4d2ed40a8c3f149838761dcf08932ca8871b07ef1a2aff4637ca52f14281c36d` |

`check_figure.py` reads the same: `elements.tsv`, `claims.tsv` and `data/` of this folder, and DATA's `usaid_files.sqlite`.

## Software

- Python 3 (tested: 3.14.4) with playwright 1.62.0 (with greenlet 3.5.5, pyee 13.0.1, typing_extensions 4.16.0) and Pillow 12.3.0.
  `check_figure.py` needs Python alone.
- Google Chrome 158.0.8127.88, which Playwright starts through its channel "chrome" (`--browser chrome`).
- HOME must be a writable folder (Chrome writes its settings there). Where TMPDIR is not set the builder makes a new temporary folder
  for the browser.
- The cards are HTML; the capture loads each card, waits for its fonts, measures its height, and takes a screenshot of 430 CSS
  pixels at scale 3; `set-long.png` joins the ten with Pillow (36 pixels between cards).

## Fonts

The cards' HTML names six font files by their paths in the Debian and Ubuntu packages `fonts-inter` and `fonts-noto-core` (tested:
4.1+ds-1 and 20201225-2build1); install those packages so that the files stand at these paths. These are the files and paths of the
Power cards (`posted/power_cards/REPRODUCE.md`, "Fonts"), the sha256 measured again on the machine of the trial.

| font | file | sha256 | licence | may the file go into a repository |
|---|---|---|---|---|
| Inter Regular | `/usr/share/fonts/opentype/inter/Inter-Regular.otf` | `d4f2b9e148059a15f014cb0f0b8fea8cd11bfa447dd483bedf1b0adc0e2ba799` | OFL-1.1 and Apache-2.0 (the package's copyright file) | yes, with its copyright notice and licence; not done |
| Inter Medium | `/usr/share/fonts/opentype/inter/Inter-Medium.otf` | `6c222ed2c3660524dd0c14fb745e00fee65c5361ab28f60fba6730bf4e648763` | the same | the same |
| Inter SemiBold | `/usr/share/fonts/opentype/inter/Inter-SemiBold.otf` | `0a4d30778fa2dc239368d90fd854b88b27e7ede737450da72686a90eca66f02c` | the same | the same |
| Inter Bold | `/usr/share/fonts/opentype/inter/Inter-Bold.otf` | `9fc6261e817d0b1b2bf1953d8799bb1c837d11aeebbf83ae352e7b4d6de6425d` | the same | the same |
| Noto Serif Regular | `/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf` | `9d7583b7dc9e812afd32a14280c5cac3160012efe50c8d08938f4fea266ff67f` | OFL-1.1 | yes, with its copyright notice and licence; not done |
| Noto Serif Bold | `/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf` | `0af0ff2be8f84910fb21ec5fe1b6b7395e3073250502a334baf6ca2f860c88fe` | OFL-1.1 | the same |

A DevTools font report of the ten cards as the trial rebuilt them (`posted/power_cards/build/font_report.py`, which reads
`CSS.getPlatformFontsForNode` for every element, run by the pack's builder in Google Chrome 158.0.8127.88; its output is not in this
pack) found every glyph drawn in the six faces the cards' HTML loads from these six files (Inter Regular, Medium, SemiBold and Bold;
Noto Serif Regular and Bold) and none in another font.

## The command

Set ANALYSIS (this repository), DATA (the data repository) and OUT (a folder that does not exist yet), with a `python3` on PATH that
has the packages above:

```sh
cd "$ANALYSIS"
python3 -I -B posted/meta_cards/build/build_company_cards.py --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/meta_cards/build/EXPECTED.sha256")
for i in 1 2 3 4 5 6 7 8 9 10; do cp "$OUT/cards/card-$i.png" "$OUT/meta_card_$(printf %02d "$i").png"; done
cp "$OUT/cards/set-long.png" "$OUT/meta_cards_all_in_one.png"
for i in 1 2 3 4 5 6 7 8 9 10; do cmp "$OUT/cards/card-$i.png" "posted/meta_cards/meta_card_$(printf %02d "$i").png"; done
cmp "$OUT/cards/set-long.png" posted/meta_cards/meta_cards_all_in_one.png
```

The builder writes into `$OUT/cards/` the ten HTML cards, `elements.tsv`, `claims.tsv`, `BUILD.txt`, the ten pictures and
`set-long.png`; `sha256sum -c` compares the 23 files `build/EXPECTED.sha256` lists (every file it writes but `BUILD.txt`, which
names the browser); the two `cp` lines give the pictures this pack's names in `$OUT/`, and `cmp` compares them with this pack's.
Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `630d63f84f573cf973708dd77e92ed78896b89a70527c7a7a10d43ba058ac716` |
| `$OUT/cards/card-2.html` | `f51a447c768cac0924cabff1d799fb242c2f067377d1f082dea5a4f70bb062f3` |
| `$OUT/cards/card-3.html` | `bd7414f23d0d017c56d3f8392fa85bf163515313e02e890acda08e68e6f3cabd` |
| `$OUT/cards/card-4.html` | `1d0ad0e50220f5aa190d506eccf8bc7f2be8e913d9f495d205eb3ffc98dfeb27` |
| `$OUT/cards/card-5.html` | `3c61ec7425da2d889eb4cc1a1c135c56c0e6aa81c011fb2dfbab4b26fd30b7ad` |
| `$OUT/cards/card-6.html` | `53c2fd86cb3dac22e86a641aa6fa934b524c6b30440bc7a7077ec7a1ed7cb26d` |
| `$OUT/cards/card-7.html` | `59abb29952b0f2ceea8b3ceac33df41e13f5c1b15dfa41bb85499b1d55784143` |
| `$OUT/cards/card-8.html` | `a2df6f746ff83f4a407ea90ec6db9fd367ec56ad55223fbe0c2fb35d33d8dd1b` |
| `$OUT/cards/card-9.html` | `5c0b272b14b1c57f90f786bd6d4afd0e110f1c7a8751bcf9459b4b10fb16482a` |
| `$OUT/cards/card-10.html` | `44d7138406f5f068255582d6b2f7f44f7157c7aab271e726196521bfbbdabb58` |
| `$OUT/cards/elements.tsv` | `e0dee9b4f026944fe8d00c014c5aebd9faa2f7e14d2e62d60210b3fcd4016231` |
| `$OUT/cards/claims.tsv` | `fe87977ff53182e4acf32b99d444ec8842f0d99b1348faa692657618a82121f2` |
| `$OUT/cards/card-1.png` | `81ba72edf5e82571a71fa475387028745ac522972d130c9d5ffafe5cd30244cf` |
| `$OUT/cards/card-2.png` | `b59773446686ba5bcdd7893cc137f53146c316795f300db55d6bc4906791f262` |
| `$OUT/cards/card-3.png` | `c91d7819454fd2f0293a2a282d4951794313644b0bf78f600da4509cc7bec2ef` |
| `$OUT/cards/card-4.png` | `c9a31fe1e9497e988745f32fcb8c4ecb15f4e1cdea2c5866ad96ec419262e88d` |
| `$OUT/cards/card-5.png` | `1bb43f44df10e1efa6a4b476e818838e4d905357ee2ef4fb22a2dfb674994a2f` |
| `$OUT/cards/card-6.png` | `b788ca3899b37ea797beaca9b3dbe2fca9e26167f11d2cc2ef804809c833480b` |
| `$OUT/cards/card-7.png` | `56c951c4eab5346d7cdc6cbe67dd0c3f0c54be527ef87cf5192ecd77757e1eed` |
| `$OUT/cards/card-8.png` | `115272518f454365d771713b0177c58f8e338eb6ff7c041f410e93883376b1ae` |
| `$OUT/cards/card-9.png` | `a53e9a39ca6f866bd96af06106297555f953f6729982223a7c0f20d3957d9e25` |
| `$OUT/cards/card-10.png` | `2c5761aa8c9076900d4107eea4c1d26aec98b54b87d34c72b37d01b386640c32` |
| `$OUT/cards/set-long.png` | `4f386ea6bcb2e3cd675f4afa80bab3a0898e04363a0845d4d3730ad49fd2d6c7` |

With another browser version or another build of the fonts the pixels may differ while the HTML, and so every string, stays the
same: compare the HTML first, then the pictures.

## How to check every element

```sh
cd "$ANALYSIS"
python3 -I -B posted/meta_cards/check_figure.py --data "$DATA"
python3 -I -B posted/meta_cards/check_figure.py --data "$DATA" --control
```

The first prints one line per rule (V, Q1 to Q3, D1, D2, G, T, R, N1, N3, N2, P1, P2, P3, C; the rules are written at the head of
`check_figure.py`) and ends `CHECK PASS 244 elements`. The second plants 24 faults in memory, one at a time, and must report each by
its rule: an altered quotation on a card and in its claim, an offer worded as done, a name not in `company.json`, a name switched off
in the names table while the cards draw it, a name altered by one letter so that no page prints it, a name left out where its
person's role is drawn, a word added to a drawn role, a changed date, a changed grade, a scene with a split fit worded as acting on
content, a title's page misnamed, a scene wrongly marked a reply dated by the e-mail it answers, a pronoun for two people the files
print none for, a word added to the one quotation whose word limit is lifted and to its words within the row, a page misnamed in
running text, a page misnamed after "the same file", a pronoun basis moved off its page, a pronoun put into the names table for a
person without a basis, the pronoun "him" and "his name" put in place of "the name" on card 10's source line, and the line naming
the page of a title drawn off its scene's pages removed. It ends `CONTROL PASS: 24 of 24 changes reported`.

## The names

`data/NAMES_HELD.tsv` is the one table of the people the cards draw. Every person a page names has `print_name` `yes` and is drawn by
name and role, each as a page prints it (the form in `name_role_form`); the pages that print the name are in `name_at`, and rule N3
finds the name again on each of them. Meta's head of security policy is drawn by role only: no page prints a name. Setting a
`print_name` to `no` draws that person by role alone on every card; rule N1 then refuses the name anywhere.

## The pronoun rule

A he, him, his, she or her for a person the cards draw stands only where a page of the posted files prints a pronoun for that person:
`data/NAMES_HELD.tsv` columns `pronoun`, `pronoun_at` and `pronoun_printed_as` (rule P3 finds each basis on its page). For the
people with `pronoun` `none` no card prints one; no form is left out of the test (card 10's line naming the page that prints the White
House staff member's name and title says "prints the name").

## What the trial showed

`RUN.txt` is the record of the trial of this page's two blocks, run exactly as written, on copies of release analysis-v1.12 (with this
folder placed at `posted/meta_cards/`) and of release data-v1.2, both made read-only, from a shell whose environment held only PATH,
HOME, ANALYSIS, DATA and OUT, with Python 3.14.4 holding only playwright 1.62.0, greenlet 3.5.5, pyee 13.0.1, typing_extensions
4.16.0 and Pillow 12.3.0, and Google Chrome 158.0.8127.88:
- the builder printed `cards 10; elements 244; claims 173` and `counts all_files=459 pages=16 files=12 scans=3 scenes=14`, and
  captured the ten cards at the pixel sizes of the table above;
- `sha256sum -c` printed `OK` for each of the 23 files of `build/EXPECTED.sha256`, and every one of the 11 pictures came out byte for
  byte this pack's; nothing in the copies of the two repositories was written or changed;
- `check_figure.py` printed `ok` for every rule and ended `CHECK PASS 244 elements`; `--control` reported each of its 24 planted
  faults and ended `CONTROL PASS: 24 of 24 changes reported`;
- each command line of the two blocks run again alone from the root of the analysis copy (the lines that begin with `cd`, `cp` or a
  parenthesis are not run alone) exited 0.
