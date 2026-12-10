# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder holds five cards on what the posted files hold on Meta, Google (YouTube), Twitter and Microsoft, 2013 to 2024. The
first gives the totals of a reading of the files for the four companies (1,675 checked passages, 1,586 distinct runs of words,
206 files; the passages by the company they name and by the year their file prints for them) with three quotations; it counts
no kind of act. The others quote: two requests to Facebook about content (Sri Lanka, 2013; Sudan, 2022) and the rule of
USAID's lawyers as it stood in September 2024; two e-mail threads of 2022 on who flags posts to Meta and YouTube; a question in
a draft for a meeting with Meta set for April 13, 2023, with the comment of USAID's General Counsel's office on it; and the
e-mails of April and May 2024 on Meta's Trusted Partners program, in which a USAID lawyer warns how repeated questions may be
viewed.

The folder is complete in itself: `REPRODUCE.md` (what the five cards show, how card 1 counts, the inputs, the command that
rebuilds them, and how to check every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and
`SHA256SUMS.txt` (its files with their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the 5 pictures came out byte for byte; the 12
outputs its table lists had the sha256 it gives; the check ended `CHECK PASS 185 elements` and its control `CONTROL PASS: 44 of
44 changes reported`; every command line of the two blocks, run alone, exited 0.

What the cards rest on is not yet in a release. `data/rows.tsv` holds 1,904 rows on 1,675 passages of a reading of the posted
files for the four companies. Each row was written by two readers (1,224 rows) or by one (680) and passed by two auditors;
where two readers differed in a field, the difference was ruled on against the page. A passage is a place the words stand; a
count of passages under a company says how many passages name it, not what was done with it, and a passage can stand under
several companies or under none of the four. The column `kind` is the reading's field for how a row stands to a company; it is
not a checked class of act, and no card counts by it. Every quotation the cards draw is found word for word inside its passage
and on that passage's page of the data repository's page texts by `check_figure.py`; where a passage has a `drawn_as`, the
quotation stands inside one piece of it (the words as the page image prints them, where the files' text runs cells or
another writer's words together or carries a handling mark the page prints struck through). `whose_words` in `elements.tsv`
says whose words each quotation is: a USAID official's e-mail or memo, USAID's lawyers, a draft, notes of a call, a company's
e-mail, a partner's e-mail. Lines without quotation marks are the cards' own words; `data/card_words.tsv` gives what the page
prints for each. The reading's own tables are not in this repository.

The release that lists the folder does not carry this note.
