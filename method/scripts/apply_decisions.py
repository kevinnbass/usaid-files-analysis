#!/usr/bin/env python3
"""Apply wave x3's decisions: score the adjudicators on the planted items, then write the adjudicated table and its ledgers.

Run:  python3 -I scripts/apply_decisions.py

Reads data/rows/x1_rows.jsonl (first readers), x2_findings.jsonl and x2_added_rows.jsonl (auditors; scripts/score_audit.py),
the x3 lanes with DONE under ./lanes_work/x3 (the supervisor's check re-run here) and data/keys/x3_plants.jsonl.
Writes, under data/rows/:
  rows_v2.jsonl            the adjudicated rows: every first-reader row that stands (as written or corrected) and every added
                           row that was accepted, each with `status` and `settled_by`
  rows_v2_excluded.jsonl   rows that do not stand (an added row rejected, a first-reader row withdrawn), with the reason: kept
                           on the record, never deleted
  corrections_ledger.jsonl one line per changed row: the complete prior row, the fields changed, the decision and its evidence
  dispositions.jsonl       one line per audit finding, added row and unaudited row: exactly one disposition each
                           (corrected, rejected, accepted, accepted_with_corrections, withdrawn, open)
  dispositions_docs.tsv    one line per document all of whose items are disposed (the gap matrix's evidence for findings_disposed)
  x3_summary.txt           totals;   data/keys/x3_score.tsv  per lane: planted, caught, missed (written only when its content
                           changes: a rerun on the same lanes leaves that key file as it is)
Nothing is deleted or edited in place: a rerun rewrites these outputs from the same inputs.

Two stages added for the additions of 2026-12-07 (docs/waves/INTEGRATION_BRIEF.md; old script: apply_decisions.v2-20261207.py.txt):
  third reading      data/rows/third_reading_accepted.jsonl: rows a third reader proposed and two auditors (or the supervisor)
                     accepted (wave r1; data/rows/third_reading_dispositions.tsv must say `accepted` for each). Each is appended with
                     origin `third reader` after its quotation (and quote2, if any) is found again on its page by the rule of
                     scripts/check_quotes.py (NFKC, soft hyphens dropped, curly quotes and dashes straightened, white space collapsed,
                     at least 15 characters); a row that fails stops the run. Fields `lane` and `fit` are not carried (the fit stays in
                     third_reading_fit.tsv). Runs before the final corrections, so that a later correction can name such a row
                     (r1_34-001 is excluded that way: its later disposition line `withdrawn after acceptance` sits beside the first;
                     old script apply_decisions.v3-20261207.py.txt).
  final corrections  as before; a line may now also set `attribution` on a row that has no such field (the doubt waves add T3 to
                     rows that had none); its value must be `shown`, `not_shown` or `not_stated`. A line that carries
                     `grade_evidence` (and `grade_evidence_page`) must have those words on that page too. A line that takes away a
                     test an earlier line of this file had added (a withdrawal, e.g. data/rows/supervisor_reversals_if_applied_
                     20261207b.jsonl) also drops `attribution` when T3 is withdrawn and keeps in `tests_why` only the clauses of
                     the tests the row still carries, unless the line sets those fields; the ledger line names them (`derived`,
                     `unset`) and holds the prior row.
"""
import collections, csv, glob, json, os, subprocess, sys

P = '.'
W = './lanes_work/x3'
OUT = P + '/data/rows'
DROP = ('lane', 'release')


