#!/usr/bin/env python3
"""Write data/release/parts.tsv: which of the two release folders each file belongs to (docs/waves/CLOSING_ADDENDUM_two_repos.md, B).

Run:  python3 -I scripts/make_release_parts.py

Columns: release_path (an exact path, or a pattern with * that scripts/build_release.py matches with fnmatch; an exact line wins
over a pattern), part (`data`, `analysis` or `both`), why. scripts/build_release.py --part ... refuses when a file it would emit
has no line here.
Rules: the data part holds the proven files and neutral structured rows; nothing of the six tests' results. So:
  - the contracts of the readings that made and checked rows (extract, audit, adjudicate, third reading and its audit) go to data
    as given to the lanes; every other contract to analysis;
  - a check table goes to data only when it is about copies, text, quotations or rows AND it has no column or JSON key among the
    fields left out of the data part and no cell naming a test code (T1 to T6); otherwise to analysis, with the reason in `why`;
  - a script goes to data when it is about copies, text, quotations or rows AND names no test code; otherwise to analysis.
The tables and scripts are read here to apply those rules; nothing is written but parts.tsv (refuses to overwrite it unless
--replace, and keeps the earlier file as parts.<UTC time>.tsv).
"""
import argparse, csv, json, os, re, sys, time

P = '.'
R = P + '/data/rows'
LEFT_OUT = ['tests', 'tests_why', 'tests_unclear', 'attribution', 'confidence', 'note', 'status_before_final', 'added_id', 'joins_row',
            'overlaps_recorded', 'refound_of', 'same_activity_as']
TCODE = re.compile(r'\bT[1-6]\b')
DATA_CONTRACTS = ['COMMON_extract_v1.md', 'ADDENDUM_extract_v1_1.md', 'COMMON_audit_v1.md', 'ADDENDUM_audit_v1_1.md', 'COMMON_adjudicate_v1.md',
                  'ADDENDUM_adjudicate_v1_1.md', 'COMMON_third_v1.md', 'COMMON_thirdaudit_v1.md']
ROW_TABLES = ['transcript_quote_checks.tsv', 'ocr_quote_checks_supervisor.tsv', 'ocr_quote_checks.tsv', 'ocr_quote_checks_additions.tsv', 'image_pages_read.tsv',
              'third_reading_docs.tsv', 'x2_docs_audit.tsv', 'dispositions_docs.tsv', 'x2_findings.jsonl', 'x2_added_rows.jsonl', 'dispositions.jsonl',
              'supervisor_decisions.jsonl', 'corrections_ledger.jsonl', 'final_corrections.jsonl',
              'struck_text_docs.tsv', 'struck_text_pages.tsv', 'struck_text_unlocated.tsv', 'struck_text_hits.tsv', 'struck_text_decisions.tsv',
              'struck_text_corrections.tsv']
LATER_TABLES = ['actcheck_results.tsv', 'actcheck_dispositions.tsv', 'labelcheck_results.tsv', 'labelcheck_dispositions.tsv', 'label_corrections.tsv',
                'figcheck_findings.tsv', 'figcheck_dispositions.tsv', 'activity_fit_supervisor.tsv', 'addition_pairs_for_supervisor.tsv']
ROW_SCRIPTS = ['verify_originals.py', 'fetch_mirror_bytes.sh', 'archive_record.sh', 'finish_batch2_proof.py', 'extract_text.py', 'ocr_gemini.py',
               'transcribe_gemini.py', 'recheck_transcript_quotes.py', 'make_pagecheck_lane.py', 'score_pagecheck.py', 'check_pagecheck.py',
               'make_pagecheck_additions.py', 'score_pagecheck_additions.py', 'award_join.py', 'award_verify.py', 'check_rows.py', 'collect_x1.py',
               'make_extract_lanes.py', 'make_audit_lanes.py', 'check_audit.py', 'score_audit.py', 'make_adjudicate_lanes.py', 'check_adjudicate.py',
               'apply_decisions.py', 'make_third_lanes.py', 'check_third.py', 'score_third.py', 'make_thirdaudit_lanes.py', 'check_thirdaudit.py',
               'score_thirdaudit.py', 'third_reading_dispose.py', 'make_image_lane.py', 'check_image.py', 'score_image.py', 'build_release.py',
               'make_release_parts.py', 'check_release_parts.py', 'check_struck_text.py', 'query_layer.py', 'check_query_layer.py']


