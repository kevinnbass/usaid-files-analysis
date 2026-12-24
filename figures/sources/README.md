# The passages behind three pictures: 62 on Georgia, 72 on Ukraine and 269 on USAID's own image

In the first three tables, each line is one passage of the USAID Files: its exact words, the document, the page, the activity it belongs to and how firmly the document shows it, from paid for down to only discussed. The fourth has sentences from USAID's old website. The pictures were drawn from these tables.

| Table | What is in it | Lines | Activities | Picture |
| --- | --- | ---: | ---: | --- |
| [georgia_2026-12-07a.tsv](georgia_2026-12-07a.tsv) | passages on Georgia | 62 | 28 | [Georgia](../georgia_timeline/) |
| [ukraine_2026-12-07c.tsv](ukraine_2026-12-07c.tsv) | passages on Ukraine | 72 | 36 | [Ukraine](../ukraine_timeline/) |
| [T5_2026-12-07a.tsv](T5_2026-12-07a.tsv) | passages on USAID's own image | 269 | 109 | [USAID's own image](../own_image/) |
| [baseline_usaid_own_statements.tsv](baseline_usaid_own_statements.tsv) | what USAID's website said the agency was for | 6 | | [USAID's own image](../own_image/) |

## Limits

These tables do not show:

- **A share of USAID's work or budget.** The administration chose which files to post.
- **Everything the files say on these subjects.** They hold the passages that meet at least one of [six tests](../../TESTS.md).
- **The later catalogue for Georgia and for USAID's own image.** Those two are from the first version, with 410 activities. Ukraine is from the later one, with 610. All passages of the later one are in [activity_rows.tsv](../../activities/activity_rows.tsv).

## Sources

The USAID Files, as posted on [usaid.gov](https://www.usaid.gov/). The text of every page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data). The sentences from USAID's website are the Internet Archive's copies, each with its address in the table.

## Check it

```sh
git clone https://github.com/kevinnbass/usaid-files-analysis.git
cd usaid-files-analysis
sha256sum -c MANIFEST.sha256
```

Every line must end with `OK`. The check of each picture holds its own table against the pages of the files.
