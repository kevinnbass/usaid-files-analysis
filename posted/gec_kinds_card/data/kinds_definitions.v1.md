# Kinds of passage on State's Global Engagement Center: definitions, version 1 (supervisor of the usaid project, 2026-12-10)

Drafted by a lane of the posts project (`docs/waves/gec_kinds_draft/DEFINITIONS.md`, sha256 f67e7bd9) and ruled on by the
supervisor (`docs/waves/GEC_KINDS_RULINGS.md`). This text is the release: a contract for readers is built around it word for
word, and it does not change under a running wave.

Unit: the passage (229 in `data/rows/gec/PASSAGE_GROUPS.r4.tsv`), read once in its fullest run. A kind says what a passage is
ABOUT, never that the thing was done: "planned", "proposed", "agreed" and "asked for" count the same as "done".

## How a passage is read
A reader gives every passage ONE kind, in two steps.
- **Step 1, the words.** Apply each kind's test to the quoted words and `actor_printed` only: nothing from the document's
  title, its topic, other pages or memory. Record every kind whose test the words meet.
- **Step 2, the page, only for an unprinted element.** Where a test needs a party or a referent that the words do not print
  ("you", "they", "this", "He", "the Framework", "the report", a missing subject, a missing "with whom"), read the passage's
  own page and fill that element ONLY from words of that page that name it for this passage:
  (i) a heading, title, label or table header the passage stands under;
  (ii) the sentence or line directly before or after it in the same paragraph, list or message, naming the referent or the
  antecedent;
  (iii) the From, To or signature lines of the message the passage stands in, for "I", "we" and "you".
  Quote those words (`page_words`: one run of at most 40 words, exactly as the page prints them). The page may fill a party
  or a referent; it never adds an act, a judgment or a request that the quoted words do not state. If the page does not
  print the element in one of these three ways, the passage is `not decidable on the page`.
- You are not asked whether the quoted words stand on the page (two audits checked that). If you do not find them there,
  class the passage from its words and say so in your note.
- Record `from_the_words`: `yes` when the words and `actor_printed` alone print every party and referent the kind's test
  needs; `no` when step 2 filled one (name the element).

## Common rules
1. **USAID side (U)**: the words or `actor_printed` name USAID, the Agency, or a unit or person of list A (`KINDS_LISTS.tsv`,
   built from the names table of the pass: a person is on it only where a file prints the person's USAID office or title, with
   that page). "I/we/our/us" is USAID side when `actor_printed` is on list A, or when the words name USAID as the group
   spoken of in the same passage. Initials or first names alone (MK, CR, Josh, Julie, SP) are on no list.
2. **GEC side (G)**: the words or `actor_printed` name the GEC, the Global Engagement Center, State/GEC, a GEC liaison, POC,
   staff or adviser, or a person of list B (the same table: a person a file prints as of the GEC, with that page).
3. "State", "the Department", "DoS", "State bureaus" alone never stand for the GEC, in step 1 or in step 2, unless the words
   themselves join them ("State/GEC", "State's Global Engagement Center").
4. A test that needs an unprinted party or referent is NOT met from the words; it is met only through step 2.
5. **One kind each.** Record every kind whose test is met, then give the passage the first of them in this order:
   **guarding > together > asking > judging > passing > its own work > neither**.

## GUARDING: USAID keeps something from the GEC or keeps its distance
G1 the one keeping is USAID side. G2 the one kept from or held against is the GEC side. G3 the words show the keeping: the
GEC's name or mention kept out; control or a share of programming, money, resources, a lead or a mandate held against the
GEC's claim or role ("firm against", "guard", "co-own" against its role, "no such mandate"); information withheld from it.
Not: a worry about its work, a comparison of money or size, USAID matching State's structure (judging or its own work).
- Meets: "We should be firm against any Global Engagement Center (GEC) attempt to seize programming control and resources."
- Meets: "There cannot under any circumstances have the words content moderation anywhere or the GEC."
- Near miss: "A coordinator would also ensure some parity with the Department of State where the Bureau for Cyber and Digital
  Policy and the Global Engagement Center house Coordinators on this topic." (nothing is kept from the GEC: its own work)
- Near miss: "DRG is concerned non-democratic or backsliding democracies could use such a framework to silence critics" (a
  worry, nothing kept: judging)

## TOGETHER: an act that USAID and the GEC both perform
T1 USAID side is a party. T2 GEC side is a party. T3 one act the two perform with each other: meet, talk, coordinate, align,
partner, collaborate, engage, work with or through, co-host, a detail or liaison of staff between them, one including the
other in a team; done, planned, proposed, or asked for (a request for a meeting or a check-in is together). A title or tab
line that names a meeting of the two is together. Not: a refused or withheld act (it may be guarding); the GEC with a
company, State or posts while USAID is no party; USAID and the GEC only named in the same list of attendees, members or
agencies; one side only giving the other information, products or review (that is passing).
- Meets: "USAID is including GEC staff in our ProINFO design team and other technical gatherings to improve our collective efforts."
- Meets: "I met with Jaime Rubin this week."
- Near miss: "GEC will coordinate with Alphabet POC's and department stakeholders to get a plan of action in place." (the GEC
  with a company: its own work)
