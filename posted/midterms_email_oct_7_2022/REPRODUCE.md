# Reproducing The e-mail of October 7, 2022 (one card)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as `posted/midterms_email_oct_7_2022/`) and the data repository (DATA, release data-v1.2, whose `usaid_files.sqlite` holds the page texts and the rows).

## What the figure shows

One card on one page of the USAID Files: publication-038 p. 1 (text layer), the e-mail thread "Re: you may be interested". From the top: the note of Thu, Oct 6, 2022, 8:49 PM from the White House Office of Science and Technology Policy, its two sentences whole, parenthesis included (grey bar); the forwarding line of Fri, Oct 7, 2022, 5:05 AM inside USAID, a sentence that stands inside the quotation of row x1_24-072 of the data repository, with that row's grade and a line on what the row grades; and the last two sentences of the reply of Friday, October 7, 2022, 8:58:33 AM, which are row x1_24-073 word for word, with that row's grade. Each person is drawn by name and role as a page prints them; the writer's title is the one the signature under the reply prints on p. 2 of the same file (a scanned page), and the card names that page. The note is in no row: the card gives it no grade and says so, and the check tests that no-grade line against the rows of the page. The reply's earlier sentences are not drawn, and no researcher is named or described.

The card reads the data repository and no catalogue version. It draws from the data repository's `usaid_files.sqlite` (the page texts, the rows' grades and quotations, the posted titles and the number of files) and from this folder's own `data/`.
The figure was posted on X on Dec 9, 4:29 PM US Central time (2026-12-09T22:29:58Z): https://x.com/kevinnbass/status/2130792095627538474.

## The picture

Byte for byte the picture the build writes (`card-1.png`), under the name this pack gives it; 1290 pixels wide (430 CSS pixels at scale 3).

| file | build's name | pixels | sha256 | the card (kicker; headline) |
|---|---|---|---|---|
| `midterms_email_oct_7_2022.png` | card-1.png | 1290 x 3519 | `79d7f0f4c37228ddb5dc5505c31287015f9a2283c58d5baa829ae63274c7fe71` | The e-mail of October 7, 2022; Vera Zakem of USAID: "we need to get through the midterms without any leaks!" |

## What is in this pack

