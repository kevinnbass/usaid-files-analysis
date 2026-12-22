# At least one of eight selected names is in 69 of the 459 USAID Files

![File counts for eight selected names in the USAID Files](usaid_names_01.png)

A review of both releases found **at least one of these eight names in 69 of the 459 files**. The count includes government and country labels, headlines, quoted claims, a sign and a logo. The same material can appear in separate files. A reference alone cannot establish that anyone took part.

[Open the square chart](usaid_names_01.png) · [Read the counts and file IDs](data/counts.tsv) · [Find the page for each reference](data/references.tsv) · [See which files overlap](data/union.tsv)

| Person or public body | Files | An example |
| --- | ---: | --- |
| White House | 28 | An email refers to a White House fact sheet. |
| Joe Biden | 19 | A set of seminar notes credits Biden with an announcement. |
| Vladimir Putin | 12 | Three slide files repeat a comparison about public approval of Russia. |
| World Health Organization | 11 | The same announcement names the organization in two email chains. |
| North Atlantic Treaty Organization | 11 | USAID comments on a method for assessing risks. |
| Central Intelligence Agency | 7 | A photograph shows a sign with the initials CIA. |
| U.S. Centers for Disease Control and Prevention | 6 | One file shows a logo. Another describes a meeting. |
| Bill Gates | 2 | Both files repeat a graphic and a podcast listing. |

The eight counts add up to 96 because **16 files refer to more than one of these names**. For example, publication-043 mentions NATO on PDF page 1 and the CIA on PDF page 2. It contributes one file to each of those rows and one to the total of 69.

## Check the evidence

[The page table](data/references.tsv) gives one supporting page for every name in every counted file. The PDF link, source address and SHA-256 identify the original. Page numbers count from the start of the PDF, including covers. If the PDF downloads, open it at the indicated page.

[The examples](data/context.tsv) give short passages, locations and context. The extra pages in that table add no files to the count. [The limits](LIMITS.md) explain the choice of names and the difference between a mention, a proposal and an action.

[Rebuild the chart and check the counts](REPRODUCE.md) with this folder and [USAID Files data v1.2](https://github.com/kevinnbass/usaid-files-data). The [listing](https://github.com/kevinnbass/usaid-files-data/blob/main/proof/official_listing.tsv) identifies the two sets of files.

The files are on [usaid.gov](https://www.usaid.gov/). With this branch and the data repository side by side:

```sh
git clone --branch meta-cards https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
python3 -I -B usaid-files-analysis/posted/usaid_names/check_figure.py --data usaid-files-data
```

It ends with `CHECK PASS 28 elements`.
