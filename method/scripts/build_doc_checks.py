#!/usr/bin/env python3
"""Per document: were the later checks done for every row of it that carries a test? (evidence for the gap matrix)

Run:  python3 -I scripts/build_doc_checks.py

Writes data/rows/doc_checks.tsv, one line per document of usaid.gov's listing:
  activities_built  `ok` when every row of the document with a test is a member of exactly one activity (data/rows/activities.jsonl)
  page_or_audio     `ok` when every such row whose quotation stands only in OCR text was found word for word on the page image
                    (data/rows/ocr_quote_checks.tsv, wave v1; a quotation replaced at the final check needs a line in
                    data/rows/ocr_quote_checks_supervisor.tsv; or data/rows/ocr_quote_checks_additions.tsv, wave v2, whose line
                    names the field and the sha256 of the very words it checked), and every such row resting on a video transcript
                    agrees with a second transcription (data/rows/transcript_quote_checks.tsv). Since the additions of 2026-12-07
                    a second quotation (quote2) set or changed after data/rows/rows_v2.before-additions-20261207.jsonl (or on a row
                    added since) that stands
                    only in OCR text needs the same (wave v2), and only a replaced `quote` (not quote2) voids a wave-v1 check.
                    Since 2026-12-08 EVERY second quotation that stands only in OCR text needs it, whenever it was set (wave v3,
                    data/rows/ocr_quote_checks_quote2.tsv: 29 that waves v1 and v2 had not taken, found by the independent check
                    of the READMEs)
  label_check       `ok` when the catalogue label of every activity with a row in the document was judged by a label-check lane
                    (data/rows/labelcheck_results.tsv, wave l1b, or wave l3 for the activities made from the additions of
                    2026-12-07) and every verdict other than `faithful` has a written disposition (data/rows/labelcheck_dispositions.tsv)
  final_check       `ok` when every activity-and-test pair that has a row in the document was judged by a final-check lane as a
                    real item (data/rows/actcheck_results.tsv) and every verdict other than `stands` has a written disposition
                    (data/rows/actcheck_dispositions.tsv, column item); or, for a pair that exists only because of rows added on
                    2026-12-07, when data/rows/activity_fit.tsv gives it a fit (plain, strained or split) whose `source` begins
                    `added rows:` (scripts/build_fit.py: the fit of each added row by the readers who judged it, doubt waves u1,
                    u1b, u2 and follow-up in data/rows/doubt_fit.tsv, third reading audits r1a and r2 in
                    data/rows/third_reading_accepted.jsonl)
A document with no row carrying a test is `ok: no row with a test` in those four. Anything else starts with `pending`.

Three checks added by the gap inventory of 2026-12-07 (scripts/gap_inventory_20261207.py), judged for every document:
  doubts_decided    `ok` when every test the first reader marked unclear on a row of the document (and that the row does not carry)
                    was judged against the page by two separate lanes (data/rows/doubt_results.tsv, wave u1; the pairs are frozen
                    in data/rows/doubt_pairs.tsv when the wave is built) and every pair a lane called `shown` has a written
                    disposition (data/rows/doubt_dispositions.tsv: uid, test)
  third_reading     `ok` when a third reader read every page of the document for passages that meet a test and stand in no row
                    (data/rows/third_reading_docs.tsv: doc_id, done=yes; wave r1) and every row it proposed has a written
                    disposition (data/rows/third_reading_rows.jsonl, third_reading_dispositions.tsv: uid)
  image_pages       `ok` when every page of the document whose embedded image the OCR service declined (data/record/ocr_declined.tsv)
                    was read from its page image by a lane (data/rows/image_pages_read.tsv: doc_id, page)
One check added at the closing steps of 2026-12-07 (docs/waves/CLOSING_ROUND3_struck_text.md; old script build_doc_checks.v3-20261207.py.txt):
  struck_text       `ok` when the document has a line in data/rows/struck_text_docs.tsv (scripts/check_struck_text.py: every kept row's
                    quotations compared with the words the document shows struck through) and every hit on its rows
                    (data/rows/struck_text_hits.tsv) has a decision: a line (uid, field) in data/rows/struck_text_decisions.tsv (the
                    supervisor's) or in data/rows/struck_text_corrections.tsv (corrections the closing brief itself orders)
"""
import collections, csv, hashlib, json, os, runpy

P = '.'
R = P + '/data/rows'


def tsv(path):
    return list(csv.DictReader(open(path, newline='', encoding='utf-8'), delimiter='\t')) if os.path.exists(path) else []


