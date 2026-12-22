# Migrant caravans on a list of asks for Meta, and the line USAID's own General Counsel drew

![Migrant caravans on a list of asks for Meta, and the line USAID's own General Counsel drew](guatemala_migrants_card_01.png)

The tables behind it: [every claim with its file and page](claims.tsv), [the quotations and dates](data/), [every line drawn](elements.tsv). [What it does not show](#limits). [Sources](#sources). [Check it](#check-it).

## Limits

- The administration chose which files to post. Nothing here is a share of USAID's work, money or dealings with anyone.
- The e-mail of March 20, 2021 calls itself "an informal inquiry" (publication-132, p. 1). It asks whether Facebook has policies on such groups. It does not ask that anything be removed.
- The list of asks prints no date, no writer and no addressee. No page in the files shows it sent, or an answer from Meta.
- USAID's own cautions stand on the card: the notes of September 7, 2023, and the briefer of April 9, 2024, "this meeting should not discuss specific Meta content or posts" (publication-083, p. 1).
- Whether the meeting planned for September 2023 took place was not searched.
- The full list is under "Limits" in [REPRODUCE.md](REPRODUCE.md).

## Sources

These are USAID Files, as usaid.gov posted them. The text of each page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data), release v1.2. Page numbers count from the start of the PDF.

| File | Title on usaid.gov | Pages used |
| --- | --- | --- |
| publication-083 | [04 09 24 Briefer for DAA Guilarte Meeting with Meta CAM](https://www.usaid.gov/files/04-09-24-briefer-for-daa-guilarte-meeting-with-meta-cam-097544194b54.pdf) | 1, 6 |
| publication-093 | [Asks for Meta from USAID Guate DGO & MO](https://www.usaid.gov/files/asks-for-meta-from-usaid-guate-dgo-mo-0a28a12a6103.pdf) | 1 |
| publication-132 | [Question regarding Facebook Groups that Target Migrants](https://www.usaid.gov/files/question-regarding-facebook-groups-that-target-migrants-1c6225e630d9.pdf) | 1 |
| publication-247 | [USAID Meta engagement](https://www.usaid.gov/files/usaid-meta-engagement-1721f9590765.pdf) | 1, 13, 14 |

## Check it

Clone this branch and the data repository side by side, then run:

```sh
git clone --branch meta-cards https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
python3 -I -B usaid-files-analysis/posted/guatemala_migrants_card/check_figure.py --data usaid-files-data
```

It finds every quotation on its page and ends with `CHECK PASS 39 elements`. To draw the pictures again, follow [REPRODUCE.md](REPRODUCE.md).

This folder is ahead of the next release: [AHEAD_OF_RELEASE.md](AHEAD_OF_RELEASE.md).
