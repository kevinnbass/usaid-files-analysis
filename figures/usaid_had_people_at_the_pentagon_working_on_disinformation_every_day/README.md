# The foreign aid agency had people at the Pentagon working on disinformation

![One passage of a USAID e-mail of May 11, 2022, set large, with the crew, the Pentagon and the words "every day" marked in yellow. The full text is in ALT.txt.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

USAID was the U.S. government's agency for foreign aid. In May 2022 it had a new senior adviser for technology and democracy. The director of its Office of Civilian Military Cooperation wrote a welcome:

> In addition to the welcome from broader CPS, I wanted to introduce you to the crew working on Disinformation in the Office of Civilian Military Cooperation (CMC). We run the USAID relationship with DOD and our folks in DC, the Pentagon, and at each of the COCOMs are working on USAID and DOD interests in this disinformation/technology/security/governance space every day. We would love to connect with you on what opportunities we are pursuing and some of the challenges we're grappling with. So you know on this email - we have:

A list of eight items follows. All eight are blacked out. Then:

> Each of these team members are working on these issues every day -- and supporting the USAID teams at the combatant commands who are focused on civ-mil efforts in the field. Our EUCOM team in particular right now is highly focused on this set of issues as they engage in planning for next steps in Eastern Europe.

The e-mail is signed "(CMC Director)". It is [a file of the USAID Files](https://www.usaid.gov/files/fwd-new-senior-advisor-for-technology-and-democray-8baeed507f2f.pdf), PDF page 1, sent on May 11, 2022, at 2:08 PM.

| Letters | What they mean |
| --- | --- |
| DOD | the Defense Department |
| COCOMs | the combatant commands, the big commands of the U.S. military |
| EUCOM | the European Command, one of them |
| CPS | USAID's bureau for conflict prevention, to which the office belonged |

The new colleague sent it on the same day, with a line on the office: "On CMC - I've worked a ton with COCOMs in my prior life and SOF, so a bit of a familiar territory." SOF are special operations forces.

[Every quotation with its document and page](tables/the_words.tsv).

## What speaks against a big reading

1. **It was the office's job to work with the military.** Its name says so. An aid agency that works in wars needs somebody who talks with the military, and the e-mail shows no secret.
2. **The e-mail names four subjects,** disinformation, technology, security and governance. It doesn't say how much of the work was on disinformation.
3. **It speaks of work, not of what the work was.** It names no operation, no target and no product.
4. **"USAID and DOD interests" are two interests.** The e-mail doesn't say that the military gave orders to USAID, and it doesn't say that the military paid.
5. **USAID drew a line between its work and the military's.** [A memo of February 14, 2022](https://www.usaid.gov/files/3a-im-on-usaids-response-to-disinformation-across-bureaus-february-22-2022-7d2255cb4195.pdf) for the head of the agency says on PDF page 17: "Programs generally aim to increase resilience in the media and information space, rather than engage in information/psychological operations or strategic communications to amplify U.S. foreign policy narratives, which are in the purview of the Department of Defense and Department of State, respectively."
6. **It is a friendly welcome.** Somebody who presents a team to a new colleague makes it sound busy.
7. **USAID signed openly from such posts.** [An e-mail of January 13, 2023](https://www.usaid.gov/files/re-gdi-redacted-16e879d98799.pdf) has the signature "USAID Deputy Development Advisor U.S. Special Operations Command (SOCOM)", PDF page 1.

## How to check it

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

It needs Python 3.11 or later and [Pillow](build/requirements.txt). It looks up each quotation of the page, the card and the description in the table and draws the card again. Success ends with `count: PASS`. With the saved documents, `--papers FOLDER` finds every quotation in its document. [Addresses and file hashes](sources.tsv). The e-mail's page is a picture, so its words were typed from the picture by a machine and read against it. The card is set in our type, the yellow is ours.

More from the USAID Files: [the whole analysis](../../README.md).
