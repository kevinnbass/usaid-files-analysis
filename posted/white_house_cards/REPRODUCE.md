# Reproducing the White House and National Security Council cards (5 cards)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as
`posted/white_house_cards/`) and the data repository (DATA, release data-v1.2, whose `usaid_files.sqlite` holds the page texts).

## What the figure shows

What USAID's own papers, posted on usaid.gov as the USAID Files, say of its work with the White House and the National Security
Council on disinformation. Card 1 is a roster, one row per paper, dated papers first by date: in the black column the body as the
paper's own words name it, then the grade of the passage, a quotation, and the paper's title, page and date. It sets out no order of
authority: no line of that card says who convenes, tasks or clears. Cards 2 to 5 give one scene each.

The words are USAID's, in USAID's papers. No line gives words to the White House.

Every quotation stands word for word in one of the 17 rows of the data release in `data/passages.tsv` (in the row's quotation, or
in its second quotation where `claims.tsv` says quote2) and on the row's page, save two on card 2, which stand word for word on p. 1 of
"MDM Response to February 2022 Disinformation Memo" (`claims.tsv` says page). A card prints the row's grade: done, proposed or
discussed. Two rows are counted on card 1 and not drawn: `posted/midterms_email_oct_7_2022` and `posted/nsm_answer_oct_31_2022` have
their pages. Three rows (x1_05-133, x1_06-061, x1_07-192) are one recommendation in three papers and card 1 shows them as one.

The body in the black column comes from the row's quotation, from the posted title, from another row of the same page (x2_02-a005, for
"Disinformation Pilot Campaigns Concept Note"), or, for one paper, from words of the page that stand in no row (`data/page_words.tsv`).
13 elements draw a person's name and role as the page prints them. A date is drawn only where the paper prints it: two papers print no full date and none is drawn.

x1_03-142 (p. 1 of "Deputies Committee Briefer: USG Efforts to Counter Information Manipulation") and x1_22-060 (p. 1 of
"Sub-IPC on Tech and Atrocity Prevention: Key Events") were read on the page image: the words are exact.

## The pictures

Byte for byte the pictures the build writes, under the names this pack gives them; each is 3000 by 3000 pixels.

| file | build's name | sha256 | the card's headline |
|---|---|---|---|
| `white_house_card_01.png` | card-1.png | `9120207b0943f498ad826bd53d93c38d672345839cf34c4312b914ef6b950144` | The National Security Council keeps turning up in USAID's papers on disinformation |
| `white_house_card_02.png` | card-2.png | `ca5ac28d59beccf30263a97d2fbf8dad16d40872046516b8112a034286e5b502` | USAID's talking points float a fourth prong, for information that "inherently crosses categories". Their example: a campaign in "multiple countries including the United States" |
| `white_house_card_03.png` | card-3.png | `55ec6b61343371588ab3abdb95ddc76f5685ec027d36b9167168bf9f25ac0e85` | USAID's advice: "fringe outlets could serve as early detection platforms" |
| `white_house_card_04.png` | card-4.png | `966d39343b4ec0c13a967f25e801917b378f0c48c560458245d591a3074c572d` | A plan to engage tech companies, after "many conversations with State and the NSC". The proposed pilot: Burma and Bangladesh |
| `white_house_card_05.png` | card-5.png | `1152a58d740e36261ffe0022b6ff480e57b2e011f13b9133adceb15caf8e2d95` | The information integrity process "faced domestic headwinds", say USAID's notes. And the focus shifted to foreign malign influence |

## What is in this pack

