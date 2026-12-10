# Reproducing the card on the passages of USAID's files on the State Department's Global Engagement Center (GEC), 2020 to 2024, by what each is about (1 card)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as
`posted/gec_kinds_card/`) and the data repository (DATA, whose `usaid_files.sqlite` holds the page texts; its sha256 is in the table
of inputs below).

## What the figure shows

The 206 distinct passages of USAID's own files, posted on usaid.gov as the USAID Files, that the checked table of passages on the
State Department's Global Engagement Center (GEC) of 2020 to 2024 holds, by what each passage is about: one row per class, in the
order the classes were applied, each with its count, a bar drawn to scale (the longest, 48, full width) and the class in the
only words it may be printed in; a last, plain row for the 28 passages whose page does not settle it, which have no kind. Beside
three rows, one quotation each, word for word, from a passage of that class, with the name and role the quoted file's own From line
prints (or, for USAID's briefer, which prints no writer, what the briefer is), its date line and the file's title and page.

Headline: 2020 to 2024: 42 passages about USAID and the GEC working with each other or passing each other information; 6 passages about USAID guarding its ground from the GEC

## How the card counts

- The unit is the distinct passage: the same words in several files are one passage (`data/kinds.tsv`, one line per distinct
  passage; 206 lines). Never rows. `data/kinds_passages.tsv` gives each place the words stand, with its rows.
- Each passage was given one kind twice by an AI model, in two readings blind to each other, under written definitions and a pass bar
  fixed before the run, with planted passages of known kind; every difference between the two was ruled on its page. A passage's class is its
  `merged_class` where it has one, else its `kind`: the passages about one side passing the other information were merged with those
  about the two working with each other, because the two readings did not agree on them at the bar, and the merged class is
  printed only in the words below. A kind says what a passage is about, not that the thing was done.
- `from_the_words` is `no` where the passage's own words left a party or a referent unprinted and its page named it (a heading, the
  line before or after it, or the From, To or signature lines); the card's foot gives, row by row, how many of each count rest on the
  page's words in that way.
- A passage whose words and page do not settle its kind is `not decidable on the page`: it is counted on its own row and is no kind.
- What each class's test is and how the reading was measured, in three released texts carried byte for byte in `data/`:
  `kinds_definitions.v1.md` (sha256 `db0e47f5ed32bbf55b8eab25c9bcbb2b4c9de5bb091ed1c955179b23b9365fc7`), the test of each class: the written definitions the
  readings applied; `kinds_ruler.v1.md` (sha256 `1be550d5e54976a5d3a33c5fb49d337e21640a9114c238bec1d20db50d080bd6`), the ruler: the bars, the controls and what
  each result allows, fixed before the run; `kinds_ruler_result.txt` (sha256 `3f5f524be8627f9963071410da975287bea391e54a07b115d73c111d40163d17`), the
  measured result: each bar as measured on the two readings, and the classes that may be printed.

| class | printed as | distinct passages | of them resting on the page's words |
|---|---|---|---|
| guarding | "passages about USAID guarding its ground from the GEC" | 6 | 0 |
| together | "passages about USAID and the GEC working with each other or passing each other information" | 42 | 10 |
| asking | "passages about USAID asking the GEC for something" | 8 | 3 |
| judging | "passages that judge the GEC or its work" | 30 | 5 |
| its own work | "passages about the GEC's own work" | 48 | 7 |
| neither | "passages that only list or cite the GEC" | 44 | 4 |
| not decidable on the page | "passages whose page does not settle it" (no kind) | 28 | 28 |

`data/kinds.tsv` (sha256 `c57b74193cd72564b8eb5377e76299787f50a1b30097c278ac92d94f383486a1`) and `data/kinds_passages.tsv` (sha256 `124e18e2f54d2fc585d8673e95c2f5218f1e1b47c4da112a03391c2a109f392a`)
are byte for byte the classed tables of the data's keepers. `check_figure.py` (rule C) recounts every count from `data/kinds.tsv`.

## The quotations

Every quotation stands word for word inside the quotation of one checked passage in `data/rows.tsv` (the checked table of the GEC
passages, 277 rows) and on that passage's page; its passage is a passage of the class of the row it is drawn beside in
`data/kinds_passages.tsv` (rule CL). One quotation is drawn in two pieces of one passage joined by " ... ", in the page's order (rule
Q1); the words between them are "in what our lanes continue to be". No quotation repeats words an earlier card of this analysis draws
(`data/earlier_cards.tsv`, rule R). Whose words (`elements.tsv` column `whose_words`, held to `data/rows.tsv` column `whose`):
`usaid_memo` (a USAID official's own memo), `usaid_briefer_red_flags` (USAID's briefer for a meeting, under its Red Flags heading: its
own statements; it prints no writer).

## Names and roles

As the quoted file's own From line prints them; `data/people.tsv` gives, for each, the line of the names table it rests on. No
pronoun is drawn for anyone.

## The picture

Byte for byte the picture the build writes, under the name this pack gives it; 3000 by 3000 pixels.

| file | build's name | sha256 |
|---|---|---|
| `gec_kinds_card_01.png` | card-1.png | `7897a31cf8b787624f27c25fa5e246e19c5dee90b9841594df37c8cefba83f79` |

## What is in this pack

