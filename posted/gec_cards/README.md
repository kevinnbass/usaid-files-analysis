# USAID's own files hold 229 checked passages on State's Global Engagement Center, 2020 to 2024

![USAID's own files hold 229 checked passages on State's Global Engagement Center, 2020 to 2024](gec_card_01.png)

The tables behind it: [every claim with its file and page](claims.tsv), [the quotations and dates](data/), [every line drawn](elements.tsv). [What it does not show](#limits). [Sources](#sources). [Check it](#check-it).

## Limits

- The administration chose which files to post. Nothing here is a share of USAID's work, money or dealings with anyone.
- 229 is the number of places in the files where a checked passage about the Center stands, each counted once. It is not a count of meetings, contacts or acts. Some are reading lists, agendas and reports that the files cite.
- The chat of June 6, 2022 is about announcing a council at USAID. The writer wanted neither the Center nor content moderation named in the announcement. The reason on the page is "way more trouble like DHS governance board." (batch-2-042, p. 3). No page read says that the Center was a partner in the council.
- USAID's later white paper says: "USAID also does not intend to publicly announce the IR Council at this time." (batch-2-110, p. 2).
- The joint exercise with Alphabet is a suggestion by Alphabet, as the Center reports it. No page read shows that it was held.
- The Key Points on card 4 are words prepared for a meeting. No page read shows them said. The summary of September 13, 2023 on card 5 is USAID's account and prints no writer, so the Special Envoy's words there are in USAID's wording.
- Two quotations leave out the part of their sentence that says the Center works on foreign disinformation: "While the GEC is exclusively focused on foreign disinformation overseas" (batch-2-046, p. 4) and "while GEC's mandate is strictly foreign" (batch-2-004, p. 1).
- The chat prints no titles. The titles on card 2 are those of an e-mail of June 13, 2022.

## Sources

These are USAID Files, as usaid.gov posted them. The text of each page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data), release v1.2. Page numbers count from the start of the PDF.

| File | Title on usaid.gov | Pages used |
| --- | --- | --- |
| publication-003 | [Information Memo: USAID's Response to Disinformation Across Bureaus](https://www.usaid.gov/files/3a-im-on-usaids-response-to-disinformation-across-bureaus-february-22-2022-7d2255cb4195.pdf) | 1, 2 |
| publication-009 | [A/AID Feedback on MDM Response to February Disinformation Memo](https://www.usaid.gov/files/a-aid-feedback-on-mdm-response-to-feb-disinfo-im-redacted-5458604fefe1.pdf) | 9 |
| publication-063 | [Introduction at USAID on Democracy](https://www.usaid.gov/files/fwd-introduction-at-usaid-on-democracy-9819611720f9.pdf) | 5 |
| publication-085 | [12072022 Alphabet Global Election Protection Efforts and Lessons Learned](https://www.usaid.gov/files/12072022-alphabet-global-election-protection-efforts-and-lessons-learned-3fec5811f9a7.pdf) | 1 |
| publication-116 | [Fwd: Readout 12 7 Alphabet Global Election Protection - Lessons Learned and Future Efforts Brief](https://www.usaid.gov/files/fwd-readout-12-7-alphabet-global-election-protection-lessons-learned-and-future-efforts-brief-03ba8d00e6d8.pdf) | 1, 2 |
| batch-2-004 | [Summary of Conclusions: CDDRO Zakem and SE Rubin Meeting](https://www.usaid.gov/files/SOC%20CDDRO%20Zakem%20_%20SE%20Rubin%20Meeting.pdf) | 1, 2 |
| batch-2-011 | [Briefer: Disinformation Spotlight Meeting](https://www.usaid.gov/files/Briefer%20For%20Disinformation%20Spotlight%20Meeting.pdf) | 1, 3 |
| batch-2-016 | [Information Memo: Information Manipulation Reporting](https://www.usaid.gov/files/Info%20Memo%20for%20A_AID%20-%20Information%20Manipulation%20Reporting.pdf) | 1 |
| batch-2-020 | [Action Memo: Information Resilience Council](https://www.usaid.gov/files/Action%20Memo%20-%20Information%20Resilience%20Council%20%286_28_2022%29.pdf) | 1 |
| batch-2-042 | [Staff Chat Log](https://www.usaid.gov/files/chatlog_vzakem_jowalsh_20220606.pdf) | 1 to 7 |
| batch-2-046 | [BCL: Vera Zakem Meeting with Special Envoy Rubin, GEC](https://www.usaid.gov/files/BCL%20Vera%20Zakem%20meeting%20with%20SE%20Rubin%20GEC.pdf) | 1, 2, 4, 5 |
| batch-2-071 | [Staff Chat Log](https://www.usaid.gov/files/chatlog_vzakem_cayogu_20220826.pdf) | 1 |
| batch-2-110 | [White Paper for the NSC: USAID's Efforts and Activities to Address MDM](https://www.usaid.gov/files/White%20Paper_%20USAID_s%20Efforts%20&%20Activities%20to%20Address%20MDM.pdf) | 1, 2 |
| batch-2-207 | [Information Memo: IRC Communications Pilot](https://www.usaid.gov/files/IRC%20Communications%20Pilot%20Information%20Memo.pdf) | 1, 4 |

## Check it

Clone this branch and the data repository side by side, then run:

```sh
git clone --branch meta-cards https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
python3 -I -B usaid-files-analysis/posted/gec_cards/check_figure.py --data usaid-files-data
```

It finds every quotation on its page and ends with `CHECK PASS 182 elements`. To draw the pictures again, follow [REPRODUCE.md](REPRODUCE.md).

This folder is ahead of the next release: [AHEAD_OF_RELEASE.md](AHEAD_OF_RELEASE.md).

## The other cards

### Card 2: June 2022, a USAID official on announcing a USAID council: "There cannot under any circumstances have the words content moderation anywhere or the GEC."

![June 2022, a USAID official on announcing a USAID council: "There cannot under any circumstances have the words content moderation anywhere or the GEC."](gec_card_02.png)

### Card 3: Dec. 2022, State's GEC to USAID: Alphabet suggested "a red teaming/threat ideation/hackathon collaboration between State, USAID, and Alphabet."

![Dec. 2022, State's GEC to USAID: Alphabet suggested "a red teaming/threat ideation/hackathon collaboration between State, USAID, and Alphabet."](gec_card_03.png)

### Card 4: June 2023, USAID's briefer: "We should be firm against any Global Engagement Center (GEC) attempt to seize programming control and resources."

![June 2023, USAID's briefer: "We should be firm against any Global Engagement Center (GEC) attempt to seize programming control and resources."](gec_card_04.png)

### Card 5: Sept. 2023, USAID's summary of its meeting with State's GEC Special Envoy: "he noted his skepticism about the interagency foreign malign influence (FMI) process"

![Sept. 2023, USAID's summary of its meeting with State's GEC Special Envoy: "he noted his skepticism about the interagency foreign malign influence (FMI) process"](gec_card_05.png)
