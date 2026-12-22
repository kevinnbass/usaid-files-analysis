# The question on the trusted list from the Moldova mission, and what the files print before and after it

![The question on the trusted list from the Moldova mission, and what the files print before and after it](moldova_list_card_01.png)

The tables behind it: [every claim with its file and page](claims.tsv), [the quotations and dates](data/), [every line drawn](elements.tsv). [What it does not show](#limits). [Sources](#sources). [Check it](#check-it).

## Limits

- The administration chose which files to post. Nothing here is a share of USAID's work, money or dealings with anyone.
- No page says in one sentence that the list USAID forwarded is the set of organizations Meta accepted. The card sets the pages in order of their dates.
- No page read for the card names an organization on the list.
- Meta's program has its own limit, and the card draws it: "we will only remove the content and accounts that are in violation of our Community Standards" (publication-211, p. 6).
- Meta's answers to the questions of December 17, 2022 are not in that file (publication-099).
- The full list is under "Limits" in [REPRODUCE.md](REPRODUCE.md).

## Sources

These are USAID Files, as usaid.gov posted them. The text of each page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data), release v1.2. Page numbers count from the start of the PDF.

| File | Title on usaid.gov | Pages used |
| --- | --- | --- |
| publication-099 | [Call with meta on Monday](https://www.usaid.gov/files/call-with-meta-on-monday-6cb211da9fe2.pdf) | 1 to 3 |
| publication-114 | [Fwd: From the WWU](https://www.usaid.gov/files/fwd-from-the-wwu-b4a797cca9c9.pdf) | 1, 2 |
| publication-190 | [Re: Meta Eastern Europe contact](https://www.usaid.gov/files/re-meta-eastern-europe-contact-3177031ca369.pdf) | 2, 3 |
| publication-211 | [Re: Trusted Partners](https://www.usaid.gov/files/re-trusted-partners-2b36e5762003.pdf) | 5 to 7 |
| batch-2-124 | [IRC External Engagement Subgroup Meeting Notes (Draft)](https://www.usaid.gov/files/221028%2C%20IRC%20External%20Engagement%20Meeting%20Notes%20-%20DRAFT.docx.pdf) | 1 |

## Check it

Clone this branch and the data repository side by side, then run:

```sh
git clone --branch meta-cards https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
python3 -I -B usaid-files-analysis/posted/moldova_list_card/check_figure.py --data usaid-files-data
```

It finds every quotation on its page and ends with `CHECK PASS 55 elements`. To draw the pictures again, follow [REPRODUCE.md](REPRODUCE.md).

This folder is ahead of the next release: [AHEAD_OF_RELEASE.md](AHEAD_OF_RELEASE.md).
