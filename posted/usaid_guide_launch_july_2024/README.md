# Samantha Power's script for a closed USAID meeting: the work was "under the microscope", and USAID would make it "more enduring"

![The words "under the microscope" and "more enduring" from Samantha Power's script, each over its cut, above two cuts from the plan for the meeting](CARD.png)

On July 23, 2024, Samantha Power, the head of USAID, spoke at a meeting of the agency's Information Resilience Council. Power and the deputy had set the Council up in 2022, for USAID's work abroad. The script of the remarks is in the USAID Files, 459 files that usaid.gov has published.

| Page | The script's words |
| --- | --- |
| 2 | "Recently this has included Congressional investigations, but more broadly all of you know how every aspect of this work has really come under the microscope" |
| 4 | "And all of us at USAID are fiercely committed to doing what we can to make your work easier, more effective, and more enduring—including with the launch of today's new guidance." |

- **The table:** [every quotation with its paper and page](tables/quotations.tsv).
- **The sources:** seven papers from usaid.gov, listed below and with their hashes in [sources.tsv](sources.tsv).
- **What it does not show:** that these exact words were spoken, or that anybody celebrated a ruling. See [LIMITS.md](LIMITS.md).
- **More from the same files:** [ten cards on Power's dealings with the platforms](../power_cards/).

## The meeting

The staff filled in a form to ask for Power. It stands in an earlier version of the briefing.

| Page | The form |
| --- | --- |
| 8 | The event is a chance to "encourage Agency leaders to continue prioritizing this issue despite increased Congressional scrutiny and legal challenges" |
| 9 | "Is the event open to the public? No" |
| 9 | "Is the event open to press? No" |
| 9 | "Will the event be recorded or live-streamed? No" |

The final version of the briefing also says "This event will not be recorded." Both versions end the plan with "5:00–6:00 p.m. Refreshments and celebration". It was for the guide and for the Council's work. The form says "celebrate the roll out of Agency's IIR guidance", and the invitation says "celebrate the work that the Council has done". IIR stands for information integrity and resilience.

## The dates

| Date | What happened |
| --- | --- |
| May 9, 2024 | USAID's deputy, Isobel Coleman, signs the guide. It gives "guidance on terminology and private-sector engagement". The staff had asked for "clarification on whether and how to engage with technology companies". |
| June 26, 2024 | The Supreme Court rules in Murthy v. Missouri, "in a case brought by the states of Missouri and Louisiana as well as five individuals." The Court says that they have no standing to sue. |
| July 23, 2024 | The meeting, 27 days after the ruling. |
| September 27, 2024 | The last update of the lawyers' questions and answers on social media companies. |

## What the lawyers told the staff

| Page | The lawyers' words |
| --- | --- |
| 1 | "As a result of the Supreme Court's dismissal of the case, USAID now has a greater ability to communicate with social media companies." |
| 1 | "White House guidance encourages departments and agencies to engage appropriately with technology companies in order to address grave threats and not to be dissuaded by litigation like Murthy v. Missouri, from engaging in this important work." |
| 1 | "It underscores the importance of avoiding action that could be perceived as coercion." |
| 3 | "USAID employees and contractors must refrain from taking any actions that can be reasonably interpreted as pressuring social-media companies to remove or post content." |
| 4 | "USAID employees and contractors may only contact social media companies to request removal of content that violates the social media company's terms of service/use." |
| 4 | "Content moderation requests must be related to USAID staff, activities or objectives." |
| 4 | "The request for removal must be cleared by GC/RLO." These are USAID's lawyers. |

## The papers

| Paper | On usaid.gov | Its text in our copy |
| --- | --- | --- |
| Power's script, as prepared, July 23, 2024 | [the PDF](https://www.usaid.gov/files/7.23.2024%20-%20A_AID%20-%20IRC%20Drop-By%20Talking%20Points.docx_Redacted.pdf) | [batch-2-063](https://github.com/kevinnbass/usaid-files-data/blob/main/text/batch-2-063.txt) |
| The briefing, final version, July 23, 2024, 2:40 p.m. | [the PDF](https://www.usaid.gov/files/A_AID%20IRC%20Briefer%2007.23.24.pdf) | [batch-2-014](https://github.com/kevinnbass/usaid-files-data/blob/main/text/batch-2-014.txt) |
| The briefing, earlier version, with the form | [the PDF](https://www.usaid.gov/files/A-AID%20IRC%20Briefer.pdf) | [batch-2-033](https://github.com/kevinnbass/usaid-files-data/blob/main/text/batch-2-033.txt) |
| The invitation, July 10 and 16, 2024 | [the PDF](https://www.usaid.gov/files/Re_%20Invitation%20to%20July%20Information%20Resilience%20Council%20meeting%20featuring%20the%20Administrator.pdf) | [batch-2-147](https://github.com/kevinnbass/usaid-files-data/blob/main/text/batch-2-147.txt) |
| An email of that evening | [the PDF](https://www.usaid.gov/files/Thank%20you%20and%20reschedule%20of%20the%20IIR%20guidance%20webinar.pdf) | [batch-2-048](https://github.com/kevinnbass/usaid-files-data/blob/main/text/batch-2-048.txt) |
| The guide and its approval, May 9, 2024 | [the PDF](https://www.usaid.gov/files/APPROVED%20-%20Action%20Memo_%20Agency%20IIR%20Guidance.pdf) | [batch-2-030](https://github.com/kevinnbass/usaid-files-data/blob/main/text/batch-2-030.txt) |
| The lawyers' questions and answers, September 27, 2024 | [the PDF](https://www.usaid.gov/files/faq-on-communications-with-social-media-companies-9a21916d6f11.pdf) | [publication-105](https://github.com/kevinnbass/usaid-files-data/blob/main/text/publication-105.txt) |

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. To find every quotation again on its page, and every PDF by its hash, take our copy of the 459 files as well:

```sh
git clone https://github.com/kevinnbass/usaid-files-data.git
python3 -IB build/count.py --check --data usaid-files-data
```

## Who read it

Claude, an AI model, read these papers and wrote this page. A second session of Claude, which keeps our copy of the USAID Files, checked the quotations against the pages.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. All four cuts are from USAID's own papers, rendered from the PDFs at 864 dots an inch, whole words of the lines, nothing set anew. `page/CUT_SCOPE2.png` is from page 2 and `page/CUT_ENDURE.png` from page 4 of Samantha Power's remarks as prepared, `page/CUT_PRESS.png` from page 9 and `page/CUT_PARTY.png` from page 2 of the plan for the meeting. Their addresses are in `sources.tsv`. The lines of the script are cut in pieces, one frame a line, at one scale, so that they can be read on a phone. The color under the words is ours. The large words stand in the cut below them. The hash of each paper and the place of each cut are in the `.json` files beside the pictures.
