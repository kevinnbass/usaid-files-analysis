#!/usr/bin/env python3
"""Build the lanes of wave c4: the independent audit of wave c3's placing of the added rows (contract mergeaudit-v1 +
lanes/ADDENDUM_mergeaudit_additions_v1.md).

Run:  python3 -I scripts/make_c4_lanes.py [--per-lane 2]

Reads data/rows/c3_assignments.tsv, c3_new_activities.jsonl (scripts/score_c3.py), the activities as they stood before c3
(data/rows/activities.jsonl, built after the corrections and third-reading rows were taken in) and rows_v2.jsonl. For each scored
c3 lanes, taken --per-lane at a time in order (c3_01 and c3_02 -> c4_01, ...), one lane c4_NN is written with
given/activities_to_check.jsonl: every activity those lanes added rows to (all its members, the added ones in `added_members`; an
activity two c3 lanes added to appears once) and every new activity they formed (every member added), and given/rows.jsonl.
Rows moved on purpose: in each lane max(2, 8% of the activities with two or more members) rows of activities outside the lane
(three or more members) are put among the added members of an activity with two or more members whose rows name a different
country (rows naming no place: a different kind of activity, document and counterpart). Where the lane has fewer such activities
than moves, an existing activity sharing a country with the lane's rows (else any with two or more members) is added as a filler
with only the moved row added.
Key: data/keys/c4_plants.jsonl (c4_lane, uid, true_aid, planted_aid; mode 600). A lane folder that exists is left as it is.
"""
import argparse, collections, csv, glob, hashlib, json, os, random, re, shutil

P = '.'
LANES = './lanes_work'
C3 = LANES + '/c3'
C4 = LANES + '/c4'
R = P + '/data/rows'
KEYS = P + '/data/keys'
GIVE = ('uid', 'doc_id', 'page', 'what', 'quote', 'quote2', 'quote2_page', 'usaid_unit', 'counterpart', 'country', 'activity', 'grade', 'tests',
        'amount_printed', 'award_printed', 'period_printed')

BRIEF = '''# Merge-auditing lane {name} (wave c4, contract mergeaudit-v1 with addendum additions-v1; supervisor: the project session)

Your folder: `{F}/`. You write only inside it and read nothing outside it.

Read `{F}/given/COMMON_mergeaudit_v1.md` completely before anything else; it is your contract and binds you, and it tells you
which other file in `given/` to read next (also read `given/ADDENDUM_consolidate_v1_1.md`, two rulings of the consolidator's
contract). Then read `{F}/given/ADDENDUM_mergeaudit_additions_v1.md` completely: it says what is different in this round, and
where it differs from the contract it wins.

Your work: {n} activities in `{F}/given/activities_to_check.jsonl` ({nm} with two or more members; {na} added members in all)
over {nr} rows in `{F}/given/rows.jsonl`.

Hand in, in your folder: `findings.jsonl`, `should_merge.tsv`, `REPORT.md` (last line `mergeaudit: complete` or
`mergeaudit: incomplete <reason>`), `ROUNDS.md`. Before finishing run `python3 -I given/check_mergeaudit_additions.py` here
until it prints `CHECK PASS`.
'''


def countries(r):
    return [c.strip() for c in (r.get('country') or '').split(';') if c.strip()]


