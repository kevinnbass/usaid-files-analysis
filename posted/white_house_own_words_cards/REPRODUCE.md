# Reproducing the cards of the National Security Council staff's own words (5 cards)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as
`posted/white_house_own_words_cards/`) and the data repository (DATA, whose `usaid_files.sqlite` holds the page texts; its sha256 is in
the table of inputs below).

## What the figure shows

What National Security Council staff of 2021 to 2024 themselves wrote, in e-mails kept in USAID's files posted on usaid.gov as the
USAID Files. Card 1 is a roster, one row per e-mail, by date: the writer and the role the page prints, the writer's own words, in red a
company or body those words name, and to whom, the subject line and the file. Cards 2 to 5 give one scene each: the NSC staff's
e-mails of Sept. 12, 2022 and Oct. 4, 2022, USAID's notes of a meeting of May 24, 2023 with two guests from the White House and the
NSC, and the NSC staff's e-mail of Feb. 8, 2024 in the thread "Re: Anthropic".

Whose words: a quotation drawn as the NSC's own (red bar) is of a checked passage of kind `said` in an NSC staff member's e-mail. The
notes (card 4, striped) are what a note-taker recorded a person as saying, not a transcript. USAID's own words (grey bar) and the meeting
invitation (blue bar) are drawn as theirs. Where the line a reader needs is in no checked passage, the card says what the page says in
its own words, in a dashed grey box that says so (`data/card_words.tsv` gives the page's words).

Every quotation stands word for word in one of the checked passages in `data/rows.tsv` and on that passage's page. `data/rows.tsv`
holds every passage of kind `said` of the checked table of the White House passages (sha256 `1f021ea90542bc06c016b17e68b4786461dffb905f68c425c8b7f04eade9815a`),
with its run of words from the table of passage groups (sha256 `2ce8b9e5f37d3e91a5ec459b0a10c35168dff4ab59a4048f6829cf0b2e57874a`), and the three passages of other kinds
the cards draw. The counts on card 1 are counted by runs of words (column `run`), never by rows; e-mails are one per file and sent
line; `form` and `writer` are this pack's columns (an e-mail of an NSC staff member, the notes, a press article; the writer's surname).
Names and roles are as the page prints them; `data/people.tsv` gives, for each, the line of the names table (sha256
`e776fc6be1013ecbc2934e977e123fc7a00eaa33deaf81c86fad320276b0bd48`) it rests on, or, for 3 names that no line carries (Samantha Power, as the To line of the forward
prints the name, with no role; "Neal Mohan/Youtube" and "Dario Amodei/Anthropic", as p. 2 of "Re: Anthropic" prints them), the
ruling that passed each as drawn after the page was read (basis `RULED:`). 0 names wait for a ruling (`elements.tsv`,
column `waiting`, is empty).

The foot of card 1 says "21 passages of their words, each counted once". The count is made by runs of words, as above: the
e-mails of the NSC staff in `data/rows.tsv` hold 21 runs of words (column `run`) and 21 passages (column `passage`), and
no run of these words stands in two passages (a thread the files print twice would give one run two passages). So here the two
numbers are equal, and the foot may call them passages; `check_figure.py` (rule C) fails the foot if they ever differ.

Two quotations were read on the page image as well as in the text (p. 2 of "Re: Introduction" and p. 2 of the YouTube thread): the
words are exact.

## The pictures

Byte for byte the pictures the build writes, under the names this pack gives them; each is 3000 by 3000 pixels.

