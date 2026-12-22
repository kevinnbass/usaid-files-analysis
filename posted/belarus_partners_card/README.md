# USAID staff write to their contacts at Facebook and Google for two groups that work in Belarus, and the contacts take it up

![USAID staff write to their contacts at Facebook and Google for two groups that work in Belarus, and the contacts take it up](belarus_partners_card_01.png)

The tables behind it: [every claim with its file and page](claims.tsv), [the quotations and dates](data/), [every line drawn](elements.tsv). [What it does not show](#limits). [Sources](#sources). [Check it](#check-it).

## Limits

- The administration chose which files to post. Nothing here is a share of USAID's work, money or dealings with anyone.
- No page shows what Facebook then did about the group's page, or Google about the advertising account.
- Neither e-mail asks that anything be taken down. One is about a page whose reach fell after a warning, the other about a blocked advertising account.
- The writer takes the words "US-backed organization" from USAID's contact in Belarus, and adds "we haven't funded ePramova directly" (publication-232, p. 2). Of Rabochy Ruh the page says that it "has received advisory support already from USAID" (publication-233, p. 1).
- The full list is under "Limits" in [REPRODUCE.md](REPRODUCE.md).

## Sources

These are USAID Files, as usaid.gov posted them. The text of each page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data), release v1.2. Page numbers count from the start of the PDF.

| File | Title on usaid.gov | Pages used |
| --- | --- | --- |
| publication-232 | [Re: question about belarus](https://www.usaid.gov/files/re-question-about-belarus-5da4401ee717.pdf) | 2 |
| publication-233 | [Re: support with paid promotion on YT](https://www.usaid.gov/files/re-support-with-paid-promotion-on-yt-ff5d978c422a.pdf) | 1 |

## Check it

Clone this branch and the data repository side by side, then run:

```sh
git clone --branch meta-cards https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
python3 -I -B usaid-files-analysis/posted/belarus_partners_card/check_figure.py --data usaid-files-data
```

It finds every quotation on its page and ends with `CHECK PASS 46 elements`. To draw the pictures again, follow [REPRODUCE.md](REPRODUCE.md).

This folder is ahead of the next release: [AHEAD_OF_RELEASE.md](AHEAD_OF_RELEASE.md).
