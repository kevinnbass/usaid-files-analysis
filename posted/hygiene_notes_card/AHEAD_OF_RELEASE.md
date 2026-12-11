# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder holds one card on one of the files usaid.gov posted, "Injunction and Content Moderation Talking points for the
committee folks" (19 pages): a notes file whose pieces stand one under another, each under its own heading. The card sets three
pieces in rows, each in the page's own words, with what kind of paper the piece is, whose words they are where the page
prints it, and the pages: a list headed "HYGIENE" ("Only write things that pass the Washington Post Test"); a lawyer's notes
for a presentation ("Keep it factual. Keep it out of the Washington Post."); and talking points ("Put your FOIA+ or litigation
lens on."). The card counts nothing.

An earlier form of this card stood in this folder from commit 164ab06 of this branch (2026-12-11) until the commit that
brought this note. It drew a fourth row: two sentences of p. 6, from the same presentation notes. This form does not draw
them; `REPRODUCE.md` gives both, word for word, under "Limits". The folder's files have the same names as before, and the
earlier form stays in the branch's history at that commit.

The line in type under the rows reads "No page shows which of these lines were spoken or sent. The file prints no author line
and no date of its own." The card names a speaker only for the presentation notes, which introduce the speaker in the first
person on p. 7; for the list and for the talking points it says "writer not printed". `REPRODUCE.md`, under "Limits", says
what the pages do not say: no line of the file tells anyone to destroy or withhold a record; after the line on e-mails and
chats stands "Remember there are some exceptions, but the default is disclosure.", which the card draws; the two
presentations print no year and the card puts none on them; and the card draws nothing from pp. 1 to 5 or from p. 10.

The folder is complete in itself: `REPRODUCE.md` (what the card shows, the inputs, the command that rebuilds it, and how to
check every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and `SHA256SUMS.txt` (its
files with their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the picture came out byte for byte; the 4 outputs
its table lists had the sha256 it gives; the check ended `CHECK PASS 24 elements` and its control `CONTROL PASS: 27 of 27
changes reported`; every command line of the two blocks, run alone, exited 0.

What the card rests on: none of its quotations is a row of a checked passages table (`data/rows.tsv` holds a header and no
line). Each stands on a page of the file's text layer and is found there, character for character, by `check_figure.py` on
the data repository's page texts; `data/lines.tsv` holds the line each is drawn from. The speaker's name and title are p. 7's;
p. 4, which the data repository holds as the reading of a page image, prints the same two sentences. Lines without quotation
marks are the card's own words; `data/card_words.tsv` gives what the pages print behind each.

The release that lists the folder does not carry this note.
