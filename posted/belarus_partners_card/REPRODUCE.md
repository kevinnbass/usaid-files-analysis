# Reproducing the card on two e-mail threads: USAID asks Facebook (June 2021) and Google (July 2022) to help two groups that work in Belarus (1 card)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as `posted/belarus_partners_card/`) and the
data repository (DATA, whose `usaid_files.sqlite` holds the page texts).

## What the figure shows

Two threads from two files usaid.gov posted as the USAID Files, each under its own heading, one dated line per message in the order
of the days the pages print, each in the pages' own words, with whose words they are, who wrote to whom, and the file and page:
- To Facebook, 2021 (Re: question about belarus, p. 2). June 17, 2021: a USAID adviser's e-mail, Joshua Machleder, Senior Media and
  Internet Freedom Advisor, USAID, to Mike Bradow at an fb.com address, on "a local group in Belarus (ePramova)" that "received a warning
  from Facebook" and has "seen a dramatic diminishment in their reach"; the sentence that gives the group's standing as the words of USAID's
  anchor in Belarus, whole ("According to our anchor in Belarus, ..."); and the writer's own limit, "But we don't know all the details about
  this case and we haven't funded ePramova directly,". June 21, 2021: Facebook's reply, Mike Bradow from an fb.com address: "I can create an
  internal task to have it investigated more closely." (in red, the card's one red element).
- To Google, 2022 (Re: support with paid promotion on YT, p. 1). July 18, 2022: a USAID official's e-mail, Vera Zakem from a usaid.gov
  address to Josh Blumenfeld at a google.com address: "I wanted to share something we need your help with." (in large type), the partner
  that "cannot activate their YouTube Ads account", and the sentence that it "has received advisory support already from USAID". July 19, 2022:
  Google's reply, Josh Blumenfeld from a google.com address: "Thanks, Vera. I'm engaging with our colleagues in Europe and will circle back
  asap." (in large type).
- A box in type: "Both ask a company to look into a group's trouble on its platform: a page's reach that fell after a warning, an advertising
  account that is blocked. Neither asks that anything be taken down. No page shows what Facebook or Google then did."
A grey date marks words written at USAID, a blue or red date words written at Facebook or Google. The card counts nothing.

## Quotations, names, and the card's own words

Every quotation stands word for word inside one checked passage (`data/rows.tsv`: M-2815, M-3707, M-1935, M-3705, M-3708, M-3709, M-1937)
and on that passage's page. The quotations of each passage, in page order, give it whole, but for the words `data/drawn_in_part.tsv` names for
three passages (the rest of the sentence of June 17, 2021 after "directly,", the next step the writer proposes; the question before Facebook's
offer of June 21, 2021; the background sentence after the account line of July 18, 2022): `check_figure.py`, rule W. A sentence longer than
25 words is drawn as two quotations in page order at a comma of the page, but for one: the sentence that gives ePramova's standing as the
anchor's words (M-3707, 28 words) is drawn whole, so that "US-backed" stands only inside the sentence that says whose words they are
(`check_figure.py`, rules Q3 and USB). `whose_words` in `elements.tsv`: `usaid_email`, `usaid_email_quoting_its_anchor` (the anchor's words
quoted in the USAID e-mail), `facebook_email` or `google_email`. Nothing of the group's own summary, which the e-mail of June 21, 2021 pastes in
(publication-232 p. 1, from "Summary:" on, the group's words, "we" and "our page"), is drawn; rule SUM holds that its words never stand as
Joshua Machleder's.

Names and titles: `data/people.tsv`, each with the page that prints the name and the page that prints the title. Joshua Machleder's title
is the one the signature of the same e-mail prints (publication-232 p. 2). Mike Bradow, Vera Zakem and Josh Blumenfeld are drawn without a
title: these pages print none beside their names (rule NT). Plain lines without quotation marks are the card's own words:
`data/card_words.tsv` gives what the page prints behind each, and the search behind the line that says what no page shows.

`data/rows.tsv` holds the seven rows of the checked table (sha256 `4ce806364d6ee28a81383631d0de2dfbe94a3d96784c2268beb7f9361addb78f`) with their passage groups
(sha256 `97701807d6dffe91fdd3fb7ac4105d2592018221b69852cb50fc59f1ce269b8a`); `whose` is this pack's column. The same seven rows stand unchanged, field for field, in the
table of the same round before it (sha256 `ee2a42477669430e5adf2faf7534560ddfcfdaa2a3c55f08c39ddb01dacaaad0`). None carries a `drawn_as`, none a struck piece. The
quotations of the text-layer pages stand in dark type by the files' own text runs; publication-232 p. 1 is held only as a page image and was
read by eye: black type, each message under its own dated header.

## Limits

- No page shows what Facebook did about the group's page or what Google did about the advertising account. "ePramova" stands on publication-232
  pp. 1 and 2 and on no other page; "Rabochy" (and the name in Cyrillic) on publication-233 pp. 1 and 2 and on no other page
  (`data/card_words.tsv`, line `against`, gives the search and its controls). The other pages that name Mike Bradow or Josh Blumenfeld were not
  searched for a later word on either matter under other words.
- Both e-mails ask a company to look into a group's trouble on its platform: a page's reach that fell after a warning, an advertising account
  that is blocked. Neither asks that anything be taken down. The card says so in type.
- "US-backed organization" is not USAID's own description of ePramova: the writer quotes it from "our anchor in Belarus", with "(and which is
  not extremist)". The same writer says "we haven't funded ePramova directly".
