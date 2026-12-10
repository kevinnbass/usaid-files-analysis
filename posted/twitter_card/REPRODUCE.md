# Reproducing the cards on Twitter in two of the files usaid.gov posted (2 cards)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as `posted/twitter_card/`) and the
data repository (DATA, whose `usaid_files.sqlite` holds the page texts).

## What the figure shows

Two files usaid.gov posted as the USAID Files, each of which speaks of Twitter. First, a readout of a briefing by Alphabet dated December 7, 2022
(publication-085; the file prints no writer): who attended as its first page lists it, and Google's remark on Twitter on p. 4, whole, its
condition kept. Second, an undated USAID draft, "IIR Mission Guidance: Trust and Safety Section (Draft)" (batch-2-068): its one sentence on Twitter
and the sentence after it, whole, and a line of p. 3 on a case "currently pending". Last, in the card's own words, what the pages do not show.
Card 2 shows the same two files and card 1's quotations but one, in another order: Google's remark first, as its headline, its condition kept
(the readout of December 7, 2022 and who attended above it); then the readout's other sentences on Twitter; then the draft's sentence under a
label that says whose words they are, without the draft's next sentence ("Since then, ..."), which card 1 draws; last the same lines of what
the pages do not show. Every quotation on card 2 is one card 1 draws; every other line is a line of card 1, word for word, or one of three lines of the card's own words marked `card 2` in `data/card_words.tsv`
(column `new_for`), each with what the page prints behind it. The cards count nothing.

## Quotations, names, and the card's own words

