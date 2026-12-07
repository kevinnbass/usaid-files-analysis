#!/usr/bin/env python3
"""Apply the supervisor's rulings R1 to R4 (docs/waves/u1.md, 2026-12-07) to the doubt check's verdicts and write the hand-in.

Run:  python3 -I scripts/build_doubt_handin.py        (after scripts/score_doubt.py has written data/rows/doubt_results.tsv)

Reads data/rows/rows_v2.jsonl, doubt_pairs.tsv, doubt_results.tsv (waves u1, u1b, u2, u3, u3b), doubt_followup_items.tsv,
corrections_ledger.jsonl. Changes no row and applies nothing. Writes, under data/rows/:
  doubt_dispositions.tsv            uid, test, disposition, why, by: one line for every row-and-test pair that any lane called
                                    shown as a real item, and for every follow-up item (a grade item has test `grade`)
  doubt_corrections_to_apply.jsonl  one line per row that gains a test or changes grade, in the format of final_corrections.jsonl
  doubt_fit.tsv                     every pair decided shown: its fit, the readers, whether it is added and under which part of R1
Which pairs are decided shown: a frozen pair (doubt_pairs.tsv) by its first two readings when they agree, else by two of three;
a follow-up pair (paid promotion re-read under ruling 10, x1_08-176 T3, the third reading's leads) only when both follow-up
readers call it shown, a split staying not shown.
R1: a pair decided shown is ADDED when (a) the evidence of at least one reader who called it shown stands inside the row's quote or
quote2 as they are, whatever the fit; or (b) no reader's evidence does, every reader who called it shown found the fit plain, and
the row has no second quotation yet: then quote2 and quote2_page are set to the evidence (a row can take one such quotation; a
second pair of the same row is added only if its evidence stands inside it). Everything else decided shown is NOT ADDED.
R3: a row that gains T3 gets `attribution`: the value every shown-reader gave, `not_stated` where they differ.
R4: a grade changes only when both follow-up readers call it wrong and name the same other grade.
A row that gains a test also gets its `tests_why` extended by one clause per test (the reader's reason), because the row format
requires `tests_why` wherever `tests` is not empty.
Every evidence and every quote2 it sets is tested against the page by the rule scripts/apply_decisions.py uses for final
corrections (copied here), with a control; the build stops if one is not found.
"""
import collections, csv, json, os, re, sys, unicodedata

P = '.'
R = P + '/data/rows'
DR = os.environ.get('USAID_DOUBT_DIR', R)
MAIN, FOLLOW = ('u1', 'u1b', 'u2'), ('u3', 'u3b')
TESTS = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6']
BY_RULE = "supervisor's rule R1 of 2026-12-07"
flat = lambda t: re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', unicodedata.normalize('NFC', t).replace(' ', ' ').replace('­', ''))).strip()
_text = {}


def page_body(doc, pg):
    if doc not in _text:
        _text[doc] = open(f'{P}/data/given_text/{doc}.txt', encoding='utf-8').read()
    text = _text[doc]
    m = re.search(r'^===== page %d \[[^\]]+\] =====$' % pg, text, flags=re.M)
    nxt = re.search(r'^===== page %d \[' % (pg + 1), text, flags=re.M)
    return text[m.start(): nxt.start() if nxt else len(text)] if m else ''


def on_page(doc, pg, words):                      # the rule of scripts/apply_decisions.py (final corrections)
    body = page_body(doc, pg)
    return flat(words) in flat(body) or re.sub(r'\s+', ' ', words).strip() in re.sub(r'\s+', ' ', body)


def tsv(path):
    return list(csv.DictReader(open(path, newline='', encoding='utf-8'), delimiter='\t')) if os.path.exists(path) else []


def where(r, ev):
    e = flat(ev)
    return 'quote' if e in flat(r.get('quote') or '') else 'quote2' if r.get('quote2') and e in flat(r['quote2']) else 'page'


def longer(doc, pg, ev):
    """The evidence with the words that follow it on the page (then those before it), until it is 40 characters long; '' if it cannot be placed."""
    body = re.sub(r'\s+', ' ', re.sub(r'^===== page \d+ \[[^\]]+\] =====$', ' ', page_body(doc, pg), flags=re.M))
    e = re.sub(r'\s+', ' ', ev).strip()
    i = body.find(e)
    if i < 0:
        return ''
    a, b = i, i + len(e)
    while b - a < 40 and b < len(body):
        nb = body.find(' ', b + 1)
        b = nb if nb > 0 else len(body)
    while b - a < 40 and a > 0:
        na = body.rfind(' ', 0, a - 1)
        a = na + 1 if na >= 0 else 0
    out = body[a:b].strip()
    return out if 40 <= len(out) <= 600 else ''


