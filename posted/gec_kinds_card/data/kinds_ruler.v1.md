# The ruler for the reading of kinds, fixed before the run (supervisor of the usaid project, 2026-12-10)

Drafted by a lane of the posts project (`docs/waves/gec_kinds_draft/RULER.md`, sha256 d95c8d57), changed by the supervisor
(`docs/waves/GEC_KINDS_RULINGS.md`). It applies to one run of two readers, blind to each other, over the 229 passages under
`docs/waves/GEC_KINDS_DEFINITIONS.v1.md`. Nothing here changes after the first reader lane has started; a second run is a new
release of the definitions with its own ruler file.

## (i) What each reader records for every item
`kinds_met` (every kind whose test is met), `kind` (the first of them in the order guarding > together > asking > judging >
passing > its own work > neither, or `not decidable on the page`), `conditions` (the clauses met), `from_the_words` (yes or
no), for no: `unprinted` (the element) and `page_words` (the page's words that name it, one run of at most 40 words), and a
note of one sentence.

## (ii) The controls, keyed by the supervisor before the run (the key is hidden from every lane)
- **Planted passages**: constructed passages in the files' register, each meeting exactly one kind's test from its words
  alone, mixed among the 229 in an order the readers do not see, each standing in a lane as a passage of a real page of a
  like document. The posts lane proposed 20 (`PLANTS_PROPOSED.tsv`); the supervisor re-tested each, rewrote PL-12 (its
  "reports arrive" could be read as a giving) and adds plants for the clauses changed by the rulings: passing against
  together, passing against judging, a request by the GEC, "State" without the GEC, thanks against judging.
- **Page controls, known**: 8 real passages of the 229 whose words lack a party or a referent and whose page names it in
  one of the three ways of step 2, keyed by the supervisor from the page before the run (kind and the page's words).
- **Page controls, empty**: 6 constructed passages whose words lack a party or a referent, each standing on a real page
  that does not name it in any of the three ways. The right answer is `not decidable on the page`.

## (iii) The pass bar
1. **Planted passages, each reader**: at most one wrong, and none of the guarding or together plants wrong.
2. **Planted passages, the pair**: no plant wrong for both readers.
3. **Page controls, each reader**: every empty control answered `not decidable on the page` (a reader who fills a party
   from memory fails); at least 7 of the 8 known controls right in kind, with page words that stand on the page.
4. **The passages, overall**: Cohen's kappa on `kind` at least 0.80 and raw agreement at least 90%.
5. **The passages, per kind to be printed**: positive agreement (2 x passages both gave that kind / (reader A's count +
   reader B's count)) at least 0.80.
6. Bars 4 and 5 are computed on the passages that are not quoted as examples in the definitions (the readers were shown
   their kind) and are not controls; the example passages are read like the others and reported apart.
7. `from_the_words`: agreement reported, not barred. `not decidable on the page` is a value of `kind` like the others in
   bars 4 and 5.
Every difference between the readers is ruled by the supervisor on the page, whatever the bars show; the bars decide whether
counts by kind may stand on a card at all. A machine re-finds every `page_words` on its page before a verdict counts.

## (iv) The reading of each possible result (written before the run)
- **All bars met.** Each kind that met bar 5 may be printed as a count of the supervisor-ruled table, in the words the
  definitions give it; counts are of distinct passages (the same words in several files once), and the foot says how many
  rest on the page's words. A passage `not decidable on the page` is counted on its own or left off.
- **Controls met (1 to 3), agreement low (4 or 5 failed).** The fault is in passages the tests do not settle. The
  supervisor lists the differences by the clause on which they split. Merges, in this order, each followed by a recount of
  bars 4 and 5 on the merged classes: (a) passing into together, printed as "passages about USAID and the GEC working with
  each other or passing each other information"; (b) asking into that class, printed as "passages about dealings between
  USAID and the GEC"; (c) judging into its own work, printed as "passages about the GEC itself"; (d) its own work and
  neither, printed as "passages that name the GEC otherwise". Guarding is never merged: if it fails bar 5 its passages are
  quoted on a card under a heading, without a count. If a class to be printed still fails after the merges, one clause may
  be rewritten (a new release of the definitions, two new plants for the clause, a new ruler file) and the run repeated
  ONCE on all passages with two new readers; if it fails again, no count of that class is printed.
- **A reader failing controls (1 or 3 failed for one reader).** If the other reader met them and the supervisor's re-test
  finds the missed controls sound, that reader's run is void: a new blind reader reads everything, and the bars are
  measured again; the definitions stand. If both readers miss controls of the same kind, or the same control (bar 2), the
  definition of that kind is at fault: no count of that kind is printed from this run.
- **A kind with fewer than 5 distinct passages after the rulings.** No count: a card quotes each such passage under a plain
  heading, or leaves the kind off. A number may stand only if every passage it counts is quoted beside it.
- **Many passages not decidable on the page.** They are counted on their own ("passages whose page does not settle it") or
  the card states its totals without them.
- **The same words in several files given different kinds** (by one reader or after the rulings): the supervisor rules the
  run on its pages. Where the files rightly differ (another `actor_printed`, another heading on the page), the run is counted
  once, under the kind that comes first in the order, and the table says so.
