#!/usr/bin/env python3
"""Build the field-check lanes (contract fieldcheck-v1, lanes/COMMON_fieldcheck_v1.md; brief docs/waves/FIELDCHECK_BRIEF.md).

Run:  python3 -I scripts/make_fieldcheck_lanes.py --wave fw1     first reading of every item
      python3 -I scripts/make_fieldcheck_lanes.py --wave fw1b    second reading: every item in another lane, other neighbours, other order
      python3 -I scripts/make_fieldcheck_lanes.py --wave a1b     third reading of the items the first two readings differ on
                                                                 (data/rows/fieldcheck_splits.tsv, written by scripts/score_fieldcheck.py)
      python3 -I scripts/make_fieldcheck_lanes.py --addendum lanes/ADDENDUM_fieldcheck_v1_1.md --wave fw1
                                                                 append a ruling to the brief of every lane of the wave that has not started
No other arguments (argparse refuses them). Writes only data/rows/fieldcheck_items.jsonl (once), data/keys/fieldcheck_known_pool.jsonl
(once), data/keys/<wave>_key.tsv and lane folders ./lanes_work/<wave>/<wave>_NN that do not exist yet.

Items (frozen in data/rows/fieldcheck_items.jsonl the first time this runs, with the fields of each row as they stood then, so a later
change to rows_v2.jsonl does not change what the three waves read):
  attribution  every row of rows_v2.jsonl that carries T3 (except a row that gained T3 from the doubt waves), and every row of
               third_reading_accepted.jsonl that carries T3. The lane is not given the first reader's `attribution`.
  amount       every row with a test and a non-empty amount_printed in rows_v2.jsonl and in third_reading_accepted.jsonl, and every
               row named in doubt_proposed_corrections.jsonl whose amount_printed is non-empty. The lane is given the amount string.
Known items (about one in seven, both kinds, in every lane; pool frozen in data/keys/fieldcheck_known_pool.jsonl, mode 600):
  att_known    a T3 pair of the doubt waves on which every `shown` reader (two) gave the same attribution
               (doubt_proposed_corrections.jsonl by_test.T3.attribution, cross-checked with doubt_results.tsv): expected that value.
               The shown ones and the not_stated ones are each split between fw1 and fw1b; a1b uses them again (other readers).
  amt_digit, amt_unit, amt_swap
               a real amount item whose string stands on its page (by script) with the string changed: one digit, the unit, or the
               amount of another row of the same document; the changed part stands neither on the row's pages nor on the
               neighbouring pages (by script). Expected `stands` no; the true string is in the key. fw1 and fw1b use different rows.
Key: data/keys/<wave>_key.tsv (every item; real items have an empty `planted`). A lane folder that exists is left as it is; the draw
is seeded (data/keys/x2_seed.txt), so a rerun builds the same lanes and says whether they equal the key on disk.
"""
import argparse, collections, csv, glob, hashlib, json, os, random, re, shutil, sys, unicodedata

P = '.'
W = os.environ.get('USAID_FC_LANES', './lanes_work')   # the three variables are for a dry run in a scratch folder
R = P + '/data/rows'
DR = os.environ.get('USAID_FC_DIR', R)              # where the fieldcheck_* tables live
KD = os.environ.get('USAID_FC_KEYS', P + '/data/keys')
WAVES = ['fw1', 'fw1b', 'a1b']
PER_LANE, ATT_K, AMT_K = 60, 5, 3                   # real items per lane: PER_LANE - ATT_K - AMT_K at most
ITEM_FIELDS = ['page', 'quote', 'quote2', 'quote2_page', 'what', 'grade']
MARK = re.compile(r'^===== page (\d+) \[[^\]]*\] =====$', re.M)
_pages = {}


def flat(t):
    t = unicodedata.normalize('NFC', t).replace(' ', ' ').replace('­', '')
    return re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', t)).strip()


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
    """(the row's page and quote2's page, the neighbouring pages of the row's page)."""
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


def parts(amount):
    return [flat(x) for x in amount.split(';') if flat(x)]


def stands(amount, own):
    """the amount string stands on the row's own pages: every `;` part, white space aside."""
    f = flat(own)
    return bool(parts(amount)) and all(x in f for x in parts(amount))


def tsv(path):
    return list(csv.DictReader(open(path, newline='', encoding='utf-8'), delimiter='\t')) if os.path.exists(path) else []