# The supervisor's tools for checking texts and pictures that another project drafts from the catalogue: not a step of this analysis
# and not released (supervisor, 2026-12-07).
# check_amounts_figure.py (added 2026-12-07 22:11Z, checks another project's amounts picture) put here by the query-layer builder as its
# reading of this rule, for the supervisor's correction; without a line every build refused, and as `analysis` it changed that part's files.
NOT_RELEASED = {'check_post_claims.py', 'make_postcheck_given.py', 'make_storycheck_pack.py', 'check_cut_picture.py', 'build_extract.py',
                'check_amounts_figure.py', 'stage_story_figures.py'}


def test_fields(path):
    """Why a table cannot go to the data part, or ''."""
    if path.endswith('.jsonl'):
        keys, tcode = set(), 0
        for l in open(path, encoding='utf-8'):
            if not l.strip():
                continue
            d = json.loads(l)

            def walk(x):
                nonlocal tcode
                if isinstance(x, dict):
                    for k, v in x.items():
                        keys.add(k); walk(v)
                elif isinstance(x, list):
                    for v in x:
                        walk(v)
                elif isinstance(x, str) and TCODE.search(x):
                    tcode += 1
            walk(d)
        bad = sorted(keys & set(LEFT_OUT))
    else:
        with open(path, newline='', encoding='utf-8') as f:
            rd = csv.reader(f, delimiter='\t')
            head = next(rd, [])
            tcode = sum(1 for row in rd for c in row if TCODE.search(c))
        bad = sorted(set(head) & set(LEFT_OUT))
    out = []
    if bad:
        out.append('has a column or key naming tests or a left-out field: ' + ', '.join(bad))
    if tcode:
        out.append(f'{tcode} cells name a test code')
    return '; '.join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--replace', action='store_true')
    a = ap.parse_args()
    O = P + '/data/release/parts.tsv'
    if os.path.exists(O) and not a.replace:
        sys.exit(f'{O} exists: give --replace (the earlier file is kept beside it)')
    lines = [
        ('README.md', 'both', 'each part writes its own'), ('FIELDS.md', 'both', 'each part writes its own'), ('VERSION', 'both', 'the build'),
        ('MANIFEST.sha256', 'both', 'sha256 of every file of the part'), ('LICENSE.md', 'both', 'the licence of each kind of file'), ('CHANGES.md', 'both', 'what changed between releases of the part'),
        ('documents.tsv', 'data', 'one line per file; the count of rows with a test is left out of this part'),
        ('proof/*', 'data', 'how each copy was proven'), ('originals/*', 'data', 'the files as posted'), ('text/*', 'data', 'the page-marked text'),
        ('rows.jsonl', 'data', 'the neutral fields of every row'), ('rows.tsv', 'data', 'the neutral fields of every row'),
        ('rows_excluded.jsonl', 'data', 'the neutral fields of rows kept off the table'),
        ('awards/*', 'data', 'award numbers the documents print and their record at USAspending.gov (no test in them)'),
        ('method/models.tsv', 'both', 'which model did each stage'),
        ('TESTS.md', 'analysis', 'the six tests'), ('DATA_PIN.txt', 'analysis', 'the data part this analysis rests on'),
        ('row_tests.tsv', 'analysis', 'the test fields of the rows'), ('CATALOGUE.md', 'analysis', 'the catalogue'),
        ('activities/*', 'analysis', 'activities under the tests'), ('figure/*', 'analysis', 'the figures'),
        ('figures/*', 'analysis', 'topic figures drawn from the frozen tables, each with its claim table (staged by scripts/stage_story_figures.py)'), ('cuts/*', 'analysis', 'cuts of the catalogue'),
        ('baseline/*', 'analysis', 'polls'), ('versions/*', 'analysis', 'the frozen outputs of each version'),
        ('method/planted.txt', 'both', 'the private-string control (--plant-private)'),
    ]
    # the query layer of the data part (scripts/query_layer.py; docs/waves/QUERY_LAYER_BRIEF.md): generated from the files of the data part only
    QL = 'query layer, generated from the files of this part only: '
    lines += [
        ('usaid_files.sqlite', 'data', QL + 'documents, rows, places, page text, awards and full-text search in one SQLite file'),
        ('usaid_files_rows_only.sqlite', 'data', QL + 'the SQLite file without the page text (written only when the full file is over 28 MB)'),
        ('rows.csv', 'data', QL + 'rows.tsv as CSV'), ('documents.csv', 'data', QL + 'documents.tsv as CSV'),
        ('schema.sql', 'data', QL + 'the CREATE statements of the SQLite file'),
        ('INDEX.md', 'data', QL + 'every document with links (a page a browsing chatbot can fetch)'),
        ('INDEX-*.md', 'data', QL + 'parts of INDEX.md when it is too long for one page'),
        ('index/*', 'data', QL + 'one card per document, rows by place and by kind of activity'),
        ('llms.txt', 'data', QL + 'where a browsing chatbot starts'), ('AGENTS.md', 'data', QL + 'how a coding agent answers from a clone'),
        ('QUERY.md', 'data', QL + 'worked questions with their SQL and real results'),
    ]
    for f in sorted(os.listdir(P + '/lanes')):
        if f.endswith('.md'):
            lines.append((f'method/contracts/{f}', 'data' if f in DATA_CONTRACTS else 'analysis',
                          'a reading that made or checked rows, as given to the lanes (it defines the six tests too)' if f in DATA_CONTRACTS else
                          'a contract of the analysis under the six tests'))
    BOTH = {'struck_text_hits.tsv': 'both: the data part gets a copy without the test and activity columns, with the decision on each hit (supervisor, 2026-12-07)',
            'struck_text_decisions.tsv': 'both: the supervisor\'s decision on each struck-text hit (one decision names the test it withdraws)'}
    for f in ROW_TABLES:
        if os.path.exists(f'{R}/{f}'):
            if f in BOTH:
                lines.append((f'method/checks/{f}', 'both', BOTH[f])); continue
            why = test_fields(f'{R}/{f}')
            lines.append((f'method/checks/{f}', 'analysis' if why else 'data', why or 'about copies, text, quotations or rows; no test in it'))
    later = [f for f in sorted(os.listdir(R)) if (f.startswith(('doubt_', 'third_reading_', 'fieldcheck_', 'c3_', 'c4_')) and f.endswith(('.tsv', '.jsonl'))
             and not f.startswith('fieldcheck_items') and '.before-' not in f and '.v1' not in f)] + LATER_TABLES
    for f in later:
        if f in ROW_TABLES or f.startswith('struck_text_') or not os.path.exists(f'{R}/{f}'):
            continue
        if f == 'third_reading_docs.tsv':
            continue
        lines.append((f'method/checks/{f}', 'analysis', 'a check after the rows: ' + (test_fields(f'{R}/{f}') or 'part of the analysis')))
    lines.append(('method/checks/place_mapping.tsv', 'analysis', 'the cuts\' joining of place spellings'))
    for f in sorted(os.listdir(P + '/scripts')):
        if not f.endswith(('.py', '.sh')):
            continue
        if f in NOT_RELEASED:      # part `none`: build_release.py emits it in neither part and does not count it as unassigned
            lines.append((f'method/scripts/{f}', 'none', 'a tool for checking texts drafted elsewhere from the catalogue; not a step of the analysis; not released'))
            continue
        s = open(f'{P}/scripts/{f}', encoding='utf-8').read()
        if f in ROW_SCRIPTS and not TCODE.search(s):
            lines.append((f'method/scripts/{f}', 'data', 'copies, text, quotations or rows; names no test code'))
        elif f in ROW_SCRIPTS:
            lines.append((f'method/scripts/{f}', 'analysis', f'about rows, but names test codes ({len(TCODE.findall(s))} times)'))
        else:
            lines.append((f'method/scripts/{f}', 'analysis', 'a script of the analysis'))
    os.makedirs(os.path.dirname(O), exist_ok=True)
    if os.path.exists(O):
        os.replace(O, O[:-4] + '.' + time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()) + '.tsv')
    with open(O, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['release_path', 'part', 'why']); w.writerows(lines)
    c = {}
    for _, p, _w in lines:
        c[p] = c.get(p, 0) + 1
    print(f'parts.tsv: {len(lines)} lines: ' + ' · '.join(f'{k} {v}' for k, v in sorted(c.items())))
    for path, p, why in lines:
        if path.startswith(('method/checks/', 'method/scripts/')) and p == 'analysis' and ('names test codes' in why or 'naming tests' in why) and \
                os.path.basename(path) in ROW_TABLES + ROW_SCRIPTS:
            print(f'  to analysis although about rows: {path}: {why}')


if __name__ == '__main__':
    main()
