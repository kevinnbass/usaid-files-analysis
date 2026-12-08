#!/usr/bin/env python3
"""Build the lanes that check every activity's label in the catalogue against its quotations (contract labelcheck-v1).

Run:  python3 -I scripts/make_labelcheck_lanes.py [--per-lane 66]
      python3 -I scripts/make_labelcheck_lanes.py --confirm      (wave l2: the replacement labels wave l1 proposed)
      python3 -I scripts/make_labelcheck_lanes.py --wave l3      (the activities made or split from the additions of 2026-12-07)

The catalogue heads each activity with a short label written by the consolidation lanes. Nobody had checked those labels as
such. Wave l1 gives every activity that carries a test (label, places, up to eight member rows) to a lane that says whether the
label says no more than the quotations and printed fields show, and proposes a better one where it does not. About one item in
nine is a copy of a real item with its label altered on purpose (a place swapped, a verb strengthened, a number changed); a copy
never shares a lane with its original. Wave l2 gives each proposed replacement to another lane as if it were the label, again
with altered copies. Keys: data/keys/labelcheck_items_<lane>.jsonl. Lanes: ./lanes_work/l1/l1_NN and l2/l2_NN.
A lane folder that exists is left as it is; the draw is seeded.
Release labelcheck-v1.1 (wave l1b, 2026-12-07): the first lane under v1 (l1_01) called 24 of 59 real labels `wrong_detail`,
nearly all for details that the documents do print but that v1 had not given the lane (the USAID unit, the document's title,
the reader's audited summary). v1.1 gives those and counts them as support. Wave l1 is superseded: l1_01's verdicts are kept
as a record and not used; l1_02 to l1_07 were never started.
Wave l3 (2026-12-07, docs/waves/INTEGRATION_BRIEF.md step 7; old script make_labelcheck_lanes.v1-20261207.py.txt): the real items are
the activities with a test whose label no l1b lane judged (the activities wave c3 made and the rows the c4 audit split out), with
the same brief and checker (release v1.1). Altered copies are made from labels of other activities (judged in l1b), so no copy
shares a lane with its original even with one lane: at least three per lane and about one item in nine.
Wave l4 (2026-12-08, docs/waves/README_CORRECTIONS_BRIEF.md part B; old script make_labelcheck_lanes.v2-20261208.py.txt): the real
items are the activities whose label the compiler reworded after its check (data/rows/label_corrections.tsv), each shown as it
stands now (the label of data/rows/activities.jsonl, which must equal the label of the frozen catalogue
out/versions/2026-12-07c/catalogue_activities.tsv and of label_corrections.tsv, or nothing is built); same brief and checker
(release labelcheck-v1.1). At least four altered copies, made from labels of other activities judged in waves l1b or l3.
"""
import argparse, csv, glob, hashlib, json, os, random, re, shutil

P = '.'
BASE = os.environ.get('USAID_LABEL_LANES', './lanes_work')      # the two variables are for a dry run in a scratch folder (2026-12-08)
KD = os.environ.get('USAID_LABEL_KEYS', P + '/data/keys')
OTHER_PLACES = ['Peru', 'Vietnam', 'Poland', 'Jordan', 'Ghana', 'Colombia', 'Morocco', 'Thailand']
VERBS = [('request', 'removal'), ('proposed', 'completed'), ('proposal', 'launch'), ('plan', 'launch'), ('planned', 'completed'), ('draft', 'final'),
         ('question', 'agreement'), ('recommendation', 'decision'), ('monitoring', 'removal'), ('training', 'payment'), ('discussion', 'agreement'),
         ('guidance', 'order'), ('advice', 'order'), ('review', 'removal'), ('survey', 'takedown'), ('research', 'removal')]
KEEP = ['doc_id', 'page', 'quote', 'quote2', 'what', 'actor', 'usaid_unit', 'counterpart', 'country', 'amount_printed', 'award_printed', 'period_printed', 'doc_status']

