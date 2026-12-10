# Reproducing the GDI cards (11 cards and their long image)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as
`posted/gdi_cards/`) and the data repository (DATA, release data-v1.2, whose `usaid_files.sqlite` holds the page texts).

## What the figure shows

11 cards on USAID's dealings with the Global Disinformation Index (GDI) as the posted files show them, by date: e-mails of November
and December 2021, the talk of January 5, 2022 (the date in the video's posted title; three cards of what was said there), GDI's deck
of January 2022, e-mails of June and July 2022, and GDI's concept note of August 2022, and USAID's e-mails on it of September 2022 to February 2023. Card 1 is a timeline; cards 2 to 10 give the
scenes, each quotation with its file, page and the date its page prints; card 11 says what was read and what these passages do not
show.

Card 10 quotes USAID's e-mails on the concept note (September 26 and 27, 2022, and February 13, 2023; publication-063 pp. 21, 25,
29, 33 and 42). Five of its passages are checked passages whose words stand in the OCR of the page image; both readers of the page
image read their words there, exact, and each quotation drawn from them says so in its source line ("read on the page image").
One quotation of the e-mail of February 13, 2023, "this will need to wait until after the Summit for Democracy", stands word for
word in row x1_35-032 of the data release (p. 42, graded done) and is drawn from that row, under its grade line; the other
quotation of that e-mail, "I think we will want to revisit this", stands in no row of the data release and carries no grade line.
The ten cards without card 10 are the set without these five passages and that row.

Every quotation is drawn from one of the 46 passages in `data/passages.tsv`. 43 of them are checked passages of a reading of the
posted files for GDI and its people: two readers each wrote the passage and two auditors passed it on every field; for 24 the two
readers' fields were the same, and for 19 a field differed (who speaks and with what title, the form of the date, a sentence on the
document's setting, or whether the words show a thing done or planned) and the difference was ruled on against the page. The other 3
are rows of the data release (below).
Those read on a page image were read on the image by two more
readers, and the slide passages are drawn as the pieces their `drawn_as` column gives (a heading and its text, or the items of a bar,
are separate pieces, never one sentence). The 11 passages of the video are a machine transcript, checked by a
second machine transcription; a quotation of them stands, part by part, inside the runs both machine readings give
(`runs_both_readings`), and each card of the talk says so in its machine-transcript line. 3 quotations stand in
rows of the data release itself (DATA table `rows`: x1_12-020, x1_12-021 and x1_35-032); a card that quotes a graded row prints its grade as
"In the record: <grade>", and the row ids stand in `claims.tsv`, never on a card. The cards draw no other words of the files.
What they do not show, in card 11's words: "In the checked passages there is none in which USAID pays GDI or accepts the concept
note." What a speaker said at the talk is not an act of USAID. The deck and the concept note are GDI's words; "Defund", "Downrank" and
"Deplatform" are proposals in GDI's note.

## The pictures

Byte for byte the pictures the build writes (`card-1.png` … `card-11.png`, `set-long.png`), under the names this pack gives them;
each is 1290 pixels wide (430 CSS pixels at scale 3); `gdi_cards_all_in_one.png` is the 11 one under the other, 36 pixels apart.

