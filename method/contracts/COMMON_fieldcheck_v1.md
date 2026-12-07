# Field-check lane @NAME@ (contract fieldcheck-v1; supervisor: the project session)

Your folder: `@FOLDER@/`. You write only inside it and read nothing outside it. You launch no lane, use no web, no Grok, run no
OCR program, contact nobody, delete nothing, and never run from `~/.claude`.

## Why
Readers went through 459 files that usaid.gov posted as the "USAID Files" and wrote down, each with an exact quotation and its
page, the things a document shows USAID (or a party USAID funds) doing, paying for, proposing or discussing. Two fields of those
rows are about to carry published counts and were never read by a second reader:
- for messaging (campaigns, ads, posts, content meant to shape what an audience believes): whether the audience is told that
  USAID or the US government is behind the message;
- for printed amounts of money: whether the amount stands on the page as written down, and what the money is for.
You are one of the readers who now check them against the page. You took no part in the first reading.
**For some items the supervisor already knows the right answer.** You are not told which or how many. A lane that gets a known
item wrong is reported by name.

## What you are given
- `given/items.jsonl`: @N@ items (@NA@ attribution items, @NM@ amount items). Each has `item`, `kind` (`attribution` or
  `amount`), `document` (its title on usaid.gov), `type` (how usaid.gov lists it), `page`, `quote`, sometimes `quote2` with
  `quote2_page`, `what` (the first reader's summary of the row: a claim, not a source) and `grade` (the first reader's evidence
  grade: `A_funded` paid for, `B_done` done, `C_proposed` planned or proposed, `D_discussed` only raised). An amount item also
  has `amount`: the amount string you judge.
- `given/pages/<item>.txt`: the text of the row's page, and of `quote2`'s page when that is another page.
- `given/near/<item>.txt`: the page before and the page after the row's page.
Pages are marked `===== page N [...] =====`; a page given twice (text layer and OCR of the page image) is the same page; the OCR
can misread a word. Do not judge whether the activity was good or bad policy, and do not use what you know of USAID from
elsewhere: only words in these files count.

## Attribution items: is the audience told who is behind the message?
The row records messaging that USAID or a party it funds paid for, ran or planned. Read the quotation, then the whole of the
row's page and its neighbouring pages, and decide `told`:
| `told` | when |
|---|---|
| `shown` | words on the row's page or a neighbouring page show that the audience is told USAID or the US government is behind this messaging: USAID's or the US government's name or logo on the ad, post or content; the content is "branded" or co-branded; it runs on USAID's own channels (USAID's, a Mission's or the US Embassy's own website, social-media account, press release or event; a USAID official speaking as such); "from the American people" |
| `not_shown` | words on those pages say or plan that the audience is not told: unbranded, no attribution, "without USAID branding", a branding or marking waiver or exception, placed through partners, local voices or others so that USAID or the US government does not appear |
| `not_stated` | everything else: the pages say nothing about how the audience learns who is behind the message, or leave you in doubt |
When in doubt: `not_stated`.
1. Judge the messaging the row records. Words about another campaign, another product or another actor on the same pages do not
   count.
2. That a message is about USAID's work, or "tells USAID's story", does not by itself show that the audience is told USAID is
   behind it. Look for one of the signals in the table.
3. A plan counts like a report: a plan to brand the content is `shown`; a plan to leave it unbranded is `not_shown`.
4. If the pages show that part of this messaging is attributed and part is not, answer `not_shown`, give the words about the
   part that is not, and say in `reason` that another part is attributed.

## Amount items: does the amount stand, and what is it for?
1. `stands`: `yes` when the `amount` string, exactly as given, stands on the row's page or on `quote2`'s page (the pages in
   `given/pages/<item>.txt`). White space and line breaks may differ; nothing else may (not a digit, not the currency sign or the
   unit, not the words that are part of the string). When `amount` joins several amounts with `;`, every part must stand there.
   Otherwise `no`: also when the page prints the money only in another form (`$5,000,000` for `$5 million`) or only on a
   neighbouring page.
2. When `stands` is `no`: `scope` is `unclear`, `for_words` and `for_page` are empty, and `reason` says what the page prints
   instead, or that it prints no such amount.
3. When `stands` is `yes`:
   - `for_words`: the document's own words saying what this money is or pays for, copied exactly from `given/pages/<item>.txt` or
     `given/near/<item>.txt` (one continuous span of 15 to 400 characters, never shortened with "...", never two spans joined),
     and `for_page`, the number of the page they stand on. Empty (and `for_page` empty) when the document does not say.
   - `scope`, one of:
     | `scope` | when |
     |---|---|
     | `this_activity` | the money is the cost or budget of the activity the row records (its quotation and `what`) |
     | `part` | the money is the cost of one part of that activity (one line item, one country, one phase, the ad buys of a campaign) |
     | `larger` | the money is the budget, ceiling or total of a program, award, office or fund that the activity sits in, so it pays for more than the row's activity |
     | `not_a_cost` | the number is not money spent or planned by USAID or a party it funds: a reach figure, a value of trade, another party's money |
     | `unclear` | the pages do not let you say which; when in doubt, `unclear` |

## What to hand in: `answers.jsonl`, one JSON object per item (write each as soon as you have it)
| field | attribution item | amount item |
|---|---|---|
| `item` | the item id | the item id |
| `kind` | `attribution` | `amount` |
| `told` | `shown`, `not_shown` or `not_stated` | leave out |
| `evidence` | for `shown` and `not_shown`: the words that show it, copied exactly from `given/pages/<item>.txt` or `given/near/<item>.txt`, one continuous span of 15 to 400 characters (never shortened with "...", never two spans joined). For `not_stated`: `` | leave out |
| `evidence_page` | for `shown` and `not_shown`: the number of the page the evidence stands on; else `` | leave out |
| `stands` | leave out | `yes` or `no` |
| `for_words`, `for_page` | leave out | as above |
| `scope` | leave out | as above |
| `reason` | always: one sentence of at most 40 words naming the words that decide it, or what the pages lack | the same |

## Finishing
1. Run `python3 -I given/check_fieldcheck.py` here until it prints `CHECK PASS`. It checks the shape of every answer and that
   every `evidence` and `for_words` stands, word for word, on the page you name. It does not tell you whether an answer is right.
   A failure is fixed by re-copying from the page, never by changing the checker or anything in `given/`.
2. `REPORT.md`: items answered; counts per kind and answer (`told`; `stands`; `scope`); every `shown` and `not_shown` item in one
   line (item, told, evidence page); every `stands` = `no` item in one line (item, what the page prints instead); pages that were
   hard to read; anything in this contract that was unclear or forced a bad choice. Its last line is exactly
   `fieldcheck: complete` or `fieldcheck: incomplete <reason>`.
3. `ROUNDS.md`: an entry of at most 30 lines (what this round set out to do, what was done, what failed and why, what a next
   round must check first). If it already has an entry you were restarted: keep your files and continue from the first item
   without an answer.
Do not create a file named `DONE`; the supervisor does. A helper script of your own may live in `tools/`.
Time limit: two hours.
