# USAID and Meta, 2022 to 2023: an offer on content moderation, lists for Meta, and questions on who monitors content

![USAID and Meta, 2022 to 2023: an offer on content moderation, lists for Meta, and questions on who monitors content](meta_card_01.png)

The tables behind it: [every claim with its file and page](claims.tsv), [the quotations and dates](data/), [every line drawn](elements.tsv). [What it does not show](#limits). [Sources](#sources). [Check it](#check-it).

All cards in one picture: [meta_cards_all_in_one.png](meta_cards_all_in_one.png).

## Limits

- The administration chose which files to post. Nothing here is a share of USAID's work, money or dealings with anyone.
- Most lines are offers, plans and questions. They do not show that the thing was done. On January 6, 2022 USAID offered three areas. That they were "entirely within the realm of what FB could and would do" is USAID's report of what Meta's official said (publication-187, p. 2).
- No card shows a request to remove or restrict a post. Card 3 is the reverse: USAID asks to have its own page "republished" (publication-207, p. 2).
- The list from Moldova has a sequel. Card 7 ends on USAID's question to Meta of October 28, 2022. Meta answers on the same page three days later: "let me dig in on the trusted list" (publication-190, p. 2). On December 8, 2022 Vera Zakem wrote that "Meta has accepted a number of organizations from Moldova into its trusted partner program" (publication-114, p. 1). No page says in one sentence that these are the organizations on the list. [A later card](../moldova_list_card/) sets the pages in order.
- The notes of October 28, 2022 set their own limit just before the list, and card 6 draws it: "We can't tell them how to do content moderation, but we can be their eyes and ears on the ground." (batch-2-124, p. 1).
- The White House official offered to push Meta's head of security policy, not Nick Clegg. No page drawn says that anyone was pushed. Ten days later the same official reported "mild push-back" from Meta's side (publication-140, p. 2).
- The e-mail owed to Meta (June 2, 2022) and the list of elections (July 12, 2022, an internal chat) are things to send. No page drawn here shows them sent.
- Nothing on the page of December 17, 2022 shows Meta's answers, or that the call took place.

## Sources

These are USAID Files, as usaid.gov posted them. The text of each page, and the proof that each copy is usaid.gov's, are in [usaid-files-data](https://github.com/kevinnbass/usaid-files-data), release v1.2. Page numbers count from the start of the PDF.

| File | Title on usaid.gov | Pages used |
| --- | --- | --- |
| publication-099 | [Call with meta on Monday](https://www.usaid.gov/files/call-with-meta-on-monday-6cb211da9fe2.pdf) | 1 |
| publication-140 | [Re: Slovakia disinfo](https://www.usaid.gov/files/re-slovakia-disinfo-8ceaf087c12f.pdf) | 1, 2 |
| publication-170 | [Re: Follow up](https://www.usaid.gov/files/re-follow-up-bed1391b3924.pdf) | 1, 3 |
| publication-184 | [Re: Meeting Request USAID Administrator Samantha Power Nick Clegg](https://www.usaid.gov/files/re-meeting-request-usaid-administrator-samantha-power-nick-clegg-fb45c1af05fe.pdf) | 1 |
| publication-187 | [Re: Meeting with Meta today](https://www.usaid.gov/files/re-meeting-with-meta-today-78eba864de45.pdf) | 1, 2 |
| publication-190 | [Re: Meta Eastern Europe contact](https://www.usaid.gov/files/re-meta-eastern-europe-contact-3177031ca369.pdf) | 2, 3 |
| publication-203 | [Re: Summit of Americas](https://www.usaid.gov/files/re-summit-of-americas-9dd45b91529d.pdf) | 3 |
| publication-207 | [Re: Thanks for the discussion](https://www.usaid.gov/files/re-thanks-for-the-discussion-d784a718202f.pdf) | 1, 2 |
| publication-208 | [Re: Thanks!](https://www.usaid.gov/files/re-thanks-328c9a55a713.pdf) | 1 |
| publication-221 | [Re: USAID-Meta Coordination](https://www.usaid.gov/files/re-usaid-meta-coordination-a42a3070cedf.pdf) | 1 |
| publication-254 | [chatlog vzakem jowalsh 20220712](https://www.usaid.gov/files/chatlog-vzakem-jowalsh-20220712-e595433faa4e.pdf) | 3 |
| batch-2-124 | [IRC External Engagement Subgroup Meeting Notes (Draft)](https://www.usaid.gov/files/221028%2C%20IRC%20External%20Engagement%20Meeting%20Notes%20-%20DRAFT.docx.pdf) | 1 |
| batch-2-167 | [GC Guidance on Communications with Social Media Companies](https://www.usaid.gov/files/Re_%20GC%20Guidance%20on%20Communications%20with%20Social%20Media%20Companies_20231021.pdf) | 1, 2 |

## Check it

Clone this branch and the data repository side by side, then run:

```sh
git clone --branch meta-cards https://github.com/kevinnbass/usaid-files-analysis.git
git clone https://github.com/kevinnbass/usaid-files-data.git
python3 -I -B usaid-files-analysis/posted/meta_cards/check_figure.py --data usaid-files-data
```

It finds every quotation on its page and ends with `CHECK PASS 244 elements`. To draw the pictures again, follow [REPRODUCE.md](REPRODUCE.md).

This folder is ahead of the next release: [AHEAD_OF_RELEASE.md](AHEAD_OF_RELEASE.md).

## The other cards

### Card 2: USAID offered Meta cooperation on "expanding content moderation". USAID's report of Meta's answer: "all are entirely within the realm of what FB could and would do"

![USAID offered Meta cooperation on "expanding content moderation". USAID's report of Meta's answer: "all are entirely within the realm of what FB could and would do"](meta_card_02.png)

### Card 3: Facebook had taken down USAID's own youth page. USAID asked for help to have it "republished"

![Facebook had taken down USAID's own youth page. USAID asked for help to have it "republished"](meta_card_03.png)

### Card 4: USAID to Meta: "an increasing number of conversations between USAID and Meta", among them one that week with the Administrator and Nick Clegg

![USAID to Meta: "an increasing number of conversations between USAID and Meta", among them one that week with the Administrator and Nick Clegg](meta_card_04.png)

### Card 5: USAID wrote to Meta of "connecting our missions in the LAC region with your content teams". Meta proposed a talk on "a partnership to address the concerns you and the Administrator have raised with respect to misinformation"

![USAID wrote to Meta of "connecting our missions in the LAC region with your content teams". Meta proposed a talk on "a partnership to address the concerns you and the Administrator have raised with respect to misinformation"](meta_card_05.png)

### Card 6: USAID staff wrote of a follow-on e-mail to Meta on joint work "with Slovakia/Moldova", of "a list of priority elections" to send, and of a list "that can be passed to Meta"

![USAID staff wrote of a follow-on e-mail to Meta on joint work "with Slovakia/Moldova", of "a list of priority elections" to send, and of a list "that can be passed to Meta"](meta_card_06.png)

### Card 7: USAID asked Meta: "Did anything ever result from us forwarding the trusted list from our Moldova mission to you guys?"

![USAID asked Meta: "Did anything ever result from us forwarding the trusted list from our Moldova mission to you guys?"](meta_card_07.png)

### Card 8: Questions put forward for a call with Meta: the role of Telus in Bulgaria, the languages it monitors, and how Slovakia's government and civil society can be "heard by Meta"

![Questions put forward for a call with Meta: the role of Telus in Bulgaria, the languages it monitors, and how Slovakia's government and civil society can be "heard by Meta"](meta_card_08.png)

### Card 9: Joshua Machleder of USAID wrote that the agency lawyers' guidance seemed to require "GC approval" for a meeting like one with Meta "to talk about X-check"

![Joshua Machleder of USAID wrote that the agency lawyers' guidance seemed to require "GC approval" for a meeting like one with Meta "to talk about X-check"](meta_card_09.png)

### Card 10: What was read, and what this does not show

![What was read, and what this does not show](meta_card_10.png)
