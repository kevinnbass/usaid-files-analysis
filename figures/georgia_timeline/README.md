# The USAID Files document 28 activities for Georgia: 22 paid for, 3 done, 3 only proposed

![15 numbered moves for Georgia in the order of the dates that the documents print, and one without a date, each with the document's own words, the document and the page.](georgia_timeline.png)

An activity is one thing that the files show USAID, or a group it funds, doing, paying for, asking for or proposing. "Paid for" means that a document shows USAID funding or presents the work as USAID's own program. "Done" means that it shows staff doing it and no funding. The picture draws those that plainly fit their test. Beside them, in green, stand Facebook's own words on Georgia, from reports of December 2019 and May 2020. Those are not USAID Files. 12 of the 28 rest at least in part on one review, written for USAID by its contractor NORC in August 2023.

## Limits

This page does not show:

- **A share of USAID's work or budget.** The administration chose which files to post.
- **That one move caused another.** The numbers are an order, not a chain.
- **When each thing was done.** Most dates are those of the document that reports it.
- **That Facebook means the group in USAID's memo.** The figures of its report are close to the memo's, and it does not name the group.
- **All 28.** Among those left out are activities that fit only loosely, likely doubles and mere lists of countries.

## Files

- Data: [every line of the picture with its document and page](claims.tsv) · [the passages on Georgia](../sources/georgia_2026-12-07a.tsv) · [everything drawn](elements.tsv)
- Sources: The USAID Files, as posted on [usaid.gov](https://www.usaid.gov/). The text of every page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data).
- Rebuild: [how to draw the picture again](REPRODUCE.md)

## Check it

```sh
git clone https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
cd usaid-files-analysis
python3 -I -B figures/georgia_timeline/check_figure.py --data ../usaid-files-data
```

The last line is `CHECK PASS 150 elements`.
