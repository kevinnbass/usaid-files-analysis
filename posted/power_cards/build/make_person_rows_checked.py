#!/usr/bin/env python3
"""make_person_rows_checked.py: from the two readings and two audits of the pages about Samantha Power, the checked rows the cards use
(rows_checked.jsonl), the rows left out with the reason (rows_not_used.tsv) and how rows form passages (passages_report.tsv). The usaid
project's scripts/make_person_rows_checked.py (sha256 9a095d06e3a7cc7b193b91a3e98ef48d3d97b7d8def162c5ff5b05a2ede747c2, the maker of
the rows behind power-v10), repackaged to run from inside the two public repositories; its rules are the project's, unchanged.

Run:  python3 -I -B posted/power_cards/build/make_person_rows_checked.py --data <data repository> --out-dir <new folder> --write
      (without --write: print the counts and write nothing; --report: write only passages_report.tsv)
Options: --data <folder> the data repository (its documents.tsv gives each file's posted title and address); --out-dir <folder> a
folder that does not exist yet or holds none of the three files (default ./power_rows_build); --joined F, --results F (default: this
pack's build/inputs/person_rows_joined.frozen.jsonl and RESULTS_rows.tsv); --episodes F (default: this pack's data/episodes.tsv);
--settlements F (default: this pack's data/date_settlements.tsv). Needs Python 3 and python-dateutil.

The supervisor's rule (2026-12-08), stricter than any single reader: a joined row is used only when
  - both auditors found its quotation on the page and both judged it to be about her;
  - every opinion given (one or two readers, two auditors) names the same kind;
  - how_shown is the same in every opinion, and fits the kind (said, did: done; asked_of_her: asked; prepared_for_her: prepared;
    planned_for_her: planned; said_of_her: whatever all give);
  - a test is kept only when both auditors call it shown.
Its date is printed only when both auditors call the reader's date right and, where two readers gave a date, both dates fall on
the same day (or one gives the day and the other the day with a clock time); otherwise the row is used without a date.
Every other row goes to rows_not_used.tsv with the reason; nothing is dropped silently.

Episodes and roles: when episodes.tsv exists (columns row_id, episode, episode_label, role; the supervisor's adjudicated table; roles
held, asked, arranged, planned, prepared, follow_up, declined, mention) every used row must have exactly one line there (else the maker
stops and lists the rows) and episode, episode_label and role come from it. Without the file the pattern rules of EPISODES below
stay as they were (a row no rule names forms an episode with the other rows of its document and day) and role is empty.
Settled dates: date_settlements.tsv (row_id, date_iso, date_printed, date_where, why) replaces a used row's date before the passages
are formed.

Passages (rule A; the one implementation is passage_groups in build_person_cards.py beside this file): every used row gains
passage (Q-0001 onward, in order of first row), passage_rows, passage_files (sorted doc ids) and passage_kind (the first kind of
its rows in the order said, did, asked_of_her, planned_for_her, prepared_for_her, said_of_her). Two rows are one passage when, after
fold_marks, white space collapsed and case folded: (i) same file and page, and the quotations are equal or one contains the other
with the shorter at least 25 characters; or (ii) another file or page, the quotations are equal and at least 40 characters long,
or one contains the other with the shorter at least 40 characters (added 2026-12-08 after card audit finding power-v9-F033),
and it is not the case that both rows carry a date_iso and the two differ. Nothing else is merged.
Rows of one passage with dates on different days are an error: the maker prints them and stops (exit 1; --write writes nothing).
passages_report.tsv lists every group formed with rule (ii), every pair that came close and was not merged, and every stop.

Changes from the project's script (nothing else differs): the inputs default to this pack's build/inputs/ and data/ and to the data
repository's documents.tsv (the project read release/data-v1.1/documents.tsv: the same bytes as data-v1.2's); the settled dates are
read from --settlements instead of the project's data/rows/power/date_settlements.tsv; the output folder is --out-dir (no default
inside a repository).
"""
import argparse, collections, csv, importlib.util, json, os, re, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True     # no __pycache__ beside the scripts
_spec = importlib.util.spec_from_file_location('bpc', os.path.join(HERE, 'build_person_cards.py'))
bpc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bpc)
PACK = bpc.PACK                    # posted/power_cards/ of the analysis repository
FIT = {'said': 'done', 'did': 'done', 'asked_of_her': 'asked', 'prepared_for_her': 'prepared', 'planned_for_her': 'planned'}
# (episode id, label, test on (doc_id, counterparts text lower, quote lower)): the pattern rules, used when there is no episodes.tsv
EPISODES = [
    ('ep-youtube-ceo', 'Meeting with YouTube CEO Susan Wojcicki and the partnership talks after it',
     lambda d, c, q: 'wojcicki' in c or 'wojcicki' in q or d in ('publication-122', 'publication-249', 'publication-117', 'publication-167')),
    ('ep-youtube-mohan', 'YouTube head Neal Mohan: the dinner invitation and the Davos meeting',
     lambda d, c, q: 'mohan' in c or 'mohan' in q or d == 'publication-180'),
    ('ep-meta-clegg', 'Meta president of global affairs Nick Clegg: the meeting request and exchanges',
     lambda d, c, q: 'clegg' in c or 'clegg' in q or d == 'publication-184'),
    ('ep-microsoft-smith', 'Meeting with Microsoft President Brad Smith',
     lambda d, c, q: 'brad smith' in c or d == 'publication-235'),
    ('ep-slovakia-email', 'Her e-mails of April 2022 on Slovakia, Facebook staff and the European law',
     lambda d, c, q: d == 'publication-140'),
    ('ep-memo-comments', 'Her comments of October 30, 2022 on the disinformation memo',
     lambda d, c, q: d == 'publication-024'),
    ('ep-preconfirmation', 'Briefing by democracy staff before her confirmation hearing',
     lambda d, c, q: d == 'publication-045'),
    ('ep-russia-advocates', 'Meeting with Russian democracy advocates',
     lambda d, c, q: d == 'publication-090'),
    ('ep-guatemala-facebook', 'Guatemala: the request to Facebook that cites her',
     lambda d, c, q: d == 'publication-201'),
    ('ep-gec-rubin', 'Meeting with the Global Engagement Center special envoy',
     lambda d, c, q: 'rubin' in c or 'rubin' in q),
    ('ep-twitter-spaces', 'Twitter Spaces event',
     lambda d, c, q: d == 'publication-212'),
]
EP_COLS = ['row_id', 'episode', 'episode_label', 'role']
REPORT_COLS = ['line', 'passage', 'rule', 'rows', 'files_pages', 'kinds', 'dates', 'chars', 'reason', 'quote_start']


