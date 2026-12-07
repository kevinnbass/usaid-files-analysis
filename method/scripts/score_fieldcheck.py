#!/usr/bin/env python3
"""Score the field-check lanes (waves fw1, fw1b, a1b; contract fieldcheck-v1) against their keys and write the hand-in tables.

Run:  python3 -I scripts/score_fieldcheck.py          (no arguments; any argument is refused)

For each lane with DONE (its check re-run here; every `evidence` and `for_words` found again on its page in data/given_text):
  known items (data/keys/<wave>_key.tsv, `planted` not empty) are scored: att_known right when `told` equals the expected value;
  amt_digit / amt_unit / amt_swap right when `stands` is `no`. Every answer goes to data/rows/fieldcheck_results.tsv.
Real items (data/rows/fieldcheck_items.jsonl, frozen by scripts/make_fieldcheck_lanes.py): the first two readings (fw1, fw1b) decide
when they agree (attribution: `told`; amount: `stands` and `scope`); an item they differ on goes to data/rows/fieldcheck_splits.tsv for
wave a1b, and two of three decide each field; three different answers leave the item undecided, for the supervisor.
Writes data/rows/fieldcheck_results.tsv, fieldcheck_attribution.tsv, fieldcheck_amounts.tsv, fieldcheck_splits.tsv (not rewritten
with other content once wave a1b is built) and data/keys/fieldcheck_score.tsv. Changes no row and no other table.
"""
import collections, csv, json, os, re, subprocess, sys, unicodedata

P = '.'
W = os.environ.get('USAID_FC_LANES', './lanes_work')   # the three variables are for a dry run in a scratch folder
DR = os.environ.get('USAID_FC_DIR', P + '/data/rows')
KD = os.environ.get('USAID_FC_KEYS', P + '/data/keys')
WAVES = ['fw1', 'fw1b', 'a1b']
TOLD = ['shown', 'not_shown', 'not_stated']
SCOPES = ['this_activity', 'part', 'larger', 'not_a_cost', 'unclear']
MARK = re.compile(r'^===== page (\d+) \[[^\]]*\] =====$', re.M)
_doc = {}


def flat(t):
    t = unicodedata.normalize('NFC', t).replace(' ', ' ').replace('­', '')
    return re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', t)).strip()


def doc_pages(doc):
    """{page: text} of a document in data/given_text (a page given twice is joined)."""
    if doc not in _doc:
        text = open(f'{P}/data/given_text/{doc}.txt', encoding='utf-8').read()
        out, ms = collections.OrderedDict(), list(MARK.finditer(text))
        for i, m in enumerate(ms):
            out.setdefault(int(m.group(1)), []).append(text[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(text)])
        _doc[doc] = collections.OrderedDict((k, '\n'.join(v)) for k, v in out.items())
    return _doc[doc]


def found(doc, pg, words):
    body = doc_pages(doc).get(pg)
    if body is None or not words.strip():
        return False
    return flat(words) in flat(body) or re.sub(r'\s+', ' ', words).strip() in re.sub(r'\s+', ' ', body)


def own_near(doc, page, q2page):
    nums = list(doc_pages(doc))
    own = [int(page)] + ([int(q2page)] if q2page not in ('', None) and int(q2page) != int(page) and int(q2page) in nums else [])
    i = nums.index(int(page))
    return own, [nums[j] for j in (i - 1, i + 1) if 0 <= j < len(nums) and nums[j] not in own]


def machine_stands(doc, own, amount):
    """every `;` part of the amount stands on the row's own pages, white space aside (all of it removed from both sides, so a
    line break after a hyphen, as in '1-' / '3%', is white space too)"""
    nows = lambda t: re.sub(r'\s+', '', unicodedata.normalize('NFC', t).replace('\u00a0', ' ').replace('\u00ad', ''))
    f = nows('\n'.join(doc_pages(doc)[p] for p in own))
    ps = [nows(x) for x in amount.split(';') if nows(x)]
    return 'yes' if ps and all(x in f for x in ps) else 'no'


def tsv(path):
    return list(csv.DictReader(open(path, newline='', encoding='utf-8'), delimiter='\t')) if os.path.exists(path) else []


