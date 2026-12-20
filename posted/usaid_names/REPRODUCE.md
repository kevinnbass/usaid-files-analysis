# Reproduce the USAID Files name count

This folder belongs at `posted/usaid_names/` in [USAID Files analysis](https://github.com/kevinnbass/usaid-files-analysis). Use [USAID Files data](https://github.com/kevinnbass/usaid-files-data) version `data-v1.2`. The commands use local copies and read the data without changing it.

## How to recount

[The source listing](https://github.com/kevinnbass/usaid-files-data/blob/main/proof/official_listing.tsv) has one ID per file in the November and December 2026 releases. Compare it with [data/release.tsv](data/release.tsv). In [data/references.tsv](data/references.tsv), group rows by `name` and count distinct `doc_id` values in each group. Count the distinct IDs again without grouping. Count the IDs that occur under several names.

The result is 96 pairs across 69 files out of 459, including 16 files with more than one selected name. [The limits](LIMITS.md) explain the labels, repeated material and image references. The [file table](data/union.tsv) has one row per selected file. The [name table](data/counts.tsv) lists the supporting IDs for each count. [The examples](data/context.tsv) contain page excerpts and location notes. Page citations use PDF sequence numbers, independent of the page number printed on the document.

A name count records appearances. It cannot establish action, contact or funding. The checker tests the selected forms and page locations. It cannot judge ambiguous identities, decide the scope of the selection or recover a name hidden by a redaction.

## Software

The chart was drawn with Python 3.14.4, Pillow 12.1.1, FreeType 2.14.2, libraqm 0.10.4 and zlib 1.3.1 on Linux x86-64. The supplied variable WOFF2 fonts and their licenses are in `build/fonts/`. The Pillow build needs WOFF2 and libraqm support. The program writes both the square PNG and editable HTML directly. It opens no browser. A different font or rasterizer build may change pixels. Compare the tables and the HTML if that happens.

The count and figure checker uses the Python standard library. The shell commands use Bash, `sha256sum`, `cp` and `cmp`.

## The command

Set `ANALYSIS` to the analysis repository, `DATA` to the data-v1.2 repository and `OUT` to a new output directory. Use absolute paths and a Python with the software above.

```sh
python3 -I -B "$ANALYSIS/posted/usaid_names/build/build_card.py" --data "$DATA" --out "$OUT/card" --png
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/usaid_names/build/EXPECTED.sha256")
cp "$OUT/card/card-1.png" "$OUT/usaid_names_01.png"
cmp "$OUT/card/card-1.png" "$ANALYSIS/posted/usaid_names/usaid_names_01.png"
```

| File written | SHA-256 |
| --- | --- |
| `$OUT/card/card-1.html` | `9b8f1c6ddf5476101c9e629ce3d10a9ef01f1675c2d8e1f5cc7643761d19c54a` |
| `$OUT/card/card-1.png` | `67c5123a5258091a8505898279382f39e9af586e7d8acf00e419fb1dea416d9c` |
| `$OUT/card/claims.tsv` | `b8fd7d78e0a00c641ad1f85e6b6d8e35df0c63e27c12765f3fd98d08b2325ae5` |
| `$OUT/card/counts.tsv` | `931c6c843d2f78d0741219d0abd7aef3eee7d871628e46837c7594fa7930dd84` |
| `$OUT/card/elements.tsv` | `e1b61e555816829553b47f802be410bf2238c44a42a1aacb579c7846a0b2f46a` |
| `$OUT/card/geometry.tsv` | `d213a3c9d4025fb97b1530511d9e8a3bb6bddb6846673725cd2f96a8cf33576d` |
| `$OUT/card/union.tsv` | `1baf042970841a8d1e848ba381aad591d45013b84aebcd3700cdb8196ada4bc1` |

The builder writes seven files. The expected hashes are in [build/EXPECTED.sha256](build/EXPECTED.sha256). The input list is [build/INPUTS.tsv](build/INPUTS.tsv). The picture is 3000 by 3000 pixels. The next two files pair [each displayed string](elements.tsv) with [its supporting claims](claims.tsv). The HTML contains the typefaces and chart. The remaining files give the eight counts, the union of files and the geometry of every text label, line and bar.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/usaid_names/check_figure.py" --data "$DATA"
python3 -I -B "$ANALYSIS/posted/usaid_names/check_figure.py" --data "$DATA" --control
```

The checker compares all IDs and proof categories with the data repository. It also hashes the 69 original PDFs. It searches the saved page text and saved OCR for a form of each selected name on its cited page. For the examples it looks for the supplied words on that page after Unicode normalization, removal of soft hyphens and zero-width spaces, and whitespace folding. Open the linked pages to check pictures, speakers, qualifications and context.

The program recounts each row and the combined total. It compares every displayed string with the claim table and HTML, checks that the eight bar lengths are proportional to counts and checks the element positions. Each bar starts at the same origin. The longest bar represents 28 files and spans 1,386 pixels. The other lengths are rounded to the nearest pixel on the same scale.

The control run changes a single field at a time in memory. Its 15 examples include incorrect page numbers, an incorrect overlap, an incorrect passage attribution and a wrong count on the chart. The checks should end with `CHECK PASS 28 elements` and `CONTROL PASS: 15 of 15 changes reported`.

[RUN.txt](RUN.txt) records a test on a separate copy. [PACK.tsv](PACK.tsv) describes each file and [SHA256SUMS.txt](SHA256SUMS.txt) includes its checksum.