def day(s):
    """ISO day of a printed date, or '' when it gives no day, month and year."""
    if not s:
        return ''
    from dateutil import parser
    t = re.sub(r'\bat\b', ' ', s)
    if not re.search(r'(19|20)\d\d', t) and not re.search(r'\b\d{1,2}/\d{1,2}/\d{2}\b', t):
        return ''
    try:
        d = parser.parse(t, fuzzy=True, default=__import__('datetime').datetime(1900, 1, 1))
    except Exception:
        return ''
    if d.year == 1900:
        return ''
    has_day = bool(re.search(r'\b\d{1,2}(st|nd|rd|th)?,?\s+(19|20)\d\d|\b\d{1,2}/\d{1,2}/\d{2,4}|\b(19|20)\d\d-\d\d-\d\d|\b\d{1,2}\s+[A-Z][a-z]+\s+(19|20)\d\d', t))
    return d.strftime('%Y-%m-%d') if has_day else d.strftime('%Y-%m')


def read_rows(joined, results, documents):
    """The rule of the supervisor (round 1, unchanged): used rows and rows not used, in the order of the joined file."""
    res = {r['jid']: r for r in csv.DictReader(open(results, encoding='utf-8'), delimiter='\t')}
    docs = {d['id']: d for d in csv.DictReader(open(documents, encoding='utf-8'), delimiter='\t')}
    used, not_used = [], []
    for line in open(joined, encoding='utf-8'):
        if not line.strip():
            continue
        o = json.loads(line)
        r = res[o['jid']]
        srcs = [s for s in (o.get('p1'), o.get('p1b')) if s]
        s = srcs[0]
        why = []
        if not (r['p2_quote_on_page'] == 'yes' and r['p2b_quote_on_page'] == 'yes'):
            why.append('an auditor did not find the quotation on the page')
        if not (r['p2_about_her'] == 'yes' and r['p2b_about_her'] == 'yes'):
            why.append(f"about her: p2 {r['p2_about_her']}, p2b {r['p2b_about_her']}")
        kinds = {x for x in (r['p1_kind'], r['p1b_kind'], r['p2_kind'], r['p2b_kind']) if x}
        if len(kinds) != 1:
            why.append('kind differs: ' + ' / '.join(sorted(kinds)))
        hows = {x for x in (r['p1_how_shown'], r['p1b_how_shown'], r['p2_how_shown'], r['p2b_how_shown']) if x}
        if len(hows) != 1:
            why.append('how_shown differs: ' + ' / '.join(sorted(hows)))
        kind = next(iter(kinds)) if len(kinds) == 1 else ''
        how = next(iter(hows)) if len(hows) == 1 else ''
        if kind in FIT and how and FIT[kind] != how:
            why.append(f'how_shown {how} does not go with kind {kind}')
        if why:
            not_used.append((o['jid'], s['doc_id'], s['page'], '; '.join(why), s['quote'][:200]))
            continue
        days = {day(x.get('date_printed', '')) for x in srcs} - {''}
        date_ok = r['p2_date'] == 'right' and r['p2b_date'] == 'right' and len(days) == 1
        t2 = {x.split(':')[0] for x in r['p2_tests'].split() if ':shown' in x}
        t2b = {x.split(':')[0] for x in r['p2b_tests'].split() if ':shown' in x}
        cps = s.get('counterparts') or []
        if isinstance(cps, str):
            try:
                cps = json.loads(cps)
            except Exception:
                try:
                    import ast
                    cps = ast.literal_eval(cps)
                except Exception:
                    cps = [cps]
        cps = [str(x) for x in cps]
        ctext = ' '.join(cps).lower()
        ep, lab = '', ''
        for eid, elab, f in EPISODES:
            if f(s['doc_id'], ctext, s['quote'].lower()):
                ep, lab = eid, elab
                break
        iso = next(iter(days)) if date_ok else ''
        if not ep:
            ep = f"ep-{s['doc_id']}" + (f'-{iso}' if iso else '')
            lab = docs[s['doc_id']]['title_on_usaid_gov'][:90]
        used.append({
            'row_id': 'P-' + o['jid'][2:], 'doc_id': s['doc_id'], 'page': int(s['page']), 'quote': s['quote'], 'kind': kind,
            'what': s['what'], 'how_shown': how, 'date_printed': s.get('date_printed', '') if date_ok else '',
            'date_where': s.get('date_where', '') if date_ok else '', 'date_iso': iso, 'counterparts': cps,
            'topic': s.get('topic', ''), 'tests': sorted(t2 & t2b), 'status_words': s.get('status_words', ''),
            'episode': ep, 'episode_label': lab,
            'speaker': 'Samantha Power, as the document records her words' if kind == 'said' else 'the document',
            'doc_title': docs[s['doc_id']]['title_on_usaid_gov'], 'doc_address': docs[s['doc_id']]['address_on_usaid_gov'],
            'named_on_page': s.get('named_on_page', ''), 'why_her': s.get('why_her', ''), 'attributed_by': s.get('attributed_by', ''),
            'readers': ' '.join(x['uid'] for x in srcs), 'auditors': f"{r['p2_lane']} {r['p2b_lane']}"})
    return used, not_used, len(res)


