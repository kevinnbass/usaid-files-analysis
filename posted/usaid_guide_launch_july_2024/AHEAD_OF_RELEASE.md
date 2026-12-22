# Samantha Power's script for a closed USAID meeting

This folder is on the [`meta-cards` branch](../meta_cards/AHEAD_OF_RELEASE.md) ahead of the next release.
The [card](CARD.png) sets two phrases of the script of July 23, 2024 over their cuts, with two cuts from the plan
for the meeting. The [guide](README.md) has the meeting, the dates and the papers, [LIMITS.md](LIMITS.md) what they do not show.

`python3 -IB build/count.py --check` ends with `count: PASS`. With a copy of the data repository it finds
every quotation again on its page.

[PACK.tsv](PACK.tsv) lists 28 files. [SHA256SUMS.txt](SHA256SUMS.txt) includes those files and `PACK.tsv`.
This branch notice sits outside both lists.

## Why the repository check reports differences

The branch still uses the v1.12 image comparison table. Running `python3 -I -B method/scripts/match_posted.py`
reported 2,256 differences before this entry and 2,421 after it. The 165 new differences are the missing comparisons
between the five pictures of this folder, the card and four cuts, and the 33 images served with earlier posts.
The [branch notice](../meta_cards/AHEAD_OF_RELEASE.md) explains the other differences.