| path | what it is |
|---|---|
| the picture | above |
| `elements.tsv` | every string drawn on the card (27): `element`, `card`, `kind`, `text`, `claims` (the claims it rests on) |
| `claims.tsv` | one line per claim (31): `id`, `kind`, `value`, `row`, `document`, `page`, `page_source`, `header_line`, `nature`, `split`, `basis`; the kinds are listed in `data/FIELDS.md` |
| `data/` | the card's specification (`story.tsv`), the scenes (`scenes.tsv`), every quotation (`quotes.tsv`), the masthead, fixed lines and the lists the check uses (`company.json`), the people the card draws (`NAMES_HELD.tsv`), the faults the check's control plants (`controls.tsv`); columns in `data/FIELDS.md` |
| `build/` | the card builder (`build_company_cards.py`, the Meta cards' builder with the changes its head lists), its CSS and fonts (`power_style.py`, the Meta cards' file unchanged), the browser capture (`capture_company_cards.py`, the Meta cards' file unchanged), `build/INPUTS.tsv` (every input with its sha256), `build/EXPECTED.sha256` (the 4 files the command below must write) |
| `check_figure.py` | checks every element of `elements.tsv` against its claims, the rows and the page texts (Python only; the Meta cards' check with the changes its head lists) |
| `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt` | the trial of this file's commands; the list of the pack's files; the sha256 of every file of the pack |

`elements.tsv` and `claims.tsv` are the builder's own, byte for byte: the command below writes them again (`$OUT/cards/elements.tsv`, `$OUT/cards/claims.tsv`) and `build/EXPECTED.sha256` gives their sha256.

## Inputs

Every input, with its sha256, is a line of `build/INPUTS.tsv`:

| input | sha256 |
|---|---|
| `data/story.tsv` (this pack) | `04d5c21eee95fc41f740fd4ed9cdef58ac812169ccfe08034567f50c46053c13` |
| `data/scenes.tsv` (this pack) | `9b16ef6e825deb9b598483f1e53a5d14fbcf8a4f2e2a7ad8ab673c8524e81c26` |
| `data/quotes.tsv` (this pack) | `f3f81f70b7832f9d0a95b56f84f5df52243672ebc2dccac31f3ba1a345bc8af1` |
| `data/company.json` (this pack) | `08ef0a9f068130b542d77e2c285fa288236685b2ba4bcebbc76149f9437a28ac` |
| `data/NAMES_HELD.tsv` (this pack) | `4bf68b9a7ef5e752b6f1b66637ca2a7b65a2c03c68a4aeddf991e7e82e6c7743` |
| `build/build_company_cards.py` (this pack) | `275aa24c03b57fe2710c7f7d7e916c46c279cbd0171f794b3f1064d59c2da0f5` |
| `build/power_style.py` (this pack) | `5f22510a624210c0854bbe660d4113d4e8618fa879918650c77d32647cd263b8` |
| `build/capture_company_cards.py` (this pack) | `1f5515dcc8b0e8c488dbb275dc9a845c146194cdc067419e70b30bb575dca203` |
| DATA's `usaid_files.sqlite` (release data-v1.2), opened read-only: tables `pages`, `rows`, `documents` | `4d2ed40a8c3f149838761dcf08932ca8871b07ef1a2aff4637ca52f14281c36d` |

`check_figure.py` reads the same: `elements.tsv`, `claims.tsv` and `data/` of this folder, and DATA's `usaid_files.sqlite`.

## Software

- Python 3 (tested: 3.14.4) with playwright 1.62.0 and Pillow 12.3.0. `check_figure.py` needs Python alone.
- Google Chrome 158.0.8127.88, which Playwright starts through its channel "chrome" (`--browser chrome`).
- HOME must be a writable folder (Chrome writes its settings there). Where TMPDIR is not set the builder makes a new temporary folder for the browser.
- The card is HTML; the capture loads it, waits for its fonts, measures its height, and takes a screenshot of 430 CSS pixels at scale 3.

## Fonts

The card's HTML names the six font files of the Meta cards (`posted/meta_cards/REPRODUCE.md`, "Fonts"; Debian and Ubuntu packages `fonts-inter` and `fonts-noto-core`): Inter Regular, Medium, SemiBold and Bold under `/usr/share/fonts/opentype/inter/`, Noto Serif Regular and Bold under `/usr/share/fonts/truetype/noto/`, with the sha256 that file gives.

## The command

Set ANALYSIS (this repository), DATA (the data repository) and OUT (a folder that does not exist yet), with a `python3` on PATH that has the packages above:

```sh
cd "$ANALYSIS"
python3 -I -B posted/midterms_email_oct_7_2022/build/build_company_cards.py --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/midterms_email_oct_7_2022/build/EXPECTED.sha256")
cp "$OUT/cards/card-1.png" "$OUT/midterms_email_oct_7_2022.png"
cmp "$OUT/cards/card-1.png" posted/midterms_email_oct_7_2022/midterms_email_oct_7_2022.png
```

The builder writes into `$OUT/cards/` the HTML card, `elements.tsv`, `claims.tsv`, `BUILD.txt`, the capture's job list (`capture_jobs.json`) and the picture; `sha256sum -c` compares the 4 files `build/EXPECTED.sha256` lists; `cp` gives the picture this pack's name in `$OUT/`, and `cmp` compares the picture the builder wrote, `$OUT/cards/card-1.png`, with this pack's (so that it also works alone). Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `bc6d1c13eeaa578e012b3c9fd07c94ba33f68bb5509f89d6bd24b8423d34ed71` |
| `$OUT/cards/elements.tsv` | `1a626e6cd87ffc7b52765625cc4250b7a3ef7cadcee1dc2338fdad2d7235bc1b` |
| `$OUT/cards/claims.tsv` | `f96e36744444252a099fdfa128638d35f824c9b381f16b84b1a54aecc25edb6e` |
| `$OUT/cards/card-1.png` | `79d7f0f4c37228ddb5dc5505c31287015f9a2283c58d5baa829ae63274c7fe71` |

With another browser version or another build of the fonts the pixels may differ while the HTML, and so every string, stays the same: compare the HTML first, then the picture.

## How to check every element

```sh
cd "$ANALYSIS"
python3 -I -B posted/midterms_email_oct_7_2022/check_figure.py --data "$DATA"
python3 -I -B posted/midterms_email_oct_7_2022/check_figure.py --data "$DATA" --control
```

The first prints one line per rule (V, Q1 to Q3, D1, D2, G, T, R, N1, N3, N2, P1, P2, P3, C; the rules are written at the head of `check_figure.py`) and ends `CHECK PASS 27 elements`. The second plants 25 faults in memory, one at a time, and must report each by its rule: one word altered in each of the 5 quotations' claims (Q1) and in each of the 3 quotations as drawn (Q3), and the 17 faults of `data/controls.tsv`, each with its `what`. It ends `CONTROL PASS: 25 of 25 changes reported`.

## The names

`data/NAMES_HELD.tsv` is the one table of the people the card draws. Every person a page names on the card has `print_name` `yes` and is drawn by name and role, each as a page prints it (the form in `name_role_form`); the pages that print the name are in `name_at`, and rule N3 finds the name again on each of them; where the role stands on another page than the scene's, a line on the card names that file and page (rule T). Where a page prints no title, none is given. Setting a `print_name` to `no` makes rule N1 refuse the name anywhere on the card.

## The pronoun rule

A he, him, his, she or her for a person the card draws stands only where a page of the posted files prints a pronoun for that person (`data/NAMES_HELD.tsv` columns `pronoun`, `pronoun_at`, `pronoun_printed_as`; rule P3). This card prints none: every person's `pronoun` is `none`.

## What the trial showed

`RUN.txt` is the record of the trial of this page's two blocks, run exactly as written, three times, each on a new folder holding only this pack (at `posted/midterms_email_oct_7_2022/`) and a copy of release data-v1.2's `usaid_files.sqlite`, both made read-only, from a shell whose environment held only PATH, HOME, TMPDIR, ANALYSIS, DATA and OUT; and of a control, the same command on a copy of the pack with one cell of `data/story.tsv` changed, whose picture must differ from this pack's.