- Near miss: "briefed Department seniors and expert level representatives from GEC, CDP, DRL, INR, WHA, EUR, NEA, AF, SCA,
  EAP, CT, as well as USAID, and DHS." (a list of the briefed: neither)

## ASKING: USAID asks the GEC for something it would give or answer
A1 the one asking is USAID side. A2 the one asked is the GEC side. A3 request form: ask/asked/request, an "Ask:" or "ASK:"
marker, a question put to "you", "need for GEC to", "would like", "follow up on". A4 the thing asked is something the GEC
gives, does or answers (information, products, declassification, an update, a view), not an act both perform (together).
- Meets: "She asked SE Rubin to inform USAID of who signs onto GEC’s framework."
- Meets: "ASK: Can you share the latest update on GEC's campaigns, how you are assessing their impact, and future plans?"
  (through step 2 if the page names "you")
- Near miss: "TTC: What is GEC doing in the TTC space to prepare for the upcoming ministerial?" (no request form in the words:
  its own work, unless step 2 finds an "Ask" label it stands under)

## JUDGING: the words judge the GEC or its work, or report a judgment of it
J1 the GEC side or its work or products is named. J2 a judgment: how good, useful, known, used, timely or relevant;
criticism, scrutiny, distrust, concern; its limits stated as a gap ("restricted", "lacks"); or a comparison of the GEC or
its work with USAID's. Anyone may be the judge (USAID staff, missions, Congress, the GEC's own staff). Not: thanks or
appreciation for a thing given or done (the giving is passing, the doing its own work); a status stated without a judgment.
- Meets: "GEC has gotten a lot of criticism."
- Meets: "This data is shared with USAID and other agencies, however it seems to have limited usage." (a giving and a
  judgment of it: judging ranks first)
- Near miss: "with USAID and State providing 72% and 28% respectively in E&E" (the comparison is with State: its own work or
  neither)
- Near miss: "USAID recognizes that the Department of State’s Global Engagement Center (GEC) is the lead federal agency for
  countering disinformation and propaganda." (a status stated: its own work)

## PASSING: one of the two gives the other information, products, review or help
P1 USAID side is the giver or the receiver. P2 GEC side is the other. P3 the words state the giving with a verb of giving
between them (share with, send, provide to, inform, brief, review for, give feedback or advice to, offer help to): done,
planned, agreed as a task, or offered; a request BY THE GEC to USAID for such a giving is passing too. Not: a request by
USAID to the GEC (asking); one side merely using, knowing of, lacking or having access to the other's products (judging or
its own work); an act both perform (together).
- Meets: "GEC to share information with USAID on countries that may sign onto their framework"
- Meets: "We also want to thank the United States Department of State Global Engagement Center for their review and feedback."
- Near miss: "USAID field missions report challenges in accessing and fully utilizing GEC information and analytical
  products" (use judged, no giving stated: judging)
- Near miss: "She asked SE Rubin to inform USAID of who signs onto GEC’s framework." (USAID's request: asking)

## ITS OWN WORK: what the GEC does, is or has, with USAID no party
W1 the GEC side is the actor or the owner. W2 the words state or ask what it does, did, will do, has, is, is mandated to do,
publishes, funds or recommends, including its dealings with companies, State, posts or other countries, and USAID's citing
of its reports in a sentence. W3 no test above is met.
- Meets: "SE Rubin shared that GEC will publish a report on PRC information manipulation within the next two weeks."
- Meets: "State/ GEC does standing monthly calls with the Google/ YouTube team."
- Near miss: "GEC. (August 2020). Pillars of Russia’s disinformation and propaganda ecosystem. Special report." (a citation:
  neither)

## NEITHER: logistics, lists, citations
N1 the GEC side stands only in a line that states no act of it: attendees, participants, invitees, speakers or presenters on
an agenda, cc or distribution, a clearance line, a signature, room, time, arrival or escort, a citation or a pointer to a
document, a list of agencies, bureaus, organisations or resources. N3 or the words name it and meet no other test.
- Meets: "GEC will act as escort"
- Meets: "Attendees: State • GEC: Deputy Coordinator Joe Parente"

## NOT DECIDABLE ON THE PAGE
The words print no GEC side, or lack a party or a referent a test needs, and step 2 does not find it on the page in one of
its three ways. Such a passage gets no kind; it is counted on its own or left off, never folded into a kind.

## Words a card may print for each count (only after the audit and the supervisor's rulings; "passages about", never "times")
guarding: "passages about USAID guarding its ground from the GEC"; together: "passages about USAID and the GEC working
together, done or planned"; asking: "passages about USAID asking the GEC for something"; judging: "passages that judge the
GEC or its work"; passing: "passages about one passing the other information, products or review"; its own work: "passages
about the GEC's own work"; neither: "passages that only list or cite the GEC". A merged class takes the words the ruler
gives it. A count on a card is a count of distinct passages: the same words in several files once (the 206 runs of the
table), with the number that rest on the page's words (`from_the_words` no) stated in the foot.
