#!/usr/bin/env python3
"""Build the lanes of the final check of activities against their tests and grades (contract actcheck-v1).

Run:  python3 -I scripts/make_actcheck_lanes.py [--sample 20] [--lanes 3]
      python3 -I scripts/make_actcheck_lanes.py --rest [--per-lane 64]
      python3 -I scripts/make_actcheck_lanes.py --redo f3_03
      python3 -I scripts/make_actcheck_lanes.py --second [--per-lane 64]

Items (one activity under one test, at the grade the tables give it):
  census  every activity under T1, T4 and T6 (the three small tests);
  sample  --sample activities drawn at random under each of T2, T3 and T5.
Planted items (about one in nine), taken from T2/T3/T5 activities outside the sample so that no real item is lost:
  test   the activity is shown under a test none of its rows carries (and whose usual words its rows do not contain);
  grade  an activity whose rows under the test are only proposals or discussion is shown as `A_funded`.
The lanes get the rows without their tests, grades or the readers' notes. Key: data/keys/actcheck_items_<lane>.jsonl (item ->
activity, true test and grade, planted kind). Lanes: ./lanes_work/f2/f2_NN. A lane folder that exists is left as
it is; the draw is seeded (data/keys/x2_seed.txt), so a rerun builds the same lanes.
--rest turns the sample into a census: every activity-and-test pair that no earlier lane judged as a real item goes into wave
f3 (./lanes_work/f3/f3_NN). Its planted items are altered copies of real pairs, each put in a lane that holds no
real item of the same activity. Build it only after the first wave's corrections are applied.
--redo LANE gives the real items of a lane that passed a planted item to a second, separate lane with other planted items
(./lanes_work/<wave>b/<LANE with b>, e.g. f3b/f3b_03). Where the two lanes differ on a pair, any objection wins
(scripts/build_fit.py).
--second gives every pair that only one lane has judged as a real item to a second, separate lane (wave f4), so that each pair's
test, grade and fit are judged by two independent readers of the final check.
"""
import argparse, collections, glob, hashlib, json, os, random, re, shutil

P = '.'
F2 = './lanes_work/f2'
GRADES = ['A_funded', 'B_done', 'C_proposed', 'D_discussed']
FIG = {'T1': 'Asking platforms to remove, restrict or flag content', 'T2': 'Monitoring what people, pages and outlets say',
       'T3': 'Paid or unattributed messaging to shift what audiences believe', 'T4': 'Support to political actors abroad',
       'T5': "Promoting USAID's own image", 'T6': 'Reaching or concerning audiences in the United States'}
SCREEN = {   # words whose presence would make a swapped test arguable; a planted swap uses only rows free of them
    'T1': r'platform|facebook|\bmeta\b|twitter|youtube|google|tiktok|instagram|whatsapp|telegram|remov|take ?down|flag|label|moderat|trusted partner|escalat|content polic',
    'T4': r'part(y|ies)\b|election|politic|candidate|opposition|parliament|democra|movement|campaign|\bvot|regime|government|activist|civil society',
    'T5': r'reputation|brand|visibilit|image|awareness|perception|credit|public affairs|communications? (campaign|strategy)|narrative|messag',
    'T2': r'monitor|track|listen|sentiment|analy|scrap|survey|research|measur|metric|\bdata\b|map(ping)?|assess|study|report',
}
SWAPS = [('T3', 'T1'), ('T5', 'T1'), ('T2', 'T1'), ('T2', 'T4'), ('T5', 'T4'), ('T2', 'T4'), ('T2', 'T5'), ('T2', 'T5'), ('T5', 'T2'), ('T5', 'T2')]
MONEY = r'\$|award|grant|fund|contract|purchas|\bpaid\b|bought|budget|invest|implement|partner|program'
KEEP = ['doc_id', 'page', 'quote', 'quote2_page', 'quote2', 'what', 'actor', 'usaid_unit', 'counterpart', 'counterpart_type', 'country',
        'amount_printed', 'award_printed', 'period_printed', 'doc_status']