| file | build's name | sha256 | the card's headline |
|---|---|---|---|
| `white_house_own_words_card_01.png` | card-1.png | `f1e73a8ea0a5353efc2960fd8a98a181e0348c2f49dc9d17dd15963bbbd313b0` | National Security Council staff, 2021 to 2024, in their own e-mails: Ethiopia, Twitter, YouTube, Anthropic |
| `white_house_own_words_card_02.png` | card-2.png | `79e11829d44a4d53d40bac09f8d7552ab877c99ca5e7166b26ed91ab2d13fa65` | Sept. 2022, a National Security Council staffer to USAID: "Lorri, please make sure to include that in the updates tomorrow". "We have asked GEC et al to do the same." |
| `white_house_own_words_card_03.png` | card-3.png | `71ca2de9f8a469f81ca2c40f8fcf676a66e3ccf6aef4cb11e0f97536855b7547` | Oct. 2022: National Security Council staff send google.com addresses "a preliminary list of organizations affected by the demonetization in Russia" |
| `white_house_own_words_card_04.png` | card-4.png | `0a5ec0b36bb71f876745adbb12527fd3454b87b45a69c1b40d1b47313c7a6fa5` | May 2023, USAID's notes of its talk with two guests from the White House and the NSC: "We can't do this domestically." |
| `white_house_own_words_card_05.png` | card-5.png | `2eb498f97766ad3a2f4fdd43749911040e6a5f4f3cd6d20803ed822198d84c62` | Feb. 2024, in a thread with the subject "Re: Anthropic", a National Security Council staffer writes "good to go to get contacts", and "this is not a USG thing" |

## What is in this pack