Every quotation stands word for word inside one checked passage (`data/rows.tsv`: M-0454, M-0049) and on that passage's page; on each card, together, in page order,
the quotations of each passage give it whole (for the draft, with the page's own word "until" between two of them; for the remark, the card's
"it goes on" between its condition and what follows from it). `whose_words` in `elements.tsv`: `readout` (Google's words as the readout gives them)
or `usaid_draft`. One passage is drawn in part, and the data says so: on card 2 the draft's passage stops before its next sentence ("Since then,
civil society groups ..."), which card 1 draws and which follows on the page with nothing between; `data/drawn_in_part.tsv` names that sentence, and for
that card and that passage alone the rule that a passage is drawn whole reads: whole but for that sentence, its last, which is never drawn on the
card without the first (`check_figure.py`, rule W). The words of the file's head and of the draft's p. 3 stand in no passage: `data/page_words.tsv`, each on its page. Plain lines without
quotation marks are the card's own words: `data/card_words.tsv` gives what the page prints, or the search behind a line that says what no page shows.
The day Oct. 27, 2022 is not from the USAID files: it is the day Twitter's Form 8-K, filed Oct. 31, 2022, gives for the close of its merger, and the card
says so. The filing is saved whole in this pack: `data/outside_sources/twitter_inc_form_8k_filed_20221031__accession_0001193125-22-272772__d411753d8k.htm` (sha256 `2edd5ce49d2e237a12d44c95e547a203a9e1d88e4410add76679762bdcf7fc3e`), from
https://www.sec.gov/Archives/edgar/data/1418091/000119312522272772/d411753d8k.htm (filer Twitter, Inc., CIK 1418091; form 8-K; filed 2022-10-31; accession number 0001193125-22-272772; saved 2026-12-10).
`data/outside_sources.tsv` gives its row, with the sentences the card rests on, each found word for word in the saved file by `check_figure.py`
(rule O). The day of the close and the name of the buyer are from this filing and from no USAID file: it prints "On October 27, 2022, pursuant to the terms of the Merger Agreement, the Merger was consummated." and
"Parent is majority-owned and controlled by Mr. Musk.", and names the parties to the merger agreement as "X Holdings I, Inc." and "Elon R. Musk". The filing does not print the day it was
filed; that day is from EDGAR's list of the filer's filings, saved whole beside it as `data/outside_sources/edgar_list_of_filings__submissions_CIK0001418091.json` (sha256 `f6e9ad9b9e8c9bd99e6971d9444bfcc57bce72b201348b3d9a88ed44f841f167`, from
https://data.sec.gov/submissions/CIK0001418091.json, saved 2026-12-10; row os2), which gives for accession number 0001193125-22-272772: filingDate 2022-10-31, reportDate 2022-10-27, form 8-K, primaryDocument d411753d8k.htm. The name and title of the one person named: `data/people.tsv`, with the page words they rest on. The marking "(SBU)" that opens the
remark's bullet is struck through in red on the page and is not drawn.

`data/rows.tsv` holds the two rows of the checked table (sha256 `d8ab79432f40fb2999b6b71aa85a18169edf7eaf6bc686ab285c28da7cd2b7c7`) with their passage groups (sha256 `7370061abe37f4668433a59823e0a6eaed94fce7d42fb4b0616b0ae21371481f`); `whose` is this pack's column.

## The pictures

| file | build's name | sha256 | headline |
|---|---|---|---|
| `twitter_card_01.png` | card-1.png | `5f1191e0055b869d8ef52a058155dab50cc6689f71744e8c128083211c8af63e` | An undated USAID draft: Twitter was seen as a relatively good performer on trust and safety "until new leadership cut most of its trust and safety staff." |
| `twitter_card_02.png` | card-2.png | `f6edea08c22d5ef415ea0ca225e9116589da16ad63f178502e1df65c0b20324b` | The readout of December 7, 2022, on what Google said: "If Twitter takes internal moderation and reviews a "different way" for elections," it goes on, "there may be consideration to revisit Twitter's inclusion in the Google search "carousel" updating process." |

## Files

`elements.tsv`: every string drawn (75: card 1 36, card 2 39). `claims.tsv`: what each rests on (34). `data/`: the inputs, and `data/outside_sources/` with
`data/outside_sources.tsv`: the sources outside the USAID files (the filing and EDGAR's list that dates it), saved whole. `data/drawn_in_part.tsv`: the one passage a card draws in part, and the sentence it leaves out. `build/`: the builder, its fonts, the browser capture, `INPUTS.tsv`, `EXPECTED.sha256`.
`check_figure.py`: checks every element. `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt`: the trial, the list of files, their sha256.

## Inputs

| input | sha256 |
|---|---|
| `data/cards.json` (this pack) | `d416658ed7dea6131b1280d1b0f635ad3a37c198339856939fa748ae02b0e3bb` |
| `data/rows.tsv` (this pack) | `3f3ae754129cc9b2acff4f13f2dc4cdac92201563ba6755647cabe3b1644e464` |
| `data/quotes.tsv` (this pack) | `e2346d5a14cf6c87b01a7420b9c1f8f6ccb997edc640f0ed6c299fcf17d374eb` |
| `data/dates.tsv` (this pack) | `7d94c28aea15a635f2bb3ded78eb70e3eb31f4befe1194c4090644d57d37fe42` |
| `data/people.tsv` (this pack) | `c271b1d578fa3e9d640e696af44317890da02904cf8f143130802be1275b7c27` |
| `data/page_words.tsv` (this pack) | `e6ddf386b8da3b99f9c20d9a4540b3599d6ac6e78214184c1dfa81cd3f3c2a34` |
| `data/released_rows.tsv` (this pack) | `4d51110f129ba1f182c299b504802a965e0f4f33453931a61c5ebed09f19cb85` |
| `data/card_words.tsv` (this pack) | `6563181bf639ffa44804c211e508d3b0bc18ddc5e93e8d5d4509b36fee3103b1` |
| `build/build_cards.py` (this pack) | `0fab7e3e54f41e88f2c0ebb9bef3b8c19177c0b064e5ecc76b01348c6b7c7a10` |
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
python3 -I -B "$ANALYSIS/posted/twitter_card/build/build_cards.py" --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/twitter_card/build/EXPECTED.sha256")
cp "$OUT/cards/card-1.png" "$OUT/twitter_card_01.png"
cp "$OUT/cards/card-2.png" "$OUT/twitter_card_02.png"
cmp "$OUT/cards/card-1.png" "$ANALYSIS/posted/twitter_card/twitter_card_01.png"
cmp "$OUT/cards/card-2.png" "$ANALYSIS/posted/twitter_card/twitter_card_02.png"
```

Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `ac163752236aa2483631f8125f7b1b37156ada0fe13c4fac3ed570eb966e7536` |
| `$OUT/cards/card-2.html` | `3ea0f02eef4aaeaf45c62db247d9e27ffc4efbd1d52cb3b374fa89b5962b6202` |
| `$OUT/cards/elements.tsv` | `73cea27b1e428dbef2d03a955207199d4be80b35c17ae5e2683fee522812f846` |
| `$OUT/cards/claims.tsv` | `3b4ed4bcb5395b165083beca30ae9e1c0ae9cd8af64fe5d2e8651dd6f6e08276` |
| `$OUT/cards/card-1.png` | `5f1191e0055b869d8ef52a058155dab50cc6689f71744e8c128083211c8af63e` |
| `$OUT/cards/card-2.png` | `f6edea08c22d5ef415ea0ca225e9116589da16ad63f178502e1df65c0b20324b` |

With another browser or font build the pixels may differ while the HTML, and so every string, stays the same: compare the HTML first.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/twitter_card/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/twitter_card/check_figure.py" --data "$DATA" --control
```

The first ends `CHECK PASS 75 elements`. The second plants 53 faults in memory, one at a time, each of which its own rule must report; it ends `CONTROL PASS: 53 of 53 changes reported`.

## What the trial showed

`RUN.txt`: the two blocks above run as written on a copy of this pack alone, placed at `posted/twitter_card/` in an otherwise empty folder, and on the data repository, read-only.