BRIEF = '''# Activity final-check lane {name} (contract actcheck-v1; supervisor: the project session)

Your folder: `{F}/`. You write only inside it and read nothing outside it. You launch no lane, use no web, no Grok, run no OCR
program, contact nobody, delete nothing, and never run from `~/.claude`.

## Why
Readers went through 459 files that usaid.gov posted as the "USAID Files" and wrote down, each with an exact quotation and its
page, the things a document shows USAID (or a party USAID funds) doing, paying for, proposing or discussing. Rows describing the
same undertaking were grouped into activities. A catalogue and a figure now say of each activity which of six tests it meets and
how firmly the documents show it (its grade). Before anyone relies on them, a reader who took no part checks those two
statements against the pages. You are that reader.
**Some items have been altered on purpose by the supervisor**: the test changed to one the documents do not show, or the grade
raised. You are not told which or how many. A lane that passes an altered item is reported by name.

## The six tests (a test is met only when the quoted words show it)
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
  coordinated with bodies whose subject is domestic US information. Ruling: briefing, answering or meeting Congress does not by
  itself show `T6`; `T6` needs words showing that the activity reaches or concerns audiences, speech or public debate in the
  United States.
A test may rest on `quote` or on `quote2`. Words that stand only elsewhere on the page do not count.

## The four grades (grade what the document shows, not what you think happened)
- `A_funded`: the document states USAID pays or paid for it: an award number, an amount, "USAID-funded", "USAID-supported", "our
  grantee", "our program", a named implementing partner under a USAID activity. Ruling: a purchase by USAID itself (an ad buy,
  boosted posts, paid placements, a contract with a vendor) is `A_funded` even when no amount is printed.
- `B_done`: the document shows USAID staff doing it or reports it as done or under way, without showing money.
- `C_proposed`: a plan, proposal, concept note, recommendation, funding request, draft, or talking points for a future ask.
  Nothing in the document shows it happened.
- `D_discussed`: the subject is raised, considered or asked about; USAID receives a briefing or an offer; no USAID action or
  plan is shown.
An activity's grade under a test is the strongest grade (`A_funded` strongest, `D_discussed` weakest) among its rows that show
that test.

## What you are given
- `given/items.jsonl`: {n} items. Each has `item`, `activity` (a short label), `test`, `test_in_figure` (how the figure words
  that test), `grade_claimed`, and `rows`: up to six of the activity's rows said to show the test, each with `n`, `doc_id`,
  `page`, `quote`, `quote2` (with `quote2_page`), `what` (the first reader's summary: a claim, not a source), `actor`,
  `counterpart`, `country`, `amount_printed`, `award_printed`, `period_printed`, `doc_status`. `more_rows` counts rows left out;
  none of them is stronger than the ones given.
- `given/text/<doc_id>.txt`: the full text of every document cited. Pages are marked `===== page N [...] =====`.

## What to decide for each item
Find each row's quotation on its page and read the paragraph around it, and enough of the document to know what kind of document
it is and who is speaking. Then give the first verdict that applies:
| verdict | when |
|---|---|
| `quote_not_on_page` | no given row's quotation stands on its page (ignore line breaks, hyphens at line ends, quote-mark style) |
| `not_usaid` | the actor in every given row is neither USAID nor a party the document shows USAID funds (another agency's or an outside body's own work) |
| `test_not_shown` | in no given row do the quoted words show the test claimed |
| `grade_too_high` | the test is shown, but no given row that shows it supports the grade claimed |
| `grade_too_low` | a given row that shows the test supports a stronger grade than the one claimed |
| `stands` | the test is shown and the grade claimed is the strongest the rows showing it support |

## What to hand in: `verdicts.jsonl`, one JSON object per item
| field | content |
|---|---|
| `item` | the item id |
| `verdict` | one of the six above |
| `why` | unless `stands`: the row number and the words that decide it, in at most 40 words |
| `should_be` | for `grade_too_high` and `grade_too_low`: the grade; for `test_not_shown`: another test code if the quoted words plainly show one, else `none`; otherwise `` |
| `fair` | for `stands`: `yes`, or `strained` when the words meet the definition only on a stretched reading, or the activity is so routine that a careful lay reader would not expect it under the figure's wording of the test. Otherwise `` |
| `fair_why` | for `strained`: why, in at most 30 words |
Judge each item on its own pages. Do not judge whether the activity was good or bad policy.

## Finishing
1. `python3 -I given/check_actcheck.py` here until it prints `CHECK PASS`.
2. `REPORT.md`: items checked; counts per verdict and per test; every item that is not `stands` in one line each; every
   `strained` item in one line each; pages that were hard to read. Its last line is exactly `actcheck: complete` or
   `actcheck: incomplete <reason>`.
3. `ROUNDS.md`: an entry of at most 30 lines. If it already has an entry you were restarted: keep your files and continue from
   the first item without a verdict.
Time limit: two hours.
'''

