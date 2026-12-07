#!/usr/bin/env python3
"""Second, separate computation of the doubt check's hand-in: shares no code with scripts/build_doubt_handin.py or score_doubt.py.

Run:  python3 -I scripts/recount_doubt_handin.py

From data/rows/doubt_results.tsv and rows_v2.jsonl alone it decides again which pairs are shown and which are added under the
supervisor's rule R1 (docs/waves/u1.md), then compares with what the builder wrote (doubt_dispositions.tsv, doubt_fit.tsv,
doubt_corrections_to_apply.jsonl) and finds every evidence and second quotation again on its page with its own text matching.
Recounts the known items of the follow-up waves from the keys. Prints `recount: agrees` or every difference; exit 1 on any.
"""
import csv, json, os, re, sys, unicodedata
from collections import Counter, defaultdict

P = './'
D = os.environ.get('USAID_DOUBT_DIR', P + 'data/rows') + '/'      # the doubt tables (a scratch folder in a dry run)
rd = lambda name: list(csv.DictReader(open(D + name, newline='', encoding='utf-8'), delimiter='\t'))
rows = {}
for line in open(P + 'data/rows/rows_v2.jsonl', encoding='utf-8'):
    x = json.loads(line); rows[x['uid']] = x


def squash(t):
    t = unicodedata.normalize('NFC', t).replace(' ', ' ').replace('­', '')
    return ' '.join(re.sub(r'-[ \t]*\n\s*', '', t).split())


pagecache = {}


def page(doc, n):
    if doc not in pagecache:
        parts, cur = defaultdict(str), None
        for ln in open(f'{P}data/given_text/{doc}.txt', encoding='utf-8'):
            m = re.match(r'===== page (\d+) \[[^\]]+\] =====$', ln.rstrip('\n'))
            if m:
                cur = int(m.group(1))
            if cur is not None:
                parts[cur] += ln
        pagecache[doc] = parts
    return pagecache[doc].get(n, '')


def found(doc, n, words):
    body = page(doc, n)
    return squash(words) in squash(body) or ' '.join(words.split()) in ' '.join(body.split())


res = rd('doubt_results.tsv')
real = [r for r in res if not r['planted']]
byk = defaultdict(list)
for r in real:
    byk[(r['uid'], r['test'])].append(r)
frozen = [(r['uid'], r['test']) for r in rd('doubt_pairs.tsv')]
follow = rd('doubt_followup_items.tsv')
diffs = []
shown_pairs, why_not = {}, {}
for k in frozen:
    v = {r['wave']: r['verdict'] == 'shown' for r in byk[k] if r['wave'] in ('u1', 'u1b', 'u2')}
    yes = v['u1'] + v['u1b']
    if yes == 2 or (yes == 1 and v['u2']):
        shown_pairs[k] = 'first waves'
    elif yes == 1:
        why_not[k] = 'two of three'
for f in follow:
    if f['set'] == 'grade':
        continue
    k = (f['uid'], f['test'])
    v = [r['verdict'] == 'shown' for r in byk[k] if r['wave'] in ('u3', 'u3b')]
    if len(v) != 2:
        diffs.append(f'{k}: {len(v)} follow-up verdicts')
    elif all(v):
        shown_pairs[k] = 'follow-up'
    else:
        why_not[k] = 'follow-up: ' + ('split' if any(v) else 'both not shown')
# R1
todo = [json.loads(l) for l in open(D + 'doubt_corrections_to_apply.jsonl', encoding='utf-8')]
second = {d['uid']: d['set'].get('quote2', '') for d in todo}      # the second quotation the builder chose for a row, if any
mine, slot = {}, set()
for k in sorted(shown_pairs):
    row = rows[k[0]]
    yes = [r for r in byk[k] if r['verdict'] == 'shown']
    fits = {r['fit'] for r in yes}
    fit = fits.pop() if len(fits) == 1 else 'split'
    inside = [r for r in yes if squash(r['evidence']) in squash(row.get('quote') or '') or (row.get('quote2') and squash(r['evidence']) in squash(row['quote2']))]
    if inside:
        mine[k] = ('added', 'R1a', fit)
    elif fit != 'plain':
        mine[k] = ('not added', 'outside, ' + fit, fit)
    elif k[0] in slot:                              # the row's one free quotation went to an earlier test of the same row
        mine[k] = ('added', 'R1b', fit) if any(squash(r['evidence']) in squash(second.get(k[0], '')) for r in yes) else ('not added', 'third quotation', fit)
    elif row.get('quote2'):
        mine[k] = ('not added', 'third quotation', fit)
    elif all(len(r['evidence']) < 40 for r in yes) and not second.get(k[0]):
        mine[k] = ('not added', 'showing words too short for a quotation', fit)
    else:
        mine[k] = ('added', 'R1b', fit)
        slot.add(k[0])
