# 10 White House and NSC staff of 2021 to 2024 speak in USAID's files. One NSC official holds 25 of the 52 passages.

![10 White House and NSC staff of 2021 to 2024 speak in USAID's files. One NSC official holds 25 of the 52 passages.](white_house_people_card_01.png)

The tables behind it: [every claim with its file and page](claims.tsv), [the quotations and dates](data/), [every line drawn](elements.tsv). [What it does not show](#limits). [Sources](#sources). [Check it](#check-it).

## Limits

- The administration chose which files to post. Nothing here is a share of USAID's work, money or dealings with anyone.
- The ranking counts passages in this set of files, each run of words once. It says how often a person's words stand here, not how much a person did or decided.
- Of the 52 passages 10 are a note-taker's lines from a USAID meeting, not a transcript, and 2 are a press article's report. Not ranked: 6 lines that the notes give under two guests' names together, 2 passages whose writer the page does not name, and 3 glossary lines.
- The three scenes are about Slovakia, about Russia and about a council that USAID planned. The notes of May 24, 2023 also speak of "domestic headwinds" (batch-2-195, p. 3).
- April 2022: the list of attendees says who was to come (publication-184, p. 1). No page read says who came, or that the meeting was held. Meta's side gave "mild push-back" on its number of moderators (publication-140, p. 2), and "my usual contact on Meta's security team" is not named (publication-140, p. 1).
- August 2022: USAID answered "We're good with all you suggested" and kept its own word, council, for the title (batch-2-009, p. 1).
- December 2022: the page says that YouTube's contact would "revert if they could do anything on this score" (publication-120, p. 1). It shows no answer.
- These are the staff of 2021 to 2024, not of the White House of today.

## Sources

These are USAID Files, as usaid.gov posted them. The text of each page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data), release v1.2. Page numbers count from the start of the PDF.

| File | Title on usaid.gov | Pages used |
| --- | --- | --- |
| publication-038 | [You May Be Interested](https://www.usaid.gov/files/re-you-may-be-interested-98add711d1bb.pdf) | 1 |
| publication-044 | [Summary of Conclusions: June 27 Information Integrity and Resilience IPC](https://www.usaid.gov/files/soc-for-27-june-information-integrity-and-resilience-ipc-2d5b2c4d250b.pdf) | 1, 7, 9 |
| publication-050 | [USAID S4D Concept Note: PRO-INFO](https://www.usaid.gov/files/usaid-s4d-concept-note-pro-info-cf8db2517234.pdf) | 2 |
| publication-120 | [Fwd: (EXTERNAL) Fwd Follow-up YouTube NSC Sync on Russia](https://www.usaid.gov/files/fwd-external-fwd-follow-up-youtube-nsc-sync-on-russia-f4c548af1b30.pdf) | 1 to 3 |
| publication-140 | [Re: Slovakia disinfo](https://www.usaid.gov/files/re-slovakia-disinfo-8ceaf087c12f.pdf) | 1, 2 |
| publication-150 | [Re: Anthropic](https://www.usaid.gov/files/re-anthropic-23fda6519209.pdf) | 1 |
| publication-177 | [Re: Introduction](https://www.usaid.gov/files/re-introduction-a59819a42ba6.pdf) | 2 |
| publication-184 | [Re: Meeting Request USAID Administrator Samantha Power Nick Clegg](https://www.usaid.gov/files/re-meeting-request-usaid-administrator-samantha-power-nick-clegg-fb45c1af05fe.pdf) | 1 |
| publication-234 | [Re: tomorrow's meeting](https://www.usaid.gov/files/re-tomorrow-s-meeting-f404b2d2d3a2.pdf) | 1 |
| batch-2-009 | [Informal Write-up of Mis/Dis/Malinformation Proposal](https://www.usaid.gov/files/Re_%20Informal%20write-up%20of%20mis_dis_malinformation%20proposal.pdf) | 1, 2 |
| batch-2-033 | [Briefer: Administrator Power's Remarks for a Senior-Level IRC Meeting](https://www.usaid.gov/files/A-AID%20IRC%20Briefer.pdf) | 12, 13 |
| batch-2-086 | [Tech Engagement Guidance](https://www.usaid.gov/files/Re_%20Tech%20Engagement%20Guidance.pdf) | 1, 2 |
| batch-2-110 | [White Paper for the NSC: USAID's Efforts and Activities to Address MDM](https://www.usaid.gov/files/White%20Paper_%20USAID_s%20Efforts%20&%20Activities%20to%20Address%20MDM.pdf) | 1, 2 |
| batch-2-168 | [Disinfo](https://www.usaid.gov/files/Re_%20Disinfo.pdf) | 2, 3 |
| batch-2-195 | [IRC Senior Leadership Meeting](https://www.usaid.gov/files/IRC%20Senior%20Leadership%20Meeting.pdf) | 1, 3, 4 |

## Check it

Clone this branch and the data repository side by side, then run:

```sh
git clone --branch meta-cards https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
python3 -I -B usaid-files-analysis/posted/white_house_people_cards/check_figure.py --data usaid-files-data
```

It finds every quotation on its page and ends with `CHECK PASS 273 elements`. To draw the pictures again, follow [REPRODUCE.md](REPRODUCE.md).

This folder is ahead of the next release: [AHEAD_OF_RELEASE.md](AHEAD_OF_RELEASE.md).

## The other cards

### Card 2: Robert G. Berschinski, National Security Council, 2022: from Slovakia and Meta to a call from YouTube

![Robert G. Berschinski, National Security Council, 2022: from Slovakia and Meta to a call from YouTube](white_house_people_card_02.png)

### Card 3: April 2022, the NSC official to USAID: a chat with "my usual contact on Meta's security team"

![April 2022, the NSC official to USAID: a chat with "my usual contact on Meta's security team"](white_house_people_card_03.png)

### Card 4: Dec. 2022, the NSC official on a call from YouTube: "I relayed Volkov's view that YouTube is too big to fail in Russia"

![Dec. 2022, the NSC official on a call from YouTube: "I relayed Volkov's view that YouTube is too big to fail in Russia"](white_house_people_card_04.png)

### Card 5: Aug. 2022, the NSC official asks USAID for edits to its paper and offers wording "along the lines of the below"

![Aug. 2022, the NSC official asks USAID for edits to its paper and offers wording "along the lines of the below"](white_house_people_card_05.png)
