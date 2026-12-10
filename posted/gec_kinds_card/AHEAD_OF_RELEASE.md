# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder holds one card on the State Department's Global Engagement Center (GEC) of 2020 to 2024 in the posted files: the 206
distinct passages of a reading of the files for the GEC, by what each passage is about. It has one row per class with its count
(6 passages about USAID guarding its ground from the GEC; 42 about USAID and the GEC working with each other or passing each
other information; 8 about USAID asking the GEC for something; 30 that judge the GEC or its work; 48 about the GEC's own work;
44 that only list or cite the GEC), a row for the 28 passages whose page does not settle it, which have no kind, and three
quotations. A class says what a passage is about, not that the thing was done; the files are a selection, and no count here is
a share of anything.

The folder is complete in itself: `REPRODUCE.md` (what the card shows, how it counts, the inputs, the command that rebuilds it,
and how to check every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and
`SHA256SUMS.txt` (its files with their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the picture came out byte for byte; the 4 outputs
its table lists had the sha256 it gives; the check ended `CHECK PASS 33 elements` and its control `CONTROL PASS: 35 of 35
changes reported`; every command line of the two blocks, run alone, exited 0.

What the card rests on is not yet in a release. `data/kinds.tsv` holds one line for each of the 206 distinct passages (the same
words in several files once) and `data/kinds_passages.tsv` one for each of the 229 places they stand, with the 277 rows of
`data/rows.tsv` (the same rows as in `posted/gec_cards/`; the column `whose` is filled for three rows more, the ones this card
quotes). Each passage was classed twice by an AI model, in two readings blind to each
other, under written definitions and a ruler fixed before the run, with planted passages of known kind; every difference
between the two readings was ruled on against the page. The definitions, the ruler and the measured result are in `data/`
(`kinds_definitions.v1.md`, `kinds_ruler.v1.md`, `kinds_ruler_result.txt`). The passages about one side passing the other
information did not meet the ruler's bar on their own and are counted with those about the two working with each other, in the
words the card prints; the card prints no count of either alone. The reading's own tables are not in this repository.

The release that lists the folder does not carry this note.
