#!/usr/bin/env python3
"""Second count of the field check, sharing no code with scripts/score_fieldcheck.py (written apart, on purpose).

Run:  python3 -I scripts/recount_fieldcheck.py        (no arguments; any argument is refused). Reads only; writes nothing.

From the hand-in files alone (data/rows/fieldcheck_results.tsv, fieldcheck_attribution.tsv, fieldcheck_amounts.tsv,
fieldcheck_items.jsonl, data/keys/<wave>_key.tsv) it counts again: known items right per wave and kind, the lanes that got one
wrong, every real item's decision, the first-reader-by-decided table and the scope counts, and compares each decision with the
hand-in tables. It finds every evidence and for_words span of the hand-in tables again on its page of data/given_text with its
own page reader, with a control (a changed span must not be found). It greps every lane folder of fw1, fw1b and a1b for key
material, with two controls (the release tag is found in every lane; a planted key word in a scratch copy is found).
"""
import csv, json, os, subprocess, sys, tempfile
from collections import Counter, defaultdict

BASE = '.'
LANES = os.environ.get('USAID_FC_LANES', './lanes_work')
ROWS = os.environ.get('USAID_FC_DIR', BASE + '/data/rows')
KEYS = os.environ.get('USAID_FC_KEYS', BASE + '/data/keys')
KEY_WORDS = ['att_known', 'amt_digit', 'amt_unit', 'amt_swap', 'first_reader', 'true_amount', 'swapped_from', 'fieldcheck_known_pool',
             'fw1_key', 'fw1b_key', 'a1b_key', 'fieldcheck_score']


def read_tsv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def page_words(doc, page):
    """the words of one page of data/given_text/<doc>.txt, every copy of the page (text layer, OCR) one after the other"""
    words, keep = [], False
    with open(f'{BASE}/data/given_text/{doc}.txt', encoding='utf-8') as f:
        for line in f:
            s = line.strip()
            if s.startswith('===== page ') and s.endswith('=====') and '[' in s:
                keep = s.split()[2] == str(page)
                continue
            if keep:
                words.append(line)
    text = ''.join(words).replace(' ', ' ').replace('­', '')
    return text


def same_words(span, text):
    a = ' '.join(span.replace(' ', ' ').replace('­', '').split())
    b = ' '.join(text.split())
    if a in b:
        return True
    lines = text.split('\n')                       # a word broken at a line end with a hyphen
    joined, i = [], 0
    while i < len(lines):
        cur = lines[i].rstrip()
        while cur.endswith('-') and i + 1 < len(lines):
            i += 1
            cur = cur[:-1] + lines[i].strip()
        joined.append(cur)
        i += 1
    return a in ' '.join(' '.join(joined).split()) or a.replace('- ', '') in ' '.join(' '.join(joined).split())


