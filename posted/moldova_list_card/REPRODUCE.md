# Reproducing the card on a list from Moldova and Meta's trusted partner program (1 card)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as `posted/moldova_list_card/`) and the
data repository (DATA, whose `usaid_files.sqlite` holds the page texts).

## What the figure shows

Six dated lines from five files usaid.gov posted as the USAID Files, set in the order of the days their pages print, each in the
pages' own words, with who wrote to whom and the file and page:
- March 15, 2022: Sandra Luff, from an fb.com address, to Johnny Walsh of USAID, on "the Trusted Partners program and how we might involve
  USAID in its expansion", and, from the program's one-pager pasted into the same e-mail, the program's own limit: "Trusted Partners are
  under no obligation to report to Facebook." and "When Trusted Partners do report, we will only remove the content and accounts that are in
  violation of our Community Standards." (Re: Trusted Partners, pp. 5-7);
- Oct. 28, 2022: the notes of USAID's IRC External Engagement Subgroup on a list of trusted organizations "vetted by the interagency that can
  be passed to Meta" (IRC External Engagement Subgroup Meeting Notes (Draft), p. 1);
- Oct. 28, 2022: Vera Zakem of USAID to Brian Rice of Meta: "Did anything ever result from us forwarding the trusted list from our Moldova
  mission to you guys?" (Re: Meta Eastern Europe contact, pp. 2-3), in large type;
- Oct. 31, 2022: Brian Rice's answer on the same page;
- Dec. 8, 2022: Vera Zakem, answering Luis Azurduy of USAID on a meeting with Meta: "Meta has accepted a number of organizations from Moldova
  into its trusted partner program separate to fact checking so worth exploring that." (in red, the card's one red element), and the next two
  sentences (Fwd: From the WWU, pp. 1-2);
- Dec. 17, 2022: Vera Zakem to USAID colleagues, the questions for a call with Meta that begin "Moldova: Now that our vetted organizations are
  in your trusted partner program, what does this mean?" (Call with meta on Monday, pp. 1-3).
A blue date marks words written at Meta, a grey date words written at USAID. The card counts nothing.

## Quotations, names, and the card's own words

