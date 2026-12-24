# The USAID Files document 36 activities for Ukraine: 23 paid for, 10 done, 3 only proposed

![15 numbered moves for Ukraine in the order of the dates that the documents print, and one without a date, each with the document's own words, the document and the page.](ukraine_timeline.png)

An activity is one thing that the files show USAID, or a group it funds, doing, paying for, asking for or proposing. "Paid for" means that a document shows USAID funding or presents the work as USAID's own program. "Done" means that it shows staff doing it and no funding. The picture draws those that plainly fit their test, with a line for the invasion of February 24, 2022. 13 of the 36 rest at least in part on one memo of February 14, 2022, with its attachments.

## Limits

This page does not show:

- **A share of USAID's work or budget.** The administration chose which files to post.
- **That one move caused another.** The numbers are an order, not a chain.
- **When each thing was done.** Many dates are those of the document that reports it. So moves 9, 11, 12 and 15 may be older than the invasion, although they stand below its line.
- **That a proposal was carried out.**
- **All 36.** Among those left out are activities that fit only loosely, likely doubles, mere lists of countries, and a few for want of room.

## Files

- Data: [every line of the picture with its document and page](claims.tsv) · [the passages on Ukraine](../sources/ukraine_2026-12-07c.tsv) · [everything drawn](elements.tsv)
- Sources: The USAID Files, as posted on [usaid.gov](https://www.usaid.gov/). The text of every page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data).
- Rebuild: [how to draw the picture again](REPRODUCE.md)

## Check it

```sh
git clone https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
cd usaid-files-analysis
python3 -I -B figures/ukraine_timeline/check_figure.py --data ../usaid-files-data
```

The last line is `CHECK PASS 153 elements`.
