# National Security Council staff, 2021 to 2024, in their own e-mails: Ethiopia, Twitter, YouTube, Anthropic

![National Security Council staff, 2021 to 2024, in their own e-mails: Ethiopia, Twitter, YouTube, Anthropic](white_house_own_words_card_01.png)

The tables behind it: [every claim with its file and page](claims.tsv), [the quotations and dates](data/), [every line drawn](elements.tsv). [What it does not show](#limits). [Sources](#sources). [Check it](#check-it).

## Limits

- The administration chose which files to post. Nothing here is a share of USAID's work, money or dealings with anyone.
- The e-mails show what National Security Council staff wrote. They do not show what USAID or a company then did.
- 16 e-mails by 8 people is a count of the checked passages, not of everything in the files. Card 1 shows 7 of them.
- Five of the seven e-mails on card 1 are about other countries: Ethiopia, the Northern triangle, Russia and South Korea. The other two are about USAID's plan for a council (August 26, 2022) and about guidance on talks with tech companies (January 11, 2024).
- "We can't do this domestically." stands in a note-taker's notes of a meeting (batch-2-195, p. 4). It is not a transcript.
- "this is not a USG thing" goes on: "but rather we are helping make the connection for ROK, who asked to get in touch" (publication-150, p. 1).
- The YouTube e-mails of October 4, 2022 went to google.com addresses. USAID received the thread on December 22, 2022, as a forward.
- On September 12, 2022 USAID answered: "These are bilateral USAID - tech mtgs on specific issues." (publication-234, p. 1).
- These are the staff of 2021 to 2024, not of the White House of today.

## Sources

These are USAID Files, as usaid.gov posted them. The text of each page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data), release v1.2. Page numbers count from the start of the PDF.

| File | Title on usaid.gov | Pages used |
| --- | --- | --- |
| publication-120 | [Fwd: (EXTERNAL) Fwd Follow-up YouTube NSC Sync on Russia](https://www.usaid.gov/files/fwd-external-fwd-follow-up-youtube-nsc-sync-on-russia-f4c548af1b30.pdf) | 1 to 3 |
| publication-150 | [Re: Anthropic](https://www.usaid.gov/files/re-anthropic-23fda6519209.pdf) | 1, 2 |
| publication-177 | [Re: Introduction](https://www.usaid.gov/files/re-introduction-a59819a42ba6.pdf) | 2 |
| publication-234 | [Re: tomorrow's meeting](https://www.usaid.gov/files/re-tomorrow-s-meeting-f404b2d2d3a2.pdf) | 1, 2 |
| batch-2-009 | [Informal Write-up of Mis/Dis/Malinformation Proposal](https://www.usaid.gov/files/Re_%20Informal%20write-up%20of%20mis_dis_malinformation%20proposal.pdf) | 1 |
| batch-2-086 | [Tech Engagement Guidance](https://www.usaid.gov/files/Re_%20Tech%20Engagement%20Guidance.pdf) | 1, 2 |
| batch-2-195 | [IRC Senior Leadership Meeting](https://www.usaid.gov/files/IRC%20Senior%20Leadership%20Meeting.pdf) | 1, 3 to 5 |

## Check it

Clone this branch and the data repository side by side, then run:

```sh
git clone --branch meta-cards https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
python3 -I -B usaid-files-analysis/posted/white_house_own_words_cards/check_figure.py --data usaid-files-data
```

It finds every quotation on its page and ends with `CHECK PASS 228 elements`. To draw the pictures again, follow [REPRODUCE.md](REPRODUCE.md).

This folder is ahead of the next release: [AHEAD_OF_RELEASE.md](AHEAD_OF_RELEASE.md).

## The other cards

### Card 2: Sept. 2022, a National Security Council staffer to USAID: "Lorri, please make sure to include that in the updates tomorrow". "We have asked GEC et al to do the same."

![Sept. 2022, a National Security Council staffer to USAID: "Lorri, please make sure to include that in the updates tomorrow". "We have asked GEC et al to do the same."](white_house_own_words_card_02.png)

### Card 3: Oct. 2022: National Security Council staff send google.com addresses "a preliminary list of organizations affected by the demonetization in Russia"

![Oct. 2022: National Security Council staff send google.com addresses "a preliminary list of organizations affected by the demonetization in Russia"](white_house_own_words_card_03.png)

### Card 4: May 2023, USAID's notes of its talk with two guests from the White House and the NSC: "We can't do this domestically."

![May 2023, USAID's notes of its talk with two guests from the White House and the NSC: "We can't do this domestically."](white_house_own_words_card_04.png)

### Card 5: Feb. 2024, in a thread with the subject "Re: Anthropic", a National Security Council staffer writes "good to go to get contacts", and "this is not a USG thing"

![Feb. 2024, in a thread with the subject "Re: Anthropic", a National Security Council staffer writes "good to go to get contacts", and "this is not a USG thing"](white_house_own_words_card_05.png)
