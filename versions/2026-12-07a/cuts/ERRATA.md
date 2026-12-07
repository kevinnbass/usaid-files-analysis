# Erratum to platforms.tsv of version 2026-12-07a (written 2026-12-07)

`platforms.tsv` matched company names only as capitalised. One activity under the platforms test, `c1_03-a047`, has a quotation that prints
"facebook" in lower case (row `x1_40-081`) and was therefore counted under "no company named in the quoted words". Found by the independent
recount of the cut tables of version 2026-12-07c. `platforms.tsv` is left as it was built; the corrected table is `platforms.v2.tsv`
(names matched whatever their case; "Meta", "FB" and "Alphabet" only as capitalised):

| line | as built | corrected |
|---|---|---|
| Facebook, Instagram, WhatsApp (Meta) | 23 / 6 / 8 / 9 / 0 | 24 / 6 / 8 / 10 / 0 |
| Google, YouTube | 8 / 1 / 4 / 2 / 1 | 8 / 1 / 4 / 2 / 1 |
| Twitter | 4 / 2 / 2 / 0 / 0 | 4 / 2 / 2 / 0 / 0 |
| no company named in the quoted words | 21 / 5 / 7 / 8 / 1 | 20 / 5 / 7 / 7 / 1 |

(activities / paid for / done / proposed / discussed). No other table of this version is affected.