def first_country(r):
    c = countries(r)
    return c[0] if c else ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--per-lane', type=int, default=2)
    args = ap.parse_args()
    listing = {r['id']: r for r in csv.DictReader(open(P + '/data/record/official_listing.tsv', newline='', encoding='utf-8'), delimiter='\t')}
    rows = {}
    for l in open(R + '/rows_v2.jsonl', encoding='utf-8'):
        r = json.loads(l); rows[r['uid']] = r
    acts = {x['id']: x for x in (json.loads(l) for l in open(R + '/activities.jsonl', encoding='utf-8'))}
    assign = list(csv.DictReader(open(R + '/c3_assignments.tsv', newline='', encoding='utf-8'), delimiter='\t'))
    news = [json.loads(l) for l in open(R + '/c3_new_activities.jsonl', encoding='utf-8')]
    seed = open(KEYS + '/x2_seed.txt').read().strip()
    c3lanes = sorted({a['lane'] for a in assign} | {n['lane'] for n in news})
    lanes = [c3lanes[i:i + args.per_lane] for i in range(0, len(c3lanes), args.per_lane)]
    made = kept = 0
    keylines, summary = [], []
    for li, l3s in enumerate(lanes, 1):
        name = f'c4_{li:02d}'
        F = f'{C4}/{name}'
        rng = random.Random(hashlib.sha256(f'{seed}:c4:{name}'.encode()).hexdigest())
        todo = collections.OrderedDict()
        for a in assign:
            if a['lane'] in l3s and a['answer'] == 'existing':
                x = acts[a['activity_id']]
                t = todo.setdefault(x['id'], dict(aid=x['id'], label=x['label'], members=list(x['members']), basis=x.get('basis', ''),
                                                  umbrella_of=[], added_members=[]))
                t['members'].append(a['uid']); t['added_members'].append(a['uid'])
        for n in news:
            if n['lane'] in l3s:
                todo[n['id']] = dict(aid=n['id'], label=n['label'], members=list(n['members']), basis=n['basis'], umbrella_of=[],
                                     added_members=list(n['members']))
        multi = [t for t in todo.values() if len(t['members']) >= 2]
        want = max(2, round(len(multi) * 0.08))
        lane_rows = {u for t in todo.values() for u in t['members']}
        lane_countries = {c for u in lane_rows for c in countries(rows[u])}
        donors = sorted(i for i, x in acts.items() if len(x['members']) >= 3 and i not in todo)
        placed, tries, used_src = 0, 0, set()

        def far(t, r):
            trs = [rows[u] for u in t['members']]
            if first_country(r):
                return all(first_country(x) and first_country(x) != first_country(r) for x in trs)
            return all(x['activity'] != r['activity'] and x['doc_id'] != r['doc_id'] and (not r['counterpart'] or x['counterpart'] != r['counterpart']) for x in trs)
        fillers = sorted(i for i, x in acts.items() if len(x['members']) >= 2 and i not in todo and set(c for u in x['members'] for c in countries(rows[u])) & lane_countries)
        fillers = fillers or sorted(i for i, x in acts.items() if len(x['members']) >= 2 and i not in todo)
        while placed < want and tries < want * 60:
            tries += 1
            src = rng.choice(donors)
            if src in used_src:
                continue
            uid = rng.choice(acts[src]['members'])
            targets = [t for t in todo.values() if len(t['members']) >= 2 and not t.get('planted') and far(t, rows[uid])]
            if not targets:
                fl = [i for i in fillers if i not in todo and far(dict(members=acts[i]['members']), rows[uid])]
                if not fl:
                    continue
                i = rng.choice(fl)
                todo[i] = dict(aid=i, label=acts[i]['label'], members=list(acts[i]['members']), basis=acts[i].get('basis', ''), umbrella_of=[],
                               added_members=[], filler=True)
                targets = [todo[i]]
            t = rng.choice(targets)
            t['members'].insert(rng.randrange(0, len(t['members']) + 1), uid)
            t['added_members'].insert(rng.randrange(0, len(t['added_members']) + 1), uid)
            t['planted'] = True
            used_src.add(src)
            placed += 1
            keylines.append(dict(c4_lane=name, uid=uid, true_aid=src, planted_aid=t['aid']))
        acts_given = list(todo.values())
        rng.shuffle(acts_given)
        uids = []
        for t in acts_given:
            for u in t['members']:
                if u not in uids:
                    uids.append(u)
        summary.append(f'{name} ({" ".join(l3s)}): activities {len(acts_given)} (two or more members {sum(1 for t in acts_given if len(t["members"]) >= 2)}); '
                       f'added members {sum(len(t["added_members"]) for t in acts_given)}; rows {len(uids)}; moved on purpose {placed}'
                       + (f' (fillers {sum(1 for t in acts_given if t.get("filler"))})' if any(t.get('filler') for t in acts_given) else ''))
        if os.path.exists(F):
            kept += 1
            keylines = [k for k in keylines if k['c4_lane'] != name]
            continue
        os.makedirs(F + '/given')
        for fn in ('COMMON_consolidate_v1.md', 'ADDENDUM_consolidate_v1_1.md', 'COMMON_mergeaudit_v1.md', 'ADDENDUM_mergeaudit_additions_v1.md'):
            shutil.copyfile(f'{P}/lanes/{fn}', f'{F}/given/{fn}')
        shutil.copyfile(P + '/scripts/check_mergeaudit_additions.py', F + '/given/check_mergeaudit_additions.py')
        open(F + '/given/RELEASE', 'w').write('mergeaudit-v1 + additions-v1\n')
        with open(F + '/given/activities_to_check.jsonl', 'w', encoding='utf-8') as f:
            f.writelines(json.dumps({k: t[k] for k in ('aid', 'label', 'members', 'added_members', 'basis', 'umbrella_of')}, ensure_ascii=False) + '\n'
                         for t in acts_given)
        with open(F + '/given/rows.jsonl', 'w', encoding='utf-8') as f:
            for u in uids:
                r = rows[u]
                d = {k: r[k] for k in GIVE if r.get(k) not in (None, '')}
                d['doc_title'] = listing.get(r['doc_id'], {}).get('title', '')
                d['doc_type'] = listing.get(r['doc_id'], {}).get('type_on_page', '')
                f.write(json.dumps(d, ensure_ascii=False) + '\n')
        open(F + '/BRIEF.md', 'w', encoding='utf-8').write(BRIEF.format(
            name=name, F=F, n=len(acts_given), nm=sum(1 for t in acts_given if len(t['members']) >= 2),
            na=sum(len(t['added_members']) for t in acts_given), nr=len(uids)))
        made += 1
    if keylines:
        kp = KEYS + '/c4_plants.jsonl'
        have = set()
        if os.path.exists(kp):
            have = {(k['c4_lane'], k['uid']) for k in map(json.loads, open(kp, encoding='utf-8'))}
        with open(kp, 'a', encoding='utf-8') as f:
            f.writelines(json.dumps(k, ensure_ascii=False) + '\n' for k in keylines if (k['c4_lane'], k['uid']) not in have)
        os.chmod(kp, 0o600)
    print('\n'.join(summary))
    print(f'c4 lanes made {made}; already there {kept}; rows moved on purpose (new key lines) {len(keylines)}')


if __name__ == '__main__':
    main()
