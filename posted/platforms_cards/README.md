# In 2024 USAID wrote its own staff a rule: they "cannot publicly or privately pressure a social media company"

![In 2024 USAID wrote its own staff a rule: they "cannot publicly or privately pressure a social media company"](platforms_card_01.png)

The tables behind it: [every claim with its file and page](claims.tsv), [the quotations and dates](data/), [every line drawn](elements.tsv). [What it does not show](#limits). [Sources](#sources). [Check it](#check-it).

## Limits

- The administration chose which files to post. Nothing here is a share of USAID's work, money or dealings with anyone.
- 1,675 counts the checked passages of a reading for four companies, each place in the files once. It is not a count of requests to them. A passage can name several of the four, or none.
- The rule in the heading is from guidance approved on May 9, 2024, and its sentence goes on: "into a specific course of action" (batch-2-030, p. 8). The same page lets staff ask for content to be removed when it "goes against the company's policies" and "is related to USAID staff, activities, or equities".
- It was not the first guidance on the subject. The agency's lawyers had written answers for staff after a court ruling and State Department guidance of "October 5, 2023" (publication-105, p. 1).
- The lawyers' lines are cautions. They show a risk that was seen. No page drawn here shows USAID threatening a company, or says that a company acted because USAID asked.
- Sri Lanka, 2013: the list was of offenders "for Facebook to remove after it is determined that the content violates their terms of use" (publication-174, p. 2). No page says what Facebook did with it.
- Sudan, 2022: the e-mail says that the post named 38 staff of a USAID partner and put them in danger. It came down, and "It's unclear who took it down" (publication-181, p. 1).
- April 2023: the question stands in a draft, among internal questions. The lawyers' comment asks whom it is for, and says: "If it is for Meta then USAID/GC has serious concerns about this question." (publication-103, p. 6). No page read shows the question put to Meta.
- The adviser on card 3 works for Internews, not for USAID, and writes "I am pretty sure" (publication-141, p. 1).
- April 2024: the questions to Meta were about how it runs its program for trusted partners. They were not about taking posts down.

## Sources

These are USAID Files, as usaid.gov posted them. The text of each page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data), release v1.2. Page numbers count from the start of the PDF.

| File | Title on usaid.gov | Pages used |
| --- | --- | --- |
| publication-003 | [Information Memo: USAID's Response to Disinformation Across Bureaus](https://www.usaid.gov/files/3a-im-on-usaids-response-to-disinformation-across-bureaus-february-22-2022-7d2255cb4195.pdf) | 33 |
| publication-103 | [Roundtable Discussion on Burma and Bangladesh with Meta](https://www.usaid.gov/files/draft-agenda-and-potential-talking-points-for-me-1zytoq9itpfliytxltyybmvyzsxzcddzxce7p8b-wrze-054a6b556c5f.pdf) | 1 to 6 |
| publication-105 | [FAQ on Communications with Social Media Companies](https://www.usaid.gov/files/faq-on-communications-with-social-media-companies-9a21916d6f11.pdf) | 4 |
| publication-130 | [Notes from YouTube Call on Violence and Atrocity Prevention (April 20, 2023)](https://www.usaid.gov/files/notes-from-youtube-call-on-violence-and-atrocity-prevention-april-20-2023-ede56beb6bff.pdf) | 1 to 8 |
| publication-141 | [Re: YouTube Trusted Flagger Program](https://www.usaid.gov/files/re-youtube-trusted-flagger-program-bb06619dab57.pdf) | 1 to 3 |
| publication-172 | [Re: Follow-up on Meta TPP Internews Report](https://www.usaid.gov/files/re-follow-up-on-meta-tpp-internews-report-d196b7a2384b.pdf) | 1 to 5, 7 |
| publication-174 | [Re: Fw Facebook communication](https://www.usaid.gov/files/re-fw-facebook-communication-2dcc8b5e96ba.pdf) | 1, 2 |
| publication-181 | [Re: Looking for a PoC](https://www.usaid.gov/files/re-looking-for-a-poc-7df53b882944.pdf) | 1 |
| publication-205 | [Re: TPP Response](https://www.usaid.gov/files/re-tpp-response-92b4caab5539.pdf) | 1, 3 |
| publication-211 | [Re: Trusted Partners](https://www.usaid.gov/files/re-trusted-partners-2b36e5762003.pdf) | 5, 6 |
| publication-240 | [Sudan Facebook Post-Removal Request](https://www.usaid.gov/files/sudan-facebook-post-removal-request-981da90fd94e.pdf) | 1 |
| batch-2-030 | [Action Memo: Agency Information Integrity and Resilience Guidance (Approved)](https://www.usaid.gov/files/APPROVED%20-%20Action%20Memo_%20Agency%20IIR%20Guidance.pdf) | 8 |

## Check it

Clone this branch and the data repository side by side, then run:

```sh
git clone --branch meta-cards https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
python3 -I -B usaid-files-analysis/posted/platforms_cards/check_figure.py --data usaid-files-data
```

It finds every quotation on its page and ends with `CHECK PASS 185 elements`. To draw the pictures again, follow [REPRODUCE.md](REPRODUCE.md).

This folder is ahead of the next release: [AHEAD_OF_RELEASE.md](AHEAD_OF_RELEASE.md).

## The other cards

### Card 2: In 2013 a USAID team sent Facebook a list of "offenders for Facebook to remove"

![In 2013 a USAID team sent Facebook a list of "offenders for Facebook to remove"](platforms_card_02.png)

### Card 3: 2022, an adviser at Internews to USAID: "I am pretty sure USAID is currently funding a lot of staff around the world to flag issues to the platforms"

![2022, an adviser at Internews to USAID: "I am pretty sure USAID is currently funding a lot of staff around the world to flag issues to the platforms"](platforms_card_03.png)

### Card 4: 2023, USAID's lawyers: if it goes to Meta, this question implies the aim is "to pressure companies to change" their rules

![2023, USAID's lawyers: if it goes to Meta, this question implies the aim is "to pressure companies to change" their rules](platforms_card_04.png)

### Card 5: 2024, a USAID lawyer: "USAID's repeated pointed questions about the same program may be viewed as coercive."

![2024, a USAID lawyer: "USAID's repeated pointed questions about the same program may be viewed as coercive."](platforms_card_05.png)
