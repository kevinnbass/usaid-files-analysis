#!/usr/bin/env python3
"""Build the lanes that decide the first reader's undecided tests (contract doubt-v1, lanes/COMMON_doubt_v1.md).

Run:  python3 -I scripts/make_doubt_lanes.py --wave u1     first reading of every pair
      python3 -I scripts/make_doubt_lanes.py --wave u1b    second reading: every pair in another lane, other neighbours, other order
      python3 -I scripts/make_doubt_lanes.py --wave u2     third reading of the pairs the first two split on (data/rows/doubt_splits.tsv,
                                                           written by scripts/score_doubt.py)
      python3 -I scripts/make_doubt_lanes.py --addendum lanes/ADDENDUM_doubt_v1_1.md --wave u1
                                                           append a ruling to the brief of every lane of the wave that has not started

A pair is (row uid, test) where the adjudicated row (data/rows/rows_v2.jsonl) lists the test in `tests_unclear` and does not
carry it. The pairs are frozen in data/rows/doubt_pairs.tsv the first time this runs.
A lane gets about 60 items: the row without its tests, the reader's note, confidence or status; the page text (given/pages) and
the neighbouring pages for context (given/near). About one item in seven is a pair whose answer is known:
  pos         a row that carries the test, in an activity whose only row with that test it is, and that both final readers
              called a plain fit (data/rows/activity_fit.tsv): expected `shown`. In wave u2 also the strongest row of a plain-fit
              pair with several rows.
  neg_ledger  a row from which a referee or a final reader removed that test (data/rows/corrections_ledger.jsonl): expected
              `not_shown`. There are 43 such; u1 and u1b share them out, u2 uses them again (other readers).
  neg_screen  a row with no test and no doubt, under a test none of whose usual words stand on its page: expected `not_shown`.
Key: data/keys/<wave>_key.tsv (every item: real pairs with an empty `planted`). A lane folder that exists is left as it is; the
draw is seeded (data/keys/x2_seed.txt), so a rerun builds the same lanes. Lanes: ./lanes_work/<wave>/<wave>_NN.
"""
import argparse, collections, csv, hashlib, json, os, random, re, shutil, sys

P = '.'
W = os.environ.get('USAID_DOUBT_LANES', './lanes_work')   # the three variables are for a dry run in a scratch folder
R = P + '/data/rows'
DR = os.environ.get('USAID_DOUBT_DIR', R)          # where the doubt_* tables live
KD = os.environ.get('USAID_DOUBT_KEYS', P + '/data/keys')
PER_LANE, POS, NEG_L, NEG_S = 60, 6, 1, 2
TESTS = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6']
GRADES = ['A_funded', 'B_done', 'C_proposed', 'D_discussed']
FIG = {'T1': 'Asking platforms to remove, restrict or flag content', 'T2': 'Monitoring what people, pages and outlets say',
       'T3': 'Paid or unattributed messaging to shift what audiences believe', 'T4': 'Support to political actors abroad',
       'T5': "Promoting USAID's own image", 'T6': 'Reaching or concerning audiences in the United States'}
SCREEN = {   # words whose presence on the page would make the test arguable; a neg_screen item uses only pages free of them
    'T1': r'platform|facebook|\bmeta\b|twitter|youtube|google|tiktok|instagram|whatsapp|telegram|remov|take ?down|flag|label|moderat|trusted partner|escalat|content polic|social media|account',
    'T4': r'part(y|ies)\b|election|politic|candidate|opposition|parliament|democra|movement|campaign|\bvot|regime|government|activist|civil society',
    'T2': r'monitor|track|listen|sentiment|analy|scrap|survey|research|measur|metric|\bdata\b|map(ping)?|assess|study|report',
    'T5': r'reputation|brand|visibilit|image|awareness|perception|credit|public affairs|communications?|narrative|messag|press|media|outreach|story|stories',
}
KEEP = ['doc_status', 'page', 'quote', 'quote2', 'quote2_page', 'what', 'actor', 'usaid_unit', 'counterpart', 'country', 'grade']
MARK = re.compile(r'^===== page (\d+) \[[^\]]*\] =====$', re.M)
_pages = {}


def pages_of(doc):
    """[(page number, text with its markers)] in the order of the document; a page given twice is one entry."""
    if doc not in _pages:
        text = open(f'{P}/data/given_text/{doc}.txt', encoding='utf-8').read()
        out, ms = collections.OrderedDict(), list(MARK.finditer(text))
        for i, m in enumerate(ms):
            out.setdefault(int(m.group(1)), []).append(text[m.start(): ms[i + 1].start() if i + 1 < len(ms) else len(text)].rstrip() + '\n')
        _pages[doc] = [(k, ''.join(v)) for k, v in out.items()]
    return _pages[doc]


