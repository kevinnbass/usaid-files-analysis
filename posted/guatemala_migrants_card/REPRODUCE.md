# Reproducing the card on USAID/Guatemala, Meta and migrants, 2021 to 2024 (1 card)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as `posted/guatemala_migrants_card/`) and the
data repository (DATA, whose `usaid_files.sqlite` holds the page texts).

## What the figure shows

Five lines from four files usaid.gov posted as the USAID Files, each in the pages' own words, with who wrote, what kind of paper it is, and
the file and page, set in the order of the days the pages print:
- March 20, 2021: an e-mail of Anupama Rajaraman, Mission Director, USAID/Guatemala, to an fb.com address, on two Facebook groups it links. It
  calls itself informal: "I have an informal inquiry for FB." and "I'm curious (again this is not a formal question from the U.S. Government) if
  FB has policies governing groups like these." The file is one page; it holds no answer from Facebook (Question regarding Facebook Groups that
  Target Migrants, p. 1).
- No date: a one-page list headed "Asks for Meta from USAID/Guate/DGO & MO". It prints no date, no writer and no addressee, and no page in the
  files shows it sent. From it: the item on caravans, whole, in red (the card's one red element), and the question on a process "for canceling
  facebook pages used to promote coyote services or fake work visas" (Asks for Meta from USAID Guate DGO & MO, p. 1).
- 2023: a USAID draft with reviewers' comments in its margins, whose note signed Vera plans a meeting with Meta; its list carries the same item
  on caravans, word for word (USAID Meta engagement, p. 1).
- Sept. 7, 2023 (the page prints 9/7/23): notes of a group meeting in the same draft: "Exercise additional caution if talking to social companies
  about their content moderation" and "Make it clear that it's a referral and not something else; we don't want to cross the line into a
  directive" (USAID Meta engagement, pp. 13-14).
- April 9, 2024: a USAID briefer for the meeting of LAC/ DAA Mileydi Guilarte with Meta: "Per GC guidance, this meeting should not discuss specific
  Meta content or posts." in large type, and the next sentence; the same briefer names "the office of the General Counsel (GC)" on p. 6 (04 09 24
  Briefer for DAA Guilarte Meeting with Meta CAM, pp. 1 and 6).
Every line is words written at USAID. A grey or red date box marks what was asked and planned, a green one USAID's own caution. The card counts
nothing.

## Quotations, names, and the card's own words

Every quotation stands word for word inside one checked passage (`data/rows.tsv`: M-2530, M-2531, M-3133, M-0540, M-0537, M-2130, M-2209, M-2211,
M-2365) and on that passage's page. The quotations of each passage, in page order, give it whole, but for the words `data/drawn_in_part.tsv` names
for six passages (the heading of the list's first section after the list's heading; the sentence after the question on coyote services; the
list number "iii." before the item in the draft; the other lines of the notes of Sept. 7, 2023; the sentence after the two drawn from the
briefer): `check_figure.py`, rule W. `whose_words` in `elements.tsv`: `usaid_email`, `usaid_list`, `usaid_draft`, `usaid_notes` or
`usaid_briefer`. Every quotation stands in the text layer of its page; the pages were rendered from the original files and viewed: every
quotation drawn stands in dark type, in one writer's text.

Names and titles: `data/people.tsv`. Anupama Rajaraman: the name as the e-mail's head prints it, the title as its signature prints it ("Anu
Rajaraman", "Mission Director", "USAID/Guatemala"). Vera: the note on p. 1 of the draft ends "Sincerely, Vera"; the file prints no surname and the
card adds none. Mileydi Guilarte: the name as the briefer's heading prints it, "LAC/ DAA Mileydi Guilarte’s Participation in a Meeting with Meta".
The letters DGO, MO, LAC/ DAA and GC are printed as the pages print them and the card glosses none of them, but for GC, which p. 6 of the same
briefer spells out ("the office of the General Counsel (GC)"); the card says so in a line of its own with the page. The fb.com addressee's name
is not printed in the file and is not drawn. Plain lines without quotation marks are the card's own words: `data/card_words.tsv` gives what the
page prints behind each, or the search behind a line that says what no page shows. Two date boxes are the card's own words: "No date" (the list
prints no day) and "2023" (the draft prints "9/7/23" for its notes on p. 13, and plans a meeting with Meta "(aiming the last week of
September)" on p. 1). The day of Sept. 7, 2023 is a claim of kind `date_numeric`: its page prints it as 9/7/23 (month/day/year).

