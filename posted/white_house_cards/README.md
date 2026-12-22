# The National Security Council keeps turning up in USAID's papers on disinformation

![The National Security Council keeps turning up in USAID's papers on disinformation](white_house_card_01.png)

The tables behind it: [every claim with its file and page](claims.tsv), [the quotations and dates](data/), [every line drawn](elements.tsv). [What it does not show](#limits). [Sources](#sources). [Check it](#check-it).

## Limits

- The administration chose which files to post. Nothing here is a share of USAID's work, money or dealings with anyone.
- These are USAID's papers about the White House and the National Security Council, not those bodies' own papers. Not all twelve name the Council itself. The black column gives the body that each paper names.
- Most of the passages are plans, drafts or advice. Of the 17 rows of the data release behind the cards, 5 are graded done.
- The draft policy of card 2 was dropped. USAID's answer of October 31, 2022 says that the draft "failed to square the challenges of domestic vs. foreign disinformation" and that "The Suite pulled it down" (publication-024, p. 1).
- The pages keep foreign and domestic work apart. USAID wants "a reasonable separation between foreign and domestic work" (batch-2-066, p. 1) and has "no detailed position on threats originating domestically" (batch-2-066, p. 8).
- The campaign in "multiple countries including the United States" is an example in talking points, for a point that "may nonetheless be worth adding" (batch-2-066, p. 9).
- The advice on fringe outlets answers a point about "campaigns by foreign state and non-state actors" (publication-043, p. 2).
- The plan for tech companies is about preventing "mass atrocities" (publication-046, p. 1). USAID and State were tasked by the White House, and the page says that both "pushed back that this is unreasonable".

## Sources

These are USAID Files, as usaid.gov posted them. The text of each page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data), release v1.2. Page numbers count from the start of the PDF.

| File | Title on usaid.gov | Pages used |
| --- | --- | --- |
| publication-003 | [Information Memo: USAID's Response to Disinformation Across Bureaus](https://www.usaid.gov/files/3a-im-on-usaids-response-to-disinformation-across-bureaus-february-22-2022-7d2255cb4195.pdf) | 37, 40 |
| publication-024 | [MDM Response to February 2022 Disinformation Memo](https://www.usaid.gov/files/fbs-5i-mdm-response-to-feb-2022-disinfo-im-november-7-2022-eebcf5c11771.pdf) | 1 |
| publication-038 | [You May Be Interested](https://www.usaid.gov/files/re-you-may-be-interested-98add711d1bb.pdf) | 1 |
| publication-043 | [Summary of Conclusions: Information Integrity and Resilience IPC, USAID Response](https://www.usaid.gov/files/soc-ii-r-ipc-usaid-response-22july2022-d51af1c54073.pdf) | 1 to 3 |
| publication-046 | [Sub-IPC on Tech and Atrocity Prevention: Key Events](https://www.usaid.gov/files/sub-ipc-on-tech-atrocity-prevention-key-events-26070e5ab7d2.pdf) | 1, 11 to 14 |
| batch-2-011 | [Briefer: Disinformation Spotlight Meeting](https://www.usaid.gov/files/Briefer%20For%20Disinformation%20Spotlight%20Meeting.pdf) | 9 |
| batch-2-024 | [Disinformation Pilot Campaigns Concept Note](https://www.usaid.gov/files/Disinformation%20Pilot%20Campaigns%20Concept%20Note%20%28March%202023%29.pdf) | 6 |
| batch-2-066 | [Deputies Committee Briefer: USG Efforts to Counter Information Manipulation](https://www.usaid.gov/files/DA_AID%20DC%20on%20USG%20Efforts%20to%20Counter%20Information%20Manipulation.pdf) | 1, 9, 26 |
| batch-2-095 | [Information Resilience Council: Strategic Communications Campaigns Summary Report (Draft)](https://www.usaid.gov/files/Information%20Resilience%20Council-%20Strategic%20Communications%20Campaigns%20Summary%20Report%20%2840%29.pdf) | 1, 8 |
| batch-2-103 | [Information Resilience Council: Strategic Communications Campaigns Summary Report](https://www.usaid.gov/files/Information%20Resilience%20Council%20Campaigns%20Report.pdf) | 1, 7 |
| batch-2-126 | [Information Memo: IRC Communications Campaigns, with DAPP Queries](https://www.usaid.gov/files/DAPP%20Queries%20on%200.%20IM%20IRC%20Communications%20Campaigns%20Report.pdf) | 1, 11 |
| batch-2-195 | [IRC Senior Leadership Meeting](https://www.usaid.gov/files/IRC%20Senior%20Leadership%20Meeting.pdf) | 1, 3 |

## Check it

Clone this branch and the data repository side by side, then run:

```sh
git clone --branch meta-cards https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
python3 -I -B usaid-files-analysis/posted/white_house_cards/check_figure.py --data usaid-files-data
```

It finds every quotation on its page and ends with `CHECK PASS 157 elements`. To draw the pictures again, follow [REPRODUCE.md](REPRODUCE.md).

This folder is ahead of the next release: [AHEAD_OF_RELEASE.md](AHEAD_OF_RELEASE.md).

## The other cards

### Card 2: USAID's talking points float a fourth prong, for information that "inherently crosses categories". Their example: a campaign in "multiple countries including the United States"

![USAID's talking points float a fourth prong, for information that "inherently crosses categories". Their example: a campaign in "multiple countries including the United States"](white_house_card_02.png)

### Card 3: USAID's advice: "fringe outlets could serve as early detection platforms"

![USAID's advice: "fringe outlets could serve as early detection platforms"](white_house_card_03.png)

### Card 4: A plan to engage tech companies, after "many conversations with State and the NSC". The proposed pilot: Burma and Bangladesh

![A plan to engage tech companies, after "many conversations with State and the NSC". The proposed pilot: Burma and Bangladesh](white_house_card_04.png)

### Card 5: The information integrity process "faced domestic headwinds", say USAID's notes. And the focus shifted to foreign malign influence

![The information integrity process "faced domestic headwinds", say USAID's notes. And the focus shifted to foreign malign influence](white_house_card_05.png)
