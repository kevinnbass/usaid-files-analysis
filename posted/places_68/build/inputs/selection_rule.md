# The rule for the quoted lines of the places figure, as its drawing lane wrote it (copied as text from the lane's STORY.md: the section "The rule for the quoted lines" and its four amendments; nothing else of that file is published).
# "The owner" is the catalogue's compiler. Paths in it are the lane's: `data/cuts/place_mapping.tsv` is method/checks/place_mapping.tsv of the analysis repository, `data/rows/merge_decisions.version-2026-12-07c.tsv` is activities/pairs_kept_apart_or_merged.tsv (both the same sha256), `scripts/build_cuts.py` is the catalogue's cut builder (its rule is in versions/2026-12-07c/cuts/CUTS.md); the earlier rule versions and their outputs are the files *.rule_v1 to *.rule_v4 beside this one; the advised test it names is not published.

## The rule for the quoted lines (fixed here before the choice; applied by build_select.py, never by taste)
For each country or territory line of places.tsv, in the table's order (most activities first; ties as the table orders them):
1. Candidates: the rows of catalogue_rows.tsv whose activity is counted under that place (the activity's `countries` field joined through data/cuts/place_mapping.tsv, exactly as scripts/build_cuts.py counts it).
2. Kept only when all hold:
   a. the activity is a plain fit under at least one test (some `T*_fit` is `plain`): examples come from plain fits, as in the lead figure;
   b. the row's own grade equals the activity's strongest grade (so the grade word printed beside the line is the passage's own, never upgraded);
   c. the row's own `country` field names that place (through the same mapping);
   d. the row's quotation names the place: the place's name as the table prints it, a string the mapping joins to it, or the name form listed in NAME_FORMS below (whole words, case as printed);
   e. the activity is not one the owner ruled out or told us to avoid (c1_04-a023, c1_06-a042: video transcripts; c1_06-a063: a struck-and-reinserted sentence of a tracked-changes draft; c1_03-a067: a file proven only by its filename hash);
   f. the activity was not already chosen for a place higher in the table, and it is not a kept-apart partner (data/rows/merge_decisions.version-2026-12-07c.tsv, decision `keep`) of an activity already chosen;
   g. neither the quotation's chosen sentence nor the document title names an individual person (checked by reading the chosen line; any skip is recorded below with its reason).
3. Ranked: (i) the activity's strongest grade, firmest first: paid for, done, proposed, discussed; (ii) the passage names an amount (a figure with $, USD, US$, EUR, or "million"/"billion") or a named program (a capitalised name ending in Program, Programme, Project, Activity, Initiative, Campaign, Mechanism, Fund or Hub), those first; (iii) the catalogue's order: the activity's line in catalogue_activities.tsv, then the row's line in catalogue_rows.tsv.
4. The line printed: the one sentence of the chosen row's quotation that names the place (and, where (ii) held, the amount or program name), copied character for character (curly marks straightened only); when the sentence runs over 190 characters, the next candidate in rank order is taken instead (a quotation is never cut inside a sentence, so that no clause is dropped). Its document title and page are printed beside it, and "(draft)" when the row's `doc_status` is draft.
5. How many places get a line: every place with 10 or more activities (12 places), as many as read at 1200 pixels wide.

NAME_FORMS (adjectives and short forms that count as naming the place): Ukraine: Ukrainian, Ukrainians; Georgia: Georgian, Georgians; Libya: Libyan, Libyans; Kenya: Kenyan, Kenyans; Moldova: Moldovan, Moldovans; Serbia: Serbian, Serbians; Nepal: Nepali, Nepalese; Kyrgyz Republic: Kyrgyz, Kyrgyzstan; Belarus: Belarusian, Belarusians; United States: U.S., US, America, American, Americans; Guatemala: Guatemalan, Guatemalans; Indonesia: Indonesian, Indonesians.

## Amendment to rule 4 (written 2026-12-08 about 01:12Z, after the first run, before any further choice)
The first run (kept: quoted_lines.rule_v1.tsv, selection_log.rule_v1.tsv, build_select.rule_v1.py.txt) printed slide fragments that
are not sentences and say nothing of what was done: "Media Program in Ukraine (MPU) Media Enabling", "Georgia Information Integrity
Project (GIIP)", "Libya Elections and Legislative Strengthening Activity (LELSA)", "USAID/Nepal: Integrated Campaign Approach and
Impact  1.", "International • Engage US evangelical leadership", "Indonesia Advancing Media Literacy a.". The sentence splitter cut
slide text at headings. So rule 4 gains one mechanical test, the same for every place:
4'. The line printed is the row's whole quotation when it is at most 190 characters and names the place; otherwise the one sentence
of it that names the place (as in rule 4). The printed line must read as a sentence: it begins with a capital letter, a digit or an
opening quotation mark; it ends with ".", "!" or "?" (a closing quotation mark or parenthesis may follow); it has at least 60
characters and no bullet character (•, ○, ▪). A row whose line fails is passed over for the next in rank. Ranking (rule 3) and every
filter of rule 2 are unchanged; rule (ii) is tested on the printed line.

## Second amendment (written 2026-12-08 about 01:20Z, after the second run, kept as quoted_lines.rule_v2.tsv; before the third run)
A. The length cap of rule 4 becomes 300 characters, measured instead of guessed: three lines of 30-pixel Inter in the 1,600-pixel
quote column hold about 300 characters (measured on the 275 candidate sentences: 14.35 pixels a character at the median, 14.75 at
the 90th percentile, so about 108 characters a line before word wrap). The 190 of rule 4 was set without measuring; with it, Indonesia,
one of the twelve places the brief requires a line for, had no passage that met the rule (its two sentences that name it and pass
every filter run 274 and 321 characters).
B. Rule (ii) "an amount" means money: a figure with a currency sign or code ($, US$, USD, EUR, €). "million" or "billion" alone is
not an amount (the second run ranked "El Kul is a Libyan social media platform with over 1.2 million followers." as naming one).
C. Rule 2g skips found by reading the second run's lines (each row stays skipped in every later run): x1_33-099, its document title
names an individual (an ambassador, by name); x1_37-017, the sentence names an individual (a judge, by name).

## Third amendment (written 2026-12-08 about 01:24Z, after the third run, kept as quoted_lines.rule_v3.tsv; before the fourth run)
D. A fallback, the same for every place: when no candidate of a place meets the length cap, its line is the shortest candidate line
that meets every other test (rules 2a to 2g and the sentence form of 4'), whatever its length. (Third run: Indonesia still had no
line; of its two passages that pass every other filter, one ends without a full stop where the catalogue cut it, the other runs 321
characters.)
E. Rule 2g skip found by reading the third run's lines: x1_37-065, the sentence names an individual (an Administrator, by name).

## Fourth amendment: the owner's check of 2026-12-08T01:47Z (written before the fifth run; the fourth run's rule and outputs are kept as
build_select.rule_v4.py.txt, quoted_lines.rule_v4.tsv, selection_log.rule_v4.tsv). The rule is from now on called a WRITTEN rule
(owner F5): it was amended after its first picks, each change general and written down before the next run, the final rule applied to
all twelve places.
2h. (owner F2) A passage is skipped when its row's grade is under the owner's follow-up: x1_01-055, x1_01-056, x1_01-057, x1_04-051,
    x1_04-052, x1_04-053, x1_05-060, x1_05-061, x1_05-062, x1_22-023, x1_19-049, x1_35-031, x1_03-217, x1_02-026, x2_38-a012.
6. (owner F1) The United States line is an exception: the rule's pick there was a briefer's example of a threat, not anything USAID
   did or proposed, and it missed a firmer passage (UkraineNow, c1_02-a004, done, a plain fit, whose page says "the U.S.", which the
   name forms did not find). The line is the lead figure's own checked wording for that activity (its element E020): UkraineNow, a
   campaign USAID "was asked to support", which "reached over 2,500,000 people in the U.S. and across five European countries";
   the two quoted spans are copied by script from E020 and re-found on p. 18 of the Deputies Committee Briefer; the words between
   them are ours, outside the quotation marks; badge Done. It is the one line that is not one whole sentence, and the foot says so.
7. (owner F4) Words broken at a line end of the page are joined (dehyph.py: "communi- cations" -> "communications"; a real hyphenated
   word keeps its hyphen; a hyphen with a space on the same line of the page is left as printed). Applied to every printed line.
8. (owner F3) "(draft)" is printed beside a source only where a basis can be pointed to and is checked by script: the posted title,
   words on a page of the file ("PRE-DECISIONAL DRAFT"), or reviewers' comment cells shown in the file. Otherwise no "(draft)".
ADVISED by the owner, tested and recorded in out/places/advised_test.tsv: rank a sentence that names USAID first among equals; adopted
only if it changes no line the owner passed (Ukraine, Kenya, Serbia, Nepal, Belarus, Guatemala).