Every quotation stands word for word inside one checked passage (`data/rows.tsv`: M-1695, M-2753, M-0097, M-1488, M-2680, M-0783, M-0784,
M-0651) and on that passage's page. The quotations of each passage, in page order, give it whole, but for the words `data/drawn_in_part.tsv`
names for three passages (the rest of the e-mail's opening of March 15, 2022 after the sentence drawn; the sentence before the question of
Oct. 28, 2022; the greeting before the line of Oct. 31, 2022 and the line that adds a colleague after it): `check_figure.py`, rule W. A passage
longer than 25 words is drawn as two quotations in page order (the notes of Oct. 28, 2022 are split after the page's own dash). `whose_words` in
`elements.tsv`: `meta_email`, `meta_onepager`, `usaid_notes` or `usaid_email`. Two quotations stand on pages the files hold only as OCR of the
page image (publication-190 p. 2); their passages were read on the page image when the table was checked.

Names and titles: `data/people.tsv`, each with the page that prints the name and the page that prints the title, for each day the title its own
file prints (Vera Zakem: "Senior Technology and Democracy Advisor" in the files of Oct. 28 and Dec. 8, 2022; "Chief Digital Democracy and Rights
Officer" in the file of Dec. 17, 2022; no title for the notes of Oct. 28, 2022, which list the name among those attending). Brian Rice and Sandra
Luff are drawn without a title: their files print none. Plain lines without quotation marks are the card's own words: `data/card_words.tsv` gives
what the page prints behind each, or the search behind a line that says what no page read shows.

`data/rows.tsv` holds the eight rows of the checked table (sha256 `d8ab79432f40fb2999b6b71aa85a18169edf7eaf6bc686ab285c28da7cd2b7c7`) with their passage groups (sha256
`7370061abe37f4668433a59823e0a6eaed94fce7d42fb4b0616b0ae21371481f`); `whose` is this pack's column. The same eight rows stand unchanged, field for field, in the later
version of the table (sha256 `ee2a42477669430e5adf2faf7534560ddfcfdaa2a3c55f08c39ddb01dacaaad0`): none carries a `drawn_as`, none a struck piece. The pages of the
quotations were rendered from the original files and viewed: every quotation drawn stands in black type in one writer's message; no line
of a second writer is typed in colour inside it.

## Limits

- No page says in one sentence that the list forwarded is the set Meta accepted. The card sets the pages in order and lets them speak: "the
  trusted list from our Moldova mission" (Oct. 28, 2022), "the trusted list" (Meta, Oct. 31, 2022), "a number of organizations from Moldova"
  accepted (Dec. 8, 2022), "our vetted organizations" under "Moldova:" (Dec. 17, 2022). No line of the card's own says Meta accepted USAID's list.
- No page read for the card names an organization on the list (`data/card_words.tsv`, line `noname`, gives the search).
- Meta's answers to the questions of Dec. 17, 2022 are not in that file (publication-099, pp. 1-3: two answers of Dec. 19, 2022 from USAID
  addresses, no line from Meta). A search of the text of all 3,315 pages of the 459 files finds the questions' own words ("priority escalation", "vetted organizations", "Telus") in no other file (control: "Guatemala" on 71 pages in 41 files).
- The program's own limit is Meta's, in its one-pager of March 15, 2022: Trusted Partners are "under no obligation to report", and Meta "will only
  remove the content and accounts that are in violation of our Community Standards". The card draws both sentences.
- "Separate to fact checking" belongs to the sentence of Dec. 8, 2022, which is drawn whole.

## The picture

| file | build's name | sha256 | headline |
|---|---|---|---|
| `moldova_list_card_01.png` | card-1.png | `4821fb4d55326a826a2b5f740cc1c91e3916d0d6bc3e06ef772952bac181b657` | The question on the trusted list from the Moldova mission, and what the files print before and after it |

## Files

`elements.tsv`: every string drawn (55). `claims.tsv`: what each rests on (50). `data/`: the inputs. `data/drawn_in_part.tsv`: the
three passages drawn in part, and the words each leaves out. `build/`: the builder, its fonts, the browser capture, `INPUTS.tsv`, `EXPECTED.sha256`.
`check_figure.py`: checks every element. `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt`: the trial, the list of files, their sha256.

## Inputs

| input | sha256 |
|---|---|
| `data/cards.json` (this pack) | `d8bf387805eb8238ac459b304fedd958c82ddcbe93a10d3110635cb8daeead74` |
| `data/rows.tsv` (this pack) | `1d1fd4c78618ab7521d4360a2f802c6f52049aa74e08641872316a99cec9e422` |
| `data/quotes.tsv` (this pack) | `799ed3bf707329b57d0c396735c2a6bf161eff1756b60e15c6f24bd262eaa0f9` |
| `data/dates.tsv` (this pack) | `e0f8da9f1acd9c4e01938a8e9afd3d5bf1df9b9cc3306c2fe3e70e842da62f8a` |
| `data/people.tsv` (this pack) | `833876c37f6563e7416886502fb2a824a9ef63558865a0b1505c0a55c02fa3a3` |
| `data/page_words.tsv` (this pack) | `be1a875da9ab6de81e94a1ebd8ac117ad9279ac6aa996d12a6d5d460c5bf746f` |
| `data/released_rows.tsv` (this pack) | `4d51110f129ba1f182c299b504802a965e0f4f33453931a61c5ebed09f19cb85` |
| `data/card_words.tsv` (this pack) | `2ed5e5e30f70b30a3dd6702096026ceeac507e2bc445d05dd546389ecd824b8c` |
| `data/drawn_in_part.tsv` (this pack) | `05c2aa17b8e75df2bd23cc0b8dabdeae290d373b97d8acefd8fc6737ce11aac8` |
| `build/build_cards.py` (this pack) | `a87c3fd82c86762aeb6bcd7ebf44c0afe345c48e892ec7ea32f310c464382900` |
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
python3 -I -B "$ANALYSIS/posted/moldova_list_card/build/build_cards.py" --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/moldova_list_card/build/EXPECTED.sha256")
cp "$OUT/cards/card-1.png" "$OUT/moldova_list_card_01.png"
cmp "$OUT/cards/card-1.png" "$ANALYSIS/posted/moldova_list_card/moldova_list_card_01.png"
```

Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `fa4b3612c81d4e00faaf599a93089a36c459929dce4bcf43e8eb9fa910c42944` |
| `$OUT/cards/elements.tsv` | `b349642bb2415c9e557d43b7224070ce4db05eb8c05acc2dfd5f3cf58617f6c6` |
| `$OUT/cards/claims.tsv` | `12987af8fa867f4e99d143adfebfc42783b547fb920dadbf04f501bc7bad0295` |
| `$OUT/cards/card-1.png` | `4821fb4d55326a826a2b5f740cc1c91e3916d0d6bc3e06ef772952bac181b657` |

With another browser or font build the pixels may differ while the HTML, and so every string, stays the same: compare the HTML first.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/moldova_list_card/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/moldova_list_card/check_figure.py" --data "$DATA" --control
```

The first ends `CHECK PASS 55 elements`. The second plants 21 faults in memory, one at a time, each of which its own rule must report; it ends `CONTROL PASS: 21 of 21 changes reported`.

## What the trial showed

`RUN.txt`: the two blocks above run as written on a copy of this pack alone, placed at `posted/moldova_list_card/` in an otherwise empty folder, and on the data repository, read-only.