| path | what it is |
|---|---|
| the 5 pictures | above |
| `elements.tsv` | every string drawn on the cards (228): `element`, `card`, `kind` (every quotation is kind `quote`), `text`, `claims` (the claims it rests on), `waiting` (a flag where a name rests on no line of the names table), `whose_words` (for a quotation: `nsc_staff_own_email`, `notes_of_a_meeting`, `usaid` or `invitation`) |
| `claims.tsv` | one line per claim (117): `id`, `kind`, `value`, `passage`, `document`, `page`, `where`, `printed_as`, `basis`; kinds: quote (Q), page words (W), the card's own words (K), date (D), title (T), name (N), role (R), count (C), fixed line (F) |
| `data/` | `rows.tsv` (the checked passages), `quotes.tsv` (every quotation and its passage), `dates.tsv` (every date, its date line as printed), `people.tsv` (every name and role, as printed, and its table line), `page_words.tsv` (subject lines, To lines and first lines, word for word from the page), `card_words.tsv` (what the page says where the cards use their own words), `cards.json` (the cards' specification) |
| `build/` | the card builder (`build_cards.py`), its fonts (`power_style.py`), the browser capture (`capture_cards.py`), `INPUTS.tsv` (every input with its sha256), `EXPECTED.sha256` (the 12 files the command below must write) |
| `check_figure.py` | checks every element against its claims, the passages and the page texts (Python only) |
| `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt` | the trial of this file's commands on a copy of this pack alone and on the data repository; the list of the pack's files; their sha256 |

## Inputs

| input | sha256 |
|---|---|
| `data/cards.json` (this pack) | `688c5afe56a9a3e1fcea20d9afd3c14d23715c102b956bd95d3598de1467b5b4` |
| `data/rows.tsv` (this pack) | `5f39d1a2e7fdd41b66df1d2a10258029ed4630d66e40dc741b80c6dca26c4113` |
| `data/quotes.tsv` (this pack) | `7f0d36211c0d5f408b526c1544157e7acf411c950fc7d52dd9666479cf018817` |
| `data/dates.tsv` (this pack) | `3d022bf5de8b2977bd60704c3b7bfef2fdcf930a934440b00316a18027c816cf` |
| `data/people.tsv` (this pack) | `b875b6e3eb3d78c5e3bfd3b5ac0c313452ffb1c71c39f62b0e2e88a00682ae49` |
| `data/page_words.tsv` (this pack) | `6bb82d74c7edc0164fa636165d2c1b38b9750fbd955b958fee78d8b57801f110` |
| `data/card_words.tsv` (this pack) | `19948edad7822fe8f846974f8027936e60008fbd28bd8ab04bbe8ff27879f889` |
| `build/build_cards.py` (this pack) | `7dc7d5231cf4aa12aae831941c5794638645660b484ff1e7c959c58b3866fc2b` |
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
python3 -I -B "$ANALYSIS/posted/white_house_own_words_cards/build/build_cards.py" --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/white_house_own_words_cards/build/EXPECTED.sha256")
for i in 1 2 3 4 5; do cp "$OUT/cards/card-$i.png" "$OUT/white_house_own_words_card_0$i.png"; done
for i in 1 2 3 4 5; do cmp "$OUT/cards/card-$i.png" "$ANALYSIS/posted/white_house_own_words_cards/white_house_own_words_card_0$i.png"; done
```

The `cp` line gives, at the top of `$OUT`, every picture under the name this pack gives it, byte for byte the build's own; the `cmp`
line compares the build's own output files under `$OUT/cards/`, not those copies.

`sha256sum -c` compares the 12 files `build/EXPECTED.sha256` lists (every file the builder writes but `BUILD.txt`, which names
the browser); `cmp` compares each picture with this pack's. Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `7fcac3e450230e2c56cdde833cdfbb70cf0327df58adc42b66eafd6e2e97819a` |
| `$OUT/cards/card-2.html` | `efa1ff40f05b196b5a4162362f22f00f6a8b80d46506a27499ec3ce9b6bba65e` |
| `$OUT/cards/card-3.html` | `74523efd7cc010236d80afe4170f1bb223a8db00c7ca20501f4c88a912a030b8` |
| `$OUT/cards/card-4.html` | `5844ab010dd3f6535cb5635a0c6714be16529e02224b299d00683e768b249a0d` |
| `$OUT/cards/card-5.html` | `a86cf65f4fc7621ee1af26556092daa7e3f16975d7bb50776a9f21ad0133aa48` |
| `$OUT/cards/elements.tsv` | `d2bdf65476d0c6dfa4caafd450ab3b8917f5feeb2e9e1f05080eccb7473d7b7e` |
| `$OUT/cards/claims.tsv` | `98a20e3d264457503cb4ceeac9421050c68ee9b57d74ddea9ceedf102f69e332` |
| `$OUT/cards/card-1.png` | `f1e73a8ea0a5353efc2960fd8a98a181e0348c2f49dc9d17dd15963bbbd313b0` |
| `$OUT/cards/card-2.png` | `79e11829d44a4d53d40bac09f8d7552ab877c99ca5e7166b26ed91ab2d13fa65` |
| `$OUT/cards/card-3.png` | `71ca2de9f8a469f81ca2c40f8fcf676a66e3ccf6aef4cb11e0f97536855b7547` |
| `$OUT/cards/card-4.png` | `0a5ec0b36bb71f876745adbb12527fd3454b87b45a69c1b40d1b47313c7a6fa5` |
| `$OUT/cards/card-5.png` | `2eb498f97766ad3a2f4fdd43749911040e6a5f4f3cd6d20803ed822198d84c62` |

With another browser version or another build of the fonts the pixels may differ while the HTML, and so every string, stays the same:
compare the HTML first, then the pictures.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/white_house_own_words_cards/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/white_house_own_words_cards/check_figure.py" --data "$DATA" --control
```

The first prints one line per rule (the rules are written at the head of `check_figure.py`) and ends `CHECK PASS 228 elements`. The
second plants 33 faults in memory, one at a time (among them a quotation from outside its passage's quotation, a passage not of kind
`said` drawn as the NSC's own words, a count made by rows instead of runs of words, a headline with "the White House" and no year, a
name without its table line and without a flag, a company tag the quoted words do not name), each of which its own rule must report;
it ends `CONTROL PASS: 33 of 33 changes reported`.

## What the trial showed

`RUN.txt` is the record of the trial of this page's two blocks, run as written on a copy of this pack alone, placed at
`posted/white_house_own_words_cards/` in an otherwise empty folder, and on the data repository, read-only.
