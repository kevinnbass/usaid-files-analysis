# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder holds five cards on the White House and National Security Council staff of 2021 to 2024 whose words stand in the
checked passages of the posted files: a roster of ten persons ranked by the number of passages, one official's eight e-mails by
date, and three cards on single threads (two e-mails of April 2022 kept in replies from a usaid.gov address; an account of a call
from YouTube of December 22, 2022 and its forward; questions and edits of August 26, 2022 to a USAID paper, with USAID's answer
and its White Paper for the NSC). `posted/white_house_cards/` and `posted/white_house_own_words_cards/` draw other passages of
the same reading; no quotation of this folder repeats one of theirs.

The folder is complete in itself: `REPRODUCE.md` (what the five cards show, the inputs, the command that rebuilds them, and how
to check every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and `SHA256SUMS.txt` (its
files with their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the 5 pictures came out byte for byte; the 12
outputs its table lists had the sha256 it gives; the check ended `CHECK PASS 273 elements` and its control `CONTROL PASS: 41 of
41 changes reported`; every command line of the two blocks, run alone, exited 0.

What the cards rest on is not yet in a release. `data/rows.tsv` holds 71 passages of a reading of the posted files for the
National Security Council, the White House and the Executive Office of the President. Each passage was written by one or two
readers, or proposed by a third reading of the page, and passed by two auditors (the column `route` says which); where two
readers differed in a field, the difference was ruled on against the page. Every quotation the cards draw is found word for
word inside its passage and on that passage's page of the data repository's page texts by `check_figure.py`; a few lines are
words of a page that stand in no passage (`data/page_words.tsv`), each found on its page the same way. The reading's own tables
are not in this repository. A passage counted for a person is what that person wrote in an e-mail, what a note-taker's notes of
a meeting record the person as saying (not a transcript), or what a press article reports the person as saying; the roster marks
which. The list of attendees on the third card is a list of who was to come: no card says who attended a meeting or what was
said at it.

The release that lists the folder does not carry this note.