def main():
    rows = {}
    for l in open(R + '/rows_v2.jsonl', encoding='utf-8'):
        r = json.loads(l); rows[r['uid']] = r
    pairs = [(r['uid'], r['test']) for r in tsv(DR + '/doubt_pairs.tsv')]
    fol = tsv(DR + '/doubt_followup_items.tsv')
    res = [r for r in tsv(DR + '/doubt_results.tsv') if not r['planted']]
    V = collections.defaultdict(list)
    for o in res:
        V[(o['uid'], o['test'])].append(o)
    removed = {}                                  # tests a referee or the final check took from a row earlier, with who and why
    for l in open(R + '/corrections_ledger.jsonl', encoding='utf-8'):
        d = json.loads(l)
        if 'tests' in (d.get('changed') or {}):
            for t in set(d['prior'].get('tests') or []) - set(d['changed']['tests']):
                removed[(d['uid'], t)] = f"{d['decision']} by {d.get('x3_lane') or '?'}: {d['reason']}"
    lanes = lambda js: ' '.join(f"{o['lane']}:{o['verdict']}" for o in js)
    # ---- what is decided
    outcome = {}
    for k in pairs:
        js = {o['wave']: o for o in V[k] if o['wave'] in MAIN}
        if 'u1' not in js or 'u1b' not in js:
            sys.exit(f'{k}: not judged by both first readings')
        n = sum(js[w]['verdict'] == 'shown' for w in ('u1', 'u1b'))
        if n == 1 and 'u2' not in js:
            sys.exit(f'{k}: split and not read a third time')
        outcome[k] = ('shown (both readers)' if n == 2 else 'not shown (both readers)' if n == 0 else
                      'shown (two of three readers)' if js['u2']['verdict'] == 'shown' else 'not shown (two of three readers)')
    fol_out = {}
    for f in fol:
        k = (f['uid'], f['test'])
        js = {o['wave']: o for o in V[k] if o['wave'] in FOLLOW}
        if set(js) != set(FOLLOW):
            sys.exit(f'follow-up item {k}: judged by {sorted(js)}, not by both follow-up waves')
        if f['set'] == 'grade':
            continue
        n = sum(js[w]['verdict'] == 'shown' for w in FOLLOW)
        fol_out[k] = 'shown (both follow-up readers)' if n == 2 else 'not shown (the two follow-up readers split)' if n == 1 else 'not shown (both follow-up readers)'
    decided = {k: outcome[k] for k in pairs if outcome[k].startswith('shown')}
    for k, o in fol_out.items():
        if o.startswith('shown'):
            decided[k] = o + (f'; before: {outcome[k]}' if k in outcome else '')
    # ---- R1, row by row
    plan, quote2_set = {}, {}
    for k in sorted(decided):
        r = rows[k[0]]
        sh = [o for o in V[k] if o['verdict'] == 'shown']
        if any(o['evidence_found'] != 'yes' for o in sh):
            sys.exit(f'{k}: a shown verdict whose evidence the scorer did not find on the page')
        fs = {o['fit'] for o in sh}
        fit = 'plain' if fs == {'plain'} else 'strained' if fs == {'strained'} else 'split'
        loc = [(where(r, o['evidence']), o) for o in sh]
        inq = [(w, o) for w, o in loc if w != 'page']
        p = dict(fit=fit, readers=sh, outcome=decided[k], added=False, rule='', use=None, evidence_in='page', was_removed=k in removed, cite=f'{len(inq)} of {len(sh)}')
        if inq:
            p.update(added=True, rule='R1a', use=inq[0][1], evidence_in=inq[0][0],
                     why=(f"its showing words stand in the row's {inq[0][0]}" +
                          ('' if len(inq) == len(sh) else f' ({len(inq)} of the {len(sh)} readers who called it shown cite the quotation, the other words elsewhere on the page)')))
        elif fit != 'plain':
            p['why'] = ("shown only by words outside the row's quotation and only on a strained reading" if fit == 'strained' else
                        "shown only by words outside the row's quotation, and not every reader found the fit plain")
        elif k[0] in quote2_set:
            q2 = quote2_set[k[0]]
            hit = [o for o in sh if flat(o['evidence']) in flat(q2['quote2'])]
            if hit:
                p.update(added=True, rule='R1b', use=hit[0], evidence_in='the second quotation set for this row', why='plain fit; its showing words stand in the second quotation set for this row')
            else:
                p['why'] = "plain fit, but shown by words outside the row's quotations and the row's second quotation is taken by another added test: would need a third quotation"
        elif r.get('quote2'):
            p['why'] = "plain fit, but shown by words outside the row's two quotations: would need a third quotation"
        else:
            use = next((o for o in sh if 40 <= len(o['evidence']) <= 600), None)
            q2, ext = (use['evidence'], False) if use else ('', False)
            if not use:
                use = sh[0]
                q2, ext = longer(r['doc_id'], int(use['evidence_page']), use['evidence']), True
            if not q2:
                p['why'] = 'plain fit, but its showing words are under 40 characters and could not be lengthened on the page by script: needs a quotation chosen by a reader'
            else:
                quote2_set[k[0]] = dict(quote2=q2, quote2_page=int(use['evidence_page']), extended=ext)
                p.update(added=True, rule='R1b', use=use, evidence_in='page', quote2=q2, quote2_extended=ext,
                         why="plain fit by every reader who called it shown; its showing words stand on the row's page outside the quotation and become the row's second quotation" +
                             (' (lengthened to 40 characters with the words that follow on the page)' if ext else ''))
        plan[k] = p
    # ---- grades (R4)
    grades = {}
    for f in fol:
        if f['set'] != 'grade':
            continue
        js = {o['wave']: o for o in V[(f['uid'], 'grade')] if o['wave'] in FOLLOW}
        a, b = js['u3'], js['u3b']
        r = rows[f['uid']]
        same = a['verdict'] == b['verdict'] == 'grade_wrong' and a['right_grade'] == b['right_grade'] and a['right_grade'] != r['grade']
        said = '; '.join(f"{o['lane']} {'right' if o['verdict'] == 'grade_right' else 'wrong, ' + o['right_grade']}" for o in (a, b))
        grades[f['uid']] = dict(change=same, to=a['right_grade'] if same else '', said=said, use=a if same else None, first=f['source'])
    # ---- the file to apply
    by_uid = collections.defaultdict(list)
    for k in sorted(plan):
        if plan[k]['added']:
            by_uid[k[0]].append(k[1])
    out = []
    for u in sorted(set(by_uid) | {u for u, g in grades.items() if g['change']}):
        r = rows[u]
        st, reasons, src, rule, fits, cites, back = {}, [], [], {}, {}, {}, {}
        added = sorted(by_uid.get(u, []))
        ev = None
        if added:
            st['tests'] = sorted(set(r['tests']) | set(added))
            why = (r.get('tests_why') or '').strip()
            for t in added:
                p = plan[(u, t)]
                o = p['use']
                clause = re.sub(r'\s+', ' ', o['reason']).strip()
                why = (why + ' ' if why else '') + f'{t}: {clause}' + ('' if clause.endswith(('.', '"', "'")) else '.')
                rule[t], fits[t], cites[t] = p['rule'], p['fit'], p['cite']
                if p['was_removed']:
                    back[t] = removed[(u, t)]
                reasons.append(f"{t} added at the doubt check: {p['outcome']}; fit {p['fit']}; {p['why']}" + ('; an earlier reader had removed this test from the row' if p['was_removed'] else ''))
                src.append(' '.join(f"{x['lane']}:{x['item']}" for x in p['readers']))
                if ev is None:
                    ev = (quote2_set[u]['quote2'], quote2_set[u]['quote2_page']) if p.get('quote2') else (o['evidence'], int(o['evidence_page']))
            st['tests_why'] = why
            if u in quote2_set:
                st['quote2'], st['quote2_page'] = quote2_set[u]['quote2'], quote2_set[u]['quote2_page']
            if 'T3' in added:
                votes = {x['attribution'] for x in plan[(u, 'T3')]['readers'] if x['attribution']}
                st['attribution'] = votes.pop() if len(votes) == 1 else 'not_stated'
        g = grades.get(u)
        line = dict(uid=u, set=st)
        if g and g['change']:
            st['grade'] = g['to']
            reasons.append(f"grade {r['grade']} -> {g['to']}: both follow-up readers named it ({g['said']}): {g['use']['reason']}")
            src.append(' '.join(f"{o['lane']}:{o['item']}" for o in V[(u, 'grade')] if o['wave'] in FOLLOW))
            line['grade_evidence'], line['grade_evidence_page'] = g['use']['evidence'], int(g['use']['evidence_page'])
            if ev is None:
                ev = (g['use']['evidence'], int(g['use']['evidence_page']))
        line.update(evidence=ev[0], evidence_page=ev[1], reason=' | '.join(reasons), source='doubt check, lanes ' + ' ; '.join(src),
                    tests_added=added, tests_before=r['tests'], rule=rule, fit=fits, readers_citing_the_quotations=cites)
        if back:
            line['reverses_earlier_removal'] = back
        out.append(line)
    # ---- validation by the rule apply_decisions.py uses, with a control
    if on_page(rows[pairs[0][0]]['doc_id'], int(rows[pairs[0][0]]['page']), 'the quarterly budget of seventeen ministries was approved by the southern commission yesterday'):
        sys.exit('control failed: a sentence that is on no page was found')
    lacking = collections.Counter()
    for d in out:
        r = rows[d['uid']]
        if not on_page(r['doc_id'], d['evidence_page'], d['evidence']):
            sys.exit(f'{d["uid"]}: evidence not on page {d["evidence_page"]}')
        ch = d['set']
        if ch.get('quote2'):
            if not on_page(r['doc_id'], ch['quote2_page'], ch['quote2']) or not 40 <= len(ch['quote2']) <= 600:
                sys.exit(f'{d["uid"]}: the second quotation is not on its page or not 40 to 600 characters')
        if 'grade_evidence' in d and not on_page(r['doc_id'], d['grade_evidence_page'], d['grade_evidence']):
            sys.exit(f'{d["uid"]}: grade evidence not on its page')
        if 'tests' in ch and (ch['tests'] != sorted(ch['tests']) or not set(r['tests']) < set(ch['tests']) or not ch['tests_why'].strip()):
            sys.exit(f'{d["uid"]}: tests are not the row\'s tests plus the added ones in order, or tests_why is empty')
        if 'T3' in d['tests_added'] and ch.get('attribution') not in ('shown', 'not_shown', 'not_stated'):
            sys.exit(f'{d["uid"]}: T3 added without attribution')
        for f in ch:
            if f not in r and f not in ('quote2', 'quote2_page', 'note'):
                lacking[f] += 1
    with open(DR + '/doubt_corrections_to_apply.jsonl', 'w', encoding='utf-8') as f:
        f.writelines(json.dumps(d, ensure_ascii=False) + '\n' for d in out)
    # ---- the fit table
    with open(DR + '/doubt_fit.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['uid', 'test', 'fit', 'readers', 'why', 'source', 'added', 'rule', 'evidence_in', 'readers_citing_the_quotations', 'outcome'], delimiter='\t', lineterminator='\n')
        w.writeheader()
        for k in sorted(plan):
            p = plan[k]
            w.writerow(dict(uid=k[0], test=k[1], fit=p['fit'], readers=len(p['readers']), why=' | '.join(o['fit_why'] for o in p['readers'] if o['fit'] == 'strained'),
                            source=' '.join(f"{o['lane']}:{o['item']}" for o in p['readers']), added='yes' if p['added'] else 'no', rule=p['rule'],
                            evidence_in=p['evidence_in'], readers_citing_the_quotations=p['cite'], outcome=p['outcome']))
    # ---- dispositions
    disp = []
    need = {k for k, js in V.items() if k[1] in TESTS and any(o['verdict'] == 'shown' for o in js)} | {(f['uid'], f['test']) for f in fol if f['set'] != 'grade'}
    for k in sorted(need):
        js = V[k]
        if k in plan:
            p = plan[k]
            disp.append(dict(uid=k[0], test=k[1], disposition='added' if p['added'] else 'not added',
                             why=f"{p['outcome']}; fit {p['fit']}; {p['why']}" + ('; an earlier reader had removed this test from the row' if p['was_removed'] and p['added'] else ''),
                             by=f'{BY_RULE} on the verdicts of {lanes(js)}'))
        elif k in fol_out:
            disp.append(dict(uid=k[0], test=k[1], disposition='not added', why=fol_out[k] + (f'; before: {outcome[k]}' if k in outcome else ''), by='lanes ' + lanes(js)))
        else:
            disp.append(dict(uid=k[0], test=k[1], disposition='not added', why=outcome[k], by='lanes ' + lanes(js)))
    for u in sorted(grades):
        g = grades[u]
        disp.append(dict(uid=u, test='grade', disposition=f"grade changed to {g['to']}" if g['change'] else 'grade kept',
                         why=f"row grade {rows[u]['grade']}; first-wave readers under {g['first']}; follow-up: {g['said']}" +
                             ('' if g['change'] else '; changed only when both follow-up readers name the same other grade'),
                         by='lanes ' + ' '.join(f"{o['lane']}:{o['item']}" for o in V[(u, 'grade')] if o['wave'] in FOLLOW)))
    with open(DR + '/doubt_dispositions.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['uid', 'test', 'disposition', 'why', 'by'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(disp)
    # ---- counts
    A = [k for k in plan if plan[k]['added']]
    N = [k for k in plan if not plan[k]['added']]
    fitc = lambda ks: ', '.join(f'{f} {sum(1 for k in ks if plan[k]["fit"] == f)}' for f in ('plain', 'strained', 'split'))
    print(f'pairs decided shown {len(plan)} (frozen pairs by the first three waves {sum(1 for k in plan if k in outcome and outcome[k].startswith("shown"))}; by the follow-up {sum(1 for k in fol_out if fol_out[k].startswith("shown"))})')
    for rule in ('R1a', 'R1b'):
        ks = [k for k in A if plan[k]['rule'] == rule]
        print(f'  ADDED under {rule}: {len(ks)} (fit {fitc(ks)}); by test ' + ', '.join(f'{t} {sum(1 for k in ks if k[1] == t)}' for t in TESTS))
    a_some = [k for k in A if plan[k]['rule'] == 'R1a' and 'cite the quotation, the other' in plan[k]['why']]
    print(f'    of R1a: every shown-reader cites the quotation {sum(1 for k in A if plan[k]["rule"] == "R1a") - len(a_some)}; only some do {len(a_some)} (fit {fitc(a_some)})')
    print(f'    of R1a: evidence in quote {sum(1 for k in A if plan[k]["evidence_in"] == "quote")}, in quote2 {sum(1 for k in A if plan[k]["evidence_in"] == "quote2")}; '
          f'R1b second quotations lengthened by script {sum(1 for q in quote2_set.values() if q["extended"])}')
    print(f'  added in all: {len(A)} (fit {fitc(A)}); by test ' + ', '.join(f'{t} {sum(1 for k in A if k[1] == t)}' for t in TESTS))
    nc = collections.Counter(re.sub(r' \(.*', '', plan[k]['why']) for k in N)
    print(f'  NOT ADDED though decided shown: {len(N)}')
    for why, n in nc.most_common():
        print(f'    {n}: {why}')
    oth = collections.Counter(d['why'].split(';')[0] for d in disp if d['disposition'] == 'not added' and (d['uid'], d['test']) not in plan)
    print('  not added, not decided shown: ' + '; '.join(f'{n}: {w}' for w, n in oth.most_common()))
    gain = [d for d in out if d['tests_added']]
    print(f'rows gaining a test: {len(gain)} (no test before: {sum(1 for d in gain if not d["tests_before"])}; two or more added: {sum(1 for d in gain if len(d["tests_added"]) > 1)}); '
          f'tests added {sum(len(d["tests_added"]) for d in gain)}; rows given a second quotation {sum(1 for d in out if "quote2" in d["set"])}; '
          f'rows given attribution {sum(1 for d in out if "attribution" in d["set"])} ({dict(collections.Counter(d["set"]["attribution"] for d in out if "attribution" in d["set"]))})')
    print(f'  rows gaining a test by grade: {dict(collections.Counter(rows[d["uid"]]["grade"] for d in gain))}')
    for s in ('paid_declined', 'ledger_disagreement', 'third_reading_lead'):
        ks = [(f['uid'], f['test']) for f in fol if f['set'] == s]
        oc = collections.Counter(fol_out[k] for k in ks)
        print(f'follow-up {s}: {len(ks)} pairs: ' + '; '.join(f'{o} {n}' for o, n in sorted(oc.items())) + f'; added {sum(1 for k in ks if k in plan and plan[k]["added"])}')
    print(f'follow-up grade items {len(grades)}: changed {sum(g["change"] for g in grades.values())} ' +
          str([f"{u} {rows[u]['grade']}->{g['to']}" for u, g in sorted(grades.items()) if g['change']]) + f'; kept {sum(not g["change"] for g in grades.values())}')
    back = sorted(k for k in A if plan[k]['was_removed'])
    print(f'added pairs that a referee or final reader had removed from the row earlier: {len(back)} {back}')
    print(f'lines to apply {len(out)}; fields in `set` that the row lacks, other than quote2, quote2_page and note (the final-corrections stage of apply_decisions.py must accept them): {dict(lacking)}')
    print(f'dispositions {len(disp)}: ' + ', '.join(f'{k} {v}' for k, v in sorted(collections.Counter(d["disposition"].split(" to ")[0] for d in disp).items())))
    print('every evidence and second quotation found on its page by the rule of apply_decisions.py; control sentence not found')


if __name__ == '__main__':
    main()