def page_text(r):
    """(text the verdict may rest on, neighbours for context)."""
    pg = pages_of(r['doc_id'])
    nums = [k for k, _ in pg]
    body = dict(pg)
    own = [int(r['page'])]
    if r.get('quote2') and r.get('quote2_page') not in (None, '') and int(r['quote2_page']) != int(r['page']) and int(r['quote2_page']) in body:
        own.append(int(r['quote2_page']))
    if own[0] not in body:
        sys.exit(f'{r["uid"]}: page {own[0]} of {r["doc_id"]} has no text')
    i = nums.index(own[0])
    near = [nums[j] for j in (i - 1, i + 1) if 0 <= j < len(nums) and nums[j] not in own]
    return '\n'.join(body[k] for k in own), '\n'.join(body[k] for k in near)


def tsv(path):
    return list(csv.DictReader(open(path, newline='', encoding='utf-8'), delimiter='\t')) if os.path.exists(path) else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--wave', choices=['u1', 'u1b', 'u2'], default='u1')
    ap.add_argument('--addendum', default='')
    a = ap.parse_args()
    wave, WD = a.wave, f'{W}/{a.wave}'
    if a.addendum:
        add = open(a.addendum if os.path.isabs(a.addendum) else f'{P}/{a.addendum}', encoding='utf-8').read()
        tag = 'doubt-v1.1 ' + hashlib.sha256(add.encode()).hexdigest()[:16]
        done = []
        for name in sorted(os.listdir(WD)):
            F = f'{WD}/{name}'
            if not os.path.isfile(F + '/BRIEF.md') or os.path.exists(F + '/driver.pid') or os.path.exists(F + '/lane.opus.log'):
                continue
            if tag in open(F + '/given/RELEASE', encoding='utf-8').read():
                continue
            with open(F + '/BRIEF.md', 'a', encoding='utf-8') as f:
                f.write('\n' + add)
            with open(F + '/given/RELEASE', 'a', encoding='utf-8') as f:
                f.write(tag + '\n')
            done.append(name)
        print(f'addendum appended to {len(done)} lanes that had not started: {" ".join(done)}')
        return
    rows = {}
    for l in open(R + '/rows_v2.jsonl', encoding='utf-8'):
        r = json.loads(l); rows[r['uid']] = r
    titles = {d['id']: d for d in tsv(P + '/data/record/official_listing.tsv')}
    # the frozen pairs
    pf = DR + '/doubt_pairs.tsv'
    if not os.path.exists(pf):
        ps = [(r['uid'], r['doc_id'], t) for r in rows.values() for t in (r.get('tests_unclear') or []) if t not in r['tests']]
        with open(pf, 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['uid', 'doc_id', 'test']); w.writerows(ps)
    pairs = [(r['uid'], r['test']) for r in tsv(pf)]
    pairset = set(pairs)
    for u, t in pairs:
        if u not in rows or t in rows[u]['tests']:
            sys.exit(f'frozen pair {u} {t} no longer fits the table (row gone or test now carried): build from a table before corrections')
    # pools of pairs whose answer is known
    acts = [json.loads(l) for l in open(R + '/activities.jsonl', encoding='utf-8')]
    fit = {(r['activity_id'], r['test']): r['fit'] for r in tsv(R + '/activity_fit.tsv')}
    pos_single, pos_multi = [], []
    for x in sorted(acts, key=lambda x: x['id']):
        for t in sorted(x['tests']):
            if fit.get((x['id'], t)) != 'plain':
                continue
            car = sorted((u for u in x['members'] if t in rows[u]['tests']), key=lambda u: (GRADES.index(rows[u]['grade']), u))
            if len(car) == 1:
                pos_single.append((car[0], t, x['id']))
            elif car:
                pos_multi.append((car[0], t, x['id']))
    nl_by = {}
    for l in open(R + '/corrections_ledger.jsonl', encoding='utf-8'):
        d = json.loads(l)
        if 'tests' in (d.get('changed') or {}):
            for t in sorted(set(d['prior'].get('tests') or []) - set(d['changed']['tests'])):
                if d['uid'] in rows and t not in rows[d['uid']]['tests'] and (d['uid'], t) not in pairset:
                    nl_by.setdefault((d['uid'], t), d['decision'])
    neg_ledger = sorted((u, t, dec) for (u, t), dec in nl_by.items())
    doubted = {u for u, _ in pairs}
    neg_screen = []
    for u in sorted(rows):
        r = rows[u]
        if r['tests'] or r.get('tests_unclear') or u in doubted:
            continue
        own, _ = page_text(r)
        blob = own + ' ' + ' '.join(str(r.get(k) or '') for k in ('what', 'counterpart'))
        for t in SCREEN:
            if not re.search(SCREEN[t], blob, re.I):
                neg_screen.append((u, t, 'no usual word of the test on the page'))
    seed = open(P + '/data/keys/x2_seed.txt').read().strip()
    rng = random.Random(hashlib.sha256(f'{seed}:doubt:{wave}'.encode()).hexdigest())
    order = ['u1', 'u1b', 'u2']
    prior_keys = {w: tsv(f'{KD}/{w}_key.tsv') for w in order}
    earlier = order[:order.index(wave)]           # only waves before this one shape it, so a rerun builds the same lanes
    n_before = max([int(k['item'].split('-')[1]) for w in earlier for k in prior_keys[w]] or [0])
    used = {(k['uid'], k['test']) for w in earlier for k in prior_keys[w] if k['planted']}
    # ---- real pairs of this wave and their lanes
    if wave == 'u1':
        real = list(pairs); rng.shuffle(real)
        n_lanes = -(-len(real) // (PER_LANE - POS - NEG_L - NEG_S))
        chunks = [real[i::n_lanes] for i in range(n_lanes)]
    elif wave == 'u1b':
        k1 = [k for k in prior_keys['u1'] if not k['planted']]
        if len(k1) != len(pairs):
            sys.exit('wave u1 must be built first (its key gives each pair its first lane)')
        lanes1 = sorted({k['lane'] for k in k1})
        n_lanes = len(lanes1)
        chunks = [[] for _ in range(n_lanes)]
        for li, lane in enumerate(lanes1):       # the k-th pair of a first lane goes to another lane, and its lane-mates are spread over the others
            mine = [k for k in k1 if k['lane'] == lane]
            rng.shuffle(mine)
            for k, e in enumerate(mine):
                chunks[(li + 1 + k % (n_lanes - 1)) % n_lanes].append((e['uid'], e['test']))
    else:
        sp = tsv(DR + '/doubt_splits.tsv')
        if not sp:
            sys.exit('no data/rows/doubt_splits.tsv: run scripts/score_doubt.py after waves u1 and u1b')
        real = [(r['uid'], r['test']) for r in sp]; rng.shuffle(real)
        n_lanes = max(1, -(-len(real) // (PER_LANE - POS - NEG_L - NEG_S)))
        chunks = [real[i::n_lanes] for i in range(n_lanes)]
    # ---- known pairs of this wave
    pos_pool = [p for p in pos_single if (p[0], p[1]) not in used]
    if wave == 'u2':
        pos_pool += [p for p in pos_multi if (p[0], p[1]) not in used]
    rng.shuffle(pos_pool)
    nl = list(neg_ledger); random.Random(hashlib.sha256(f'{seed}:doubt:ledger'.encode()).hexdigest()).shuffle(nl)
    half = len(nl) // 2
    nl_pool = nl[:half] if wave == 'u1' else nl[half:] if wave == 'u1b' else list(nl)
    if wave == 'u2':
        rng.shuffle(nl_pool)
    ns_pool = [p for p in neg_screen if (p[0], p[1]) not in used]
    rng.shuffle(ns_pool)
    entries = []
    for li in range(n_lanes):
        taken = {u for u, _ in chunks[li]}
        lane_items = [(u, t, '', '', '') for u, t in chunks[li]]

        def draw(pool, n, kind, expected):
            got = 0
            for p in list(pool):
                if got >= n:
                    break
                if p[0] in taken:
                    continue
                pool.remove(p); taken.add(p[0]); got += 1
                lane_items.append((p[0], p[1], kind, expected, p[2]))
            return got
        draw(pos_pool, POS, 'pos', 'shown')
        got = draw(nl_pool, NEG_L, 'neg_ledger', 'not_shown')
        draw(ns_pool, NEG_S + (NEG_L - got), 'neg_screen', 'not_shown')
        rng.shuffle(lane_items)
        entries.append(lane_items)
    if wave == 'u1b' and nl_pool:                 # the ledger pairs left over go to the lanes with the fewest items
        for p in list(nl_pool):
            order = sorted(range(n_lanes), key=lambda i: len(entries[i]))
            i = next((i for i in order if all(e[0] != p[0] for e in entries[i])), None)
            if i is not None:
                entries[i].insert(rng.randrange(len(entries[i]) + 1), (p[0], p[1], 'neg_ledger', 'not_shown', p[2])); nl_pool.remove(p)
    # ---- write
    contract = open(P + '/lanes/COMMON_doubt_v1.md', encoding='utf-8').read()
    release = 'doubt-v1 ' + hashlib.sha256(contract.encode()).hexdigest()[:16]
    stamp = release + '\n'
    for tag, name in (('doubt-v1.1', 'ADDENDUM_doubt_v1_1.md'), ('doubt-v1.2', 'ADDENDUM_doubt_v1_2.md')):
        if wave == 'u2' and os.path.exists(f'{P}/lanes/{name}'):                 # a wave built after an addendum starts under it
            add = open(f'{P}/lanes/{name}', encoding='utf-8').read()
            contract += '\n' + add
            stamp += f'{tag} ' + hashlib.sha256(add.encode()).hexdigest()[:16] + '\n'
    os.makedirs(WD, exist_ok=True)
    key, made, n_item, sizes = [], 0, n_before, []
    for li, lane_items in enumerate(entries):
        name = f'{wave}_{li + 1:02d}'
        F = f'{WD}/{name}'
        items, chars = [], 0
        for u, t, kind, expected, source in lane_items:
            n_item += 1
            item = f'db-{n_item:04d}'
            r = rows[u]
            d = titles.get(r['doc_id'], {})
            it = dict(item=item, uid=u, document=d.get('title', ''), type=d.get('type_on_page', ''))
            it.update({k: r[k] for k in KEEP if r.get(k) not in (None, '')})
            it.update(test=t, test_in_figure=FIG[t])
            own, near = page_text(r)
            chars += len(own)
            items.append((it, own, near))
            key.append(dict(item=item, lane=name, uid=u, test=t, planted=kind, expected=expected, source=source, release=release))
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
    if made or not os.path.exists(kp):
        if os.path.exists(kp) and made != len(entries):
            sys.exit(f'{kp} exists but {made} of {len(entries)} lane folders were missing: not rewriting the key over started lanes; look at {WD}')
        with open(kp, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=['item', 'lane', 'uid', 'test', 'planted', 'expected', 'source', 'release'], delimiter='\t', lineterminator='\n')
            w.writeheader(); w.writerows(key)
        os.chmod(kp, 0o600)
    if not made:
        disk = [(k['item'], k['lane'], k['uid'], k['test'], k['planted']) for k in tsv(kp)]
        print('  rebuilt in memory only; same as the key on disk: ' + ('yes' if disk == [(k['item'], k['lane'], k['uid'], k['test'], k['planted']) for k in key] else 'NO'))
    c = collections.Counter(k['planted'] or 'real' for k in key)
    by_t = collections.Counter(k['test'] for k in key if not k['planted'])
    pt = collections.Counter((k['planted'], k['test']) for k in key if k['planted'])
    print(f'wave {wave} ({release}): items {len(key)}: real {c["real"]} ({", ".join(f"{t} {by_t[t]}" for t in TESTS)}); known pos {c["pos"]}, neg_ledger {c["neg_ledger"]}, '
          f'neg_screen {c["neg_screen"]}; lanes {len(entries)} (made {made})')
    print('  known pairs by kind and test: ' + ', '.join(f'{k} {t} {n}' for (k, t), n in sorted(pt.items())))
    print('  items per lane: ' + ' '.join(str(n) for n, _ in sizes) + '; characters of page text per lane: ' + ' '.join(str(ch // 1000) + 'k' for _, ch in sizes))
    print(f'  pools before this wave: pos_single {len(pos_single)}, pos_multi {len(pos_multi)}, neg_ledger {len(neg_ledger)}, neg_screen {len(neg_screen)}')
    both = [k for k in key if not k['planted']]
    if wave == 'u1b':
        first = {(k['uid'], k['test']): k['lane'] for k in prior_keys['u1'] if not k['planted']}
        same = sum(1 for k in both if first[(k['uid'], k['test'])].split('_')[1] == k['lane'].split('_')[1])
        print(f'  pairs in the lane of the same number as in u1: {same} (must be 0)')
    if len({(k['uid'], k['test']) for k in both}) != len(both):
        sys.exit('a real pair appears twice in this wave')


if __name__ == '__main__':
    main()
