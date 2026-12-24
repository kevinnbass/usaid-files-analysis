# 109 activities in the USAID Files are about USAID's own image: 20 paid for, 32 done, 51 proposed, 6 discussed

![What USAID's website said the agency was for, beside the count of 109 activities on its own image, two priced proposals, and the names of the 85 that plainly fit.](own_image.png)

An activity is one thing that the files show USAID, or a group it funds, doing, paying for, asking for or proposing. "Paid for" means that a document shows USAID funding or presents the work as USAID's own program. "Done" means that it shows staff doing it and no funding. 85 of the 109 plainly fit the test and are named in the picture. The other 24 are no plain fit, for instance because they are routine work. Beside them stand two sentences from USAID's own website on what the agency was for.

## Limits

This page does not show:

- **A share of USAID's work or budget.** The administration chose which files to post.
- **109 separate campaigns.** The catalogue lists pairs that may be one activity under two names. If all of them were, there would be 83.
- **That a proposal was carried out.**
- **A sum.** Amounts stand only where a document prints them, and none is added to another.

## Files

- Data: [every line of the picture with its document and page](claims.tsv) · [the passages](../sources/T5_2026-12-07a.tsv) · [USAID's own sentences](../sources/baseline_usaid_own_statements.tsv) · [everything drawn](elements.tsv)
- Sources: The USAID Files, as posted on [usaid.gov](https://www.usaid.gov/). The text of every page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data). USAID's own sentences are from the Internet Archive's copies of usaid.gov, with their addresses in the table.
- Rebuild: [how to draw the picture again](REPRODUCE.md)

## Check it

```sh
git clone https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
cd usaid-files-analysis
python3 -I -B figures/own_image/check_figure.py --data ../usaid-files-data
```

The last line is `CHECK PASS 294 elements`.
