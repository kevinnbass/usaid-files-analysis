# Reproducing the cards on USAID and the tech platforms, 2013 to 2024 (5 cards)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as `posted/platforms_cards/`) and the
data repository (DATA, whose `usaid_files.sqlite` holds the page texts).

## What the figure shows

What USAID's own files, posted on usaid.gov as the USAID Files, hold on Meta, Google (YouTube), Twitter and Microsoft. Card 1: 1,675 checked
passages (1,586 distinct runs of words, 206 files), by the company they name (Meta 1040, Google 549, Twitter 75, Microsoft 32) and by year (2013: 22, 2014: 0, 2015: 0, 2016: 1, 2017: 1, 2018: 5, 2019: 2, 2020: 9, 2021: 255, 2022: 677, 2023: 196, 2024: 142, no one year: 365), and three quotations.
Card 2: two requests to Facebook about content (Sri Lanka, 2013; Sudan, 2022) and the rule of USAID's lawyers. Card 3: who flags posts, from two e-mail threads of 2022.
Card 4: a question in a draft for a meeting with Meta set for April 13, 2023, and the comment of USAID's General Counsel's office on it. Card 5: the e-mails
of April and May 2024 in which a USAID lawyer warned about repeated questions to Meta, and the staff stopped.

## How card 1 counts

- The unit is the passage (column `passage` of `data/rows.tsv`): each place the words stand, once. Never the table's 1,904 rows.
- A company: a passage counts for each of the four companies any of its rows names (column `company`); it can count under several or under none.
- A year: a passage counts under a year only when all its rows print exactly that one year (column `date_printed`); else "no one year".
- No kind of act is counted and no share is given: those columns of the table are readers' values that were not checked.

## Quotations, names, and the cards' own words

Every quotation stands word for word inside one checked passage (`data/rows.tsv`), inside one piece of `drawn_as` where the passage has one, and on that
passage's page. `whose_words` in `elements.tsv` says whose: a USAID official's e-mail or memo, USAID's lawyers (`usaid_counsel`: guidance, a counsel's e-mail, a comment
of USAID/GC), a draft, notes of a call, a company's e-mail, a partner's e-mail. Card 4: the text layer of publication-103 p. 6 runs the page's body between the lines of the
comment, so the card quotes the words of one line and gives the rest in its own words. Plain lines without quotation marks are the cards' own words: `data/card_words.tsv`
gives what the page prints. Names and roles: `data/people.tsv`, with the line of the names table or the checked row each rests on.

`data/rows.tsv` is the checked table (sha256 `d8ab79432f40fb2999b6b71aa85a18169edf7eaf6bc686ab285c28da7cd2b7c7`) joined to its passage groups (sha256 `7370061abe37f4668433a59823e0a6eaed94fce7d42fb4b0616b0ae21371481f`); `whose` is this pack's column.

## The pictures

| file | build's name | sha256 | headline |
|---|---|---|---|
| `platforms_card_01.png` | card-1.png | `c0b71a1a68eb88de46b0df18db4ef35f30309b76dd25fdac16c2b1b4b041a4df` | In 2024 USAID wrote its own staff a rule: they "cannot publicly or privately pressure a social media company" |
| `platforms_card_02.png` | card-2.png | `b177a3a269002d130e6d75c81ef55be68445969c61d3836155ee54c2e01b2a62` | In 2013 a USAID team sent Facebook a list of "offenders for Facebook to remove" |
| `platforms_card_03.png` | card-3.png | `107c090d3e2f6920537e20b522166aefc975a8951fc8407544910b74d46222aa` | 2022, an adviser at Internews to USAID: "I am pretty sure USAID is currently funding a lot of staff around the world to flag issues to the platforms" |
| `platforms_card_04.png` | card-4.png | `5f7254fcf9ecf5f14ab06cab2bd69fb1ee3d2320f7b7c3934f907248ce6d488a` | 2023, USAID's lawyers: if it goes to Meta, this question implies the aim is "to pressure companies to change" their rules |
| `platforms_card_05.png` | card-5.png | `94fdbc98d50b5388a2b90cc4dca7c8cebf92ac0582c7cb561bf8aef699e9914f` | 2024, a USAID lawyer: "USAID's repeated pointed questions about the same program may be viewed as coercive." |

## Files

`elements.tsv`: every string drawn (185). `claims.tsv`: what each rests on (151). `data/`: the inputs. `build/`: the builder, its fonts, the browser capture, `INPUTS.tsv`, `EXPECTED.sha256`.
`check_figure.py`: checks every element. `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt`: the trial, the list of files, their sha256.

## Inputs

