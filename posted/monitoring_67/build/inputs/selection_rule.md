# The written rule of the monitoring figure (posted/monitoring_67/)

The rule the drawing lane followed, as text. `build/build_record.py` applies the parts a script can apply and checks the others
against the catalogue; `build/inputs/spec.tsv` holds the choices the rule leaves to a reader (which row, which stretch, which
classes), each checked by the script.

## Which activities
Every activity of version 2026-12-07c whose grade under the catalogue's test 2, "Monitoring what people, pages and outlets say",
is "paid for" and whose fit under that test is "plain" (`T2_grade` and `T2_fit` of `catalogue_activities.tsv`): 67 of the 235
activities under the test. Every one is a row; none is left out.

## What each row draws
- The place: the activity's `countries` string as the catalogue gives it ("No place named" where it is empty, "Global" for
  "global"). Where the string gives two spellings of one place (two strings that `method/checks/place_mapping.tsv` maps to the same
  place), each place is printed once, by its name in the mapping (the data owner's check of 2026-12-08).
- One T2 row of the activity, and from its quotation one stretch that shows the watching: the shortest stretch that does,
  word for word, 25 words or fewer, "..." where words are left out, curly marks straightened, zero-width spaces dropped. No stretch
  with a dollar sum is drawn.
- A second line from the same quotation ("Same passage: ...") where the passage goes on to say what came of the watching. It is
  red where those words say accounts or pages were removed, disabled or deactivated.
- The document's title and page, as the row gives them.
- A note where the row's words need one (columns of a slide run together; words left out), and the program mark from
  `umbrella_of` and `part_of`.
- Under Kenya's quotation (c1_01-a028), whose drawn row is graded done while the activity is graded paid for, the line the data
  owner set at its check: the words of the activity's paid-for row x1_05-038 (`build/inputs/owner_lines.tsv`).

## What was watched: the classes
A class is assigned only from words inside the drawn words; the words that decided it are kept in `record.tsv` (column
`support` of the `a.<activity>.class` line). Each activity is drawn once, under the first class its words name in this order, and
"also names" gives the others:
1. Social media: the quoted words name social media, a platform, social listening, or online posts, pages, accounts or conversation.
2. News media: the quoted words name media monitoring, a media watchdog or observatory, media outlets, news, TV, radio or "the media".
3. Hate speech: the quoted words name hate speech.
4. Politicians and candidates: the quoted words name politicians' or candidates' statements, plans or debates.
5. Who spreads it: the quoted words name the actors, networks, sources, trolls or producers of disinformation.
6. Elections: the quoted words name election monitoring or an election.
7. Disinformation, no medium named: the quoted words name only disinformation, narratives, threats, campaigns or stories.
8. Not said in the quoted words: the quoted words do not say what was watched.
A second route checks the first class: social-media words searched in every T2 passage of each activity. It agrees for 66 of the
67; the one difference (c1_01-a049, Libya) names Facebook, YouTube and Twitter as the platforms its partners "coordinate action
with", not as what was watched, and is drawn under hate speech with that line shown.

## Layout
Image 1 draws the social media and news media classes; image 2 the others. Classes are ranked largest first; within a class,
rows are ordered by place, places that are a region, "Global" or "No place named" last.
