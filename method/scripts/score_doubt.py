#!/usr/bin/env python3
"""Score the doubt-check lanes (waves u1, u1b, u2 and the follow-up u3, u3b; contract doubt-v1) against their keys.

Run:  python3 -I scripts/score_doubt.py

For each lane with DONE (its check re-run here, and every evidence found again on its page in data/given_text by the rule
scripts/apply_decisions.py uses for final corrections):
  known pairs (data/keys/<wave>_key.tsv, `planted` not empty) are scored: right when the verdict equals the expected one;
  every verdict goes to data/rows/doubt_results.tsv (planted = `<kind>:<item>` for a known pair, empty for a real one).
Real pairs (data/rows/doubt_pairs.tsv): the first two readings (u1, u1b) decide when they agree; a pair they split on goes to
data/rows/doubt_splits.tsv for wave u2, and two of three decide.
Writes also data/rows/doubt_proposed_corrections.jsonl (the first hand-in: one line per row that the first three waves would give
a test, before the supervisor's rule on where the showing words must stand; applied by nobody) and data/keys/doubt_score.tsv.
The follow-up waves u3 and u3b (scripts/make_doubt_followup.py) are scored here too and their verdicts written to
doubt_results.tsv (a grade item has test `grade` and verdict grade_right or grade_wrong); what they decide, the dispositions, the
fit table and the file to apply are built by scripts/build_doubt_handin.py from doubt_results.tsv. Changes no row.
Waves u4 and u4b (2026-12-08; grade items only, one lane each; old script score_doubt.v1-20261208.py.txt) are scored the same way;
for each of their real rows the outcome by rule R4 is printed (the grade changes only when both readers name the same other grade).
"""
import collections, csv, glob, json, os, re, subprocess, sys, unicodedata

P = '.'
W = os.environ.get('USAID_DOUBT_LANES', './lanes_work')   # the three variables are for a dry run in a scratch folder
R = P + '/data/rows'
DR = os.environ.get('USAID_DOUBT_DIR', R)          # where the doubt_* tables are read and written
KD = os.environ.get('USAID_DOUBT_KEYS', P + '/data/keys')
WAVES = ['u1', 'u1b', 'u2', 'u3', 'u3b', 'u4', 'u4b']
MAIN = ('u1', 'u1b', 'u2')                      # the waves that decide the frozen pairs; u3 and u3b are the follow-up
KINDS = ('pos', 'neg_ledger', 'neg_screen', 'grade_true', 'grade_up', 'grade_down')
TESTS = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6']
flat = lambda t: re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', unicodedata.normalize('NFC', t).replace(' ', ' ').replace('­', ''))).strip()
_text = {}


def on_page(doc, pg, words):                      # the rule of scripts/apply_decisions.py (final corrections)
    if doc not in _text:
        _text[doc] = open(f'{P}/data/given_text/{doc}.txt', encoding='utf-8').read()
    text = _text[doc]
    m = re.search(r'^===== page %d \[[^\]]+\] =====$' % pg, text, flags=re.M)
    nxt = re.search(r'^===== page %d \[' % (pg + 1), text, flags=re.M)
    body = text[m.start(): nxt.start() if nxt else len(text)] if m else ''
    return flat(words) in flat(body) or re.sub(r'\s+', ' ', words).strip() in re.sub(r'\s+', ' ', body)


def doc_text(doc):
    if doc not in _text:
        _text[doc] = open(f'{P}/data/given_text/{doc}.txt', encoding='utf-8').read()
    return _text[doc]


def page_body(doc, pg):
    text = doc_text(doc)
    m = re.search(r'^===== page %d \[[^\]]+\] =====$' % pg, text, flags=re.M)
    nxt = re.search(r'^===== page %d \[' % (pg + 1), text, flags=re.M)
    return text[m.start(): nxt.start() if nxt else len(text)] if m else ''


def tsv(path):
    return list(csv.DictReader(open(path, newline='', encoding='utf-8'), delimiter='\t')) if os.path.exists(path) else []


