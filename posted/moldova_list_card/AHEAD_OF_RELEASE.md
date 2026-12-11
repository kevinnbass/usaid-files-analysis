# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder holds one card on Meta's Trusted Partners program and a list of organizations from USAID's Moldova mission, in
five of the files usaid.gov posted. It gives six dated lines, March 15 to Dec. 17, 2022, in the order of the days their pages
print, each in the page's own words, with who wrote to whom and the file and page. The third line is the question of
Oct. 28, 2022 that is the headline of card 7 of `posted/meta_cards/`; this card sets beside it what the files print before
and after. The card counts nothing.

The key at the foot of the card reads "A blue date: words written at Meta. A grey or red date: words written at USAID." The
one red line, of Dec. 8, 2022 ("Meta has accepted a number of organizations from Moldova into its trusted partner program
separate to fact checking so worth exploring that."), is a sentence of a USAID e-mail, written by a USAID official to a USAID
colleague about a meeting with Meta. The sentence of `REPRODUCE.md` on the key names blue and grey only. `REPRODUCE.md`,
under "Limits", says what the pages do not say: no page says in one sentence that the list USAID forwarded is the set Meta
accepted, no page read for the card names an organization on the list, and Meta's answers to the questions of Dec. 17, 2022
are not in that file.

The folder is complete in itself: `REPRODUCE.md` (what the card shows, the inputs, the command that rebuilds it, and how to
check every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and `SHA256SUMS.txt` (its
files with their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the picture came out byte for byte; the 4 outputs
its table lists had the sha256 it gives; the check ended `CHECK PASS 55 elements` and its control `CONTROL PASS: 21 of 21
changes reported`; every command line of the two blocks, run alone, exited 0.

What the card rests on is not yet in a release. `data/rows.tsv` holds eight rows of the reading of the posted files for Meta,
Google, Twitter and Microsoft that `posted/platforms_cards/` rests on; its note says how that reading was made. Every quotation
the card draws is found word for word by `check_figure.py` inside its passage and on that passage's page of the data
repository's page texts. Two of them, of Oct. 28 and Oct. 31, 2022, stand on a page the posted file holds only as a page
image: its text is a machine reading of the image, and the two passages were read against the image. Lines without quotation
marks are the card's own words; `data/card_words.tsv` gives what the page prints for each, or the search behind a line that
says what no page read shows.

The release that lists the folder does not carry this note.
