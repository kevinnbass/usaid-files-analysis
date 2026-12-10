# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder holds five cards on what the posted files print about the Defense Department, 2021 to 2024. The first gives eight
files in the order written, each with its date, who wrote it and its words; it counts nothing. The others quote: an e-mail of
May 11, 2022 in which the director of USAID's Office of Civilian Military Cooperation welcomes a new colleague; a chat of
Dec. 17, 2021 between two USAID officials; a chat of March 29, 2022 between two USAID officials, message by message; and a
USAID paper of Oct. 31, 2022 answering the Administrator's questions. Each of the four has a last box that says, in the card's
own words, what the pages do not show. `LIMITS.md` says the same for the set and quotes whole USAID's own line on how its
work differs from the Department's.

The folder is complete in itself: `REPRODUCE.md` (what the five cards show, the inputs, the command that rebuilds them, and how
to check every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and `SHA256SUMS.txt` (its
files with their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the 5 pictures came out byte for byte; the 12
outputs its table lists had the sha256 it gives; the check ended `CHECK PASS 198 elements` and its control `CONTROL PASS: 65 of
65 changes reported`; every command line of the two blocks, run alone, exited 0.

What the cards rest on is not yet in a release. `data/rows.tsv` holds 251 rows on 219 passages of the reading of the posted
files that `posted/security_cards/` rests on, under the labels of its column `agency` (DoD among them); the note of that folder
says how the reading was made. Three rows of the reading are left out of `data/rows.tsv`, two because their page does not
settle the letters their agency rests on and one because it rests on a machine transcript; `data/held_waiting.tsv` lists them
with eleven rows whose words stand only in the OCR text of a page image that has not yet been read. None of the fourteen is
drawn. A passage under an agency says that the words name it, not that the agency did anything. The cards count no passages.

Every quotation the cards draw is found word for word by `check_figure.py`: inside its passage and on that passage's page of
the data repository's page texts, or among the words of a page that stand in no passage (`data/page_words.tsv`; messages of
the two chats, lines of the e-mail of May 11, 2022, lines of two later files). One of these is a sentence of the e-mail of
May 11, 2022 drawn whole: the passage of the reading stops inside it, and the page's text breaks the line after a slash
("disinformation/technology/" at a line end, "security/governance" on the next line), which the cards join as the page image
prints the line. Lines without quotation marks are the cards' own words; `data/card_words.tsv` gives what the page prints for
each, or the search behind a line that says what no page shows.

The release that lists the folder does not carry this note.