# compare with the builder's tables
disp = {(r['uid'], r['test']): r for r in rd('doubt_dispositions.tsv')}
fitt = {(r['uid'], r['test']): r for r in rd('doubt_fit.tsv')}
for k, (dsp, rule, fit) in mine.items():
    if k not in disp or disp[k]['disposition'] != dsp:
        diffs.append(f'{k}: recount {dsp} ({rule}), dispositions say {disp.get(k, {}).get("disposition")}')
    if k not in fitt or fitt[k]['fit'] != fit or (fitt[k]['added'] == 'yes') != (dsp == 'added') or (dsp == 'added' and fitt[k]['rule'] != rule):
        diffs.append(f'{k}: recount fit {fit} {dsp} {rule}; fit table says {fitt.get(k)}')
if set(fitt) != set(mine):
    diffs.append(f'fit table pairs {len(fitt)}, recount decided shown {len(mine)}')
any_shown = {k for k, v in byk.items() if k[1] != 'grade' and any(r['verdict'] == 'shown' for r in v)} | {(f['uid'], f['test']) for f in follow if f['set'] != 'grade'}
if any_shown - set(disp):
    diffs.append(f'pairs with a shown verdict or in the follow-up but without a disposition: {sorted(any_shown - set(disp))[:5]}')
for k in any_shown - set(mine):
    if disp.get(k, {}).get('disposition') != 'not added':
        diffs.append(f'{k}: not decided shown but disposition {disp.get(k, {}).get("disposition")}')
# the file to apply
added_by_row = defaultdict(set)
for k, v in mine.items():
    if v[0] == 'added':
        added_by_row[k[0]].add(k[1])
grade_mine = {}
for f in follow:
    if f['set'] == 'grade':
        v = {r['wave']: r for r in byk[(f['uid'], 'grade')] if r['wave'] in ('u3', 'u3b')}
        a, b = v.get('u3'), v.get('u3b')
        ok = a and b and a['verdict'] == b['verdict'] == 'grade_wrong' and a['right_grade'] == b['right_grade'] != rows[f['uid']]['grade']
        grade_mine[f['uid']] = a['right_grade'] if ok else ''
        want = f'grade changed to {a["right_grade"]}' if ok else 'grade kept'
        if disp.get((f['uid'], 'grade'), {}).get('disposition') != want:
            diffs.append(f'{f["uid"]} grade: recount {want}, dispositions say {disp.get((f["uid"], "grade"), {}).get("disposition")}')
seen = set()
nev = 0
for d in todo:
    u, st, row = d['uid'], d['set'], rows[d['uid']]
    seen.add(u)
    if set(st.get('tests', row['tests'])) - set(row['tests']) != added_by_row.get(u, set()) or set(d['tests_added']) != added_by_row.get(u, set()):
        diffs.append(f'{u}: tests set {st.get("tests")} against recount {sorted(added_by_row.get(u, set()))}')
    if st.get('grade', '') != grade_mine.get(u, ''):
        diffs.append(f'{u}: grade set {st.get("grade")} against recount {grade_mine.get(u)}')
    for words, pg in [(d['evidence'], d['evidence_page'])] + ([(st['quote2'], st['quote2_page'])] if 'quote2' in st else []) + \
            ([(d['grade_evidence'], d['grade_evidence_page'])] if 'grade_evidence' in d else []):
        nev += 1
        if not found(row['doc_id'], pg, words):
            diffs.append(f'{u}: words not found on page {pg}: {words[:60]}')
    if 'quote2' in st and (row.get('quote2') or not 40 <= len(st['quote2']) <= 600):
        diffs.append(f'{u}: second quotation set over an existing one, or of a wrong length')
    if 'T3' in added_by_row.get(u, set()):
        votes = {r['attribution'] for r in byk[(u, 'T3')] if r['verdict'] == 'shown' and r['attribution']}
        if st.get('attribution') != (votes.pop() if len(votes) == 1 else 'not_stated'):
            diffs.append(f'{u}: attribution {st.get("attribution")}')
