# The BBC's charity, USAID and a Facebook page in Libya

This folder is on the [`meta-cards` branch](../meta_cards/AHEAD_OF_RELEASE.md) ahead of the next release.
The [card](CARD.png) sets a USAID slide of June 2023 over two passages from the charity's own pages. The [guide](README.md) has the sources, [LIMITS.md](LIMITS.md) what they do not show.

`python3 -IB build/count.py --check` ends with `count: PASS`. With a copy of the data repository it finds
every quotation from the files again on its page.

[PACK.tsv](PACK.tsv) lists 27 files. [SHA256SUMS.txt](SHA256SUMS.txt) includes those files and `PACK.tsv`.
This branch notice sits outside both lists.

## Why the repository check reports differences

The branch still uses the v1.12 image comparison table. Running `python3 -I -B method/scripts/match_posted.py`
reported 2,421 differences before this entry and 2,553 after it. The 132 new differences are the missing comparisons
between the four pictures of this folder, the card and three cuts, and the 33 images served with earlier posts.
The [branch notice](../meta_cards/AHEAD_OF_RELEASE.md) explains the other differences.
