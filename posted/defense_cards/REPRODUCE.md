# Reproducing the cards on USAID and the Defense Department, 2021 to 2024 (5 cards)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as `posted/defense_cards/`) and the
data repository (DATA, whose `usaid_files.sqlite` holds the page texts).

## What the figure shows

What USAID's own files, posted on usaid.gov as the USAID Files, print about USAID and the Defense Department, December 2021 to
November 2024. Card 1: eight files in the order written, each with the date its page prints, who wrote it and the words. Card 2: the
e-mail of May 11, 2022 in which USAID's CMC Director welcomes a new colleague ("We run the USAID relationship with DOD"), and its forward
the same day. Card 3: a chat between two USAID officials of Dec. 17, 2021, message by message. Card 4: a chat between two USAID officials
of March 29, 2022, message by message. Card 5: the paper of Oct. 31, 2022 answering the Administrator's questions, and two later files
that speak of a trip to Tampa. Cards 2 to 5 end on a box of what the pages do not show, in the words of the keepers' reading of these
pages. `LIMITS.md`: USAID's own line against the comparison, quoted whole.

## What the cards count

Nothing but the number of files posted (the foot). No count by agency, kind or year and no share: the cards quote 14 checked
passages and draw each as the words it is (a chat, an e-mail, a paper, a goal brainstorm, a due-out of a trip report, drafted content).

## Quotations, names, and the cards' own words

Every quotation stands word for word inside one checked passage (`data/rows.tsv`), inside one piece of `drawn_as` where the passage has one,
and on that passage's page; or it is words of a page in no passage (`data/page_words.tsv`), read on the page by the keepers of the data, and
checked on its page. `whose_words` in `elements.tsv` says whose: a USAID official's chat message (`usaid_chat`), a USAID official's e-mail
(`usaid_email`), a USAID paper for the Administrator (`usaid_memo`), a working group's goal brainstorm (`usaid_brainstorm`), a due-out of a
trip report (`usaid_report`), content drafted for the Administrator and due (`usaid_draft`), meeting notes (`usaid_notes`), talking points
(`usaid_tp`). Plain lines without quotation marks are the cards' own words: `data/card_words.tsv` gives what the page prints. Names and
roles: `data/people.tsv`, with the line of the names table, the checked row or the page each rests on. The letters SOLIC, DTRA, SP and RIG
stand as the pages print them, unglossed: no page that prints them spells them out. Rows held or waiting for their page image
(`data/held_waiting.tsv`) are never drawn. Where a quotation stops inside its sentence the card goes on with the sentence's next words
or says that the sentence goes on; the row of the CMC Director's e-mail is never drawn ending "in this". The sentence of that e-mail is drawn whole on card 2 as one claim of page words: the page's text breaks its line after
"technology/", and page words, never a row's quotation, are looked for once more with every line that ends in a slash joined to the next
line without a space (`check_figure.py` prints such a find as a note; its control turns one word of the sentence and must fail).

`data/rows.tsv` is the checked table (sha256 `828118b3bed9d66ab1bbda2397b13c37186ec19179c978d9afada182bee90b56`, 254 rows) joined to its passage groups (sha256
`b4d275e5489a38ac54dfda62790f53e4d8348bb1472356c0540e14368a62273e`); `whose` is this pack's column. It holds 251 rows: the rows the keepers of the data hold
(their table of held rows) are left out of it, and `data/held_waiting.tsv` keeps them with the rows waiting for their page image.
`data/released_rows.tsv` is empty: no card quotes a row of the published data release.

## The pictures

| file | build's name | sha256 | headline |
|---|---|---|---|
| `defense_card_01.png` | card-1.png | `2a587b80b12616f54a62ae2ec7d1b4c30b7af3c1e0079888afe63cb1dda60d2c` | In 2022 USAID's CMC Director wrote to a new colleague: "We run the USAID relationship with DOD" |
| `defense_card_02.png` | card-2.png | `b2b9b66a2d12b7dfa9bd6476952ba8f23e54b30bd85a67c8004a12ad99a7e12e` | 2022, USAID's CMC Director to a new colleague: "We run the USAID relationship with DOD and our folks in DC, the Pentagon, and at each of the COCOMs are working on USAID and DOD interests in this disinformation/technology/security/governance space every day." |
| `defense_card_03.png` | card-3.png | `1cfbe9478d03f6f9141a73b7b5b001a50e519ecf2f6de6586fd92fb3092ac163` | 2021, in a chat between two USAID officials: "SP apparently will go to SOCOM in Feb/March and wants a memo on our mis/dis/mal info work" |
| `defense_card_04.png` | card-4.png | `5f07429b84994c4e7d98ea02105c0ecef55303f9a04b4faef406ce9de083bb99` | 2022, in a chat between two USAID officials: "I have reservations with given the DoD carte blanch to do what they're doing", then "giving*" |
| `defense_card_05.png` | card-5.png | `daa4c9772735524bcc8f19cfafbcb9c8cf63beed7c1c5193a8f98e1b89e3c252` | 2022, a USAID paper for the Administrator: "Vera is planning to visit USSOCOM in the new year to best synergize our efforts" |

