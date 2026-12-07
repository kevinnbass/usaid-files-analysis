#!/usr/bin/env python3
"""Build the table of distinct activities from waves c1 (consolidation) and c2 (audit of the merges).

Run:  python3 -I scripts/build_activities.py [--allow-unaudited]

For every c1 lane with DONE (its check re-run here): takes its activities; if its c2 lane is DONE (check re-run), scores the
c2 auditor on the rows moved on purpose (data/keys/c2_plants.jsonl) and applies its real findings: a member the auditor says
does not belong is taken out and becomes an activity of its own (`split_by_audit`): an unproven merge is not kept.
Pairs the consolidator was unsure of (maybe_same.tsv) and pairs the auditor says were plainly missed (should_merge.tsv) are
NOT merged here; they are written to data/rows/merge_review.tsv for the supervisor, whose decisions are read from
data/rows/merge_decisions.tsv (columns id_1, id_2, decision merge|keep, why) and applied on the next run.
Every derived field is computed from the member rows in data/rows/rows_v2.jsonl; none is typed:
  tests       for each test any member lists: the strongest grade among the members that list it, and those members
  grade       the strongest grade any member shows (A_funded > B_done > C_proposed > D_discussed)
  countries, counterparts, units, amounts, awards, documents   as the member rows print them
  sources     where each member's quotation stands: text layer, OCR of page image, video transcript, spreadsheet
Writes data/rows/activities.jsonl, data/rows/activities_summary.txt, data/keys/c2_score.tsv (only when its content changes).
Without --allow-unaudited it stops when a c1 lane has no finished c2 audit.

The additions of 2026-12-07 (docs/waves/INTEGRATION_BRIEF.md step 5; old script: build_activities.v1-20261207.py.txt), applied
before the supervisor's merge decisions so that a later decision can also join activities made here:
  wave c3 (scripts/score_c3.py: data/rows/c3_assignments.tsv, c3_new_activities.jsonl, c3_doubtful_pairs.tsv) placed every row
  that carries a test and was in no activity: `existing` adds the row to that activity (field members_added), `new` makes the
  activities c3_NN-aNNN (field added_in 2026-12-07; label, basis as the lane wrote them);
  wave c4 (scripts/score_c4.py: data/rows/c4_audited.tsv, c4_wrong_members.tsv, c4_should_merge.tsv) audited every activity that
  gained a row and every new activity of two or more rows: an added row the auditor says does not belong is not added; it becomes
  an activity of its own, c3_NN-sNNN (`split_by_audit`), and the pair goes to merge_review.tsv. The consolidator's doubtful pairs
  and the auditor's plainly missed pairs go there too. Without --allow-unaudited it stops while such an activity has no c4 audit.
A placed row withdrawn since (it is in rows_v2_excluded.jsonl, e.g. r1_34-001 at the closing steps) is no member of anything; the
summary counts it. Old script build_activities.v2-20261207.py.txt.
The summary ends with the count of rows that carry a test and are in no activity, or in more than one (both must be 0).
"""
import argparse, collections, csv, glob, json, os, re, subprocess, sys, unicodedata

P = '.'
C1 = './lanes_work/c1'
C2 = './lanes_work/c2'
OUT = P + '/data/rows'
ORDER = ['A_funded', 'B_done', 'C_proposed', 'D_discussed']
MARK = re.compile(r'^===== page (\d+) \[([^\]]+)\] =====$', re.M)


def norm(s):
    s = unicodedata.normalize('NFC', s).replace(' ', ' ').replace('­', '')
    return re.sub(r'\s+', ' ', s).strip()


_pages = {}


