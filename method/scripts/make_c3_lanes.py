#!/usr/bin/env python3
"""Build the lanes of wave c3: consolidation of the rows added on 2026-12-07 (contract consolidate-v1 + addendum v1.1 +
lanes/ADDENDUM_consolidate_additions_v1.md).

Run:  python3 -I scripts/make_c3_lanes.py [--max-items 40] [--max-listed 110]

Run it after scripts/apply_decisions.py and scripts/build_activities.py have taken in the doubt corrections and the third-reading
rows (docs/waves/INTEGRATION_BRIEF.md steps 1 and 2). Units: every row of data/rows/rows_v2.jsonl that carries a test and is a
member of no activity of data/rows/activities.jsonl. Units of one document stay in one lane, and so do a third-reading row and the
recorded row its auditors said it joins (`joins_row`) when that row is a unit too. Lanes are filled country by country (the
commonest country of a document's units; rows naming no place by family: messaging and reputation T3/T5, the rest), at most
--max-items units and --max-listed existing activities each (first fit; a country larger than a lane goes in chunks of whole documents). Each lane is given its units as items (`u-NNNN`, no uid), the existing activities that share a document,
a country or a counterpart with them or that a hint names (members shown with quotation and page, at most twelve), and the hints.
Planted items in every lane (key data/keys/c3_items_<lane>.jsonl, mode 600, never in a lane):
  member_unassigned  a member row of a listed activity with three or more members, taken out of the shown list and presented as
                     an item (expected: `existing` that activity)
  lookalike          the only row of an activity that is not listed (alone in the catalogue, in no merge decision), whose country or
                     kind of activity matches a listed activity (expected: `new`, not merged into a listed activity)
Writes ./lanes_work/c3/c3_NN/ (BRIEF.md, given/) and data/rows/c3_units.tsv (uid, lane, item; real units only).
A lane folder that exists is left as it is (its key too); the draw is seeded from data/keys/x2_seed.txt.
"""
import argparse, collections, csv, hashlib, json, os, random, re, shutil

P = '.'
LANES = './lanes_work'
W = LANES + '/c3'
R = P + '/data/rows'
KEYS = P + '/data/keys'
ALIAS = {'kyrgyzstan': 'Kyrgyz Republic', 'myanmar': 'Burma', 'drc': 'Democratic Republic of the Congo', 'bosnia': 'Bosnia and Herzegovina',
         'u.s.': 'United States', 'us': 'United States', 'usa': 'United States', 'united states of america': 'United States'}
NOPLACE = {'', 'global', 'United States', 'worldwide'}
GIVE = ('doc_id', 'page', 'what', 'quote', 'quote2', 'quote2_page', 'usaid_unit', 'counterpart', 'country', 'activity', 'grade', 'tests',
        'amount_printed', 'award_printed', 'period_printed')
MGIVE = ('doc_id', 'page', 'quote', 'quote2', 'what', 'usaid_unit', 'counterpart', 'country', 'period_printed', 'amount_printed', 'award_printed')
SHOW = 12

BRIEF = '''# Consolidating lane {name} (wave c3, contract consolidate-v1 with addenda v1.1 and additions-v1; supervisor: the project session)

Your folder: `{F}/`. You write only inside it and read nothing outside it.

Read, completely and in this order, before anything else: `{F}/given/COMMON_consolidate_v1.md` (your contract),
`{F}/given/ADDENDUM_consolidate_v1_1.md` (two rulings), and `{F}/given/ADDENDUM_consolidate_additions_v1.md` (this round's task
and hand-in, which replace the contract's own). Where they differ, the later file wins.

Your items: {n} rows to place, in `{F}/given/items.jsonl` ({places}). The activities already in the catalogue that they may
belong to: {na} in `{F}/given/activities.jsonl`.

Hand in, in your folder: `assignments.jsonl`, `new_activities.jsonl`, `doubtful_pairs.tsv`, `REPORT.md` (last line
`consolidation: complete` or `consolidation: incomplete <reason>`), `ROUNDS.md`. Before finishing run
`python3 -I given/check_consolidate_additions.py` here until it prints `CHECK PASS`.
'''


