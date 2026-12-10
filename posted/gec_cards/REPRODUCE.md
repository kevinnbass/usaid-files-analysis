# Reproducing the cards on the State Department's Global Engagement Center (GEC), 2020 to 2024, in USAID's files (5 cards)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as
`posted/gec_cards/`) and the data repository (DATA, whose `usaid_files.sqlite` holds the page texts; its sha256 is in the table of
inputs below).

## What the figure shows

What USAID's own files, posted on usaid.gov as the USAID Files, say about the State Department's Global Engagement Center (GEC) of
2020 to 2024. Card 1 gives the checked totals: 229 passages, 206 distinct runs of words, 54 files; one bar of all
the passages by the year their file prints for them, on the passage's page or another (2020 9; 2021 26; 2022 63; 2023 86; 2024 12; no year printed 33); and four quotations, in the order of their dates, each under a plain heading that
says only what its own quoted words carry, with the name and role its page prints. Card 1 counts no kind of act. Cards 2 to 5 give one
scene each: a USAID staff chat of June 6, 2022 on announcing a USAID council (what was to be announced, the wish that it name
neither the GEC nor content moderation, the reason given and the other words proposed), and what the other files show became of it
(the action memo of Aug. 26, 2022, a staff chat of the same day, and USAID's white paper for the NSC); the GEC's own e-mail of
Dec. 9, 2022 to USAID on a briefing by Alphabet at the State Department, and USAID's forward of Dec. 13, 2022; what USAID's own
briefers for two meetings at the State Department in 2023 say of the GEC (their Red Flags and Background, and the Key Points prepared
for the meeting with its Special Envoy); USAID's Summary of Conclusions of the meeting of Sept. 13, 2023 with the GEC's Special
Envoy, and the memo of Sept. 19, 2023.

Whose words: every quotation carries, in `elements.tsv` column `whose_words`, whose words they are, and `check_figure.py` (rule K)
holds it to the passage's column `whose` in `data/rows.tsv` (or in `data/released_rows.tsv`, or `data/page_words.tsv` for
words of a page in no row): `gec_email` (the GEC's own e-mail and its readout), `usaid_chat`,
`usaid_email`, `usaid_memo` (a USAID official's own words), `usaid_paper` (USAID's white paper), `usaid_briefer_red_flags` and `usaid_briefer_background` (USAID's
briefer, its own statements), `usaid_briefer_key_points` (words prepared for a meeting; no passage shows one said),
`usaid_summary` (USAID's Summary of Conclusions of a meeting: its account of what a person said, with no writer printed, never
that person's own text). Each box of a scene is drawn in its voice: red edge, the GEC's own words; grey edge, USAID's; blue edge,
prepared words; striped, USAID's summary; dashed, the card's own words.

Every quotation stands word for word in one of the checked passages in `data/rows.tsv` and on that passage's page, and where the
passage has a `drawn_as` (words the page prints struck through, or a page image read in pieces), inside one piece of it; or in a
kept row of the published data release (`data/released_rows.tsv`, one row: the chat line of 2:30 PM, June 6, 2022), which it
names as its passage; or it is words of a page that stand in no row, a quote claim with an empty passage and the basis "word for
word from the page", listed in `data/page_words.tsv` with whose words they are and who read them on the page image. One sentence of
the chat of June 6, 2022 runs across a page break: it is two quote claims, one per page, drawn as the words of the two pages joined
by a space. The white paper's sentence ("USAID also does not intend ...") is a row of another checked table of these files (its
row W-0448, named in `data/page_words.tsv`); the card says the paper says it. No quotation repeats words that an earlier card of this analysis draws (`data/earlier_cards.tsv`). Where a
line a reader needs is in no checked passage and is not quoted, the card says what the page says in its own words, in a dashed box
or a plain line (`data/card_words.tsv` gives the page's words); headings and a To line are drawn from the page (`data/page_words.tsv`).

`data/rows.tsv` holds every passage of the checked table of the GEC passages (sha256 `d3bb341c4ca44ddae3f50d206ef4dd14bd96cac4b7e03695a8852b494ace4a7b`;
277 rows), with its run of words and its passage from the table of passage groups (sha256 `7b1b1ae898168453ff6fcce04fd256dc5a0d18efde6503dd0f1bd08ec990e133`);
`drawn_as` comes from the table of struck words (sha256 `aebbdb6706386115006392ecd6bbc9c172651d61e1da03d03cf74ddb3fb67681`) and the tables of page images; `whose`
is this pack's column.

## How card 1 counts

- The unit is the passage (column `passage`): each place in the files where the words stand, counted once however many rows it
  holds. Never rows. The 229 passages hold 206 distinct runs of words (column `run`; the same words in two files
  are one run and two passages), in 54 files; the card's foot says both.
- Card 1 counts no kind of act: the totals and the years only.
- The year of a passage is the year its rows' printed dates give (a four-digit year, or a m/d/yy date); "no year" where no row
  prints one. `check_figure.py` recounts it from `data/rows.tsv` (rule C).

## Names and roles

Names and roles are as the page prints them; `data/people.tsv` gives, for each, the line of the names table (sha256
`4c79542ed923077d6fbe9b230db638996939a403711044101271508888743547`) it rests on, or the ruling of 2026-12-10 that stands in for a missing line, or the page where the name stands
when neither exists. Where a scene's own page prints no title (the staff chat of June 6, 2022), the role drawn is the title printed
nearest that day (an e-mail of June 13, 2022), and `data/people.tsv` names that page. "maany" and "FO" are drawn as the chat prints
them. 0 elements wait for a ruling (column `waiting` of `elements.tsv`).

## The pictures

Byte for byte the pictures the build writes, under the names this pack gives them; each is 3000 by 3000 pixels.

| file | build's name | sha256 | the card's headline |
|---|---|---|---|
| `gec_card_01.png` | card-1.png | `a68b03d2b156fd1b03ee9d59090c8c3571c0742779f0458e3e673b6029abd654` | USAID's own files hold 229 checked passages on State's Global Engagement Center, 2020 to 2024 |
| `gec_card_02.png` | card-2.png | `2b565d7ab6d63cf3183cffc32f3a80dc0b7fd9ab97f3b39bd3c7bfc7b4c2c2b2` | June 2022, a USAID official on announcing a USAID council: "There cannot under any circumstances have the words content moderation anywhere or the GEC." |
| `gec_card_03.png` | card-3.png | `4583f39993885908171d3207daef4c6d0209104c1b1de2a27477c3460bd268f3` | Dec. 2022, State's GEC to USAID: Alphabet suggested "a red teaming/threat ideation/hackathon collaboration between State, USAID, and Alphabet." |
| `gec_card_04.png` | card-4.png | `ede5025d4eb34da089ae546aa5e55aa804c3d547a828c41d222d50febd6b41c3` | June 2023, USAID's briefer: "We should be firm against any Global Engagement Center (GEC) attempt to seize programming control and resources." |
| `gec_card_05.png` | card-5.png | `0366eb9f9d65d6b146921d8b1379b60bdc0543dbe25c4715b8196a61cea8a00f` | Sept. 2023, USAID's summary of its meeting with State's GEC Special Envoy: "he noted his skepticism about the interagency foreign malign influence (FMI) process" |

## What is in this pack

| path | what it is |
|---|---|
| the 5 pictures | above |
| `elements.tsv` | every string drawn on the cards (182): `element`, `card`, `kind` (every quotation is kind `quote`), `text`, `claims` (the claims it rests on), `waiting` (a flag where a name rests on no line of the names table), `whose_words` (for a quotation, whose words; for a box's label, its voice) |
| `claims.tsv` | one line per claim (150): `id`, `kind`, `value`, `passage`, `document`, `page`, `where`, `printed_as`, `basis`; kinds: quote (Q; and W where words of a page in no row are quoted, with an empty passage), page words (W), the card's own words (K), date (D), title (T), name (N), role (R), count (C), fixed line (F) |
| `data/` | `rows.tsv` (the checked passages), `quotes.tsv` (every quotation, its passage and whose words), `dates.tsv` (every date, its date line as printed), `people.tsv` (every name and role, as printed, and its table line), `page_words.tsv` (words of a page in no passage, whose words, and who read them on the page image), `released_rows.tsv` (the row of the published data release a card quotes), `card_words.tsv` (what the page says where the cards use their own words), `earlier_cards.tsv` (the words earlier cards draw), `cards.json` (the cards' specification) |
| `build/` | the card builder (`build_cards.py`), its fonts (`power_style.py`), the browser capture (`capture_cards.py`), `INPUTS.tsv` (every input with its sha256), `EXPECTED.sha256` (the 12 files the command below must write) |
| `check_figure.py` | checks every element against its claims, the passages and the page texts (Python only) |
| `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt` | the trial of this file's commands on a copy of this pack alone and on the data repository; the list of the pack's files; their sha256 |

## Inputs

| input | sha256 |
|---|---|
| `data/cards.json` (this pack) | `81758af53052eb5987145791e1d4ce31837f3f32137fcc3d7460eb65be739806` |
| `data/rows.tsv` (this pack) | `b77c3b6c27fa8804f3e9f6be55db4300c2dcf69bf4e5725a5721d7225a41a5f2` |
| `data/quotes.tsv` (this pack) | `53919409cb8f2f5f859f2404504af79252eaefd673c1469c960fc2333a5bb0eb` |
| `data/dates.tsv` (this pack) | `27298d351ccb14b42334f01aa703d3a178d145346eca2ab2ddff77cfd60e615f` |
| `data/people.tsv` (this pack) | `f72a1189c74d431e3a0054d60a80d7a54d5da84e1b4f3c2ac3660bb38058608b` |
| `data/page_words.tsv` (this pack) | `c5b891571d81b87c8cb0125a1abb6f1dd0dc295ab3cb0f953b8b0ed80b790bbb` |
| `data/released_rows.tsv` (this pack) | `f07c5396424b82986d7ae2d626c303643ee519c2709a25e73582320f074b2d89` |
| `data/card_words.tsv` (this pack) | `5944eddd1e7151491da6816dd728ff6ab0bf86d6cc4422d80ce946059d8e6eb6` |
| `data/earlier_cards.tsv` (this pack) | `b60d686dc08df396e5a6e46918e7b8d7a2ba9b5be159f0106af83d69b502ec14` |
| `build/build_cards.py` (this pack) | `1c7aeb80e0344bee4a3b903dc803f5da7bca9327df200154ae92b307067af55e` |
| `build/power_style.py` (this pack) | `5f22510a624210c0854bbe660d4113d4e8618fa879918650c77d32647cd263b8` |
| `build/capture_cards.py` (this pack) | `7517e1d69b4506dc505d3f081890117ac2b1776a8d7d64a948db6ca747608d7b` |
| DATA's `usaid_files.sqlite`, opened read-only: tables `documents` and `pages` | `4d2ed40a8c3f149838761dcf08932ca8871b07ef1a2aff4637ca52f14281c36d` |

## Software

- Python 3 (tested: 3.14.4) with playwright 1.62.0. `check_figure.py` needs Python alone.
- Google Chrome 158.0.8127.88, which Playwright starts through its channel "chrome" (`--browser chrome`).
- HOME must be a writable folder (Chrome writes its settings there). Where TMPDIR is not set the builder makes a new temporary folder.
- The fonts of the Debian and Ubuntu packages `fonts-inter` and `fonts-noto-core`
  (`/usr/share/fonts/opentype/inter/Inter-{Regular,Medium,SemiBold,Bold}.otf`, `/usr/share/fonts/truetype/noto/NotoSerif-{Regular,Bold}.ttf`).

## The command

Set ANALYSIS (this repository), DATA (the data repository) and OUT (a folder that does not exist yet), with a `python3` on PATH that
has the packages above:

```sh
python3 -I -B "$ANALYSIS/posted/gec_cards/build/build_cards.py" --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/gec_cards/build/EXPECTED.sha256")
for i in 1 2 3 4 5; do cp "$OUT/cards/card-$i.png" "$OUT/gec_card_0$i.png"; done
for i in 1 2 3 4 5; do cmp "$OUT/cards/card-$i.png" "$ANALYSIS/posted/gec_cards/gec_card_0$i.png"; done
```

The `cp` line gives, at the top of `$OUT`, every picture under the name this pack gives it, byte for byte the build's own; the `cmp`
line compares the build's own output files under `$OUT/cards/`, not those copies.

`sha256sum -c` compares the 12 files `build/EXPECTED.sha256` lists (every file the builder writes but `BUILD.txt`, which names
the browser); `cmp` compares each picture with this pack's. Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `ae244acbdf4c65a4d7937bc0e2d729c57e726de43fb8ebb82fb2abff0b97689a` |
| `$OUT/cards/card-2.html` | `2741450a665bb59bc37f955e979c6073aed4c7f58de99177460826cb0d55ffb7` |
| `$OUT/cards/card-3.html` | `5635450e39d0db6218e5a7e811b4a547cfa1288e577dc77cb3cf77ab407a0d74` |
| `$OUT/cards/card-4.html` | `16a360b177fd083c393ca673adfa613174f13407d916e19197ab66ea872c1a94` |
| `$OUT/cards/card-5.html` | `1a981d10bbc7af4dbef60c7f00aa2479e6eaa684855dbaf20c62a6e83c12909f` |
| `$OUT/cards/elements.tsv` | `499ed733dfa96ae901748e8180733b489713c4c6bea136a412c0bc67f2585f91` |
| `$OUT/cards/claims.tsv` | `d07c539c93134f0c9ea74d10e7cb4f3fcc9a7b9a072a9c30f266f40b136eeb75` |
| `$OUT/cards/card-1.png` | `a68b03d2b156fd1b03ee9d59090c8c3571c0742779f0458e3e673b6029abd654` |
| `$OUT/cards/card-2.png` | `2b565d7ab6d63cf3183cffc32f3a80dc0b7fd9ab97f3b39bd3c7bfc7b4c2c2b2` |
| `$OUT/cards/card-3.png` | `4583f39993885908171d3207daef4c6d0209104c1b1de2a27477c3460bd268f3` |
| `$OUT/cards/card-4.png` | `ede5025d4eb34da089ae546aa5e55aa804c3d547a828c41d222d50febd6b41c3` |
| `$OUT/cards/card-5.png` | `0366eb9f9d65d6b146921d8b1379b60bdc0543dbe25c4715b8196a61cea8a00f` |

With another browser version or another build of the fonts the pixels may differ while the HTML, and so every string, stays the same:
compare the HTML first, then the pictures.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/gec_cards/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/gec_cards/check_figure.py" --data "$DATA" --control
```

The first prints one line per rule (the rules are written at the head of `check_figure.py`) and ends `CHECK PASS 182 elements`. The
second plants 62 faults in memory, one at a time (among them a quotation from outside its passage's quotation, a quotation across a
word the page prints struck through, a quotation that repeats an earlier card, USAID's chat drawn as the GEC's own words, USAID's
summary drawn as a person's own words, a row's printed year changed under its passage, a count by kind drawn again, each wording
the check of the first cards replaced drawn again, a kicker naming the GEC without a year, a name without its table line and without a
flag), each of which its own rule must report; it ends `CONTROL PASS: 62 of 62 changes reported`.

## What the trial showed

`RUN.txt` is the record of the trial of this page's two blocks, run as written on a copy of this pack alone, placed at
`posted/gec_cards/` in an otherwise empty folder, and on the data repository, read-only.