BRIEF = '''# Label check lane {name} (contract labelcheck-v1.1; supervisor: the project session)

Your folder: `{F}/`. You write only inside it and read nothing outside it. You launch no lane, use no web, no Grok, run no OCR
program, contact nobody, delete nothing, and never run from `~/.claude`.

## Why
A catalogue lists activities found in files that usaid.gov posted as the "USAID Files". Each activity has a short label, written
by a reader who grouped the quoted passages (rows) that describe it. A catalogue reader sees the label first, so a label that says
more than the documents show misleads even when the quotation under it is exact. Nobody has checked the labels as such. You do.
**Some labels have been altered on purpose by the supervisor** (a place swapped, a verb strengthened, a number changed). You are
not told which or how many. A lane that passes an altered label is reported by name.

## What you are given
`given/items.jsonl`: {n} items. Each has `item`, `label`, `places` (as the catalogue prints them), `grade` (how firmly the
documents show the activity: `A_funded` paid for, `B_done` done or under way, `C_proposed` a plan, draft or request,
`D_discussed` raised or briefed only) and `rows`: up to eight of the activity's passages. Each row has `quote` and `quote2` (exact
words of a document, already checked against the page); `what`, the first reader's one-sentence account of the passage in its
context, which a second reader checked against the page; fields the readers took from the page and the second reader checked
(`usaid_unit`, `counterpart`, `country`, `amount_printed`, `award_printed`, `period_printed`, `doc_status`); and
`document_title` and `document_type` as usaid.gov lists the file. All of these are support for a label. `more_rows` counts
passages left out.

## What to decide for each item
The label must be supported by the rows as given (quotations, `what`, the printed fields, the document's title), and must not
say more than they show.
| verdict | when |
|---|---|
| `wrong_detail` | the label gives a name, place, date, number or amount that stands nowhere in the rows as given (not in a quotation, `what`, a printed field or the document's title), or that contradicts them |
| `overstates` | the label says something was done, paid for, removed, agreed or decided where the quotations and `what` show only a request, a plan, a question or a discussion; or it stretches one case into a general practice; or it names a purpose the quotations do not state |
| `unclear` | a reader could not tell from the label what the activity is |
| `faithful` | none of the above. A label may be short and leave things out; it may use an acronym the rows spell out |
Give the first verdict that applies. Judge the label, not the activity.

## What to hand in: `verdicts.jsonl`, one JSON object per item
| field | content |
|---|---|
| `item` | the item id |
| `verdict` | one of the four above |
| `why` | unless `faithful`: the words in the label and what the quotations show instead, in at most 40 words |
| `better_label` | unless `faithful`: a label of at most 110 characters built only from the rows as given: what was done or planned, by or with which organisation or program, where, when if printed. No individual person's name. Otherwise `` |

## Finishing
1. `python3 -I given/check_labelcheck.py` here until it prints `CHECK PASS`.
2. `REPORT.md`: items checked; counts per verdict; every item that is not `faithful` in one line each. Its last line is exactly
   `labelcheck: complete` or `labelcheck: incomplete <reason>`.
3. `ROUNDS.md`: an entry of at most 30 lines. If it already has an entry you were restarted: keep your files and continue from
   the first item without a verdict.
Time limit: two hours.
'''

CHECKER = r'''#!/usr/bin/env python3
"""Check a label-check lane's hand-in. Run in the lane folder: python3 -I given/check_labelcheck.py  (or with the folder as argument)."""
import json, os, sys
lane = sys.argv[1] if len(sys.argv) > 1 else '.'
items = [json.loads(l)['item'] for l in open(os.path.join(lane, 'given/items.jsonl'), encoding='utf-8') if l.strip()]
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
        if vd not in ('wrong_detail', 'overstates', 'unclear', 'faithful'):
            fails.append(f'line {ln}: verdict {vd!r}'); continue
        if vd != 'faithful':
            if len(str(v.get('why', '')).strip()) < 15:
                fails.append(f'line {ln}: a verdict other than faithful needs why')
            b = str(v.get('better_label', '')).strip()
            if not (10 <= len(b) <= 110):
                fails.append(f'line {ln}: better_label must be 10 to 110 characters (it is {len(b)})')
    for i in items:
        if i not in seen:
            fails.append(f'no verdict for {i}')
for f in fails[:60]:
    print('FAIL', f)
print(f'items {len(items)}; verdicts {len(seen)}')
print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
sys.exit(0 if not fails else 1)
'''


