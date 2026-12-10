# Reproducing the cards on USAID, the intelligence community and DHS, 2022 to 2024 (5 cards)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as `posted/security_cards/`) and the
data repository (DATA, whose `usaid_files.sqlite` holds the page texts).

## What the figure shows

What USAID's own files, posted on usaid.gov as the USAID Files, print about the intelligence community, the Office of the Director of
National Intelligence and the fate of DHS' Disinformation Governance Board, 2022 to 2024. Card 1: seven files in the order written, each
with its date, who wrote it and the words. Card 2: the Director of Security's e-mail of Aug. 18, 2022, the paper of Oct. 31, 2022 answering
the Administrator, and notes of a call of Feb. 1, 2023. Card 3: two e-mails of introduction of 2022 signed "Office of the Director of
National Intelligence" under a blacked-out name, and what the pages show came of them, up to USAID's answers of Sept. 26, 2022 and
Feb. 13, 2023. Card 4: the Information Resilience Council of 2022 and DHS' board: an information memo for the Administrator dated
July 11, 2022 (Tab 1 of the briefer for the Council's kick-off), an e-mail on a chat, an e-mail thread. Card 5: notes of the Council's senior leadership meeting of May 24, 2023,
with two White House guests.

## What the cards count

Nothing but the number of files posted (the foot). No count by agency, kind or year and no share: the cards quote 18 checked
passages and 1 row of the published data release, and draw each as the words it is (an e-mail, a paper, notes, talking points, drafted content).

## Quotations, names, and the cards' own words

Every quotation stands word for word inside one checked passage (`data/rows.tsv`), inside one piece of `drawn_as` where the passage has one,
and on that passage's page; or it is words of a page in no passage (`data/page_words.tsv`), read on the page by the keepers of the data, and
checked on its page. `whose_words` in `elements.tsv` says whose: a USAID official's e-mail (`usaid_email`), a USAID paper or briefer
(`usaid_memo`), notes of a meeting or a call (`usaid_notes`), talking points (`usaid_tp`), content drafted and due (`usaid_draft`), the writer
whose name is blacked out who signs "Office of the Director of National Intelligence" (`odni_email`), a sender whose name is blacked out
(`unnamed_email`). Plain lines without quotation marks are the cards' own words: `data/card_words.tsv` gives what the page prints. Names and
roles: `data/people.tsv`, with the line of the names table, the checked row or the page each rests on. The letters IC are glossed only where
the same page prints "intelligence community". Rows held or waiting for their page image (`data/held_waiting.tsv`) are never drawn.

`data/rows.tsv` is the checked table (sha256 `828118b3bed9d66ab1bbda2397b13c37186ec19179c978d9afada182bee90b56`, 254 rows) joined to its passage groups (sha256
`b4d275e5489a38ac54dfda62790f53e4d8348bb1472356c0540e14368a62273e`); `whose` is this pack's column. It holds 252 rows: the two rows the keepers of the data hold
for their agency, N-0247 and N-0173, are left out of it, and `data/held_waiting.tsv` keeps them with the other rows held or waiting.
`data/released_rows.tsv` holds the one row of the published data release a card quotes (x1_35-032, publication-063 p. 42).

## The pictures

| file | build's name | sha256 | headline |
|---|---|---|---|
| `security_card_01.png` | card-1.png | `7afb063d2f219c152feaa78d59c696a4238d3e0aa6026f9efb1bcab144ef0f41` | In 2022 USAID's Director of Security wrote of bringing on an analyst "to help bring in IC products/information into the Agency" |
| `security_card_02.png` | card-2.png | `a6028a4142ec1ca5de9279b9c035b7c413c2775d4d6ff1d9ecb1b941a5abff69` | 2022, USAID's Director of Security: "we are in the process of bringing on a specialized contract disinformation Intel analyst" |
| `security_card_03.png` | card-3.png | `969f6ffe1929966dc5b326110ff33dd9ae6b73f302d72a049e2356c472ab25e3` | 2022: an e-mail signed "Office of the Director of National Intelligence" introduces Meta's Director for Global Threat Disruption to two USAID officials |
| `security_card_04.png` | card-4.png | `f4238a93d62e2753f4a8aa44f96c44e4822d6b8300354a630beb3ee5764ce952` | 2022, a USAID deputy assistant administrator: "we're under instructions to keep that extremely non-public (due to a PR disaster that DHS experienced over a similar body)" |
| `security_card_05.png` | card-5.png | `6d4e85a56a9c9379ac781dddced6b7dc67bf956ca50b5fd1a2cf946a88589f06` | 2023, a USAID official to two White House guests, in the notes: "where would you have us use NSC/IC support to protect NS efforts and protect our reputation?" |

## Files

`elements.tsv`: every string drawn (217). `claims.tsv`: what each rests on (133). `data/`: the inputs. `build/`: the builder, its fonts, the browser capture, `INPUTS.tsv`, `EXPECTED.sha256`.
`check_figure.py`: checks every element. `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt`: the trial, the list of files, their sha256.

## Inputs

| input | sha256 |
|---|---|
| `data/cards.json` (this pack) | `add0277c6493048a20bd50ab866862acebc7df905f543f3e38e3f73003b5bb94` |
| `data/rows.tsv` (this pack) | `c42a87be55631b684971ac7e4a30598dd22c238bc887a6c08d21c36c560c33c4` |
| `data/quotes.tsv` (this pack) | `cebe0c7573c25b404614e22dbd14318613440fe6c0aabf48618ce481ad64af4a` |
| `data/dates.tsv` (this pack) | `ce4324b294b1ebd6c1fc99850cb3a7471ecb9a92ee378138f8be5754ffb3fe7f` |
| `data/people.tsv` (this pack) | `72d6e462fd644352298adeb3e7aa4e9b435a965267afe06b73c8db8ca8d5f1b9` |
| `data/page_words.tsv` (this pack) | `d2e6545c9adf8b4968ba41c5d7cb80217bc75be2451688eb78ed695662233234` |
| `data/released_rows.tsv` (this pack) | `cc3ad8aed53a24be77031684d65cc2154816ffe280dfe6f4f21273cab983e097` |
| `data/card_words.tsv` (this pack) | `dd27bb4dc75749872a5bb5c2b7484540cf24a47941b2a8132d734619b88cad08` |
| `data/earlier_cards.tsv` (this pack) | `e4358af8992e5ffaa9bf669a270aca70b683ce22996c503c46a17ebce6882d07` |
| `data/held_waiting.tsv` (this pack) | `07a75cd6c3ee0a6ac2d4b083bc3aad6820ceb3140a210c1b25fefc30adac94bf` |
| `build/build_cards.py` (this pack) | `380e392896b67f8680f509fb8d803e77641f87f1109ca703bbda51ce2f3c7b6c` |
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
python3 -I -B "$ANALYSIS/posted/security_cards/build/build_cards.py" --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/security_cards/build/EXPECTED.sha256")
for i in 1 2 3 4 5; do cp "$OUT/cards/card-$i.png" "$OUT/security_card_0$i.png"; done
for i in 1 2 3 4 5; do cmp "$OUT/cards/card-$i.png" "$ANALYSIS/posted/security_cards/security_card_0$i.png"; done
```

Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `68e1f88055f032d93b4c5202ac229dadfe3781abfdb4b33725f7d5aa6665f12e` |
| `$OUT/cards/card-2.html` | `30176a843cd15e224b2a4034cbe5c908222b53f90a14c223d6091c434d6d616f` |
| `$OUT/cards/card-3.html` | `1a619be2a737717c60f23139aa5a5198df2488b578f599d18b7d6d372d47c557` |
| `$OUT/cards/card-4.html` | `b5df37fe8191b39a6ee4fcd76d7f810e1685b5ec4308d80405ec307ffa1bfe73` |
| `$OUT/cards/card-5.html` | `4a7fea1d8f7d5fe8dda01589906ca8862563b0796a53621ace73b39e9b9dcd9c` |
| `$OUT/cards/elements.tsv` | `214c98cad9baa54ab4926bf2ae2c4b5c3e725d6483dd461b779ca9cbce213164` |
| `$OUT/cards/claims.tsv` | `4a81e25e7b513fdc4b056256844d251a8608d80b53345ef16254b7f246295404` |
| `$OUT/cards/card-1.png` | `7afb063d2f219c152feaa78d59c696a4238d3e0aa6026f9efb1bcab144ef0f41` |
| `$OUT/cards/card-2.png` | `a6028a4142ec1ca5de9279b9c035b7c413c2775d4d6ff1d9ecb1b941a5abff69` |
| `$OUT/cards/card-3.png` | `969f6ffe1929966dc5b326110ff33dd9ae6b73f302d72a049e2356c472ab25e3` |
| `$OUT/cards/card-4.png` | `f4238a93d62e2753f4a8aa44f96c44e4822d6b8300354a630beb3ee5764ce952` |
| `$OUT/cards/card-5.png` | `6d4e85a56a9c9379ac781dddced6b7dc67bf956ca50b5fd1a2cf946a88589f06` |

With another browser or font build the pixels may differ while the HTML, and so every string, stays the same: compare the HTML first.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/security_cards/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/security_cards/check_figure.py" --data "$DATA" --control
```

The first ends `CHECK PASS 217 elements`. The second plants 62 faults in memory, one at a time, each of which its own rule must report; it ends `CONTROL PASS: 62 of 62 changes reported`.

## What the trial showed

`RUN.txt`: the two blocks above run as written on a copy of this pack alone, placed at `posted/security_cards/` in an otherwise empty folder, and on the data repository, read-only.