def main():
    if len(sys.argv) > 1:
        sys.exit('recount_fieldcheck.py takes no arguments')
    problems = []
    res = read_tsv(ROWS + '/fieldcheck_results.tsv')
    keys = {}
    for w in ('fw1', 'fw1b', 'a1b'):
        for k in read_tsv(f'{KEYS}/{w}_key.tsv'):
            keys[k['item']] = k
    # known items
    tally = defaultdict(Counter)
    bad_lanes = Counter()
    for r in res:
        if not r['planted']:
            continue
        k = keys[r['item']]
        if r['planted'] != k['planted'] + ':' + r['item'] or r['uid'] != k['uid']:
            problems.append(f"results line for {r['item']} does not match its key")
        given = r['told'] if r['kind'] == 'attribution' else r['stands']
        kind = 'attribution' if r['kind'] == 'attribution' else 'amount'
        tally[r['wave']][kind + ' items'] += 1
        if given == k['expected']:
            tally[r['wave']][kind + ' right'] += 1
        else:
            bad_lanes[r['lane']] += 1
    for w in ('fw1', 'fw1b', 'a1b'):
        if tally[w]:
            t = tally[w]
            print(f"known {w}: attribution right {t['attribution right']} of {t['attribution items']}; amount right {t['amount right']} of {t['amount items']}")
    print('lanes with a known item wrong: ' + (' '.join(f'{l}({n})' for l, n in sorted(bad_lanes.items())) or 'none'))
    # real items: decide again
    items = []
    with open(ROWS + '/fieldcheck_items.jsonl', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                items.append(json.loads(line))
    reads = defaultdict(dict)
    for r in res:
        if not r['planted']:
            reads[(r['kind'], r['uid'])][r['wave']] = r
    mine_att, mine_amt = {}, {}
    for it in items:
        got = reads[(it['kind'], it['uid'])]
        if it['kind'] == 'attribution':
            if 'fw1' not in got or 'fw1b' not in got:
                mine_att[it['uid']] = ('', 'pending'); continue
            a, b = got['fw1']['told'], got['fw1b']['told']
            if a == b:
                mine_att[it['uid']] = (a, 'both'); continue
            if 'a1b' not in got:
                mine_att[it['uid']] = ('', 'split'); continue
            c = got['a1b']['told']
            winner = a if a in (b, c) else b if b == c else ''
            mine_att[it['uid']] = (winner, 'two of three' if winner else 'undecided')
        else:
            if 'fw1' not in got or 'fw1b' not in got:
                mine_amt[it['uid']] = ('', '', 'pending'); continue
            p, q = got['fw1'], got['fw1b']
            if (p['stands'], p['scope']) == (q['stands'], q['scope']):
                mine_amt[it['uid']] = (p['stands'], p['scope'], 'both'); continue
            if 'a1b' not in got:
                mine_amt[it['uid']] = ('', '', 'split'); continue
            three = [p, q, got['a1b']]
            yes = [x for x in three if x['stands'] == 'yes']
            if len(yes) < 2:
                mine_amt[it['uid']] = ('no', 'unclear', 'two of three'); continue
            scopes = Counter(x['scope'] for x in yes)
            top, n = max(scopes.items(), key=lambda kv: kv[1])
            mine_amt[it['uid']] = ('yes', top, 'two of three') if n >= 2 else ('yes', '', 'undecided: scope')
    # compare with the hand-in tables
    att = read_tsv(ROWS + '/fieldcheck_attribution.tsv')
    amt = read_tsv(ROWS + '/fieldcheck_amounts.tsv')
    if len(att) != len(mine_att) or len(amt) != len(mine_amt):
        problems.append(f'table sizes differ: attribution {len(att)} vs {len(mine_att)}, amounts {len(amt)} vs {len(mine_amt)}')
    for r in att:
        d, how = mine_att.get(r['uid'], ('?', '?'))
        if r['decided'] != d or not (r['how'] == how or (how in ('pending', 'split') and r['how'].startswith(('pending', 'split')))):
            problems.append(f"attribution {r['uid']}: table {r['decided']}/{r['how']}, recount {d}/{how}")
    for r in amt:
        s, sc, how = mine_amt.get(r['uid'], ('?', '?', '?'))
        if (r['stands'], r['scope']) != (s, sc) or not (r['how'] == how or (how in ('pending', 'split') and r['how'].startswith(('pending', 'split')))):
            problems.append(f"amount {r['uid']}: table {r['stands']}/{r['scope']}/{r['how']}, recount {s}/{sc}/{how}")
    first = {it['uid']: it.get('first_reader', '') for it in items if it['kind'] == 'attribution'}
    grid = Counter((first[u], v[0] or '-') for u, v in mine_att.items())
    labels = ['shown', 'not_shown', 'not_stated', '-']
    print('first reader (rows) by decided (columns): ' + ' '.join(labels))
    for fr in labels[:3]:
        print(f'  {fr:<11}' + ''.join(f'{grid[(fr, c)]:>6}' for c in labels))
    print('attribution how: ' + ', '.join(f'{k} {n}' for k, n in sorted(Counter(v[1] for v in mine_att.values()).items())))
    print('amount how: ' + ', '.join(f'{k} {n}' for k, n in sorted(Counter(v[2] for v in mine_amt.values()).items())))
    print('amount stands: ' + ', '.join(f'{k or "-"} {n}' for k, n in sorted(Counter(v[0] for v in mine_amt.values()).items())) +
          '; scope where it stands: ' + ', '.join(f'{k or "not decided"} {n}' for k, n in sorted(Counter(v[1] for v in mine_amt.values() if v[0] == 'yes').items())))
    # spans found again on their pages
    doc_of = {(it['kind'], it['uid']): it['doc_id'] for it in items}
    n_ok = n_all = 0
    control_done = False
    for kind, rows, col, pcol in (('attribution', att, 'evidence', 'evidence_page'), ('amount', amt, 'for_words', 'for_page')):
        for r in rows:
            if not r[col]:
                continue
            n_all += 1
            text = page_words(doc_of[(kind, r['uid'])], r[pcol])
            if same_words(r[col], text):
                n_ok += 1
                if not control_done:
                    w = r[col].split()
                    fake = ' '.join(w[:2] + ['entirely', 'invented', 'words'] + w[2:])
                    if same_words(fake, text):
                        problems.append('control failed: a changed span was found on the page')
                    control_done = True
            else:
                problems.append(f'{kind} {r["uid"]}: {col} not found on page {r[pcol]}')
    print(f'spans in the hand-in tables found again on their pages: {n_ok} of {n_all}; control (a changed span is not found): '
          + ('passed' if control_done and not any(p.startswith('control') for p in problems) else 'NOT RUN or failed'))
    # key material in lane folders
    folders = [f'{LANES}/{w}' for w in ('fw1', 'fw1b', 'a1b') if os.path.isdir(f'{LANES}/{w}')]
    lanes = [f'{d}/{x}' for d in folders for x in sorted(os.listdir(d)) if os.path.isdir(f'{d}/{x}')]
    if lanes:
        g = subprocess.run(['grep', '-rlF'] + sum([['-e', k] for k in KEY_WORDS], []) + lanes, capture_output=True, text=True)
        hits = [x for x in g.stdout.splitlines() if x]
        tag = subprocess.run(['grep', '-rlF', '-e', 'fieldcheck-v1'] + [l + '/given/RELEASE' for l in lanes], capture_output=True, text=True)
        tag_n = len([x for x in tag.stdout.splitlines() if x])
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR', '/tmp')) as td:
            os.makedirs(td + '/given')
            with open(td + '/given/x.txt', 'w') as f:
                f.write('ordinary words then amt_swap in the middle\n')
            ctl = subprocess.run(['grep', '-rlF'] + sum([['-e', k] for k in KEY_WORDS], []) + [td], capture_output=True, text=True)
            ctl_ok = bool(ctl.stdout.strip())
        print(f'key words in {len(lanes)} lane folders: {len(hits)} files {hits[:5]}; release tag found in {tag_n} of {len(lanes)} lanes; '
              f'control (a planted key word is found): {"passed" if ctl_ok else "FAILED"}')
        if hits or tag_n != len(lanes) or not ctl_ok:
            problems.append('key-material grep or its controls failed')
    print('recount: ' + ('equal to the hand-in tables' if not problems else f'{len(problems)} problems'))
    for p in problems[:40]:
        print('  ' + p)
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