| file | build's name | pixels | sha256 | the card's kicker |
|---|---|---|---|---|
| `gdi_card_01.png` | card-1.png | 1290 x 3612 | `0cb2b720104af85779b6777a602fc833cbd6657e56ddecf0ede9834302a6776b` | Date by date, in the agency's own files |
| `gdi_card_02.png` | card-2.png | 1290 x 5196 | `7a41227179246465f3c373eb0a86c403fc9aead5955f5ad73a756aa726e7af09` | The e-mails of November and December 2021 |
| `gdi_card_03.png` | card-3.png | 1290 x 3462 | `1252bfc5d30b6cad6ba64c60c800c331b93a5e9971a8cd64f7e8a58236a972d2` | The talk: January 5, 2022, as the posted title gives it |
| `gdi_card_04.png` | card-4.png | 1290 x 4536 | `d414f166bc200dcf6b2c68c370da1955bc252b11ba8d2605ef587862830c068f` | The talk: January 5, 2022, as the posted title gives it |
| `gdi_card_05.png` | card-5.png | 1290 x 4389 | `51553717128d60cbe35b0de844c41e1651edbb2ffd7a33cf789ee81fde04e0fc` | The talk: January 5, 2022, as the posted title gives it |
| `gdi_card_06.png` | card-6.png | 1290 x 4815 | `e3d1f6e9448aba3affee422a4b2626d7dcf8a510ee052b8ac39ca0a6c7921d94` | GDI's deck, January 2022 |
| `gdi_card_07.png` | card-7.png | 1290 x 4620 | `314e0b706bd94a4188a1e226c14910638497c208ed10488d303b0636b6a72660` | GDI's deck, January 2022 |
| `gdi_card_08.png` | card-8.png | 1290 x 4953 | `ad3ec88d416dcf5f2172c22074b8692302ebffc966efd3b165a02b003ab561d2` | The e-mails of June 10 to July 14, 2022 |
| `gdi_card_09.png` | card-9.png | 1290 x 4464 | `1cc5612e363cc27ea256f5e42c4ddf81af78ccf1e9dde495404772eb87bac7ba` | GDI's concept note, August 2022 |
| `gdi_card_10.png` | card-10.png | 1290 x 4923 | `fd7031953c7943a8652361eb7090103a5a67d57afed76d82dbfab224e8272e19` | The e-mails of September 2022 to February 2023 |
| `gdi_card_11.png` | card-11.png | 1290 x 3492 | `78fe6b8ba671dfb5cadea131d7ed689d4b8646eea334b1b294baa935d252a0c1` | The last card |
| `gdi_cards_all_in_one.png` | set-long.png | 1290 x 48822 | `22322bffcb0710a302cf861feee9c5349ec83ed7f209c218b8147e0acb0bf3e1` | the 11 cards one under the other |

## What is in this pack

| path | what it is |
|---|---|
| the 12 pictures | above |
| `elements.tsv` | every string drawn on the cards (349): `element`, `card`, `kind`, `text`, `claims` (the claims it rests on) |
| `claims.tsv` | one line per claim (211): `id`, `kind`, `value`, `passage`, `document`, `page`, `where`, `printed_as`, `basis`; kinds: quote (Q), date (D), title (T), name (N, O), role (R), the redacted writer (X), scene (S), count (C), fixed line (F) |
| `data/` | `passages.tsv` (the checked passages drawn: uid, file, posted title, page, where the words stand, the words, the pieces as read on the image, kind, the date as printed and where), `quotes.tsv` (every quotation and its passage), `dates.tsv` (every date drawn, as printed and where), `scenes.tsv` (the scenes: passages, file, pages, whose act, nature), `story.tsv` (the cards' specification), `company.json` (the names a card may print, each with the page that prints it and the role or address drawn; the lists the check uses) |
| `build/` | the card builder (`build_gdi_cards.py`), its CSS and fonts (`power_style.py`, the Power and Meta cards' file unchanged), the browser capture (`capture_gdi_cards.py`, the Meta cards' capture unchanged), `build/INPUTS.tsv` (every input with its sha256), `build/EXPECTED.sha256` (the 25 files the command below must write) |
| `check_figure.py` | checks every element of `elements.tsv` against its claims, the passages and the page texts (Python only) |
| `RUN.txt`, `RUN.pack-trial.txt`, `PACK.tsv` | the two trials of this file's commands ("What the trial showed", below); the list of the pack's files with their sha256 |

`elements.tsv` and `claims.tsv` are the builder's own, byte for byte: the command below writes them again (`$OUT/cards/elements.tsv`,
`$OUT/cards/claims.tsv`) and `build/EXPECTED.sha256` gives their sha256.

## Inputs

