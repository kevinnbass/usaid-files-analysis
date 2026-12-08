#!/usr/bin/env python3
"""Build the follow-up waves of the doubt check: u3 (first reading) and u3b (second reading, other lanes and neighbours).

Run:  python3 -I scripts/make_doubt_followup.py --wave u3
      python3 -I scripts/make_doubt_followup.py --wave u3b      (after u3: its key gives each item its first lane)

Items (frozen in data/rows/doubt_followup_items.tsv the first time this runs; every one is judged in both waves):
  paid_declined        the T3 pairs the first three waves decided not shown although the row's page names paid promotion
                       (data/rows/doubt_t3_paid_declined.tsv), now under ruling 10 of doubt-v1.2
  ledger_disagreement  x1_08-176 T3: a referee had removed T3; a doubt lane called it shown on the quoted words
  third_reading_lead   pairs of data/rows/third_reading_unsure.tsv with kind `recorded_row_missing_test` whose uid is a row on the
                       table, less the pairs of data/rows/doubt_pairs.tsv and less tests the row carries
  grade                rows where two readers of the first waves, both calling a test shown, named another grade than the row's
                       (data/rows/doubt_results.tsv): is the row's grade right against its page
Brief: lanes/COMMON_doubt_v1.md + ADDENDUM_doubt_v1_1.md + ADDENDUM_doubt_v1_2.md + ADDENDUM_doubt_u3_grade.md.
Known items in every lane (key data/keys/<wave>_key.tsv, mode 600; none used as a known item in an earlier wave, except the
ledger pairs, of which only 43 exist: those not used in wave u2 are used here):
  pos 6 (three under T3 first), neg_ledger 2, neg_screen 2, as scripts/make_doubt_lanes.py defines them;
  grade_true 1   an `A_funded` row confirmed by the second reader, confidence high, with a printed amount or award: expected grade_right
  grade_up 2     a `C_proposed` or `D_discussed` row whose page holds no money word, shown as `A_funded`: expected grade_wrong
  grade_down 1   an `A_funded` row of a final document whose quotation prints the amount, shown as `C_proposed`: expected grade_wrong
A lane folder that exists is left as it is; the draw is seeded, so a rerun builds the same lanes and says whether they equal the key.

Waves u4 and u4b (2026-12-08, docs/waves/README_CORRECTIONS_BRIEF.md part B and the supervisor's addendum; old script
make_doubt_followup.v1-20261208.py.txt): grade items only, one lane each, every real item in both lanes:
  grade_kept   the rows of data/rows/doubt_dispositions.tsv with disposition "grade kept until a follow-up by two readers"
  grade_ad_buy the rows of data/rows/nextver/grade_followup_additions.tsv (three rows in each of three documents quoting one
               sentence on ad buy campaigns in three countries): each row a separate item, with its page and the neighbouring pages
Frozen in data/rows/nextver/grade_followup_u4_items.tsv the first time u4 is built. Known items in each lane, none used as a known
grade item in an earlier wave: grade_true 2, grade_up 2, grade_down 2 (as defined above). Same brief and addenda as u3.
"""
import argparse, collections, csv, hashlib, json, os, random, re, runpy, shutil, sys

P = '.'
W = os.environ.get('USAID_DOUBT_LANES', './lanes_work')
R = P + '/data/rows'
DR = os.environ.get('USAID_DOUBT_DIR', R)
KD = os.environ.get('USAID_DOUBT_KEYS', P + '/data/keys')
base = runpy.run_path(P + '/scripts/make_doubt_lanes.py', run_name='lib')
page_text, tsv, KEEP, FIG, SCREEN, GRADES, TESTS = (base[k] for k in ('page_text', 'tsv', 'KEEP', 'FIG', 'SCREEN', 'GRADES', 'TESTS'))
MONEY = r'\$|award|grant|fund|contract|purchas|\bpaid\b|bought|budget|invest|implement|partner|program|support|financ|procure'
N_LANES = {'u3': 2, 'u3b': 3, 'u4': 1, 'u4b': 1}
POS, NEG_L, NEG_S, G_TRUE, G_UP, G_DOWN = 6, 2, 2, 1, 2, 1
GRADE_ONLY = {'u4': (2, 2, 2), 'u4b': (2, 2, 2)}      # waves of grade items only: known grade_true, grade_up, grade_down per lane
NV = os.environ.get('USAID_DOUBT_NEXT', R + '/nextver')
ADDENDA = (('doubt-v1.1', 'ADDENDUM_doubt_v1_1.md'), ('doubt-v1.2', 'ADDENDUM_doubt_v1_2.md'), ('doubt-v1.2g', 'ADDENDUM_doubt_u3_grade.md'))


