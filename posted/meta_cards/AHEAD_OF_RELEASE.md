# This folder is on the branch `meta-cards`, ahead of the release that lists it

The `meta-cards` branch starts with release v1.12 of this repository (commit 6a79149). Between
2026-12-09 and 2026-12-22 it added twenty-two folders under `posted/`.

- `posted/meta_cards/` (this folder), `posted/midterms_email_oct_7_2022/`, `posted/nsm_answer_oct_31_2022/`
- `posted/gdi_cards/`, `posted/white_house_cards/`, `posted/white_house_own_words_cards/`
- `posted/white_house_people_cards/`, `posted/gec_cards/`, `posted/gec_kinds_card/`
- `posted/platforms_cards/`, `posted/security_cards/`, `posted/twitter_card/`
- `posted/defense_cards/`, `posted/moldova_list_card/`, `posted/belarus_partners_card/`
- `posted/guatemala_migrants_card/`, `posted/hygiene_notes_card/`, [`posted/usaid_names/`](../usaid_names/)
- [`posted/usaid_guide_launch_july_2024/`](../usaid_guide_launch_july_2024/)
- [`posted/bbc_charity_facebook_page_libya/`](../bbc_charity_facebook_page_libya/)
- [`posted/usaid_new_name_for_content_moderation/`](../usaid_new_name_for_content_moderation/)
- [`posted/usaid_so_we_are_not_part_of_the_conversation/`](../usaid_so_we_are_not_part_of_the_conversation/)

Release v1.14 on `main` (2026-12-10) includes the first five folders without their branch notices. The other
seventeen remain on this branch. The card in `posted/hygiene_notes_card/` changed to three rows on 2026-12-11.
Commit 164ab06 preserves the earlier four-row card.

## Repository checks on this branch

The release lists in `MANIFEST.sha256`, `README.md`, `POSTED.md`, `FIELDS.md`, `AGENTS.md`,
`figures/README.md` and `CHANGES.md` still describe v1.12. The front page has one addition, the list of these twenty-two
folders, made on 2026-12-21 (US Central) and extended on 2026-12-22, with its line in `MANIFEST.sha256`. On 2026-12-21 twelve of the folders got a
`README.md`, the page GitHub shows, with its line in the folder's lists. Of this branch's own files `MANIFEST.sha256`
lists the front page, those twelve pages and the pages of the folders added on 2026-12-22. The other files of the twenty-two folders stand in the folders' own lists. The manifest check with
`sha256sum -c MANIFEST.sha256` and both `method/scripts/check_posted_lines.py` and
`method/scripts/check_changes_entry.py` pass. Each folder's branch notice sits outside its `PACK.tsv`.

Running `python3 -I -B method/scripts/match_posted.py` ends with `MATCH FAIL 2751 failures`.
The v1.12 table `posted/match.tsv` has 1,221 comparisons. The 83 additional pictures each need a comparison
with all 33 pictures served with earlier posts. The checker reports 2,739 missing comparisons, one difference
in the total number of comparisons and 11 changes to the second-best scores printed in `POSTED.md`.
The [eight names chart](../usaid_names/AHEAD_OF_RELEASE.md) accounts for 33 of those missing comparisons.

### Image checks as folders were added

Release v1.12 gives `MATCH PASS 33 pictures`. The table shows how the number of reported differences changed on the branch.

| Folders added to v1.12 | Differences |
| --- | ---: |
| First folder | 366 |
| First three folders | 432 |
| First four, with ten GDI cards | 797 |
| First four, with eleven GDI cards | 830 |
| 5 folders | 998 |
| 6 folders | 1,163 |
| 7 folders | 1,330 |
| 8 folders | 1,496 |
| 9 folders | 1,530 |
| 10 folders | 1,695 |
| 11 folders | 1,860 |
| 12 folders with 57 pictures | 1,893 |
| 12 folders with 58 pictures | 1,926 |
| 13 folders | 2,091 |
| 14 folders | 2,124 |
| 15 folders | 2,157 |
| 16 folders | 2,190 |
| 17 folders | 2,223 |
| 18 folders | 2,256 |
| 19 folders | 2,421 |
| 20 folders | 2,553 |
| 21 folders | 2,652 |
| 22 folders | 2,751 |

## The Meta cards

The folder is complete in itself:

- `REPRODUCE.md`: what the ten cards show, the inputs, the command that rebuilds them, and how to check every element;
- `RUN.txt`: the record of the trial of those commands on copies of this repository at release v1.12 and of the data repository
  at release v1.2 (the 11 pictures came out byte for byte; `CHECK PASS 244 elements`; `CONTROL PASS: 24 of 24 changes reported`);
- `PACK.tsv`: the sha256 of every file of the folder but itself and this note (28 files).

The release that lists the folders adds the pairs to `posted/match.tsv` and does not carry this note.
