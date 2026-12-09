# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder holds eleven cards and their long picture. It replaced, on 2026-12-09, a set of ten that stood at this path for an
hour (commit 920c219 of this branch): the ten are cards 1 to 9 and 11 of this set, with the counts of a set of ten; card 10
(USAID's e-mails on GDI's concept note, September 2022 to February 2023) is new, drawn after the words of its passages had been
read on the page images.

The folder is complete in itself: `REPRODUCE.md` (what the eleven cards show, the inputs, the command that rebuilds them, and
how to check every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and `SHA256SUMS.txt`
(its files with their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the 12 pictures came out byte for byte; the check
ended `CHECK PASS 349 elements` and its control `CONTROL PASS: 41 of 41 changes reported`; every command line of the two blocks,
run alone, exited 0.

The cards quote checked passages of a reading of the posted files for the Global Disinformation Index and its people, and rows
of the data release. That reading's own tables are not in this repository yet: `data/passages.tsv` of this folder holds the
passages the cards draw, each with its file, page and words, and `check_figure.py` finds every quotation on its page in the data
repository.

The release that lists the folder does not carry this note.