`data/rows.tsv` holds the nine rows of the checked table (sha256 `4ce806364d6ee28a81383631d0de2dfbe94a3d96784c2268beb7f9361addb78f`) with their passage groups (sha256
`97701807d6dffe91fdd3fb7ac4105d2592018221b69852cb50fc59f1ce269b8a`); `whose` is this pack's column. None carries a `drawn_as`; none has a line in the table of struck
words.

## Limits

- The e-mail of March 20, 2021 calls itself "an informal inquiry" and says "(again this is not a formal question from the U.S. Government)". It
  asks "if FB has policies governing groups like these". It does not ask in words that anything be removed. The card draws both sentences whole.
- The e-mail's reason, in its own words (not drawn): the groups "encourage illicit activities -- specifically human smuggling and trafficking,
  on the part of "coyotes" and transnational criminal groups" and "place vulnerable migrants at risk of exploitation and violence." The e-mail
  does not say who posts in the two groups or from where; the card does not either, and does not draw their addresses.
- The list prints no date, no writer and no addressee, and no page in the files shows it sent or put to Meta, or Meta's answer to it. A search of
  the text of all 3,315 pages of the 459 files: "caravan" on 4 pages in 3 files (publication-093 p. 1, publication-132 p. 1, publication-247 pp. 1
  and 9); "coyote" on 5 pages in 4 files (publication-083 p. 7, publication-093 p. 1, publication-132 p. 1, publication-247 pp. 1 and 9), none of
  them Meta's words; "scam account" and "fake work visa" on publication-093 p. 1 alone; "Shiva" and the two group addresses on publication-132 p. 1
  alone (control: "Guatemala" on 71 pages in 41 files; a made-up word on none).
- The 2023 file is called a draft on its reviewers' comments ("Commented [1]:" on p. 1); its heading "DRAFT PREDECISIONAL" is printed struck through on every page and is not drawn. Whether the meeting with Meta planned for "the last week of September" took place,
  and what was said there, was not searched; the card says neither.
- No line of the card's own says that USAID asked Meta to remove the two groups, that Meta removed anything, that the list was sent, or that the
  September meeting took place: `check_figure.py`, rule X.
- USAID's own caution stands on the card, not only here: the notes of Sept. 7, 2023 and the GC guidance of April 9, 2024 (rule CAU).

## The picture

| file | build's name | sha256 | headline |
|---|---|---|---|
| `guatemala_migrants_card_01.png` | card-1.png | `6f4a73f618d0c20f4214ab1652f1e210df67c4bf6e0cccde3c50b106f54c52ab` | Migrant caravans on a list of asks for Meta, and the line USAID's own General Counsel drew |

## Files

`elements.tsv`: every string drawn (39). `claims.tsv`: what each rests on (36). `data/`: the inputs. `data/drawn_in_part.tsv`: the
six passages drawn in part, and the words each leaves out. `build/`: the builder, its fonts, the browser capture, `INPUTS.tsv`, `EXPECTED.sha256`.
`check_figure.py`: checks every element. `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt`: the trial, the list of files, their sha256.

## Inputs