def apply_episodes(used, path):
    """episode, episode_label and role from the supervisor's episodes.tsv. Returns the stop lines (empty when every used row has
    exactly one valid line) and notes."""
    stops, notes = [], []
    lines = list(csv.DictReader(open(path, newline='', encoding='utf-8'), delimiter='\t'))
    if not lines or set(EP_COLS) - set(lines[0]):
        for u in used:
            u['role'] = ''
        return [f'episodes.tsv {path}: needs the columns {", ".join(EP_COLS)}'], notes
    by = collections.defaultdict(list)
    for ln, l in enumerate(lines, 2):
        by[l['row_id']].append((ln, l))
    labels = collections.defaultdict(set)
    for u in used:
        u['role'] = ''                 # until its line is read: a row without a valid line stops the maker (and is listed)
        got = by.get(u['row_id'], [])
        if not got:
            stops.append(f'row {u["row_id"]} has no line in episodes.tsv')
            continue
        if len(got) > 1:
            stops.append(f'row {u["row_id"]} has {len(got)} lines in episodes.tsv (lines {[g[0] for g in got]})')
            continue
        ln, l = got[0]
        if l['role'] not in bpc.ROLES:
            stops.append(f'episodes.tsv line {ln} (row {u["row_id"]}): role {l["role"]!r} (one of {", ".join(bpc.ROLES)})')
            continue
        u['episode'], u['episode_label'], u['role'] = l['episode'].strip(), l['episode_label'].strip(), l['role']
        if u['episode']:
            labels[u['episode']].add(u['episode_label'])
    for ep, labs in sorted(labels.items()):
        if len(labs) > 1:
            stops.append(f'episode {ep} carries {len(labs)} labels in episodes.tsv: {sorted(labs)}')
    used_ids = {u['row_id'] for u in used}
    extra = sorted(set(by) - used_ids)
    if extra:
        notes.append(f'episodes.tsv has {len(extra)} lines for rows that are not used (left aside): {extra[:8]}' + (' ...' if len(extra) > 8 else ''))
    return stops, notes


