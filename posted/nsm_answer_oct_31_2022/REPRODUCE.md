# Reproducing The answer dated 10/31/2022 (one card)

For an agent that has only the two repositories: this analysis repository (ANALYSIS; this folder stands in it as `posted/nsm_answer_oct_31_2022/`) and the data repository (DATA, release data-v1.2, whose `usaid_files.sqlite` holds the page texts and the rows).

## What the figure shows

One card on one page of the USAID Files: publication-024 p. 1, USAID's answer to the Administrator's questions of October 30, 2022. It draws the heading and the drafter as printed; the question the answer is set under, "Whatever happened to NSM?" (text layer); and the answer's first two sentences, consecutive and whole (text layer). Those words are in no row of the data repository (the check tests that no-grade line against the rows of the page): the card gives them no grade and says so. Whose act each is stands as the page gives it: the draft is the committee's, the reboot is NSC's, and "The Suite" is printed as it stands, with no gloss. "NSM" is spelled out from the words of row x1_24-001 on the same page (OCR of the page image: the passage the page shows as an image). A second block draws USAID's own part from row x1_24-002, with its grade.

The card reads the data repository and no catalogue version. It draws from the data repository's `usaid_files.sqlite` (the page texts, the rows' grades and quotations, the posted titles and the number of files) and from this folder's own `data/`.
The author had not posted this card when this pack was built.

## The picture

Byte for byte the picture the build writes (`card-1.png`), under the name this pack gives it; 1290 pixels wide (430 CSS pixels at scale 3).

| file | build's name | pixels | sha256 | the card (kicker; headline) |
|---|---|---|---|---|
| `nsm_answer_oct_31_2022.png` | card-1.png | 1290 x 4104 | `3acadeeaca3d2eb3e215542a7a0e7af784088857737a7c23b52f50b4226713d9` | The answer dated 10/31/2022; The Administrator asked "Whatever happened to NSM?" The answer, drafted by Vera Zakem of USAID: the draft NSM "failed to square the challenges of domestic vs. foreign disinformation" |

## What is in this pack