| input | sha256 |
|---|---|
| `data/cards.json` (this pack) | `c90b297daf94d835181ac7ed1286c5def27756e12abf5c58769c9f1ad25d7bf0` |
| `data/rows.tsv` (this pack) | `b6a03a1dbc440363e54296b06a3057e825dc7dde0da6ecfc36dec4f66b427edd` |
| `data/quotes.tsv` (this pack) | `5669e8be5320a41809d1b5108ff20bc69eb225529ac20b2190f6c7d398ed82b3` |
| `data/dates.tsv` (this pack) | `114b6891433b60bf4a310a5eb4d8be875dd9e8ccb18f58fe679b9e29d2566cc9` |
| `data/people.tsv` (this pack) | `1cd356a4112e7b6c75e071a8b075315904df7a492110c12e6fd46e4307f96a42` |
| `data/page_words.tsv` (this pack) | `be1a875da9ab6de81e94a1ebd8ac117ad9279ac6aa996d12a6d5d460c5bf746f` |
| `data/released_rows.tsv` (this pack) | `4d51110f129ba1f182c299b504802a965e0f4f33453931a61c5ebed09f19cb85` |
| `data/card_words.tsv` (this pack) | `c6bbc4d382b6200b5db5510b56f09034ba4cb2a10050028e607a8beadaae73b7` |
| `data/earlier_cards.tsv` (this pack) | `2f7acd220f3e4ff2e5ed6e57efab96575609246ba4ddd8dd2fd0509d5908df88` |
| `build/build_cards.py` (this pack) | `5c260c88cc6bbb182f17a2f5a81b8f1e7121a15110e4c0ebd7d9c9f8ca61d97e` |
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
python3 -I -B "$ANALYSIS/posted/platforms_cards/build/build_cards.py" --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/platforms_cards/build/EXPECTED.sha256")
for i in 1 2 3 4 5; do cp "$OUT/cards/card-$i.png" "$OUT/platforms_card_0$i.png"; done
for i in 1 2 3 4 5; do cmp "$OUT/cards/card-$i.png" "$ANALYSIS/posted/platforms_cards/platforms_card_0$i.png"; done
```

Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `709b7f183f9228bb067704145ae52bfcb51e6e5fa3b5cefce7ef5bfa5dbd584b` |
| `$OUT/cards/card-2.html` | `eb22ae338151b58c61be9cf80f14d1f66f48da0a9ab09a22e803e053a631dbbf` |
| `$OUT/cards/card-3.html` | `46d1cc6755717c56b2f0c57b2a2102e94635f6dcf70161b3aa730c521ff36c51` |
| `$OUT/cards/card-4.html` | `ad6ff0a7cf3a3fb788e606c5fd376f06555a524b1f024d945979461b60d8d77a` |
| `$OUT/cards/card-5.html` | `00de9f2d947a73bff4a07f3d98a762299549b8283b052143fcb97be6ace9a5a3` |
| `$OUT/cards/elements.tsv` | `35ee1054864e4ef09124da4ac69efead030d2dee0602657713770f6b5b75daef` |
| `$OUT/cards/claims.tsv` | `3f3af3305e6dd10a91b7f1317aed74db4869ec322b5519eaca7f6b28b3cc353e` |
| `$OUT/cards/card-1.png` | `c0b71a1a68eb88de46b0df18db4ef35f30309b76dd25fdac16c2b1b4b041a4df` |
| `$OUT/cards/card-2.png` | `b177a3a269002d130e6d75c81ef55be68445969c61d3836155ee54c2e01b2a62` |
| `$OUT/cards/card-3.png` | `107c090d3e2f6920537e20b522166aefc975a8951fc8407544910b74d46222aa` |
| `$OUT/cards/card-4.png` | `5f7254fcf9ecf5f14ab06cab2bd69fb1ee3d2320f7b7c3934f907248ce6d488a` |
| `$OUT/cards/card-5.png` | `94fdbc98d50b5388a2b90cc4dca7c8cebf92ac0582c7cb561bf8aef699e9914f` |

With another browser or font build the pixels may differ while the HTML, and so every string, stays the same: compare the HTML first.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/platforms_cards/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/platforms_cards/check_figure.py" --data "$DATA" --control
```

The first ends `CHECK PASS 185 elements`. The second plants 44 faults in memory, one at a time, each of which its own rule must report; it ends `CONTROL PASS: 44 of 44 changes reported`.

## What the trial showed

`RUN.txt`: the two blocks above run as written on a copy of this pack alone, placed at `posted/platforms_cards/` in an otherwise empty folder, and on the data repository, read-only.