def write_tsv(path, cols, rows):
    with open(path + '.tmp', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(rows)
    os.replace(path + '.tmp', path)


def one(s):
    return re.sub(r'\s+', ' ', str(s or '')).strip()


def main():
    if len(sys.argv) > 1:
        sys.exit('score_fieldcheck.py takes no arguments')
    items = [json.loads(l) for l in open(DR + '/fieldcheck_items.jsonl', encoding='utf-8') if l.strip()]
    out, score, notdone, bad = [], [], [], []
    for wave in WAVES:
        key = tsv(f'{KD}/{wave}_key.tsv')
        for lane in sorted({k['lane'] for k in key}):
            F = f'{W}/{wave}/{lane}'
            if not os.path.exists(F + '/DONE'):
                notdone.append(lane); continue
            c = subprocess.run([sys.executable, '-I', P + '/scripts/check_fieldcheck.py', F], capture_output=True, text=True)
            if c.returncode != 0:
                notdone.append(lane + '(check fails)'); continue
            V = {}
            for l in open(F + '/answers.jsonl', encoding='utf-8'):
                if l.strip():
                    v = json.loads(l); V[v['item']] = v
            rel = ' '.join(x.split()[0] for x in open(F + '/given/RELEASE', encoding='utf-8').read().splitlines() if x.strip())
            s = collections.Counter()
            for k in key:
                if k['lane'] != lane:
                    continue
                v = V[k['item']]
                own, near = own_near(k['doc_id'], k['page'], k['quote2_page'])
                o = dict(wave=wave, lane=lane, item=k['item'], uid=k['uid'], kind=k['kind'], planted=f"{k['planted']}:{k['item']}" if k['planted'] else '',
                         told='', evidence='', evidence_page='', evidence_found='', evidence_in='', stands='', machine_stands='', given_amount='',
                         scope='', for_words='', for_page='', for_found='', reason=one(v.get('reason')), doc_id=k['doc_id'], page=k['page'], release=rel)
                if k['kind'] == 'attribution':
                    o['told'] = v['told']
                    if v['told'] != 'not_stated':
                        pg = int(v['evidence_page'])
                        o.update(evidence=one(v['evidence']), evidence_page=str(pg), evidence_found='yes' if found(k['doc_id'], pg, str(v['evidence'])) else 'no',
                                 evidence_in='own' if pg in own else 'near' if pg in near else 'other')
                        if o['evidence_found'] != 'yes':
                            bad.append(f"{lane} {k['item']} evidence")
                else:
                    o.update(stands=v['stands'], scope=v['scope'], given_amount=k['given_amount'], machine_stands=machine_stands(k['doc_id'], own, k['given_amount']))
                    if str(v.get('for_words') or '').strip():
                        pg = int(v['for_page'])
                        o.update(for_words=one(v['for_words']), for_page=str(pg), for_found='yes' if found(k['doc_id'], pg, str(v['for_words'])) else 'no')
                        if o['for_found'] != 'yes':
                            bad.append(f"{lane} {k['item']} for_words")
                if k['planted']:
                    grp = 'att' if k['kind'] == 'attribution' else 'amt'
                    s[grp] += 1
                    s[k['planted'] + ':' + k['expected']] += 1
                    ans = v['told'] if k['kind'] == 'attribution' else v['stands']
                    if ans == k['expected']:
                        s[grp + '_right'] += 1
                        s[k['planted'] + ':' + k['expected'] + '_right'] += 1
                    else:
                        extra = f" [evidence on {o['evidence_in']} page {o['evidence_page']}: {o['evidence'][:120]}]" if o['evidence'] else ''
                        if k['kind'] == 'amount':
                            extra = f" [given {k['given_amount']!r}, true {k['true_amount']!r}]"
                        print(f"  KNOWN ITEM WRONG {lane} {k['item']} {k['planted']} {k['uid']}: expected {k['expected']}, said {ans}{extra}: {o['reason'][:160]}")
                out.append(o)
            score.append(dict(wave=wave, lane=lane, items=sum(1 for k in key if k['lane'] == lane), att_known=s['att'], att_known_right=s['att_right'],
                              att_shown=s['att_known:shown'], att_shown_right=s['att_known:shown_right'], att_not_stated=s['att_known:not_stated'],
                              att_not_stated_right=s['att_known:not_stated_right'], amt_known=s['amt'], amt_known_right=s['amt_right']))
    cols = ['wave', 'lane', 'item', 'uid', 'kind', 'planted', 'told', 'evidence', 'evidence_page', 'evidence_found', 'evidence_in', 'stands', 'machine_stands',
            'given_amount', 'scope', 'for_words', 'for_page', 'for_found', 'reason', 'doc_id', 'page', 'release']
    write_tsv(DR + '/fieldcheck_results.tsv', cols, out)
    write_tsv(KD + '/fieldcheck_score.tsv', list(score[0]) if score else ['wave'], score)
    print(f'lanes scored {len(score)}; not done {notdone}')
    for wave in WAVES:
        sc = [s for s in score if s['wave'] == wave]
        if sc:
            print(f'  {wave}: {len(sc)} lanes; known right: attribution {sum(s["att_known_right"] for s in sc)} of {sum(s["att_known"] for s in sc)} '
                  f'(shown {sum(s["att_shown_right"] for s in sc)} of {sum(s["att_shown"] for s in sc)}, not_stated {sum(s["att_not_stated_right"] for s in sc)} of '
                  f'{sum(s["att_not_stated"] for s in sc)}); amount {sum(s["amt_known_right"] for s in sc)} of {sum(s["amt_known"] for s in sc)}')
    wrong = [s for s in score if s['att_known'] != s['att_known_right'] or s['amt_known'] != s['amt_known_right']]
    print('  lanes that got a known item wrong: ' + (' '.join(f"{s['lane']}({s['att_known'] - s['att_known_right'] + s['amt_known'] - s['amt_known_right']})" for s in wrong) or 'none'))
    print(f'  evidence or for_words NOT found again on its page in data/given_text: {len(bad)} {bad[:8]}')
    ra = [o for o in out if not o['planted'] and o['kind'] == 'amount']
    agree = sum(1 for o in ra if o['stands'] == o['machine_stands'])
    print(f'  real amount answers whose `stands` equals the script\'s reading of the page: {agree} of {len(ra)}')
    # ---- real items
    J = collections.defaultdict(dict)
    for o in out:
        if not o['planted']:
            J[(o['kind'], o['uid'])][o['wave']] = o
    ans = lambda o: o['told'] if o['kind'] == 'attribution' else (o['stands'], o['scope'])
    splits, att_rows, amt_rows, how_c = [], [], [], collections.Counter()
    for d in items:
        kk = (d['kind'], d['uid'])
        js = J.get(kk, {})
        readers = ' '.join(f"{js[w]['lane']}:{js[w]['item']}:{'/'.join(ans(js[w])) if d['kind'] == 'amount' else ans(js[w])}" for w in WAVES if w in js)
        dec = {}
        if 'fw1' not in js or 'fw1b' not in js:
            how = f"pending: read by {sum(1 for w in ('fw1', 'fw1b') if w in js)} of two lanes"
        elif ans(js['fw1']) == ans(js['fw1b']):
            how = 'both'
            dec = {'told': js['fw1']['told']} if d['kind'] == 'attribution' else {'stands': js['fw1']['stands'], 'scope': js['fw1']['scope']}
        else:
            splits.append(dict(kind=d['kind'], uid=d['uid'], fw1=f"{js['fw1']['lane']}:{'/'.join(ans(js['fw1'])) if d['kind'] == 'amount' else ans(js['fw1'])}",
                               fw1b=f"{js['fw1b']['lane']}:{'/'.join(ans(js['fw1b'])) if d['kind'] == 'amount' else ans(js['fw1b'])}"))
            if 'a1b' not in js:
                how = 'split: awaits the third reading'
            else:
                three = [js[w] for w in WAVES]
                how = 'two of three'
                if d['kind'] == 'attribution':
                    c = collections.Counter(o['told'] for o in three).most_common(1)[0]
                    if c[1] >= 2:
                        dec['told'] = c[0]
                    else:
                        how = 'undecided'
                else:                                 # stands by two of three; scope among the readers who said the amount stands
                    dec['stands'] = collections.Counter(o['stands'] for o in three).most_common(1)[0][0]
                    if dec['stands'] == 'no':
                        dec['scope'] = 'unclear'
                    else:
                        c = collections.Counter(o['scope'] for o in three if o['stands'] == 'yes').most_common(1)[0]
                        if c[1] >= 2:
                            dec['scope'] = c[0]
                        else:
                            how = 'undecided: scope'
        how_c[(d['kind'], how)] += 1
        order = [js[w] for w in WAVES if w in js]
        if d['kind'] == 'attribution':
            ev = next((o for o in order if dec.get('told') in ('shown', 'not_shown') and o['told'] == dec['told'] and o['evidence_found'] == 'yes'), None)
            att_rows.append(dict(uid=d['uid'], first_reader=d.get('first_reader', ''), decided=dec.get('told', ''), how=how,
                                 evidence=ev['evidence'] if ev else '', evidence_page=ev['evidence_page'] if ev else '', readers=readers))
        else:
            fw = next((o for o in order if dec.get('stands') == 'yes' and o['stands'] == 'yes' and o['scope'] == dec.get('scope') and o['for_found'] == 'yes'), None)
            amt_rows.append(dict(uid=d['uid'], amount_printed=d['amount'], stands=dec.get('stands', ''), scope=dec.get('scope', ''),
                                 for_words=fw['for_words'] if fw else '', for_page=fw['for_page'] if fw else '', how=how, readers=readers))
    sp_path = DR + '/fieldcheck_splits.tsv'
    old = tsv(sp_path)
    if os.path.exists(f'{KD}/a1b_key.tsv') and [(r['kind'], r['uid']) for r in old] != [(r['kind'], r['uid']) for r in splits]:
        print(f'  WARNING: the split items differ from {sp_path}, which wave a1b was built from; that file is left as it is')
    else:
        write_tsv(sp_path, ['kind', 'uid', 'fw1', 'fw1b'], splits)
    write_tsv(DR + '/fieldcheck_attribution.tsv', ['uid', 'first_reader', 'decided', 'how', 'evidence', 'evidence_page', 'readers'], att_rows)
    write_tsv(DR + '/fieldcheck_amounts.tsv', ['uid', 'amount_printed', 'stands', 'scope', 'for_words', 'for_page', 'how', 'readers'], amt_rows)
    print(f'real items {len(items)}: ' + ' · '.join(f'{k} {h} {n}' for (k, h), n in sorted(how_c.items())))
    print(f'  items the first two readings differ on: {len(splits)} (attribution {sum(1 for s in splits if s["kind"] == "attribution")}, '
          f'amount {sum(1 for s in splits if s["kind"] == "amount")}) -> {sp_path}')
    # attribution: decided against the first reader
    t = collections.Counter((r['first_reader'], r['decided'] or '(none)') for r in att_rows)
    print('attribution, first reader (rows) by decided (columns): ' + ' | '.join(TOLD + ['(none)']))
    for fr in TOLD:
        print(f'  {fr:<11} ' + ' '.join(f'{t[(fr, d)]:>5}' for d in TOLD + ['(none)']))
    for r in att_rows:
        if r['decided'] == 'not_shown':
            print(f"  NOT_SHOWN {r['uid']} page {r['evidence_page']} ({r['how']}): {r['evidence'][:200]}")
    for r in att_rows:
        if r['decided'] and r['decided'] != r['first_reader'] and r['decided'] != 'not_shown':
            print(f"  AGAINST FIRST READER {r['uid']}: first {r['first_reader']}, decided {r['decided']} ({r['how']}) {('page ' + r['evidence_page'] + ': ' + r['evidence'][:150]) if r['evidence'] else ''}")
    for r in att_rows + amt_rows:
        if r['how'].startswith('undecided'):
            print(f"  UNDECIDED {r['uid']}: {r['readers']}")
    sc = collections.Counter(r['scope'] for r in amt_rows if r['stands'] == 'yes')
    print(f"amounts: stands yes {sum(1 for r in amt_rows if r['stands'] == 'yes')}, no {sum(1 for r in amt_rows if r['stands'] == 'no')}, "
          f"not decided {sum(1 for r in amt_rows if not r['stands'])}; scope (stands yes): " + ', '.join(f'{k} {sc[k]}' for k in SCOPES) +
          f", scope not decided {sum(1 for r in amt_rows if r['stands'] == 'yes' and not r['scope'])}; with for_words {sum(1 for r in amt_rows if r['for_words'])}")
    for r in amt_rows:
        if r['stands'] == 'no':
            print(f"  STANDS NO {r['uid']} {r['amount_printed']!r} ({r['how']}): {r['readers']}")


if __name__ == '__main__':
    main()
