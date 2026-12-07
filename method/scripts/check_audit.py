#!/usr/bin/env python3
"""Machine check of an auditing lane's hand-in (contract lanes/COMMON_audit_v1.md).

Run inside a lane folder:  python3 -I given/check_audit.py     (or: python3 -I scripts/check_audit.py <lane folder>)
Checks findings.jsonl (exactly one finding per uid of given/rows_to_check.jsonl, allowed codes, an `ok` that is really clean,
evidence standing on its page), added_rows.jsonl (the reading contract's row checks, quotation on its page) and docs_audit.tsv
(one line per given document). Prints each failure and a last line `CHECK PASS` or `CHECK FAIL <n>`; exit 0 or 1.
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
OTHER = {'actor', 'usaid_unit', 'counterpart', 'counterpart_type', 'country', 'amount_printed', 'award_printed', 'period_printed',
         'doc_status', 'attribution'}
ROWF = ['doc_id', 'page', 'quote', 'what', 'actor', 'usaid_unit', 'counterpart', 'counterpart_type', 'country', 'activity', 'grade',
        'tests', 'tests_why', 'tests_unclear', 'amount_printed', 'award_printed', 'period_printed', 'doc_status', 'confidence', 'note']
FINDF = ['uid', 'verdict', 'what_ok', 'grade_should_be', 'activity_should_be', 'tests_not_shown', 'tests_missing', 'fields_wrong',
         'correction', 'reason']
MARK = re.compile(r'^===== page (\d+) \[[^\]]+\] =====$', re.M)


def norm(s):
    s = unicodedata.normalize('NFC', s).replace(' ', ' ').replace('­', '')
    return re.sub(r'\s+', ' ', s).strip()


def load_pages(path):
    text = open(path, encoding='utf-8').read()
    pages, marks = {}, list(MARK.finditer(text))
    for i, m in enumerate(marks):
        body = text[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
        pages[int(m.group(1))] = (pages.get(int(m.group(1)), '') + ' ' + norm(body)).strip()
    return pages


def main():
    lane = sys.argv[1] if len(sys.argv) > 1 else '.'
    fails = []
    index = list(csv.DictReader(open(os.path.join(lane, 'given/docs_index.tsv'), newline='', encoding='utf-8'), delimiter='\t'))
    pages = {d['doc_id']: load_pages(os.path.join(lane, 'given/docs', d['file'])) for d in index}
    given = {}
    for line in open(os.path.join(lane, 'given/rows_to_check.jsonl'), encoding='utf-8'):
        if line.strip():
            r = json.loads(line)
            given[r['uid']] = r
    seen = {}
    fp = os.path.join(lane, 'findings.jsonl')
    if not os.path.exists(fp):
        fails.append('findings.jsonl is missing')
    else:
        for ln, line in enumerate(open(fp, encoding='utf-8'), 1):
            if not line.strip():
                continue
            w = f'findings.jsonl line {ln}'
            try:
                f = json.loads(line)
            except ValueError as e:
                fails.append(f'{w}: not JSON ({e})'); continue
            miss = [k for k in FINDF if k not in f]
            if miss:
                fails.append(f'{w}: missing fields {miss}'); continue
            u = f['uid']
            if u not in given:
                fails.append(f'{w}: uid {u!r} is not one of your rows'); continue
            if u in seen:
                fails.append(f'{w}: uid {u} has a second finding'); continue
            seen[u] = f
            if f['verdict'] not in ('ok', 'qualification', 'error'):
                fails.append(f'{w}: verdict {f["verdict"]!r}')
            if f['what_ok'] not in ('yes', 'no'):
                fails.append(f'{w}: what_ok must be yes or no')
            if f['grade_should_be'] not in GRADE | {''}:
                fails.append(f'{w}: grade_should_be {f["grade_should_be"]!r}')
            if f['activity_should_be'] not in ACTIVITY | {''}:
                fails.append(f'{w}: activity_should_be {f["activity_should_be"]!r}')
            for k in ('tests_not_shown', 'tests_missing'):
                if not isinstance(f[k], list) or not set(f[k]) <= TESTS:
                    fails.append(f'{w}: {k} must be a list of codes from T1..T6')
            if not isinstance(f['fields_wrong'], list) or not set(f['fields_wrong']) <= OTHER:
                fails.append(f'{w}: fields_wrong may only name {sorted(OTHER)}')
            if not isinstance(f['correction'], dict):
                fails.append(f'{w}: correction must be an object')
            dirty = (f['what_ok'] == 'no' or f['grade_should_be'] or f['activity_should_be'] or f['tests_not_shown'] or f['tests_missing']
                     or f['fields_wrong'] or f['correction'])
            if f['verdict'] == 'ok' and dirty:
                fails.append(f'{w}: verdict ok but something is marked wrong')
            if f['verdict'] in ('qualification', 'error'):
                if not dirty:
                    fails.append(f'{w}: verdict {f["verdict"]} but nothing is marked wrong')
                ev, ep, d = f.get('evidence'), f.get('evidence_page'), given[u]['doc_id']
                if not isinstance(ev, str) or not (20 <= len(ev) <= 300):
                    fails.append(f'{w}: evidence must be 20 to 300 characters copied from the document')
                elif not isinstance(ep, int) or ep not in pages.get(d, {}):
                    fails.append(f'{w}: evidence_page {ep!r} is not a page of {d}')
                elif norm(ev) not in pages[d][ep]:
                    fails.append(f'{w}: evidence is not on page {ep} of {d}')
        for u in given:
            if u not in seen:
                fails.append(f'findings.jsonl: no finding for {u}')
    added = 0
    ap = os.path.join(lane, 'added_rows.jsonl')
    per_doc_added = {}
    if os.path.exists(ap):
        for ln, line in enumerate(open(ap, encoding='utf-8'), 1):
            if not line.strip():
                continue
            added += 1
            w = f'added_rows.jsonl line {ln}'
            try:
                r = json.loads(line)
            except ValueError as e:
                fails.append(f'{w}: not JSON ({e})'); continue
            miss = [k for k in ROWF if k not in r]
            if miss:
                fails.append(f'{w}: missing fields {miss}'); continue
            d = r['doc_id']
            if d not in pages:
                fails.append(f'{w}: doc_id {d!r} is not one of your documents'); continue
            per_doc_added[d] = per_doc_added.get(d, 0) + 1
            for pf, qf in (('page', 'quote'), ('quote2_page', 'quote2')):
                q = r.get(qf)
                if qf == 'quote2' and not q:
                    continue
                p = r.get(pf)
                if not isinstance(p, int) or p not in pages[d]:
                    fails.append(f'{w}: {pf} {p!r} is not a page of {d}'); continue
                if not isinstance(q, str) or not (40 <= len(q) <= 600):
                    fails.append(f'{w}: {qf} must be 40 to 600 characters'); continue
                if norm(q) not in pages[d][p]:
                    fails.append(f'{w}: {qf} is not on page {p} of {d}')
            for k, allowed in (('activity', ACTIVITY), ('grade', GRADE), ('actor', ACTOR), ('counterpart_type', CTYPE)):
                if r[k] not in allowed:
                    fails.append(f'{w}: {k} {r[k]!r} is not an allowed code')
            if not isinstance(r['tests'], list) or not set(r['tests']) <= TESTS:
                fails.append(f'{w}: tests must be a list of codes from T1..T6')
            elif 'T3' in r['tests'] and r.get('attribution') not in ATTR:
                fails.append(f'{w}: attribution is required when T3 is listed')
    dp = os.path.join(lane, 'docs_audit.tsv')
    if not os.path.exists(dp):
        fails.append('docs_audit.tsv is missing')
    else:
        got = {r.get('doc_id') for r in csv.DictReader(open(dp, newline='', encoding='utf-8'), delimiter='\t')}
        for d in pages:
            if d not in got:
                fails.append(f'docs_audit.tsv: no line for {d}')
    for x in fails[:80]:
        print('FAIL', x)
    if len(fails) > 80:
        print(f'... and {len(fails) - 80} more')
    print(f'rows to check {len(given)}; findings {len(seen)}; rows added {added}')
    print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
