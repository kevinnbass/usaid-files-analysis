#!/usr/bin/env python3
"""Machine check of a reading lane's hand-in (contract lanes/COMMON_extract_v1.md).

Run inside a lane folder:  python3 -I given/check_rows.py        (or: python3 -I scripts/check_rows.py <lane folder>)

Checks every row of rows.jsonl (shape, codes, and that each quotation stands, after collapsing white space, on the page it
names in given/docs/<doc_id>.txt) and that docs.tsv has one line per given document with the right row count.
Prints each failure and a last line `CHECK PASS` or `CHECK FAIL <n>`; exit 0 or 1. Changes nothing.
"""
import csv, json, os, re, sys, unicodedata

ACTIVITY = {'media_development', 'fact_checking', 'media_literacy', 'counter_messaging', 'paid_promotion', 'platform_request',
            'platform_policy_engagement', 'speech_monitoring', 'research_analysis', 'political_actor_support', 'election_support',
            'civil_society_support', 'law_or_regulation_support', 'internal_coordination', 'interagency_coordination',
            'usaid_image_campaign', 'congress_or_us_public', 'other'}
GRADE = {'A_funded', 'B_done', 'C_proposed', 'D_discussed'}
TESTS = {'T1', 'T2', 'T3', 'T4', 'T5', 'T6'}
ACTOR = {'usaid', 'usaid_funded', 'usaid_with_usg'}
CTYPE = {'implementer_or_grantee', 'platform_company', 'us_agency', 'foreign_government', 'multilateral_or_donor',
         'research_or_university', 'media_outlet', 'other', ''}
ATTR = {'shown', 'not_shown', 'not_stated'}
STATUS = {'final', 'draft', 'unknown'}
CONF = {'high', 'medium', 'low'}
FIELDS = ['doc_id', 'page', 'quote', 'what', 'actor', 'usaid_unit', 'counterpart', 'counterpart_type', 'country', 'activity', 'grade',
          'tests', 'tests_why', 'tests_unclear', 'amount_printed', 'award_printed', 'period_printed', 'doc_status', 'confidence', 'note']
MARK = re.compile(r'^===== page (\d+) \[[^\]]+\] =====$', re.M)


def norm(s):
    s = unicodedata.normalize('NFC', s).replace(' ', ' ').replace('­', '')
    return re.sub(r'\s+', ' ', s).strip()


def load_pages(path):
    """page number -> all text given for that page (text layer and OCR together), white space collapsed."""
    text = open(path, encoding='utf-8').read()
    pages, marks = {}, list(MARK.finditer(text))
    for i, m in enumerate(marks):
        body = text[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
        n = int(m.group(1))
        pages[n] = (pages.get(n, '') + ' ' + norm(body)).strip()
    return pages


def main():
    lane = sys.argv[1] if len(sys.argv) > 1 else '.'
    fails = []
    index = list(csv.DictReader(open(os.path.join(lane, 'given/docs_index.tsv'), newline='', encoding='utf-8'), delimiter='\t'))
    pages = {d['doc_id']: load_pages(os.path.join(lane, 'given/docs', d['file'])) for d in index}
    counts = {d['doc_id']: 0 for d in index}
    rows_path = os.path.join(lane, 'rows.jsonl')
    n_rows = 0
    if os.path.exists(rows_path):
        for ln, line in enumerate(open(rows_path, encoding='utf-8'), 1):
            if not line.strip():
                continue
            n_rows += 1
            where = f'rows.jsonl line {ln}'
            try:
                r = json.loads(line)
            except ValueError as e:
                fails.append(f'{where}: not JSON ({e})')
                continue
            miss = [f for f in FIELDS if f not in r]
            if miss:
                fails.append(f'{where}: missing fields {miss}')
                continue
            d = r['doc_id']
            if d not in pages:
                fails.append(f'{where}: doc_id {d!r} is not one of your documents')
                continue
            counts[d] += 1
            for pf, qf in (('page', 'quote'), ('quote2_page', 'quote2')):
                q = r.get(qf)
                if qf == 'quote2' and not q:
                    continue
                p = r.get(pf)
                if not isinstance(p, int) or p not in pages[d]:
                    fails.append(f'{where}: {pf} {p!r} is not a page of {d} given to you')
                    continue
                if not isinstance(q, str) or not (40 <= len(q) <= 600):
                    fails.append(f'{where}: {qf} must be 40 to 600 characters (is {len(q) if isinstance(q, str) else "not text"})')
                    continue
                if norm(q) not in pages[d][p]:
                    hit = [n for n, t in pages[d].items() if norm(q) in t]
                    fails.append(f'{where}: {qf} is not on page {p} of {d}' + (f' (it is on page {hit[0]})' if hit else
                                 ' or any page: copy one continuous span exactly'))
            for f, allowed in (('activity', ACTIVITY), ('grade', GRADE), ('actor', ACTOR), ('counterpart_type', CTYPE),
                               ('doc_status', STATUS), ('confidence', CONF)):
                if r[f] not in allowed:
                    fails.append(f'{where}: {f} {r[f]!r} is not an allowed code')
            for f in ('tests', 'tests_unclear'):
                if not isinstance(r[f], list) or not set(r[f]) <= TESTS:
                    fails.append(f'{where}: {f} must be a list of codes from T1..T6')
            if isinstance(r['tests'], list):
                if r['tests'] and not str(r['tests_why']).strip():
                    fails.append(f'{where}: tests_why is empty though tests are listed')
                if 'T3' in r['tests'] and r.get('attribution') not in ATTR:
                    fails.append(f'{where}: attribution must be shown, not_shown or not_stated when T3 is listed')
            if not str(r['what']).strip():
                fails.append(f'{where}: what is empty')
            if r['activity'] == 'other' and not str(r['note']).strip():
                fails.append(f'{where}: activity other needs a note')
    docs_path = os.path.join(lane, 'docs.tsv')
    seen = {}
    if os.path.exists(docs_path):
        for r in csv.DictReader(open(docs_path, newline='', encoding='utf-8'), delimiter='\t'):
            if r.get('doc_id') in seen:
                fails.append(f'docs.tsv: {r["doc_id"]} listed twice')
            seen[r.get('doc_id')] = r
    else:
        fails.append('docs.tsv is missing')
    for d, n in counts.items():
        r = seen.get(d)
        if r is None:
            fails.append(f'docs.tsv: no line for {d}')
            continue
        try:
            stated = int(r.get('rows') or '')
        except ValueError:
            stated = None
        if stated != n:
            fails.append(f'docs.tsv: {d} says rows={r.get("rows")!r} but rows.jsonl has {n}')
        if n == 0 and not (r.get('none_reason') or '').strip():
            fails.append(f'docs.tsv: {d} has no rows and no none_reason')
        if not (r.get('nature') or '').strip():
            fails.append(f'docs.tsv: {d} has no nature')
    for d in seen:
        if d not in counts:
            fails.append(f'docs.tsv: {d!r} is not one of your documents')
    for f in fails[:80]:
        print('FAIL', f)
    if len(fails) > 80:
        print(f'... and {len(fails) - 80} more')
    print(f'documents {len(index)}; rows {n_rows}')
    print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