| path | what it is |
|---|---|
| `gec_kinds_card_01.png` | the card |
| `elements.tsv` | every string drawn on the card (33): `element`, `card`, `kind` (every quotation is kind `quote`, every class kind `class`), `text`, `claims` (the claims it rests on), `waiting`, `whose_words` |
| `claims.tsv` | one line per claim (44): `id`, `kind`, `value`, `passage`, `document`, `page`, `where`, `printed_as`, `basis`; kinds: card 1, count 11, count_kind 6, date 3, fixed 13, name 2, quote 3, role 2, title 3 |
| `data/` | `kinds.tsv` and `kinds_passages.tsv` (the classed passages), `rows.tsv` (the checked passages), `quotes.tsv` (every quotation, its row, passage, class and whose words), `dates.tsv` (every date, its date line as printed), `people.tsv` (every name and role, as printed, and its table line), `card_words.tsv` (what the page says where the card uses its own words), `earlier_cards.tsv` (the words earlier cards draw), `card.json` (the card's specification); `kinds_definitions.v1.md` (the test of each class), `kinds_ruler.v1.md` (the ruler), `kinds_ruler_result.txt` (the measured result) |
| `build/` | the card builder (`build_card.py`), its fonts (`power_style.py`), the browser capture (`capture_cards.py`), `INPUTS.tsv` (every input with its sha256), `EXPECTED.sha256` (the 4 files the command below must write) |
| `check_figure.py` | checks every element against its claims, the classed table, the passages and the page texts (Python only) |
| `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt` | the trial of this file's commands on a copy of this pack alone and on the data repository; the list of the pack's files; their sha256 |

## Inputs

| input | sha256 |
|---|---|
| `data/card.json` (this pack) | `9aae4e4c81c4bc37c7cd1dd20ec35408d5c710d33895b220378d79e38f14b67d` |
| `data/kinds.tsv` (this pack) | `c57b74193cd72564b8eb5377e76299787f50a1b30097c278ac92d94f383486a1` |
| `data/kinds_passages.tsv` (this pack) | `124e18e2f54d2fc585d8673e95c2f5218f1e1b47c4da112a03391c2a109f392a` |
| `data/rows.tsv` (this pack) | `0e519b35ced3c59e16c3341ee1ec8c8e8ce8f94538da9cce0342c8230f7e7df9` |
| `data/quotes.tsv` (this pack) | `c15cc3075a7e53713c107c6f04aa6d7949be2bed581dbb850a78e586e8a38787` |
| `data/dates.tsv` (this pack) | `457e5fee2ce71926db8dbd2c57cb277ce6ab612cf5838adc2e53cc195e1d833a` |
| `data/people.tsv` (this pack) | `ca1c64732c857887163f9e5d7ed6d1abe831cc779ab0928bee520363befad6f5` |
| `data/card_words.tsv` (this pack) | `2cc13a1ac7dbbe6496e787138a9ec4cee65c557732c7ed2c24d1dae0cd7756ee` |
| `data/earlier_cards.tsv` (this pack) | `fffe66f2ae722a5a44fcba82a80669d1e0c0e3dcc791a946794df319220287ed` |
| `build/build_card.py` (this pack) | `e031176268736890a3447c6bffc5b577215339f7e298a5d5c640108d38ed119e` |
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
python3 -I -B "$ANALYSIS/posted/gec_kinds_card/build/build_card.py" --data "$DATA" --out "$OUT/card" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/gec_kinds_card/build/EXPECTED.sha256")
cp "$OUT/card/card-1.png" "$OUT/gec_kinds_card_01.png"
cmp "$OUT/card/card-1.png" "$ANALYSIS/posted/gec_kinds_card/gec_kinds_card_01.png"
```

The `cp` line gives, at the top of `$OUT`, the picture under the name this pack gives it, byte for byte the build's own; the `cmp`
line compares the build's own output under `$OUT/card/` with this pack's picture.

`sha256sum -c` compares the 4 files `build/EXPECTED.sha256` lists (every file the builder writes but `BUILD.txt`, which names
the browser). Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/card/card-1.html` | `609d3cb4201186378ce63c6079087c596a2cfa8f3dee3e0cd140ad263e22c8b8` |
| `$OUT/card/elements.tsv` | `b6911c7bc90fb76ab9c96828bba9022e3c829913f0cdd02a30cd2bbefb34530c` |
| `$OUT/card/claims.tsv` | `5e81c895c854d0811c18fb53ff81ddc38e7ff021389f3c39fe69b4e06d84a8a4` |
| `$OUT/card/card-1.png` | `7897a31cf8b787624f27c25fa5e246e19c5dee90b9841594df37c8cefba83f79` |

With another browser version or another build of the fonts the pixels may differ while the HTML, and so every string, stays the same:
compare the HTML first, then the picture.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/gec_kinds_card/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/gec_kinds_card/check_figure.py" --data "$DATA" --control
```

The first prints one line per rule (the rules are written at the head of `check_figure.py`) and ends `CHECK PASS <n> elements`. The
second plants faults in memory, one at a time (among them a count by kind off by one, a count of "passing" alone, the passages whose
page does not settle it counted as a kind, the merged class in other words, two rows swapped, the foot's list off in one place, a
quotation of another class beside a row, a quotation that does not name the GEC, a quotation an earlier card draws), each of which its
own rule must report; it ends `CONTROL PASS: <n> of <n> changes reported`.

## What the trial showed

`RUN.txt` is the record of the trial of this page's two blocks, run as written on a copy of this pack alone, placed at
`posted/gec_kinds_card/` in an otherwise empty folder, and on the data repository, read-only.
