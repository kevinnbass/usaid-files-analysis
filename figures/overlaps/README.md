# 86 of 410 activities in the USAID Files meet two or more tests, most often messaging and USAID's own image (53)

![Bars for each pair of tests: messaging and USAID's own image 53, monitoring and messaging 16, platforms and monitoring 11, all others 6 or fewer.](overlaps.png)

An activity is one thing that the files show USAID, or a group it funds, doing, paying for, asking for or proposing. Each was held against [six tests](../../TESTS.md), such as asking platforms to remove content, watching what people say, or promoting USAID itself. 324 meet one test, 79 meet two, 6 meet three and one meets four. The same table for the later version, with 610 activities, is [here](../../cuts/overlaps.tsv).

## Limits

This page does not show:

- **A share of USAID's work or budget.** The administration chose which files to post.
- **Both tests in one passage.** Two different passages about the same activity are enough.
- **A link between messaging and image.** The largest pair is partly built in: a paid campaign about USAID's own reputation meets both tests.
- **410 separate things.** 11 are whole programs, and their 45 named parts are counted as activities, too.

## Files

- Data: [every pair with its count](../../versions/2026-12-07a/cuts/overlaps.tsv) · [everything drawn](elements.tsv)
- Sources: The USAID Files, as posted on [usaid.gov](https://www.usaid.gov/). The text of every page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data).
- Rebuild: [how to draw the picture again](REPRODUCE.md)

## Check it

```sh
git clone https://github.com/kevinnbass/usaid-files-analysis.git
cd usaid-files-analysis
python3 -I -B figures/overlaps/check_figure.py
```

The last line is `CHECK PASS 43 elements`.
