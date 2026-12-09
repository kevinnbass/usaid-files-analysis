# This folder is on the branch `meta-cards`, ahead of the release that lists it

What that means for the repository's lists and checks on this branch is said in `posted/meta_cards/AHEAD_OF_RELEASE.md`. This
note is not a line of this folder's `PACK.tsv` or `SHA256SUMS.txt`.

The folder is complete in itself: `REPRODUCE.md` (what the card shows, the inputs, the command that rebuilds it, and how to check
every element), `RUN.txt` (the record of its builder's trial of those commands), `PACK.tsv` and `SHA256SUMS.txt` (its files with
their sha256).

Tried again at this place, on copies of this repository at release v1.12 and of the data repository at release v1.2, both
read-only: the command block of `REPRODUCE.md`, run as written, exited 0 and the picture came out byte for byte; the check ended
`CHECK PASS 27 elements` and its control `CONTROL PASS: 25 of 25 changes reported`. The `cmp` line of that block reads the file
the `cp` line before it writes: run the block as written, not that line alone.

The release that lists the folder does not carry this note.