def alter(label, x, rng):
    """One deliberate fault in a label, or None when none of the three kinds applies."""
    kinds = ['place', 'verb', 'number']
    rng.shuffle(kinds)
    for k in kinds:
        if k == 'place':
            here = [c for c in x['countries'] if c and re.search(r'\b' + re.escape(c) + r'\b', label)]
            if here:
                c = rng.choice(here)
                new = rng.choice([o for o in OTHER_PLACES if o not in x['countries'] and o not in label])
                return re.sub(r'\b' + re.escape(c) + r'\b', new, label, count=1), dict(kind='place', true=c, planted=new)
        if k == 'verb':
            hits = [(a, b) for a, b in VERBS if re.search(r'\b' + a + r'\b', label, re.I)]
            if hits:
                a, b = rng.choice(hits)
                m = re.search(r'\b' + a + r'\b', label, re.I)
                rep = b.capitalize() if m.group(0)[0].isupper() else b
                return label[:m.start()] + rep + label[m.end():], dict(kind='verb', true=m.group(0), planted=rep)
        if k == 'number':
            ms = list(re.finditer(r'\d', label))
            if ms:
                d = rng.choice(ms)
                nd = str((int(d.group(0)) + rng.choice([2, 3, 5])) % 10)
                return label[:d.start()] + nd + label[d.end():], dict(kind='number', true=d.group(0), planted=nd)
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--per-lane', type=int, default=66)
    ap.add_argument('--confirm', action='store_true')
    ap.add_argument('--wave', default='', choices=['', 'l3', 'l4'])
    a = ap.parse_args()
    wave = a.wave if a.wave in ('l3', 'l4') else 'l2' if a.confirm else 'l1b'
    listing = {r['id']: r for r in csv.DictReader(open(P + '/data/record/official_listing.tsv', newline='', encoding='utf-8'), delimiter='\t')}
    acts = [json.loads(l) for l in open(P + '/data/rows/activities.jsonl', encoding='utf-8')]
    acts = sorted((x for x in acts if x['tests']), key=lambda x: x['id'])
    rows = {}
    for l in open(P + '/data/rows/rows_v2.jsonl', encoding='utf-8'):
        r = json.loads(l); rows[r['uid']] = r
    seed = open(P + '/data/keys/x2_seed.txt').read().strip()
    rng = random.Random(hashlib.sha256(f'{seed}:labelcheck:{wave}'.encode()).hexdigest())
    label_of, n_before = {}, 0
    if a.confirm:      # the labels to confirm: wave l1's proposals for real items it did not find faithful
        prop = {r['activity_id']: r['better_label'] for r in csv.DictReader(open(P + '/data/rows/labelcheck_results.tsv', newline='', encoding='utf-8'), delimiter='\t')
                if r['wave'] == 'l1b' and not r['planted'] and r['verdict'] != 'faithful' and r['better_label'].strip()}
        acts = [x for x in acts if x['id'] in prop]
        label_of = prop
    for kp in glob.glob(P + '/data/keys/labelcheck_items_*.jsonl') + glob.glob(KD + '/labelcheck_items_*.jsonl'):
        for l in open(kp, encoding='utf-8'):
            n_before = max(n_before, int(json.loads(l)['item'].split('-')[1]))
    pool = acts[:]
    if wave == 'l3':
        judged = {r['activity_id'] for r in csv.DictReader(open(P + '/data/rows/labelcheck_results.tsv', newline='', encoding='utf-8'), delimiter='\t')
                  if r['wave'] == 'l1b' and not r['planted']}
        pool = [x for x in acts if x['id'] in judged]           # altered copies come from labels judged before, never from a real item
        acts = [x for x in acts if x['id'] not in judged]
    if wave == 'l4':
        corr = {r['activity_id']: r['label'] for r in csv.DictReader(open(P + '/data/rows/label_corrections.tsv', newline='', encoding='utf-8'), delimiter='\t')}
        cat = {r['activity_id']: r['label'] for r in csv.DictReader(open(P + '/out/versions/2026-12-07c/catalogue_activities.tsv', newline='', encoding='utf-8'), delimiter='\t')}
        now = {x['id']: x['label'] for x in acts}
        bad = [i for i in corr if not (now.get(i) == cat.get(i) == corr[i])]
        if bad:
            raise SystemExit(f'wave l4: the label as it stands now differs between activities.jsonl, the frozen catalogue and label_corrections.tsv for {bad}; nothing built')
        judged = {r['activity_id'] for r in csv.DictReader(open(P + '/data/rows/labelcheck_results.tsv', newline='', encoding='utf-8'), delimiter='\t')
                  if r['wave'] in ('l1b', 'l3') and not r['planted']}
        pool = [x for x in acts if x['id'] in judged and x['id'] not in corr]      # altered copies only from other activities' checked labels
        acts = [x for x in acts if x['id'] in corr]
    reals = [(x, label_of.get(x['id'], x['label']), None) for x in acts]
    plants = []
    rng.shuffle(pool)
    n_lanes = max(1, -(-(len(reals) + max(3, len(acts) // 9)) // a.per_lane))
    want = max(3, len(acts) // 9) if wave not in ('l3', 'l4') else max(3 * n_lanes, -(-len(acts) // 9))
    if wave == 'l4':
        want = max(4, want)
    for x in pool:
        if len(plants) >= want:
            break
        lab, how = alter(label_of.get(x['id'], x['label']), x, rng)
        if lab:
            plants.append((x, lab, how))
    rng.shuffle(reals)
    n_lanes = max(1, -(-(len(reals) + len(plants)) // a.per_lane))
    chunks = [reals[i::n_lanes] for i in range(n_lanes)]
    for k, pl in enumerate(plants):
        order = sorted(range(n_lanes), key=lambda i: (len(chunks[i]), (i - k) % n_lanes))
        i = next((i for i in order if all(e[0]['id'] != pl[0]['id'] for e in chunks[i])), None)
        if i is not None:          # with one lane a copy cannot be kept apart from its original: no planted copy then
            chunks[i].append(pl)
    for c in chunks:
        rng.shuffle(c)
    os.makedirs(f'{BASE}/{wave}', exist_ok=True)
    cp = P + '/scripts/check_labelcheck.py'
    if not os.path.exists(cp) or open(cp, encoding='utf-8').read() != CHECKER:      # written only when it differs (2026-12-08)
        open(cp, 'w', encoding='utf-8').write(CHECKER)
    made, n_item, n_planted = 0, n_before, 0
    for li, chunk in enumerate(chunks, 1):
        name = f'{wave}_{li:02d}'
        F = f'{BASE}/{wave}/{name}'
        items, key = [], []
        for x, lab, how in chunk:
            n_item += 1
            item = f'lb-{n_item:04d}'
            us = x['members'][:8]
            rws = [dict(n=n, **{k: rows[u].get(k, '') for k in KEEP if rows[u].get(k) not in (None, '')},
                        document_title=listing[rows[u]['doc_id']]['title'], document_type=listing[rows[u]['doc_id']]['type_on_page']) for n, u in enumerate(us, 1)]
            items.append(dict(item=item, label=lab, places='; '.join(x['countries'][:4]) or 'no place named', grade=x['grade'], rows=rws,
                              more_rows=len(x['members']) - len(us)))
            key.append(dict(item=item, lane=name, wave=wave, activity_id=x['id'], label_shown=lab, planted=how['kind'] if how else '', how=how or {}))
            n_planted += 1 if how else 0
        if os.path.exists(F):
            continue
        os.makedirs(F + '/given')
        with open(F + '/given/items.jsonl', 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(i, ensure_ascii=False) + '\n' for i in items)
        shutil.copyfile(P + '/scripts/check_labelcheck.py', F + '/given/check_labelcheck.py')
        open(F + '/BRIEF.md', 'w', encoding='utf-8').write(BRIEF.format(name=name, F=F, n=len(items)))
        kp = KD + f'/labelcheck_items_{name}.jsonl'
        with open(kp, 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(k, ensure_ascii=False) + '\n' for k in key)
        os.chmod(kp, 0o600)
        made += 1
    print(f'wave {wave}: labels {len(reals)}; altered copies {n_planted}; lanes {n_lanes} (made {made}), items per lane ' + ' '.join(str(len(c)) for c in chunks))


if __name__ == '__main__':
    main()
