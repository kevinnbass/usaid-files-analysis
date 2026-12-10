# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder holds five cards of what National Security Council staff of 2021 to 2024 themselves wrote, in e-mails kept in the
posted files: a roster of seven e-mails by date, and four cards on single threads or papers (the e-mails of September 12, 2022;
the e-mails of October 4, 2022 to google.com addresses, with the forward of December 22, 2022; USAID's notes of a meeting of
May 24, 2023 with two guests from the White House and the NSC; the e-mail of February 8, 2024 in the thread "Re: Anthropic").
`posted/white_house_cards/` shows the other side of the same mail: USAID's own papers about those bodies.

The folder is complete in itself: `REPRODUCE.md` (what the five cards show, the inputs, the command that rebuilds them, and how
to check every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and `SHA256SUMS.txt` (its
files with their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the 5 pictures came out byte for byte; the 12
outputs its table lists had the sha256 it gives; the check ended `CHECK PASS 228 elements` and its control `CONTROL PASS: 33 of
33 changes reported`; every command line of the two blocks, run alone, exited 0.

What the cards rest on is not yet in a release. `data/rows.tsv` holds 37 passages of a reading of the posted files for the
National Security Council, the White House and the Executive Office of the President. Each passage was written by two readers
and passed by two auditors; where the two readers differed in a field, the difference was ruled on against the page. Every
quotation the cards draw is found word for word inside its passage and on that passage's page of the data repository's page
texts by `check_figure.py`. The reading's own tables are not in this repository. The cards use a passage's words, its page,
whose words they are, the writer and the date the page prints; the readers' fields on what a passage shows and how were not
checked, are not in this folder, and no card rests on them. A quotation drawn as the NSC's own words is a passage in an NSC
staff member's own e-mail; the notes of May 24, 2023 are what a note-taker recorded a person as saying, not a transcript. No
card says what came of a request or a meeting.

The release that lists the folder does not carry this note.
