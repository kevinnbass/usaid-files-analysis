# Eight names in the USAID Files

This folder is on the [`meta-cards` branch](../meta_cards/AHEAD_OF_RELEASE.md) ahead of the next release.
The [chart](usaid_names_01.png) counts 69 distinct files out of 459 across two releases. Each contains a
reference to at least one of eight selected people or public bodies.

The [reference table](data/references.tsv) gives a supporting page for each of the 96 combinations of a name
and a file. The [file list](data/union.tsv) shows the overlap. Sixteen files mention more than one selected
name. For example, publication-043 mentions NATO on PDF page 1 and the CIA on page 2. It contributes one
file to each of those rows and one to the total of 69.

The [selection rules](LIMITS.md) include government and country labels, quotations, a sign and a logo.
A reference alone cannot establish participation. The [guide](README.md) links to examples and the source files.

## Reproducing the chart

[REPRODUCE.md](REPRODUCE.md) gives the commands and [RUN.txt](RUN.txt) records the original run.
A second trial used read-only copies of the analysis repository at v1.12 and the data repository at v1.2.
The rebuilt picture matched byte for byte. All seven output hashes matched. The checker passed all 28 elements
and caught all 15 deliberate changes. The build, picture comparison, figure check and
control also passed separately.

[PACK.tsv](PACK.tsv) lists 24 files. [SHA256SUMS.txt](SHA256SUMS.txt) includes those files and `PACK.tsv`.
This branch notice sits outside both lists.

## Why the repository check reports differences

The branch still uses the v1.12 image comparison table. Running `python3 -I -B method/scripts/match_posted.py`
reported 2,223 differences before this entry and 2,256 after it. The 33 new differences are the missing comparisons
between this chart and the 33 images served with earlier posts. The checker flagged no new differences in the
earlier posts’ image matches or scores.
The [branch notice](../meta_cards/AHEAD_OF_RELEASE.md) explains the other differences.
