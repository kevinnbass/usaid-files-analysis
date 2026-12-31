# USAID's security office listed The Washington Post and ABC News with Iran's PressTV

![A list cut out of a report of USAID's Office of Security. The heading "Media Outlets Spreading False Messaging" and the names The Washington Post and ABC News are marked yellow.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

USAID was America's agency for foreign aid. In 2024 its Office of Security wrote a report on false information about the agency. One case is about Yemen: "This specific campaign alleges USAID embeds spies within its operations, undermining its humanitarian missions." ([page 15](https://www.usaid.gov/files/fmi-engagement-content-a-aid-e40fd4113259.pdf)) The office found nothing behind the claims: "no personal information or evidence has been found to substantiate these claims against the listed individuals."

Then comes a list with the heading "Media Outlets Spreading False Messaging:" ([pages 16 and 17](https://www.usaid.gov/files/fmi-engagement-content-a-aid-e40fd4113259.pdf)):

> "SEC identified that the campaign against USAID has been amplified by both foreign and national news sites, with several articles contributing to the spread of the false narrative. The following media outlets were identified:"

| Heading in the report | Outlets |
| --- | --- |
| Foreign News Sites | PressTV (Iran), The Times of Israel, Middle East Monitor, Saba Yemen, Ava Press (Afghan Voice Agency), Islamic Republic News Agency, ABNA News Agency, Yemen Press Agency |
| National News Sites | **The Washington Post**, **ABC News** |

That is ten outlets, eight foreign and two national. "SEC" is the report's short form for the security office.

## What speaks against a big reading

1. **Most of it was foreign, by the report:** "This narrative continues to gain traction primarily through foreign news outlets, with rare moments of national sites amplifying the stories." (page 17)
2. **The report sees a danger for the staff.** It says that "being accused of espionage in a foreign country can result in harassment, detention, or severe penalties like imprisonment" (page 15).
3. **The pages on this case show no step against an outlet.** The list is the office's own judgment in a report.
4. **The report names no article** of The Washington Post or ABC News. A news story that reports an accusation is not the same as one that supports it.
5. **The files were chosen.** The administration picked the 459 USAID Files that it published.

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved PDF, `--papers FOLDER` finds every quotation and every outlet on its page; that needs `pdftotext`. [The quotations](tables/the_words.tsv) · [The ten outlets](tables/the_ten_outlets.tsv) · [Address, day and file hash](sources.tsv). The print on the card is cut out of the released PDF: the end of page 16 and the beginning of page 17. Page 16 names staff members above the list, and that part is left off. The yellow is ours.