def rowrec(r, kind, source):
    d = dict(uid=r['uid'], kind=kind, source=source, doc_id=r['doc_id'])
    d.update({k: r[k] for k in ITEM_FIELDS if r.get(k) not in (None, '')})
    return d


def alter_digit(a, rng):
    m = re.search(r'\d', a)
    if not m:
        return []
    ds = [d for d in '123456789' if d != m.group(0)]
    rng.shuffle(ds)
    return [a[:m.start()] + d + a[m.end():] for d in ds]


UNIT_RULES = [(r'\bmillion\b', 'billion'), (r'\bMillion\b', 'Billion'), (r'\bbillion\b', 'million'), (r'(?<=\d)M\b', 'B'),
              (r'(?<=\d) ?K\b', 'M'), (r'(?<=\d)k\b', 'm'), (r'\bthousand\b', 'million'), (r'\bper year\b', 'per month'),
              (r'\bUSD\b', 'EUR'), (r'\$(?=\s?\d)', '€')]


def alter_unit(a):
    for pat, rep in UNIT_RULES:
        if re.search(pat, a):
            return [re.sub(pat, rep, a, count=1)]
    return []


def freeze():
    """Write the frozen item list and the known pool, once."""
    rows = {}
    for l in open(R + '/rows_v2.jsonl', encoding='utf-8'):
        r = json.loads(l); rows[r['uid']] = r
    tra = [json.loads(l) for l in open(R + '/third_reading_accepted.jsonl', encoding='utf-8') if l.strip()]
    dpc = [json.loads(l) for l in open(R + '/doubt_proposed_corrections.jsonl', encoding='utf-8') if l.strip()]
    gained_t3 = {p['uid'] for p in dpc if 'T3' in (p.get('tests_added') or [])}
    items, seen = [], set()
    for src, rr in (('rows_v2', rows.values()), ('third_reading_accepted', tra)):
        for r in rr:
            if 'T3' in (r.get('tests') or []) and r['uid'] not in gained_t3 and ('attribution', r['uid']) not in seen:
                d = rowrec(r, 'attribution', src); d['first_reader'] = r.get('attribution', '')
                items.append(d); seen.add(('attribution', r['uid']))
    allr = dict(rows); allr.update({r['uid']: r for r in tra if r['uid'] not in rows})
    amt = [(r, 'rows_v2') for r in rows.values() if r.get('tests') and r.get('amount_printed')]
    amt += [(r, 'third_reading_accepted') for r in tra if r.get('tests') and r.get('amount_printed')]
    amt += [(allr[p['uid']], 'doubt_proposed_corrections') for p in dpc if p['uid'] in allr and allr[p['uid']].get('amount_printed')]
    for r, src in amt:
        if ('amount', r['uid']) in seen:
            continue
        d = rowrec(r, 'amount', src); d['amount'] = r['amount_printed']
        items.append(d); seen.add(('amount', r['uid']))
    for d in items:
        page_text(d)                                  # every item's page has text
    # known attribution items
    dres = collections.defaultdict(list)
    for x in tsv(R + '/doubt_results.tsv'):
        if not x['planted'] and x['test'] == 'T3' and x['verdict'] == 'shown':
            dres[x['uid']].append(x['attribution'])
    pool = []
    for p in dpc:
        if 'T3' not in (p.get('tests_added') or []):
            continue
        b = p['by_test']['T3']
        votes = b.get('attribution') or []
        if len(votes) < 2 or len(set(votes)) != 1 or sorted(dres.get(p['uid'], [])) != sorted(votes):
            continue
        d = rowrec(allr[p['uid']], 'attribution', 'doubt waves ' + b.get('lanes', ''))
        d.update(planted='att_known', expected=votes[0])
        pool.append(d)
    # known amount items: candidates of each kind for every real amount item whose string stands on its page
    seed = open(P + '/data/keys/x2_seed.txt').read().strip()
    rng = random.Random(hashlib.sha256(f'{seed}:fieldcheck:plants'.encode()).hexdigest())
    by_doc = collections.defaultdict(list)
    for u in sorted(rows):
        if rows[u].get('amount_printed'):
            by_doc[rows[u]['doc_id']].append(u)
    for d in items:
        if d['kind'] != 'amount':
            continue
        own, near = page_text(d)
        if not stands(d['amount'], own):
            continue
        both = flat(own + '\n' + near)

        def valid(new):
            ch = [x for x in parts(new) if x not in parts(d['amount'])]
            return new != d['amount'] and ch and all(x not in both for x in ch)
        cand = {}
        for new in alter_digit(d['amount'], rng):
            if valid(new):
                cand['amt_digit'] = (new, ''); break
        for new in alter_unit(d['amount']):
            if valid(new):
                cand['amt_unit'] = (new, '')
        others = [u for u in by_doc[d['doc_id']] if u != d['uid'] and rows[u]['amount_printed'] != d['amount']]
        rng.shuffle(others)
        for u in others:
            if valid(rows[u]['amount_printed']):
                cand['amt_swap'] = (rows[u]['amount_printed'], u); break
        for k, (new, frm) in sorted(cand.items()):
            x = {kk: vv for kk, vv in d.items() if kk not in ('amount', 'source')}
            x.update(planted=k, expected='no', given_amount=new, true_amount=d['amount'], swapped_from=frm, source='altered copy of a real amount item')
            pool.append(x)
    return items, pool


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--wave', choices=WAVES, default='fw1')
    ap.add_argument('--addendum', default='')
    a = ap.parse_args()
    wave, WD = a.wave, f'{W}/{a.wave}'
    if a.addendum:
        path = a.addendum if os.path.isabs(a.addendum) else f'{P}/{a.addendum}'
        m = re.search(r'ADDENDUM_fieldcheck_v1_(\d+)\.md$', path)
        if not m:
            sys.exit('an addendum file is named lanes/ADDENDUM_fieldcheck_v1_<n>.md')
        add = open(path, encoding='utf-8').read()
        tag = f'fieldcheck-v1.{m.group(1)} ' + hashlib.sha256(add.encode()).hexdigest()[:16]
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
        print(f'addendum {tag} appended to {len(done)} lanes that had not started: {" ".join(done)}')
        return
    fi, fp = DR + '/fieldcheck_items.jsonl', KD + '/fieldcheck_known_pool.jsonl'
    if not os.path.exists(fi):
        if os.path.exists(fp):
            sys.exit(f'{fp} exists without {fi}: look before rebuilding')
        items, pool = freeze()
        with open(fi, 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(d, ensure_ascii=False) + '\n' for d in items)
        with open(fp, 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(d, ensure_ascii=False) + '\n' for d in pool)
        os.chmod(fp, 0o600)
        print(f'froze {len(items)} items in {fi} and {len(pool)} known candidates in {fp}')
    items = [json.loads(l) for l in open(fi, encoding='utf-8') if l.strip()]
    pool = [json.loads(l) for l in open(fp, encoding='utf-8') if l.strip()]
    byid = {(d['kind'], d['uid']): d for d in items}
    titles = {d['id']: d for d in tsv(P + '/data/record/official_listing.tsv')}
    seed = open(P + '/data/keys/x2_seed.txt').read().strip()
    rng = random.Random(hashlib.sha256(f'{seed}:fieldcheck:{wave}'.encode()).hexdigest())
    prior_keys = {w: tsv(f'{KD}/{w}_key.tsv') for w in WAVES}
    earlier = WAVES[:WAVES.index(wave)]
    n_before = max([int(k['item'].split('-')[1]) for w in earlier for k in prior_keys[w]] or [0])
    # ---- real items of this wave and their lanes
    if wave == 'fw1':
        att = [('attribution', d['uid']) for d in items if d['kind'] == 'attribution']
        amt = [('amount', d['uid']) for d in items if d['kind'] == 'amount']
        rng.shuffle(att); rng.shuffle(amt)
        n_lanes = -(-(len(att) + len(amt)) // (PER_LANE - ATT_K - AMT_K))
        chunks = [att[i::n_lanes] + amt[i::n_lanes] for i in range(n_lanes)]
    elif wave == 'fw1b':
        k1 = [k for k in prior_keys['fw1'] if not k['planted']]
        if len(k1) != len(items):
            sys.exit('wave fw1 must be built first (its key gives each item its first lane)')
        lanes1 = sorted({k['lane'] for k in k1})
        n_lanes = len(lanes1)
        chunks = [[] for _ in range(n_lanes)]
        for li, lane in enumerate(lanes1):       # the k-th item of a first lane goes to another lane; its lane-mates are spread over the others
            mine = [k for k in k1 if k['lane'] == lane]
            rng.shuffle(mine)
            for k, e in enumerate(mine):
                chunks[(li + 1 + k % (n_lanes - 1)) % n_lanes].append((e['kind'], e['uid']))
    else:
        sp = tsv(DR + '/fieldcheck_splits.tsv')
        if not sp:
            sys.exit('no data/rows/fieldcheck_splits.tsv (or no item in it): run scripts/score_fieldcheck.py after waves fw1 and fw1b')
        real = [(r['kind'], r['uid']) for r in sp]; rng.shuffle(real)
        n_lanes = max(1, -(-len(real) // (PER_LANE - ATT_K - AMT_K)))
        chunks = [real[i::n_lanes] for i in range(n_lanes)]
    for ch in chunks:
        for x in ch:
            if x not in byid:
                sys.exit(f'{x} is not a frozen item')
    # ---- known items of this wave
    ak = [d for d in pool if d['planted'] == 'att_known']
    random.Random(hashlib.sha256(f'{seed}:fieldcheck:attknown'.encode()).hexdigest()).shuffle(ak)
    shown_all = [d for d in ak if d['expected'] == 'shown']
    other_all = [d for d in ak if d['expected'] != 'shown']
    hs, ho = -(-len(shown_all) // 2), -(-len(other_all) // 2)
    if wave == 'fw1':
        shown_pool, other_pool = shown_all[:hs], other_all[:ho]
    elif wave == 'fw1b':
        shown_pool, other_pool = shown_all[hs:], other_all[ho:]
    else:
        shown_pool, other_pool = list(shown_all), list(other_all); rng.shuffle(shown_pool); rng.shuffle(other_pool)
    used_src = {k['uid'] for w in earlier for k in prior_keys[w] if k['planted'].startswith('amt_')}
    plants = [d for d in pool if d['planted'].startswith('amt_')]
    srcs = sorted({d['uid'] for d in plants} - {d['uid'] for d in ak})   # a row that is a known attribution item is never also altered
    rng.shuffle(srcs)
    fresh = [u for u in srcs if u not in used_src]
    if wave == 'a1b':
        fresh += [u for u in srcs if u in used_src]      # the third reading may use an altered row again (other readers)
    by_src = collections.defaultdict(dict)
    for d in plants:
        by_src[d['uid']][d['planted']] = d
    KINDS = ['amt_digit', 'amt_unit', 'amt_swap']
    lane_order = list(range(n_lanes)); rng.shuffle(lane_order)
    n_shown = len(shown_pool) if wave != 'a1b' else n_lanes   # fw1, fw1b: the first lanes in lane_order get one shown each; a1b: every lane while any is left
    entries = [None] * n_lanes
    for pos, li in enumerate(lane_order):
        lane_items = [(k, u, None) for k, u in chunks[li]]
        taken = {u for _, u in chunks[li]}
        n_amt = sum(1 for k, _ in chunks[li] if k == 'amount')
        n_att = len(chunks[li]) - n_amt
        want_att = ATT_K if n_att else 2       # a lane holding items of one kind only still gets known items of both kinds
        want_amt = AMT_K if n_amt else 2
        if wave == 'a1b':                      # the third reading is small: about one known item for six real ones, at least two of each kind
            total = max(4, round(len(chunks[li]) / 6))
            want_amt = max(2, round(total * n_amt / max(1, len(chunks[li]))))
            want_att = max(2, total - want_amt)
        got = 0
        if pos < n_shown:
            for d in list(shown_pool):
                if d['uid'] not in taken:
                    shown_pool.remove(d); taken.add(d['uid']); lane_items.append(('attribution', d['uid'], d)); got += 1
                    break
        for d in list(other_pool):
            if got >= want_att:
                break
            if d['uid'] in taken:
                continue
            other_pool.remove(d); taken.add(d['uid']); lane_items.append(('attribution', d['uid'], d)); got += 1
        if got < want_att:
            print(f'  note: lane {li + 1} got {got} known attribution items of {want_att}')
        g2 = 0
        for j in range(want_amt):
            want = KINDS[(pos * AMT_K + j) % 3]
            pick = None
            for kind_try in [want] + [k for k in KINDS if k != want]:
                for u in fresh:
                    d = by_src[u].get(kind_try)
                    if d and u not in taken and (not d['swapped_from'] or d['swapped_from'] not in taken):
                        pick = d; break
                if pick:
                    break
            if not pick:
                break
            fresh.remove(pick['uid']); taken.add(pick['uid'])
            if pick['swapped_from']:
                taken.add(pick['swapped_from'])
            lane_items.append(('amount', pick['uid'], pick)); g2 += 1
        if g2 < want_amt:
            print(f'  note: lane {li + 1} got {g2} known amount items of {want_amt}')
        rng.shuffle(lane_items)
        entries[li] = lane_items
    # ---- write
    contract = open(P + '/lanes/COMMON_fieldcheck_v1.md', encoding='utf-8').read()
    release = 'fieldcheck-v1 ' + hashlib.sha256(contract.encode()).hexdigest()[:16]
    stamp = release + '\n'
    if wave == 'a1b':                                   # a wave built after an addendum starts under it
        for path in sorted(glob.glob(P + '/lanes/ADDENDUM_fieldcheck_v1_*.md'), key=lambda p: int(re.search(r'_(\d+)\.md$', p).group(1))):
            add = open(path, encoding='utf-8').read()
            contract += '\n' + add
            stamp += f'fieldcheck-v1.{re.search(r"_(\d+)[.]md$", path).group(1)} ' + hashlib.sha256(add.encode()).hexdigest()[:16] + '\n'
    key, n_item, sizes, lanes = [], n_before, [], []
    for li, lane_items in enumerate(entries):
        name = f'{wave}_{li + 1:02d}'
        its, chars, na, nm = [], 0, 0, 0
        for kind, u, known in lane_items:
            n_item += 1
            item = f'fc-{n_item:04d}'
            r = known if known else byid[(kind, u)]
            d = titles.get(r['doc_id'], {})
            it = dict(item=item, kind=kind, document=d.get('title', ''), type=d.get('type_on_page', ''))
            it.update({k: r[k] for k in ITEM_FIELDS if r.get(k) not in (None, '')})
            if kind == 'amount':
                it['amount'] = known['given_amount'] if known else r['amount']
                nm += 1
            else:
                na += 1
            own, near = page_text(r)
            chars += len(own) + len(near)
            its.append((it, own, near))
            key.append(dict(item=item, lane=name, kind=kind, uid=u, planted=known['planted'] if known else '', expected=known['expected'] if known else '',
                            given_amount=it.get('amount', ''), true_amount=(known['true_amount'] if known else r['amount']) if kind == 'amount' else '',
                            swapped_from=known.get('swapped_from', '') if known else '', first_reader=r.get('first_reader', '') if not known else '',
                            doc_id=r['doc_id'], page=str(r['page']), quote2_page=str(r.get('quote2_page') or '') if r.get('quote2') else '',
                            source=known['source'] if known else r['source'], release=release))
        sizes.append((len(its), na, nm, chars))
        lanes.append((name, its, na, nm))
    # ---- checks before anything is written
    c = collections.Counter((k['kind'], k['planted'] or 'real') for k in key)
    ce = collections.Counter(k['expected'] for k in key if k['planted'] == 'att_known')
    print(f'wave {wave} ({release}): items {len(key)}; ' + ', '.join(f'{a} {b} {n}' for (a, b), n in sorted(c.items())) +
          f'; att_known expected: {dict(ce)}; lanes {len(entries)}')
    print('  items per lane (attribution/amount): ' + ' '.join(f'{n}({a}/{m})' for n, a, m, _ in sizes) + '; characters of page text per lane: ' +
          ' '.join(f'{ch // 1000}k' for *_, ch in sizes))
    print(f'  pools: att_known shown {len(shown_all)}, not_stated {len(other_all)}; rows with altered copies {len(srcs)} (rows that are also att_known left out) '
          f'(digit {sum(1 for d in plants if d["planted"] == "amt_digit")}, unit {sum(1 for d in plants if d["planted"] == "amt_unit")}, '
          f'swap {sum(1 for d in plants if d["planted"] == "amt_swap")})')
    real = [k for k in key if not k['planted']]
    if len({(k['kind'], k['uid']) for k in real}) != len(real):
        sys.exit('a real item appears twice in this wave')
    if wave in ('fw1', 'fw1b') and len(real) != len(items):
        sys.exit(f'{len(real)} real items in the wave, {len(items)} frozen')
    for lane in {k['lane'] for k in key}:
        kn = [k['uid'] for k in key if k['lane'] == lane and k['planted']]
        rl = {k['uid'] for k in key if k['lane'] == lane and not k['planted']}
        sw = {k['swapped_from'] for k in key if k['lane'] == lane and k['swapped_from']}
        if len(set(kn)) != len(kn) or set(kn) & rl or sw & (rl | set(kn)):
            sys.exit(f'{lane}: a known item shares its row with another item of the lane')
    hidden = ('first_reader', 'attribution', 'planted', 'expected', 'tests', 'note', 'true_amount')
    for _, its, _, _ in lanes:
        for it, _, _ in its:
            if any(h in it for h in hidden):
                sys.exit(f'{it["item"]} carries a field a lane must not see')
    if wave == 'fw1b':
        first = {(k['kind'], k['uid']): k['lane'] for k in prior_keys['fw1'] if not k['planted']}
        same = sum(1 for k in real if first[(k['kind'], k['uid'])].split('_')[1] == k['lane'].split('_')[1])
        print(f'  items in the lane of the same number as in fw1: {same} (must be 0)')
        mates1 = collections.defaultdict(set)
        for k in prior_keys['fw1']:
            if not k['planted']:
                mates1[k['lane']].add((k['kind'], k['uid']))
        lane2 = {(k['kind'], k['uid']): k['lane'] for k in real}
        kept = []
        for lane, s in mates1.items():
            for x in s:
                kept.append(sum(1 for y in s if y != x and lane2[y] == lane2[x]))
        print(f'  first-reading lane-mates an item keeps in fw1b: max {max(kept)}, mean {sum(kept) / len(kept):.1f} (of about {len(real) // n_lanes})')
        shared = {k['uid'] for k in key if k['planted']} & {k['uid'] for k in prior_keys['fw1'] if k['planted']}
        print(f'  rows used as known items in both fw1 and fw1b: {len(shared)} (must be 0)')
        if same or shared:
            sys.exit('fw1b does not meet its rules: nothing written')
    # ---- write (never over a lane folder or a key that exists)
    kp = f'{KD}/{wave}_key.tsv'
    missing = [name for name, *_ in lanes if not os.path.exists(f'{WD}/{name}')]
    if os.path.exists(kp) and missing:
        sys.exit(f'{kp} exists but lane folders {missing} do not: nothing written; look at {WD}')
    if not os.path.exists(kp) and len(missing) != len(lanes):
        sys.exit(f'no {kp} but some lane folders of {WD} exist: nothing written; look at {WD}')
    os.makedirs(WD, exist_ok=True)
    made = 0
    for name, its, na, nm in lanes:
        F = f'{WD}/{name}'
        if os.path.exists(F):
            continue
        os.makedirs(F + '/given/pages'); os.makedirs(F + '/given/near')
        with open(F + '/given/items.jsonl', 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(it, ensure_ascii=False) + '\n' for it, _, _ in its)
        for it, own, near in its:
            open(f'{F}/given/pages/{it["item"]}.txt', 'w', encoding='utf-8').write(own)
            open(f'{F}/given/near/{it["item"]}.txt', 'w', encoding='utf-8').write(near or '(no neighbouring page)\n')
        shutil.copyfile(P + '/scripts/check_fieldcheck.py', F + '/given/check_fieldcheck.py')
        open(F + '/given/RELEASE', 'w', encoding='utf-8').write(stamp)
        open(F + '/BRIEF.md', 'w', encoding='utf-8').write(contract.replace('@NAME@', name).replace('@FOLDER@', F).replace('@NA@', str(na))
                                                           .replace('@NM@', str(nm)).replace('@N@', str(len(its))))
        made += 1
    cols = ['item', 'lane', 'kind', 'uid', 'planted', 'expected', 'given_amount', 'true_amount', 'swapped_from', 'first_reader', 'doc_id', 'page',
            'quote2_page', 'source', 'release']
    if not os.path.exists(kp):
        with open(kp + '.tmp', 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n')
            w.writeheader(); w.writerows(key)
        os.chmod(kp + '.tmp', 0o600)
        os.replace(kp + '.tmp', kp)
    print(f'  lane folders made: {made} of {len(entries)}')
    if not made:
        disk = [(k['item'], k['lane'], k['kind'], k['uid'], k['planted'], k['given_amount']) for k in tsv(kp)]
        print('  rebuilt in memory only; same as the key on disk: ' + ('yes' if disk == [(k['item'], k['lane'], k['kind'], k['uid'], k['planted'], k['given_amount']) for k in key] else 'NO'))

if __name__ == '__main__':
    main()
