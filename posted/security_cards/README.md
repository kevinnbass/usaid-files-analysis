# In 2022 USAID's Director of Security wrote of bringing on an analyst "to help bring in IC products/information into the Agency"

![In 2022 USAID's Director of Security wrote of bringing on an analyst "to help bring in IC products/information into the Agency"](security_card_01.png)

The tables behind it: [every claim with its file and page](claims.tsv), [the quotations and dates](data/), [every line drawn](elements.tsv). [What it does not show](#limits). [Sources](#sources). [Check it](#check-it).

## Limits

- The administration chose which files to post. Nothing here is a share of USAID's work, money or dealings with anyone.
- These are plans, notes, talking points, drafts and e-mails of introduction. No page drawn here shows what an intelligence product said, or what USAID did with one.
- The pages do not say whether the analyst of August 18, 2022 was hired. No other file mentions it.
- The two e-mails signed "Office of the Director of National Intelligence" (publication-138, p. 2) are introductions, and the writer's name is blacked out. No page says that the office decided anything, or that both have the same writer. The one to the Global Disinformation Index led to a concept note, of which Vera Zakem wrote: "This is not what we need right now at all." (publication-063, p. 25).
- USAID's own answer to the comparison with the DHS board is only partly on the cards. The memo of July 11, 2022 calls its plan "a very different enterprise from DHS'" (publication-002, p. 14). Another file says: "While the DHS Board focused on coordinating across domestic agencies, we have relayed to the NSC that our effort is focused on positioning USAID to address MDM in countries where USAID operates" (batch-2-020, p. 3).
- Two quotations start inside their sentence. Johnny Walsh's begins "I'm not sure about briefing on the Info Resilience Council specifically" (publication-006, p. 1). The line on declassifying begins "When appropriate and when it advances the United States' national security objectives" (publication-107, p. 24).
- The lines of May 24, 2023 are a note-taker's, not a transcript. Talking points are words prepared for a meeting. No page read shows them said.
- Two lines of this folder's tables are put right in [AHEAD_OF_RELEASE.md](AHEAD_OF_RELEASE.md). No card is affected.

## Sources

These are USAID Files, as usaid.gov posted them. The text of each page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data), release v1.2. Page numbers count from the start of the PDF.

| File | Title on usaid.gov | Pages used |
| --- | --- | --- |
| publication-002 | [Briefer: Information Resilience Council Agency Kick-Off Meeting (Final)](https://www.usaid.gov/files/2b-final-briefer-information-resilience-council-agency-kick-off-meeting-2899953371e4.pdf) | 9, 11, 14, 15 |
| publication-006 | [ACVFA and Dis/Misinformation](https://www.usaid.gov/files/acvfa-dis-misinformation-2dd981ce973d.pdf) | 1 to 4 |
| publication-024 | [MDM Response to February 2022 Disinformation Memo](https://www.usaid.gov/files/fbs-5i-mdm-response-to-feb-2022-disinfo-im-november-7-2022-eebcf5c11771.pdf) | 1, 3, 5 |
| publication-060 | [Upcoming Meeting with DA Coleman on Disinformation](https://www.usaid.gov/files/upcoming-meeting-with-da-coleman-on-disinformation-3e9abcb2bb24.pdf) | 12, 13 |
| publication-063 | [Introduction at USAID on Democracy](https://www.usaid.gov/files/fwd-introduction-at-usaid-on-democracy-9819611720f9.pdf) | 1 to 3, 14, 25, 42 |
| publication-107 | [FMI engagement content A/AID](https://www.usaid.gov/files/fmi-engagement-content-a-aid-e40fd4113259.pdf) | 2, 24 |
| publication-138 | [Re: Introduction re industry support to fact checking and grass roots efforts to counter disinformation and malign influence around the world](https://www.usaid.gov/files/re-introduction-re-industry-support-to-fact-checking-and-grass-roots-efforts-to-counter-disinformation-and-malign-influence-around-the-world-0b71964ceac4.pdf) | 1, 2 |
| batch-2-022 | [Isobel Chat](https://www.usaid.gov/files/Isobel%20chat.._.pdf) | 1 |
| batch-2-046 | [BCL: Vera Zakem Meeting with Special Envoy Rubin, GEC](https://www.usaid.gov/files/BCL%20Vera%20Zakem%20meeting%20with%20SE%20Rubin%20GEC.pdf) | 1, 2 |
| batch-2-090 | [Information Resilience Council Communications Working Group Update](https://www.usaid.gov/files/Information%20Resilience%20Council%20Communications%20Working%20Group%20update.pdf) | 1 |
| batch-2-195 | [IRC Senior Leadership Meeting](https://www.usaid.gov/files/IRC%20Senior%20Leadership%20Meeting.pdf) | 1 to 4 |

## Check it

Clone this branch and the data repository side by side, then run:

```sh
git clone --branch meta-cards https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
python3 -I -B usaid-files-analysis/posted/security_cards/check_figure.py --data usaid-files-data
```

It finds every quotation on its page and ends with `CHECK PASS 217 elements`. To draw the pictures again, follow [REPRODUCE.md](REPRODUCE.md).

This folder is ahead of the next release: [AHEAD_OF_RELEASE.md](AHEAD_OF_RELEASE.md).

## The other cards

### Card 2: 2022, USAID's Director of Security: "we are in the process of bringing on a specialized contract disinformation Intel analyst"

![2022, USAID's Director of Security: "we are in the process of bringing on a specialized contract disinformation Intel analyst"](security_card_02.png)

### Card 3: 2022: an e-mail signed "Office of the Director of National Intelligence" introduces Meta's Director for Global Threat Disruption to two USAID officials

![2022: an e-mail signed "Office of the Director of National Intelligence" introduces Meta's Director for Global Threat Disruption to two USAID officials](security_card_03.png)

### Card 4: 2022, a USAID deputy assistant administrator: "we're under instructions to keep that extremely non-public (due to a PR disaster that DHS experienced over a similar body)"

![2022, a USAID deputy assistant administrator: "we're under instructions to keep that extremely non-public (due to a PR disaster that DHS experienced over a similar body)"](security_card_04.png)

### Card 5: 2023, a USAID official to two White House guests, in the notes: "where would you have us use NSC/IC support to protect NS efforts and protect our reputation?"

![2023, a USAID official to two White House guests, in the notes: "where would you have us use NSC/IC support to protect NS efforts and protect our reputation?"](security_card_05.png)
