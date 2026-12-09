# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder is complete in itself: `REPRODUCE.md` (what the ten cards show, the inputs, the command that rebuilds them, and how to
check every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and `SHA256SUMS.txt` (its files
with their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the 11 pictures came out byte for byte; the check
ended `CHECK PASS 315 elements` and its control `CONTROL PASS: 36 of 36 changes reported`; every command line of the two blocks,
run alone, exited 0. One sentence of `REPRODUCE.md` (how the 40 passages were checked: 24, 14 and 2) was made exact after the
builder's own trial; no command and no other file of the pack changed, and `PACK.tsv` and `SHA256SUMS.txt` give its sha256 as it
stands.

The cards quote checked passages of a reading of the posted files for the Global Disinformation Index and its people, and four
rows of the data release. That reading's own tables are not in this repository yet: `data/passages.tsv` of this folder holds the
passages the cards draw, each with its file, page and words, and `check_figure.py` finds every quotation on its page in the data
repository.

The release that lists the folder does not carry this note.
