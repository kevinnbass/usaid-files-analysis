# Reproducing the GDI cards (10 cards and their long image)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as
`posted/gdi_cards/`) and the data repository (DATA, release data-v1.2, whose `usaid_files.sqlite` holds the page texts).

## What the figure shows

10 cards on USAID's dealings with the Global Disinformation Index (GDI) as the posted files show them, by date: e-mails of November
and December 2021, the talk of January 5, 2022 (the date in the video's posted title; three cards of what was said there), GDI's deck
of January 2022, e-mails of June and July 2022, and GDI's concept note of August 2022. Card 1 is a timeline; cards 2 to 9 give the
scenes, each quotation with its file, page and the date its page prints; card 10 says what was read and what these passages do not
show.

Every quotation is drawn from one of the 40 passages in `data/passages.tsv`. 38 of them are checked passages of a reading of the
posted files for GDI and its people: two readers each wrote the passage and two auditors passed it on every field; for 24 the two
readers' fields were the same, and for 14 a field differed (who speaks and with what title, the form of the date, or a sentence
on the document's setting) and the difference was ruled on against the page. The other 2 are rows of the data release (below).
Those read on a page image were read on the image by two more
readers, and the slide passages are drawn as the pieces their `drawn_as` column gives (a heading and its text, or the items of a bar,
are separate pieces, never one sentence). The 11 passages of the video are a machine transcript, checked by a
second machine transcription; a quotation of them stands, part by part, inside the runs both machine readings give
(`runs_both_readings`), and each card of the talk says so in its machine-transcript line. 2 quotations stand in
rows of the data release itself (DATA table `rows`: x1_12-020 and x1_12-021); a card that quotes a graded row prints its grade as
"In the record: <grade>", and the row ids stand in `claims.tsv`, never on a card. The cards draw no other words of the files.
What they do not show, in card 10's words: "In the checked passages there is none in which USAID pays GDI or accepts the concept
note." What a speaker said at the talk is not an act of USAID. The deck and the concept note are GDI's words; "Defund", "Downrank" and
"Deplatform" are proposals in GDI's note.

## The pictures

Byte for byte the pictures the build writes (`card-1.png` … `card-10.png`, `set-long.png`), under the names this pack gives them;
each is 1290 pixels wide (430 CSS pixels at scale 3); `gdi_cards_all_in_one.png` is the 10 one under the other, 36 pixels apart.

| file | build's name | pixels | sha256 | the card's kicker |
|---|---|---|---|---|
| `gdi_card_01.png` | card-1.png | 1290 x 3612 | `f5e0fcd0f81b1c2c0f797fea90fd8f7e816189e82f55f45e75cd75521c9d7696` | Date by date, in the agency's own files |
| `gdi_card_02.png` | card-2.png | 1290 x 5196 | `dd3354f0794c3006e9f5902d597665142fdede58e4baf19163e85dbc2c1f39f6` | The e-mails of November and December 2021 |
| `gdi_card_03.png` | card-3.png | 1290 x 3462 | `dbeea40bb838e998a2e084d7d9d2c4429071a4380ca8bffb0b4f3323687d9c34` | The talk: January 5, 2022, as the posted title gives it |
| `gdi_card_04.png` | card-4.png | 1290 x 4536 | `09192f43b9256a274da013dcaa0c6d83dd03d4909c576af8928391095136a213` | The talk: January 5, 2022, as the posted title gives it |
| `gdi_card_05.png` | card-5.png | 1290 x 4389 | `96147e8706bd876879b8b9d081ab08aafd58d1cda0a734a8ee9fdef1bbc1dadc` | The talk: January 5, 2022, as the posted title gives it |
| `gdi_card_06.png` | card-6.png | 1290 x 4815 | `da4ac9cb0d91d85b6f8477d7aa7e96f082e0101c254ff77b47014b084fdfe19b` | GDI's deck, January 2022 |
| `gdi_card_07.png` | card-7.png | 1290 x 4620 | `288b3b10abfb823ce0e6b8bb427020dfaa2ea039080a0ad00acd262820efc426` | GDI's deck, January 2022 |
| `gdi_card_08.png` | card-8.png | 1290 x 4953 | `7d9fd4a77c992a4f94d4c118b2bf1f9bf496760d100e778e2f5b950f9301f49b` | The e-mails of June 10 to July 14, 2022 |
| `gdi_card_09.png` | card-9.png | 1290 x 4464 | `5b0c23558554e592093729e5e5cf741c89ce92f8ee49649b4532276292510e64` | GDI's concept note, August 2022 |
| `gdi_card_10.png` | card-10.png | 1290 x 3294 | `ad2e3baca6eb19c00567e11b422c83c55831a9f6b3e588dbd96505f896f7f89b` | The last card |
| `gdi_cards_all_in_one.png` | set-long.png | 1290 x 43665 | `3380e45a0693fbe97dcf987b417b621d1871986e9f8170b85bc24d5706ee1c71` | the 10 cards one under the other |

## What is in this pack

| path | what it is |
|---|---|
| the 11 pictures | above |
| `elements.tsv` | every string drawn on the cards (315): `element`, `card`, `kind`, `text`, `claims` (the claims it rests on) |
| `claims.tsv` | one line per claim (187): `id`, `kind`, `value`, `passage`, `document`, `page`, `where`, `printed_as`, `basis`; kinds: quote (Q), date (D), title (T), name (N, O), role (R), the redacted writer (X), scene (S), count (C), fixed line (F) |
| `data/` | `passages.tsv` (the checked passages drawn: uid, file, posted title, page, where the words stand, the words, the pieces as read on the image, kind, the date as printed and where), `quotes.tsv` (every quotation and its passage), `dates.tsv` (every date drawn, as printed and where), `scenes.tsv` (the scenes: passages, file, pages, whose act, nature), `story.tsv` (the cards' specification), `company.json` (the names a card may print, each with the page that prints it and the role or address drawn; the lists the check uses) |
| `build/` | the card builder (`build_gdi_cards.py`), its CSS and fonts (`power_style.py`, the Power and Meta cards' file unchanged), the browser capture (`capture_gdi_cards.py`, the Meta cards' capture unchanged), `build/INPUTS.tsv` (every input with its sha256), `build/EXPECTED.sha256` (the 23 files the command below must write) |
| `check_figure.py` | checks every element of `elements.tsv` against its claims, the passages and the page texts (Python only) |
| `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt` | the trial of this file's commands on a copy of this pack alone and on the data repository; the list of the pack's files; their sha256 |

`elements.tsv` and `claims.tsv` are the builder's own, byte for byte: the command below writes them again (`$OUT/cards/elements.tsv`,
`$OUT/cards/claims.tsv`) and `build/EXPECTED.sha256` gives their sha256.

## Inputs

| input | sha256 |
|---|---|
| `data/story.tsv` (this pack) | `0cb2abe55e1c527a38d2677bb9b57e5d8d47d099a300c87ff85ec3bebbc65e75` |
| `data/passages.tsv` (this pack) | `19138bb1cfb99ececbebe027df5eae2ccc23e35e1a348d951bee5ed5f3b654a1` |
| `data/quotes.tsv` (this pack) | `fb85799d5049768566310c8149a55d595b02a2adcba7c032ac6633be31bde602` |
| `data/dates.tsv` (this pack) | `9b5b58112ed0f8d8bff03ad9a8fe2dc2fb9757654ec2e43691aeddfa18816b4a` |
| `data/scenes.tsv` (this pack) | `58c368abfae5d6a4ad18692f16ab471803c0f6917613b4e492ed2b941f30ed6f` |
| `data/company.json` (this pack) | `3861923bc6c4df2d25e8120bb91780bc97f8953215c9259f873914bf92abb35a` |
| `build/build_gdi_cards.py` (this pack) | `4fd9eed484e211a5e22f40eb7ffe695867b87fefded681a1b5e7c7ecf6b3a88e` |
| `build/power_style.py` (this pack) | `5f22510a624210c0854bbe660d4113d4e8618fa879918650c77d32647cd263b8` |
| `build/capture_gdi_cards.py` (this pack) | `1f5515dcc8b0e8c488dbb275dc9a845c146194cdc067419e70b30bb575dca203` |
| DATA's `usaid_files.sqlite` (release data-v1.2), opened read-only: tables `pages` and `documents` | `4d2ed40a8c3f149838761dcf08932ca8871b07ef1a2aff4637ca52f14281c36d` |

## Software

- Python 3 (tested: 3.14.4) with playwright 1.62.0 and Pillow 12.3.0. `check_figure.py` needs Python alone.
- Google Chrome 158.0.8127.88, which Playwright starts through its channel "chrome" (`--browser chrome`).
- HOME must be a writable folder (Chrome writes its settings there). Where TMPDIR is not set the builder makes a new temporary folder.
- The fonts of the Power and Meta cards, at the paths of the Debian and Ubuntu packages `fonts-inter` and `fonts-noto-core`
  (`/usr/share/fonts/opentype/inter/Inter-{Regular,Medium,SemiBold,Bold}.otf`, `/usr/share/fonts/truetype/noto/NotoSerif-{Regular,Bold}.ttf`).

## The command

Set ANALYSIS (this repository), DATA (the data repository) and OUT (a folder that does not exist yet), with a `python3` on PATH that
has the packages above:

```sh
python3 -I -B "$ANALYSIS/posted/gdi_cards/build/build_gdi_cards.py" --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/gdi_cards/build/EXPECTED.sha256")
for i in 1 2 3 4 5 6 7 8 9 10; do cp "$OUT/cards/card-$i.png" "$OUT/gdi_card_$(printf %02d "$i").png"; done
cp "$OUT/cards/set-long.png" "$OUT/gdi_cards_all_in_one.png"
for i in 1 2 3 4 5 6 7 8 9 10; do cmp "$OUT/cards/card-$i.png" "$ANALYSIS/posted/gdi_cards/gdi_card_$(printf %02d "$i").png"; done
cmp "$OUT/cards/set-long.png" "$ANALYSIS/posted/gdi_cards/gdi_cards_all_in_one.png"
```

The two `cp` lines give, at the top of `$OUT`, every picture under the name this pack gives it (`gdi_card_01.png` …
`gdi_card_10.png`, `gdi_cards_all_in_one.png`), byte for byte the build's own; the `cmp` lines compare the build's own output
files under `$OUT/cards/`, not those copies.

The builder writes into `$OUT/cards/` the 10 HTML cards, `elements.tsv`, `claims.tsv`, `BUILD.txt`, the 10 pictures and
`set-long.png`; `sha256sum -c` compares the 23 files `build/EXPECTED.sha256` lists (every file it writes but `BUILD.txt`,
which names the browser); `cmp` compares each picture the build wrote with this pack's picture of the same card. Each line stands
alone (it names its folders by ANALYSIS, DATA and OUT). Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `281c53e0f3d2f2d5af959e0619ab97c045ac583b0fa4019ec5ee1e8f06748915` |
| `$OUT/cards/card-2.html` | `9337401c7a94244ae252410c843ee9301453544f97a2b293ced3282b800b4b4f` |
| `$OUT/cards/card-3.html` | `86604ac5dc23bf74b18d53a9e65fd8856b51b52b10255f919d13da32eaf2cfb1` |
| `$OUT/cards/card-4.html` | `767cede0be2b2edfa2b171d5a357e71ab93b7e6da38055905ac4d687fa269b87` |
| `$OUT/cards/card-5.html` | `be2c0b3703c6f4e09c5cbed3e3904f8ec428ff23e6d3e14ac885b96d9cfd772a` |
| `$OUT/cards/card-6.html` | `0ef8b9de6b12aae2f917801e69069dffac18ab853281b518b90c176e3e39b2fd` |
| `$OUT/cards/card-7.html` | `e3f015f086ca5aa0f09a3dc17236f93d29a9adee963829f802c3e5f809a9dcc5` |
| `$OUT/cards/card-8.html` | `571def631a5e54ac390256abe4486d3973555e47ed45f08eeafa56f2efc93ff0` |
| `$OUT/cards/card-9.html` | `490ca6a101b55fc6d58a6de2ce4bcce877ec24fa84c81ddb8266286853d2eaad` |
| `$OUT/cards/card-10.html` | `57dcc366e8d7de23822b6b6648e8895a5a9ed9bef111c3fd49eeb03b79072b01` |
| `$OUT/cards/elements.tsv` | `4fc9b54347bdcb6874d8f745d04dd0cd152c9f43a040e714cfc736aa68bd22fd` |
| `$OUT/cards/claims.tsv` | `bc94a93f110a9641d4972cdc1d75661084d867eea8b0acbadc6efd3a8d040850` |
| `$OUT/cards/card-1.png` | `f5e0fcd0f81b1c2c0f797fea90fd8f7e816189e82f55f45e75cd75521c9d7696` |
| `$OUT/cards/card-2.png` | `dd3354f0794c3006e9f5902d597665142fdede58e4baf19163e85dbc2c1f39f6` |
| `$OUT/cards/card-3.png` | `dbeea40bb838e998a2e084d7d9d2c4429071a4380ca8bffb0b4f3323687d9c34` |
| `$OUT/cards/card-4.png` | `09192f43b9256a274da013dcaa0c6d83dd03d4909c576af8928391095136a213` |
| `$OUT/cards/card-5.png` | `96147e8706bd876879b8b9d081ab08aafd58d1cda0a734a8ee9fdef1bbc1dadc` |
| `$OUT/cards/card-6.png` | `da4ac9cb0d91d85b6f8477d7aa7e96f082e0101c254ff77b47014b084fdfe19b` |
| `$OUT/cards/card-7.png` | `288b3b10abfb823ce0e6b8bb427020dfaa2ea039080a0ad00acd262820efc426` |
| `$OUT/cards/card-8.png` | `7d9fd4a77c992a4f94d4c118b2bf1f9bf496760d100e778e2f5b950f9301f49b` |
| `$OUT/cards/card-9.png` | `5b0c23558554e592093729e5e5cf741c89ce92f8ee49649b4532276292510e64` |
| `$OUT/cards/card-10.png` | `ad2e3baca6eb19c00567e11b422c83c55831a9f6b3e588dbd96505f896f7f89b` |
| `$OUT/cards/set-long.png` | `3380e45a0693fbe97dcf987b417b621d1871986e9f8170b85bc24d5706ee1c71` |

With another browser version or another build of the fonts the pixels may differ while the HTML, and so every string, stays the
same: compare the HTML first, then the pictures.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/gdi_cards/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/gdi_cards/check_figure.py" --data "$DATA" --control
```

The first prints one line per rule (V, Q1 to Q4, D1, T, N1 to N3, R, P, X, C, the four kinds of line this set prints: M the
machine-transcript line, W the whose-words line, G the grade line, G0 the no-grade line; and WT, the passages that wait for their
reading on the page image; the rules are written at the head of `check_figure.py`) and ends `CHECK PASS 315 elements`. The
second plants 36 faults in memory, one at a time, and must report each by its rule, in this order: Q1 a quotation altered on the card and in its claim; Q1 a quotation without a claim added to a headline; Q2 a quotation lengthened past the word limit; Q3 two slide pieces run together as one quotation; Q4 a quotation pointed at a passage not checked; D1 a date changed by one day; D1 the talk dated off its posted title; T a posted title shortened; N1 a name altered by one letter; N1 a name's page misnamed; N2 a name the pages do not give these cards; N3 the office drawn without the redaction; R a role drawn that no checked passage gives; R a printed title altered; P a pronoun for a person; X a payment stated as done; X a proposal worded as carried out; C a count on the last card changed; V an element without a claim; M a transcript quotation run across two runs of the machine readings; M a card of the talk without its machine-transcript line; M a mark of the transcript inside a quotation; W a voice the transcript does not name, given a name; W GDI's sentence called USAID's words; W a question of the talk without its whose-words line; G a grade changed from the data release; G a quotation cleared by a row without its grade line; G0 a no-grade line over a passage the data release grades; G0 words of the talk without a grade or no-grade line; G a row id of the data release drawn on a card; Q2 a whole sentence cut short and kept past the word limit; WT G-0033, one of the four e-mails of USAID's reply, drawn where the set does not allow it; WT G-0035, one of the four e-mails of USAID's reply, drawn where the set does not allow it; WT G-0048, one of the four e-mails of USAID's reply, drawn where the set does not allow it; WT G-0050, one of the four e-mails of USAID's reply, drawn where the set does not allow it; WT G-0017, a passage that waits and is not one of the four, drawn even when listed as allowed. It ends
`CONTROL PASS: 36 of 36 changes reported`.

## Names, roles and pronouns

`data/company.json` `people` is the one list of the people the cards name, each as a page prints the name, with the pages that print
it. A title is drawn only where a page prints it: Johnny Walsh ("Deputy Assistant Administrator for Democracy, Human Rights, and
Governance", the signature on p. 1 of "Great Talking to You (GDI)"), Clare Melford ("Co-founder & CEO, The Global Disinformation
Index", p. 2 of "Introduction at USAID on Democracy"),
Daniel Stolkowski ("USAID Office of Security", the signature on p. 1 of "My Work Email Address") and, for the talk, Dr. Daniel Rogers
("co-founder and executive director at the Global Disinformation Index", as the host gives it, machine transcript p. 1). For the
others the cards give what the page shows: the address a message is written from (a usaid.gov or disinformationindex.org address).
A voice of the talk is named only as the checked passages give it; where the transcript prints no name, the card says so. The person at the Office of the
Director of National Intelligence who wrote the introduction of June 10, 2022 is not named: the files redact the name. No card prints
a pronoun for anyone outside a quotation; inside one, the only pronoun for a person is the page's own ("She is USAID's coordinator for
disinformation", of Diana Parzik).

## What the trial showed

`RUN.txt` is the record of the trial of this page's two blocks, run as written on a copy of this pack alone, placed at
`posted/gdi_cards/` in an otherwise empty folder, and on the data repository at release data-v1.2, read-only.