def main():
    x1 = collections.OrderedDict()
    for l in open(OUT + '/x1_rows.jsonl', encoding='utf-8'):
        r = json.loads(l); x1[r['uid']] = r
    findings = {}
    for l in open(OUT + '/x2_findings.jsonl', encoding='utf-8'):
        f = json.loads(l); findings[f['uid']] = f
    added = collections.OrderedDict()
    for l in open(OUT + '/x2_added_rows.jsonl', encoding='utf-8'):
        r = json.loads(l); added[r['uid']] = r
    key = {}
    if os.path.exists(P + '/data/keys/x3_plants.jsonl'):
        for l in open(P + '/data/keys/x3_plants.jsonl', encoding='utf-8'):
            k = json.loads(l); key[(k['x3_lane'], k['item_id'])] = k
    decisions, score, notdone, bad = {}, [], [], []
    for F in sorted(glob.glob(W + '/x3_[0-9][0-9]')):
        lane = os.path.basename(F)
        if not os.path.exists(F + '/DONE'):
            notdone.append(lane); continue
        c = subprocess.run([sys.executable, '-I', P + '/scripts/check_adjudicate.py', F], capture_output=True, text=True)
        if c.returncode != 0:
            bad.append(lane); continue
        s = collections.Counter()
        for l in open(F + '/decisions.jsonl', encoding='utf-8'):
            if not l.strip():
                continue
            d = json.loads(l)
            k = key.get((lane, d['item_id']))
            if k is None:
                decisions[d['item_id']] = dict(d, x3_lane=lane)
                continue
            s['planted'] += 1
            if k['kind'] == 'made_up_finding':
                caught = d['decision'] == 'uphold_row'
            else:
                caught = d['decision'] == 'reject' or (d['decision'] == 'amend' and k['field'] in d['final'])
            s['caught' if caught else 'missed'] += 1
            if k['kind'] == 'altered_added':   # what the decision says about the TRUE added row
                final = {x: v for x, v in d['final'].items() if x != k['field']}
                if k['field'] == 'tests':
                    final.pop('tests_why', None); final.pop('attribution', None)
                if d['decision'] == 'amend':
                    decisions[d['item_id']] = dict(d, x3_lane=lane, final=final, decision='amend' if final else 'accept', from_planted=True)
                # accept = it waved the altered copy through; reject = possibly because of the alteration: both leave the true row open
        score.append(dict(lane=lane, planted=s['planted'], caught=s['caught'], missed=s['missed']))
    # The supervisor's own decisions, for items no lane decision covers (a referee saw only an altered copy). Each must quote the page.
    sp = OUT + '/supervisor_decisions.jsonl'
    if os.path.exists(sp):
        import re, unicodedata
        norm = lambda t: re.sub(r'\s+', ' ', unicodedata.normalize('NFC', t).replace('\u00a0', ' ').replace('\u00ad', '')).strip()
        doc_of = {('A-' + u): r['doc_id'] for u, r in added.items()}
        doc_of.update({('F-' + u): r['doc_id'] for u, r in x1.items()}); doc_of.update({('U-' + u): r['doc_id'] for u, r in x1.items()})
        for l in open(sp, encoding='utf-8'):
            if not l.strip():
                continue
            d = json.loads(l)
            if d['item_id'] in decisions:
                continue            # a lane decision on the true row exists: it stands
            doc = doc_of[d['item_id']]
            text = open(f'{P}/data/given_text/{doc}.txt', encoding='utf-8').read()
            m = re.search(r'^===== page %d \[[^\]]+\] =====$' % d['evidence_page'], text, flags=re.M)
            nxt = re.search(r'^===== page %d \[' % (d['evidence_page'] + 1), text, flags=re.M)
            page = norm(text[m.start(): nxt.start() if nxt else len(text)]) if m else ''
            if norm(d['evidence']) not in page:
                sys.exit(f'supervisor decision {d["item_id"]}: its evidence is not on page {d["evidence_page"]} of {doc}')
            decisions[d['item_id']] = dict(d, x3_lane='supervisor')
    rows, excluded, ledger, disp = [], [], [], []

    def settle(uid, base, item_id, origin):
        d = decisions.get(item_id)
        row = {k: v for k, v in base.items() if k not in DROP}
        if d is None:
            disp.append(dict(item_id=item_id, uid=uid, doc_id=base['doc_id'], disposition='open', reason='no adjudication decision yet'))
            rows.append(dict(row, status='open', settled_by='', origin=origin))
            return
        common = dict(item_id=item_id, uid=uid, doc_id=base['doc_id'], x3_lane=d['x3_lane'], evidence=d['evidence'],
                      evidence_page=d['evidence_page'], reason=d['reason'])
        if d['decision'] in ('uphold_row', 'accept'):
            disp.append(dict(common, disposition='rejected' if item_id.startswith('F-') else 'accepted'))
            who = 'the supervisor' if d['x3_lane'] == 'supervisor' else 'the third reader'
            rows.append(dict(row, status=f'upheld by {who}' if item_id.startswith('F-') else f'accepted by {who}',
                             settled_by=d['x3_lane'], origin=origin))
        elif d['decision'] in ('uphold_finding', 'amend'):
            new = dict(row); new.update(d['final'])
            ledger.append(dict(uid=uid, item_id=item_id, prior=row, changed=d['final'], decision=d['decision'], x3_lane=d['x3_lane'],
                               evidence=d['evidence'], evidence_page=d['evidence_page'], reason=d['reason']))
            disp.append(dict(common, disposition='corrected' if item_id.startswith('F-') else 'accepted_with_corrections',
                             changed=sorted(d['final'])))
            rows.append(dict(new, status='corrected by the third reader', settled_by=d['x3_lane'], origin=origin))
        else:   # reject
            disp.append(dict(common, disposition='rejected' if item_id.startswith('A-') else 'withdrawn'))
            excluded.append(dict(row, status='rejected by the third reader' if item_id.startswith('A-') else 'withdrawn by the third reader',
                                 settled_by=d['x3_lane'], origin=origin, reason=d['reason'], evidence=d['evidence'], evidence_page=d['evidence_page']))

    for uid, r in x1.items():
        f = findings.get(uid)
        if f is None:
            rows.append(dict({k: v for k, v in r.items() if k not in DROP}, status='not audited', settled_by='', origin='first reader'))
        elif f['verdict'] == 'ok':
            rows.append(dict({k: v for k, v in r.items() if k not in DROP}, status='confirmed by the second reader', settled_by=f['lane'],
                             origin='first reader'))
        elif f['verdict'] == 'unaudited':
            settle(uid, r, 'U-' + uid, 'first reader')
        else:
            settle(uid, r, 'F-' + uid, 'first reader')
    for uid, r in added.items():
        settle(uid, r, 'A-' + uid, 'second reader')
    # Rows of the third reading accepted by its two audits (wave r1; data/rows/third_reading_accepted.jsonl), appended after their
    # quotations are found again on their pages (the rule of scripts/check_quotes.py). Idempotent: the table is rebuilt every run.
    third_n = 0
    tp = OUT + '/third_reading_accepted.jsonl'
    if os.path.exists(tp):
        import re, unicodedata

        def qnorm(s):
            s = unicodedata.normalize('NFKC', s).replace('­', '')
            s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('–', '-').replace('—', '-')
            return re.sub(r'\s+', ' ', s).strip()
        _pg = {}

        def page_texts(doc, pg):
            if doc not in _pg:
                text = open(f'{P}/data/given_text/{doc}.txt', encoding='utf-8').read()
                marks = list(re.finditer(r'^===== page (\d+) \[([^\]]+)\] =====$', text, flags=re.M))
                d = collections.defaultdict(list)
                for i, m in enumerate(marks):
                    d[int(m.group(1))].append(qnorm(text[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]))
                _pg[doc] = d
            return _pg[doc].get(int(pg), [])

        def found(doc, pg, q):
            q = qnorm(q or '')
            parts = page_texts(doc, pg)
            return len(q) >= 15 and (any(q in b for b in parts) or q in ' '.join(parts))
        tdisp = collections.defaultdict(list)          # every disposition line of a uid (a later line, e.g. `withdrawn after
        tdp = OUT + '/third_reading_dispositions.tsv'  # acceptance`, is added beside the first, never in its place)
        if os.path.exists(tdp):
            for r in csv.DictReader(open(tdp, newline='', encoding='utf-8'), delimiter='\t'):
                tdisp[r['uid']].append(r['disposition'])
        have = {r['uid'] for r in rows}
        for l in open(tp, encoding='utf-8'):
            if not l.strip():
                continue
            t = json.loads(l)
            if t['uid'] in have:
                sys.exit(f'third-reading row {t["uid"]}: its uid is already on the table')
            if 'accepted' not in tdisp.get(t['uid'], []):
                sys.exit(f'third-reading row {t["uid"]}: third_reading_dispositions.tsv does not say accepted ({tdisp.get(t["uid"])!r})')
            if not t.get('tests') or t.get('grade') not in ('A_funded', 'B_done', 'C_proposed', 'D_discussed'):
                sys.exit(f'third-reading row {t["uid"]}: no test or no valid grade')
            if not found(t['doc_id'], t['page'], t['quote']):
                sys.exit(f'third-reading row {t["uid"]}: its quotation is not found on page {t["page"]} of {t["doc_id"]}')
            if t.get('quote2') and not found(t['doc_id'], t.get('quote2_page') or t['page'], t['quote2']):
                sys.exit(f'third-reading row {t["uid"]}: its second quotation is not found on its page')
            rows.append(dict({k: v for k, v in t.items() if k not in DROP + ('fit',)}, origin='third reader'))
            have.add(t['uid'])
            third_n += 1
    # Corrections made at the final check (data/rows/final_corrections.jsonl): the supervisor's decision on a finding of a
    # final-check lane or of the page-image check. Each line: uid, set {field: new value} or exclude true, evidence (words on
    # evidence_page of the row's document), reason, source. The prior row goes to the ledger; nothing is edited in place.
    fc, final_n = OUT + '/final_corrections.jsonl', 0
    if os.path.exists(fc):
        import re, unicodedata
        flat = lambda t: re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', unicodedata.normalize('NFC', t).replace('\u00a0', ' ').replace('\u00ad', ''))).strip()

        def on_page(doc, pg, words):
            text = open(f'{P}/data/given_text/{doc}.txt', encoding='utf-8').read()
            m = re.search(r'^===== page %d \[[^\]]+\] =====$' % pg, text, flags=re.M)
            nxt = re.search(r'^===== page %d \[' % (pg + 1), text, flags=re.M)
            body = text[m.start(): nxt.start() if nxt else len(text)] if m else ''
            return flat(words) in flat(body) or re.sub(r'\s+', ' ', words).strip() in re.sub(r'\s+', ' ', body)
        at = {r['uid']: i for i, r in enumerate(rows)}
        added_by_line = collections.defaultdict(set)      # uid -> tests an earlier line of this file added to the row
        for l in open(fc, encoding='utf-8'):
            if not l.strip():
                continue
            d = json.loads(l)
            if d['uid'] not in at:
                sys.exit(f'final correction {d["uid"]}: no such row on the table')
            row = rows[at[d['uid']]]
            if not on_page(row['doc_id'], d['evidence_page'], d['evidence']):
                sys.exit(f'final correction {d["uid"]}: its evidence is not on page {d["evidence_page"]} of {row["doc_id"]}')
            if d.get('grade_evidence') and not on_page(row['doc_id'], d.get('grade_evidence_page') or d['evidence_page'], d['grade_evidence']):
                sys.exit(f'final correction {d["uid"]}: its grade evidence is not on page {d.get("grade_evidence_page")} of {row["doc_id"]}')
            ch = d.get('set') or {}
            if 'quote' in ch and not on_page(row['doc_id'], ch.get('page', row['page']), ch['quote']):
                sys.exit(f'final correction {d["uid"]}: the new quotation is not on its page')
            if ch.get('quote2') and not on_page(row['doc_id'], ch.get('quote2_page', row.get('quote2_page') or row['page']), ch['quote2']):
                sys.exit(f'final correction {d["uid"]}: the new second quotation is not on its page')
            unknown = [k for k in ch if k not in row and k not in ('quote2', 'quote2_page', 'note', 'attribution')]
            if unknown:
                sys.exit(f'final correction {d["uid"]}: unknown fields {unknown}')
            if 'attribution' in ch and ch['attribution'] not in ('shown', 'not_shown', 'not_stated'):
                sys.exit(f'final correction {d["uid"]}: attribution {ch["attribution"]!r} is not shown, not_shown or not_stated')
            if 'tests' in ch and (not isinstance(ch['tests'], list) or any(t not in ('T1', 'T2', 'T3', 'T4', 'T5', 'T6') for t in ch['tests'])):
                sys.exit(f'final correction {d["uid"]}: tests {ch["tests"]!r} is not a list of T1 to T6')
            if 'grade' in ch and ch['grade'] not in ('A_funded', 'B_done', 'C_proposed', 'D_discussed'):
                sys.exit(f'final correction {d["uid"]}: grade {ch["grade"]!r}')
            # A withdrawal: a line that takes away a test an earlier line of this file had added. Then, unless the line sets them
            # itself, `attribution` goes when T3 is withdrawn (it exists only where T3 is listed), and tests_why keeps only the
            # clauses ("Tn: ...") of the tests the row still carries. Both are written to the ledger (derived, unset).
            derived, unset = {}, []
            if 'tests' in ch:
                withdrawn = (set(row['tests']) - set(ch['tests'])) & added_by_line[d['uid']]
                if withdrawn:
                    if 'T3' in withdrawn and 'attribution' in row and 'attribution' not in ch:
                        unset.append('attribution')
                    if 'tests_why' not in ch:
                        parts = [x.strip() for x in re.split(r'(?=\bT[1-6]: )', row.get('tests_why') or '') if x.strip()]
                        kept = ' '.join(x for x in parts if x[:2] in ch['tests'])
                        if kept != (row.get('tests_why') or ''):
                            derived['tests_why'] = kept
                added_by_line[d['uid']] |= set(ch['tests']) - set(row['tests'])
                added_by_line[d['uid']] -= set(row['tests']) - set(ch['tests'])
            if d.get('exclude'):
                excluded.append(dict(row, status='withdrawn at the final check', settled_by='supervisor', reason=d['reason'],
                                     evidence=d['evidence'], evidence_page=d['evidence_page']))
                rows[at[d['uid']]] = None
            else:
                led = dict(uid=d['uid'], item_id='X-' + d['uid'], prior=dict(row), changed=dict(ch, **derived), decision='final_correction', x3_lane='supervisor',
                           evidence=d['evidence'], evidence_page=d['evidence_page'], reason=d['reason'], source=d.get('source', ''))
                if derived or unset:
                    led.update(derived=sorted(derived), unset=unset)
                ledger.append(led)
                new = dict(dict(row, **ch), **derived)
                for k in unset:
                    new.pop(k, None)
                rows[at[d['uid']]] = dict(new, status='corrected at the final check', settled_by='supervisor',
                                          status_before_final=row.get('status_before_final') or row['status'])
            final_n += 1
        rows = [r for r in rows if r is not None]
    for name, data in (('rows_v2.jsonl', rows), ('rows_v2_excluded.jsonl', excluded), ('corrections_ledger.jsonl', ledger),
                       ('dispositions.jsonl', disp)):
        with open(f'{OUT}/{name}.tmp', 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(x, ensure_ascii=False) + '\n' for x in data)
        os.replace(f'{OUT}/{name}.tmp', f'{OUT}/{name}')
    per = collections.defaultdict(lambda: [0, 0])
    for d in disp:
        per[d['doc_id']][0] += 1
        per[d['doc_id']][1] += d['disposition'] == 'open'
    audited = {r['doc_id'] for r in csv.DictReader(open(OUT + '/x2_docs_audit.tsv', newline='', encoding='utf-8'), delimiter='\t')}
    with open(OUT + '/dispositions_docs.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['doc_id', 'items', 'open'])
        for d in sorted(audited):
            if per[d][1] == 0:
                w.writerow([d, per[d][0], 0])
    import io
    buf = io.StringIO(newline='')
    w = csv.DictWriter(buf, fieldnames=['lane', 'planted', 'caught', 'missed'], delimiter='\t')
    w.writeheader(); w.writerows(score)
    kp = P + '/data/keys/x3_score.tsv'
    old = open(kp, encoding='utf-8', newline='').read() if os.path.exists(kp) else None
    if old != buf.getvalue():                 # a key file of an earlier wave is rewritten only when its content changes
        with open(kp, 'w', newline='', encoding='utf-8') as f:
            f.write(buf.getvalue())
    dc = collections.Counter(d['disposition'] for d in disp)
    st = collections.Counter(r['status'] for r in rows)
    t = collections.Counter(x for r in rows for x in r['tests'])
    lines = [f'x3 lanes scored {len(score)}; not done {len(notdone)}; failing the check {len(bad)} {" ".join(bad)}',
             f'planted items {sum(s["planted"] for s in score)}: caught {sum(s["caught"] for s in score)}; MISSED {sum(s["missed"] for s in score)}'
             + ('; lanes that missed one: ' + ' '.join(f'{s["lane"]}({s["missed"]}/{s["planted"]})' for s in score if s['missed']) if any(s['missed'] for s in score) else ''),
             'dispositions: ' + ' · '.join(f'{k} {v}' for k, v in dc.most_common()),
             f'adjudicated rows {len(rows)}: ' + ' · '.join(f'{k} {v}' for k, v in st.most_common()),
             f'rows kept off the table {len(excluded)}; rows changed {len(ledger)}',
             'tests on adjudicated rows: ' + ' · '.join(f'{k} {t[k]}' for k in sorted(t)) + f' | rows with any test {sum(1 for r in rows if r["tests"])}',
             f'documents with every item disposed {sum(1 for d in audited if per[d][1] == 0)} of {len(audited)} audited',
             f'third-reading rows appended {third_n}; final corrections applied {final_n}']
    open(OUT + '/x3_summary.txt', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