| path | what it is |
|---|---|
| the 5 pictures | above |
| `elements.tsv` | every string drawn on the cards (157): `element`, `card`, `kind`, `text`, `claims` (the claims it rests on) |
| `claims.tsv` | one line per claim (114): `id`, `kind`, `value`, `passage`, `document`, `page`, `where`, `printed_as`, `basis`; kinds: quote (Q), page words (W), date (D), title (T), grade (G), name (N), role (R), count (C), fixed line (F) |
| `data/` | `passages.tsv` (the rows: uid, file, posted title, page, grade, the quotations), `quotes.tsv` (every quotation and its row), `dates.tsv` (every date, as printed and where), `people.tsv` (every name and role, as printed and where), `page_words.tsv` (words of a page that stand in no row), `cards.json` (the cards' specification) |
| `build/` | the card builder (`build_cards.py`), its fonts (`power_style.py`), the browser capture (`capture_cards.py`), `INPUTS.tsv` (every input with its sha256), `EXPECTED.sha256` (the 12 files the command below must write) |
| `check_figure.py` | checks every element against its claims, the rows and the page texts (Python only) |
| `RUN.txt`, `RUN.pack-trial.txt`, `PACK.tsv` | the two trials of this file's commands ("What the trial showed", below); the list of the pack's files with their sha256 |

## Inputs

| input | sha256 |
|---|---|
| `data/cards.json` (this pack) | `4cd6919119740eb5a35c46274f79a6fcd5d344327983391f0140ab527722c96f` |
| `data/passages.tsv` (this pack) | `acb7f0b82bef3ad69fd963be48f906cfb9d4d6036ca8f8010a7c36afd6ef8600` |
| `data/quotes.tsv` (this pack) | `d812b0dd0c1f3651f98df5a43ca02481b4c86c30c1efc24ca2f4011f96786aaf` |
| `data/dates.tsv` (this pack) | `be0911777443173463b0584e96ea4bf724a5353024122b7233b75be16d2f3845` |
| `data/people.tsv` (this pack) | `e8a923e0a87bbc29d24fab85c68e8074797ae505f315ced109a9fe1054a2c85e` |
| `data/page_words.tsv` (this pack) | `2c7c89d6dadab137845ce48bc6fb7c695c9fd1b81f620c62b0477f47fa8cf569` |
| `build/build_cards.py` (this pack) | `343feb5b9c7b40934c5c387e566394077d4d5f0717843d70191a9362fa66a444` |
| `build/power_style.py` (this pack) | `5f22510a624210c0854bbe660d4113d4e8618fa879918650c77d32647cd263b8` |
| `build/capture_cards.py` (this pack) | `7517e1d69b4506dc505d3f081890117ac2b1776a8d7d64a948db6ca747608d7b` |
| DATA's `usaid_files.sqlite` (release data-v1.2), opened read-only: tables `documents`, `pages` and `rows` | `4d2ed40a8c3f149838761dcf08932ca8871b07ef1a2aff4637ca52f14281c36d` |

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
python3 -I -B "$ANALYSIS/posted/white_house_cards/build/build_cards.py" --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/white_house_cards/build/EXPECTED.sha256")
for i in 1 2 3 4 5; do cp "$OUT/cards/card-$i.png" "$OUT/white_house_card_0$i.png"; done
for i in 1 2 3 4 5; do cmp "$OUT/cards/card-$i.png" "$ANALYSIS/posted/white_house_cards/white_house_card_0$i.png"; done
```

The `cp` line gives, at the top of `$OUT`, every picture under the name this pack gives it (`white_house_card_01.png` to
`white_house_card_05.png`), byte for byte the build's own; the `cmp` line compares the build's own output files under `$OUT/cards/`,
not those copies.

`sha256sum -c` compares the 12 files `build/EXPECTED.sha256` lists (every file the builder writes but `BUILD.txt`, which names the
browser); `cmp` compares each picture with this pack's. Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `616c993e8a7053364a561a6fbf25fd1101d28fcb46a5b37ae2a6ce95eb9d753d` |
| `$OUT/cards/card-2.html` | `22c3297ca093d1efbc9197d6c4657651b30d03598fde9cb49f54b1aa889d8682` |
| `$OUT/cards/card-3.html` | `2d5c587184a204d72464f793d5a7639a353fa54c680e3ed55a80de45d414f023` |
| `$OUT/cards/card-4.html` | `a7cba7fda8a22727d0abc28ae37373740130d7ff7e8c7540dffda90264316b71` |
| `$OUT/cards/card-5.html` | `ba7b4756ec83c32358a0c4c3ada1d7f16670b1a3a10bd8965e7ae0335ad84495` |
| `$OUT/cards/elements.tsv` | `d43d3eb89088dd25e630f3a437d3cea1e14454d003a6196898960204689ff25b` |
| `$OUT/cards/claims.tsv` | `f43a2ea8c879f43c2141f2510753b19259f40934c95f7841ca0527f8c87fa837` |
| `$OUT/cards/card-1.png` | `9120207b0943f498ad826bd53d93c38d672345839cf34c4312b914ef6b950144` |
| `$OUT/cards/card-2.png` | `ca5ac28d59beccf30263a97d2fbf8dad16d40872046516b8112a034286e5b502` |
| `$OUT/cards/card-3.png` | `55ec6b61343371588ab3abdb95ddc76f5685ec027d36b9167168bf9f25ac0e85` |
| `$OUT/cards/card-4.png` | `966d39343b4ec0c13a967f25e801917b378f0c48c560458245d591a3074c572d` |
| `$OUT/cards/card-5.png` | `1152a58d740e36261ffe0022b6ff480e57b2e011f13b9133adceb15caf8e2d95` |

With another browser version or another build of the fonts the pixels may
differ while the HTML, and so every string, stays the same: compare the HTML first, then the pictures.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/white_house_cards/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/white_house_cards/check_figure.py" --data "$DATA" --control
```

The first prints one line per rule (the rules are written at the head of `check_figure.py`) and ends `CHECK PASS 157 elements`. The
second plants 34 faults in memory, one at a time (among them a quotation from outside its row's quotation, a proposed row drawn as
done, a role altered on a card), each of which its own rule must report; it ends `CONTROL PASS: 34 of 34 changes reported`.

## What the trial showed

`RUN.pack-trial.txt` is the record of the trial of this page's two blocks, run as written on a copy of this pack alone, placed at
`posted/white_house_cards/` in an otherwise empty folder, and on the data repository at release data-v1.2, read-only. `RUN.txt` is the record
of the trial at this place, `posted/white_house_cards/`, in copies of this repository's release before this pack and of release data-v1.2,
every command also run alone.
