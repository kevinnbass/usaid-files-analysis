# The written rule of the messaging figure (posted/messaging_61/)

The rule the drawing followed, as text. `build/build_record.py` applies the parts a script can apply and checks the others against
the catalogue; `build/inputs/spec.tsv` holds the choices the rule leaves to a reader (which row, which stretch, which classes), each
checked by the script.

## Which activities
Every activity of version 2026-12-07c whose grade under the catalogue's test 3, "Paid or unattributed messaging to shift what
audiences believe", is "paid for" and whose fit under that test is "plain" (`T3_grade` and `T3_fit` of `catalogue_activities.tsv`):
61 of the 214 activities under the test. Every one is a row; none is left out.

## What each row draws
- The place: the activity's `countries` string as the catalogue gives it ("No place named" where it is empty, "Global" for
  "global"); where the string gives two spellings of one place, each place once by its name in `method/checks/place_mapping.tsv`.
- One row of the activity that carries T3 AND is graded "paid for" (every one of the 61 has at least one), and from its quotation
  one stretch that shows the messaging, word for word, 25 words or fewer, "..." where words are left out, curly marks
  straightened, zero-width spaces dropped. No stretch with a dollar sum is drawn; where "..." stands for one, a note says so.
- The document's title and page, as the row gives them and as the file is posted. A posted title is public record and is printed
  as it stands; one names the Administrator by her public office ("Briefer: Administrator Power's Remarks for a Senior-Level IRC
  Meeting (Final)").
- A note where the row's words need one, and the program mark from `umbrella_of` and `part_of`.

## What the quoted words name: the classes
A class is assigned only from words inside the drawn stretch; the words that decided each class are kept in `record.tsv` (column
`support` of the `a.<activity>.class` line, as `class=words|words;class=words`). Each activity is drawn once, under the first class
its words name in this order, and "also names" gives the others:
1. Ads and boosted posts: the quoted words say ads were bought, placed or run, or posts or content boosted.
2. Influencers and content creators: the quoted words name influencers, content creators or producers, creatives or comedians.
3. Media and broadcasts: the quoted words name broadcasters, radio, TV, the press, channels, media, journalists or reporting.
4. Partners and local groups: the quoted words name a partner, CSOs, a coalition or civic actors making or carrying the messaging.
5. Social media: the quoted words name social media, social networks or Facebook.
6. Campaigns or narratives, no channel named: the quoted words name only campaigns, messaging, narratives or communications.
7. Messaging not named: the quoted words do not name the messaging itself.
Two passages compare a campaign's reach with "organic performance" (Kenya's flood response and AMCHAM campaigns); their words do
not name an ad, so they are drawn under class 6.

## Whether the audience was told: one strip and one sentence
The `attribution` field of the rows that carry T3 (`row_tests.tsv`), by the rule of `cuts/CUTS.md` ("audience.tsv"): `told` when any
such row is `shown`, `said to be hidden` when any is `not_shown` and none is `shown`, else `not stated`. For the 61: 6, 0 and 55. It
is drawn only as a small strip on image 1 and one sentence on each image's foot, in the data owner's words: "For 6 of the 61 a
passage shows the audience was told that USAID or the U.S. government was behind the messaging. The catalogue has no passage showing
an audience was not told. For the other 55 the passages do not address it, which is not a finding that the source was hidden."

## Layout
Image 1 draws classes 1 to 3; image 2 classes 4 to 7. Within a class, rows are ordered by place, "Global" and "No place named" last.