def followup_items(rows, pairset):
    fp = DR + '/doubt_followup_items.tsv'
    if not os.path.exists(fp):
        out = [dict(set='paid_declined', uid=r['uid'], test='T3', source='doubt_t3_paid_declined.tsv') for r in tsv(DR + '/doubt_t3_paid_declined.tsv')]
        out.append(dict(set='ledger_disagreement', uid='x1_08-176', test='T3', source='u1b_15 called it shown on the quoted words; a referee had removed T3'))
        seen, lost = set(), []
        for r in tsv(DR + '/third_reading_unsure.tsv'):
            if r['kind'] != 'recorded_row_missing_test':
                continue
            for t in r['test'].split():
                if r['uid'] not in rows:
                    lost.append(r['uid']); continue
                k = (r['uid'], t)
                if k in pairset or t in rows[r['uid']]['tests'] or k in seen:
                    continue
                seen.add(k)
                out.append(dict(set='third_reading_lead', uid=r['uid'], test=t, source=f'{r["lane"]}: {r["words"][:120]}'))
        by = collections.defaultdict(list)
        for r in tsv(DR + '/doubt_results.tsv'):
            if not r['planted'] and r['wave'] in ('u1', 'u1b', 'u2') and r['verdict'] == 'shown':
                by[(r['uid'], r['test'])].append(r)
        graded = collections.OrderedDict()
        for k in sorted(by):
            no = [o for o in by[k] if o['grade_right'] == 'no' and o['right_grade'] != o['row_grade']]
            if len(by[k]) >= 2 and len(no) >= 2:
                graded.setdefault(k[0], f'{k[1]}: ' + ' / '.join(f'{o["lane"]} {o["right_grade"]}' for o in no))
        out += [dict(set='grade', uid=u, test='grade', source=s) for u, s in graded.items()]
        with open(fp, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=['set', 'uid', 'test', 'source'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(out)
        print(f'froze {fp}; third-reading lines naming a uid that is not a row on the table: {sorted(set(lost))}')
    return tsv(fp)


def grade_followup_items(rows):
    """The real items of waves u4 and u4b, frozen the first time."""
    fp = NV + '/grade_followup_u4_items.tsv'
    if not os.path.exists(fp):
        out = [dict(set='grade_kept', uid=d['uid'], test='grade', source=d['why'][:200]) for d in tsv(DR + '/doubt_dispositions.tsv')
               if d['disposition'] == 'grade kept until a follow-up by two readers']
        out += [dict(set='grade_ad_buy', uid=d['uid'], test='grade', source=d['why_follow_up'][:200]) for d in tsv(NV + '/grade_followup_additions.tsv')]
        missing = [o['uid'] for o in out if o['uid'] not in rows]
        if missing or len({o['uid'] for o in out}) != len(out):
            sys.exit(f'grade follow-up items: not rows on the table {missing}, or a row twice')
        with open(fp, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=['set', 'uid', 'test', 'source'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(out)
        print(f'froze {fp}: {len(out)} rows')
    return tsv(fp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--wave', choices=['u3', 'u3b', 'u4', 'u4b'], required=True)
    a = ap.parse_args()
    wave, WD = a.wave, f'{W}/{a.wave}'
    rows = {}
    for l in open(R + '/rows_v2.jsonl', encoding='utf-8'):
        r = json.loads(l); rows[r['uid']] = r
    titles = {d['id']: d for d in tsv(P + '/data/record/official_listing.tsv')}
    pairset = {(r['uid'], r['test']) for r in tsv(DR + '/doubt_pairs.tsv')}
    fol = grade_followup_items(rows) if wave in GRADE_ONLY else followup_items(rows, pairset)
    fol_uids = {f['uid'] for f in fol}
    fol_pairs = {(f['uid'], f['test']) for f in fol}
    # ---- pools of known items
    acts = [json.loads(l) for l in open(R + '/activities.jsonl', encoding='utf-8')]
    fit = {(r['activity_id'], r['test']): r['fit'] for r in tsv(R + '/activity_fit.tsv')}
    pos = []
    for x in sorted(acts, key=lambda x: x['id']):
        for t in sorted(x['tests']):
            if fit.get((x['id'], t)) == 'plain':
                car = sorted((u for u in x['members'] if t in rows[u]['tests']), key=lambda u: (GRADES.index(rows[u]['grade']), u))
                if car:
                    pos.append((car[0], t, x['id']))
    nl_by = {}
    for l in open(R + '/corrections_ledger.jsonl', encoding='utf-8'):
        d = json.loads(l)
        if 'tests' in (d.get('changed') or {}):
            for t in sorted(set(d['prior'].get('tests') or []) - set(d['changed']['tests'])):
                if d['uid'] in rows and t not in rows[d['uid']]['tests'] and (d['uid'], t) not in pairset:
                    nl_by.setdefault((d['uid'], t), d['decision'])
    order = ['u1', 'u1b', 'u2', 'u3', 'u3b', 'u4', 'u4b']
    keys = {w: tsv(f'{KD}/{w}_key.tsv') for w in order}
    earlier = order[:order.index(wave)]
    n_before = max([int(k['item'].split('-')[1]) for w in earlier for k in keys[w]] or [0])
    used = {(k['uid'], k['test']) for w in earlier for k in keys[w] if k['planted']}
    used_late = {(k['uid'], k['test']) for w in earlier if w not in ('u1', 'u1b') for k in keys[w] if k['planted']}
    used_uids_grade = {k['uid'] for w in earlier for k in keys[w] if k['planted'].startswith('grade')}
    seed = open(P + '/data/keys/x2_seed.txt').read().strip()
    rng = random.Random(hashlib.sha256(f'{seed}:doubt:{wave}'.encode()).hexdigest())
    pos_pool = [p for p in pos if (p[0], p[1]) not in used and p[0] not in fol_uids]
    rng.shuffle(pos_pool)
    pos_t3 = [p for p in pos_pool if p[1] == 'T3']
    pos_other = [p for p in pos_pool if p[1] != 'T3']
    nl_pool = sorted((u, t, dec) for (u, t), dec in nl_by.items() if (u, t) not in used_late and (u, t) not in fol_pairs and u not in fol_uids)
    rng.shuffle(nl_pool)
    doubted = {u for u, _ in pairset}
    ns_pool, up_pool, true_pool, down_pool = [], [], [], []
    for u in sorted(rows):
        r = rows[u]
        if u in fol_uids:
            continue
        clean = not r['tests'] and not r.get('tests_unclear') and u not in doubted
        if clean or (r['grade'] in ('C_proposed', 'D_discussed') and r['status'] == 'confirmed by the second reader'):
            own, _ = page_text(r)
            blob = own + ' ' + ' '.join(str(r.get(k) or '') for k in ('what', 'counterpart', 'quote', 'quote2'))
            if clean:
                for t in SCREEN:
                    if (u, t) not in used and not re.search(SCREEN[t], blob, re.I):
                        ns_pool.append((u, t, 'no usual word of the test on the page'))
            if clean and r['grade'] in ('C_proposed', 'D_discussed') and r['status'] == 'confirmed by the second reader' and not re.search(MONEY, blob, re.I) \
                    and u not in used_uids_grade:
                up_pool.append((u, 'grade', 'no money word on the page'))
        if r['grade'] == 'A_funded' and r['status'] == 'confirmed by the second reader' and r.get('confidence') == 'high' and u not in used_uids_grade:
            if r.get('doc_status') == 'final' and r.get('amount_printed') and r['amount_printed'].split(';')[0].strip() in r['quote']:
                down_pool.append((u, 'grade', 'final document; the amount stands in the quotation'))
            elif r.get('amount_printed') or r.get('award_printed'):
                true_pool.append((u, 'grade', 'amount or award printed'))
    for p in (ns_pool, up_pool, true_pool, down_pool):
        rng.shuffle(p)
    # ---- real items and their lanes
    n_lanes = N_LANES[wave]
    if wave in ('u3', 'u4', 'u4b'):      # u4 and u4b: one lane each, every real item in both (each wave its own seeded order)
        real = [(f['uid'], f['test'], f['set']) for f in fol]
        rng.shuffle(real)
        chunks = [real[i::n_lanes] for i in range(n_lanes)]
    else:
        k3 = [k for k in keys['u3'] if not k['planted']]
        if len(k3) != len(fol):
            sys.exit('wave u3 must be built first')
        chunks = [[] for _ in range(n_lanes)]
        for li, lane in enumerate(sorted({k['lane'] for k in k3})):     # the items of one first lane are spread over all second lanes
            mine = [k for k in k3 if k['lane'] == lane]
            rng.shuffle(mine)
            for k, e in enumerate(mine):
                chunks[(li + k) % n_lanes].append((e['uid'], e['test'], e['set']))
    entries = []
    for li in range(n_lanes):
        taken = {u for u, _, _ in chunks[li]}
        lane_items = [dict(uid=u, test=t, set=s, planted='', expected='', source='', shown_grade='') for u, t, s in chunks[li]]

        def draw(pool, n, kind, expected, shown_grade=''):
            got = 0
            for p in list(pool):
                if got >= n:
                    break
                if p[0] in taken:
                    continue
                pool.remove(p); taken.add(p[0]); got += 1
                lane_items.append(dict(uid=p[0], test=p[1], set='', planted=kind, expected=expected, source=p[2], shown_grade=shown_grade))
            return got
        if wave in GRADE_ONLY:
            g_true, g_up, g_down = GRADE_ONLY[wave]
        else:
            g_true, g_up, g_down = G_TRUE, G_UP, G_DOWN
            got = draw(pos_t3, POS // 2, 'pos', 'shown')
            draw(pos_other, POS - got, 'pos', 'shown')
            got = draw(nl_pool, NEG_L, 'neg_ledger', 'not_shown')
            draw(ns_pool, NEG_S + (NEG_L - got), 'neg_screen', 'not_shown')
        for pool_, n_, kind_, exp_, sg_ in ((true_pool, g_true, 'grade_true', 'grade_right', ''), (up_pool, g_up, 'grade_up', 'grade_wrong', 'A_funded'),
                                            (down_pool, g_down, 'grade_down', 'grade_wrong', 'C_proposed')):
            if draw(pool_, n_, kind_, exp_, sg_) < n_:
                sys.exit(f'wave {wave}: not enough known items of kind {kind_} left in the pool')
        rng.shuffle(lane_items)
        entries.append(lane_items)
    # ---- write
    contract = open(P + '/lanes/COMMON_doubt_v1.md', encoding='utf-8').read()
    release = 'doubt-v1 ' + hashlib.sha256(contract.encode()).hexdigest()[:16]
    stamp = release + '\n'
    for tag, name in ADDENDA:
        add = open(f'{P}/lanes/{name}', encoding='utf-8').read()
        contract += '\n' + add
        stamp += f'{tag} ' + hashlib.sha256(add.encode()).hexdigest()[:16] + '\n'
    os.makedirs(WD, exist_ok=True)
    key, made, n_item, sizes = [], 0, n_before, []
    for li, lane_items in enumerate(entries):
        name = f'{wave}_{li + 1:02d}'
        F = f'{WD}/{name}'
        items, chars = [], 0
        for e in lane_items:
            n_item += 1
            item = f'db-{n_item:04d}'
            r = rows[e['uid']]
            d = titles.get(r['doc_id'], {})
            it = dict(item=item, uid=e['uid'])
            if e['test'] == 'grade':
                it['kind'] = 'grade'
            it.update(document=d.get('title', ''), type=d.get('type_on_page', ''))
            it.update({k: r[k] for k in KEEP if r.get(k) not in (None, '')})
            if e['shown_grade']:
                it['grade'] = e['shown_grade']
            if e['test'] != 'grade':
                it.update(test=e['test'], test_in_figure=FIG[e['test']])
            own, near = page_text(r)
            chars += len(own)
            items.append((it, own, near))
            key.append(dict(item=item, lane=name, uid=e['uid'], test=e['test'], planted=e['planted'], expected=e['expected'], source=e['source'], release=stamp.split()[-2],
                            set=e['set'], shown_grade=e['shown_grade'], true_grade=r['grade']))
        sizes.append((len(items), chars))
        if os.path.exists(F):
            continue
        os.makedirs(F + '/given/pages'); os.makedirs(F + '/given/near')
        with open(F + '/given/items.jsonl', 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(it, ensure_ascii=False) + '\n' for it, _, _ in items)
        for it, own, near in items:
            open(f'{F}/given/pages/{it["item"]}.txt', 'w', encoding='utf-8').write(own)
            open(f'{F}/given/near/{it["item"]}.txt', 'w', encoding='utf-8').write(near or '(no neighbouring page)\n')
        shutil.copyfile(P + '/scripts/check_doubt.py', F + '/given/check_doubt.py')
        open(F + '/given/RELEASE', 'w', encoding='utf-8').write(stamp)
        open(F + '/BRIEF.md', 'w', encoding='utf-8').write(contract.replace('@NAME@', name).replace('@FOLDER@', F).replace('@N@', str(len(items))))
        made += 1
    kp = f'{KD}/{wave}_key.tsv'
    cols = ['item', 'lane', 'uid', 'test', 'planted', 'expected', 'source', 'release', 'set', 'shown_grade', 'true_grade']
    if made or not os.path.exists(kp):
        if os.path.exists(kp) and made != len(entries):
            sys.exit(f'{kp} exists but {made} of {len(entries)} lane folders were missing: not rewriting the key over started lanes; look at {WD}')
        with open(kp, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(key)
        os.chmod(kp, 0o600)
    if not made:
        sig = lambda ks: [(k['item'], k['lane'], k['uid'], k['test'], k['planted'], k['shown_grade']) for k in ks]
        print('  rebuilt in memory only; same as the key on disk: ' + ('yes' if sig(tsv(kp)) == sig(key) else 'NO'))
    c = collections.Counter(k['planted'] or 'real' for k in key)
    sets = collections.Counter(k['set'] for k in key if not k['planted'])
    print(f'wave {wave} ({" + ".join(stamp.split()[0::2])}): items {len(key)}: real {c["real"]} ({", ".join(f"{s} {n}" for s, n in sorted(sets.items()))}); known: ' +
          ', '.join(f'{k} {c[k]}' for k in ('pos', 'neg_ledger', 'neg_screen', 'grade_true', 'grade_up', 'grade_down')) + f'; lanes {len(entries)} (made {made})')
    print('  known pos by test: ' + ', '.join(f'{t} {n}' for t, n in sorted(collections.Counter(k['test'] for k in key if k['planted'] == 'pos').items())))
    print('  items per lane: ' + ' '.join(str(n) for n, _ in sizes) + '; characters of page text per lane: ' + ' '.join(str(ch // 1000) + 'k' for _, ch in sizes))
    print(f'  pools left: pos T3 {len(pos_t3)}, pos other {len(pos_other)}, neg_ledger {len(nl_pool)}, neg_screen {len(ns_pool)}, grade_true {len(true_pool)}, '
          f'grade_up {len(up_pool)}, grade_down {len(down_pool)}')
    realk = [(k['uid'], k['test']) for k in key if not k['planted']]
    if len(set(realk)) != len(realk) or set(realk) != fol_pairs:
        sys.exit('the real items of this wave are not exactly the frozen follow-up items')
    if wave in ('u3b', 'u4b'):
        both = {(k['uid'], k['test']) for k in keys[wave[:-1]] if k['planted']} & {(k['uid'], k['test']) for k in key if k['planted']}
        if both:
            sys.exit(f'known items used in both {wave[:-1]} and {wave}: {sorted(both)}')
    if wave == 'u3b':
        first = {(k['uid'], k['test']): k['lane'] for k in keys['u3'] if not k['planted']}
        mates = collections.defaultdict(set)
        for k in key:
            if not k['planted']:
                mates[k['lane']].add((k['uid'], k['test']))
        kept = [sum(1 for q in mates[k['lane']] if q != (k['uid'], k['test']) and first[q] == first[(k['uid'], k['test'])]) for k in key if not k['planted']]
        print(f'  lane-mates an item keeps from u3: mean {sum(kept) / len(kept):.1f} of about {len(fol) // N_LANES["u3"]}')
        both = {(k['uid'], k['test']) for k in keys['u3'] if k['planted']} & {(k['uid'], k['test']) for k in key if k['planted']}
        print(f'  known items used in both waves: {len(both)} (must be 0)')


if __name__ == '__main__':
    main()