def quote_source(doc, page, quote):
    """Which given text of the page carries the quotation: prefers the text layer when both do."""
    if doc not in _pages:
        text = open(f'{P}/data/given_text/{doc}.txt', encoding='utf-8').read()
        marks = list(MARK.finditer(text))
        d = collections.defaultdict(list)
        for i, m in enumerate(marks):
            body = text[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
            d[int(m.group(1))].append((m.group(2), norm(body)))
        _pages[doc] = d
    q = norm(quote)
    hits = [lab for lab, body in _pages[doc].get(page, []) if q in body]
    if not hits:
        return 'spans text layer and OCR' if q in ' '.join(b for _, b in _pages[doc].get(page, [])) else 'NOT FOUND'
    for pref in ('text layer', 'spreadsheet sheet', 'machine transcript of video segment', 'OCR of page image'):
        if pref in hits:
            return pref
    return hits[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--allow-unaudited', action='store_true')
    a = ap.parse_args()
    rows = {}
    for l in open(OUT + '/rows_v2.jsonl', encoding='utf-8'):
        r = json.loads(l); rows[r['uid']] = r
    key = collections.defaultdict(dict)
    if os.path.exists(P + '/data/keys/c2_plants.jsonl'):
        for l in open(P + '/data/keys/c2_plants.jsonl', encoding='utf-8'):
            k = json.loads(l); key[k['c2_lane']][k['uid']] = k
    acts, score, review, unaudited, notdone = [], [], [], [], []
    for F1 in sorted(glob.glob(C1 + '/c1_[0-9][0-9]')):
        l1 = os.path.basename(F1)
        if not os.path.exists(F1 + '/DONE'):
            notdone.append(l1); continue
        c = subprocess.run([sys.executable, '-I', P + '/scripts/check_consolidate.py', F1], capture_output=True, text=True)
        if c.returncode != 0:
            notdone.append(l1 + '(check fails)'); continue
        mine = collections.OrderedDict()
        for l in open(F1 + '/activities.jsonl', encoding='utf-8'):
            if l.strip():
                x = json.loads(l)
                mine[x['aid']] = dict(id=f'{l1}-{x["aid"]}', label=x['label'], members=list(x['members']), basis=x['basis'],
                                      umbrella_of=[f'{l1}-{u}' for u in x['umbrella_of']], merge_status='as consolidated' if len(x['members']) > 1 else 'single row')
        for r in csv.DictReader(open(F1 + '/maybe_same.tsv', newline='', encoding='utf-8'), delimiter='\t'):
            review.append(dict(id_1=f'{l1}-{r["aid_1"]}', id_2=f'{l1}-{r["aid_2"]}', raised_by='consolidator (unsure)', words=r['why_unsure']))
        l2 = 'c2_' + l1[3:]
        F2 = f'{C2}/{l2}'
        audited = False
        if os.path.exists(F2 + '/DONE'):
            c = subprocess.run([sys.executable, '-I', P + '/scripts/check_mergeaudit.py', F2], capture_output=True, text=True)
            audited = c.returncode == 0
        if not audited:
            unaudited.append(l1)
        else:
            s = collections.Counter()
            fs = {}
            for l in open(F2 + '/findings.jsonl', encoding='utf-8'):
                if l.strip():
                    f = json.loads(l); fs[f['aid']] = f
            for uid, k in key[l2].items():
                s['planted'] += 1
                f = fs.get(k['planted_aid'])
                s['caught' if f and any(x['uid'] == uid for x in f['wrong_members']) else 'missed'] += 1
            score.append(dict(lane=l2, planted=s['planted'], caught=s['caught'], missed=s['missed']))
            n = 0
            for aid, f in fs.items():
                for x in f['wrong_members']:
                    if x['uid'] in key[l2]:
                        continue                      # a row the supervisor moved: its true activity already holds it
                    if aid in mine and x['uid'] in mine[aid]['members'] and len(mine[aid]['members']) > 1:
                        mine[aid]['members'].remove(x['uid'])
                        mine[aid]['merge_status'] = 'as consolidated, less members split by audit'
                        n += 1
                        mine[f'split{n:03d}'] = dict(id=f'{l1}-s{n:03d}', label=rows[x['uid']]['what'][:90], members=[x['uid']], basis='',
                                                     umbrella_of=[], merge_status='split_by_audit', split_from=f'{l1}-{aid}', split_why=x['why'])
                        review.append(dict(id_1=f'{l1}-{aid}', id_2=f'{l1}-s{n:03d}', raised_by='auditor split (duplicate_suspected)', words=x['why']))
                if f['label_ok'] == 'no' and aid in mine:
                    mine[aid]['label_flag'] = 'auditor: label does not fit'
            for r in csv.DictReader(open(F2 + '/should_merge.tsv', newline='', encoding='utf-8'), delimiter='\t'):
                review.append(dict(id_1=f'{l1}-{r["aid_1"]}', id_2=f'{l1}-{r["aid_2"]}', raised_by='auditor (plainly missed)', words=r['shared_words']))
        acts += list(mine.values())
    if (unaudited or notdone) and not a.allow_unaudited:
        sys.exit(f'not finished: c1 lanes not done {notdone}; c1 lanes without a finished c2 audit {unaudited}')
    # ---- the additions of 2026-12-07: waves c3 (placing of added rows) and c4 (audit of that placing)
    add_lines = []
    if os.path.exists(OUT + '/c3_assignments.tsv'):
        def tsvr(p):
            return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t')) if os.path.exists(p) else []
        assign = tsvr(OUT + '/c3_assignments.tsv')
        news = [json.loads(l) for l in open(OUT + '/c3_new_activities.jsonl', encoding='utf-8') if l.strip()]
        audited_c4 = {r['aid'] for r in tsvr(OUT + '/c4_audited.tsv')}
        wrong_c4 = {(r['aid'], r['uid']): r for r in tsvr(OUT + '/c4_wrong_members.tsv')}
        cur = {x['id']: x for x in acts}
        splits = collections.Counter()
        unaudited_add = []

        def split_out(lane, aid, uid, why):
            splits[lane] += 1
            sid = f'{lane}-s{splits[lane]:03d}'
            acts.append(dict(id=sid, label=rows[uid]['what'][:90], members=[uid], basis='', umbrella_of=[], merge_status='split_by_audit',
                             split_from=aid, split_why=why, added_in='2026-12-07'))
            review.append(dict(id_1=aid, id_2=sid, raised_by='auditor of additions split (duplicate_suspected)', words=why))
        n_existing = n_new_rows = n_gone = 0
        for g in assign:
            if g['answer'] != 'existing':
                continue
            if g['uid'] not in rows:                 # a placed row withdrawn since (rows_v2_excluded.jsonl): it is no member
                n_gone += 1
                continue
            if g['activity_id'] not in cur:
                sys.exit(f'c3 placed {g["uid"]} into {g["activity_id"]}, which is not an activity')
            if g['activity_id'] not in audited_c4:
                unaudited_add.append(g['activity_id'])
            w = wrong_c4.get((g['activity_id'], g['uid']))
            if w:
                split_out(g['lane'], g['activity_id'], g['uid'], w['why'])
                continue
            x = cur[g['activity_id']]
            x['members'].append(g['uid'])
            x.setdefault('members_added', []).append(g['uid'])
            n_existing += 1
        for n in news:
            n_gone += sum(1 for u in n['members'] if u not in rows)
            n = dict(n, members=[u for u in n['members'] if u in rows])
            if not n['members']:
                continue
            if len(n['members']) >= 2 and n['id'] not in audited_c4:
                unaudited_add.append(n['id'])
            keep = [u for u in n['members'] if (n['id'], u) not in wrong_c4]
            x = dict(id=n['id'], label=n['label'], members=keep, basis=n['basis'], umbrella_of=[],
                     merge_status='as consolidated' if len(keep) > 1 else 'single row', added_in='2026-12-07')
            if len(keep) < len(n['members']):
                x['merge_status'] = ('as consolidated, less members split by audit' if len(keep) > 1 else 'single row, others split by audit')
            acts.append(x)
            n_new_rows += len(keep)
            for u in n['members']:
                if u not in keep:
                    split_out(n['lane'], n['id'], u, wrong_c4[(n['id'], u)]['why'])
        for r in tsvr(OUT + '/c3_doubtful_pairs.tsv'):
            review.append(dict(id_1=r['id_1'], id_2=r['id_2'], raised_by='consolidator of additions (unsure)', words=r['why']))
        for r in tsvr(OUT + '/c4_should_merge.tsv'):
            review.append(dict(id_1=r['aid_1'], id_2=r['aid_2'], raised_by='auditor of additions (plainly missed)', words=r['shared_words']))
        add_lines.append(f'additions of 2026-12-07: rows placed into existing activities {n_existing}; new activities {len(news)} from {n_new_rows} rows; '
                         f'split out by the c4 audit {sum(splits.values())}; placed rows withdrawn since {n_gone}; c3 activities without a finished c4 audit {len(set(unaudited_add))}'
                         + (f' ({sorted(set(unaudited_add))[0]})' if unaudited_add else ''))
        if unaudited_add and not a.allow_unaudited:
            sys.exit(f'not finished: c3 activities without a finished c4 audit {len(set(unaudited_add))} ({sorted(set(unaudited_add))[0]})')
    # the supervisor's merge decisions
    by_id = {x['id']: x for x in acts}
    decided = {}
    dp = OUT + '/merge_decisions.tsv'
    if os.path.exists(dp):
        for r in csv.DictReader(open(dp, newline='', encoding='utf-8'), delimiter='\t'):
            decided[frozenset((r['id_1'], r['id_2']))] = r
            if r['decision'] == 'merge' and r['id_1'] in by_id and r['id_2'] in by_id and r['id_1'] != r['id_2']:
                keep, gone = by_id[r['id_1']], by_id[r['id_2']]
                keep['members'] += gone['members']
                keep['umbrella_of'] = [u for u in keep['umbrella_of'] + gone['umbrella_of'] if u not in (keep['id'], gone['id'])]
                keep['merge_status'] = 'merged by the supervisor'
                keep['basis'] = (keep['basis'] + ' | supervisor: ' + r['why']).strip(' |')
                gone['members'] = []
                by_id[gone['id']] = keep
    acts = [x for x in acts if x['members']]
    # a pair naming an activity left with no row that carries a test (its rows lost their tests at the final check) is no pair to
    # decide: it is left out of merge_review.tsv and counted (c1_06-a070, closing steps of 2026-12-07)
    alive = {x['id'] for x in acts if any(u in rows and rows[u]['tests'] for u in x['members'])}
    live = lambda i: i in by_id and by_id[i]['id'] in alive
    n_dead_pairs = sum(1 for r in review if not (live(r['id_1']) and live(r['id_2'])))
    review = [r for r in review if live(r['id_1']) and live(r['id_2'])]
    with open(OUT + '/merge_review.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['id_1', 'id_2', 'raised_by', 'words', 'decision'])
        for r in review:
            d = decided.get(frozenset((r['id_1'], r['id_2'])))
            w.writerow([r['id_1'], r['id_2'], r['raised_by'], r['words'], d['decision'] if d else ''])
    # derived fields
    # labels corrected after the label check (data/rows/label_corrections.tsv: activity_id, label, why, source)
    relabel = {}
    lc = OUT + '/label_corrections.tsv'
    if os.path.exists(lc):
        relabel = {r['activity_id']: r['label'] for r in csv.DictReader(open(lc, newline='', encoding='utf-8'), delimiter='\t')}
    out, missing = [], 0
    for x in acts:
        missing += sum(1 for u in x['members'] if u not in rows)
        # a member row that no longer carries a test (removed at the final check) is evidence for nothing drawn: it leaves the
        # activity (the row itself stays in rows_v2.jsonl), and an activity left without members is not listed
        x['members'] = [u for u in x['members'] if u in rows and rows[u]['tests']]
        ms = [rows[u] for u in x['members']]
        if not ms:
            continue
        tests = {}
        for t in ('T1', 'T2', 'T3', 'T4', 'T5', 'T6'):
            with_t = [r for r in ms if t in r['tests']]
            if with_t:
                g = min((r['grade'] for r in with_t), key=ORDER.index)
                tests[t] = dict(grade=g, rows_at_grade=[r['uid'] for r in with_t if r['grade'] == g], rows=len(with_t))
        cs = collections.Counter(c.strip() for r in ms for c in (r.get('country') or '').split(';') if c.strip())
        x.update(
            rows=len(ms), documents=sorted({r['doc_id'] for r in ms}), tests=tests,
            grade=min((r['grade'] for r in ms), key=ORDER.index) if ms else '',
            grades=dict(collections.Counter(r['grade'] for r in ms)),
            countries=[c for c, _ in cs.most_common()],
            counterparts=[c for c, _ in collections.Counter(r['counterpart'].strip() for r in ms if r['counterpart'].strip()).most_common(8)],
            units=[c for c, _ in collections.Counter(r['usaid_unit'].strip() for r in ms if r['usaid_unit'].strip()).most_common(6)],
            activity_codes=dict(collections.Counter(r['activity'] for r in ms)),
            amounts=sorted({(r['amount_printed'].strip(), r['uid']) for r in ms if r['amount_printed'].strip()}),
            awards=sorted({r['award_printed'].strip() for r in ms if r['award_printed'].strip()}),
            attribution=dict(collections.Counter(r.get('attribution', '') for r in ms if 'T3' in r['tests'])),
            sources=dict(collections.Counter(quote_source(r['doc_id'], r['page'], r['quote']) for r in ms)),
            statuses=dict(collections.Counter(r['status'] for r in ms)))
        if x['id'] in relabel:          # a label corrected after the label check: the consolidation lane's label is kept beside it
            x['label_before'], x['label'] = x['label'], relabel[x['id']]
        out.append(x)
    with open(OUT + '/activities.jsonl.tmp', 'w', encoding='utf-8') as f:
        f.writelines(json.dumps(x, ensure_ascii=False) + '\n' for x in out)
    os.replace(OUT + '/activities.jsonl.tmp', OUT + '/activities.jsonl')
    import io
    buf = io.StringIO(newline='')
    w = csv.DictWriter(buf, fieldnames=['lane', 'planted', 'caught', 'missed'], delimiter='\t')
    w.writeheader(); w.writerows(score)
    kp = P + '/data/keys/c2_score.tsv'
    if (open(kp, encoding='utf-8', newline='').read() if os.path.exists(kp) else None) != buf.getvalue():   # an earlier wave's key file
        with open(kp, 'w', newline='', encoding='utf-8') as f:                                                # changes only with its content
            f.write(buf.getvalue())
    sizes = collections.Counter('1' if x['rows'] == 1 else '2-5' if x['rows'] <= 5 else '6-20' if x['rows'] <= 20 else '>20' for x in out)
    tg = collections.Counter((t, v['grade']) for x in out for t, v in x['tests'].items())
    lines = [f'c1 lanes used {len(set(x["id"].split("-")[0] for x in out if x["id"].startswith("c1_")))}; not done {notdone}; without a finished c2 audit {unaudited}',
             f'c2 planted moves {sum(s["planted"] for s in score)}: caught {sum(s["caught"] for s in score)}; MISSED {sum(s["missed"] for s in score)}'
             + (' in ' + ' '.join(f'{s["lane"]}({s["missed"]}/{s["planted"]})' for s in score if s['missed']) if any(s['missed'] for s in score) else ''),
             f'activities {len(out)} from {sum(x["rows"] for x in out)} rows (member uids not in rows_v2: {missing}); by size: '
             + ' · '.join(f'{k} rows: {sizes[k]}' for k in ('1', '2-5', '6-20', '>20')),
             'merge status: ' + ' · '.join(f'{k} {v}' for k, v in collections.Counter(x['merge_status'] for x in out).most_common()),
             f'pairs for the supervisor to review {len(review)} (decided {sum(1 for r in review if frozenset((r["id_1"], r["id_2"])) in decided)})'
             + (f'; pairs naming an activity with no row carrying a test, left out: {n_dead_pairs}' if n_dead_pairs else ''),
             'activities per test and strongest grade: ' + ' · '.join(f'{t}/{g} {tg[(t, g)]}' for t in ('T1', 'T2', 'T3', 'T4', 'T5', 'T6') for g in ORDER if tg[(t, g)]),
             'activities per test: ' + ' · '.join(f'{t} {sum(1 for x in out if t in x["tests"])}' for t in ('T1', 'T2', 'T3', 'T4', 'T5', 'T6')),
             'where member quotations stand: ' + ' · '.join(f'{k} {v}' for k, v in collections.Counter(s for x in out for s, n in x['sources'].items() for _ in range(n)).most_common())]
    lines += add_lines
    member_n = collections.Counter(u for x in out for u in x['members'])
    tested = {u for u, r in rows.items() if r['tests']}
    lines.append(f'rows with a test {len(tested)}: in no activity {len(tested - set(member_n))}; in more than one {sum(1 for v in member_n.values() if v > 1)}')
    open(OUT + '/activities_summary.txt', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
