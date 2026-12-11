# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder holds one card with five lines from four of the files usaid.gov posted, each in the page's own words, with who
wrote, what kind of paper it is, and the file and page: an e-mail of March 20, 2021 from the Mission Director of
USAID/Guatemala to an fb.com address ("I have an informal inquiry for FB."); a one-page list headed "Asks for Meta from
USAID/Guate/DGO & MO", which prints no date and is given none on the card ("No date"); a USAID draft whose list carries one
item of that list word for word; notes of a group meeting in the same draft, which the page dates 9/7/23 ("we don't want to
cross the line into a directive"); and a USAID briefer for a meeting with Meta of April 9, 2024 ("Per GC guidance, this meeting
should not discuss specific Meta content or posts."). Every line is words written at USAID. The card counts nothing.

`REPRODUCE.md`, under "Limits", says what the pages do not say: the e-mail calls itself informal and does not ask in words
that anything be removed; the list prints no date, no writer and no addressee, and no page in the files shows it sent or put
to Meta, or Meta's answer to it (the search and its controls are given there); whether the meeting with Meta that the draft
plans took place was not searched. The draft is called a draft on its reviewers' comments ("Commented [1]:" on p. 1); its
heading "DRAFT PREDECISIONAL" is printed struck through on every page and is not drawn.

The folder is complete in itself: `REPRODUCE.md` (what the card shows, the inputs, the command that rebuilds it, and how to
check every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and `SHA256SUMS.txt` (its
files with their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the picture came out byte for byte; the 4 outputs
its table lists had the sha256 it gives; the check ended `CHECK PASS 39 elements` and its control `CONTROL PASS: 32 of 32
changes reported`; every command line of the two blocks, run alone, exited 0.

What the card rests on is not yet in a release. `data/rows.tsv` holds nine rows of the reading of the posted files for Meta,
Google, Twitter and Microsoft that `posted/platforms_cards/` rests on; its note says how that reading was made. Every quotation
the card draws is found word for word by `check_figure.py` inside its passage and on that passage's page of the data
repository's page texts. Lines without quotation marks are the card's own words; `data/card_words.tsv` gives what the page
prints for each, or the search behind a line that says what no page read shows.

The release that lists the folder does not carry this note.