want_rows = set(added_by_row) | {u for u, g in grade_mine.items() if g}
if seen != want_rows:
    diffs.append(f'rows in the file to apply {len(seen)}, recount {len(want_rows)}: {sorted(seen ^ want_rows)[:5]}')
if found(todo[0]['uid'] and rows[todo[0]['uid']]['doc_id'], todo[0]['evidence_page'], 'seventeen ministries approved the southern quarterly budget yesterday afternoon'):
    diffs.append('control failed: a sentence on no page was found')
# counts
A = [k for k, v in mine.items() if v[0] == 'added']
N = [k for k, v in mine.items() if v[0] != 'added']
cf = lambda ks: dict(Counter(mine[k][2] for k in ks))
print(f'decided shown {len(mine)}: by the first waves {sum(1 for v in shown_pairs.values() if v == "first waves")}, by the follow-up {sum(1 for v in shown_pairs.values() if v == "follow-up")}')
print(f'added {len(A)}: R1a {sum(1 for k in A if mine[k][1] == "R1a")} {cf([k for k in A if mine[k][1] == "R1a"])}; R1b {sum(1 for k in A if mine[k][1] == "R1b")} {cf([k for k in A if mine[k][1] == "R1b"])}; '
      f'by test {dict(sorted(Counter(k[1] for k in A).items()))}')
print(f'not added though decided shown {len(N)}: {dict(Counter(mine[k][1] for k in N))}')
print(f'not decided shown, with a disposition: {dict(Counter(why_not[k] for k in any_shown - set(mine) if k in why_not))}')
gain = [d for d in todo if d['tests_added']]
print(f'rows gaining a test {len(gain)}; with no test before {sum(1 for d in gain if not rows[d["uid"]]["tests"])}; tests added {sum(len(d["tests_added"]) for d in gain)}; '
      f'second quotations set {sum(1 for d in todo if "quote2" in d["set"])}; grade changes {sum(1 for d in todo if "grade" in d["set"])}; lines {len(todo)}')
for s in ('paid_declined', 'ledger_disagreement', 'third_reading_lead'):
    ks = [(f['uid'], f['test']) for f in follow if f['set'] == s]
    print(f'follow-up {s} {len(ks)}: shown by both {sum(1 for k in ks if k in mine)}, split {sum(1 for k in ks if why_not.get(k) == "follow-up: split")}, '
          f'both not shown {sum(1 for k in ks if why_not.get(k) == "follow-up: both not shown")}; added {sum(1 for k in ks if k in mine and mine[k][0] == "added")}')
print(f'follow-up grade items {len(grade_mine)}: changed {sum(1 for g in grade_mine.values() if g)}, kept {sum(1 for g in grade_mine.values() if not g)}')
known = Counter()
for w in ('u3', 'u3b'):
    exp = {r['item']: r for r in csv.DictReader(open(f'{P}data/keys/{w}_key.tsv', newline='', encoding='utf-8'), delimiter='\t') if r['planted']}
    for r in res:
        if r['wave'] == w and r['item'] in exp:
            kind = exp[r['item']]['planted']
            known[(w, kind, 'all')] += 1
            known[(w, kind, 'right')] += r['verdict'] == exp[r['item']]['expected']
for w in ('u3', 'u3b'):
    print(f'known items {w}: ' + ', '.join(f'{kind} {known[(w, kind, "right")]} of {known[(w, kind, "all")]}' for kind in ('pos', 'neg_ledger', 'neg_screen', 'grade_true', 'grade_up', 'grade_down')))
print(f'evidence and quotations found again on their pages: {nev} checked')
print('recount: agrees' if not diffs else f'recount: {len(diffs)} DIFFERENCES')
for x in diffs[:40]:
    print('  DIFF', x)
sys.exit(1 if diffs else 0)