def assign_passages(used):
    """Rule A on the used rows (bpc.passage_groups); sets the four passage fields. Returns (groups result, stop lines)."""
    pg = bpc.passage_groups(used)
    for n, members in enumerate(pg['groups'], 1):
        f = bpc.passage_fields(used, members)
        for i in members:
            used[i]['passage'] = f'Q-{n:04d}'
            used[i]['passage_rows'] = f['passage_rows']
            used[i]['passage_files'] = f['passage_files']
            used[i]['passage_kind'] = f['passage_kind']
    stops = []
    for g in pg['conflicts']:
        ms = pg['groups'][g]
        stops.append(f'passage {used[ms[0]]["passage"]}: its rows carry dates on different days: '
                     + '; '.join(f'{used[i]["row_id"]} {used[i]["doc_id"]} p.{used[i]["page"]} date_iso {used[i]["date_iso"] or "none"} '
                                 f'({used[i]["date_where"][:60]!r})' for i in ms))
    return pg, stops


def report_lines(used, pg, stops):
    out = []
    rules = collections.defaultdict(set)
    gi = pg['group_of']
    for i, j, rule in pg['links']:
        rules[gi[i]].add(rule)
    for g, members in enumerate(pg['groups']):
        if 'ii' not in rules[g]:
            continue
        rs = [used[i] for i in members]
        out.append(dict(line='group', passage=rs[0]['passage'], rule='+'.join(sorted(rules[g])), rows=' '.join(r['row_id'] for r in rs),
                        files_pages=' '.join(f'{r["doc_id"]}:{r["page"]}' for r in rs), kinds=' '.join(r['kind'] for r in rs),
                        dates=' '.join(r['date_iso'] or '-' for r in rs), chars=min(len(bpc.passage_fold(r['quote'])) for r in rs),
                        reason='rule (ii): equal words in another file or page' + (' (and rule (i) on one page)' if 'i' in rules[g] else ''),
                        quote_start=bpc.ws(rs[0]['quote'])[:160]))
    for i, j, reason, chars in pg['near']:
        a, b = used[i], used[j]
        out.append(dict(line='near_miss', passage=f'{a["passage"]} {b["passage"]}', rule='not merged', rows=f'{a["row_id"]} {b["row_id"]}',
                        files_pages=f'{a["doc_id"]}:{a["page"]} {b["doc_id"]}:{b["page"]}', kinds=f'{a["kind"]} {b["kind"]}',
                        dates=f'{a["date_iso"] or "-"} {b["date_iso"] or "-"}', chars=chars, reason=reason,
                        quote_start=bpc.ws(a['quote'] if len(a['quote']) <= len(b['quote']) else b['quote'])[:160]))
    for s in stops:
        out.append(dict(line='stop', passage='', rule='', rows='', files_pages='', kinds='', dates='', chars='', reason=s, quote_start=''))
    return out


