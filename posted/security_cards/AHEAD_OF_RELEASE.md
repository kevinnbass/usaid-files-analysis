# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder holds five cards on what the posted files print about the intelligence community, the Office of the Director of
National Intelligence and DHS' Disinformation Governance Board, 2022 to 2024. The first gives seven files in the order written,
each with its date, who wrote it and its words; it counts nothing. The others quote: the e-mail of USAID's Director of Security
of Aug. 18, 2022 on bringing on an analyst, the paper of Oct. 31, 2022 answering the Administrator, and notes of a call of
Feb. 1, 2023; two e-mails of introduction of 2022 signed "Office of the Director of National Intelligence" under a blacked-out
name, and what the pages show came of them; an information memo for the Administrator dated July 11, 2022, an e-mail on a chat
and an e-mail thread of 2022 on USAID's Information Resilience Council and DHS' board; and notes of the Council's senior
leadership meeting of May 24, 2023, with two White House guests.

The folder is complete in itself: `REPRODUCE.md` (what the five cards show, the inputs, the command that rebuilds them, and how
to check every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and `SHA256SUMS.txt` (its
files with their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the 5 pictures came out byte for byte; the 12
outputs its table lists had the sha256 it gives; the check ended `CHECK PASS 217 elements` and its control `CONTROL PASS: 62 of
62 changes reported`; every command line of the two blocks, run alone, exited 0.

What the cards rest on is not yet in a release. `data/rows.tsv` holds 252 rows on 220 passages of a reading of the posted files
for eight offices of the government outside USAID, under the labels of its column `agency`: DoD, DHS, intelligence community,
ODNI, CIA, DOJ, INR and FBI. Each row was written by two readers (154 rows) or by one (34), or is a third reader's proposal
(46) or the second reader's longer quotation (18); each was passed by two auditors, and where two readers differed in a field,
the difference was ruled on against the page. Two rows of the reading are left out of `data/rows.tsv` because their page does
not settle the letters their agency rests on; `data/held_waiting.tsv` lists them with one row that rests on a machine
transcript and eleven whose words stand only in the OCR text of a page image that has not yet been read. None of the fourteen
is drawn. A passage is a place the words stand. A passage under an agency says that the words name it, not that the agency did
anything, and a row that reports what others said about an agency is not a thing that agency did. The cards count no passages.
The column `kind` is the reading's field for how a row stands to an agency; it is not a checked class of act, and no card
counts by it. Every quotation the cards draw is found word for word by `check_figure.py`: inside its passage and on that
passage's page of the data repository's page texts (inside one piece of `drawn_as` where the passage has one), inside the one
row of the published data release a card quotes (`data/released_rows.tsv`), or among the words of a page that stand in no
passage (`data/page_words.tsv`). `whose_words` in `elements.tsv` says whose words each quotation is. Lines without quotation
marks are the cards' own words; `data/card_words.tsv` gives what the page prints for each. The reading's own tables are not in
this repository.

Two lines of the folder's tables, read against the pages after the pack was closed:

- `data/rows.tsv`, row N-0096 (publication-002 p. 14): its date column carries 6/16/2022, a line of the clearance page (p. 15)
  of the memo the row stands in. Card 4 prints the memo's own date line, July 11, 2022 (p. 11; `claims.tsv`, line `D:d0711`).
  The row's column is the reading's and follows in the reading's next round.
- `claims.tsv`, line `W:notwhat`: it says "text layer" of publication-063 p. 25. The data repository holds that page as
  "OCR of page image"; the quoted sentence was read on the page image.

The release that lists the folder does not carry this note.