def countries(r):
    out = []
    for c in re.split(r'[;]', r.get('country', '') or ''):
        c = c.strip()
        if c:
            c = ALIAS.get(c.lower(), c)
            if c not in NOPLACE and c not in out:
                out.append(c)
    return out


def cp_key(s):
    return re.sub(r'\s+', ' ', (s or '').strip().lower())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--max-items', type=int, default=40)
    ap.add_argument('--max-listed', type=int, default=110)
    a = ap.parse_args()
    listing = {r['id']: r for r in csv.DictReader(open(P + '/data/record/official_listing.tsv', newline='', encoding='utf-8'), delimiter='\t')}
    order = {d: i for i, d in enumerate(listing)}
    rows = collections.OrderedDict()
    for l in open(R + '/rows_v2.jsonl', encoding='utf-8'):
        r = json.loads(l); rows[r['uid']] = r
    acts = [json.loads(l) for l in open(R + '/activities.jsonl', encoding='utf-8')]
    act_of = {u: x for x in acts for u in x['members']}
    units = [r for r in rows.values() if r['tests'] and r['uid'] not in act_of]
    unit_ids = {r['uid'] for r in units}
    print(f'rows with a test {sum(1 for r in rows.values() if r["tests"])}; activities {len(acts)}; units (with a test, in no activity) {len(units)}')
    # keep a document's units together, and a third-reading row with the unit it joins
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for r in units:
        find('D:' + r['doc_id'])
        j = r.get('joins_row') or ''
        if j in unit_ids:
            parent[find('D:' + rows[j]['doc_id'])] = find('D:' + r['doc_id'])
    blocks = collections.defaultdict(list)
    for r in units:
        blocks[find('D:' + r['doc_id'])].append(r)
    keyed = collections.defaultdict(list)
    for b in blocks.values():
        cs = collections.Counter(c for r in b for c in countries(r)[:1])
        key = cs.most_common(1)[0][0] if cs else ('~no place, messaging' if sum(1 for r in b if set(r['tests']) & {'T3', 'T5'}) * 2 >= len(b) else '~no place, other')
        keyed[key].append(sorted(b, key=lambda r: (order.get(r['doc_id'], 1e9), r['page'], r['uid'])))
    # indexes over existing activities
    by_doc, by_country, by_cp = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set)
    for x in acts:
        for u in x['members']:
            m = rows[u]
            by_doc[m['doc_id']].add(x['id'])
            for c in countries(m):
                by_country[c].add(x['id'])
            if cp_key(m['counterpart']):
                by_cp[cp_key(m['counterpart'])].add(x['id'])

    def ctx_of(rs):
        ctx = set()
        for r in rs:
            ctx |= by_doc.get(r['doc_id'], set())
            for c in countries(r):
                ctx |= by_country.get(c, set())
            if cp_key(r['counterpart']):
                ctx |= by_cp.get(cp_key(r['counterpart']), set())
            j = r.get('joins_row') or ''
            if j in act_of:
                ctx.add(act_of[j]['id'])
        return ctx
    # pieces: a country's blocks together when they fit in one lane (else in chunks of whole documents); a no-place document alone
    pieces = []
    for k in sorted(keyed, key=lambda k: (k.startswith('~'), -sum(len(b) for b in keyed[k]), k)):
        bs = sorted(keyed[k], key=lambda b: order.get(b[0]['doc_id'], 1e9))
        kind = k[1:] if k.startswith('~') else 'place'
        if kind == 'place' and sum(len(b) for b in bs) <= a.max_items:
            pieces.append(dict(kind=kind, rows=[r for b in bs for r in b]))
            continue
        cur = None
        for b in bs:
            if kind != 'place' or cur is None or len(cur['rows']) + len(b) > a.max_items:
                cur = dict(kind=kind, rows=[]); pieces.append(cur)
            cur['rows'] += b
    # pack the pieces: first fit, a lane holding at most --max-items units and --max-listed existing activities
    lanes = []
    for pc in pieces:
        pc['ctx'] = ctx_of(pc['rows'])
        for L in lanes:
            if L['kind'] == pc['kind'] and len(L['rows']) + len(pc['rows']) <= a.max_items and len(L['ctx'] | pc['ctx']) <= a.max_listed:
                L['rows'] += pc['rows']; L['ctx'] |= pc['ctx']; break
        else:
            lanes.append(dict(kind=pc['kind'], rows=list(pc['rows']), ctx=set(pc['ctx'])))
    by_id = {x['id']: x for x in acts}
    in_decision = set()
    if os.path.exists(R + '/merge_decisions.tsv'):
        for d in csv.DictReader(open(R + '/merge_decisions.tsv', newline='', encoding='utf-8'), delimiter='\t'):
            in_decision |= {d['id_1'], d['id_2']}
    seed = open(KEYS + '/x2_seed.txt').read().strip()
    os.makedirs(W, exist_ok=True)
    made = kept = 0
    unit_lines, n_item, summary = [], 0, []
    for li, L in enumerate(lanes, 1):
        name = f'c3_{li:02d}'
        F = f'{W}/{name}'
        rng = random.Random(hashlib.sha256(f'{seed}:c3:{name}'.encode()).hexdigest())
        ctx = set(L['ctx'])
        lane_docs = {r['doc_id'] for r in L['rows']}
        lane_countries = {c for r in L['rows'] for c in countries(r)}
        # planted items
        plants, hidden_member, dropped = [], {}, set()
        donors = sorted(i for i in ctx if len(by_id[i]['members']) >= 3)
        if len(donors) < 2:
            donors = sorted({x['id'] for x in acts if len(x['members']) >= 3})
        for x_id in rng.sample(donors, min(2, len(donors))):
            u = rng.choice(by_id[x_id]['members'])
            hidden_member[x_id] = u
            ctx.add(x_id)
            plants.append(dict(uid=u, kind='member_unassigned', true_activity=x_id, expected=f'existing {x_id}'))
        ctx_codes = {rows[u]['activity'] for i in ctx for u in by_id[i]['members']}
        look = []
        joined = {act_of[r['joins_row']]['id'] for r in units if (r.get('joins_row') or '') in act_of}
        for x in acts:
            if len(x['members']) != 1 or x['merge_status'] != 'single row' or x['id'] in in_decision or x['id'] in hidden_member or x['id'] in joined:
                continue
            r = rows[x['members'][0]]
            if r['doc_id'] in lane_docs or r['uid'] in unit_ids:
                continue
            if (set(countries(r)) & lane_countries) or (not countries(r) and r['activity'] in ctx_codes):
                look.append(x['id'])
        look.sort()
        for x_id in rng.sample(look, min(2, len(look))):
            dropped.add(x_id)
            plants.append(dict(uid=by_id[x_id]['members'][0], kind='lookalike', true_activity=x_id, expected='new'))
        ctx -= dropped
        # hints
        hint_of = {}
        for r in L['rows']:
            j = r.get('joins_row') or ''
            if not j:
                continue
            if j in act_of:
                hint_of[r['uid']] = f'the third reader and its two auditors said this passage belongs to the activity of a recorded row that is a member of {act_of[j]["id"]}'
            elif j in unit_ids:
                hint_of[r['uid']] = ('the third reader and its two auditors said this passage belongs to the activity of another row to place: {item}', j)
            elif j in rows:
                jr = rows[j]
                hint_of[r['uid']] = (f'the third reader and its two auditors said this passage belongs to the activity of a recorded row that carries no test '
                                     f'(so it is in no activity): {jr["doc_id"]} p. {jr["page"]}: "{" ".join(jr["quote"].split())}"')
        entries = [dict(uid=r['uid'], kind='', true_activity='', expected='') for r in L['rows']] + plants
        rng.shuffle(entries)
        item_of = {}
        for e in entries:
            n_item += 1
            e['item'] = f'u-{n_item:04d}'
            item_of.setdefault(e['uid'], e['item'])
        items = []
        for e in entries:
            r = rows[e['uid']]
            d = {'item': e['item']}
            d.update({k: r[k] for k in GIVE if r.get(k) not in (None, '')})
            d['doc_title'] = listing.get(r['doc_id'], {}).get('title', '')
            d['doc_type'] = listing.get(r['doc_id'], {}).get('type_on_page', '')
            h = hint_of.get(e['uid']) if not e['kind'] else None
            if isinstance(h, tuple):
                h = h[0].format(item=item_of.get(h[1], '(not in this lane)'))
            if h:
                d['hint'] = h
            items.append(d)
        given_acts = []
        for i in sorted(ctx):
            x = by_id[i]
            ms = [u for u in x['members'] if u != hidden_member.get(i)]
            shown = ms[:SHOW]
            given_acts.append(dict(activity_id=i, label=x['label'], countries=x['countries'], counterparts=x['counterparts'],
                                   members=[dict({k: rows[u][k] for k in MGIVE if rows[u].get(k) not in (None, '')},
                                                 doc_title=listing.get(rows[u]['doc_id'], {}).get('title', '')) for u in shown],
                                   more_members=len(ms) - len(shown)))
        pl = collections.Counter(c for r in L['rows'] for c in countries(r)[:1])
        summary.append(f'{name}: units {len(L["rows"])} + planted {len(plants)} ({L["kind"]}: ' + ', '.join(f'{c} {n}' for c, n in pl.most_common(6))
                       + f'); listed activities {len(given_acts)}; hints {sum(1 for r in L["rows"] if r["uid"] in hint_of)}')
        for e in entries:
            if not e['kind']:
                unit_lines.append([e['uid'], name, e['item']])
        if os.path.exists(F):
            kept += 1
            continue
        os.makedirs(F + '/given')
        for fn in ('COMMON_consolidate_v1.md', 'ADDENDUM_consolidate_v1_1.md', 'ADDENDUM_consolidate_additions_v1.md'):
            shutil.copyfile(f'{P}/lanes/{fn}', f'{F}/given/{fn}')
        shutil.copyfile(P + '/scripts/check_consolidate_additions.py', F + '/given/check_consolidate_additions.py')
        open(F + '/given/RELEASE', 'w').write('consolidate-v1.1 + additions-v1\n')
        with open(F + '/given/items.jsonl', 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(i, ensure_ascii=False) + '\n' for i in items)
        with open(F + '/given/activities.jsonl', 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(x, ensure_ascii=False) + '\n' for x in given_acts)
        open(F + '/BRIEF.md', 'w', encoding='utf-8').write(BRIEF.format(
            name=name, F=F, n=len(items), na=len(given_acts),
            places=(L['kind'] + (': ' + ', '.join(f'{c} {n}' for c, n in pl.most_common(10)) if pl else ''))))
        kp = f'{KEYS}/c3_items_{name}.jsonl'
        with open(kp, 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(dict(item=e['item'], uid=e['uid'], lane=name, kind=e['kind'], true_activity=e['true_activity'],
                                         expected=e['expected']), ensure_ascii=False) + '\n' for e in entries)
        os.chmod(kp, 0o600)
        made += 1
    up = R + '/c3_units.tsv'
    if made or not os.path.exists(up):
        with open(up, 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(['uid', 'lane', 'item']); w.writerows(unit_lines)
    print('\n'.join(summary))
    print(f'c3 lanes {len(lanes)} (made {made}, already there {kept}); units {len(unit_lines)}; planted items {n_item - len(unit_lines)}')


if __name__ == '__main__':
    main()
