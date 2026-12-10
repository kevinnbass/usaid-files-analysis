# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder holds five cards on the State Department's Global Engagement Center (GEC) of 2020 to 2024 in the posted files. The
first gives the totals of a reading of the files for the GEC (229 checked passages, 206 distinct runs of words, 54 files, and
the passages by the year their file prints for them) with four quotations; it counts no kind of act. The others give one scene
each: a USAID staff chat of June 6, 2022 on announcing a USAID council, with what three other files show of it; the GEC's
e-mail of Dec. 9, 2022 to USAID on a briefing by Alphabet at the State Department, and USAID's forward of Dec. 13, 2022; what
USAID's briefers for two meetings at the State Department in 2023 say of the GEC; USAID's Summary of Conclusions of the
meeting of Sept. 13, 2023 with the GEC's Special Envoy, and a memo of Sept. 19, 2023.

The folder is complete in itself: `REPRODUCE.md` (what the five cards show, the inputs, the command that rebuilds them, and how
to check every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and `SHA256SUMS.txt` (its
files with their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the 5 pictures came out byte for byte; the 12
outputs its table lists had the sha256 it gives; the check ended `CHECK PASS 182 elements` and its control `CONTROL PASS: 62 of
62 changes reported`; every command line of the two blocks, run alone, exited 0.

What the cards rest on is not yet in a release. `data/rows.tsv` holds 277 rows on 229 passages of a reading of the posted
files for the State Department's Global Engagement Center. Each row was written by one or two readers, or proposed by a third
reading of the page, and passed by two auditors; where two readers differed in a field, the difference was ruled on against the
page. Every quotation the cards draw is found word for word inside its passage and on that passage's page of the data
repository's page texts by `check_figure.py`; one stands in a row of the data release (`data/released_rows.tsv`); some lines
are words of a page that stand in no passage (`data/page_words.tsv`), each found on its page the same way. The reading's own
tables are not in this repository. The column `kind` of `data/rows.tsv` is the reading's field for how a row stands to the GEC
(its own words, its act, words about it, a thing planned for it, asked of it or prepared for it); it is not a class of what a
passage is about, and no card counts by it. The Key Points of a briefer are words prepared
for a meeting: no card says they were said. The Summary of Conclusions is USAID's account of a meeting, with no writer printed.

The release that lists the folder does not carry this note.
