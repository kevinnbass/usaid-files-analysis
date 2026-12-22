# USAID's staff on social media companies: "so we are not part of the conversation"

This folder is on the [`meta-cards` branch](../meta_cards/AHEAD_OF_RELEASE.md) ahead of the next release.
The [card](CARD.png) sets the line of the staff's notes over a sentence from a partner's email of 2022. The [guide](README.md) has the sources, [LIMITS.md](LIMITS.md) what they do not show.

`python3 -IB build/count.py --check` ends with `count: PASS`. With a copy of the data repository it finds
every quotation from the files again on its page.

[PACK.tsv](PACK.tsv) lists 24 files. [SHA256SUMS.txt](SHA256SUMS.txt) includes those files and `PACK.tsv`.
This branch notice sits outside both lists.

## Why the repository check reports differences

The branch still uses the v1.12 image comparison table. Running `python3 -I -B method/scripts/match_posted.py`
reported 2,652 differences before this entry and 2,751 after it. The 99 new differences are the missing comparisons
between the three pictures of this folder, the card and two cuts, and the 33 images served with earlier posts.
The [branch notice](../meta_cards/AHEAD_OF_RELEASE.md) explains the other differences.
