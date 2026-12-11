# Reproducing the card on a USAID notes file: the list headed "HYGIENE" and what the same notes say USAID may not do (1 card)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as `posted/hygiene_notes_card/`) and the
data repository (DATA, whose `usaid_files.sqlite` holds the page texts).

## What the figure shows

One file usaid.gov posted as the USAID Files, "Injunction and Content Moderation Talking points for the committee folks" (19 pages): a
notes file, pieces one under another, each under its own heading. The card sets four pieces of it in rows. At the left of each row, what
kind of paper the piece is; then whose words they are where the page prints it; then the page's words; then the file and pages.
- A list headed "HYGIENE" (p. 19; the notes, writer not printed): "Only write things that pass the Washington Post Test" (in red, the
  card's one red element), "If in doubt, pick up the phone." and "Be precise about language. Avoid language that might raise red flags
  (e.g., influence, change, shape)"; and, a few lines above the list, "The oversight request from Jordan has been picked up by the
  Washington Post (9/23 article) and a few other news outlets."
- A lawyer's notes for a presentation (pp. 6-7), introduced in the first person on p. 7 ("My name is Chioma Ayogu. I am the acting
  Assistant General Counsel for Africa."): "Keep it factual. Keep it out of the Washington Post.", "Write emails and gchats as if you
  expect them to get FOIA'd or requested by the Hill." and the sentence after it, "Remember there are some exceptions, but the default is
  disclosure."
- Talking points under the heading "Talking points for the committee folks" (pp. 16-17; writer not printed): "In short, USAID should
  continue to exercise appropriate caution in how it engages with tech companies. Put your FOIA+ or litigation lens on."
- What the same presentation notes say USAID may not do (p. 6): "Due to first amendment legal considerations, any USAID work in this
  space must be viewpoint neutral." and "People are allowed to say bad things about USAID and its work."
The card counts nothing.

## Quotations, names, and the card's own words

Every quotation stands character for character inside one line of `data/lines.tsv` (the line as the check of this file prints it, or
page words read for this card) and on that line's page; `check_figure.py`, rules Q1 and Q2. None of the card's quotations is a row of the
checked passages table (`data/rows.tsv` is empty for this card): each stands on a page of the file's text layer, found there by script.
A line drawn in part leaves out only the words `data/drawn_in_part.tsv` names (the viewpoint sentence is the first of two sentences of its
bullet). `whose_words` in `elements.tsv`: `presentation_notes_chioma_ayogu` for the lines of the two presentations (pp. 4 to 8), and
`notes_writer_not_printed` for the rest. The page's own curved apostrophe stays inside a quotation as the page prints it ("FOIA’d").

The name and title: `data/people.tsv`, both from p. 7, where the notes introduce the speaker in the first person; p. 4 (an image page,
under "July 23 Presentation") prints the same two sentences. Plain lines without
quotation marks are the card's own words: `data/card_words.tsv` gives what the pages print behind each.

## Limits

- It is a notes file. No page shows which lines were spoken or sent. The file has no author line and no date of its own; its pieces
  speak of court orders of July and September 2023, and p. 10 prints "On June 26, 2024 the Supreme Court issued its decision in Murthy
  v. Missouri". The two presentations ("July 23 Presentation", p. 4; "July 8 Presentation", p. 7) print no year; the card puts none on
  them.
- The lines on records are advice for records that will be disclosed, in the notes' own words: after "Write emails and gchats as if you
  expect them to get FOIA'd or requested by the Hill." stands "Remember there are some exceptions, but the default is disclosure." (p. 7),
  and the card draws both. No line of the file tells anyone to destroy or withhold a record. The same list headed "HYGIENE" also prints
  "Gossip, angry comments, profanity, and other unprofessional statements generally WILL be disclosed." and "The fact that the release of a
  record would be personally embarrassing is not grounds to not disclose." (p. 19); the card does not draw them.
- The same notes say what USAID may not do: "Due to first amendment legal considerations, any USAID work in this space must be viewpoint
  neutral." (p. 6; again on pp. 8 and 12), drawn on the card; "The guiding principle is that USAID cannot tell social media and tech
  companies what to do or how to spend their money" (p. 6), and "Due to these sensitivities, USAID should redirect or table any
  discussions of specific content moderation requests or about account suspensions or terminations." (p. 19), not drawn.
- Pages 4 and 5 show tracked changes and p. 1 is a draft with comments in its margin: the card draws nothing from pp. 1 to 5. Page 10
  holds pasted paragraphs of writers the page does not name; the card draws nothing from it. Page 16 prints a date for the injunction
  that the card does not print.
- The card says neither what Chairman Jordan's letter asked nor what USAID answered beyond the notes' words; it draws one line on the
  request, as the notes print it.

## The picture

| file | build's name | sha256 | headline |
|---|---|---|---|
| `hygiene_notes_card_01.png` | card-1.png | `f1d9a525b4222cc0d2abce87548ac121aa1a28d863e8129efccd3c9b28e86518` | The "Washington Post Test": what a USAID notes file says about writing things down |

## Files

`elements.tsv`: every string drawn (29). `claims.tsv`: what each rests on (28). `data/`: the inputs. `build/`: the
builder, its fonts, the browser capture, `INPUTS.tsv`, `EXPECTED.sha256`. `check_figure.py`: checks every element. `RUN.txt`,
`PACK.tsv`, `SHA256SUMS.txt`: the trial, the list of files, their sha256.

## Inputs

| input | sha256 |
|---|---|
| `data/cards.json` (this pack) | `cd8cb993c60572209cd404c2604aa59b1ed2770735ae5b78f297ba003ce5f549` |
| `data/lines.tsv` (this pack) | `07bd4864c0338b3bfe8a34c46aa790dde66079a990524425552a0ffe648b9e2a` |
| `data/quotes.tsv` (this pack) | `15bd1919e44eb9e4bc7c5dd3cb13c95d3d7089e5f246d87853cd670c1ac5f102` |
| `data/rows.tsv` (this pack) | `f25c971fb5110747b7cb4a32b2f5a296bc09e88055d527e8c59982fad54213aa` |
| `data/people.tsv` (this pack) | `41b37d70b5410ad20c673866468f562ec7d344d3c449d8d0dd02e1192b933d5b` |
| `data/page_words.tsv` (this pack) | `0ec232b5a018aa3a5924a960968ab291285f6db9a67f6512bfe4e98a3cca1af4` |
| `data/card_words.tsv` (this pack) | `bd814c7ba226c1f3bf786c34d4c01b7ffdc6dbc2a7f563922e86b746ec3bdc13` |
| `data/drawn_in_part.tsv` (this pack) | `de22af88d196b0688107a3781d4411d654a3ad884762513a8a4a2cc8f8df95f4` |
| `build/build_cards.py` (this pack) | `296340cad525d1067e41eb6c8480a24480ab92044d0b2ec0d70fad93cf99dc7a` |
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
python3 -I -B "$ANALYSIS/posted/hygiene_notes_card/build/build_cards.py" --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/hygiene_notes_card/build/EXPECTED.sha256")
cp "$OUT/cards/card-1.png" "$OUT/hygiene_notes_card_01.png"
cmp "$OUT/cards/card-1.png" "$ANALYSIS/posted/hygiene_notes_card/hygiene_notes_card_01.png"
```

Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `39dd8a7a6f30e53426003df6e65f87400031a7580d3ec6ba66221db1f630c58e` |
| `$OUT/cards/elements.tsv` | `842b8440f00ad15fcb41111266cd22c9477f70a5401e8de868412bea666ed61b` |
| `$OUT/cards/claims.tsv` | `d24a4c737e37c645eaa4c8314f0522e8b93e8f33e556d85b5cc5c1870636ae75` |
| `$OUT/cards/card-1.png` | `f1d9a525b4222cc0d2abce87548ac121aa1a28d863e8129efccd3c9b28e86518` |

With another browser or font build the pixels may differ while the HTML, and so every string, stays the same: compare the HTML first.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/hygiene_notes_card/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/hygiene_notes_card/check_figure.py" --data "$DATA" --control
```

The first ends `CHECK PASS 29 elements`. The second plants 24 faults in memory, one at a time, each of which its own rule must report; it ends `CONTROL PASS: 24 of 24 changes reported`.

## What the trial showed

`RUN.txt`: the two blocks above run as written on a copy of this pack alone, placed at `posted/hygiene_notes_card/` in an otherwise empty folder, and on the data repository, read-only.
