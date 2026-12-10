# Reproducing the cards of the White House's people, 2021 to 2024, in USAID's files (5 cards)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as
`posted/white_house_people_cards/`) and the data repository (DATA, whose `usaid_files.sqlite` holds the page texts; its sha256 is in the table of
inputs below).

## What the figure shows

Who at the White House of 2021 to 2024 speaks in USAID's files posted on usaid.gov as the USAID Files, and what
one of them wrote. Card 1 ranks every White House person whose words stand in the checked passages: one row per person, the name
and the role as a page prints them, a bar of the number of their passages (each run of words counted once), split by how the words
reached the files (the person's own e-mail; a note-taker's notes of a USAID meeting; a press article's report), the first and last
date, and as tags the companies and bodies the person's quoted words name. Card 2 gives the top row's e-mails of 2022 one by one, by
date. Cards 3 to 5 give one scene each from that official's e-mails: April 2022 on Meta and FB; Dec. 22, 2022 on a call from
YouTube and its forward to a usaid.gov address; Aug. 26, 2022 on USAID's paper on an Information Resilience Council.

Whose words: only a checked passage of kind `said` is a White House person's own words. A quotation drawn as an official's own
(red bar) is of kind `said` in that person's e-mail. USAID's words (grey bar) are passages of other kinds, drawn as USAID's. Where the
line a reader needs is in no checked passage, the card says what the page says in its own words, in a dashed grey box or a plain
line that says so (`data/card_words.tsv` gives the page's words); words a page prints in no passage (a subject line, a To line, the
end of a sentence across a page) are drawn from the page (`data/page_words.tsv`).

Every quotation stands word for word in one of the checked passages in `data/rows.tsv` and on that passage's page, and where the
passage has a `drawn_as` (words the page prints struck through, or a page image read in pieces), inside one piece of it. No quotation
repeats words that an earlier card of this analysis draws (`data/earlier_cards.tsv`: the two earlier sets of White House cards and the
cards on USAID's Administrator). `data/rows.tsv` holds every passage of kind `said` of the checked table of the White House passages
(sha256 `6f1ae2499febe4e4e98d44571df6a930a5e37f511063c73d2988639ea241cc5d`), with its run of words and its passage from the table of passage groups (sha256
`4c60777cf51ebe6a43424c083e944b9bc3541ebc6437c8629c1c080fecaa420c`), and the four passages of other kinds the cards draw; `drawn_as` comes from the table of struck
words (sha256 `0232f38e9a5304d848365081e041b1ec1aa7920da840b491288a6e640319e701`) and the tables of page images. `form` and `person` are this pack's columns.

## How card 1 counts

- A person's count is the number of distinct runs of words (column `run`) among the rows of kind `said` that are that person's
  (column `person`) and whose form is the person's own e-mail, the notes of a meeting or a press article. Never rows: one run that
  two rows or two files print counts once. Here those rows hold 52 runs of words in 52 passages, so the card
  may call them passages; `check_figure.py` (rule C) fails the foot if the two ever differ.
- Not ranked, and said so on the card: 6 runs the notes of May 24, 2023 print under both guests' names together (the notes
  give them to neither alone); 2 runs a USAID e-mail forwards as "what Rob's director sent me" (the page names no writer);
  3 glossary definitions a USAID briefer cites to the White House and OMB (not anyone's e-mail).
- The notes are what a note-taker recorded a person as saying, not a transcript; the press article is a report of the press
  secretary's statement.
- Role: the fullest title a page prints for the person; EOP/NSC where the pages print no title (`data/people.tsv` names the page of
  each title).
- Tags: a tag is drawn only from a quotation of that person's own rows that names it (rule TG); the quotations stand in
  `claims.tsv`.
- Names and roles are as the page prints them; `data/people.tsv` gives, for each, the line of the names table (sha256
  `f94d6c73cd305bf93ae158e79bf437d4b96ef42a215330fb7f0470821c78b3e2`) it rests on. 0 elements wait for a ruling (column `waiting` of `elements.tsv`).

## The pictures

Byte for byte the pictures the build writes, under the names this pack gives them; each is 3000 by 3000 pixels.

| file | build's name | sha256 | the card's headline |
|---|---|---|---|
| `white_house_people_card_01.png` | card-1.png | `0912f0a4e7df39faa9a456cafb65bde10d778c6f33da38d55dc7e85577eb7f09` | 10 White House and NSC staff of 2021 to 2024 speak in USAID's files. One NSC official holds 25 of the 52 passages. |
| `white_house_people_card_02.png` | card-2.png | `e87ff4728964406fb39190fd97ca28d9481fbb9cce9e33ab46ee1c024663dae2` | Robert G. Berschinski, National Security Council, 2022: from Slovakia and Meta to a call from YouTube |
| `white_house_people_card_03.png` | card-3.png | `16ab0ba3ed2f72bf3c5d086fb081ead715da617ffd2a191deb15e84b4ff9008e` | April 2022, the NSC official to USAID: a chat with "my usual contact on Meta's security team" |
| `white_house_people_card_04.png` | card-4.png | `c9ca503aba6d64932bc1036f1fe3dff3e03c4b3075352b7a4159776755eb29ac` | Dec. 2022, the NSC official on a call from YouTube: "I relayed Volkov's view that YouTube is too big to fail in Russia" |
| `white_house_people_card_05.png` | card-5.png | `585ee61d42e0289fa4dabacf89dbb3894f58f0b5a8fe9c4713232bfd7ecf733e` | Aug. 2022, the NSC official asks USAID for edits to its paper and offers wording "along the lines of the below" |

## What is in this pack

| path | what it is |
|---|---|
| the 5 pictures | above |
| `elements.tsv` | every string drawn on the cards (273): `element`, `card`, `kind` (every quotation is kind `quote`), `text`, `claims` (the claims it rests on), `waiting` (a flag where a name rests on no line of the names table), `whose_words` (for a quotation: `own_email`, `notes_of_a_meeting` or `usaid`) |
| `claims.tsv` | one line per claim (204): `id`, `kind`, `value`, `passage`, `document`, `page`, `where`, `printed_as`, `basis`; kinds: quote (Q), page words (W), the card's own words (K), date (D), title (T), name (N), role (R), count (C), fixed line (F) |
| `data/` | `rows.tsv` (the checked passages), `quotes.tsv` (every quotation and its passage), `dates.tsv` (every date, its date line as printed), `people.tsv` (every name and role, as printed, and its table line), `page_words.tsv` (words of a page in no passage), `card_words.tsv` (what the page says where the cards use their own words), `earlier_cards.tsv` (the words earlier cards draw), `cards.json` (the cards' specification) |
| `build/` | the card builder (`build_cards.py`), its fonts (`power_style.py`), the browser capture (`capture_cards.py`), `INPUTS.tsv` (every input with its sha256), `EXPECTED.sha256` (the 12 files the command below must write) |
| `check_figure.py` | checks every element against its claims, the passages and the page texts (Python only) |
| `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt` | the trial of this file's commands on a copy of this pack alone and on the data repository; the list of the pack's files; their sha256 |

## Inputs

| input | sha256 |
|---|---|
| `data/cards.json` (this pack) | `b857c7a9958915239f2046ddfa481b436576f96415044ad99e65575f71e468ac` |
| `data/rows.tsv` (this pack) | `20cdc5a594305343563ea3bc11c88c1d617f52f71801d13574dc5625c10aa4db` |
| `data/quotes.tsv` (this pack) | `11ac68d2f586da9beb8fc7c7e6c91c5649bda6dd33acb344124350b9942e586f` |
| `data/dates.tsv` (this pack) | `2a3c7186a311e67b402e23da45bbd1f0a606a98ccb53545779aa41aa1d49308e` |
| `data/people.tsv` (this pack) | `e94c6feba30dbb649b3e655c549f4b0924230e1da2335b8c74af97b9e65a2812` |
| `data/page_words.tsv` (this pack) | `01d5d28bf29afaa1f0842f311321ecbac2e2f97cede81d4f52c767f7c7a89170` |
| `data/card_words.tsv` (this pack) | `6fd9a84d99089c9a1f8b3e2417a2ec7ef7d74a53e3f897131d4af7745b4954a3` |
| `data/earlier_cards.tsv` (this pack) | `fa03699e0f6dc91a56bdce6d0e0bf31e568f07a91122deaf69bd0c1824599753` |
| `build/build_cards.py` (this pack) | `cb0483497e8193307cc61841a6e9dfd85aa6da5744adeca5e472c8d35324693d` |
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
python3 -I -B "$ANALYSIS/posted/white_house_people_cards/build/build_cards.py" --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/white_house_people_cards/build/EXPECTED.sha256")
for i in 1 2 3 4 5; do cp "$OUT/cards/card-$i.png" "$OUT/white_house_people_card_0$i.png"; done
for i in 1 2 3 4 5; do cmp "$OUT/cards/card-$i.png" "$ANALYSIS/posted/white_house_people_cards/white_house_people_card_0$i.png"; done
```

The `cp` line gives, at the top of `$OUT`, every picture under the name this pack gives it, byte for byte the build's own; the `cmp`
line compares the build's own output files under `$OUT/cards/`, not those copies.

`sha256sum -c` compares the 12 files `build/EXPECTED.sha256` lists (every file the builder writes but `BUILD.txt`, which names
the browser); `cmp` compares each picture with this pack's. Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `c8b380fc3420bb2193d28e80ed1fc45f1db51bec4fd5b868d05f1d8e95eb82fb` |
| `$OUT/cards/card-2.html` | `747550ef22a76d675480c9413ded55a069c29ef077c915c8c5c7548fba128978` |
| `$OUT/cards/card-3.html` | `80b0a040153b2d10aa062a7dc564b4d455aca4d5a57df644b943e4d87d116ff3` |
| `$OUT/cards/card-4.html` | `daf01bd7df83f341782a2ccf8dd86e87daa5c3f20fe82a627b629f176abd2804` |
| `$OUT/cards/card-5.html` | `bfc920b84f3465360e651dce6456e0a9422d9f7eb0eafbfdec4e58fa3e27cd8e` |
| `$OUT/cards/elements.tsv` | `67a23e41275c49f1871fd40880b13713b1f44941f9510b20cbdd77cf494c6c39` |
| `$OUT/cards/claims.tsv` | `55c81c2eb83b66bbedce13aa86083711cd1ecfcb3d06b6a38929db2a82d02d77` |
| `$OUT/cards/card-1.png` | `0912f0a4e7df39faa9a456cafb65bde10d778c6f33da38d55dc7e85577eb7f09` |
| `$OUT/cards/card-2.png` | `e87ff4728964406fb39190fd97ca28d9481fbb9cce9e33ab46ee1c024663dae2` |
| `$OUT/cards/card-3.png` | `16ab0ba3ed2f72bf3c5d086fb081ead715da617ffd2a191deb15e84b4ff9008e` |
| `$OUT/cards/card-4.png` | `c9ca503aba6d64932bc1036f1fe3dff3e03c4b3075352b7a4159776755eb29ac` |
| `$OUT/cards/card-5.png` | `585ee61d42e0289fa4dabacf89dbb3894f58f0b5a8fe9c4713232bfd7ecf733e` |

With another browser version or another build of the fonts the pixels may differ while the HTML, and so every string, stays the same:
compare the HTML first, then the pictures.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/white_house_people_cards/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/white_house_people_cards/check_figure.py" --data "$DATA" --control
```

The first prints one line per rule (the rules are written at the head of `check_figure.py`) and ends `CHECK PASS 273 elements`. The
second plants 41 faults in memory, one at a time (among them a quotation from outside its passage's quotation, a quotation across a
word the page prints struck through, a quotation that repeats an earlier card, a passage not of kind `said` drawn or counted as a
person's own words, a count made by rows instead of runs of words, a headline with "the White House" and no year, a name without its
table line and without a flag, a tag the quoted words do not name), each of which its own rule must report; it ends
`CONTROL PASS: 41 of 41 changes reported`.

## What the trial showed

`RUN.txt` is the record of the trial of this page's two blocks, run as written on a copy of this pack alone, placed at
`posted/white_house_people_cards/` in an otherwise empty folder, and on the data repository, read-only.
