# Vera Zakem of USAID, October 7, 2022: "we need to get through the midterms without any leaks!"

![Vera Zakem of USAID: "we need to get through the midterms without any leaks!"](midterms_email_oct_7_2022.png)

The tables behind it: [every claim with its file and page](claims.tsv), [the quotations and dates](data/), [every line drawn](elements.tsv). [What it does not show](#limits). [Sources](#sources). [Check it](#check-it).

## Limits

- The administration chose which files to post. Nothing here is a share of USAID's work, money or dealings with anyone.
- The e-mail does not say what "leaks" means (publication-038, p. 1).
- The card shows what one official wrote. It shows no step that USAID took about an American election.
- The White House note says of the press article: "which NSF notes that it contains misinformation" (publication-038, p. 1).
- The card draws the last two sentences of the reply. The sentences before them name a researcher and are left out.
- USAID's later talking points report a letter to Congress in which the agency says that it "works exclusively overseas" (publication-123, p. 11).

## Sources

These are USAID Files, as usaid.gov posted them. The text of each page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data), release v1.2. Page numbers count from the start of the PDF.

| File | Title on usaid.gov | Pages used |
| --- | --- | --- |
| publication-038 | [You May Be Interested](https://www.usaid.gov/files/re-you-may-be-interested-98add711d1bb.pdf) | 1, 2 |

## Check it

Clone this branch and the data repository side by side, then run:

```sh
git clone --branch meta-cards https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
python3 -I -B usaid-files-analysis/posted/midterms_email_oct_7_2022/check_figure.py --data usaid-files-data
```

It finds every quotation on its page and ends with `CHECK PASS 27 elements`. To draw the pictures again, follow [REPRODUCE.md](REPRODUCE.md).

This folder is ahead of the next release: [AHEAD_OF_RELEASE.md](AHEAD_OF_RELEASE.md).