def main():
    qs = runpy.run_path(P + '/scripts/build_activities.py', run_name='lib')['quote_source']
    rows = [json.loads(l) for l in open(R + '/rows_v2.jsonl', encoding='utf-8')]
    acts = [json.loads(l) for l in open(R + '/activities.jsonl', encoding='utf-8')]
    member = collections.Counter(u for x in acts for u in x['members'])
    act_of = {u: x for x in acts for u in x['members']}
    ocr = {r['uid']: r['verdict'] for r in tsv(R + '/ocr_quote_checks.tsv')}
    ocr_sup = {r['uid']: r['verdict'] for r in tsv(R + '/ocr_quote_checks_supervisor.tsv')}
    requoted = set()                              # a replaced quotation voids the wave-v1 check of it (quote2 has its own check)
    if os.path.exists(R + '/corrections_ledger.jsonl'):
        for l in open(R + '/corrections_ledger.jsonl', encoding='utf-8'):
            d = json.loads(l)
            if d.get('decision') == 'final_correction' and 'quote' in d['changed']:
                requoted.add(d['uid'])
    sha16 = lambda t: hashlib.sha256((t or '').encode('utf-8')).hexdigest()[:16]
    v2 = {(r['uid'], r['field'], r['text_sha16']): r['verdict'] for r in tsv(R + '/ocr_quote_checks_additions.tsv') + tsv(R + '/ocr_quote_checks_quote2.tsv')}
    q2_before = {}
    bp = R + '/rows_v2.before-additions-20261207.jsonl'
    if os.path.exists(bp):
        for l in open(bp, encoding='utf-8'):
            r = json.loads(l); q2_before[r['uid']] = r.get('quote2') or ''
    added_fit = {(r['activity_id'], r['test']) for r in tsv(R + '/activity_fit.tsv')
                 if r['source'].startswith('added rows:') and r['fit'] in ('plain', 'strained', 'split')}
    audio = {r['uid']: r['verdict'] for r in tsv(R + '/transcript_quote_checks.tsv')}
    judged = {}                                   # where two lanes judged a pair, the one with an objection is the one to dispose
    for r in tsv(R + '/actcheck_results.tsv'):
        k = (r['activity_id'], r['test'])
        if not r['planted'] and (k not in judged or (r['verdict'] != 'stands' and judged[k]['verdict'] == 'stands')):
            judged[k] = r
    disposed = {r['item'] for r in tsv(R + '/actcheck_dispositions.tsv')}
    labels = {r['activity_id']: r for r in tsv(R + '/labelcheck_results.tsv') if r['wave'] == 'l1b' and not r['planted']}
    labels.update({r['activity_id']: r for r in tsv(R + '/labelcheck_results.tsv') if r['wave'] == 'l3' and not r['planted']})
    label_disposed = {r['item'] for r in tsv(R + '/labelcheck_dispositions.tsv')}
    by_doc = collections.defaultdict(list)
    for r in rows:
        if r['tests']:
            by_doc[r['doc_id']].append(r)
    # --- the three checks of 2026-12-07
    def lst(v):
        return json.loads(v) if isinstance(v, str) and v else (v or [])
    if os.path.exists(R + '/doubt_pairs.tsv'):
        doubt = [(r['uid'], r['doc_id'], r['test']) for r in tsv(R + '/doubt_pairs.tsv')]
    else:
        doubt = [(r['uid'], r['doc_id'], t) for r in rows for t in lst(r.get('tests_unclear')) if t not in lst(r['tests'])]
    doubt_by_doc = collections.defaultdict(list)
    for u, dd, t in doubt:
        doubt_by_doc[dd].append((u, t))
    d_lanes, d_shown = collections.defaultdict(set), set()
    for r in tsv(R + '/doubt_results.tsv'):
        if not r['planted']:
            d_lanes[(r['uid'], r['test'])].add(r['lane'])
            if r['verdict'] == 'shown':
                d_shown.add((r['uid'], r['test']))
    d_disp = {(r['uid'], r['test']) for r in tsv(R + '/doubt_dispositions.tsv')}
    third = {r['doc_id']: r for r in tsv(R + '/third_reading_docs.tsv') if r.get('done') == 'yes'}
    third_rows = collections.defaultdict(list)
    if os.path.exists(R + '/third_reading_rows.jsonl'):
        for l in open(R + '/third_reading_rows.jsonl', encoding='utf-8'):
            x = json.loads(l)
            third_rows[x['doc_id']].append(x['uid'])
    third_disp = {r['uid'] for r in tsv(R + '/third_reading_dispositions.tsv')}
    name_to_id = {os.path.basename(r['path']): r['id'] for r in tsv(P + '/data/record/verification.tsv')}
    declined = collections.defaultdict(set)
    for r in tsv(P + '/data/record/ocr_declined.tsv'):
        declined[name_to_id[r['filename']]].add(str(r['page']))
    st_docs = {r['doc_id'] for r in tsv(R + '/struck_text_docs.tsv')}
    st_hits = collections.defaultdict(list)
    for r in tsv(R + '/struck_text_hits.tsv'):
        st_hits[r['doc_id']].append((r['uid'], r['field']))
    st_dec = {(r['uid'], r['field']) for r in tsv(R + '/struck_text_decisions.tsv') + tsv(R + '/struck_text_corrections.tsv') if r.get('decision')}
    image_read = collections.defaultdict(set)
    for r in tsv(R + '/image_pages_read.tsv'):
        image_read[r['doc_id']].add(str(r['page']))

    def later(doc):
        ps = doubt_by_doc.get(doc, [])
        once = [k for k in ps if len(d_lanes.get(k, ())) < 2]
        open_ = [k for k in ps if k in d_shown and k not in d_disp]
        dd = ((f'ok: {len(ps)} doubts judged twice' if ps else 'ok: no doubt recorded') if not once and not open_ else
              f'pending: {len(once)} doubts not judged by two lanes, {len(open_)} called shown without a disposition ({(once or open_)[0][0]} {(once or open_)[0][1]})')
        und = [u for u in third_rows.get(doc, []) if u not in third_disp]
        tr = (f'ok: read, {len(third_rows.get(doc, []))} rows proposed' if doc in third and not und else
              ('pending: no third reading' if doc not in third else f'pending: {len(und)} proposed rows without a disposition ({und[0]})'))
        need = declined.get(doc, set())
        left = sorted(need - image_read.get(doc, set()), key=int)
        im = ('ok: none needed' if not need else f'ok: {len(need)} page images read') if not left else f'pending: {len(left)} page images not read (page {left[0]})'
        st = (f'ok: swept, {len(st_hits.get(doc, []))} hits decided' if doc in st_docs and not [k for k in st_hits.get(doc, []) if k not in st_dec] else
              ('pending: not swept for struck text' if doc not in st_docs else
               f'pending: {len([k for k in st_hits.get(doc, []) if k not in st_dec])} struck-text hits without a decision'))
        return dict(doubts_decided=dd, third_reading=tr, image_pages=im, struck_text=st)

    out = []
    for d in tsv(P + '/data/record/official_listing.tsv'):
        rs = by_doc.get(d['id'], [])
        if not rs:
            out.append(dict(doc_id=d['id'], activities_built='ok: no row with a test', page_or_audio='ok: no row with a test', final_check='ok: no row with a test',
                            label_check='ok: no row with a test', **later(d['id'])))
            continue
        bad = [r['uid'] for r in rs if member[r['uid']] != 1]
        a = 'ok' if not bad else f'pending: {len(bad)} rows not in exactly one activity ({bad[0]})'
        need, miss = 0, []
        for r in rs:
            src = qs(r['doc_id'], r['page'], r['quote'])
            if src in ('OCR of page image', 'spans text layer and OCR'):
                need += 1
                good = ocr_sup.get(r['uid']) == 'exact' or (ocr.get(r['uid']) == 'exact' and r['uid'] not in requoted) \
                    or v2.get((r['uid'], 'quote', sha16(r['quote']))) == 'exact'
                if not good:
                    miss.append(r['uid'])
            elif src.startswith('machine transcript'):
                need += 1
                if audio.get(r['uid']) != 'agrees':
                    miss.append(r['uid'])
            q2 = r.get('quote2') or ''
            if q2 and \
                    qs(r['doc_id'], int(r.get('quote2_page') or r['page']), q2) in ('OCR of page image', 'spans text layer and OCR'):
                need += 1
                if v2.get((r['uid'], 'quote2', sha16(q2))) != 'exact':
                    miss.append(r['uid'] + ' quote2')
        p = (f'ok: {need} quotations checked' if need else 'ok: none needed') if not miss else f'pending: {len(miss)} quotations ({miss[0]})'
        pairs = {(act_of[r['uid']]['id'], t) for r in rs if r['uid'] in act_of for t in r['tests'] if t in act_of[r['uid']]['tests']}
        unj = sorted(k for k in pairs if k not in judged and k not in added_fit)
        open_ = sorted(judged[k]['item'] for k in pairs if k in judged and judged[k]['verdict'] != 'stands' and judged[k]['item'] not in disposed)
        f = (f'ok: {len(pairs)} pairs judged' if not unj and not open_ else
             f'pending: {len(unj)} pairs not judged, {len(open_)} findings without a disposition' + (f' ({unj[0][0]} {unj[0][1]})' if unj else f' ({open_[0]})'))
        ids = {act_of[r['uid']]['id'] for r in rs if r['uid'] in act_of}
        lb = sorted(i for i in ids if i not in labels or (labels[i]['verdict'] != 'faithful' and labels[i]['item'] not in label_disposed))
        out.append(dict(doc_id=d['id'], activities_built=a, page_or_audio=p, final_check=f,
                        label_check=f'ok: {len(ids)} labels judged' if not lb else f'pending: {len(lb)} labels not judged or not disposed ({lb[0]})',
                        **later(d['id'])))
    with open(R + '/doc_checks.tsv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['doc_id', 'activities_built', 'page_or_audio', 'final_check', 'label_check', 'doubts_decided', 'third_reading', 'image_pages', 'struck_text'], delimiter='\t')
        w.writeheader(); w.writerows(out)
    for k in ('activities_built', 'page_or_audio', 'final_check', 'label_check', 'doubts_decided', 'third_reading', 'image_pages', 'struck_text'):
        c = collections.Counter(o[k].split(':')[0] for o in out)
        print(f'{k}: ' + ' · '.join(f'{a} {n}' for a, n in c.most_common()))


if __name__ == '__main__':
    main()
