# 51 activities in the USAID Files are about asking platforms to remove, restrict or flag content. 24 of them name Meta or its products

![Bars by company: Facebook, Instagram and WhatsApp (Meta) 24, Google and YouTube 8, Twitter 4, no company named 20.](platforms.png)

An activity is one thing that the files show USAID, or a group it funds, doing, paying for, asking for or proposing. "Paid for" means that a document shows USAID funding or presents the work as USAID's own program. "Done" means that it shows staff doing it and no funding. Of the 24 that name Meta or its products, 6 are paid for, 8 are done and 10 are proposed. 8 name Google or YouTube, 4 name Twitter and 20 name no company. One that names two companies counts under both. The later version, with 90 activities, is in [platforms_90](../../posted/platforms_90/).

## Limits

This page does not show:

- **A share of USAID's work or budget.** The administration chose which files to post.
- **What the company did.** The count shows which company the quoted words name.
- **That a proposal was carried out.**
- **Separate things only.** 11 of all 410 activities in this version are whole programs, and their 45 named parts are counted, too.

## Files

- Data: [the counts by company](../../versions/2026-12-07a/cuts/platforms.v2.tsv) · [what was corrected in them](../../versions/2026-12-07a/cuts/ERRATA.md) · [every number of the picture](claims.tsv) · [everything drawn](elements.tsv)
- Sources: The USAID Files, as posted on [usaid.gov](https://www.usaid.gov/). The text of every page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data).
- Rebuild: [how to draw the picture again](REPRODUCE.md)

## Check it

```sh
git clone https://github.com/kevinnbass/usaid-files-analysis.git
cd usaid-files-analysis
python3 -I -B figures/platforms/check_figure.py
```

The last line is `CHECK PASS 47 elements`.