## Files

`elements.tsv`: every string drawn (198). `claims.tsv`: what each rests on (127). `data/`: the inputs. `build/`: the builder, its fonts, the browser capture, `INPUTS.tsv`, `EXPECTED.sha256`.
`check_figure.py`: checks every element. `LIMITS.md`: USAID's own line against the comparison, quoted whole. `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt`: the trial, the list of files, their sha256.

## Inputs

| input | sha256 |
|---|---|
| `data/cards.json` (this pack) | `49b673649092b1cfdee871190040cd5160764f604bc79855ba7dca75a53642bd` |
| `data/rows.tsv` (this pack) | `5bf683f1a91eb1be60d3e28eebe68f4f2a9b5299bdbadc0b118557b831523c93` |
| `data/quotes.tsv` (this pack) | `ee47f2c8f63f4713a7c9867c599f11bd6248e60e66db2076b99e9182992a293b` |
| `data/dates.tsv` (this pack) | `52d85b4ac4b08f304c022f8a63c08e28e8799949af8ee1f0cff2383932938089` |
| `data/people.tsv` (this pack) | `b034ed297789f3f357f8353d78fb11eb56db81ce35dbcb806d8551c8aae7af4b` |
| `data/page_words.tsv` (this pack) | `6696396ea3aa02c9daa308d55b78c2b5939d65a3073c037e48226a3de48679c5` |
| `data/released_rows.tsv` (this pack) | `4d51110f129ba1f182c299b504802a965e0f4f33453931a61c5ebed09f19cb85` |
| `data/card_words.tsv` (this pack) | `d8fa54bf298b09774a550e7860f466d60ca7a604a56ce1b7441793d23fdee039` |
| `data/earlier_cards.tsv` (this pack) | `0c76dc545ce37d24ae41f85857dd5a9d0d9413500fc18135c7e30f1b09680cc2` |
| `data/held_waiting.tsv` (this pack) | `07a75cd6c3ee0a6ac2d4b083bc3aad6820ceb3140a210c1b25fefc30adac94bf` |
| `build/build_cards.py` (this pack) | `65dc65ecb06e8b92c60772f59368e92f4de31e929b5adbba97e2565a7e22479c` |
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
python3 -I -B "$ANALYSIS/posted/defense_cards/build/build_cards.py" --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/defense_cards/build/EXPECTED.sha256")
for i in 1 2 3 4 5; do cp "$OUT/cards/card-$i.png" "$OUT/defense_card_0$i.png"; done
for i in 1 2 3 4 5; do cmp "$OUT/cards/card-$i.png" "$ANALYSIS/posted/defense_cards/defense_card_0$i.png"; done
```

Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `3aa3355d204432b88a8742e26d6277a1305108ce6a67082d3f32f8f796c46015` |
| `$OUT/cards/card-2.html` | `985bd112a5c75ee39601feb959395f3d177f8ef79371b40012458fd633ae2a46` |
| `$OUT/cards/card-3.html` | `217a1c0b66781481f2189bcdd347e6ae0bfdbc155fc89ca1968f0d298974290d` |
| `$OUT/cards/card-4.html` | `09f43d7bbd92d70bb86891b6ecfec295c21402906d90cdc3ad1a6d3f98e9b8fb` |
| `$OUT/cards/card-5.html` | `9e0d775bd4d875d133b01ccc4474cfccadb3f554b0a2ee0efca900ce8ba8bd1a` |
| `$OUT/cards/elements.tsv` | `742a8ec78990804feeb4a1f8ddeb6307db73336b5d1d32d6e67298197ed19278` |
| `$OUT/cards/claims.tsv` | `6edbbe392b54a8c90a690143902e839770ac83554cee2342ba700c57f2704ba1` |
| `$OUT/cards/card-1.png` | `2a587b80b12616f54a62ae2ec7d1b4c30b7af3c1e0079888afe63cb1dda60d2c` |
| `$OUT/cards/card-2.png` | `b2b9b66a2d12b7dfa9bd6476952ba8f23e54b30bd85a67c8004a12ad99a7e12e` |
| `$OUT/cards/card-3.png` | `1cfbe9478d03f6f9141a73b7b5b001a50e519ecf2f6de6586fd92fb3092ac163` |
| `$OUT/cards/card-4.png` | `5f07429b84994c4e7d98ea02105c0ecef55303f9a04b4faef406ce9de083bb99` |
| `$OUT/cards/card-5.png` | `daa4c9772735524bcc8f19cfafbcb9c8cf63beed7c1c5193a8f98e1b89e3c252` |

With another browser or font build the pixels may differ while the HTML, and so every string, stays the same: compare the HTML first.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/defense_cards/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/defense_cards/check_figure.py" --data "$DATA" --control
```

The first ends `CHECK PASS 198 elements`. The second plants 65 faults in memory, one at a time, each of which its own rule must report; it ends `CONTROL PASS: 65 of 65 changes reported`.

## What the trial showed

`RUN.txt`: the two blocks above run as written on a copy of this pack alone, placed at `posted/defense_cards/` in an otherwise empty folder, and on the data repository, read-only.
