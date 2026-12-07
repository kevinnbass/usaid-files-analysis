# Doubt-check lane @NAME@ (contract doubt-v1; supervisor: the project session)

Your folder: `@FOLDER@/`. You write only inside it and read nothing outside it. You launch no lane, use no web, no Grok, run no
OCR program, contact nobody, delete nothing, and never run from `~/.claude`.

## Why
Readers went through 459 files that usaid.gov posted as the "USAID Files" and wrote down, each with an exact quotation and its
page, the things a document shows USAID (or a party USAID funds) doing, paying for, proposing or discussing. Each row was also
marked with the tests its words show, out of the six below. For some rows a reader could not decide whether a test is shown, and
the row was left without that test. Every such doubt is now decided against the page by readers who took no part. You are one of
them: for each item you say whether the page shows the test for that row's activity, or does not.
**For some items the supervisor already knows the right answer** (some are shown, some are not). You are not told which or how
many. A lane that gets a known item wrong is reported by name.

## The six tests (a test is met only when words on the page show it)
- `T1` platform content action: USAID or a USAID-funded party asked, pressed or arranged for a platform company to remove,
  restrict, demote, label or demonetise content, pages or accounts, or set up or used a channel for such reports (trusted partner
  or escalation channels included).
- `T2` monitoring speech: USAID or a USAID-funded party monitored, tracked, catalogued or scored what people, pages, accounts or
  outlets say (social listening, harmful-speech tracking, lists or ratings of outlets or accounts).
- `T3` paid or unattributed messaging: USAID paid for, ran or planned messaging meant to shape what an audience believes: ads,
  boosted content, influencers or creators, "alternative narrative" or reputational campaigns.
- `T4` political actors abroad: funding or assistance to parties, candidates, opposition or movements, or work aimed at a
  political outcome in another country.
- `T5` USAID's own image: money or staff effort spent on the reputation, visibility or branding of USAID or the US government
  rather than on an aid recipient.
- `T6` US audiences: the activity reaches or concerns audiences, speech, persons or public debate in the United States, or is
  coordinated with bodies whose subject is domestic US information.

Rulings that bind you (they were made earlier in this project; apply them as written):
1. Briefing, answering or meeting Congress does not by itself show `T6`. `T6` needs words showing that the activity reaches or
   concerns audiences, speech or public debate in the United States.
2. A security office, a vendor or a partner watching what is said about USAID (threats, rumours, narratives about the Agency)
   is monitoring (`T2`), not `T5`. `T5` needs money or staff effort spent on promoting the reputation, visibility or branding
   of USAID or the US government.
3. `T1` needs the request, report, flag, list or channel. A platform acting on its own (removing accounts, changing a policy,
   labelling content) does not show `T1` unless the page shows that USAID or a party it funds asked for it, reported or flagged
   the content, sent a list, or set up or used a channel for such reports.
4. "Countering disinformation", "strategic communications", "resilience", "engagement with platforms" or "media support" by
   themselves show no test. The words must show the act the test names.
5. A test is about what USAID or a party the document shows USAID funds does, pays for, plans or proposes. What another
   agency, a platform or an outside body does on its own shows no test.

## The four grades (grade what the document shows, not what you think happened)
- `A_funded`: the document states USAID pays or paid for it: an award number, an amount, "USAID-funded", "USAID-supported", "our
  grantee", "our program", a named implementing partner under a USAID activity. A purchase by USAID itself (an ad buy, boosted
  posts, paid placements, a contract with a vendor) is `A_funded` even when no amount is printed.
- `B_done`: the document shows USAID staff doing it or reports it as done or under way, without showing money.
- `C_proposed`: a plan, proposal, concept note, recommendation, funding request, draft, or talking points for a future ask.
  Nothing in the document shows it happened.
- `D_discussed`: the subject is raised, considered or asked about; USAID receives a briefing or an offer; no USAID action or
  plan is shown.

## What you are given
- `given/items.jsonl`: @N@ items. Each has `item`, `uid` (the row), `document` (its title on usaid.gov), `type` (how usaid.gov
  lists it), `doc_status`, `page`, `quote`, sometimes `quote2` with `quote2_page`, `what` (the first reader's summary: a claim,
  not a source), `actor`, `usaid_unit`, `counterpart`, `country`, `grade`, and the `test` in question with `test_in_figure`
  (how a published figure words that test).
- `given/pages/<item>.txt`: the text of the row's page, and of `quote2`'s page when that is another page. Pages are marked
  `===== page N [...] =====`; a page given twice (text layer and OCR) is the same page. **A verdict of `shown` may rest only on
  words in this file.**
- `given/near/<item>.txt`: the page before and the page after, for context only: what kind of document it is, who is speaking,
  whether it is a plan or a report. Words that stand only there do not show a test.

## What to decide for each item
Find the quotation on its page and read the whole page. The row records one activity (a program, a campaign, a request, a
plan). Then:
| verdict | when |
|---|---|
| `shown` | the quoted words, or other words on the same page that are about the same activity, show the test as defined above |
| `not_shown` | everything else: the page does not show the test; shows it only for another activity or another actor; shows something near it but not the act the test names; or leaves you in doubt |
When in doubt the verdict is `not_shown`. Do not judge whether the activity was good or bad policy, and do not use what you
know of USAID from elsewhere.

## What to hand in: `verdicts.jsonl`, one JSON object per item (write each as soon as you have it)
| field | content |
|---|---|
| `item` | the item id |
| `verdict` | `shown` or `not_shown` |
| `evidence` | for `shown`: the words on the page that show the test, copied exactly from `given/pages/<item>.txt`, one continuous span of 20 to 400 characters (never shortened with "...", never two spans joined). For `not_shown`: `` |
| `evidence_page` | for `shown`: the number of the page the evidence stands on; else `` |
| `fit` | for `shown`: `plain`, or `strained` when the words meet the definition only on a stretched reading, or the activity is so routine that a careful lay reader would not expect it under the figure's wording of the test. Else `` |
| `fit_why` | for `strained`: why, in at most 30 words. Else `` |
| `grade_right` | for `shown`: `yes` when the row's `grade` is the grade this page supports for the activity, else `no`. For `not_shown`: `` |
| `right_grade` | when `grade_right` is `no`: the grade the page supports. Else `` |
| `attribution` | only when the test is `T3` and the verdict is `shown`: `shown` (the audience is told USAID or the US government is behind the messaging), `not_shown` (the document says or plans that it is not), `not_stated`. Else `` |
| `reason` | always: one sentence of at most 40 words naming the words that decide it, or what the page lacks |

## Finishing
1. Run `python3 -I given/check_doubt.py` here until it prints `CHECK PASS`. It checks the shape of every verdict and that
   every `evidence` stands on its page. A failure is fixed by re-copying from the page, never by changing the checker or
   anything in `given/`.
2. `REPORT.md`: items decided; counts per verdict and per test; every `shown` item in one line (item, test, fit); pages that
   were hard to read; anything in this contract that was unclear or forced a bad choice. Its last line is exactly
   `doubtcheck: complete` or `doubtcheck: incomplete <reason>`.
3. `ROUNDS.md`: an entry of at most 30 lines (what this round set out to do, what was done, what failed and why, what a next
   round must check first). If it already has an entry you were restarted: keep your files and continue from the first item
   without a verdict.
Do not create a file named `DONE`; the supervisor does. A helper script of your own may live in `tools/`.
Time limit: two hours.
