# USAID asked Danny Rogers of GDI to give a talk for the agency. At the talk, on Breitbart News: "they're certainly on our radar ... as a high-risk outlet". Then GDI proposed "Defund" for media in Moldova, Zambia and Armenia

![USAID asked Danny Rogers of GDI to give a talk for the agency. At the talk, on Breitbart News: "they're certainly on our radar ... as a high-risk outlet". Then GDI proposed "Defund" for media in Moldova, Zambia and Armenia](gdi_card_01.png)

The tables behind it: [every claim with its file and page](claims.tsv), [the quotations and dates](data/), [every line drawn](elements.tsv). [What it does not show](#limits). [Sources](#sources). [Check it](#check-it).

All cards in one picture: [gdi_cards_all_in_one.png](gdi_cards_all_in_one.png).

## Limits

- The administration chose which files to post. Nothing here is a share of USAID's work, money or dealings with anyone.
- No checked passage shows USAID paying GDI or accepting its plan. USAID's own e-mails put the plan off. Vera Zakem, September 26, 2022: "This is not what we need right now at all." (publication-063, p. 25). February 13, 2023: "I think we will want to revisit this" (publication-063, p. 42). Card 10 draws both.
- The talk of January 5, 2022 is what a guest said. It is not an act of USAID. Its words come from a machine transcript of the video, and the cards quote only words that a second machine transcription also gave.
- On Breitbart News the cards quote the speaker. They do not say that GDI had published a rating of it.
- Defund, Downrank and Deplatform are proposals in GDI's note for Moldova, Zambia and Armenia. The line on deplatforming is about disinformation peddlers "that violate existing platform policies" (publication-065, p. 4).
- The sentence that begins "USAID has indicated" is GDI writing about USAID (publication-065, p. 3). No checked passage has USAID saying it.
- The introduction of June 10, 2022 came from a person who signs for the Office of the Director of National Intelligence and whose name is blacked out. It is not USAID's act.
- GDI's slides of January 2022 are its own. No checked passage says that they were shown at the talk.
- Card 2 says that its passages do not show the words the notice of the talk went out with. Another file prints the notice: "Please join us for a discussion on mis- dis- and mal-information and its threat to democracy with Dr. Daniel Rogers" (publication-061, p. 1).

## Sources

These are USAID Files, as usaid.gov posted them. The text of each page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data), release v1.2. Page numbers count from the start of the PDF.

| File | Title on usaid.gov | Pages used |
| --- | --- | --- |
| publication-063 | [Introduction at USAID on Democracy](https://www.usaid.gov/files/fwd-introduction-at-usaid-on-democracy-9819611720f9.pdf) | 1, 2, 5, 7, 12, 21, 25, 29, 33, 42, 45 |
| publication-064 | [GDI - D Rogers - USAID](https://www.usaid.gov/files/gdi-d-rogers-usaid-1ea6d0865e8a.pdf) | 1, 4, 6 to 8, 12, 14, 16 |
| publication-065 | [GDI Concept Note for USAID](https://www.usaid.gov/files/gdi-usaid-concept-note-august-2022-293a61098fd0.pdf) | 1 to 4 |
| publication-066 | [Information Disorder and Its Threat to Democracy (2022-01-05 at 10 00 GMT-8)](https://www.usaid.gov/files/information-disorder-and-its-threat-to-democracy-2022-01-05-at-10-00-gmt-8-87b4a4fb90f9.mp4) | 1, 2, 4 to 6 |
| publication-068 | [Draft Notice to All USAID](https://www.usaid.gov/files/re-draft-notice-that-will-be-sent-to-all-usaid-sanitized-520c3aea4610.pdf) | 1 |
| publication-070 | [Good News: Agency-Wide Date Change](https://www.usaid.gov/files/re-good-news-date-change-agency-wide-70aaceee78be.pdf) | 1 |
| publication-071 | [Great Talking to You (GDI)](https://www.usaid.gov/files/re-great-talking-to-you-gdi-0b47157bcc73.pdf) | 1 |
| publication-072 | [My Work Email Address](https://www.usaid.gov/files/re-my-work-email-address-92f7846a8d0a.pdf) | 1 |

## Check it

Clone this branch and the data repository side by side, then run:

```sh
git clone --branch meta-cards https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
python3 -I -B usaid-files-analysis/posted/gdi_cards/check_figure.py --data usaid-files-data
```

It finds every quotation on its page and ends with `CHECK PASS 349 elements`. To draw the pictures again, follow [REPRODUCE.md](REPRODUCE.md).

This folder is ahead of the next release: [AHEAD_OF_RELEASE.md](AHEAD_OF_RELEASE.md).

## The other cards

### Card 2: USAID asked Danny Rogers of GDI to "build out a 1 hour webinar that will be open to all of USAID". The notice of the talk: "This will be sent to thousands of people"

![USAID asked Danny Rogers of GDI to "build out a 1 hour webinar that will be open to all of USAID". The notice of the talk: "This will be sent to thousands of people"](gdi_card_02.png)

### Card 3: USAID's guest speaker from GDI: "this really is fifth-generation warfare that we are currently experiencing"

![USAID's guest speaker from GDI: "this really is fifth-generation warfare that we are currently experiencing"](gdi_card_03.png)

### Card 4: At USAID's talk, the speaker from GDI on Breitbart News: "they're certainly on our radar ... as a high-risk outlet"

![At USAID's talk, the speaker from GDI on Breitbart News: "they're certainly on our radar ... as a high-risk outlet"](gdi_card_04.png)

### Card 5: A question at the talk: "And because we are USAID". The speaker from GDI, on the platforms: "taking away this ridiculous immunity"

![A question at the talk: "And because we are USAID". The speaker from GDI, on the platforms: "taking away this ridiculous immunity"](gdi_card_05.png)

### Card 6: In GDI's deck, slides 6 and 8 show BREITBART pages under "Adversarial Narratives" and "Examples of Pernicious Adversarial Narratives"

![In GDI's deck, slides 6 and 8 show BREITBART pages under "Adversarial Narratives" and "Examples of Pernicious Adversarial Narratives"](gdi_card_06.png)

### Card 7: GDI's deck on GDI's work: "Along with our partners, we've redirected nearly $100M worth of ad revenue away from disinformation and toward quality journalism."

![GDI's deck on GDI's work: "Along with our partners, we've redirected nearly $100M worth of ad revenue away from disinformation and toward quality journalism."](gdi_card_07.png)

### Card 8: Johnny Walsh of USAID was introduced to GDI in June 2022. In July, Walsh sent GDI "the 10 countries we particularly have in mind"

![Johnny Walsh of USAID was introduced to GDI in June 2022. In July, Walsh sent GDI "the 10 countries we particularly have in mind"](gdi_card_08.png)

### Card 9: GDI proposed to USAID three things to do with the platforms: "Defund", "Downrank", "Deplatform"

![GDI proposed to USAID three things to do with the platforms: "Defund", "Downrank", "Deplatform"](gdi_card_09.png)

### Card 10: Zakem answers Walsh: "This is not what we need right now at all." To GDI, in February 2023: "this will need to wait until after the Summit for Democracy"

![Zakem answers Walsh: "This is not what we need right now at all." To GDI, in February 2023: "this will need to wait until after the Summit for Democracy"](gdi_card_10.png)

### Card 11: What was read, and what these passages do not show

![What was read, and what these passages do not show](gdi_card_11.png)
