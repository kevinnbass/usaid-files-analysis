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
2026-12-08 (README check): the page-image check of second quotations (wave v3: ocr_quote_checks_quote2.tsv and its two scripts) is a
check of quotations like waves v1 and v2 and is listed with them. Old copy: make_release_parts.v4-20261208.py.txt.
2026-12-08 (readmefix2): the next version's scripts and contracts written since (person, person cards, keynet fix, status) are part
`none` like the others of NEXT_VERSION; the README-check tools and the builders' installer are not released (NOT_RELEASED). Old copy:
make_release_parts.v5-20261208.py.txt.
2026-12-08 (readmefix3, docs/waves/README_FIX3_BRIEF.md, rulings 3 and 4; old copy make_release_parts.v6-20261208.py.txt): the analysis
part gets `method/keys/` (KEYS: the keys and scores of the finished checks of the published version whose counts of planted faults or
hidden passages a README, CHANGES, figures/README or CUTS text states; scripts/build_release.py copies them from data/keys and writes
method/keys/README.md) and the findings and dispositions tables of the README checks (README_CHECK_TABLES). A table set aside under a
dated name (`.before-`, `.rescored-`, `.superseded-`, `.partial-`) is never listed: two `.rescored-` copies of 2026-12-08T04:45:59Z had
been listed and released in the draft.
2026-12-08 (release v1.4, docs/waves/REPO_INTEGRATE_BRIEF.md, Amendment 2; old copy make_release_parts.before-repofigs-20261208T064112Z.py.txt):
the figure packs enter the analysis part through lines of their own (PACK_PLACES: the `build/` folder, REPRODUCE.md, RUN*.txt,
PACK.tsv and check_figure.py of each pack's place), never as analysis scripts; the scripts that made, staged and tried the packs
and the one that wrote doc_status_recheck.tsv name the builders' or the next version's folders and are part `none`; AGENTS.md is
`both` (the data part's query layer writes its own, the analysis build the route from the rows to the pictures);
method/checks/doc_status_recheck.tsv and the fourth README check's tables go to the analysis part.
2026-12-08 (builder repofigs2, docs/waves/REPO_INTEGRATE2_BRIEF.md; old copy make_release_parts.before-repofigs2-20261208T075157Z.py.txt):
scripts/owner_message_names.py, which writes the names of the compiler's messages in the packs and the staged tables, names another
project and is part `none`.
2026-12-08 (builder repofigs3, docs/waves/REPO_INTEGRATE3_BRIEF.md; old copy make_release_parts.before-repofigs3-20261208T081915Z.py.txt):
`posted/power_cards` joins the places of the figure packs (the Samantha Power cards, posted 2026-12-08; staged whole by
scripts/stage_posted.py); the assembler and the trial of that pack (make_power_cards_pack.py, trial_power_cards_pack.py) are pack tools,
part `none`; so is scripts/list_changed_statements_rc5.py (data/rows/readme_changed_since_rc5.tsv), a README-check tool.
2026-12-08 (builder repofigs4, docs/waves/REPO_INTEGRATE4_BRIEF.md; old copy make_release_parts.before-repofigs4-20261208T085722Z.py.txt):
the places of the posted packs are read from data/release/posted_packs.tsv (column `name`; scripts/add_posted_pack.py adds a line for a
new pack), so that a new pack needs no edit here; the tools that add and try a posted pack (add_posted_pack.py, trial_posted_pack.py,
test_add_posted_pack.py) are part `none`. USAID_RELEASE_STAGE, when set, is read instead of data/release (the list) and the table is
written there (a ladder's copy).
Builder readmefix5, 2026-12-08 (old copy make_release_parts.before-readmefix5-20261208T103615Z.py.txt): the fifth README check's findings and
dispositions join README_CHECK_TABLES; fix_pack_texts_rc5.py (it corrected the staged pack texts) is a pack tool, part `none`;
method/checks/readme_check_statements.tsv (statements read by each check) is released; its script count_readme_check_statements.py is not.
Builder readmefix6, 2026-12-08 (old copy make_release_parts.before-readmefix6-20261208T121134Z.py.txt): the sixth README check's findings
and dispositions join README_CHECK_TABLES; method/checks/authors_record_statements.tsv (generated by build_release.py from
data/release/authors_record_sources.tsv; design note A1 c) and the tables of statements changed since the fifth and the sixth check
(data/rows/readme_changed_since_rc5.tsv, readme_changed_since_rc6.tsv: the counts the CHANGES entries give of statements not yet checked)
are released; fix_pack_texts_rc6.py (pack tool), list_run_statements.py, changes_entry_tools.py and readme_round_ladder.py (README-check tools) are not;
method/scripts/check_posted_lines.py (design note A4 i: the lines generated from the list of posted packs, checked by machine) is.
Builder readmefix7, 2026-12-08 (old copy make_release_parts.before-readmefix7-20261208T180756Z.py.txt): the seventh README check's findings
and dispositions join README_CHECK_TABLES, data/rows/readme_changed_since_rc7.tsv joins CHANGED_TABLES; pin_method_script.py (it lists a
script of method/scripts/ whose release copy is pinned, data/release/method_scripts_pinned.tsv) and fix_pack_texts_rc7.py (pack tool) are
not released.
"""
import argparse, csv, json, os, re, sys, time

P = '.'
R = P + '/data/rows'
STAGE = os.environ.get('USAID_RELEASE_STAGE') or P + '/data/release'      # repofigs4: a ladder's copy may stand in
LEFT_OUT = ['tests', 'tests_why', 'tests_unclear', 'attribution', 'confidence', 'note', 'status_before_final', 'added_id', 'joins_row',
            'overlaps_recorded', 'refound_of', 'same_activity_as']
TCODE = re.compile(r'\bT[1-6]\b')
DATA_CONTRACTS = ['COMMON_extract_v1.md', 'ADDENDUM_extract_v1_1.md', 'COMMON_audit_v1.md', 'ADDENDUM_audit_v1_1.md', 'COMMON_adjudicate_v1.md',
                  'ADDENDUM_adjudicate_v1_1.md', 'COMMON_third_v1.md', 'COMMON_thirdaudit_v1.md']
ROW_TABLES = ['transcript_quote_checks.tsv', 'ocr_quote_checks_supervisor.tsv', 'ocr_quote_checks.tsv', 'ocr_quote_checks_additions.tsv',
              'ocr_quote_checks_quote2.tsv', 'image_pages_read.tsv',
              'third_reading_docs.tsv', 'x2_docs_audit.tsv', 'dispositions_docs.tsv', 'x2_findings.jsonl', 'x2_added_rows.jsonl', 'dispositions.jsonl',
              'supervisor_decisions.jsonl', 'corrections_ledger.jsonl', 'final_corrections.jsonl',
              'struck_text_docs.tsv', 'struck_text_pages.tsv', 'struck_text_unlocated.tsv', 'struck_text_hits.tsv', 'struck_text_decisions.tsv',
              'struck_text_corrections.tsv']
# Keys and scores published in the analysis part (readmefix3, ruling 3): each supports a count a released text states; see the README
# that scripts/build_release.py writes beside them. Not published: the README checks' own keys (readmecheck*), keys of checks under way
# or of the next version (k1, k3, k4, n2, pc1, p1, p2 ...), and anything of data/rows/nextver or data/rows/power.
KEYS = ['x2_plants.jsonl', 'x2_seed.txt', 'x2_score.tsv', 'x3_plants.jsonl', 'x3_score.tsv', 'r1_key.tsv', 'r1_key_weak.tsv', 'r1_score.tsv',
        'fw1_key.tsv', 'fw1b_key.tsv', 'a1b_key.tsv', 'fieldcheck_score.tsv',
        'storycheck_20261207_story_georgia_timeline.tsv', 'storycheck_20261207_story_own_image.tsv',
        'storycheck_20261207_story_ukraine_timeline.tsv', 'storycheck_20261207_story_price_list.tsv']
# The README checks' findings (statements found not to hold, planted figures left out) and their dispositions (readmefix3, ruling 4)
README_CHECK_TABLES = ['readme_check_findings.tsv', 'readme_check_dispositions.tsv', 'readme_check2_findings.tsv', 'readme_check2_dispositions.tsv',
                       'readme_check3_findings.tsv', 'readme_check3_dispositions.tsv', 'readme_check4_findings.tsv', 'readme_check4_dispositions.tsv',
                       'readme_check5_findings.tsv', 'readme_check5_dispositions.tsv',      # readmefix5: the fifth check (wave rc5)
                       'readme_check6_findings.tsv', 'readme_check6_dispositions.tsv',      # readmefix6: the sixth check (wave rc6)
                       'readme_check7_findings.tsv', 'readme_check7_dispositions.tsv',      # readmefix7: the seventh check (wave rc7)
                       'readme_check8_findings.tsv', 'readme_check8_dispositions.tsv',      # readmefix8: the eighth check (wave rc8)
                       'readme_check9_findings.tsv', 'readme_check9_dispositions.tsv']      # readmefix10: the ninth check (wave rc9)
CHANGED_TABLES = ['readme_changed_since_rc5.tsv', 'readme_changed_since_rc6.tsv',      # readmefix6: statements not yet given to a check
                  'readme_changed_since_rc7.tsv',      # readmefix7: those changed since the seventh check
                  'readme_changed_since_rc8.tsv',      # readmefix8: those changed since the eighth check that no template made
                  'readme_changed_since_rc9.tsv']      # readmefix10: those changed since the ninth check that no template made
# The places of the figure packs in the analysis part (release v1.4; scripts/stage_figure_packs_v14.py stages them)
PACK_PLACES = ['figure', 'cuts'] + [f'figures/{n}' for n in ('map', 'overlaps', 'platforms', 'georgia_timeline', 'own_image', 'ukraine_timeline', 'amounts')] \
    + [f'posted/{n}' for n in ('platforms_90', 'places_68', 'quote_card_facebook', 'power_cards')]      # power_cards: repofigs3


def posted_places():
    """The places of the posted packs, from data/release/posted_packs.tsv (repofigs4): the four above first, in their order, then each
    later line of the list; the list must hold the four."""
    names = [r['name'] for r in csv.DictReader(open(STAGE + '/posted_packs.tsv', newline='', encoding='utf-8'), delimiter='\t')]
    have = [pl for pl in PACK_PLACES if pl.startswith('posted/')]
    if [f'posted/{n}' for n in names[:len(have)]] != have or len(set(names)) != len(names):
        sys.exit(f'{STAGE}/posted_packs.tsv does not begin with the four posted packs {have}, or names a pack twice: nothing written')
    return [pl for pl in PACK_PLACES] + [f'posted/{n}' for n in names[len(have):]]
SET_ASIDE = ('.before-', '.rescored-', '.superseded-', '.partial-')
LATER_TABLES = ['actcheck_results.tsv', 'actcheck_dispositions.tsv', 'labelcheck_results.tsv', 'labelcheck_dispositions.tsv', 'label_corrections.tsv',
                'figcheck_findings.tsv', 'figcheck_dispositions.tsv', 'activity_fit_supervisor.tsv', 'addition_pairs_for_supervisor.tsv']
ROW_SCRIPTS = ['verify_originals.py', 'fetch_mirror_bytes.sh', 'archive_record.sh', 'finish_batch2_proof.py', 'extract_text.py', 'ocr_gemini.py',
               'transcribe_gemini.py', 'recheck_transcript_quotes.py', 'make_pagecheck_lane.py', 'score_pagecheck.py', 'check_pagecheck.py',
               'make_pagecheck_additions.py', 'score_pagecheck_additions.py', 'make_pagecheck_quote2.py', 'score_pagecheck_quote2.py', 'award_join.py', 'award_verify.py', 'check_rows.py', 'collect_x1.py',
               'make_extract_lanes.py', 'make_audit_lanes.py', 'check_audit.py', 'score_audit.py', 'make_adjudicate_lanes.py', 'check_adjudicate.py',
               'apply_decisions.py', 'make_third_lanes.py', 'check_third.py', 'score_third.py', 'make_thirdaudit_lanes.py', 'check_thirdaudit.py',
               'score_thirdaudit.py', 'third_reading_dispose.py', 'make_image_lane.py', 'check_image.py', 'score_image.py', 'build_release.py',
               'make_release_parts.py', 'check_release_parts.py', 'check_struck_text.py', 'query_layer.py', 'check_query_layer.py']


# The supervisor's tools for checking texts and pictures that another project drafts from the catalogue: not a step of this analysis
# and not released (supervisor, 2026-12-07).
# check_amounts_figure.py (added 2026-12-07 22:11Z, checks another project's amounts picture) put here by the query-layer builder as its
# reading of this rule, for the supervisor's correction; without a line every build refused, and as `analysis` it changed that part's files.
NOT_RELEASED = {'check_post_claims.py', 'make_postcheck_given.py', 'make_storycheck_pack.py', 'check_cut_picture.py', 'build_extract.py',
                'check_amounts_figure.py', 'stage_story_figures.py', 'stage_posted.py', 'make_longcheck_pack.py',
                # the checks of the release texts themselves (README checks rc2, rc3) and the builders' installer: not steps of the analysis;
                # the lane makers hold the planted figures, so they must never stand in a part a check lane is given (readmefix2, 2026-12-08)
                'check_readmecheck.py', 'check_readmecheck2_nokey.py', 'make_readmecheck2_lane.py', 'score_readmecheck.py', 'install_builder_tree.py',
                'make_readme_check1_findings.py', 'list_changed_statements.py',      # readmefix3: README-check tools as well
                # release v1.4: the tools that made, staged and tried the figure packs (they name the builders' folders; the packs' own
                # scripts enter under PACK_PLACES), and the script of doc_status_recheck.tsv (it reads the next version's working tables)
                'make_figure_packs.py', 'trial_figure_pack.py', 'stage_figure_packs_b.py', 'figpack_c_inputs.py', 'stage_figure_packs_v14.py',
                'make_doc_status_recheck.py', 'run_agents_commands.py',
                # repofigs3: the assembler and the trial of the Power cards' pack (they name the project's and the builders' folders)
                'make_power_cards_pack.py', 'trial_power_cards_pack.py',
                'list_changed_statements_rc5.py',      # repofigs3: a README-check tool (it reads lane rc5_02's given texts)
                # repofigs2: the names of the compiler's messages in the packs and staged tables (it names another project)
                'owner_message_names.py',
                # repofigs4: the tools that add a posted pack, try it and test the adder (they name the project's folders)
                'add_posted_pack.py', 'trial_posted_pack.py', 'test_add_posted_pack.py',
                # readmefix5: the corrections of the fifth README check to the staged pack texts (it names the builders' folders)
                'fix_pack_texts_rc5.py',
                'count_readme_check_statements.py',      # readmefix5: a README-check tool (it reads the lane folders)
                'fix_pack_texts_rc6.py', 'list_run_statements.py', 'changes_entry_tools.py',
                'readme_round_ladder.py',      # readmefix6: a pack tool, three README-check tools
                'pin_method_script.py', 'fix_pack_texts_rc7.py'}      # readmefix7: the pins of method/scripts/ (a release tool), a pack tool
PACK_TOOLS = {'make_figure_packs.py', 'trial_figure_pack.py', 'stage_figure_packs_b.py', 'figpack_c_inputs.py', 'stage_figure_packs_v14.py', 'run_agents_commands.py',
              'make_power_cards_pack.py', 'trial_power_cards_pack.py', 'add_posted_pack.py', 'trial_posted_pack.py', 'test_add_posted_pack.py',
              'fix_pack_texts_rc5.py', 'fix_pack_texts_rc6.py', 'fix_pack_texts_rc7.py'}
# Scripts and contracts written for the NEXT version's readings (docs/waves/nextver.md; waves k1, k1b, n1a, n1b ...): not steps of a
# release built from version 2026-12-07c, so part `none` until the version they belong to is released (README-corrections builder,
# 2026-12-08, for the supervisor's correction: without this the erratum releases analysis v1.3 / data v1.2 would carry them).
NEXT_VERSION = {'build_nextver_results.py', 'check_keynet.py', 'check_structure.py', 'driver_nextver_wave.sh', 'inventory_next_version.py',
                'make_keynet_lanes.py', 'make_structure_lanes.py', 'nextver_lib.py', 'score_keynet.py', 'score_structure.py',
                'test_nextver_ladder.py', 'driver_recheck_wave.sh', 'nextver_supervisor_tables.py',      # the last two: re-checks l4, u4, u4b (2026-12-08)
                # added by the readmefix2 builder (2026-12-08): the next version's person, person-card, keynet-fix, status and fix-round work,
                # written after the parts table of the first README round; without a line every build refused
                'build_nextver_results2.py', 'build_person_cards.py', 'build_person_results.py', 'capture_person_cards.py', 'check_person.py',
                'check_person_keys.py', 'check_personaudit.py', 'check_personcard.py', 'driver_nextver_fix.sh', 'driver_person_wave.sh',
                'inventory_person.py', 'make_keynet_audit_lanes.py', 'make_keynet_fix_lanes.py', 'make_person_cards_sample.py',
                'make_person_lanes.py', 'make_personaudit_lanes.py', 'make_personcard_lanes.py', 'make_status_lanes.py', 'nextver_fix_lib.py',
                'person_lib.py', 'score_keynet_fix.py', 'score_person.py', 'score_personaudit.py', 'score_personcard.py', 'score_status2.py',
                'test_nextver_fix_ladder.py', 'test_person_cards_ladder.py', 'test_person_ladder.py',
                # added by the readmefix3 builder (2026-12-08): the person pass's checked-rows script, written after the second round,
                # and the re-screen of the keyword net's hand-ins (docs/waves/NEXTVER_FIXROUND_BRIEF.md), released by the second round
                'make_person_rows_checked.py', 'rescreen_keynet.py',
                # added by the readmefix9 builder (2026-12-09): the next version's text-layer screen and OCR of pages (written 2026-12-08/09,
                # after the parts table of v1.12; they make the next version's given text, which no release of version 2026-12-07c carries)
                'ladder_text_layer.py', 'ocr_pages.py', 'regen_given_text.py', 'screen_text_layer.py'}
NEXT_VERSION_CONTRACTS = {'COMMON_keynet_v1.md', 'COMMON_structure_v1.md', 'ADDENDUM_thirdaudit_keynet_v1.md',
                          'COMMON_keynet_v1_1.md', 'COMMON_person_v1.md', 'COMMON_personaudit_v1.md'}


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
    O = STAGE + '/parts.tsv'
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
    ]
    for pl in posted_places():      # before the patterns of the figure folders, so that these lines name what the files are
        lines += [(f'{pl}/build/*', 'analysis', 'a figure pack: the scripts and inputs that rebuild the pictures or tables of this folder'),
                  (f'{pl}/REPRODUCE.md', 'analysis', 'a figure pack: how to rebuild and check this folder, and what the last rebuild gave'),
                  (f'{pl}/RUN*.txt', 'analysis', 'a figure pack: the record of its trials'), (f'{pl}/PACK.tsv', 'analysis', 'a figure pack: every file of the pack'),
                  (f'{pl}/check_figure.py', 'analysis', 'a figure pack: the check of every element of the picture (not an analysis script)')]
    lines += [
        ('activities/*', 'analysis', 'activities under the tests'), ('figure/*', 'analysis', 'the figures'),
        ('figures/*', 'analysis', 'topic figures drawn from the frozen tables, each with its claim table (staged by scripts/stage_story_figures.py)'), ('cuts/*', 'analysis', 'cuts of the catalogue'),
        ('posted/*', 'analysis', 'the pictures the author posted that are not among the topic figures, each with its element and claim tables, the pictures as X served them (served/) and their match with every PNG of the repository (match.tsv) (staged by scripts/stage_posted.py)'),
        ('POSTED.md', 'analysis', 'which post shows which file of the repository'),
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
        ('llms.txt', 'data', QL + 'where a browsing chatbot starts'),
        ('AGENTS.md', 'both', 'each part writes its own: the data part\'s query layer (how a coding agent answers from a clone), the analysis '
                              'part the route from the rows to every table and picture (release v1.4)'),
        ('QUERY.md', 'data', QL + 'worked questions with their SQL and real results'),
    ]
    for f in sorted(os.listdir(P + '/lanes')):
        if f.endswith('.md') and f in NEXT_VERSION_CONTRACTS:
            lines.append((f'method/contracts/{f}', 'none', 'a contract of the next version\'s readings; released with that version'))
        elif f.endswith('.md'):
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
             and not f.startswith('fieldcheck_items') and not any(x in f for x in SET_ASIDE) and '.v1' not in f)] + LATER_TABLES
    for f in later:
        if f in ROW_TABLES or f.startswith('struck_text_') or not os.path.exists(f'{R}/{f}'):
            continue
        if f == 'third_reading_docs.tsv':
            continue
        lines.append((f'method/checks/{f}', 'analysis', 'a check after the rows: ' + (test_fields(f'{R}/{f}') or 'part of the analysis')))
    lines.append(('method/checks/place_mapping.tsv', 'analysis', 'the cuts\' joining of place spellings'))
    lines.append(('method/checks/doc_status_recheck.tsv', 'analysis', 'the second reading of the status of the four documents the known errors of the posted figures name (release v1.4)'))
    for f in README_CHECK_TABLES:
        if not os.path.exists(f'{R}/{f}'):
            sys.exit(f'{R}/{f} is missing: nothing written')
        lines.append((f'method/checks/{f}', 'analysis', 'a check of the release texts: the statements found not to hold (planted figures left out) and their dispositions'))
    # readmefix5 (ruling 4): how many statements each README check read, counted from each lane's verdicts.tsv
    if not os.path.exists(f'{R}/readme_check_statements.tsv'):
        sys.exit(f'{R}/readme_check_statements.tsv is missing: nothing written')
    lines.append(('method/checks/readme_check_statements.tsv', 'analysis', 'the README checks: statements each read and its verdicts (scripts/count_readme_check_statements.py, from the lanes\' own tables)'))
    # readmefix6: the statements that rest on the author's record (generated by build_release.py) and the statements not yet checked
    lines.append(('method/checks/authors_record_statements.tsv', 'analysis', 'the statements of the texts that rest on the author\'s record (generated by scripts/build_release.py from data/release/authors_record_sources.tsv)'))
    if os.path.exists(f'{R}/readme_run_statements.tsv'):      # readmefix6 (design note A1 a): statements about a run against its record
        lines.append(('method/checks/readme_run_statements.tsv', 'analysis', 'the statements of the texts about a run, each with whether the run\'s record in this repository carries it (scripts/list_run_statements.py)'))
    for f in CHANGED_TABLES:
        if os.path.exists(f'{R}/{f}'):
            lines.append((f'method/checks/{f}', 'analysis', 'the README checks: the statements of the texts changed since a check, which the CHANGES entries count as not yet checked'))
    # readmefix8 (round 12): the record of the runs under the standard library alone (AGENTS.md names it), and the fields of the CHANGES
    # entries the build makes from its templates (scripts/check_changes_entry.py)
    lines.append(('method/checks/stdlib_checks.tsv', 'analysis', 'the run of every check command under the standard library alone, one line per command with the copies it ran on (data/release/stdlib_checks.tsv; AGENTS.md names it)'))
    lines.append(('method/checks/changes_entry_fields.tsv', 'analysis', 'the fields of the CHANGES entries made from the build\'s templates, each with the table and rule it is counted from (generated by scripts/build_release.py)'))
    # readmefix9 (round 15): the known errors of version 2026-12-07c, a page at the top and the tables behind it (scripts/stage_known_errors.py)
    lines.append(('KNOWN_ERRORS.md', 'analysis', 'the known errors of version 2026-12-07c found after it was published, every figure counted from method/checks/known_errors/ (generated by scripts/build_release.py)'))
    lines.append(('method/checks/known_errors/*', 'analysis', 'the tables behind KNOWN_ERRORS.md (staged by scripts/stage_known_errors.py into data/release/known_errors/)'))
    for f in KEYS:
        if not os.path.exists(f'{P}/data/keys/{f}'):
            sys.exit(f'{P}/data/keys/{f} is missing: nothing written')
        lines.append((f'method/keys/{f}', 'analysis', 'a key or score of a finished check whose count a released text states (method/keys/README.md)'))
    lines.append(('method/keys/README.md', 'analysis', 'what each key is, which script scored it, and the command that recounts each stated count'))
    for f in sorted(os.listdir(P + '/scripts')):
        if not f.endswith(('.py', '.sh')):
            continue
        if f in NOT_RELEASED:      # part `none`: build_release.py emits it in neither part and does not count it as unassigned
            why = ('a tool that made, staged or tried the figure packs (the packs stand in their folders); not a step of the analysis; not released'
                   if f in PACK_TOOLS else 'made method/checks/doc_status_recheck.tsv from the working tables of the next catalogue version; not released'
                   if f == 'make_doc_status_recheck.py' else 'wrote the names of the compiler\'s messages in the figure packs and the staged tables; not a step of the analysis; not released'
                   if f == 'owner_message_names.py' else 'a tool for checking texts drafted elsewhere from the catalogue; not a step of the analysis; not released')
            lines.append((f'method/scripts/{f}', 'none', why))
            continue
        if f in NEXT_VERSION:
            lines.append((f'method/scripts/{f}', 'none', 'a script of the next version\'s readings; released with that version'))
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
