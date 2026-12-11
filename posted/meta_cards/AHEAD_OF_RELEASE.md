# This folder is on the branch `meta-cards`, ahead of the release that lists it

The branch `meta-cards` is release v1.12 of this repository (commit 6a79149) with seventeen folders added from
2026-12-09 to 2026-12-11: `posted/meta_cards/` (this one), `posted/midterms_email_oct_7_2022/`, `posted/nsm_answer_oct_31_2022/`,
`posted/gdi_cards/`, `posted/white_house_cards/`, `posted/white_house_own_words_cards/`, `posted/white_house_people_cards/`, `posted/gec_cards/`, `posted/gec_kinds_card/`, `posted/platforms_cards/`, `posted/security_cards/`, `posted/twitter_card/`, `posted/defense_cards/`, `posted/moldova_list_card/`, `posted/belarus_partners_card/`, `posted/guatemala_migrants_card/` and `posted/hygiene_notes_card/`. `main` has since moved on: its release v1.14 of 2026-12-10 lists the first five of them and carries them without these notes; it does not hold the other twelve until a release lists them. The card of `posted/hygiene_notes_card/` was replaced on 2026-12-11 by a form with three rows; its earlier form, with four rows, is commit 164ab06 of this branch.

On this branch, until then:

- `MANIFEST.sha256`, `README.md`, `POSTED.md`, `FIELDS.md`, `AGENTS.md` and `figures/README.md` do not name these folders or
  their files, and `CHANGES.md` has no entry for them;
- `python3 -I -B method/scripts/match_posted.py` ends `MATCH FAIL 2223 failures`: it compares every PNG of the repository with
  every picture served for a post, and `posted/match.tsv` has no pairs for the 67 pictures of the seventeen folders yet (at release
  v1.12 it ends `MATCH PASS 33 pictures`; with this folder alone it ended `MATCH FAIL 366 failures`, with the first three
  `MATCH FAIL 432 failures`, with a set of ten in `posted/gdi_cards/` `MATCH FAIL 797 failures`, with the eleven
  `MATCH FAIL 830 failures`, with the first five folders `MATCH FAIL 998 failures`, with six `MATCH FAIL 1163 failures`, with seven `MATCH FAIL 1330 failures`, with eight `MATCH FAIL 1496 failures`, with nine `MATCH FAIL 1530 failures`, with ten `MATCH FAIL 1695 failures`, with eleven `MATCH FAIL 1860 failures`, with twelve and 57 pictures `MATCH FAIL 1893 failures`, with twelve and 58 pictures `MATCH FAIL 1926 failures`, with thirteen `MATCH FAIL 2091 failures`, with fourteen `MATCH FAIL 2124 failures`, with fifteen `MATCH FAIL 2157 failures`, with sixteen `MATCH FAIL 2190 failures`); `sha256sum -c MANIFEST.sha256`,
  `method/scripts/check_posted_lines.py` and `method/scripts/check_changes_entry.py` end as on `main`;
- this note is not a line of `PACK.tsv`.

The folder is complete in itself:

- `REPRODUCE.md`: what the ten cards show, the inputs, the command that rebuilds them, and how to check every element;
- `RUN.txt`: the record of the trial of those commands on copies of this repository at release v1.12 and of the data repository
  at release v1.2 (the 11 pictures came out byte for byte; `CHECK PASS 244 elements`; `CONTROL PASS: 24 of 24 changes reported`);
- `PACK.tsv`: the sha256 of every file of the folder but itself and this note (27 files).

The release that lists the folders adds the pairs to `posted/match.tsv` and does not carry this note.
