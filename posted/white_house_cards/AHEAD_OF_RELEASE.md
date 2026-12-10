# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder holds five cards: an overview of twelve of the posted papers in which USAID's own words or the posted title name the
National Security Council, the Deputies Committee, an Interagency Policy Committee or the White House, and four cards on single
papers. They are USAID's papers about those bodies, not those bodies' own papers. Two of the twelve papers are drawn on cards of
their own, `posted/midterms_email_oct_7_2022/` and `posted/nsm_answer_oct_31_2022/`; the overview points to them.

The folder is complete in itself: `REPRODUCE.md` (what the five cards show, the inputs, the command that rebuilds them, and how
to check every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and `SHA256SUMS.txt` (its
files with their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the 5 pictures came out byte for byte; the 12
outputs its table lists had the sha256 it gives; the check ended `CHECK PASS 157 elements` and its control `CONTROL PASS: 34 of
34 changes reported`; every command line of the two blocks, run alone, exited 0.

The cards quote rows of the data release, each quotation word for word inside its row's first or second quotation and on its
page, with the row's grade; five lines are words of a page that stand in no row (`data/page_words.tsv`: three headings or
lines, and two quotations of the paper of October 31, 2022 on card 2), each found on its page by `check_figure.py`. A reading of the posted files for the
White House, the National Security Council and the Executive Office of the President was under way when this folder was made;
its tables are not in this repository, and no card rests on them.

The release that lists the folder does not carry this note.