| input | sha256 |
|---|---|
| `data/cards.json` (this pack) | `33e3210928533e44d7199ba2365fb1597a4e9e3bac0d7b3e5824d8fb5e61657f` |
| `data/rows.tsv` (this pack) | `60b26a831b1958d859940c3804ae3e726cfd14b16d95383b126ff6808a3cfdae` |
| `data/quotes.tsv` (this pack) | `493551b5a4136a9d607601d7fdbf7691ae8cdbcdd2958ee9054f12b9f68ad19d` |
| `data/dates.tsv` (this pack) | `d41ed6c7fe0b5cb99fec78d68cc69f0e7ec2bf8e0eb228e9bfbe2b4d556179e7` |
| `data/people.tsv` (this pack) | `88da1f8dc9645b2617ad3db34708ef228dbee00cee0be7d8a7aff9ab8e0e5a00` |
| `data/page_words.tsv` (this pack) | `be1a875da9ab6de81e94a1ebd8ac117ad9279ac6aa996d12a6d5d460c5bf746f` |
| `data/released_rows.tsv` (this pack) | `4d51110f129ba1f182c299b504802a965e0f4f33453931a61c5ebed09f19cb85` |
| `data/card_words.tsv` (this pack) | `d322d11a90a17eb5782caec569ba4c66c18e81d015b4f5aa7ede112be14e1a1d` |
| `data/drawn_in_part.tsv` (this pack) | `84a7f97dade2dc388f5582ca3c69a1713775d84faaf2c2c001b5f7698f6f92d5` |
| `build/build_cards.py` (this pack) | `0e8859053789ea8e6dc37651a54cb73d825aba6856936aa2d0fa50d2f650fe06` |
| `build/power_style.py` (this pack) | `5f22510a624210c0854bbe660d4113d4e8618fa879918650c77d32647cd263b8` |
| `build/capture_cards.py` (this pack) | `7517e1d69b4506dc505d3f081890117ac2b1776a8d7d64a948db6ca747608d7b` |
| DATA's `usaid_files.sqlite`, opened read-only | `4d2ed40a8c3f149838761dcf08932ca8871b07ef1a2aff4637ca52f14281c36d` |

## Software

- Python 3 (tested: 3.14.4) with playwright 1.62.0; `check_figure.py` needs Python alone.
- Google Chrome 158.0.8127.88 (`--browser chrome`). HOME must be writable.
- Fonts of the Debian and Ubuntu packages `fonts-inter` and `fonts-noto-core`.

## The command

Set ANALYSIS, DATA and OUT (a folder that does not exist yet), with a `python3` on PATH that has the packages above:

```sh
python3 -I -B "$ANALYSIS/posted/guatemala_migrants_card/build/build_cards.py" --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/guatemala_migrants_card/build/EXPECTED.sha256")
cp "$OUT/cards/card-1.png" "$OUT/guatemala_migrants_card_01.png"
cmp "$OUT/cards/card-1.png" "$ANALYSIS/posted/guatemala_migrants_card/guatemala_migrants_card_01.png"
```

Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `22573ac0c5f1fb56d673cec1596d6071ff6747e9321d35c3544f381b22c10ae6` |
| `$OUT/cards/elements.tsv` | `bb67e4d46a522d570479055904ab52497d49d7fbf35d8015bda7558567f43860` |
| `$OUT/cards/claims.tsv` | `046878e8174f78ed7eec9b6336453695a1cb2e5f30bc8f281dacb628ae42b455` |
| `$OUT/cards/card-1.png` | `6f4a73f618d0c20f4214ab1652f1e210df67c4bf6e0cccde3c50b106f54c52ab` |

With another browser or font build the pixels may differ while the HTML, and so every string, stays the same: compare the HTML first.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/guatemala_migrants_card/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/guatemala_migrants_card/check_figure.py" --data "$DATA" --control
```

The first ends `CHECK PASS 39 elements`. The second plants 32 faults in memory, one at a time, each of which its own rule must report; it ends `CONTROL PASS: 32 of 32 changes reported`.

## What the trial showed

`RUN.txt`: the two blocks above run as written on a copy of this pack alone, placed at `posted/guatemala_migrants_card/` in an otherwise empty folder, and on the data repository, read-only.