def main():
    rows = {}
    for l in open(R + '/rows_v2.jsonl', encoding='utf-8'):
        r = json.loads(l); rows[r['uid']] = r
    pairs = [(r['uid'], r['test']) for r in tsv(DR + '/doubt_pairs.tsv')]
    out, score, notdone, bad_ev = [], [], [], []
    for wave in WAVES:
        key = tsv(f'{KD}/{wave}_key.tsv')
        for lane in sorted({k['lane'] for k in key}):
            F = f'{W}/{wave}/{lane}'
            if not os.path.exists(F + '/DONE'):
                notdone.append(lane); continue
            c = subprocess.run([sys.executable, '-I', P + '/scripts/check_doubt.py', F], capture_output=True, text=True)
            if c.returncode != 0:
                notdone.append(lane + '(check fails)'); continue
            V = {}
            for l in open(F + '/verdicts.jsonl', encoding='utf-8'):
                if l.strip():
                    v = json.loads(l); V[v['item']] = v
            rel = open(F + '/given/RELEASE', encoding='utf-8').read().split()
            rel = rel[-2] if len(rel) >= 2 else ''       # the last release the lane's brief carries
            s = collections.Counter()
            for k in key:
                if k['lane'] != lane:
                    continue
                v = V[k['item']]
                r = rows[k['uid']]
                ev_ok = ''
                if v['verdict'] in ('shown', 'grade_wrong'):
                    ev_ok = 'yes' if on_page(r['doc_id'], int(v['evidence_page']), v['evidence']) else 'no'
                    if ev_ok == 'no':
                        bad_ev.append(f'{lane} {k["item"]} {k["uid"]} {k["test"]}')
                if k['planted']:
                    s[k['planted']] += 1
                    if v['verdict'] == k['expected']:
                        s[k['planted'] + '_right'] += 1
                    else:
                        where = ''
                        if v['verdict'] == 'shown':
                            where = ('quote' if flat(v['evidence']) in flat(r.get('quote') or '') else 'quote2' if r.get('quote2') and flat(v['evidence']) in flat(r['quote2']) else
                                     'the page, outside the row\'s quotations')
                            s[k['planted'] + '_wrong_' + ('page' if where.startswith('the page') else 'quote')] += 1
                            where = f' [evidence in {where}]'
                        print(f"  KNOWN PAIR WRONG {lane} {k['item']} {k['planted']} {k['uid']} {k['test']}: expected {k['expected']}, said {v['verdict']}{where}: {str(v.get('reason', ''))[:160]}")
                out.append(dict(wave=wave, lane=lane, item=k['item'], uid=k['uid'], test=k['test'], planted=f"{k['planted']}:{k['item']}" if k['planted'] else '',
                                verdict=v['verdict'], fit=v.get('fit') or '', grade_right=v.get('grade_right') or '', right_grade=v.get('right_grade') or '',
                                evidence=re.sub(r'\s+', ' ', str(v.get('evidence') or '')).strip(), evidence_page=str(v.get('evidence_page') or ''),
                                reason=re.sub(r'\s+', ' ', str(v.get('reason') or '')).strip(), fit_why=re.sub(r'\s+', ' ', str(v.get('fit_why') or '')).strip(),
                                attribution=v.get('attribution') or '', evidence_found=ev_ok, row_grade=k.get('shown_grade') or r['grade'], release=rel))
            sc = dict(wave=wave, lane=lane, items=sum(1 for k in key if k['lane'] == lane))
            for kind in KINDS:
                sc[kind] = s[kind]; sc[kind + '_right'] = s[kind + '_right']
            sc['neg_ledger_wrong_on_words_outside_the_quotations'] = s['neg_ledger_wrong_page']
            score.append(sc)
    cols = ['wave', 'lane', 'item', 'uid', 'test', 'planted', 'verdict', 'fit', 'grade_right', 'right_grade', 'evidence', 'evidence_page', 'reason', 'fit_why',
            'attribution', 'evidence_found', 'row_grade', 'release']
    with open(DR + '/doubt_results.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(out)
    with open(KD + '/doubt_score.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(score[0]) if score else ['wave'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(score)
    print(f'lanes scored {len(score)}; not done {notdone}')
    for wave in WAVES:
        sc = [s for s in score if s['wave'] == wave]
        if sc:
            print(f'  {wave}: {len(sc)} lanes; known pairs right: ' + ', '.join(f'{k} {sum(s[k + "_right"] for s in sc)} of {sum(s[k] for s in sc)}' for k in KINDS if sum(s[k] for s in sc)))
    nlw = sum(s['neg_ledger'] - s['neg_ledger_right'] for s in score)
    print(f'  neg_ledger pairs called shown: {nlw}; of them on words outside the row\'s quotations: {sum(s["neg_ledger_wrong_on_words_outside_the_quotations"] for s in score)} '
          '(the earlier removal judged the quoted words only, so those are not plain errors)')
    nwrong = lambda s: sum(s[k] - s[k + '_right'] for k in KINDS)
    print('  lanes that got a known pair wrong: ' + (' '.join(f"{s['lane']}({nwrong(s)})" for s in score if nwrong(s)) or 'none'))
    print(f'  shown verdicts whose evidence is NOT found on the page by the project rule: {len(bad_ev)} {bad_ev[:8]}')
    g4 = collections.defaultdict(dict)      # waves u4 and u4b: the grade follow-up, rule R4
    for o in out:
        if o['wave'] in ('u4', 'u4b') and not o['planted']:
            g4[o['uid']][o['wave']] = o
    for u in sorted(g4):
        js = g4[u]
        if len(js) < 2:
            print(f'  GRADE FOLLOW-UP {u}: read by {len(js)} of two lanes'); continue
        other = {o['right_grade'] for o in js.values() if o['verdict'] == 'grade_wrong'}
        both = all(o['verdict'] == 'grade_wrong' for o in js.values()) and len(other) == 1
        print(f"  GRADE FOLLOW-UP {u} row grade {js['u4']['row_grade']}: " + ' / '.join(f"{o['lane']} {o['verdict']}{' ' + o['right_grade'] if o['right_grade'] else ''}" for o in js.values())
              + (f' -> both name {next(iter(other))}: the grade changes (rule R4)' if both else ' -> the grade stays (rule R4)'))
    # ---- real pairs
    J = collections.defaultdict(list)
    for o in out:
        if not o['planted'] and o['wave'] in MAIN:
            J[(o['uid'], o['test'])].append(o)
    outcome, splits = {}, []
    for k in pairs:
        js = {o['wave']: o for o in J.get(k, [])}
        if 'u1' not in js or 'u1b' not in js:
            outcome[k] = 'pending: read by %d of two lanes' % len([w for w in ('u1', 'u1b') if w in js]); continue
        n = sum(1 for w in ('u1', 'u1b') if js[w]['verdict'] == 'shown')
        if n == 2:
            outcome[k] = 'shown (both readers)'
        elif n == 0:
            outcome[k] = 'not shown (both readers)'
        else:
            splits.append(dict(uid=k[0], test=k[1], shown_by=next(js[w]['lane'] for w in ('u1', 'u1b') if js[w]['verdict'] == 'shown'),
                               not_shown_by=next(js[w]['lane'] for w in ('u1', 'u1b') if js[w]['verdict'] != 'shown')))
            if 'u2' in js:
                outcome[k] = 'shown (two of three readers)' if js['u2']['verdict'] == 'shown' else 'not shown (two of three readers)'
            else:
                outcome[k] = 'split: awaits the third reading'
    with open(DR + '/doubt_splits.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['uid', 'test', 'shown_by', 'not_shown_by'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(splits)
    oc = collections.Counter(outcome.values())
    print(f'real pairs {len(pairs)}: ' + ' · '.join(f'{k} {v}' for k, v in sorted(oc.items())))
    for t in TESTS:
        c = collections.Counter(v for k, v in outcome.items() if k[1] == t)
        print(f'  {t}: ' + ' · '.join(f'{k} {v}' for k, v in sorted(c.items())))
    print(f'  pairs split after two readings: {len(splits)} (data/rows/doubt_splits.tsv)')
    PAID = re.compile(r"\bad buys?\b|\bads?\b|advertis|\bboost|\bpaid\b|sponsor|influencer|\bcreators?\b", re.I)
    paid = []
    for k in pairs:
        if k[1] == 'T3' and outcome[k].startswith('not shown'):
            r = rows[k[0]]
            if doc_text(r['doc_id']) is not None and PAID.search(page_body(r['doc_id'], int(r['page']))):
                paid.append(dict(uid=k[0], test='T3', outcome=outcome[k], page_words=' / '.join(sorted({m.group(0).lower() for m in PAID.finditer(page_body(r['doc_id'], int(r['page'])))})),
                                 readers=' '.join(f"{o['lane']}:{o['verdict']}" for o in J[k]), reasons=' | '.join(o['reason'] for o in J[k])))
    with open(DR + '/doubt_t3_paid_declined.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['uid', 'test', 'outcome', 'page_words', 'readers', 'reasons'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(paid)
    print(f'T3 pairs decided not shown although the row\'s page names paid promotion (an ad, a boost, paid, sponsored, influencer, creator): {len(paid)} '
          '(data/rows/doubt_t3_paid_declined.tsv; for the supervisor to read)')
    shown = [k for k in pairs if outcome[k].startswith('shown')]
    fits, by_uid = [], collections.defaultdict(list)
    for k in shown:
        js = [o for o in J[k] if o['verdict'] == 'shown']
        fs = {o['fit'] for o in js}
        fit = 'plain' if fs == {'plain'} else 'strained' if fs == {'strained'} else 'split'
        fits.append(dict(uid=k[0], test=k[1], fit=fit, readers=len(js), why=' | '.join(o['fit_why'] for o in js if o['fit'] == 'strained'),
                         source=' '.join(f"{o['lane']}:{o['item']}" for o in js)))
        by_uid[k[0]].append((k[1], js, fit))
    # data/rows/doubt_fit.tsv is written by scripts/build_doubt_handin.py (it covers the follow-up waves and says which pairs are added)
    fc = collections.Counter(x['fit'] for x in fits)
    print(f'pairs decided shown {len(shown)}: fit plain {fc["plain"]}, strained {fc["strained"]}, split {fc["split"]}; by test ' +
          ', '.join(f'{t} {sum(1 for k in shown if k[1] == t)}' for t in TESTS))
    props, no_ev = [], []
    for u in sorted(by_uid):
        r = rows[u]
        by_test = {}
        for t, js, fit in sorted(by_uid[u]):
            good = [o for o in js if o['evidence_found'] == 'yes']
            if not good:
                no_ev.append(f'{u} {t}'); continue
            o = good[0]
            where = 'quote' if flat(o['evidence']) in flat(r.get('quote') or '') else 'quote2' if r.get('quote2') and flat(o['evidence']) in flat(r['quote2']) else 'page'
            by_test[t] = dict(evidence=o['evidence'], evidence_page=int(o['evidence_page']), evidence_in=where, fit=fit, lanes=' '.join(f"{x['lane']}:{x['item']}" for x in js),
                              reasons=[x['reason'] for x in js], attribution=[x['attribution'] for x in js if x['attribution']],
                              all_readers=' '.join(f"{x['lane']}:{x['verdict']}" for x in J[(u, t)]))
        if not by_test:
            continue
        first = sorted(by_test)[0]
        props.append(dict(uid=u, set=dict(tests=sorted(set(r['tests']) | set(by_test))), evidence=by_test[first]['evidence'], evidence_page=by_test[first]['evidence_page'],
                          reason='; '.join(f"{t} shown on the page in the doubt check ({outcome[(u, t)][7:-1]}, fit {by_test[t]['fit']}): {by_test[t]['reasons'][0]}" for t in sorted(by_test)),
                          source='doubt check, lanes ' + ' '.join(by_test[t]['lanes'] for t in sorted(by_test)), tests_added=sorted(by_test), tests_before=r['tests'], by_test=by_test))
    with open(DR + '/doubt_proposed_corrections.jsonl', 'w', encoding='utf-8') as f:
        f.writelines(json.dumps(p, ensure_ascii=False) + '\n' for p in props)
    print(f'rows that would gain a test: {len(props)} (of them with no test before: {sum(1 for p in props if not p["tests_before"])}; gaining two or more: '
          f'{sum(1 for p in props if len(p["tests_added"]) > 1)}); tests added {sum(len(p["tests_added"]) for p in props)}; decided shown but no evidence found on the page: {no_ev}')
    ein = collections.Counter(b['evidence_in'] for p in props for b in p['by_test'].values())
    print('  where the evidence stands: ' + ', '.join(f'{k} {v}' for k, v in sorted(ein.items())))
    for k in shown:
        js = [o for o in J[k] if o['verdict'] == 'shown']
        no = [o for o in js if o['grade_right'] == 'no' and o['right_grade'] != o['row_grade']]
        if len(no) >= 2:
            print(f"  GRADE OBJECTION by {len(no)} readers: {k[0]} {k[1]} row grade {no[0]['row_grade']} -> {' / '.join(o['right_grade'] for o in no)}")


if __name__ == '__main__':
    main()
