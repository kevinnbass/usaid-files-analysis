# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder holds two cards on Twitter in two of the files usaid.gov posted. The first file is a readout of a briefing by
Alphabet dated December 7, 2022: card 1 gives the attendees as its first page lists them and Google's remark on Twitter on
p. 4, whole, with its condition. The second file is an undated USAID draft, posted as "IIR Mission Guidance: Trust and Safety
Section (Draft)": card 1 gives its sentence on Twitter and the sentence after it. A last box says, in the card's own words,
what the pages do not show. Card 2 is an alternate of card 1, added on 2026-12-10 after the folder was first pushed: the same
two files and the same last box, with Google's remark as its headline and the draft's sentence second; it leaves out the
draft's next sentence, which card 1 draws, and `data/drawn_in_part.tsv` says so. Card 1, its 36 elements and its picture are
the bytes first pushed. The cards count nothing.

One line of each card rests on a record that is not one of the USAID files. The day Oct. 27, 2022 is the day Twitter's Form
8-K, filed Oct. 31, 2022, gives for the close of its merger; no USAID file prints that day or names the buyer. The filing is
saved whole in `data/outside_sources/`, beside EDGAR's list of the filer's filings, which gives the day it was filed;
`data/outside_sources.tsv` has a row for each, with its address, its sha256 and the words used.

The folder is complete in itself: `REPRODUCE.md` (what the cards show, the inputs, the command that rebuilds them, and how to
check every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and `SHA256SUMS.txt` (its
files with their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the 2 pictures came out byte for byte; the 6 outputs
its table lists had the sha256 it gives; the check ended `CHECK PASS 75 elements` and its control `CONTROL PASS: 53 of 53
changes reported`; every command line of the two blocks, run alone, exited 0.

What the cards rest on is not yet in a release. `data/rows.tsv` holds two rows of the reading of the posted files for Meta,
Google, Twitter and Microsoft that `posted/platforms_cards/` rests on; its note says how that reading was made. Every quotation
the cards draw is found word for word by `check_figure.py` inside its passage and on that passage's page of the data
repository's page texts, or among the words of a page that stand in no passage (`data/page_words.tsv`). Lines without quotation
marks are the cards' own words; `data/card_words.tsv` gives what the page prints for each, or the search behind a line that
says what no page shows.

The release that lists the folder does not carry this note.