def refuse_existing(paths):
    for p in paths:
        if os.path.exists(p):
            sys.exit(f'{p} exists: set it aside by renaming first; nothing written')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--report', action='store_true')
    ap.add_argument('--out-dir', default=os.path.abspath('power_rows_build'))
    ap.add_argument('--data', help='root of the data repository (documents.tsv)')
    ap.add_argument('--joined', default=os.path.join(PACK, 'build', 'inputs', 'person_rows_joined.frozen.jsonl'))
    ap.add_argument('--results', default=os.path.join(PACK, 'build', 'inputs', 'RESULTS_rows.tsv'))
    ap.add_argument('--documents', help='default: documents.tsv of --data')
    ap.add_argument('--episodes', default=os.path.join(PACK, 'data', 'episodes.tsv'))
    ap.add_argument('--settlements', default=os.path.join(PACK, 'data', 'date_settlements.tsv'))
    a = ap.parse_args()
    documents = a.documents or (os.path.join(a.data, 'documents.tsv') if a.data else '')
    if not documents or not os.path.isfile(documents):
        ap.error('give --data (the root of the data repository) or --documents')
    out_dir = os.path.abspath(a.out_dir)
    if out_dir.startswith(PACK.rstrip('/') + '/'):
        ap.error('--out-dir may not stand inside the pack (its data/ is never written over)')
    used, not_used, n_joined = read_rows(a.joined, a.results, documents)
    ep_path = a.episodes
    stops, notes = [], []
    if os.path.exists(ep_path):
        st, notes = apply_episodes(used, ep_path)
        stops += st
        ep_how = f'episodes, labels and roles from {ep_path}'
    else:
        if a.episodes != os.path.join(PACK, 'data', 'episodes.tsv'):
            sys.exit(f'--episodes {a.episodes}: no such file')
        for u in used:
            u['role'] = ''
        ep_how = 'episodes by the pattern rules (no episodes.tsv); role empty'
    # field order: the round-1 fields, role after episode_label, the passage fields last
    order = ['row_id', 'doc_id', 'page', 'quote', 'kind', 'what', 'how_shown', 'date_printed', 'date_where', 'date_iso', 'counterparts',
             'topic', 'tests', 'status_words', 'episode', 'episode_label', 'role', 'speaker', 'doc_title', 'doc_address', 'named_on_page',
             'why_her', 'attributed_by', 'readers', 'auditors']
    # The supervisor's settled dates (data/rows/power/date_settlements.tsv: row_id, date_iso, date_printed, date_where, why), applied
    # before the passages are formed: a row whose date the readers took from another place than its quotation (2026-12-08: P-0209,
    # dated from an attachment's file name while its sentence stands in an e-mail of another day).
    ds_path = a.settlements
    if os.path.exists(ds_path):
        byid = {u['row_id']: u for u in used}
        for l in csv.DictReader(open(ds_path, encoding='utf-8'), delimiter='\t'):
            if l['row_id'] not in byid:
                stops.append(f'date_settlements.tsv names {l["row_id"]}, which is not a used row')
                continue
            u = byid[l['row_id']]
            notes.append(f'date settled for {l["row_id"]}: {u["date_iso"] or "none"} -> {l["date_iso"] or "none"} ({l["why"][:90]})')
            u['date_iso'], u['date_printed'], u['date_where'] = l['date_iso'], l['date_printed'], l['date_where']
    pg, pstops = assign_passages(used)
    stops += pstops
    used = [{k: u[k] for k in order + bpc.PASSAGE_FIELDS} for u in used]
    print(f'joined rows {n_joined}; used {len(used)}; not used {len(not_used)}')
    print('used by kind:', dict(Counter(u['kind'] for u in used)))
    print('used by how_shown:', dict(Counter(u['how_shown'] for u in used)))
    print('with a date the rule accepts:', sum(bool(u['date_iso']) for u in used), '| with a test:', sum(bool(u['tests']) for u in used),
          dict(Counter(t for u in used for t in u['tests'])))
    print('documents:', len({u['doc_id'] for u in used}), '| pages:', len({(u['doc_id'], u['page']) for u in used}),
          '| episodes:', len({u['episode'] for u in used}))
    print(ep_how + (': roles ' + str(dict(Counter(u['role'] for u in used))) if os.path.exists(ep_path) else ''))
    if not os.path.exists(ep_path):
        print('named episodes:', {e: sum(u['episode'] == e for u in used) for e, _, _ in EPISODES})
    for nt in notes:
        print('NOTE', nt)
    print('not used, by first reason:', dict(Counter(n[3].split(':')[0].split(';')[0] for n in not_used)))
    # passages
    gi = pg['group_of']
    rules = collections.defaultdict(set)
    for i, j, rule in pg['links']:
        rules[gi[i]].add(rule)
    multi = [g for g, m in enumerate(pg['groups']) if len(m) > 1]
    by_rule = Counter('+'.join(sorted(rules[g])) for g in multi)
    big = max(pg['groups'], key=len)
    print(f'passages {len(pg["groups"])} from {len(used)} rows (rule A); links: rule (i) {sum(1 for x in pg["links"] if x[2] == "i")}, '
          f'rule (ii) {sum(1 for x in pg["links"] if x[2] == "ii")}')
    print(f'passages of more than one row {len(multi)}: by rule (i) only {by_rule.get("i", 0)}, by rule (ii) only {by_rule.get("ii", 0)}, '
          f'by both {by_rule.get("i+ii", 0)}; of more than one kind {sum(1 for g in multi if len({used[i]["kind"] for i in pg["groups"][g]}) > 1)}')
    print(f'largest passage: {used[big[0]]["passage"]}, {len(big)} rows in {len({used[i]["doc_id"] for i in big})} files: '
          + ' '.join(f'{used[i]["row_id"]}({used[i]["doc_id"]}:{used[i]["page"]})' for i in big))
    print(f'near misses not merged {len(pg["near"])}: ' + str(dict(Counter(x[2].split(' (')[0] for x in pg['near']))))
    print('passages by passage_kind:', dict(Counter(used[m[0]]['passage_kind'] for m in pg['groups'])))
    rep = report_lines(used, pg, stops)
    rp = os.path.join(out_dir, 'passages_report.tsv')
    if a.report and not a.write:
        os.makedirs(out_dir, exist_ok=True)
        refuse_existing([rp])
        write_report(rp, rep)
        print(f'written {rp} ({len(rep)} lines)')
    if stops:
        for s in stops:
            print('STOP', s)
        print(f'MAKER STOPS: {len(stops)} problem(s); nothing ' + ('else ' if a.report and not a.write else '') + 'written')
        return 1
    if a.write:
        os.makedirs(out_dir, exist_ok=True)
        targets = [os.path.join(out_dir, f) for f in ('rows_checked.jsonl', 'rows_not_used.tsv', 'passages_report.tsv')]
        refuse_existing(targets)
        with open(targets[0], 'w', encoding='utf-8') as f:
            for u in used:
                f.write(json.dumps(u, ensure_ascii=False) + '\n')
        with open(targets[1], 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(['jid', 'doc_id', 'page', 'why_not_used', 'quote_start'])
            w.writerows(not_used)
        write_report(targets[2], rep)
        print('written ' + ', '.join(targets))
    return 0


def write_report(path, rep):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=REPORT_COLS, delimiter='\t', lineterminator='\n')
        w.writeheader()
        w.writerows(rep)


if __name__ == '__main__':
    sys.exit(main())