| input | sha256 |
|---|---|
| `data/story.tsv` (this pack) | `3ecb4db4a4aedaef73f8584fbeffe4ebea0e533c264a30242765cf41cf64f2d4` |
| `data/passages.tsv` (this pack) | `897023e70a0ea84e1d180d33b3813ea0f26ddaefaa8964f69d35b79c2237543a` |
| `data/quotes.tsv` (this pack) | `6d6057c23d12c7182cea86e4fdd843918d74310eeb4d2a735c5feae456589522` |
| `data/dates.tsv` (this pack) | `01e9edf161c53e5c97b9ccf23986bf03555cf3d41a480a520dd246f376105bf6` |
| `data/scenes.tsv` (this pack) | `8868428061f848e71936143e801a88f6977858433b7ba13233e99aebc18fedc5` |
| `data/company.json` (this pack) | `57a5350a7c7612963a5148d82222c022d3f8afebdb90260f6efb15a75c6d579e` |
| `build/build_gdi_cards.py` (this pack) | `ea0d003bff3c6d976ca69e58808bad3ff38b9fae63d69bacbcfcedbec62ba70c` |
| `build/power_style.py` (this pack) | `5f22510a624210c0854bbe660d4113d4e8618fa879918650c77d32647cd263b8` |
| `build/capture_gdi_cards.py` (this pack) | `1f5515dcc8b0e8c488dbb275dc9a845c146194cdc067419e70b30bb575dca203` |
| DATA's `usaid_files.sqlite` (release data-v1.2), opened read-only: tables `pages` and `documents` | `4d2ed40a8c3f149838761dcf08932ca8871b07ef1a2aff4637ca52f14281c36d` |

## Software

- Python 3 (tested: 3.14.4) with playwright 1.62.0 and Pillow 12.3.0. `check_figure.py` needs Python alone.
- Google Chrome 158.0.8127.88, which Playwright starts through its channel "chrome" (`--browser chrome`).
- HOME must be a writable folder (Chrome writes its settings there). Where TMPDIR is not set the builder makes a new temporary folder.
- The fonts of the Power and Meta cards, at the paths of the Debian and Ubuntu packages `fonts-inter` and `fonts-noto-core`
  (`/usr/share/fonts/opentype/inter/Inter-{Regular,Medium,SemiBold,Bold}.otf`, `/usr/share/fonts/truetype/noto/NotoSerif-{Regular,Bold}.ttf`).

## The command

Set ANALYSIS (this repository), DATA (the data repository) and OUT (a folder that does not exist yet), with a `python3` on PATH that
has the packages above:

```sh
python3 -I -B "$ANALYSIS/posted/gdi_cards/build/build_gdi_cards.py" --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/gdi_cards/build/EXPECTED.sha256")
for i in 1 2 3 4 5 6 7 8 9 10 11; do cp "$OUT/cards/card-$i.png" "$OUT/gdi_card_$(printf %02d "$i").png"; done
cp "$OUT/cards/set-long.png" "$OUT/gdi_cards_all_in_one.png"
for i in 1 2 3 4 5 6 7 8 9 10 11; do cmp "$OUT/cards/card-$i.png" "$ANALYSIS/posted/gdi_cards/gdi_card_$(printf %02d "$i").png"; done
cmp "$OUT/cards/set-long.png" "$ANALYSIS/posted/gdi_cards/gdi_cards_all_in_one.png"
```

The two `cp` lines give, at the top of `$OUT`, every picture under the name this pack gives it (`gdi_card_01.png` …
`gdi_card_11.png`, `gdi_cards_all_in_one.png`), byte for byte the build's own; the `cmp` lines compare the build's own output
files under `$OUT/cards/`, not those copies.