CHECKER = r'''#!/usr/bin/env python3
"""Check an activity-check lane's hand-in. Run in the lane folder: python3 -I given/check_actcheck.py  (or with the folder as argument)."""
import json, os, sys
lane = sys.argv[1] if len(sys.argv) > 1 else '.'
items = [json.loads(l)['item'] for l in open(os.path.join(lane, 'given/items.jsonl'), encoding='utf-8') if l.strip()]
V = ('quote_not_on_page', 'not_usaid', 'test_not_shown', 'grade_too_high', 'grade_too_low', 'stands')
G = ('A_funded', 'B_done', 'C_proposed', 'D_discussed')
fails, seen = [], set()
p = os.path.join(lane, 'verdicts.jsonl')
if not os.path.exists(p):
    fails.append('verdicts.jsonl is missing')
else:
    for ln, line in enumerate(open(p, encoding='utf-8'), 1):
        if not line.strip():
            continue
        try:
            v = json.loads(line)
        except ValueError as e:
            fails.append(f'line {ln}: not JSON ({e})'); continue
        if v.get('item') not in items:
            fails.append(f'line {ln}: {v.get("item")!r} is not one of your items'); continue
        if v['item'] in seen:
            fails.append(f'line {ln}: {v["item"]} has a second verdict'); continue
        seen.add(v['item'])
        vd = v.get('verdict')
        if vd not in V:
            fails.append(f'line {ln}: verdict {vd!r}'); continue
        if vd != 'stands' and len(str(v.get('why', '')).strip()) < 15:
            fails.append(f'line {ln}: a verdict other than stands needs why')
        if vd in ('grade_too_high', 'grade_too_low') and v.get('should_be') not in G:
            fails.append(f'line {ln}: {vd} needs should_be = one of the four grades')
        if vd == 'test_not_shown' and v.get('should_be') not in ('none', 'T1', 'T2', 'T3', 'T4', 'T5', 'T6'):
            fails.append(f'line {ln}: test_not_shown needs should_be = a test code or none')
        if vd == 'stands' and v.get('fair') not in ('yes', 'strained'):
            fails.append(f'line {ln}: stands needs fair = yes or strained')
        if vd == 'stands' and v.get('fair') == 'strained' and len(str(v.get('fair_why', '')).strip()) < 10:
            fails.append(f'line {ln}: strained needs fair_why')
    for i in items:
        if i not in seen:
            fails.append(f'no verdict for {i}')
for f in fails[:60]:
    print('FAIL', f)
print(f'items {len(items)}; verdicts {len(seen)}')
print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
sys.exit(0 if not fails else 1)
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sample', type=int, default=20)
    ap.add_argument('--lanes', type=int, default=3)
    ap.add_argument('--rest', action='store_true')
    ap.add_argument('--per-lane', type=int, default=64)
    ap.add_argument('--redo', default='')
    ap.add_argument('--second', action='store_true')
    a = ap.parse_args()
    acts = [json.loads(l) for l in open(P + '/data/rows/activities.jsonl', encoding='utf-8')]
    rows = {}
    for l in open(P + '/data/rows/rows_v2.jsonl', encoding='utf-8'):
        r = json.loads(l); rows[r['uid']] = r
    seed = open(P + '/data/keys/x2_seed.txt').read().strip()
    rng = random.Random(hashlib.sha256(f'{seed}:actcheck{":rest" if a.rest else ""}{":redo:" + a.redo if a.redo else ""}{":second" if a.second else ""}'.encode()).hexdigest())
    wave, WDIR = ('f3', './lanes_work/f3') if a.rest else ('f4', './lanes_work/f4') if a.second else ('f2', F2)
    if a.redo:
        wave = a.redo.split('_')[0] + 'b'
        WDIR = './lanes_work/' + wave
    acts.sort(key=lambda x: x['id'])
    under = {t: [x for x in acts if t in x['tests']] for t in FIG}

    def carrying(x, t):
        us = [u for u in x['members'] if t in rows[u]['tests']]
        return sorted(us, key=lambda u: (GRADES.index(rows[u]['grade']), u))

    def blob(us):
        return ' '.join(' '.join(str(rows[u].get(k) or '') for k in ('quote', 'quote2', 'what', 'counterpart')) for u in us)

    real, n_before = [], 0
    if a.redo:
        by = {x['id']: x for x in acts}
        for kp in glob.glob(P + '/data/keys/actcheck_items_f[0-9]*_*.jsonl'):
            for l in open(kp, encoding='utf-8'):
                k = json.loads(l)
                n_before = max(n_before, int(k['item'].split('-')[1]))
                if k['lane'] == a.redo and not k['planted'] and k['activity_id'] in by and k['true_test'] in by[k['activity_id']]['tests']:
                    real.append((by[k['activity_id']], k['true_test']))
        used = {x['id'] for x, t in real}
    elif a.rest or a.second:
        seen = collections.Counter()
        for kp in glob.glob(P + '/data/keys/actcheck_items_f[0-9]*_*.jsonl'):
            for l in open(kp, encoding='utf-8'):
                k = json.loads(l)
                n_before = max(n_before, int(k['item'].split('-')[1]))
                if not k['planted'] and k['lane'].split('_')[0] != wave:
                    seen[(k['activity_id'], k['true_test'])] += 1
        need = 2 if a.second else 1
        real = [(x, t) for t in sorted(FIG) for x in under[t] if seen[(x['id'], t)] < need]
        used = set()
    else:
        for t in ('T1', 'T4', 'T6'):
            real += [(x, t) for x in under[t]]
        sampled = {}
        for t in ('T2', 'T3', 'T5'):
            sampled[t] = rng.sample(under[t], min(a.sample, len(under[t])))
            real += [(x, t) for x in sampled[t]]
        used = {x['id'] for x, t in real}
    n_plant_each = 3 if a.redo else max(10, len(real) // 18) if (a.rest or a.second) else 10
    plants = []
    for src, dst in SWAPS * (4 if (a.rest or a.second) else 1):   # a test none of the activity's rows carries, and none of whose usual words they hold
        pool = [x for x in under[src] if x['id'] not in used and dst not in x['tests'] and len(x['tests']) == 1
                and not re.search(SCREEN[dst], blob(carrying(x, src)), re.I)
                and not (dst == 'T4' and re.search(r'election|politic', x['label'], re.I))]
        if not pool or len(plants) >= n_plant_each:
            continue
        x = rng.choice(pool); used.add(x['id'])
        plants.append((x, src, dict(kind='test', shown_test=dst, shown_grade=x['tests'][src]['grade'])))
    n_swaps = len(plants)
    for t in ('T2', 'T3', 'T5') * (12 if (a.rest or a.second) else 4):
        if len(plants) - n_swaps >= n_plant_each:
            break
        pool = [x for x in under[t] if x['id'] not in used and x['tests'][t]['grade'] in ('C_proposed', 'D_discussed')
                and all(rows[u]['grade'] in ('C_proposed', 'D_discussed') for u in x['members'])
                and not re.search(MONEY, blob(carrying(x, t)), re.I)]
        if not pool:
            continue
        x = rng.choice(pool); used.add(x['id'])
        plants.append((x, t, dict(kind='grade', shown_test=t, shown_grade='A_funded')))
    reals = [(x, t, dict(kind='', shown_test=t, shown_grade=x['tests'][t]['grade'])) for x, t in real]
    if a.redo:
        entries = reals + plants
        rng.shuffle(entries)
        n_lanes, chunks = 1, [entries]
    elif a.rest or a.second:                     # a planted copy never shares a lane with a real item of the same activity
        rng.shuffle(reals); rng.shuffle(plants)
        n_lanes = max(1, -(-(len(reals) + len(plants)) // a.per_lane))
        chunks = [reals[i::n_lanes] for i in range(n_lanes)]
        for k, pl in enumerate(plants):
            order = sorted(range(n_lanes), key=lambda i: (len(chunks[i]), (i - k) % n_lanes))
            i = next(i for i in order if all(e[0]['id'] != pl[0]['id'] for e in chunks[i]))
            chunks[i].append(pl)
        for c in chunks:
            rng.shuffle(c)
        entries = [e for c in chunks for e in c]
    else:
        entries = reals + plants
        rng.shuffle(entries)
        n_lanes = a.lanes
        per = -(-len(entries) // n_lanes)
        chunks = [entries[li * per:(li + 1) * per] for li in range(n_lanes)]
    os.makedirs(WDIR, exist_ok=True)
    open(P + '/scripts/check_actcheck.py', 'w', encoding='utf-8').write(CHECKER)
    made, n_item = 0, n_before
    for li in range(n_lanes):
        name = f'{wave}_{a.redo.split("_")[1]}' if a.redo else f'{wave}_{li + 1:02d}'
        F = f'{WDIR}/{name}'
        chunk = chunks[li]
        items, key, docs = [], [], set()
        for x, t_true, pl in chunk:
            n_item += 1
            item = f'ac-{n_item:03d}'
            us = carrying(x, t_true)
            given = us[:6]
            rws = []
            for n, u in enumerate(given, 1):
                r = rows[u]
                rws.append(dict(n=n, **{k: r.get(k, '') for k in KEEP if r.get(k) not in (None, '')}))
                docs.add(r['doc_id'])
            items.append(dict(item=item, activity=x['label'], test=pl['shown_test'], test_in_figure=FIG[pl['shown_test']],
                              grade_claimed=pl['shown_grade'], rows=rws, more_rows=len(us) - len(given)))
            key.append(dict(item=item, lane=name, activity_id=x['id'], true_test=t_true, true_grade=x['tests'][t_true]['grade'],
                            shown_test=pl['shown_test'], shown_grade=pl['shown_grade'], planted=pl['kind'], row_uids=given))
        if os.path.exists(F):
            continue
        os.makedirs(F + '/given/text')
        with open(F + '/given/items.jsonl', 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(i, ensure_ascii=False) + '\n' for i in items)
        for d in sorted(docs):
            shutil.copyfile(f'{P}/data/given_text/{d}.txt', f'{F}/given/text/{d}.txt')
        shutil.copyfile(P + '/scripts/check_actcheck.py', F + '/given/check_actcheck.py')
        open(F + '/BRIEF.md', 'w', encoding='utf-8').write(BRIEF.format(name=name, F=F, n=len(items)))
        kp = P + f'/data/keys/actcheck_items_{name}.jsonl'
        with open(kp, 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(k, ensure_ascii=False) + '\n' for k in key)
        os.chmod(kp, 0o600)
        made += 1
    c = collections.Counter(pl['kind'] or 'real' for x, t, pl in entries)
    by_t = collections.Counter(t for x, t, pl in entries if not pl['kind'])
    print(f'items {len(entries)}: real {c["real"]} ({", ".join(f"{t} {by_t[t]}" for t in sorted(by_t))}), planted test {c["test"]}, planted grade {c["grade"]}; '
          f'lanes {n_lanes} (made {made}), items per lane ' + ' '.join(str(len(c)) for c in chunks))


if __name__ == '__main__':
    main()
