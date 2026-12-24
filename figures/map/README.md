# The USAID Files name 58 countries and territories. Georgia and Ukraine lead, with 28 activities each

![World map shaded by the number of activities that name a country, and a list of the twelve named most: Georgia 28, Ukraine 28, Libya 19, Kenya 17 and eight more.](map.png)

An activity is one thing that the files show USAID, or a group it funds, doing, paying for, asking for or proposing. The first version of this catalogue has 410 that meet at least one of [six tests](../../TESTS.md). 248 of them name a country or territory in the quoted passages, and one that names two counts under both. The later version, with 610 activities, is in [places_68](../../posted/places_68/).

## Limits

This page does not show:

- **A share of USAID's work or budget.** The administration chose which files to post.
- **What USAID did or spent in a country.** The map counts the activities whose passages name it.
- **Work inside Russia.** The 4 activities under Russia name audiences there.
- **410 separate things.** 11 are whole programs, and their 45 named parts are counted as activities, too.

## Files

- Data: [every place with its count](../../versions/2026-12-07a/cuts/places.tsv) · [everything drawn](elements.tsv)
- Sources: The USAID Files, as posted on [usaid.gov](https://www.usaid.gov/). The text of every page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data).
- Rebuild: [how to draw the picture again](REPRODUCE.md)

## Check it

```sh
git clone https://github.com/kevinnbass/usaid-files-analysis.git
cd usaid-files-analysis
python3 -I -B figures/map/check_figure.py
```

The last line is `CHECK PASS 135 elements`.