The builder writes into `$OUT/cards/` the 11 HTML cards, `elements.tsv`, `claims.tsv`, `BUILD.txt`, the 11 pictures and
`set-long.png`; `sha256sum -c` compares the 25 files `build/EXPECTED.sha256` lists (every file it writes but `BUILD.txt`,
which names the browser); `cmp` compares each picture the build wrote with this pack's picture of the same card. Each line stands
alone (it names its folders by ANALYSIS, DATA and OUT). Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `c1909e25904b59b9c111f5fd18a870cf2075ece1050e918b4dffff78e06cc600` |
| `$OUT/cards/card-2.html` | `2c890d7d5ebd32e10450d6085b4e0e203a1ffc84c61a097d725c6e36c9f6f429` |
| `$OUT/cards/card-3.html` | `17be71d844beb9200a6e10f803c45441410170888052804acc2a05ae1ceeacc9` |
| `$OUT/cards/card-4.html` | `293fcbf3d45940b2818c6bcdfc5e400e4c9c4c660aadfd2ca7adeea0557eb1b2` |
| `$OUT/cards/card-5.html` | `ccfee6680bc9c55d68045cde38bfb83cef092ba70299f3a61f00d7f47cb52e72` |
| `$OUT/cards/card-6.html` | `ebec4a96010ac09c6690a012af584eb092553d977bae933f078688e9e37ae703` |
| `$OUT/cards/card-7.html` | `027555634cbcaa34f37279f5ba0fe311b4a6c175bc5cbc5a1133b86d8c44eab8` |
| `$OUT/cards/card-8.html` | `463238b0e519eaecb4e1f491fb29d8d1bf09756440098d7db0d370f12bae922c` |
| `$OUT/cards/card-9.html` | `a8e445662b5e9d637fea895cb4762679885359dd6081c071db93963c996f3aa4` |
| `$OUT/cards/card-10.html` | `352a6ff90e31f66bf7a9ca2fc809142acc44c377cf495982cf9cce3bfedf2e25` |
| `$OUT/cards/card-11.html` | `93e1e96f85d8295e897aebe2ba4dac39c200ece5592057a36f7f97e56fadabbc` |
| `$OUT/cards/elements.tsv` | `c14377be13116e2bb277e0da9764c02b1c096f33c86f3311b031f3d9df6e88e0` |
| `$OUT/cards/claims.tsv` | `0471559b84097e7ca75efb3add4a7ce2caa5760293870863d47a71e19f3d5d73` |
| `$OUT/cards/card-1.png` | `0cb2b720104af85779b6777a602fc833cbd6657e56ddecf0ede9834302a6776b` |
| `$OUT/cards/card-2.png` | `7a41227179246465f3c373eb0a86c403fc9aead5955f5ad73a756aa726e7af09` |
| `$OUT/cards/card-3.png` | `1252bfc5d30b6cad6ba64c60c800c331b93a5e9971a8cd64f7e8a58236a972d2` |
| `$OUT/cards/card-4.png` | `d414f166bc200dcf6b2c68c370da1955bc252b11ba8d2605ef587862830c068f` |
| `$OUT/cards/card-5.png` | `51553717128d60cbe35b0de844c41e1651edbb2ffd7a33cf789ee81fde04e0fc` |
| `$OUT/cards/card-6.png` | `e3d1f6e9448aba3affee422a4b2626d7dcf8a510ee052b8ac39ca0a6c7921d94` |
| `$OUT/cards/card-7.png` | `314e0b706bd94a4188a1e226c14910638497c208ed10488d303b0636b6a72660` |
| `$OUT/cards/card-8.png` | `ad3ec88d416dcf5f2172c22074b8692302ebffc966efd3b165a02b003ab561d2` |
| `$OUT/cards/card-9.png` | `1cc5612e363cc27ea256f5e42c4ddf81af78ccf1e9dde495404772eb87bac7ba` |
| `$OUT/cards/card-10.png` | `fd7031953c7943a8652361eb7090103a5a67d57afed76d82dbfab224e8272e19` |
| `$OUT/cards/card-11.png` | `78fe6b8ba671dfb5cadea131d7ed689d4b8646eea334b1b294baa935d252a0c1` |
| `$OUT/cards/set-long.png` | `22322bffcb0710a302cf861feee9c5349ec83ed7f209c218b8147e0acb0bf3e1` |