- For Rabochy Ruh the page's words are "a local partner" and "has received advisory support already from USAID". No line of the card calls
  either group an opposition group, and none says USAID funds ePramova.
- The group's own summary (publication-232 p. 1) says that its appeal about the post had been rejected on May 24 before the e-mail of June 17,
  2021; the card does not draw the summary.

## The picture

| file | build's name | sha256 | headline |
|---|---|---|---|
| `belarus_partners_card_01.png` | card-1.png | `bc7b8a8daf847b30fcaabfc215eeefedc87f7ed9593e483dac53911924ef4212` | USAID staff write to their contacts at Facebook and Google for two groups that work in Belarus, and the contacts take it up |

## Files

`elements.tsv`: every string drawn (46). `claims.tsv`: what each rests on (35). `data/`: the inputs. `data/drawn_in_part.tsv`: the
three passages drawn in part, and the words each leaves out. `build/`: the builder, its fonts, the browser capture, `INPUTS.tsv`, `EXPECTED.sha256`.
`check_figure.py`: checks every element. `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt`: the trial, the list of files, their sha256.

## Inputs

| input | sha256 |
|---|---|
| `data/cards.json` (this pack) | `6853a15c55a7dbd15146ce84db2c987ebbffc57cddd9a1a47cde5e593290f00b` |
| `data/rows.tsv` (this pack) | `2e264b6d65d651f69aedf3b92380ed861be213bb0fce72aadde2eb8d5e10ede3` |
| `data/quotes.tsv` (this pack) | `b4388f1aebb8460a36f6fb3610d92395d143a5bc0149c0c579aa0cad623e65da` |
| `data/dates.tsv` (this pack) | `f7627ca1b1e70abe1ee845b5d3abd517fc6590a8c5a8bd36a0f5273bb4761f36` |
| `data/people.tsv` (this pack) | `7e28aba140c2d30d58ec71082a33017a0ce3f49f97d02fb8af1f18f37a26db8f` |
| `data/page_words.tsv` (this pack) | `be1a875da9ab6de81e94a1ebd8ac117ad9279ac6aa996d12a6d5d460c5bf746f` |
| `data/released_rows.tsv` (this pack) | `4d51110f129ba1f182c299b504802a965e0f4f33453931a61c5ebed09f19cb85` |
| `data/card_words.tsv` (this pack) | `b004498bd6c4458ed79b2522444039aa2ab8ef7686afd4f60d7a612d76a8999d` |
| `data/drawn_in_part.tsv` (this pack) | `20335e025eba1e998e3c90208f56ead001aebeda3a64bf2d4820f97804b7c05b` |
| `build/build_cards.py` (this pack) | `abcf053e300559805e25b002fa64dc987cde8084c178ab05e19637fd1648f7bd` |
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
python3 -I -B "$ANALYSIS/posted/belarus_partners_card/build/build_cards.py" --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/belarus_partners_card/build/EXPECTED.sha256")
cp "$OUT/cards/card-1.png" "$OUT/belarus_partners_card_01.png"
cmp "$OUT/cards/card-1.png" "$ANALYSIS/posted/belarus_partners_card/belarus_partners_card_01.png"
```

Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `4692ac7a8c8a29a73f0372a8daf58ec8774cb7bac825a56a71f3305ec3e6d9c0` |
| `$OUT/cards/elements.tsv` | `403d091e982d6f3328c1f42adfde8611e9b45c5a9915e67286c1d7b5341dba78` |
| `$OUT/cards/claims.tsv` | `b0f851c40860d3ce0c478f492786d943f12836249bd201c5b86b7fcc1f453554` |
| `$OUT/cards/card-1.png` | `bc7b8a8daf847b30fcaabfc215eeefedc87f7ed9593e483dac53911924ef4212` |

With another browser or font build the pixels may differ while the HTML, and so every string, stays the same: compare the HTML first.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/belarus_partners_card/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/belarus_partners_card/check_figure.py" --data "$DATA" --control
```

The first ends `CHECK PASS 46 elements`. The second plants 31 faults in memory, one at a time, each of which its own rule must report; it ends `CONTROL PASS: 31 of 31 changes reported`.

## What the trial showed

`RUN.txt`: the two blocks above run as written on a copy of this pack alone, placed at `posted/belarus_partners_card/` in an otherwise empty folder, and on the data repository, read-only.
