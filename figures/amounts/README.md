# The USAID Files print an amount of money for 45 of 363 activities. For 29 of them, one is shown paid for

![42 lines for the 29 activities with an amount shown paid for: the amount as printed, the document's own words for what it is for, the document and the page.](amounts_1_paid_for.png)

An activity is one thing that the files show USAID, or a group it funds, doing, paying for, asking for or proposing. "Paid for" means that a document shows USAID funding or presents the work as USAID's own program. These 363 plainly fit at least one of [six tests](../../TESTS.md), such as watching what people say or paying for messages. The first picture has the 29 activities with an amount that a document shows paid for, in 42 lines. One of these lines, $4,500,000 for a program in Mali, is only proposed. The second has 17 lines on 15 activities whose amounts are only planned, drafted, recommended or requested. Every amount stands as its document prints it.

![17 lines for the 15 activities whose amounts all stand in plans, drafts, recommendations or requests, with the same columns.](amounts_2_proposed.png)

## Limits

This page does not show:

- **A share of USAID's work or budget.** The administration chose which files to post.
- **A total.** The amounts are of different kinds and years, and the same money can stand on two lines. Lines printed in grey are the budget of a larger program that the activity belongs to.
- **That a proposed amount was spent.** The second picture shows plans and requests.
- **Every amount in the files.** Left out are 9 activities that do not plainly fit any test, and one whose amount could not be tied to it.

## Files

- Data: [every line with its document and page](claims.tsv) · [all amounts of the catalogue](../../versions/2026-12-07c/cuts/amounts.v2.tsv) · [everything drawn](elements.tsv)
- Sources: The USAID Files, as posted on [usaid.gov](https://www.usaid.gov/). The text of every page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data).
- Rebuild: [how to draw the picture again](REPRODUCE.md)

## Check it

```sh
git clone https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
cd usaid-files-analysis
python3 -I -B figures/amounts/check_figure.py --data ../usaid-files-data
```

The last line is `CHECK PASS 548 elements`.