With another browser version or another build of the fonts the pixels may differ while the HTML, and so every string, stays the
same: compare the HTML first, then the pictures.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/gdi_cards/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/gdi_cards/check_figure.py" --data "$DATA" --control
```

The first prints one line per rule (V, Q1 to Q4, D1, T, N1 to N3, R, P, X, C, the four kinds of line this set prints: M the
machine-transcript line, W the whose-words line, G the grade line, G0 the no-grade line; and WT, the passages that wait for their
reading on the page image; the rules are written at the head of `check_figure.py`) and ends `CHECK PASS 349 elements`. The
second plants 41 faults in memory, one at a time, and must report each by its rule, in this order: Q1 a quotation altered on the card and in its claim; Q1 a quotation without a claim added to a headline; Q2 a quotation lengthened past the word limit; Q3 two slide pieces run together as one quotation; Q4 a quotation pointed at a passage not checked; D1 a date changed by one day; D1 the talk dated off its posted title; T a posted title shortened; N1 a name altered by one letter; N1 a name's page misnamed; N2 a name the pages do not give these cards; N3 the office drawn without the redaction; R a role drawn that no checked passage gives; R a printed title altered; P a pronoun for a person; X a payment stated as done; X a proposal worded as carried out; C a count on the last card changed; V an element without a claim; M a transcript quotation run across two runs of the machine readings; M a card of the talk without its machine-transcript line; M a mark of the transcript inside a quotation; W a voice the transcript does not name, given a name; W GDI's sentence called USAID's words; W a question of the talk without its whose-words line; G a grade changed from the data release; G a quotation cleared by a row without its grade line; G0 a no-grade line over a passage the data release grades; G0 words of the talk without a grade or no-grade line; G a row id of the data release drawn on a card; Q2 a whole sentence cut short and kept past the word limit; WT G-0033, one of the five e-mails of USAID's reply, drawn where the set does not allow it; WT G-0035, one of the five e-mails of USAID's reply, drawn where the set does not allow it; WT G-0040, one of the five e-mails of USAID's reply, drawn where the set does not allow it; WT G-0048, one of the five e-mails of USAID's reply, drawn where the set does not allow it; WT G-0050, one of the five e-mails of USAID's reply, drawn where the set does not allow it; WT G-0017, a passage that waits and is not one of the five, drawn even when listed as allowed; WT G-0017, a passage that waits and is not one of the five, listed as read on the image since; WT G-0040 listed as read on the image since while its where still says not yet read; G the quotation cleared by row x1_35-032 without its grade line; P a pronoun for Vera Zakem in the who-line of February 13, 2023. It ends
`CONTROL PASS: 41 of 41 changes reported`.

## Names, roles and pronouns

`data/company.json` `people` is the one list of the people the cards name, each as a page prints the name, with the pages that print
it. A title is drawn only where a page prints it: Johnny Walsh ("Deputy Assistant Administrator for Democracy, Human Rights, and
Governance", the signature on p. 1 of "Great Talking to You (GDI)"), Clare Melford ("Co-founder & CEO, The Global Disinformation
Index", p. 2 of "Introduction at USAID on Democracy"), Vera Zakem ("Senior Technology and Policy Advisor", the signature block on p. 33 of the same file, on card 10's e-mail of
September 27, 2022; "Chief Digital Democracy and Rights Officer", the signature block that closes the e-mail of February 13, 2023,
p. 45 of the same file),
Daniel Stolkowski ("USAID Office of Security", the signature on p. 1 of "My Work Email Address") and, for the talk, Dr. Daniel Rogers
("co-founder and executive director at the Global Disinformation Index", as the host gives it, machine transcript p. 1). For the
others the cards give what the page shows: the address a message is written from (a usaid.gov or disinformationindex.org address).
A voice of the talk is named only as the checked passages give it; where the transcript prints no name, the card says so. The person at the Office of the
Director of National Intelligence who wrote the introduction of June 10, 2022 is not named: the files redact the name. No card prints
a pronoun for anyone outside a quotation; inside one, the only pronoun for a person is the page's own ("She is USAID's coordinator for
disinformation", of Diana Parzik).

## What the trial showed

`RUN.pack-trial.txt` is the record of the trial of this page's two blocks, run as written on a copy of this pack alone, placed at
`posted/gdi_cards/` in an otherwise empty folder, and on the data repository at release data-v1.2, read-only. `RUN.txt` is the record
of the trial at this place, `posted/gdi_cards/`, in copies of this repository's release before this pack and of release data-v1.2,
every command also run alone.