| path | what it is |
|---|---|
| the picture | above |
| `elements.tsv` | every string drawn on the card (28): `element`, `card`, `kind`, `text`, `claims` (the claims it rests on) |
| `claims.tsv` | one line per claim (29): `id`, `kind`, `value`, `row`, `document`, `page`, `page_source`, `header_line`, `nature`, `split`, `basis`; the kinds are listed in `data/FIELDS.md` |
| `data/` | the card's specification (`story.tsv`), the scenes (`scenes.tsv`), every quotation (`quotes.tsv`), the masthead, fixed lines and the lists the check uses (`company.json`), the people the card draws (`NAMES_HELD.tsv`), the faults the check's control plants (`controls.tsv`); columns in `data/FIELDS.md` |
| `build/` | the card builder (`build_company_cards.py`, the Meta cards' builder with the changes its head lists), its CSS and fonts (`power_style.py`, the Meta cards' file unchanged), the browser capture (`capture_company_cards.py`, the Meta cards' file unchanged), `build/INPUTS.tsv` (every input with its sha256), `build/EXPECTED.sha256` (the 4 files the command below must write) |
| `check_figure.py` | checks every element of `elements.tsv` against its claims, the rows and the page texts (Python only; the Meta cards' check with the changes its head lists) |
| `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt` | the trial of this file's commands; the list of the pack's files; the sha256 of every file of the pack |

`elements.tsv` and `claims.tsv` are the builder's own, byte for byte: the command below writes them again (`$OUT/cards/elements.tsv`, `$OUT/cards/claims.tsv`) and `build/EXPECTED.sha256` gives their sha256.

## Inputs

Every input, with its sha256, is a line of `build/INPUTS.tsv`:

| input | sha256 |
|---|---|
| `data/story.tsv` (this pack) | `a9134953169a675e8bb0b3de326aca7c4afa4a248d786a2f52b597e99b4a3765` |
| `data/scenes.tsv` (this pack) | `a127e30765ffaded6f8b3ed7b663d4db745ebc353af6186bcb9155db0e7d10f3` |
| `data/quotes.tsv` (this pack) | `7e9e2569e93acde986208f457096c2217673b56e84e169c1180d90f7cbf1b607` |
| `data/company.json` (this pack) | `169f22fb48e802a4d09689452a1b071e3a135a9a844e66ef89deb0c59fd19247` |
| `data/NAMES_HELD.tsv` (this pack) | `9bf6344a3d9446c65cb0478b26b7ecf11cff7035fe5e2549dd8f190ae3bd94f9` |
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
python3 -I -B posted/nsm_answer_oct_31_2022/build/build_company_cards.py --data "$DATA" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/nsm_answer_oct_31_2022/build/EXPECTED.sha256")
cp "$OUT/cards/card-1.png" "$OUT/nsm_answer_oct_31_2022.png"
cmp "$OUT/cards/card-1.png" posted/nsm_answer_oct_31_2022/nsm_answer_oct_31_2022.png
```

The builder writes into `$OUT/cards/` the HTML card, `elements.tsv`, `claims.tsv`, `BUILD.txt`, the capture's job list (`capture_jobs.json`) and the picture; `sha256sum -c` compares the 4 files `build/EXPECTED.sha256` lists; `cp` gives the picture this pack's name in `$OUT/`, and `cmp` compares the picture the builder wrote, `$OUT/cards/card-1.png`, with this pack's (so that it also works alone). Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `3ef8fffbe790d17610c541e03c019dc9b9bffab1297824b21f6a2e1a89b0cd14` |
| `$OUT/cards/elements.tsv` | `2b27ee6154e95d1fb4f9606639a3dead823e253b473abf66bbf531d5252ff0bd` |
| `$OUT/cards/claims.tsv` | `2d9aecc0b3b41f58d296a7377c18006a1fdca90ae00c23f9619ec4419243b4b3` |
| `$OUT/cards/card-1.png` | `3acadeeaca3d2eb3e215542a7a0e7af784088857737a7c23b52f50b4226713d9` |

With another browser version or another build of the fonts the pixels may differ while the HTML, and so every string, stays the same: compare the HTML first, then the picture.

## How to check every element

```sh
cd "$ANALYSIS"
python3 -I -B posted/nsm_answer_oct_31_2022/check_figure.py --data "$DATA"
python3 -I -B posted/nsm_answer_oct_31_2022/check_figure.py --data "$DATA" --control
```

The first prints one line per rule (V, Q1 to Q3, D1, D2, G, T, R, N1, N3, N2, P1, P2, P3, C; the rules are written at the head of `check_figure.py`) and ends `CHECK PASS 28 elements`. The second plants 31 faults in memory, one at a time, and must report each by its rule: one word altered in each of the 8 quotations' claims (Q1) and in each of the 4 quotations as drawn (Q3), and the 19 faults of `data/controls.tsv`, each with its `what`. It ends `CONTROL PASS: 31 of 31 changes reported`.

## The names

`data/NAMES_HELD.tsv` is the one table of the people the card draws. Every person a page names on the card has `print_name` `yes` and is drawn by name and role, each as a page prints it (the form in `name_role_form`); the pages that print the name are in `name_at`, and rule N3 finds the name again on each of them; where the role stands on another page than the scene's, a line on the card names that file and page (rule T). Where a page prints no title, none is given. Setting a `print_name` to `no` makes rule N1 refuse the name anywhere on the card.

## The pronoun rule

A he, him, his, she or her for a person the card draws stands only where a page of the posted files prints a pronoun for that person (`data/NAMES_HELD.tsv` columns `pronoun`, `pronoun_at`, `pronoun_printed_as`; rule P3). This card prints none: every person's `pronoun` is `none`.

## What the trial showed

`RUN.txt` is the record of the trial of this page's two blocks, run exactly as written, three times, each on a new folder holding only this pack (at `posted/nsm_answer_oct_31_2022/`) and a copy of release data-v1.2's `usaid_files.sqlite`, both made read-only, from a shell whose environment held only PATH, HOME, TMPDIR, ANALYSIS, DATA and OUT; and of a control, the same command on a copy of the pack with one cell of `data/story.tsv` changed, whose picture must differ from this pack's.
