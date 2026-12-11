# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder holds one card on two e-mail threads in two of the files usaid.gov posted, each line in the page's own words, with
who wrote to whom and the file and page. In the first, a USAID adviser writes on June 17, 2021 to a contact at an fb.com
address about "a local group in Belarus (ePramova)" that "received a warning from Facebook" and has "seen a dramatic
diminishment in their reach"; the contact answers on June 21, 2021: "I can create an internal task to have it investigated
more closely." In the second, a USAID official writes on July 18, 2022 to a contact at a google.com address about "a local
partner based in Poland ("Rabochy Ruh") who works in Belarus and cannot activate their YouTube Ads account"; the contact
answers on July 19, 2022: "I'm engaging with our colleagues in Europe and will circle back asap." The card counts nothing.

The box in type under the two threads reads "Both ask a company to look into a group's trouble on its platform: a page's
reach that fell after a warning, an advertising account that is blocked. Neither asks that anything be taken down. No page
shows what Facebook or Google then did." `REPRODUCE.md`, under "Limits", says what the pages do not say and gives the search
behind the last sentence: the two names stand on the pages of these two files and on no other page, and the other pages that
name the two contacts were not searched for a later word on either matter. It also says that "US-backed organization" is not
USAID's own description of ePramova (the writer quotes it from "our anchor in Belarus" and says "we haven't funded ePramova
directly"), and that no line of the card calls either group an opposition group.

The folder is complete in itself: `REPRODUCE.md` (what the card shows, the inputs, the command that rebuilds it, and how to
check every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and `SHA256SUMS.txt` (its
files with their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the picture came out byte for byte; the 4 outputs
its table lists had the sha256 it gives; the check ended `CHECK PASS 46 elements` and its control `CONTROL PASS: 31 of 31
changes reported`; every command line of the two blocks, run alone, exited 0.

What the card rests on is not yet in a release. `data/rows.tsv` holds seven rows of the reading of the posted files for Meta,
Google, Twitter and Microsoft that `posted/platforms_cards/` rests on; its note says how that reading was made. Every quotation
the card draws is found word for word by `check_figure.py` inside its passage and on that passage's page of the data
repository's page texts. Lines without quotation marks are the card's own words; `data/card_words.tsv` gives what the page
prints for each, or the search behind a line that says what no page read shows.

The release that lists the folder does not carry this note.
