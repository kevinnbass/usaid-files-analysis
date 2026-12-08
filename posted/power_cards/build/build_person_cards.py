#!/usr/bin/env python3
"""build_person_cards.py: draws the ten Samantha Power cards (build power-v10) from the checked rows, the story and the person file,
and checks them. The card builder of the usaid project (its scripts/build_person_cards.py, sha256
0feb2415ee656ef3075ca55c8d54b64309167a205363c7faff5d5fa470c2f403, the script that built power-v10), repackaged to run from inside the
two public repositories. Every drawing rule and every check is the project's, unchanged; what changed is listed below.

Run (from anywhere):
  python3 -I -B posted/power_cards/build/build_person_cards.py --build-id power-v10 --data <data repository> --out <new folder> --png
  python3 -I -B posted/power_cards/build/build_person_cards.py --check <built folder> --data <data repository>
Options:
  --analysis <folder>  root of the analysis repository (default: the repository this file stands in, three folders up)
  --data <folder>      root of the data repository (needed: text/<doc_id>.txt for the pages, documents.tsv for the posted titles,
                       rows.jsonl for the places and organisations of the name check)
  --out <folder>       a folder that does not exist yet (default: ./power_cards_build, with -2, -3 ... added if it exists); nothing
                       is ever written over
  --rows, --story, --person   default: data/rows_checked.jsonl, data/story.tsv, data/person.json of this pack
  --png                capture every card with a browser (capture_person_cards.py beside this file, run by the same Python) and
                       join them into set-long.png
  --browser auto|chromium|chrome   auto (default, as the project's capture): Playwright's own Chromium if it is installed, else
                       Google Chrome; chromium: Playwright's own only; chrome: Google Chrome only (Playwright channel "chrome")
  --build-id, --sample, --date, --plant, --check: as in the project (a SAMPLE build takes only sample rows; --plant makes a control
                       build with faults planted on purpose, for the audit lanes; --check re-runs every check on a built folder)
Writes into --out: card-<n>.html (+ card-<n>.png and set-long.png with --png), elements.tsv, record.tsv, BUILD.md, BUILD.json.
The build stops (exit 1) when any check fails; BUILD.md then lists the failures.
Needs Python 3 (tested 3.14.4), Pillow (set-long.png; measuring text, used only by timeline cards) and, for --png, playwright and a
Chromium-family browser; the fonts Inter and Noto Serif at the paths the page names (REPRODUCE.md).

Changes from the project's script (nothing else differs):
- Roots: the project's $USAID_PROJECT / $USAID_OUT roots and its lane root are gone; --analysis, --data and --out replace them, and the
  inputs default to this pack's data/ and build/inputs/.
- Posted titles: the data repository's documents.tsv (column title_on_usaid_gov) instead of the project's
  data/record/official_listing.tsv (column title): the same 459 titles, letter for letter.
- Page texts: the data repository's text/<doc_id>.txt instead of the project's data/given_text/<doc_id>.txt: the same bytes.
- Places and organisations for the name check (N1): the data repository's rows.jsonl instead of the project's
  data/rows/rows_v2.version-2026-12-07c.jsonl: the same country and counterpart fields, row for row.
- The test names (a tests card only; power-v10 has none): TESTS.md of the analysis repository.
- The inventory of pages that name her: build/inputs/INVENTORY_pages.tsv (the project's data/rows/power/INVENTORY_pages.tsv).
- record.tsv: the `how` of the two counts of the sources card read from those files (10:src.files, 10:src.pages_named) names the
  repository files; BUILD.md and BUILD.json give paths relative to the analysis repository; the PNG capture runs under the same
  Python as this script and the browser can be chosen; --out must be a new folder.
"""
import argparse, collections, copy, csv, hashlib, html, html.parser, io, json, os, re, sqlite3, subprocess, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)                         # the pack: posted/power_cards/ of the analysis repository
ANALYSIS = os.path.dirname(os.path.dirname(PACK))    # the analysis repository (--analysis)
DATA = ''                                            # the data repository (--data): text/, documents.tsv, rows.jsonl
INPUTS = os.path.join(HERE, 'inputs')                # inputs that are in neither repository
BROWSER = 'auto'                                     # --browser


def set_roots(analysis=None, data=None):
    global ANALYSIS, DATA
    if analysis:
        ANALYSIS = os.path.abspath(analysis)
    if data:
        DATA = os.path.abspath(data)
    if not DATA or not os.path.isfile(os.path.join(DATA, 'documents.tsv')) or not os.path.isdir(os.path.join(DATA, 'text')):
        raise SystemExit(f'--data must name the root of the data repository (documents.tsv, text/): {DATA or "not given"}')


def text_dir():
    return os.path.join(DATA, 'text')


def rel(path):
    """A path as BUILD.md and BUILD.json give it: relative to the analysis repository when it stands inside it."""
    a = os.path.abspath(path)
    return os.path.relpath(a, ANALYSIS) if a.startswith(ANALYSIS.rstrip('/') + '/') else a

KINDS = ['said', 'did', 'asked_of_her', 'prepared_for_her', 'planned_for_her', 'said_of_her']
HOWS = ['done', 'planned', 'prepared', 'asked']
KIND_HOW = {'said': {'done'}, 'did': {'done'}, 'asked_of_her': {'asked'}, 'prepared_for_her': {'prepared'},
            'planned_for_her': {'planned'}, 'said_of_her': set(HOWS)}
KIND_OWN_HOW = {'said': 'done', 'did': 'done', 'asked_of_her': 'asked', 'prepared_for_her': 'prepared', 'planned_for_her': 'planned',
                'said_of_her': 'done'}
KIND_SHORT = {'said': 'her words', 'did': 'her act', 'asked_of_her': 'asked of her', 'prepared_for_her': 'prepared for her',
              'planned_for_her': 'planned for her', 'said_of_her': 'said of her'}
SHAPE = {'said': 'circle', 'did': 'square', 'asked_of_her': 'diamond', 'prepared_for_her': 'triangle', 'planned_for_her': 'chevron',
         'said_of_her': 'hexagon'}
KIND_COLOR = {'said': '#9A3E20', 'did': '#C96442', 'asked_of_her': '#3B4A5E', 'prepared_for_her': '#6F7B62', 'planned_for_her': '#77736A',
              'said_of_her': '#4A4843'}
# The quote slot's label is set by the row's kind and nothing else (check A1).
QLABEL = {'said': 'Her words, as the document gives them', 'prepared_for_her': 'Prepared for her', 'planned_for_her': 'A plan',
          'asked_of_her': 'Asked of her', 'said_of_her': 'Said of her', 'did': 'Reported of her'}
QNOTE = {'prepared_for_her': 'Words drafted for her. This document does not show she used them.',
         'planned_for_her': 'A plan. This document does not show it happened.',
         'asked_of_her': 'A request made of her. This document does not show her answer.',
         'said_of_her': 'Another writer’s words about her.', 'did': 'A document’s account of what she did.',
         'said': 'The document attributes these words to her.'}
QCLASS = {'said': 'her', 'did': 'of', 'said_of_her': 'of', 'prepared_for_her': 'prep', 'planned_for_her': 'prep', 'asked_of_her': 'prep'}
# Round 2 (check A4): the key under the quotations names only the box styles the card draws, in words true of the drawing.
QKEY_CLAUSE = {'her': 'an orange bar marks her own words as a document records them',
               'of': 'a grey bar marks a document’s account of her, or another writer’s words about her',
               'prep': 'a dashed, hatched box marks words drafted for her, a plan or a request'}
QKEY_LEAD = 'Each quotation is word for word from its page.'
QKEY_FIND = {'her': r'her own words', 'of': r'account of her|words about her', 'prep': r'drafted for her|a plan or a request'}
ROW_FIELDS = ['row_id', 'doc_id', 'page', 'quote', 'kind', 'what', 'how_shown', 'date_printed', 'date_where', 'counterparts', 'topic',
              'tests', 'status_words', 'episode', 'episode_label', 'speaker', 'doc_title', 'doc_address']
ROW_OPTIONAL = ['date_iso', 'sample', 'tests_why', 'why_her', 'named_on_page', 'attributed_by', 'note', 'passage', 'passage_rows',
                'passage_files', 'passage_kind', 'role', 'readers', 'auditors']
# Round 2: a passage is one stretch of quoted words (rule A, passage_groups); its kind is the first kind of its rows in this order.
PASSAGE_KIND_ORDER = ['said', 'did', 'asked_of_her', 'planned_for_her', 'prepared_for_her', 'said_of_her']
PASSAGE_FIELDS = ['passage', 'passage_rows', 'passage_files', 'passage_kind']
# The supervisor's judged field per row (data/rows/power/episodes.tsv): whether a row reports something as held, asked, ...
ROLES = ['held', 'asked', 'arranged', 'planned', 'prepared', 'follow_up', 'declined', 'mention']
ROLE_WORDS = {'held': 'reported as held', 'asked': 'requests', 'arranged': 'arrangements', 'planned': 'plans',
              'prepared': 'prepared for her', 'follow_up': 'follow-up', 'declined': 'declined', 'mention': 'mentions'}
DEAL_DEF = ('A passage is one stretch of quoted words; the same words in two files count once, and a passage that does two things '
            'is counted under both. “Reported as held” covers meetings, calls and other contacts a file reports as made.')
DEAL_LIMITS = [({'asked', 'arranged', 'planned'}, 'A request or a plan does not show a meeting.'),
               ({'prepared'}, 'A text prepared for her does not show she used it.')]
DEAL_COLS = {'passages': ('Passages', 'passage'), 'files': ('Files', 'doc_id')}
# A sentence that says something took place, was held, or that she met someone needs rows with role = held (check A2, round 2).
HELD_RE = re.compile(r"\b(?:took|take|takes|taking)\s+place\b|\bheld\b|\bmet\b|\bmeets\b", re.I)
# The unit word beside a printed number and what it must count (check P1).
UNIT_OF = {'passage': 'passage', 'passages': 'passage', 'row': 'row_id', 'rows': 'row_id', 'file': 'doc_id', 'files': 'doc_id',
           'document': 'doc_id', 'documents': 'doc_id', 'page': 'page', 'pages': 'page', 'event': 'episode', 'events': 'episode',
           'episode': 'episode', 'episodes': 'episode'}
FORMS = ['lead', 'timeline', 'rows', 'quote', 'who', 'tests', 'sources']
KICKER = {'timeline': 'In date order', 'rows': 'Every dated row', 'quote': 'In the documents’ words', 'who': 'Named with her',
          'tests': 'The six tests', 'sources': 'What was read'}
KICKER_DEAL = 'Episode by episode'
TITLE_ROOM = 90           # a posted title longer than this is cut at its end (a word boundary, then "…") on the rows card only
STORY_COLS = ['card', 'kind', 'headline', 'point', 'follows', 'proving_rows', 'spec']
# Sentences the set must carry (check S1); the word-list checks do not apply to them.
LIMITS = {
    'selection': 'The administration chose which files to post, so nothing here is a share of her work or the agency’s.',
    'prepared': 'A document prepared for her does not show she used it.',
    'request': 'A meeting request does not show a meeting.',
    'plan': 'A plan does not show that it happened.',
    'motive': 'A record shows a date, not a motive.',
}
TESTS_SENTENCE = ('The six tests are the author’s choice of what to look for in these files, named as in TESTS.md; a row meets a '
                  'test when its quoted words show it. Meeting a test describes what a document shows, not a finding that '
                  'anything was improper.')
LIMIT_KEYS = list(LIMITS)
SAMPLE_FOOT = 'SAMPLE built from sample rows mapped by script. Not a finding; never to be shown.'
TRIAL_FOOT = 'TRIAL build from rows, episodes and a story made up to test the builder. Not a finding; never to be shown.'
# Word lists (checks W1 motive, W2 share of the agency's work, W3 what the public believes); quotations and LIMITS are exempt.
MOTIVE = [r'\bbecause\b', r'\bin order to\b', r'\bso that\b', r'\bmotiv', r'\bto curry\b', r'\bin exchange\b', r'\bquid pro quo\b',
          r'\bin return for\b', r'\bpayback\b', r'\bin a bid to\b', r'\bwhy she\b', r'\bher (?:goal|aim|purpose|reason)s?\b',
          r'\bto (?:please|reward|repay|win over|silence|punish)\b', r'\bagenda\b', r'\bscheme\b', r'\bulterior\b', r'\bcover for\b']
SHARE = [r'\bmost of\b', r'\bmajority\b', r'\bmostly\b', r'\bmainly\b', r'\bprimarily\b', r'\blargely\b', r'\bbulk of\b', r'\bshare of\b',
         r'\bpercent of\b', r'%', r'\bhalf of\b', r'\bthe agency’?\'?s work\b', r'\bUSAID’?\'?s work\b', r'\btypical\b', r'\bdominat',
         r'\bfocus of (the agency|USAID)\b', r'\bwhat USAID (did|does|was)\b']
PUBLIC = [r'\bthe public\b', r'\bpublic (opinion|believes?|thinks?|knows?)\b', r'\bAmericans (believe|think|know|assume)\b', r'\bvoters\b',
          r'\bmost people\b', r'\beveryone knows\b', r'\bwidely (believed|assumed|known)\b', r'\btaxpayers (think|believe)\b',
          r'\bcommonly believed?\b', r'\bpeople (believe|think|assume)\b']
# Verbs that say she said or did something (check A2); passive forms (was asked, was briefed) do not count.
SPEECH = ['said', 'says', 'told', 'tells', 'wrote', 'writes', 'stated', 'states', 'declared', 'announced', 'urged', 'urges', 'pressed',
          'presses', 'demanded', 'called', 'calls', 'praised', 'warned', 'raised', 'promised', 'pledged', 'argued', 'insisted',
          'asked', 'asks', 'requested', 'spoke', 'speaks', 'proposed', 'proposes', 'pushed', 'pushes']
DEED = ['met', 'meets', 'agreed', 'agrees', 'launched', 'launches', 'signed', 'signs', 'approved', 'approves', 'decided', 'decides',
        'travelled', 'traveled', 'visited', 'visits', 'hosted', 'hosts', 'attended', 'attends', 'joined', 'joins', 'delivered',
        'funded', 'funds', 'ordered', 'orders', 'created', 'established', 'led', 'leads', 'committed', 'accepted', 'accepts',
        'did', 'gave', 'gives', 'went', 'chose', 'backed', 'endorsed', 'used', 'uses']
PASSIVE = {'was', 'were', 'been', 'be', 'being', 'is', 'are', 'get', 'got'}
ORG_WORDS = {'Foundation', 'Institute', 'University', 'Council', 'Center', 'Centre', 'Department', 'Ministry', 'Agency', 'Network', 'Fund',
             'Group', 'Company', 'Inc', 'Media', 'News', 'Association', 'Committee', 'Office', 'Bureau', 'Commission', 'Union', 'Program',
             'Project', 'Initiative', 'Corporation', 'Corp', 'LLC', 'Ltd', 'Partners', 'Alliance', 'Coalition', 'Service', 'Services', 'Party',
             'Movement', 'Society', 'School', 'Bank', 'International', 'Global', 'Watch', 'Lab', 'Labs', 'Trust', 'Embassy', 'Mission',
             'Government', 'Parliament', 'Senate', 'House', 'Forum', 'Platform', 'Radio', 'Television', 'TV', 'Press', 'Times', 'Post'}
NUMWORDS = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
            'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17,
            'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'once': 1, 'twice': 2}
TITLED = (r'(?:Mr|Ms|Mrs|Dr|Ambassador|Administrator|Counselor|Counsellor|Envoy|Secretary|Senator|Representative|Rep|Sen|Chair|'
          r'Chairman|Director|Deputy|DA|AA|DAA|CDDRO|President|CEO|COO|CFO|Minister|Commissioner|General|Governor|Professor|Prof|'
          r'Coordinator|Spokesperson|Chief|Officer|Adviser|Advisor|Undersecretary|Under Secretary)\.?')
MONTHS = {m: i + 1 for i, m in enumerate(['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september',
                                          'october', 'november', 'december'])}
MONTHS.update({'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'jun': 6, 'jul': 7, 'aug': 8, 'sep': 9, 'sept': 9, 'oct': 10, 'nov': 11, 'dec': 12})
MON_ABBR = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
MARK = re.compile(r'^===== page (\d+) \[[^\]]+\] =====$', re.M)
FONTS = ("@font-face{font-family:'Inter';font-weight:400;src:url('file:///usr/share/fonts/opentype/inter/Inter-Regular.otf');}"
         "@font-face{font-family:'Inter';font-weight:500;src:url('file:///usr/share/fonts/opentype/inter/Inter-Medium.otf');}"
         "@font-face{font-family:'Inter';font-weight:600;src:url('file:///usr/share/fonts/opentype/inter/Inter-SemiBold.otf');}"
         "@font-face{font-family:'Inter';font-weight:700;src:url('file:///usr/share/fonts/opentype/inter/Inter-Bold.otf');}"
         "@font-face{font-family:'Noto Serif';font-weight:400;src:url('file:///usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf');}"
         "@font-face{font-family:'Noto Serif';font-weight:700;src:url('file:///usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf');}")
CSS = FONTS + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:430px;background:#FAF9F5;color:#141413;font-family:'Inter',system-ui,sans-serif;font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}
body{padding:17px 20px 15px;display:flex;flex-direction:column}
body.card{min-height:538px}
body.lead{min-height:538px}
body.lead .foot{margin-top:auto}
svg{display:block}
b{font-weight:700}
.mast{display:flex;justify-content:space-between;align-items:baseline;font-size:8.8px;letter-spacing:1.5px;font-weight:700;color:#77736A;text-transform:uppercase;padding-bottom:9px;border-bottom:1px solid #E1DCD0}
.mast .pg{letter-spacing:0.6px;color:#4A4843;white-space:nowrap;margin-left:10px}
.mast.sample span:first-child{color:#B3261E}
.who{margin-top:15px}
.name{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:28px;letter-spacing:-0.5px;line-height:1.1}
.role{font-size:11.5px;color:#4A4843;margin-top:6px;line-height:1.35;font-weight:500}
.hero{margin-top:22px;padding-left:13px;border-left:3px solid #C96442}
.hero .n{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:66px;letter-spacing:-2px;line-height:0.98}
.hero .l{font-size:15.5px;font-weight:600;margin-top:8px;line-height:1.28}
.hero .s{font-size:11px;color:#4A4843;margin-top:6px;line-height:1.4}
.pts{list-style:none;margin-top:18px;border-top:1px solid #E1DCD0;padding-top:4px}
.pts li{position:relative;padding:9px 0 9px 15px;font-size:12.8px;line-height:1.42;color:#141413;border-bottom:1px solid #EEEBE2}
.pts li:last-child{border-bottom:0}
.pts li:before{content:"";position:absolute;left:0;top:15px;width:5.5px;height:5.5px;background:#C96442;border-radius:1px}
.foot{margin-top:12px;padding-top:9px;border-top:1px solid #E1DCD0;font-size:9.4px;line-height:1.45;color:#77736A}
.foot b{color:#4A4843;font-weight:600}
.foot .smp{color:#B3261E;font-weight:700}
.ph{margin-top:12px}
.ph .k{font-size:9.2px;letter-spacing:1.2px;text-transform:uppercase;font-weight:700;color:#9A3E20}
.ph h2{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:20.5px;line-height:1.18;letter-spacing:-0.3px;margin-top:5px}
.box{background:#FFFFFF;border:1px solid #E1DCD0;border-radius:9px;padding:12px 13px 10px;margin-top:11px}
.box.chart{padding:9px 0 8px}
.sec{font-size:9.2px;letter-spacing:1.1px;text-transform:uppercase;font-weight:700;color:#77736A;margin-bottom:7px}
.note{font-size:10.4px;line-height:1.45;color:#4A4843;margin-top:8px}
.note.in{padding:0 13px}
.lim{font-size:10.8px;line-height:1.48;color:#4A4843}
.lim b{color:#141413}
.lgd{display:flex;flex-wrap:wrap;gap:4px 12px;padding:8px 13px 0;margin-top:6px;border-top:1px solid #EEEBE2;font-size:9.6px;color:#4A4843;line-height:1.3}
.lgd span.i{display:inline-flex;align-items:center;gap:4px;white-space:nowrap}
.lgd svg{display:inline-block}
.feed{list-style:none;position:relative;margin-left:2px}
.feed li{position:relative;padding:0 0 8px 0;display:grid;grid-template-columns:78px 1fr;gap:0 7px;align-items:baseline;border-bottom:1px solid #F1EEE6;margin-bottom:7px}
.feed li:last-child{border-bottom:0;margin-bottom:0;padding-bottom:0}
.feed .d{font-size:9.8px;font-weight:700;color:#4A4843;line-height:1.35}
.feed .x{font-size:11px;line-height:1.38}
.feed .src{display:block;font-size:9.3px;color:#77736A;line-height:1.3;margin-top:2px}
.yr{font-size:9px;letter-spacing:1.1px;font-weight:700;color:#9A3E20;margin:14px 0 6px;padding-top:8px;border-top:1.5px solid #E1DCD0}
.yr:first-child{margin-top:0;padding-top:0;border-top:0}
.tg{display:inline-block;font-size:7.2px;letter-spacing:0.6px;font-weight:700;padding:1.2px 4px;border-radius:3px;margin-right:5px;vertical-align:1.2px;text-transform:uppercase;background:#F8ECE6;color:#9A3E20;border:1px solid #F8ECE6}
.tg.hollow{background:#FFFFFF;color:#3B4A5E;border:1px dashed #3B4A5E}
.qblk{border-radius:8px;padding:10px 12px 10px;margin-top:10px}
.qblk.her{background:#FFFFFF;border:1px solid #E1DCD0;border-left:4px solid #C96442}
.qblk.of{background:#FFFFFF;border:1px solid #E1DCD0;border-left:4px solid #77736A}
.qblk.prep{border:1.5px dashed #3B4A5E;background:repeating-linear-gradient(135deg,#F3F1EC 0 5px,#FFFFFF 5px 10px)}
.qlab{display:inline-block;font-size:8px;letter-spacing:0.8px;font-weight:700;text-transform:uppercase;padding:2px 6px;border-radius:3px}
.qblk.her .qlab{background:#C96442;color:#FFFFFF}
.qblk.of .qlab{background:#EEEBE2;color:#4A4843}
.qblk.prep .qlab{background:#FFFFFF;color:#3B4A5E;border:1px solid #3B4A5E}
.qn{font-size:9.6px;color:#4A4843;margin-top:4px;line-height:1.35}
.qt{font-family:'Noto Serif',Georgia,serif;font-size:13.6px;line-height:1.45;margin-top:7px;color:#141413}
.qblk.prep .qt{color:#3B3A36}
.qs{font-size:9.8px;color:#4A4843;margin-top:6px;line-height:1.4}
.qs b{font-weight:600}
table{width:100%;border-collapse:collapse;table-layout:fixed}
th{font-size:8.4px;letter-spacing:0.8px;text-transform:uppercase;color:#77736A;font-weight:700;text-align:right;padding:0 0 5px 6px;vertical-align:bottom;line-height:1.25}
th:first-child{text-align:left;padding-left:0}
th.n{width:56px}
td{font-size:12px;padding:7px 0 7px 6px;border-top:1px solid #EEEBE2;vertical-align:top;text-align:right;font-weight:700}
td:first-child{text-align:left;padding-left:0;font-weight:600}
td .ln{display:block;color:#4A4843;font-size:10.2px;font-weight:400;margin-top:3px;line-height:1.35}
td .ln [data-el]{white-space:nowrap}
.tl{padding:7px 0 8px;border-top:1px solid #EEEBE2}
.tl:first-of-type{border-top:0;padding-top:0}
.tl .tn{display:flex;justify-content:space-between;gap:8px;font-size:11.8px;font-weight:600;line-height:1.3}
.tl .tn .v{font-weight:700;white-space:nowrap}
.tl .bar{display:flex;height:8px;border-radius:2px;overflow:hidden;background:#EEEBE2;margin:5px 0 4px}
.tl .bar i{display:block;height:100%}
.tl .bar i.done{background:#C96442}
.tl .bar i.hollow{background:repeating-linear-gradient(135deg,#3B4A5E 0 2px,#FFFFFF 2px 5px)}
.tl .br{font-size:10px;color:#4A4843}
.doc{font-size:9.6px;line-height:1.34;color:#141413;padding:3px 0;border-top:1px solid #F1EEE6}
.doc:first-of-type{border-top:0}
.sp{flex:1 1 auto}
'''

# ----------------------------------------------------------------------------------------------------------- small helpers
def ws(s):
    return re.sub(r'\s+', ' ', str(s)).strip()


def norm_page(s):
    """The quote rule of scripts/check_rows.py: NFC, no-break space and soft hyphen, white space collapsed."""
    s = unicodedata.normalize('NFC', s).replace(' ', ' ').replace('­', '')
    return re.sub(r'\s+', ' ', s).strip()


def fold_marks(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub('[\u200b\u200c\u200d\u2060\ufeff\u00ad]', '', s)
    for x, y in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"'), ('\u2013', '-'), ('\u2014', '-')):
        s = s.replace(x, y)
    return re.sub(r'\s+', ' ', s).strip()


# ----------------------------------------------------------------------------------------------------------- passages (rule A)
def passage_fold(s):
    """The folding of rule A: fold_marks (NFKC, zero-width characters dropped, curly marks and long dashes straightened, white space
    collapsed), then case folded."""
    return fold_marks(s).casefold()


def dates_agree(a, b):
    """Two date_iso values agree when one is the other or a less precise form of it (2022-07 and 2022-07-18)."""
    return not a or not b or a.startswith(b) or b.startswith(a)


def passage_groups(rows):
    """Rule A of the round-2 brief, the one implementation (scripts/make_person_rows_checked.py and the builder's V0 both call it).
    Two rows are one passage when, after passage_fold: (i) same doc_id and page, and the quotations are equal or one contains the
    other with the shorter at least 25 characters; or (ii) another file or page, the quotations are equal and at least 40 characters
    long, or one contains the other with the shorter at least 40 characters, and it is not the case that both rows carry a date_iso
    and the two differ. Rows linked so are one passage (the links are
    followed through: a row equal to one row of a passage joins it). Nothing else is merged.
    Returns dict(groups=[[row index, ...] in row order] in order of first row, links=[(i, j, 'i'|'ii')], near=[(i, j, reason, chars)]
    for pairs that came close and stand in two passages, conflicts=[group number] whose rows carry dates on different days)."""
    n = len(rows)
    q = [passage_fold(r.get('quote', '')) for r in rows]
    par = list(range(n))

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    links, close = [], []
    for i in range(n):
        a = rows[i]
        for j in range(i + 1, n):
            b = rows[j]
            short, long_ = (q[i], q[j]) if len(q[i]) <= len(q[j]) else (q[j], q[i])
            contained = short in long_
            if not contained:
                continue
            equal = q[i] == q[j]
            if a['doc_id'] == b['doc_id'] and a['page'] == b['page']:
                if equal or len(short) >= 25:
                    links.append((i, j, 'i')); par[find(i)] = find(j)
                else:
                    close.append((i, j, 'same page: the contained quotation is shorter than 25 characters', len(short)))
            elif equal:
                di, dj = a.get('date_iso') or '', b.get('date_iso') or ''
                if len(short) >= 40 and not (di and dj and di != dj):
                    links.append((i, j, 'ii')); par[find(i)] = find(j)
                elif len(short) < 40:
                    close.append((i, j, 'equal in another file or page, shorter than 40 characters', len(short)))
                else:
                    close.append((i, j, f'equal in another file or page, dates differ ({di}, {dj})', len(short)))
            else:
                # 2026-12-08, after the second card audit (finding power-v9-F033): the same sentence stood in two files, one reader
                # had quoted it whole and one in part, and the two counted as two passages although the cards say the same words in
                # two files count once. One quotation wholly inside the other, at least 40 characters, with no differing dates,
                # is the same stretch of words.
                di, dj = a.get('date_iso') or '', b.get('date_iso') or ''
                if len(short) >= 40 and not (di and dj and di != dj):
                    links.append((i, j, 'ii')); par[find(i)] = find(j)
                elif len(short) < 40:
                    close.append((i, j, 'one contains the other across files or pages, the contained one shorter than 40 characters', len(short)))
                else:
                    close.append((i, j, f'one contains the other across files or pages, dates differ ({di}, {dj})', len(short)))
    order, groups = {}, []
    for i in range(n):
        k = find(i)
        if k not in order:
            order[k] = len(groups); groups.append([])
        groups[order[k]].append(i)
    gi = {i: order[find(i)] for i in range(n)}
    near = [c for c in close if gi[c[0]] != gi[c[1]]]
    conflicts = []
    for g, members in enumerate(groups):
        ds = sorted({rows[i].get('date_iso') or '' for i in members} - {''})
        if any(not dates_agree(x, y) for x in ds for y in ds):
            conflicts.append(g)
    return dict(groups=groups, links=links, near=near, conflicts=conflicts, group_of=gi)


def passage_fields(rows, members):
    """passage_rows, passage_files, passage_kind and the passage's date for the rows of one passage."""
    kinds = {rows[i]['kind'] for i in members}
    ds = sorted({rows[i].get('date_iso') or '' for i in members} - {''}, key=len)
    return dict(passage_rows=len(members), passage_files=sorted({rows[i]['doc_id'] for i in members}),
                passage_kind=next((k for k in PASSAGE_KIND_ORDER if k in kinds), ''), date=(ds[-1] if ds else ''))


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def fmt_n(n):
    return f'{n:,}'


def resolve(path):
    """An input path: absolute as given; relative: under the analysis repository if it is there, else from the current folder."""
    if os.path.isabs(path):
        return path
    if os.path.exists(os.path.join(ANALYSIS, path)):
        return os.path.join(ANALYSIS, path)
    return os.path.abspath(path)


def tsv(path):
    return list(csv.DictReader(open(path, newline='', encoding='utf-8'), delimiter='\t'))


def parse_date(s):
    """(iso, precision) from a printed date, or None. Precision day, month or year. Only whole dates with a year are placed."""
    s = ws(s)
    if not s or s.lower() in ('none', 'n/a', '-'):
        return None
    m = re.search(r'\b(\d{4})-(\d{2})-(\d{2})\b', s)
    if m:
        return f'{m.group(1)}-{m.group(2)}-{m.group(3)}', 'day'
    m = re.search(r'\b([A-Za-z]{3,9})\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})\b', s)
    if m and m.group(1).lower() in MONTHS:
        return f'{int(m.group(3)):04d}-{MONTHS[m.group(1).lower()]:02d}-{int(m.group(2)):02d}', 'day'
    m = re.search(r'\b(\d{1,2})\s+([A-Za-z]{3,9})\.?,?\s+(\d{4})\b', s)
    if m and m.group(2).lower() in MONTHS:
        return f'{int(m.group(3)):04d}-{MONTHS[m.group(2).lower()]:02d}-{int(m.group(1)):02d}', 'day'
    m = re.search(r'\b(\d{1,2})/(\d{1,2})/(\d{4})\b', s)
    if m:
        return f'{int(m.group(3)):04d}-{int(m.group(1)):02d}-{int(m.group(2)):02d}', 'day'
    m = re.search(r'\b([A-Za-z]{3,9})\.?,?\s+(\d{4})\b', s)
    if m and m.group(1).lower() in MONTHS:
        return f'{int(m.group(2)):04d}-{MONTHS[m.group(1).lower()]:02d}', 'month'
    m = re.fullmatch(r'(\d{4})', s)
    if m:
        return m.group(1), 'year'
    return None


def iso_precision(iso):
    return {4: 'year', 7: 'month', 10: 'day'}.get(len(iso or ''), None)


def date_value(iso):
    """A float year for the axis: day dates at their day, month dates at the middle of the month."""
    y, rest = int(iso[:4]), iso[5:]
    import datetime as _dt
    if len(iso) == 10:
        d = _dt.date(y, int(iso[5:7]), int(iso[8:10]))
    elif len(iso) == 7:
        d = _dt.date(y, int(iso[5:7]), 15)
    else:
        d = _dt.date(y, 7, 1)
    start = _dt.date(y, 1, 1)
    days = (_dt.date(y + 1, 1, 1) - start).days
    return y + (d - start).days / days


# ----------------------------------------------------------------------------------------------------------- inputs

def person_keys(raw):
    """person.json as this builder reads it. Two shapes are read: this builder's (name, office {from, to, label, source}, name_forms
    as plain strings) and the stage-1 inventory's (person, term {from, to, source}, name_forms as {id, re, case} patterns); keys of
    the first shape win where both stand. Pattern forms are used as given to find the pages that name her (sources card)."""
    p = dict(raw)
    p['name'] = raw.get('name') or raw.get('person') or ''
    off = dict(raw.get('office') or raw.get('term') or {})
    if off and not off.get('label') and off.get('from') and off.get('to'):
        off['label'] = f"{off['from'][:4]}–{off['to'][:4]}"
    p['office'] = off
    texts, pats = [], []
    for f in raw.get('name_forms') or []:
        if isinstance(f, dict) and f.get('re'):
            pats.append(re.compile(f['re'], 0 if f.get('case') else re.I))
        elif isinstance(f, str) and f.strip():
            texts.append(f.strip())
    if p['name'] and p['name'] not in texts:
        texts.append(p['name'])
    p['name_forms'] = texts
    p['_name_res'] = pats or ([re.compile('|'.join(re.escape(f).replace(r'\ ', r'\s+') for f in texts))] if texts else [])
    p['_name_desc'] = [r.pattern for r in pats] if pats else texts
    return p


class Inputs:
    def __init__(self, rows_path, story_path, person_path, sample):
        self.paths = {'rows': resolve(rows_path), 'story': resolve(story_path), 'person': resolve(person_path)}
        self.sample = sample
        self.errors = []
        self.person = person_keys(json.load(open(self.paths['person'], encoding='utf-8')))
        self.rows = [json.loads(l) for l in open(self.paths['rows'], encoding='utf-8') if l.strip()]
        self.story = tsv(self.paths['story'])
        # the posted titles: documents.tsv of the data repository (the project read data/record/official_listing.tsv: the same titles)
        self.listing = {r['id']: dict(id=r['id'], title=r['title_on_usaid_gov'], type_on_page=r['type_on_usaid_gov'], filename=r['filename'])
                        for r in tsv(os.path.join(DATA, 'documents.tsv'))}
        self._pages = {}
        aliases = self.person.get('counterpart_aliases') or {}
        for r in self.rows:
            cp = r.get('counterparts', [])
            if isinstance(cp, str):
                cp = [c.strip() for c in re.split(r';', cp) if c.strip()]
            r['counterparts'] = [aliases.get(c, c) for c in cp]
            if isinstance(r.get('tests'), str):
                r['tests'] = [t for t in re.split(r'[\s,;]+', r['tests']) if t]
            r['episode'] = r.get('episode') or ''
            r['episode_label'] = r.get('episode_label') or ''
            r['role'] = r.get('role') or ''
            r['passage'] = r.get('passage') or ''
            r['passage_kind'] = r.get('passage_kind') or ''
            iso, prec, how = '', '', ''
            if r.get('date_iso'):
                iso, prec, how = r['date_iso'], iso_precision(r['date_iso']), 'date_iso given in the row'
            else:
                pd = parse_date(r.get('date_printed', ''))
                if pd:
                    iso, prec, how = pd[0], pd[1], 'parsed from date_printed'
            r['_iso'], r['_prec'], r['_datehow'] = iso, prec, how
        self.by_id = {r['row_id']: r for r in self.rows}
        self.has_passages = bool(self.rows) and all(r['passage'] for r in self.rows)
        self.has_role = any(r['role'] for r in self.rows)
        self.passages = collections.OrderedDict()
        for r in self.rows:
            if r['passage']:
                self.passages.setdefault(r['passage'], []).append(r)
        self.limits = self.person.get('limits') if self.person.get('limits') is not None else list(LIMIT_KEYS)
        self.validate()

    def pages(self, doc):
        if doc not in self._pages:
            p = os.path.join(text_dir(), f'{doc}.txt')
            out = {}
            if os.path.exists(p):
                text = open(p, encoding='utf-8').read()
                marks = list(MARK.finditer(text))
                for i, m in enumerate(marks):
                    body = text[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
                    n = int(m.group(1))
                    out[n] = (out.get(n, '') + ' ' + norm_page(body)).strip()
            self._pages[doc] = out
        return self._pages[doc]

    def validate(self):
        e = self.errors
        seen = set()
        for i, r in enumerate(self.rows, 1):
            w = f'rows line {i} ({r.get("row_id")})'
            miss = [f for f in ROW_FIELDS if f not in r]
            if miss:
                e.append(f'V0 {w}: missing fields {miss}'); continue
            if r['row_id'] in seen:
                e.append(f'V0 {w}: row_id used twice')
            seen.add(r['row_id'])
            if r['kind'] not in KINDS:
                e.append(f'V0 {w}: kind {r["kind"]!r}')
            elif r['how_shown'] not in KIND_HOW[r['kind']]:
                e.append(f'V0 {w}: how_shown {r["how_shown"]!r} cannot go with kind {r["kind"]} (allowed {sorted(KIND_HOW[r["kind"]])})')
            if r['doc_id'] not in self.listing:
                e.append(f'V0 {w}: doc_id {r["doc_id"]!r} is not in the official listing')
            if not isinstance(r['page'], int):
                e.append(f'V0 {w}: page must be a whole number')
            if not (15 <= len(r['quote']) <= 600):
                e.append(f'V0 {w}: quote must be 15 to 600 characters')
            if not set(r['tests']) <= {f'T{k}' for k in range(1, 7)}:
                e.append(f'V0 {w}: tests {r["tests"]}')
            if r.get('date_iso'):
                if not re.fullmatch(r'\d{4}(-\d{2}(-\d{2})?)?', r['date_iso']):
                    e.append(f'V0 {w}: date_iso {r["date_iso"]!r} is not YYYY, YYYY-MM or YYYY-MM-DD')
                pd = parse_date(r.get('date_printed', ''))
                if pd and not (pd[0].startswith(r['date_iso']) or r['date_iso'].startswith(pd[0])):
                    e.append(f'V0 {w}: date_iso {r["date_iso"]} disagrees with date_printed {r["date_printed"]!r} ({pd[0]})')
            if self.sample and r.get('sample') is not True:
                e.append(f'SMP {w}: a sample build takes only rows marked "sample": true')
            if not self.sample and r.get('sample'):
                e.append(f'SMP {w}: a row marked sample cannot go into a real build')
            if r['role'] and r['role'] not in ROLES:
                e.append(f'V0 {w}: role {r["role"]!r} (allowed {", ".join(ROLES)} or empty)')
        # round 2: the passage fields, when the rows carry them, are rule A's (recomputed here from the quotations)
        if any(r['passage'] for r in self.rows):
            if not self.has_passages:
                e.append('V0 some rows carry a passage and some do not (rows of make_person_rows_checked.py carry it on every row)')
            else:
                pg = passage_groups(self.rows)
                want = {}
                for members in pg['groups']:
                    f = passage_fields(self.rows, members)
                    ids = {self.rows[i]['passage'] for i in members}
                    if len(ids) != 1:
                        e.append(f'V0 rows {[self.rows[i]["row_id"] for i in members][:6]} are one passage by rule A but carry '
                                 f'passages {sorted(ids)}')
                    for i in members:
                        r = self.rows[i]
                        want[r['row_id']] = f
                        if r.get('passage_rows') != f['passage_rows'] or list(r.get('passage_files') or []) != f['passage_files'] \
                                or r['passage_kind'] != f['passage_kind']:
                            e.append(f'V0 row {r["row_id"]}: passage fields {r.get("passage_rows")}, {r.get("passage_files")}, '
                                     f'{r["passage_kind"]!r}; rule A gives {f["passage_rows"]}, {f["passage_files"]}, {f["passage_kind"]!r}')
                for pid, rs in self.passages.items():
                    groups = {pg['group_of'][self.rows.index(r)] for r in rs}
                    if len(groups) > 1:
                        e.append(f'V0 passage {pid}: its rows {[r["row_id"] for r in rs][:6]} are {len(groups)} passages by rule A')
                for g in pg['conflicts']:
                    ms = pg['groups'][g]
                    e.append(f'V0 passage {self.rows[ms[0]]["passage"]}: its rows carry dates on different days: '
                             + ', '.join(f'{self.rows[i]["row_id"]} {self.rows[i].get("date_iso")}' for i in ms))
                self._passage_date = {}
                for pid, rs in self.passages.items():
                    ds = sorted({r['_iso'] for r in rs} - {''}, key=len)
                    self._passage_date[pid] = ds[-1] if ds else ''
        bad_lim = [k for k in self.limits if k not in LIMITS]
        if bad_lim or len(set(self.limits)) != len(self.limits):
            e.append(f'V0 person.json limits {self.limits}: each one of {LIMIT_KEYS}, once')
        if not self.sample and (self.person.get('sample') or any('SAMPLE' in (s.get('headline') or '') for s in self.story)):
            e.append('SMP the person file or the story is marked SAMPLE: only a --sample build may use it')
        if self.story and set(STORY_COLS) - set(self.story[0]):
            e.append(f'V0 story.tsv lacks columns {sorted(set(STORY_COLS) - set(self.story[0]))}')
            return
        for i, s in enumerate(self.story, 1):
            if s['card'] != str(i):
                e.append(f'V0 story line {i}: card {s["card"]!r} (cards are numbered 1..n in order)')
            if s['kind'] not in FORMS:
                e.append(f'V0 story card {i}: kind {s["kind"]!r} is not a form ({", ".join(FORMS)})')
            try:
                s['_spec'] = json.loads(s['spec'] or '{}')
            except ValueError as x:
                e.append(f'V0 story card {i}: spec is not JSON ({x})'); s['_spec'] = {}
            s['_proving'] = self.proving(s['proving_rows'])
            for pid in [x for x in re.split(r'[\s,;]+', s['proving_rows']) if x]:
                if pid not in self.by_id and not any(r['episode'] == pid for r in self.rows):
                    e.append(f'V0 story card {i}: proving row or episode {pid!r} is not in the rows')

    def proving(self, field):
        ids = [x for x in re.split(r'[\s,;]+', field or '') if x]
        out = []
        for x in ids:
            if x in self.by_id:
                out.append(self.by_id[x])
            else:
                out += [r for r in self.rows if r['episode'] == x]
        seen, res = set(), []
        for r in out:
            if r['row_id'] not in seen:
                seen.add(r['row_id']); res.append(r)
        return res


FILTER_KEYS = {'kind', 'how_shown', 'topic', 'episode', 'row_id', 'doc_id', 'counterparts', 'tests', 'date_from', 'date_to',
               'dated', 'has_tests', 'role', 'passage_kind', 'passage'}
LIST_KEYS = ('kind', 'how_shown', 'topic', 'episode', 'row_id', 'doc_id', 'role', 'passage_kind', 'passage')
COUNT_OF = ('row_id', 'passage', 'episode', 'doc_id', 'page')


def match(r, where):
    for k, v in (where or {}).items():
        if k not in FILTER_KEYS:
            raise ValueError(f'unknown filter key {k!r} (allowed {sorted(FILTER_KEYS)})')
        if k in LIST_KEYS:
            if r.get(k, '') not in v:
                return False
        elif k == 'counterparts':
            if not set(r['counterparts']) & set(v):
                return False
        elif k == 'tests':
            if not set(r['tests']) & set(v):
                return False
        elif k == 'has_tests':
            if bool(r['tests']) != bool(v):
                return False
        elif k == 'dated':
            if bool(r['_iso'] and r['_prec'] in ('day', 'month')) != bool(v):
                return False
        elif k == 'date_from':
            if not r['_iso'] or r['_iso'][:len(v)] < v[:len(r['_iso'])]:
                return False
        elif k == 'date_to':
            if not r['_iso'] or r['_iso'][:len(v)] > v[:len(r['_iso'])]:
                return False
    return True


def count_py(rows, expr):
    """Route 1: a Python pass over the rows."""
    sel = [r for r in rows if match(r, expr.get('where'))]
    of = expr.get('of', 'row_id')
    if of == 'row_id':
        return len(sel)
    if of == 'episode':
        return len({r['episode'] or 'row:' + r['row_id'] for r in sel})
    if of == 'doc_id':
        return len({r['doc_id'] for r in sel})
    if of == 'page':
        return len({(r['doc_id'], r['page']) for r in sel})
    if of == 'passage':
        if any(not r.get('passage') for r in sel):
            raise ValueError('a count of passages needs rows that carry a passage (rows of make_person_rows_checked.py, round 2)')
        return len({r['passage'] for r in sel})
    raise ValueError(f'count of {of!r}: allowed {", ".join(COUNT_OF)}')


def count_sql(rows, expr):
    """Route 2: the same count through SQLite, written separately from route 1."""
    db = sqlite3.connect(':memory:')
    db.execute('create table r (row_id text, doc_id text, page int, kind text, how_shown text, topic text, episode text, iso text, prec text, '
               'role text, passage text, passage_kind text)')
    db.execute('create table cp (row_id text, name text)')
    db.execute('create table ts (row_id text, test text)')
    for r in rows:
        db.execute('insert into r values (?,?,?,?,?,?,?,?,?,?,?,?)', (r['row_id'], r['doc_id'], r['page'], r['kind'], r['how_shown'],
                                                                     r['topic'], r['episode'], r['_iso'], r['_prec'], r.get('role') or '',
                                                                     r.get('passage') or None, r.get('passage_kind') or ''))
        db.executemany('insert into cp values (?,?)', [(r['row_id'], c) for c in r['counterparts']])
        db.executemany('insert into ts values (?,?)', [(r['row_id'], t) for t in r['tests']])
    conds, args = [], []
    for k, v in (expr.get('where') or {}).items():
        if k in LIST_KEYS:
            conds.append(f'{k} in ({",".join("?" * len(v))})'); args += list(v)
        elif k == 'counterparts':
            conds.append(f'exists (select 1 from cp where cp.row_id = r.row_id and cp.name in ({",".join("?" * len(v))}))'); args += list(v)
        elif k == 'tests':
            conds.append(f'exists (select 1 from ts where ts.row_id = r.row_id and ts.test in ({",".join("?" * len(v))}))'); args += list(v)
        elif k == 'has_tests':
            conds.append(('' if v else 'not ') + 'exists (select 1 from ts where ts.row_id = r.row_id)')
        elif k == 'dated':
            conds.append(("iso != '' and prec in ('day','month')") if v else ("not (iso != '' and prec in ('day','month'))"))
        elif k == 'date_from':
            conds.append("iso != '' and substr(iso, 1, min(length(iso), ?)) >= substr(?, 1, min(length(iso), ?))"); args += [len(v), v, len(v)]
        elif k == 'date_to':
            conds.append("iso != '' and substr(iso, 1, min(length(iso), ?)) <= substr(?, 1, min(length(iso), ?))"); args += [len(v), v, len(v)]
        else:
            raise ValueError(f'unknown filter key {k!r}')
    of = expr.get('of', 'row_id')
    col = {'row_id': 'row_id', 'episode': "case when episode = '' then 'row:' || row_id else episode end", 'doc_id': 'doc_id',
           'page': "doc_id || '#' || page", 'passage': 'passage'}[of]
    where = ' where ' + ' and '.join(f'({c})' for c in conds) if conds else ''
    if of == 'passage' and db.execute('select count(*) from r' + where + (' and ' if where else ' where ') + 'passage is null', args).fetchone()[0]:
        raise ValueError('route 2: a count of passages over rows that carry no passage')
    return db.execute(f'select count(distinct {col}) from r' + where, args).fetchone()[0]


# ----------------------------------------------------------------------------------------------------------- text measure
_FONT = {}


def text_w(text, size, weight=500):
    f = {400: 'Inter-Regular.otf', 500: 'Inter-Medium.otf', 600: 'Inter-SemiBold.otf', 700: 'Inter-Bold.otf'}[weight]
    try:
        from PIL import ImageFont
        key = (f, size)
        if key not in _FONT:
            _FONT[key] = ImageFont.truetype('/usr/share/fonts/opentype/inter/' + f, size=int(round(size * 10)))
        return _FONT[key].getlength(text) / 10.0
    except Exception:
        return len(text) * size * 0.56


# ----------------------------------------------------------------------------------------------------------- the set
class Card:
    def __init__(self, build, n, story):
        self.b, self.n, self.story, self.els, self.seq = build, n, story, [], collections.Counter()
        self.kind = story['kind'] if story else 'x'

    def el(self, kind, text, rows=(), source='rows', rec='', attrs=None, tag='span', cls='', inner=None):
        """Register one element (a string or a drawn mark) and return its HTML."""
        self.seq[kind] += 1
        eid = f'c{self.n}.{kind}{self.seq[kind]:02d}'
        rows = [r for r in rows]
        new = self.b.planted(eid, text)
        if new != text and inner is not None:
            p = self.b.plant.get(eid)
            inner = inner.replace(html.escape(p['old'], quote=False), html.escape(p['new'], quote=False), 1) if isinstance(p, dict) and \
                html.escape(p['old'], quote=False) in inner else html.escape(new, quote=False)
        text = new
        self.els.append(dict(element=eid, card=self.n, kind=kind, text=text, rows=' '.join(rows), source=source, record=rec))
        a = f' data-el="{eid}"'
        if rows:
            a += f' data-rows="{html.escape(" ".join(rows))}"'
        if rec:
            a += f' data-rec="{html.escape(rec)}"'
        for k, v in (attrs or {}).items():
            a += f' data-{k}="{html.escape(str(v))}"'
        if cls:
            a += f' class="{cls}"'
        body = inner if inner is not None else html.escape(text, quote=False)
        return f'<{tag}{a}>{body}</{tag}>'

    def mark(self, kind, desc, rows, svg_tag, attrs):
        """A drawn mark: registered with a description; attributes carry what the checks need."""
        self.seq[kind] += 1
        eid = f'c{self.n}.{kind}{self.seq[kind]:02d}'
        desc = self.b.planted(eid, desc)
        self.els.append(dict(element=eid, card=self.n, kind=kind, text=desc, rows=' '.join(rows), source='rows', record=''))
        a = f' data-el="{eid}" data-rows="{html.escape(" ".join(rows))}"'
        for k, v in attrs.items():
            a += f' {k}="{html.escape(str(v))}"'
        if svg_tag in ('path', 'circle', 'rect', 'line'):
            return f'<{svg_tag}{a}/>'
        return f'<{svg_tag}{a}></{svg_tag}>'


class Build:
    def __init__(self, inp, build_id, date_text='', plant=None):
        self.inp, self.id, self.date_text = inp, build_id, date_text
        self.plant = plant or {}
        self.records = []
        self.cards = []
        self.errors = list(inp.errors)
        self.notes = []
        self.trial = build_id.startswith('TRIAL-')
        self.prefix = 'SAMPLE-' if inp.sample else ('TRIAL-' if self.trial else '')

    def planted(self, eid, text):
        p = self.plant.get(eid)
        if p is None:
            return text
        if isinstance(p, dict):
            if p['old'] not in text:
                raise SystemExit(f'plant for {eid}: {p["old"]!r} not in {text!r}')
            return text.replace(p['old'], p['new'], 1)
        return p

    # -- records: every number or date printed, with how it was computed
    def count(self, card, key, expr, rows=None):
        rows = self.inp.rows if rows is None else rows
        rec = f'{card.n}:' + re.sub(r'[^A-Za-z0-9_.:-]+', '_', key)
        expr = dict(expr, of=expr.get('of', 'row_id'))
        if self.plant.get('of:' + rec):           # a control build: this count made over another unit (make_personcard_lanes.py)
            expr['of'] = self.plant['of:' + rec]
        v1, v2 = count_py(rows, expr), count_sql(rows, expr)
        self.records.append(dict(record=rec, card=card.n, kind='count', printed=fmt_n(v1), value=v1, route1=v1, route2=v2,
                                 equal='yes' if v1 == v2 else 'NO', how=json.dumps(expr, ensure_ascii=False, sort_keys=True), of=expr['of']))
        if v1 != v2:
            self.errors.append(f'C1 card {card.n} {key}: route 1 counts {v1}, route 2 counts {v2}')
        return v1, rec

    def fixed_count(self, card, key, v1, v2, how, of=''):
        rec = f'{card.n}:' + re.sub(r'[^A-Za-z0-9_.:-]+', '_', key)
        self.records.append(dict(record=rec, card=card.n, kind='count', printed=fmt_n(v1), value=v1, route1=v1, route2=v2,
                                 equal='yes' if v1 == v2 else 'NO', how=how, of=of))
        if v1 != v2:
            self.errors.append(f'C1 card {card.n} {key}: route 1 counts {v1}, route 2 counts {v2}')
        return v1, rec

    def date_rec(self, card, key, row):
        rec = f'{card.n}:' + re.sub(r'[^A-Za-z0-9_.:-]+', '_', key)
        self.records.append(dict(record=rec, card=card.n, kind='date', printed=row['date_printed'], value=row['_iso'],
                                 route1=row['date_printed'], route2=row['_iso'], equal='yes',
                                 how=f'date_printed of row {row["row_id"]} as the record gives it; axis value {row["_iso"] or "none"} '
                                     f'({row["_datehow"] or "no date the axis can place"}); printed where: {row["date_where"]}'))
        return rec

    # -- templates: {name} placeholders bound to counts {"of", "where"} or dates {"date": "first"|"last", "where"}
    def template(self, card, key, text, binds, base_where=None):
        out_html, out_text, recs, rows_all = [], [], [], set()
        pos = 0
        for m in re.finditer(r'\{(\w+)\}', text):
            out_html.append(html.escape(text[pos:m.start()], quote=False)); out_text.append(text[pos:m.start()])
            name = m.group(1)
            if name not in binds:
                self.errors.append(f'V0 card {card.n} {key}: placeholder {{{name}}} has no binding'); pos = m.end(); continue
            b = dict(binds[name])
            where = dict(base_where or {}); where.update(b.get('where') or {})
            sel = [r for r in self.inp.rows if match(r, where)]
            if 'date' in b:
                dated = sorted([r for r in sel if r['_iso']], key=lambda r: (r['_iso'], r['row_id']))
                if not dated:
                    self.errors.append(f'V0 card {card.n} {key}: {{{name}}} finds no dated row'); pos = m.end(); continue
                r = dated[0] if b['date'] == 'first' else dated[-1]
                rec = self.date_rec(card, f'{key}.{name}', r)
                out_html.append(f'<span data-date-rec="{rec}" data-rows="{r["row_id"]}">{html.escape(r["date_printed"], quote=False)}</span>')
                out_text.append(r['date_printed']); recs.append(rec); rows_all.add(r['row_id'])
            else:
                v, rec = self.count(card, f'{key}.{name}', {'of': b.get('of', 'row_id'), 'where': where})
                out_html.append(f'<b data-rec="{rec}">{fmt_n(v)}</b>'); out_text.append(fmt_n(v)); recs.append(rec)
                rows_all |= {r['row_id'] for r in sel}
            pos = m.end()
        out_html.append(html.escape(text[pos:], quote=False)); out_text.append(text[pos:])
        return ''.join(out_html), ''.join(out_text), recs, sorted(rows_all)

    # -- page furniture
    def masthead(self, card, N):
        p = self.inp.person
        left = mast_text(p, self.inp.sample, self.trial)
        marked = self.inp.sample or self.trial
        return (f'<div class="mast{" sample" if marked else ""}">' + card.el('mast', left, source='builder')
                + card.el('page_no', f'{card.n} / {N}', source='builder', cls='pg') + '</div>')

    def foot(self, card):
        # round 2: no limit sentence is forced onto a card foot; the limits stand on the sources card as person.json lists them
        p = self.inp.person
        parts = []
        ft = p.get('foot', 'Source: the files usaid.gov posted as the USAID Files. Draft, not independently audited.')
        if self.date_text:
            ft += f' Built {self.date_text}.'
        parts.append(card.el('foot', ft, source='person'))
        if self.inp.sample:
            parts.append(' ' + card.el('foot', SAMPLE_FOOT, source='builder', cls='smp'))
        if self.trial:
            parts.append(' ' + card.el('foot', TRIAL_FOOT, source='builder', cls='smp'))
        return '<div class="sp"></div><div class="foot">' + ''.join(parts) + '</div>'

    def head(self, card, story):
        kick = KICKER_DEAL if card.kind == 'who' and story['_spec'].get('by') == 'episode' else KICKER[card.kind]
        return ('<div class="ph">' + card.el('kicker', kick, source='builder', cls='k')
                + card.el('headline', story['headline'], rows=[r['row_id'] for r in story['_proving']], source='story', tag='h2')
                + '</div>')

    def page(self, card, body, N, cls='card'):
        p = self.inp.person
        title = html.escape(f'{p.get("name", "")} · card {card.n}' + (' · SAMPLE' if self.inp.sample else '') + (' · TRIAL' if self.trial else ''))
        return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head>'
                f'<body class="{cls}" data-card="{card.n}" data-form="{card.kind}">' + self.masthead(card, N) + body + '</body></html>\n')

    def posted_title(self, doc, room=None):
        """The posted title as official_listing gives it, whole (round 2: never "Re: " or "Fwd: " dropped in front). Where room is
        given and the title is longer, it is cut at its end at a word boundary and "…" is added (check T3)."""
        return cut_title(self.inp.listing[doc]['title'], room)

    # ------------------------------------------------------------------------------------------------- forms
    def f_lead(self, card, s, N):
        sp, p = s['_spec'], self.inp.person
        num = sp.get('number') or {}
        v, rec = self.count(card, 'number', {'of': num.get('of', 'row_id'), 'where': num.get('where') or {}})
        unit = sp.get('unit', '')
        headline = f'{fmt_n(v)} {unit}'.strip()
        if ws(headline) != ws(s['headline']):
            self.errors.append(f'H1 card {card.n}: the lead reads {headline!r}; the story file says {s["headline"]!r}')
        sel = [r['row_id'] for r in self.inp.rows if match(r, num.get('where'))]
        role = p.get('role_line', '')
        office = (p.get('office') or {}).get('label', '')
        body = ['<div class="who">' + card.el('name', p.get('name', ''), source='person', cls='name', tag='div')
                + card.el('role', role + (f' · {office}' if office else ''), source='person', cls='role', tag='div') + '</div>']
        if office:
            self.records.append(dict(record=f'{card.n}:office', card=card.n, kind='date', printed=office, value=office,
                                     route1=office, route2=office, equal='yes', how='person.json office.label; source: ' + (p.get('office') or {}).get('source', 'NOT GIVEN')))
            if not (p.get('office') or {}).get('source'):
                self.errors.append('V0 person.json: office has no source')
        hero = ('<div class="hero">' + card.el('hero_number', fmt_n(v), rows=sel, source='computed', rec=rec, cls='n', tag='div')
                + card.el('hero_unit', unit, source='story', cls='l', tag='div'))
        if sp.get('sub'):
            h, t, recs, rws = self.template(card, 'sub', sp['sub'], sp.get('sub_counts') or {})
            hero += card.el('hero_sub', t, rows=rws, source='computed', rec=' '.join(recs), cls='s', inner=h, tag='div')
        hero += '</div>'
        body.append(hero)
        bl = []
        for i, b in enumerate((sp.get('bullets') or [])[:3]):
            h, t, recs, rws = self.template(card, f'bullet{i}', b['text'], b.get('counts') or {})
            rws = sorted(set(rws) | set(b.get('rows') or []))
            if not rws:
                self.errors.append(f'E1 card {card.n} bullet {i + 1}: rests on no row')
            bl.append('<li>' + card.el('bullet', t, rows=rws, source='rows', rec=' '.join(recs), inner=h) + '</li>')
        if len(sp.get('bullets') or []) > 3:
            self.errors.append(f'V0 card {card.n}: at most three bullets')
        if bl:
            body.append('<ul class="pts">' + ''.join(bl) + '</ul>')
        body.append(self.foot(card))
        return self.page(card, ''.join(body), N, cls='lead')

    def solid(self, r):
        """A marker or tag is solid only for a row the record reports as held (role, round 2); rows without roles fall back to
        how_shown = done (round 1)."""
        return r['role'] == 'held' if self.inp.has_role else r['how_shown'] == 'done'

    def group_key(self, sp, r):
        g = sp.get('group') or 'row'
        if g == 'passage':
            if not r['passage']:
                raise ValueError('group "passage" needs rows that carry a passage (rows of make_person_rows_checked.py, round 2)')
            return 'passage:' + r['passage']
        if g == 'episode' and r['episode']:
            return r['episode']
        return 'row:' + r['row_id']

    def markers(self, sp, card=None):
        """The timeline's markers: one per dated row, per episode (group = episode) or per passage (group = passage). Returns
        (markers, undated, yearonly). A passage's marker is drawn by its lead row: a dated row of the passage's kind (its first kind
        in PASSAGE_KIND_ORDER), day dates before month dates; shape by passage_kind, fill by the lead row (solid only for held)."""
        sel = [r for r in self.inp.rows if match(r, sp.get('where'))]
        groups = collections.OrderedDict()
        for r in sorted(sel, key=lambda r: r['row_id']):
            groups.setdefault(self.group_key(sp, r), []).append(r)
        out, undated, yearonly = [], [], []
        rank = {'done': 0, 'planned': 1, 'prepared': 2, 'asked': 3}
        for key, rs in groups.items():
            dated = [r for r in rs if r['_iso'] and r['_prec'] in ('day', 'month')]
            if not dated:
                (yearonly if any(r['_prec'] == 'year' for r in rs) else undated).append((key, rs))
                continue
            if key.startswith('passage:'):
                pk = rs[0]['passage_kind']
                lead = sorted(dated, key=lambda r: (r['kind'] != pk, r['_prec'] != 'day', r['row_id']))[0]
                kind = pk
            else:
                lead = sorted(dated, key=lambda r: (not self.solid(r), rank[r['how_shown']], r['_iso'], r['row_id']))[0]
                kind = lead['kind']
            out.append(dict(key=key, rows=rs, lead=lead, iso=lead['_iso'], prec=lead['_prec'], kind=kind, how=lead['how_shown'],
                            role=lead['role'], solid=self.solid(lead),
                            label=(rs[0]['episode_label'] if not key.startswith(('row:', 'passage:')) else '')))
        out.sort(key=lambda m: (m['iso'], m['key']))
        return out, undated, yearonly

    def group_unit(self, sp):
        return {'episode': ('events', 'episode'), 'passage': ('passages', 'passage')}.get(sp.get('group') or 'row', ('rows', 'row_id'))

    def undated_count(self, card, sp, mk, undated, yearonly):
        """Rows, episodes or passages of the card filter that no marker draws: route 1 from the markers, route 2 from the rows."""
        unit, of = self.group_unit(sp)
        sel = [r for r in self.inp.rows if match(r, sp.get('where'))]
        v1 = len(undated) + len(yearonly)
        if of == 'row_id':
            v2 = sum(1 for r in sel if not (r['_iso'] and r['_prec'] in ('day', 'month')))
        else:
            kf = (lambda r: r['passage']) if of == 'passage' else (lambda r: r['episode'] or 'row:' + r['row_id'])
            keys = {kf(r) for r in sel}
            dated = {kf(r) for r in sel if r['_iso'] and r['_prec'] in ('day', 'month')}
            v2 = len(keys - dated)
        v, rec = self.fixed_count(card, 'undated', v1, v2, f'{unit} of the card filter with no day or month date: route 1 = groups the '
                                  f'marker builder left undrawn; route 2 = recount from the rows', of=of)
        return v, rec, unit, [r['row_id'] for _, rs in undated + yearonly for r in rs]

    def f_timeline(self, card, s, N):
        sp = s['_spec']
        mk, undated, yearonly = self.markers(sp)
        if not mk:
            self.errors.append(f'T1 card {card.n}: no dated row to draw')
            return self.page(card, self.head(card, s) + self.foot(card), N)
        p = self.inp.person
        office = p.get('office') or {}
        W, x0, x1 = 388, 16.0, 372.0
        vals = [date_value(m['iso']) for m in mk]
        lo, hi = min(vals), max(vals)
        win = sp.get('window')
        if win:
            lo, hi = min(lo, date_value(win['from'])), max(hi, date_value(win['to']))
        ax = sp.get('axis') or {}
        lo = date_value(ax['from']) if ax.get('from') else lo - 0.12
        hi = date_value(ax['to']) if ax.get('to') else hi + 0.12
        lo_q, hi_q = int(lo * 4) / 4.0, (int(hi * 4) + 1) / 4.0   # whole quarters
        X = lambda v: x0 + (v - lo_q) / (hi_q - lo_q) * (x1 - x0)
        landmarks = sp.get('landmarks') or []
        lm_by_key = {}
        for lmk in landmarks:
            key = ('row:' + lmk['row']) if lmk.get('row') else lmk.get('episode')
            if lmk.get('row') and sp.get('group') in ('episode', 'passage'):
                rr = self.inp.by_id.get(lmk['row'])
                if rr:
                    key = self.group_key(sp, rr)
            lm_by_key[key] = lmk
        if not (2 <= len(landmarks) <= 4):
            self.errors.append(f'T1 card {card.n}: {len(landmarks)} landmarks (two to four)')
        for key in lm_by_key:
            if key not in {m['key'] for m in mk}:
                self.errors.append(f'T1 card {card.n}: landmark {key} is not a drawn marker')
        lanes = [k for k in PASSAGE_KIND_ORDER if any(m['kind'] == k for m in mk)]
        # stack markers inside each lane
        R, GAP = 4.3, 9.6
        lane_levels = {}
        for k in lanes:
            placed = []
            for m in [m for m in mk if m['kind'] == k]:
                m['x'] = round(X(date_value(m['iso'])), 2)
                lvl = 0
                while any(abs(m['x'] - q['x']) < GAP and q['lvl'] == lvl for q in placed):
                    lvl += 1
                m['lvl'] = lvl
                placed.append(m)
            lane_levels[k] = max(q['lvl'] for q in placed) + 1
        # landmark labels: placed in rows above the lanes, no overlap, and (round 2) no label stands across the leader of a
        # label in a row above it. Each label is centred on its marker, or starts or ends at it; the choice with the fewest rows wins.
        labels = []
        for m in mk:
            if m['key'] in lm_by_key:
                lmk = lm_by_key[m['key']]
                txt = f'{lmk["label"]} · {m["lead"]["date_printed"]}'
                labels.append(dict(m=m, txt=txt, w=text_w(txt, 8.6, 600) + 4, lmk=lmk))
        labels = place_landmark_labels(labels, x0, x1)
        n_lab = (max(q['lvl'] for q in labels) + 1) if labels else 0
        tags = []
        if any(q.get('keyed') for q in labels):
            # the lettered key: one label per row, in date order, and a letter tag above each marker carrying its leader
            labels.sort(key=lambda q: q['m']['x'])
            for j, q in enumerate(labels):
                q['letter'], q['lvl'], q['cx'] = 'ABCDEFGH'[j], j, x0 + 13 + q['w'] / 2
            tags = place_landmark_labels([dict(m=q['m'], w=text_w(q['letter'], 8.6, 700) + 4, q=q) for q in labels], x0, x1)
            n_lab = len(labels) + max(t['lvl'] for t in tags) + 1
        y = 10.0
        svg = []
        lab_y0 = y
        y += n_lab * 13 + 4
        lanes_top = y
        lane_y = {}
        for k in lanes:
            lane_y[k] = (y + 19, y + 19 + (lane_levels[k] - 1) * GAP + 9)     # (first marker row, lane bottom): a label row on top
            y = lane_y[k][1] + 4
        axis_y = y + 2
        H = axis_y + 16
        brackets = []
        if office.get('from') and office.get('to'):
            brackets.append(('office', office['from'], office['to'], f'Her years as Administrator, {office.get("label", "")}'.rstrip(', ')))
        if win:
            brackets.append(('window', win['from'], win['to'], win.get('label', '')))
        H += len(brackets) * 17 + 2
        # office band behind the lanes
        if office.get('from') and office.get('to'):
            a, b2 = max(X(date_value(office['from'])), x0), min(X(date_value(office['to'])), x1)
            if b2 > a:
                svg.append(f'<rect x="{a:.1f}" y="{lanes_top:.1f}" width="{b2 - a:.1f}" height="{axis_y - lanes_top:.1f}" fill="#F5F1E8"/>')
        if win:
            a, b2 = X(date_value(win['from'])), X(date_value(win['to']))
            if b2 - a < 3:
                a, b2 = a - 1.5, b2 + 1.5
            svg.append(f'<rect x="{a:.1f}" y="{lanes_top:.1f}" width="{b2 - a:.1f}" height="{axis_y - lanes_top:.1f}" fill="#F8ECE6" '
                       f'stroke="#C96442" stroke-width="0.9" stroke-dasharray="3 2"/>')
        # time grid and axis
        yv = int(lo_q)
        while yv <= hi_q:
            for q in range(4):
                v = yv + q / 4.0
                if v < lo_q - 1e-9 or v > hi_q + 1e-9:
                    continue
                x = X(v)
                major = q == 0
                svg.append(f'<line x1="{x:.1f}" y1="{lanes_top:.1f}" x2="{x:.1f}" y2="{axis_y:.1f}" stroke="{"#E1DCD0" if major else "#F1EEE6"}" stroke-width="{1 if major else 0.8}"/>')
                if major or (hi_q - lo_q) <= 2.01:
                    lab = str(yv) if major else MON_ABBR[q * 3]
                    if x + text_w(lab, 8.6, 600) <= x1 + 14:
                        svg.append(card.el('axis', lab, source='computed', tag='text', attrs={},
                                           inner=html.escape(lab)).replace('<text ', f'<text x="{x + 2.5:.1f}" y="{axis_y + 11:.1f}" font-family="Inter" font-size="8.6" font-weight="{600 if major else 400}" fill="{"#4A4843" if major else "#77736A"}" ', 1))
            yv += 1
        svg.append(f'<line x1="{x0:.1f}" y1="{axis_y:.1f}" x2="{x1:.1f}" y2="{axis_y:.1f}" stroke="#C9C3B5" stroke-width="1"/>')
        # lanes (landmark leaders go under the lane labels: inserted here, drawn first)
        lead_pos = len(svg)
        lane_boxes = []           # (x from, x to, y from, y to) of each lane label: a leader is broken where it would cross one
        for k in lanes:
            ly, lb = lane_y[k]
            n_k = sum(1 for m in mk if m['kind'] == k)
            svg.append(f'<line x1="{x0:.1f}" y1="{lb + 2:.1f}" x2="{x1:.1f}" y2="{lb + 2:.1f}" stroke="#EEEBE2" stroke-width="0.8"/>')
            g_of = self.group_unit(sp)[1]
            kf = 'passage_kind' if g_of == 'passage' else 'kind'
            v, rec = self.count(card, f'lane.{k}', {'of': g_of, 'where': dict(sp.get('where') or {}, **{kf: [k]}, dated=True)})
            # the lane counts markers whose lead row has this kind; with episodes a marker's other rows may differ: count markers
            nm = n_k
            if v != nm:
                rec2 = f'{card.n}:lane.{k}.markers'
                self.records.append(dict(record=rec2, card=card.n, kind='count', printed=str(nm), value=nm, route1=nm, route2=nm, equal='yes',
                                         how=f'markers whose lead row has kind {k} (episodes grouped; the filter count was {v})', of=g_of))
                rec = rec2
            lt = f'{KIND_SHORT[k].capitalize()} · {nm}'
            lane_boxes.append((x0 - 1, x0 + 3 + text_w(lt, 8.4, 600), ly - 9.5 - 9, ly - 9.5 + 3))
            svg.append(card.el('lane_label', lt, source='computed', rec=rec, tag='text',
                               inner=html.escape(lt)).replace('<text ', f'<text x="{x0 + 1:.1f}" y="{ly - 9.5:.1f}" font-family="Inter" font-size="8.4" font-weight="600" fill="#4A4843" paint-order="stroke" stroke="#FFFFFF" stroke-width="3" stroke-linejoin="round" ', 1))
        # landmark leaders and labels (with a lettered key the leaders start at the letter tags)
        LM_FONT = 'font-family="Inter" font-size="8.6" fill="#9A3E20" '

        def leader(x, ya, yb):
            segs = [(ya, yb)]
            for bx0, bx1, by0, by1 in lane_boxes:
                if bx0 <= x <= bx1:
                    segs = [part for a_, b_ in segs for part in (((a_, b_),) if by1 <= a_ or by0 >= b_ else
                                                                 tuple(q for q in ((a_, by0), (by1, b_)) if q[1] - q[0] > 0.5))]
            return ''.join(f'<line x1="{x:.1f}" y1="{a_:.1f}" x2="{x:.1f}" y2="{b_:.1f}" stroke="#9A3E20" stroke-width="0.8" stroke-dasharray="1.5 1.5"/>'
                           for a_, b_ in segs)
        for q in labels:
            m = q['m']
            ly = lab_y0 + q['lvl'] * 13 + 9
            if not tags:
                my = lane_y[m['kind']][0] + m['lvl'] * GAP
                svg.insert(lead_pos, leader(m['x'], ly + 3, my - 7))
                lead_pos += 1
            else:
                svg.append(card.el('landmark_tag', q['letter'], source='builder', tag='text', attrs={'key': m['key']},
                                   inner=q['letter']).replace('<text ', f'<text x="{x0 + 1:.1f}" y="{ly:.1f}" {LM_FONT}font-weight="700" ', 1))
            rid = [r['row_id'] for r in m['rows']]
            rec = self.date_rec(card, f'landmark.{m["key"]}', m['lead'])
            svg.append(card.el('landmark_label', q['txt'], rows=rid, source='story+rows', rec=rec, tag='text', attrs={'date-row': m['lead']['row_id']},
                               inner=html.escape(q['txt'])).replace('<text ', f'<text x="{q["cx"]:.1f}" y="{ly:.1f}" text-anchor="middle" {LM_FONT}font-weight="600" '
                                                                    f'data-span="{q["cx"] - q["w"] / 2:.1f} {q["cx"] + q["w"] / 2:.1f}" '
                                                                    f'data-leader="{"" if tags else format(m["x"], ".1f")}" data-lvl="{q["lvl"]}" ', 1))
        for t in tags:
            m, q = t['m'], t['q']
            lvl = len(labels) + t['lvl']
            ly = lab_y0 + lvl * 13 + 9
            my = lane_y[m['kind']][0] + m['lvl'] * GAP
            svg.insert(lead_pos, leader(m['x'], ly + 3, my - 7))
            lead_pos += 1
            svg.append(card.el('landmark_tag', q['letter'], source='builder', tag='text', attrs={'key': m['key']},
                               inner=q['letter']).replace('<text ', f'<text x="{t["cx"]:.1f}" y="{ly:.1f}" text-anchor="middle" {LM_FONT}font-weight="700" '
                                                          f'data-span="{t["cx"] - t["w"] / 2:.1f} {t["cx"] + t["w"] / 2:.1f}" data-leader="{m["x"]:.1f}" data-lvl="{lvl}" ', 1))
        # markers
        for m in mk:
            y0 = lane_y[m['kind']][0] + m['lvl'] * GAP
            solid = m['solid']
            col = KIND_COLOR[m['kind']]
            if m['prec'] == 'month':
                ym = m['iso']
                a = X(date_value(ym[:7]) - 15.5 / 366)
                b2 = X(date_value(ym[:7]) + 15.5 / 366)
                svg.append(f'<line x1="{a:.1f}" y1="{y0:.1f}" x2="{b2:.1f}" y2="{y0:.1f}" stroke="{col}" stroke-width="1.6" stroke-linecap="round" opacity="0.55"/>')
            if m['key'] in lm_by_key:
                svg.append(f'<circle cx="{m["x"]:.1f}" cy="{y0:.1f}" r="7.2" fill="none" stroke="#9A3E20" stroke-width="1.1"/>')
            d = shape_path(SHAPE[m['kind']], m['x'], y0, R)
            rid = [r['row_id'] for r in m['rows']]
            shown = ROLE_WORDS[m['role']] if self.inp.has_role and m['role'] else m['how']
            desc = f'{SHAPE[m["kind"]]} {"solid" if solid else "hollow"} · {KIND_SHORT[m["kind"]]} · {shown} · {m["lead"]["date_printed"]}'
            svg.append(card.mark('marker', desc, rid, 'path', {
                'd': d, 'fill': col if solid else '#FFFFFF', 'stroke': col, 'stroke-width': '1.4' if not solid else '0.8',
                'data-shape': SHAPE[m['kind']], 'data-fill': 'solid' if solid else 'hollow', 'data-kind': m['kind'], 'data-how': m['how'],
                'data-role': m['role'], 'data-iso': m['iso'], 'data-x': f'{m["x"]:.2f}', 'data-lead': m['lead']['row_id'], 'data-key': m['key']}))
        # brackets under the axis: her years in office, the headline's window
        by = axis_y + 20
        for kind, a_iso, b_iso, txt in brackets:
            a0, b0 = X(date_value(a_iso)), X(date_value(b_iso))
            a, b2 = max(a0, x0), min(b0, x1)
            col = '#9A3E20' if kind == 'window' else '#77736A'
            # an end the axis cuts off gets an arrow, not a closing tick
            left = f'M{a + 4:.1f},{by - 3:.1f} L{a:.1f},{by:.1f} L{a + 4:.1f},{by + 3:.1f} M{a:.1f},{by:.1f}' if a0 < x0 - 0.5 else f'M{a:.1f},{by - 4:.1f} L{a:.1f},{by:.1f}'
            right = f' L{b2:.1f},{by:.1f} M{b2 - 4:.1f},{by - 3:.1f} L{b2:.1f},{by:.1f} L{b2 - 4:.1f},{by + 3:.1f}' if b0 > x1 + 0.5 else f' L{b2:.1f},{by:.1f} L{b2:.1f},{by - 4:.1f}'
            svg.append(f'<path d="{left}{right}" fill="none" stroke="{col}" stroke-width="1"/>')
            w = text_w(txt, 8.4, 600)
            cx = min(max((a + b2) / 2, x0 + w / 2), x1 - w / 2)
            if kind == 'office':
                self.records.append(dict(record=f'{card.n}:office', card=card.n, kind='date', printed=txt, value=f'{a_iso}..{b_iso}', route1=a_iso,
                                         route2=b_iso, equal='yes', how='person.json office from/to/label; source: ' + office.get('source', 'NOT GIVEN')))
            svg.append(card.el('bracket_' + kind, txt, source='person' if kind == 'office' else 'story', tag='text',
                               attrs={'from': a_iso, 'to': b_iso},
                               inner=html.escape(txt)).replace('<text ', f'<text x="{cx:.1f}" y="{by + 10:.1f}" text-anchor="middle" font-family="Inter" font-size="8.4" font-weight="600" fill="{col}" ', 1))
            by += 17
        svgs = (f'<svg width="{W}" height="{H:.0f}" viewBox="0 0 {W} {H:.0f}" xmlns="http://www.w3.org/2000/svg" data-lo="{lo_q}" data-hi="{hi_q}" '
                f'data-x0="{x0}" data-x1="{x1}">' + ''.join(svg) + '</svg>')
        # legend: every shape used, the fill key, the month bar, the landmark ring
        lg = []
        for k in lanes:
            lg.append('<span class="i">' + icon(SHAPE[k], KIND_COLOR[k], True) + card.el('legend', KIND_SHORT[k], source='builder', attrs={'shape': SHAPE[k]}) + '</span>')
        fk = ('solid: reported as held', 'hollow: not reported as held') if self.inp.has_role else ('solid: done', 'hollow: planned, prepared or asked')
        lg.append('<span class="i">' + icon('circle', '#4A4843', True) + card.el('legend', fk[0], source='builder', attrs={'fill': 'solid'}) + '</span>')
        lg.append('<span class="i">' + icon('circle', '#4A4843', False) + card.el('legend', fk[1], source='builder', attrs={'fill': 'hollow'}) + '</span>')
        if any(m['prec'] == 'month' for m in mk):
            lg.append('<span class="i"><svg width="16" height="8"><line x1="1" y1="4" x2="15" y2="4" stroke="#4A4843" stroke-width="1.6" opacity="0.55"/></svg>'
                      + card.el('legend', 'bar: dated to the month only', source='builder') + '</span>')
        lg.append('<span class="i"><svg width="14" height="14"><circle cx="7" cy="7" r="5.6" fill="none" stroke="#9A3E20" stroke-width="1.1"/></svg>'
                  + card.el('legend', 'ring: labelled landmark', source='builder') + '</span>')
        notes = []
        v, rec, unit, rid_und = self.undated_count(card, sp, mk, undated, yearonly)
        if v:
            h = f'<b data-rec="{rec}">{fmt_n(v)}</b> ' + html.escape(f'{unit} carry no date this axis can place (no day or month with a year) and are not drawn.')
            notes.append(card.el('note_undated', f'{fmt_n(v)} {unit} carry no date this axis can place (no day or month with a year) and are not drawn.',
                                 rows=rid_und, source='computed', rec=rec, inner=h))
        if sp.get('group') == 'episode':
            notes.append(card.el('note', 'One mark per event (rows the record groups as one), drawn at the date of its firmest row: '
                                 + ('reported as held before any other role.' if self.inp.has_role else 'done before planned, prepared or asked.'),
                                 source='builder'))
        if sp.get('group') == 'passage':
            notes.append(card.el('note', 'One mark per passage: the same words in two rows or two files are drawn once, shaped by the '
                                 'first of their kinds in the legend’s order.', source='builder'))
        if 'motive' in self.inp.limits:
            notes.append('<b>' + card.el('limit', LIMITS['motive'], source='builder', attrs={'limit': 'motive'}) + '</b>')
        body = (self.head(card, s) + '<div class="box chart">' + svgs + '<div class="lgd">' + ''.join(lg) + '</div>'
                + '<div class="note in">' + ' '.join(notes) + '</div></div>' + self.foot(card))
        return self.page(card, body, N)

    def f_rows(self, card, s, N):
        sp = s['_spec']
        mk, undated, yearonly = self.markers(sp)
        items, year = [], None
        for m in mk:
            if m['iso'][:4] != year:
                year = m['iso'][:4]
                items.append('<div class="yr">' + card.el('year', year, source='computed') + '</div>')
            lead = m['lead']
            rid = [r['row_id'] for r in m['rows']]
            tag = row_tag_text(lead, self.inp.has_role)
            hollow = not self.solid(lead)
            rec = self.date_rec(card, f'row.{m["key"]}', lead)
            d = card.el('row_date', lead['date_printed'], rows=[lead['row_id']], rec=rec, cls='d', attrs={'date-row': lead['row_id']})
            t = card.el('row_tag', tag, rows=[lead['row_id']], cls='tg' + (' hollow' if hollow else ''),
                        attrs={'kind': lead['kind'], 'how': lead['how_shown'], 'role': lead['role']})
            text = m['label'] if m['label'] else lead['what']
            x = card.el('row_text', text, rows=rid, source='rows')
            srcs = []
            for r in sorted(m['rows'], key=lambda r: (r['_iso'] or '9999', r['row_id'])):
                srcs.append(card.el('row_doc', f'{self.posted_title(r["doc_id"], TITLE_ROOM)}, p. {r["page"]}', rows=[r['row_id']], source='rows',
                                    cls='src', attrs={'doc': r['doc_id']}))
            items.append(f'<li>{d}<span class="x">{t}{x}{"".join(srcs)}</span></li>')
        out = []
        ul, cur = [], []
        for it in items:
            if it.startswith('<div class="yr">'):
                if cur:
                    out.append('<ul class="feed">' + ''.join(cur) + '</ul>'); cur = []
                out.append(it)
            else:
                cur.append(it)
        if cur:
            out.append('<ul class="feed">' + ''.join(cur) + '</ul>')
        note = ''
        v, rec, unit, rid_und = self.undated_count(card, sp, mk, undated, yearonly)
        if v:
            note = '<div class="note">' + card.el('note_undated', f'Not listed: {fmt_n(v)} {unit} with no day or month date.',
                                                  rows=rid_und, source='computed', rec=rec,
                                                  inner=f'Not listed: <b data-rec="{rec}">{fmt_n(v)}</b> {unit} with no day or month date.') + '</div>'
        body = self.head(card, s) + '<div class="box">' + ''.join(out) + note + '</div>' + self.foot(card)
        return self.page(card, body, N)

    def f_quote(self, card, s, N):
        sp = s['_spec']
        qs = sp.get('quotes') or []
        if not (1 <= len(qs) <= 3):
            self.errors.append(f'V0 card {card.n}: a quote card holds one to three quotations')
        blocks, drawn = [], []
        for i, q in enumerate(qs):
            r = self.inp.by_id.get(q.get('row'))
            if not r:
                self.errors.append(f'V0 card {card.n}: quotation {i + 1} names no row'); continue
            piece = q.get('piece') or r['quote']
            k = r['kind']
            lab = card.el('quote_label', QLABEL[k], rows=[r['row_id']], source='builder', cls='qlab', attrs={'kind': k})
            nt = card.el('quote_note', QNOTE[k], rows=[r['row_id']], source='builder', cls='qn', tag='div')
            qt = '<div class="qt">“' + card.el('quote', piece, rows=[r['row_id']], source='rows') + '”</div>'
            rec = self.date_rec(card, f'quote{i}.date', r)
            src = ('<div class="qs">' + card.el('quote_speaker', r['speaker'], rows=[r['row_id']], source='rows', tag='b')
                   + ' · ' + card.el('quote_doc', f'{self.posted_title(r["doc_id"])}, p. {r["page"]}', rows=[r['row_id']], source='rows',
                                     attrs={'doc': r['doc_id']})
                   + (' · ' + card.el('quote_date', r['date_printed'], rows=[r['row_id']], source='rows', rec=rec, attrs={'date-row': r['row_id']})
                      if r['date_printed'] and r['date_printed'].lower() != 'none' else '') + '</div>')
            box = self.plant.get(f"qbox.c{card.n}.{i}", QCLASS[k])
            drawn.append(box)
            blocks.append(f'<div class="qblk {box}" data-qkind="{k}">' + lab + nt + qt + src + '</div>')
        # round 2 (check A4): the key names only the box styles this card draws, one clause each, in words true of the drawing
        key_text = quote_key([c for c in ('her', 'of', 'prep') if c in drawn])
        note = '<div class="note">' + card.el('quote_key', key_text, source='builder', attrs={'classes': ' '.join(c for c in ('her', 'of', 'prep') if c in drawn)}) + '</div>'
        body = self.head(card, s) + ''.join(blocks) + note + self.foot(card)
        return self.page(card, body, N)

    def f_who(self, card, s, N):
        sp = s['_spec']
        if sp.get('by') == 'episode':
            return self.f_deal(card, s, N)
        # the counterparts mode (round 1) rests on the free-text field counterparts, which no auditor judged: kept for the SAMPLE
        # sets only; a real build that uses it fails check W4
        sel = [r for r in self.inp.rows if match(r, sp.get('where'))]
        cnt = collections.Counter(c for r in sel for c in r['counterparts'])
        names = sp.get('counterparts') or [c for c, _ in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))][:sp.get('top', 6)]
        trs = []
        for c in names:
            w = dict(sp.get('where') or {}, counterparts=[c])
            v1, r1 = self.count(card, f'who.{c}.rows', {'of': 'row_id', 'where': w})
            v2, r2 = self.count(card, f'who.{c}.episodes', {'of': 'episode', 'where': w})
            rws = sorted(r['row_id'] for r in sel if c in r['counterparts'])
            line = (sp.get('lines') or {}).get(c)
            if line:
                ln = card.el('who_line', line['text'] if isinstance(line, dict) else line,
                             rows=sorted(set(line.get('rows', rws) if isinstance(line, dict) else rws)), source='story', cls='ln')
            else:
                parts = []
                for k in KINDS:
                    if any(r['kind'] == k for r in sel if c in r['counterparts']):
                        v, rec = self.count(card, f'who.{c}.{k}', {'of': 'row_id', 'where': dict(w, kind=[k])})
                        parts.append(card.el('who_part', f'{KIND_SHORT[k]} {fmt_n(v)}', rows=[r['row_id'] for r in sel if c in r['counterparts'] and r['kind'] == k],
                                             source='computed', rec=rec, inner=html.escape(KIND_SHORT[k]) + f' <b data-rec="{rec}">{fmt_n(v)}</b>'))
                ln = '<span class="ln">' + ' · '.join(parts) + '</span>'
            trs.append('<tr><td>' + card.el('who_name', c, rows=rws, source='rows') + ln + '</td><td>'
                       + card.el('who_rows', fmt_n(v1), rows=rws, source='computed', rec=r1) + '</td><td>'
                       + card.el('who_episodes', fmt_n(v2), rows=rws, source='computed', rec=r2) + '</td></tr>')
        table = ('<table><tr><th>' + card.el('th', 'Named with her', source='builder') + '</th><th class="n">'
                 + card.el('th', 'Rows', source='builder') + '</th><th class="n">' + card.el('th', 'Events', source='builder') + '</th></tr>'
                 + ''.join(trs) + '</table>')
        note = '<div class="note">' + card.el('note', 'A row is one thing one document shows; an event groups the rows the record joins as one '
                                              '(a row the record joins to none is its own event). Being named with her shows contact in a document, '
                                              'not what was agreed or done.', source='builder') + '</div>'
        body = self.head(card, s) + '<div class="box">' + table + note + '</div>' + self.foot(card)
        return self.page(card, body, N)

    def f_deal(self, card, s, N):
        """The dealings table (form who, spec by = episode, round 2): one line per episode in the story's order, the story's label,
        the passages and files counted, and under it the passages by role in fixed words (ROLE_WORDS), zeros left out. The note is
        built: what a passage is, and the limit that fits the roles shown."""
        sp = s['_spec']
        base = sp.get('where') or {}
        cols = sp.get('columns') or ['passages', 'files']
        if [c for c in cols if c not in DEAL_COLS] or len(set(cols)) != len(cols):
            self.errors.append(f'V0 card {card.n}: columns {cols} (each of {sorted(DEAL_COLS)}, once)')
            cols = [c for c in dict.fromkeys(cols) if c in DEAL_COLS]
        eps = sp.get('episodes') or []
        if not eps:
            self.errors.append(f'V0 card {card.n}: the dealings table names no episode')
        if not self.inp.has_role and not self.inp.sample:
            self.errors.append(f'V0 card {card.n}: the dealings table needs rows with a role (data/rows/power/episodes.tsv)')
        trs, roles_shown = [], set()
        for ep in eps:
            eid, label = ep.get('id', ''), ep.get('label', '')
            w = dict(base, episode=[eid])
            sel = [r for r in self.inp.rows if match(r, w)]
            rws = sorted(r['row_id'] for r in sel)
            if not sel:
                self.errors.append(f'V0 card {card.n}: episode {eid!r} has no rows')
                continue
            if not label:
                self.errors.append(f'V0 card {card.n}: episode {eid!r} has no label in the story')
            cells = []
            for ci, c in enumerate(cols, 1):
                head, of = DEAL_COLS[c]
                v, rec = self.count(card, f'deal.{eid}.{c}', {'of': of, 'where': w})
                cells.append('<td>' + card.el('deal_' + c, fmt_n(v), rows=rws, source='computed', rec=rec, attrs={'col': ci}) + '</td>')
            parts = []
            for role in ROLES:
                rr = [r['row_id'] for r in sel if r['role'] == role]
                if not rr:
                    continue
                v, rec = self.count(card, f'deal.{eid}.{role}', {'of': 'passage', 'where': dict(w, role=[role])})
                roles_shown.add(role)
                parts.append(card.el('deal_part', f'{ROLE_WORDS[role]} {fmt_n(v)}', rows=rr, source='computed', rec=rec, attrs={'role': role},
                                     inner=html.escape(ROLE_WORDS[role]) + f' <b data-rec="{rec}">{fmt_n(v)}</b>'))
            ln = ('<span class="ln">' + ' · '.join(parts) + '</span>') if parts else ''
            trs.append('<tr><td>' + card.el('deal_label', label, rows=rws, source='story', attrs={'episode': eid}) + ln + '</td>'
                       + ''.join(cells) + '</tr>')
        heads = '<tr><th>' + card.el('th', 'Episode', source='builder') + '</th>' + ''.join(
            '<th class="n">' + card.el('th', DEAL_COLS[c][0], source='builder', attrs={'col': ci}) + '</th>' for ci, c in enumerate(cols, 1)) + '</tr>'
        table = '<table class="deal">' + heads + ''.join(trs) + '</table>'
        sents = [DEAL_DEF] + [t for need, t in DEAL_LIMITS if need & roles_shown]
        note = '<div class="note">' + card.el('deal_note', ' '.join(sents), source='builder') + '</div>'
        body = self.head(card, s) + '<div class="box">' + table + note + '</div>' + self.foot(card)
        return self.page(card, body, N)

    def tests_names(self):
        best, path = None, None
        if os.path.exists(os.path.join(ANALYSIS, 'TESTS.md')):     # the project read the newest release's TESTS.md
            path = os.path.join(ANALYSIS, 'TESTS.md')
        names = {}
        if path:
            for m in re.finditer(r'^- `(T\d)` (.+)$', open(path, encoding='utf-8').read(), re.M):
                names[m.group(1)] = m.group(2).strip()
        return names, path

    def f_tests(self, card, s, N):
        sp = s['_spec']
        names, path = self.tests_names()
        if len(names) != 6:
            self.errors.append(f'V0 card {card.n}: the six test names were not found in a published TESTS.md ({path})')
        of = 'episode' if sp.get('count') == 'episode' else 'row_id'
        blocks = []
        for t in [f'T{k}' for k in range(1, 7)]:
            w = dict(sp.get('where') or {}, tests=[t])
            tot, rt = self.count(card, f'tests.{t}', {'of': of, 'where': w})
            if not tot:
                continue
            rws = sorted(r['row_id'] for r in self.inp.rows if match(r, w))
            segs, parts = [], []
            for hw in HOWS:
                v, rec = self.count(card, f'tests.{t}.{hw}', {'of': of, 'where': dict(w, how_shown=[hw])})
                if not v:
                    continue
                segs.append(card.mark('bar', f'{t} {hw} {v} of {tot}', [r for r in rws if self.inp.by_id[r]['how_shown'] == hw], 'i',
                                      {'class': 'done' if hw == 'done' else 'hollow', 'style': f'width:{100.0 * v / tot:.2f}%', 'data-v': v}))
                parts.append(card.el('test_part', f'{hw} {fmt_n(v)}', rows=[r for r in rws if self.inp.by_id[r]['how_shown'] == hw],
                                     source='computed', rec=rec, inner=f'{hw} <b data-rec="{rec}">{fmt_n(v)}</b>'))
            blocks.append('<div class="tl"><div class="tn">' + card.el('test_name', f'{t} {names.get(t, "")}', source='builder')
                          + card.el('test_total', fmt_n(tot), rows=rws, source='computed', rec=rt, cls='v') + '</div><div class="bar">'
                          + ''.join(segs) + '</div><div class="br">' + ' · '.join(parts) + '</div></div>')
        self.records.append(dict(record=f'{card.n}:tests.source', card=card.n, kind='source', printed='', value=path or '', route1='', route2='',
                                 equal='yes', how='test names read from the newest published analysis release'))
        unit = 'counted in events' if of == 'episode' else 'counted in rows'
        body = (self.head(card, s) + '<div class="box"><div class="sec">' + card.el('sec', f'Where rows about her meet a test, {unit}', source='builder')
                + '</div>' + ''.join(blocks) + '<div class="note">' + card.el('limit_tests', TESTS_SENTENCE, source='builder') + ' '
                + card.el('note', 'Done: the document reports it as having happened. Planned, prepared, asked: a plan, a text written for her, '
                                  'a request; not shown to have happened.', source='builder') + '</div></div>' + self.foot(card))
        return self.page(card, body, N)

    def source_counts(self, card):
        """The counts a sources card may print, each by two routes."""
        p = self.inp.person
        out = {}
        files1 = len(self.inp.listing)
        files2 = len([f for f in os.listdir(text_dir()) if f.endswith('.txt')])
        out['files'] = self.fixed_count(card, 'src.files', files1, files2, 'route 1: lines of documents.tsv of the data repository; route 2: files in text/ of the data repository',
                                        of='doc_id')
        forms = p['_name_desc']

        class rx:                      # any of the person file's name forms (plain strings, or the stage-1 patterns as given)
            search = staticmethod(lambda s: any(r.search(s) for r in p['_name_res']))
        inv = os.path.join(INPUTS, 'INVENTORY_pages.tsv')
        pages1 = set()
        how1 = ''
        if os.path.exists(inv) and not self.inp.sample:
            for r in tsv(inv):
                if r.get('class') == 'named':
                    pages1.add((r.get('doc_id') or r.get('document'), str(r.get('page'))))
            how1 = 'route 1: pages of build/inputs/INVENTORY_pages.tsv with class named'
        pages2 = set()
        for fn in sorted(os.listdir(text_dir())):
            if not fn.endswith('.txt'):
                continue
            doc = fn[:-4]
            text = open(os.path.join(text_dir(), fn), encoding='utf-8').read()
            parts = re.split(r'(?m)^===== page (\d+) \[[^\]]*\] =====$', text)
            for k in range(1, len(parts) - 1, 2):
                if rx.search(unicodedata.normalize('NFC', parts[k + 1]).replace('\u00ad', '')):
                    pages2.add((doc, parts[k]))
        if not how1:
            pages1 = {(d, str(n)) for d in sorted({fn[:-4] for fn in os.listdir(text_dir()) if fn.endswith('.txt')})
                      for n, body in self.inp.pages(d).items() if rx.search(body)}
            how1 = 'route 1 (no inventory used in this build): pages of text/ of the data repository (check_rows.py page rule, white space collapsed) holding a name form of person.json'
        out['pages_named'] = self.fixed_count(card, 'src.pages_named', len(pages1), len(pages2),
                                              how1 + '; route 2: each text/ file of the data repository split at its page markers, raw text searched for the same name forms: ' + ' | '.join(forms),
                                              of='page')
        out['docs_named'] = self.fixed_count(card, 'src.docs_named', len({d for d, _ in pages1}), len({d for d, _ in pages2}),
                                             'documents among those pages, by the same two routes', of='doc_id')
        out['rows'] = self.count(card, 'src.rows', {'of': 'row_id', 'where': {}})
        out['docs_rows'] = self.count(card, 'src.docs_rows', {'of': 'doc_id', 'where': {}})
        out['pages_rows'] = self.count(card, 'src.pages_rows', {'of': 'page', 'where': {}})
        out['events'] = self.count(card, 'src.events', {'of': 'episode', 'where': {}})
        if self.inp.has_passages:      # round 2
            out['passages'] = self.count(card, 'src.passages', {'of': 'passage', 'where': {}})
            if any(r.get('readers') for r in self.inp.rows):
                v1, v2 = both_readers_py(self.inp.rows), both_readers_sql(self.inp.rows)
                out['passages_both_readers'] = self.fixed_count(
                    card, 'src.passages_both_readers', v1, v2,
                    'passages whose rows were written by readers of both reading waves: the readers fields of the passage\'s rows hold an id '
                    'beginning p1_ and one beginning p1b_ (route 1: Python over the rows grouped by passage; route 2: SQLite over the '
                    'readers split into one line each)', of='passage')
        return out

    def f_sources(self, card, s, N, card_rows):
        sp = s['_spec']
        sc = self.source_counts(card)
        read = []
        for i, line in enumerate(sp.get('read_lines') or []):
            h, t, rec = [], [], []
            pos = 0
            for m in re.finditer(r'\{(\w+)\}', line):
                h.append(html.escape(line[pos:m.start()], quote=False)); t.append(line[pos:m.start()])
                if m.group(1) not in sc:
                    need = {'passages': ' (needs rows that carry a passage)', 'passages_both_readers': ' (needs rows that carry a passage and readers)'}
                    self.errors.append(f'V0 card {card.n}: read line placeholder {{{m.group(1)}}} (allowed {sorted(sc)}){need.get(m.group(1), "")}')
                else:
                    v, r = sc[m.group(1)]
                    h.append(f'<b data-rec="{r}">{fmt_n(v)}</b>'); t.append(fmt_n(v)); rec.append(r)
                pos = m.end()
            h.append(html.escape(line[pos:], quote=False)); t.append(line[pos:])
            read.append('<div class="lim" style="margin-top:4px">' + card.el('read_line', ''.join(t), source='computed', rec=' '.join(rec), inner=''.join(h)) + '</div>')
        used = {r for line in read for r in re.findall(r'data-rec="([^"]+)"', line)}
        unused = {r for _, r in sc.values()} - used
        self.records = [r for r in self.records if r['record'] not in unused]      # a count the card does not print is no record
        if sp.get('checked'):
            read.append('<div class="lim" style="margin-top:6px">' + card.el('checked_line', sp['checked'], source='story') + '</div>')
        lim = ['<b>' + card.el('sec_inline', 'What this does not show.', source='builder') + '</b>']
        for k in LIMIT_KEYS:            # round 2: exactly the limits person.json lists (default all five; check S1)
            if k in self.inp.limits:
                lim.append(card.el('limit', LIMITS[k], source='builder', attrs={'limit': k}))
        for extra in sp.get('limits_extra') or []:
            lim.append(card.el('limit_extra', extra, source='story'))
        # 2026-12-08 (supervisor): documents "quoted" lists only the files of the quoted passages. Round 2: those files are the files of
        # the rows the quote cards of this set print, computed; a hand list (documents_rows) that disagrees fails check S1.
        doc_sec = 'The documents behind these cards, by posted title · '
        how2 = 'documents behind the rows that the cards of this set print (route 2: distinct of the same list)'
        if sp.get('documents') == 'quoted':
            card_rows = sorted({r for c in self.cards for e in c.els if e['kind'] == 'quote' and c.kind == 'quote' for r in e['rows'].split()})
            doc_sec = 'The files quoted on these cards, by posted title · '
            spec_rows = {q.get('row') for st in self.inp.story if st['kind'] == 'quote' for q in st['_spec'].get('quotes') or []}
            docs2 = {self.inp.by_id[r]['doc_id'] for r in spec_rows if r in self.inp.by_id}
            how2 = ('files of the rows the quote cards print (route 1: the rows of the quotation elements on the cards; route 2: the rows '
                    'the story\'s quote specs name)')
        docs = sorted({self.inp.by_id[r]['doc_id'] for r in card_rows} if sp.get('documents', 'cards') in ('cards', 'quoted')
                      else {r['doc_id'] for r in self.inp.rows})
        if sp.get('documents') == 'quoted':
            v, rec = self.fixed_count(card, 'src.documents_listed', len(docs), len(docs2), how2, of='doc_id')
        else:
            v, rec = self.fixed_count(card, 'src.documents_listed', len(docs), len(set(docs)), how2, of='doc_id')
        dl = []
        for d in sorted(docs, key=lambda d: (self.inp.listing[d]['title'].lower(), d)):
            dl.append('<div class="doc">' + card.el('doc_title', self.inp.listing[d]['title'], rows=sorted(r for r in card_rows if self.inp.by_id[r]['doc_id'] == d),
                                                    source='rows', attrs={'doc': d}) + '</div>')
        body = (self.head(card, s) + '<div class="box"><div class="sec">' + card.el('sec', 'What was read', source='builder') + '</div>' + ''.join(read) + '</div>'
                + '<div class="box"><div class="lim">' + ' '.join(lim) + '</div></div>'
                + '<div class="box"><div class="sec">' + card.el('sec', f'{doc_sec}{fmt_n(v)}', source='computed', rec=rec,
                                                                inner=html.escape(doc_sec) + f'<b data-rec="{rec}">{fmt_n(v)}</b>') + '</div>'
                + ''.join(dl) + '</div>' + self.foot(card))
        return self.page(card, body, N)

    # ------------------------------------------------------------------------------------------------- the whole set
    def build(self):
        N = len(self.inp.story)
        if N > 10:
            self.errors.append(f'K1 the story has {N} cards (at most ten)')
        pages = []
        for i, s in enumerate(self.inp.story, 1):
            card = Card(self, i, s)
            self.cards.append(card)
            if s['kind'] == 'sources':
                pages.append(None)
                continue
            try:
                pages.append(getattr(self, 'f_' + s['kind'])(card, s, N))
            except (KeyError, ValueError, TypeError) as x:
                self.errors.append(f'V0 card {i} ({s["kind"]}): {type(x).__name__} {x}')
                pages.append('')
        rows_on_cards = sorted({r for c in self.cards for e in c.els for r in e['rows'].split() if r})
        for i, s in enumerate(self.inp.story, 1):
            if s['kind'] == 'sources':
                pages[i - 1] = self.f_sources(self.cards[i - 1], s, N, rows_on_cards)
        return pages


def both_readers_py(rows):
    """Passages whose rows were written by readers of both reading waves (route 1)."""
    rd = collections.defaultdict(set)
    for r in rows:
        rd[r['passage']] |= set(str(r.get('readers') or '').split())
    return sum(1 for ids in rd.values() if any(x.startswith('p1_') for x in ids) and any(x.startswith('p1b_') for x in ids))


def both_readers_sql(rows):
    """The same count through SQLite (route 2)."""
    db = sqlite3.connect(':memory:')
    db.execute('create table rd (passage text, reader text)')
    for r in rows:
        db.executemany('insert into rd values (?,?)', [(r['passage'], x) for x in str(r.get('readers') or '').split()] or [(r['passage'], '')])
    return db.execute("select count(*) from (select passage from rd group by passage having sum(reader like 'p1\\_%' escape '\\') > 0 "
                      "and sum(reader like 'p1b\\_%' escape '\\') > 0)").fetchone()[0]


def quote_key(classes):
    """The key under a quote card's quotations: QKEY_LEAD, then one clause for each box style drawn (check A4)."""
    cl = [QKEY_CLAUSE[c] for c in classes]
    if not cl:
        return QKEY_LEAD
    t = '; '.join(cl)
    return QKEY_LEAD + ' ' + t[0].upper() + t[1:] + '.'


def row_tag_text(r, has_role):
    """The tag of a line of the rows card: the row's kind, then its role (round 2) or, without roles, its how_shown where it is not
    the kind's own (check A3)."""
    if has_role:
        return KIND_SHORT[r['kind']] + (' · ' + ROLE_WORDS[r['role']] if r['role'] else '')
    return KIND_SHORT[r['kind']] + ('' if r['how_shown'] == KIND_OWN_HOW[r['kind']] else ' · ' + r['how_shown'])


def mast_text(person, sample, trial):
    left = person.get('masthead', 'The USAID Files · The Administrator')
    if sample:
        left = 'SAMPLE · ' + left
    if trial:
        left = 'TRIAL · ' + left
    return left


def cut_title(t, room=None):
    if not room or len(t) <= room:
        return t
    cut = t[:room - 1]
    if t[room - 1] not in ' ,;:':
        cut = cut.rsplit(' ', 1)[0]
    return cut.rstrip(' ,;:–-') + '…'


def title_ok(printed, full):
    """Check T3: the whole posted title, or its start cut at a word boundary with "…" after it."""
    if printed == full:
        return True
    if not printed.endswith('…'):
        return False
    stem = printed[:-1]
    return bool(stem) and full.startswith(stem) and len(stem) < len(full) and \
        (full[len(stem)] in ' ,;:–-' or not full[len(stem) - 1].isalnum() or not full[len(stem)].isalnum())


def place_landmark_labels(labels, x0, x1, pad=6, lead_pad=5):
    """Rows and positions for the timeline's landmark labels (round 2). A label must not overlap another label in its row, and must
    not stand across the leader (the dotted line from a label down to its marker) of a label in a row above it. Each label is
    centred on its marker, or starts or ends just beside it; the choice with the fewest rows wins, then the most centred labels.
    Sets q['cx'] and q['lvl'] on every label; without any choice that keeps the leaders clear it marks every label 'keyed' (the
    timeline then lists the labels as a lettered key and draws a letter tag on each leader)."""
    import itertools
    n = len(labels)

    def centre(q, how):
        x, w = q['m']['x'], q['w']
        cx = {'c': x, 'l': x - 6 + w / 2, 'r': x + 6 - w / 2}[how]
        return min(max(cx, x0 + w / 2), x1 - w / 2)

    def layout(cxs, check_leaders):
        covers = lambda i, j: cxs[i] - labels[i]['w'] / 2 - lead_pad < labels[j]['m']['x'] < cxs[i] + labels[i]['w'] / 2 + lead_pad
        above = {j: {i for i in range(n) if i != j and check_leaders and covers(i, j)} for j in range(n)}   # i must sit above j
        order, done = [], set()
        while len(order) < n:
            ready = sorted((j for j in range(n) if j not in done and above[j] <= done), key=lambda j: labels[j]['m']['x'])
            if not ready:
                return None
            order.append(ready[0])
            done.add(ready[0])
        lvl = {}
        for j in order:
            r = max([lvl[i] + 1 for i in above[j]] or [0])
            while any(lvl[i] == r and not (cxs[j] + labels[j]['w'] / 2 + pad < cxs[i] - labels[i]['w'] / 2
                                           or cxs[j] - labels[j]['w'] / 2 - pad > cxs[i] + labels[i]['w'] / 2) for i in lvl):
                r += 1
            lvl[j] = r
        return lvl

    best = None
    for combo in itertools.product('clr', repeat=n):
        cxs = [centre(q, h) for q, h in zip(labels, combo)]
        lvl = layout(cxs, True)
        if lvl is None:
            continue
        score = (max(lvl.values()) + 1 if lvl else 0, sum(h != 'c' for h in combo), sum(abs(c - q['m']['x']) for c, q in zip(cxs, labels)))
        if best is None or score < best[0]:
            best = (score, cxs, lvl)
    if best is None:
        for q in labels:
            q['keyed'] = True
        cxs = [centre(q, 'c') for q in labels]
        best = (None, cxs, layout(cxs, False))
    for j, q in enumerate(labels):
        q['cx'], q['lvl'] = best[1][j], best[2][j]
    return labels


def shape_path(shape, x, y, r):
    if shape == 'circle':
        return f'M{x - r:.2f},{y:.2f} a{r:.2f},{r:.2f} 0 1,0 {2 * r:.2f},0 a{r:.2f},{r:.2f} 0 1,0 {-2 * r:.2f},0 Z'
    if shape == 'square':
        s = r * 0.88
        return f'M{x - s:.2f},{y - s:.2f} H{x + s:.2f} V{y + s:.2f} H{x - s:.2f} Z'
    if shape == 'diamond':
        s = r * 1.22
        return f'M{x:.2f},{y - s:.2f} L{x + s:.2f},{y:.2f} L{x:.2f},{y + s:.2f} L{x - s:.2f},{y:.2f} Z'
    if shape == 'triangle':
        s = r * 1.2
        return f'M{x:.2f},{y - s:.2f} L{x + s:.2f},{y + s * 0.8:.2f} L{x - s:.2f},{y + s * 0.8:.2f} Z'
    if shape == 'chevron':      # a triangle pointing down
        s = r * 1.2
        return f'M{x - s:.2f},{y - s * 0.8:.2f} L{x + s:.2f},{y - s * 0.8:.2f} L{x:.2f},{y + s:.2f} Z'
    if shape == 'hexagon':
        import math
        pts = [(x + r * 1.08 * math.cos(math.pi / 6 + k * math.pi / 3), y + r * 1.08 * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)]
        return 'M' + ' L'.join(f'{a:.2f},{b:.2f}' for a, b in pts) + ' Z'
    raise ValueError(shape)


def icon(shape, col, solid):
    return (f'<svg width="12" height="12" viewBox="0 0 12 12"><path d="{shape_path(shape, 6, 6, 4.1)}" fill="{col if solid else "#FFFFFF"}" '
            f'stroke="{col}" stroke-width="{0.8 if solid else 1.3}"/></svg>')


# ----------------------------------------------------------------------------------------------------------- reading a built set back
class Parse(html.parser.HTMLParser):
    """Every data-el element of a card: its attributes and its text (nested data-el elements are not used)."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.els, self.stack, self.body = [], [], {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'body':
            self.body = a
        void = tag in ('path', 'circle', 'rect', 'line', 'br', 'meta')
        if 'data-el' in a:
            e = dict(tag=tag, attrs=a, text=[], seq=[])
            self.els.append(e)
            if not void:
                self.stack.append([tag, e, 0])
        elif self.stack and not void:
            self.stack[-1][2] += 1 if tag == self.stack[-1][0] else 0
            if 'data-rec' in a:
                for _, e, _ in self.stack:
                    e['seq'].append(('rec', a['data-rec']))

    def handle_startendtag(self, tag, attrs):
        a = dict(attrs)
        if 'data-el' in a:
            self.els.append(dict(tag=tag, attrs=a, text=[], seq=[]))

    def handle_endtag(self, tag):
        if self.stack and tag == self.stack[-1][0]:
            if self.stack[-1][2]:
                self.stack[-1][2] -= 1
            else:
                self.stack.pop()

    def handle_data(self, data):
        for _, e, _ in self.stack:
            e['text'].append(data)
            e['seq'].append(('t', data))


def read_card(path):
    p = Parse()
    p.feed(open(path, encoding='utf-8').read())
    for e in p.els:
        e['text'] = ''.join(e['text'])
        e['id'] = e['attrs']['data-el']
        e['rows'] = (e['attrs'].get('data-rows') or '').split()
    return p.body, p.els, open(path, encoding='utf-8').read()


def headline_claims(text, person):
    """Act verbs that have her as their subject: (verb, 'speech'|'deed')."""
    forms = [f for f in (person.get('name_forms') or []) + [person.get('name', '')] if f]
    surnames = {f.split()[-1] for f in forms}
    subj = re.compile(r"\b(she|" + '|'.join(re.escape(f) for f in sorted(forms, key=len, reverse=True)) + r"|the Administrator|" +
                      '|'.join(re.escape(s) for s in surnames) + r")\b", re.I)
    t = re.sub(r'“[^”]*”|"[^"]*"', ' ', text)
    out = []
    for clause in re.split(r'[;:.!?]|\band\b(?=\s+(?:she|her|a|an|the)\b)|\bbut\b|—|–', t):
        for m in subj.finditer(clause):
            tail = clause[m.end():].split()
            prev = None
            for w in tail[:5]:
                wl = re.sub(r'[^a-z]', '', w.lower())
                if wl in PASSIVE:
                    break
                if wl in SPEECH or wl in DEED:
                    if prev not in PASSIVE:
                        out.append((wl, 'speech' if wl in SPEECH else 'deed'))
                    break
                prev = wl
    return out


_LEX = {}


def name_lexicon(inp, with_lower=False):
    """Person-name tokens: names in the e-mail headers of the given texts (From/To/Cc lines) whose lower-case form is rare in the
    corpus (fewer than three times). With with_lower: also the corpus's lower-case word counts."""
    if 'lex' in _LEX:
        return (_LEX['lex'], _LEX['lower']) if with_lower else _LEX['lex']
    lower, cand, disp = collections.Counter(), collections.Counter(), collections.Counter()
    for fn in sorted(os.listdir(text_dir())):
        if not fn.endswith('.txt'):
            continue
        text = open(os.path.join(text_dir(), fn), encoding='utf-8').read()
        for w in re.findall(r"\b[a-z][a-z'’-]{2,}\b", re.sub(r'\S*@\S*|https?://\S+|www\.\S+|\S+\.(?:com|gov|org|net)\S*', ' ', text)):
            lower[w] += 1
        for line in re.findall(r'^\s*(?:From|To|Cc|CC|Bcc|Sent by)\s*:\s*(.*)$', text, re.M):
            # a display name after an address ("jdoe@usaid.gov Jane Doe,"): two or three capitalised words are a person
            for m in re.finditer(r"\S+@\S+\s+((?:[A-Z][a-z][a-zA-Z'’-]+\s+){1,2}[A-Z][a-z][a-zA-Z'’-]+)\s*(?:,|$)", line):
                for w in m.group(1).split():
                    disp[w] += 1
            line = re.sub(r'\S+@\S+', ' ', line)
            for w in re.findall(r"\b[A-Z][a-z][a-zA-Z'’-]+\b", line):
                cand[w] += 1
    stop = {'Office', 'Bureau', 'Team', 'Group', 'Mission', 'Working', 'Programs', 'Program', 'Sub', 'Troika', 'Front', 'Agency',
            'Administrator', 'Deputy', 'Chief', 'Officer', 'Director', 'Senior', 'Advisor', 'Adviser', 'Digital', 'Democracy', 'Rights',
            'Information', 'Integrity', 'Resilience', 'Council', 'Center', 'Centre', 'Global', 'Engagement', 'United', 'States', 'Meta',
            'Google', 'YouTube', 'Twitter', 'Microsoft', 'Facebook', 'Instagram', 'Gmail', 'Hotmail', 'Outlook', 'State', 'Department',
            'White', 'House', 'National', 'Security', 'Washington', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday',
            'Sunday', 'Subject', 'Sent', 'Date', 'Attachments', 'Importance', 'High', 'Re', 'Fwd', 'Fw', 'Calendar', 'Meeting', 'Invite',
            'Updated', 'Accepted', 'Tentative', 'Declined', 'Canceled', 'Cancelled', 'Response', 'Requested', 'Optional', 'Required'}
    stop |= {m.capitalize() for m in MONTHS}
    lex = {w for w, n in cand.items() if w not in stop and lower[w.lower()] < 3}
    lex |= {w for w, n in disp.items() if w not in stop and lower[w.lower()] < 20}
    _LEX['lex'], _LEX['lower'] = lex, lower
    return (lex, lower) if with_lower else lex


def not_person_words(inp):
    """Capitalised words known not to be persons: places of the catalogue (country field of version 2026-12-07c), organisations of
    its counterpart field (an entry of one word, or one that carries an organisation word such as Foundation or Ministry; an entry of
    two plain words may be a person and is not taken), less any header name; months, days; the person file's not_names.
    Read from rows.jsonl of the data repository (the project read data/rows/rows_v2.version-2026-12-07c.jsonl: the same country and
    counterpart fields, row for row)."""
    lex = name_lexicon(inp)
    out = set(inp.person.get('not_names') or [])
    out |= {m.capitalize() for m in MONTHS} | {'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'}
    src = os.path.join(DATA, 'rows.jsonl')
    if os.path.exists(src):
        for l in open(src, encoding='utf-8'):
            r = json.loads(l)
            out |= {w for w in re.findall(r"[A-Z][a-zA-Z'’-]+", r.get('country') or '') if w not in lex}
            for c in (r.get('counterpart') or '').split(';'):
                toks = re.findall(r"[A-Za-z][a-zA-Z'’&-]*", c)
                if len(toks) == 1 or set(toks) & ORG_WORDS:
                    out |= {w for w in toks if w[0].isupper() and w not in lex}
    return out


def find_names(text, tools):
    """Spans of text that name a person who may not be named on a card (check N1): (a) a title followed by a name; (b) a name from
    the files' e-mail headers; (c) two capitalised words in a row of which one is rare in the files as a lower-case word and is no
    known place or organisation. Allowed: her name forms, every name a posted title carries, the person file's allowed_names."""
    lex, lower, notp, allow = tools
    hits = []
    for m in re.finditer(r'\b' + TITLED + r"\s+([A-Z][a-zA-Z'’-]+)", text):
        w = re.sub(r"[’']s$", '', m.group(1))
        if w not in allow and w not in notp and not re.fullmatch(r'[A-Z]{2,}', w):
            hits.append((m.start(), m.end(), m.group(0)))
    for m in re.finditer(r"\b[A-Z][a-z][a-zA-Z'’-]+\b", text):
        w = re.sub(r"[’']s$", '', m.group(0))
        if w in lex and w not in allow and w not in notp:
            hits.append((m.start(), m.end(), m.group(0)))
    for m in re.finditer(r"\b([A-Z][a-zA-Z'’-]+)\s+([A-Z][a-zA-Z'’-]+)\b", text):
        ws_ = [re.sub(r"[’']s$", '', w) for w in m.groups()]
        if any(re.fullmatch(r'[A-Z0-9&/-]{2,}', w) for w in ws_):
            continue

        def is_rare(w):
            parts = [x for x in re.split(r'[-–]', w) if x]
            return all(lower[x.lower()] < 3 and x not in notp and x not in allow and not re.fullmatch(r'[A-Z0-9]{2,}', x) for x in parts) \
                and w not in allow and w.lower() not in ('the', 'a', 'an')
        rare = [w for w in ws_ if is_rare(w)]
        if rare and all(w not in notp or w in rare or w in ('The', 'A', 'An', 'Of', 'And', 'For') for w in ws_):
            hits.append((m.start(), m.end(), m.group(0)))
    return sorted(set(hits))


def name_tools(inp):
    lex, lower = name_lexicon(inp, with_lower=True)
    return lex, lower, not_person_words(inp), allowed_names(inp)


def allowed_names(inp):
    p = inp.person
    allowed = set()
    for f in (p.get('name_forms') or []) + [p.get('name', '')] + (p.get('allowed_names') or []):
        allowed |= set(re.findall(r"[A-Z][a-zA-Z'’-]+", f))
    for r in inp.listing.values():
        allowed |= set(re.findall(r"\b[A-Z][a-z][a-zA-Z'’-]+\b", r['title']))
    return allowed


# ----------------------------------------------------------------------------------------------------------- the checks
def unit_word(text):
    """The unit word beside a printed number: the first of the next four words that names a unit (UNIT_OF), or None; a full stop,
    semicolon or colon ends the search."""
    for tok in re.findall(r"[A-Za-z’'-]+|[.;:!?]", text or '')[:4]:
        if tok in '.;:!?':
            return None
        if tok.lower() in UNIT_OF:
            return tok.lower()
    return None


def rec_of(r):
    """What a record counted: its `of` column, else the `of` of its JSON expression (row_id by default)."""
    if r.get('of'):
        return r['of']
    if (r.get('how') or '').startswith('{'):
        return json.loads(r['how']).get('of', 'row_id')
    return ''


def mask_quotes(t):
    return re.sub(r'“[^”]*”|"[^"]*"', lambda m: ' ' * len(m.group(0)), t)


def held_clauses(text):
    """(start, end) of each clause of text that says something took place, was held, or that someone met (quotations masked)."""
    t = mask_quotes(text)
    out, pos = [], 0
    for m in re.finditer(r'[;.!?]|$', t):
        seg = t[pos:m.start()]
        if HELD_RE.search(seg):
            out.append((pos, m.start()))
        pos = m.end()
        if m.start() >= len(t):
            break
    return out


def role_held_only(expr):
    roles = (expr.get('where') or {}).get('role')
    return bool(roles) and set(roles) <= {'held'}


def group_key_of(sp, r):
    g = sp.get('group') or 'row'
    if g == 'passage':
        return 'passage:' + r['passage']
    if g == 'episode' and r['episode']:
        return r['episode']
    return 'row:' + r['row_id']


def run_checks(bdir, inp, verbose=True):
    """Every text check on a built set, read back from its HTML. Returns a list of failures 'ID message'."""
    meta = json.load(open(os.path.join(bdir, 'BUILD.json'), encoding='utf-8'))
    pref = meta['prefix']
    F = []
    story = inp.story
    N = len(story)
    if N > 10:
        F.append(f'K1 {N} cards (at most ten)')
    cards = []
    for i in range(1, N + 1):
        p = os.path.join(bdir, f'{pref}card-{i}.html')
        if not os.path.exists(p):
            F.append(f'K1 card {i}: {pref}card-{i}.html is missing'); continue
        body, els, raw = read_card(p)
        cards.append((i, body, els, raw))
    extra = [f for f in os.listdir(bdir) if re.fullmatch(re.escape(pref) + r'card-(\d+)\.html', f) and int(re.findall(r'\d+', f)[-1]) > N]
    if extra:
        F.append(f'K1 card files beyond the story: {extra}')
    rows, by_id, person = inp.rows, inp.by_id, inp.person
    trial = str(meta.get('build_id', '')).startswith('TRIAL-')
    mast = mast_text(person, inp.sample, trial)
    # SMP: sample and trial marking
    if inp.sample:
        for f in os.listdir(bdir):
            if f not in ('BUILD.md', 'BUILD.json') and not f.startswith('SAMPLE-'):
                F.append(f'SMP file {f} of a sample build lacks SAMPLE in its name')
    if trial:
        for f in os.listdir(bdir):
            if f not in ('BUILD.md', 'BUILD.json') and not f.startswith('TRIAL-'):
                F.append(f'SMP file {f} of a trial build lacks TRIAL in its name')
    listing_titles = {d: r['title'] for d, r in inp.listing.items()}
    lim_texts = {ws(v): k for k, v in LIMITS.items()}
    quoted_docs, printed_titles = set(), collections.defaultdict(dict)
    sources_docs, sources_card = None, None
    tools = name_tools(inp)
    el_tsv = {r['element']: r for r in tsv(os.path.join(bdir, pref + 'elements.tsv'))} if os.path.exists(os.path.join(bdir, pref + 'elements.tsv')) else {}
    rec_tsv = {r['record']: r for r in tsv(os.path.join(bdir, pref + 'record.tsv'))} if os.path.exists(os.path.join(bdir, pref + 'record.tsv')) else {}
    seen_ids = set()
    timeline_keys, rows_keys = {}, {}
    for i, body, els, raw in cards:
        s = story[i - 1]
        if body.get('data-form') != s['kind']:
            F.append(f'H1 card {i}: form {body.get("data-form")!r}, the story says {s["kind"]!r}')
        byk = collections.defaultdict(list)
        for e in els:
            byk[e['id'].split('.', 1)[1].rstrip('0123456789')].append(e)
            seen_ids.add(e['id'])
            # E1: every element in elements.tsv with the same text; every string rests on rows or names its source
            t = el_tsv.get(e['id'])
            if t is None:
                F.append(f'E1 {e["id"]}: not in elements.tsv')
            elif e['tag'] not in ('path', 'i') and ws(t['text']) != ws(e['text']):
                F.append(f'E1 {e["id"]}: the card reads {ws(e["text"])[:80]!r}, elements.tsv {ws(t["text"])[:80]!r}')
            elif t and not t['rows'] and t['source'] == 'rows':
                F.append(f'E1 {e["id"]}: a string from rows rests on no row')
            for r in e['rows']:
                if r not in by_id:
                    F.append(f'E1 {e["id"]}: rests on {r}, which is not a row')
        # K1 masthead and numbering
        m_el = byk.get('mast', [{}])[0]
        if ws(m_el.get('text', '')) != ws(mast):
            F.append(f'K1 card {i}: masthead {m_el.get("text")!r}, expected {mast!r}')
        pg = byk.get('page_no', [{}])[0]
        if ws(pg.get('text', '')) != f'{i} / {N}':
            F.append(f'K1 card {i}: page number {pg.get("text")!r}, expected "{i} / {N}"')
        feet = {ws(e['text']) for e in byk.get('foot', [])}
        if trial and ws(TRIAL_FOOT) not in feet:
            F.append(f'SMP card {i}: a trial build\'s card foot lacks the trial sentence {TRIAL_FOOT!r}')
        if not trial and ws(TRIAL_FOOT) in feet:
            F.append(f'SMP card {i}: the trial sentence stands on a card of a build that is no trial')
        # H1 headline equals the story
        if s['kind'] == 'lead':
            hn, hu = byk.get('hero_number', [{}])[0], byk.get('hero_unit', [{}])[0]
            got = ws(f'{hn.get("text", "")} {hu.get("text", "")}')
        else:
            got = ws(byk.get('headline', [{}])[0].get('text', ''))
        if got != ws(s['headline']):
            F.append(f'H1 card {i}: headline {got!r}; the story file says {ws(s["headline"])!r}')
        # H2 numbers in the headline are declared and equal their computed value
        hc = s['_spec'].get('headline_counts') or {}
        head_exprs = []           # (start, end, expr) of each declared headline number (A2 held, round 2)
        for mt in re.finditer(r'\b\d[\d,]*\b|\b(?:' + '|'.join(w for w in NUMWORDS if w not in ('one', 'once')) + r')\b', got, re.I):
            tok = mt.group(0)
            if re.fullmatch(r'(19|20)\d\d', tok):
                if not any(tok in (r['date_printed'] or '') or (r['_iso'] or '').startswith(tok) for r in s['_proving']):
                    F.append(f'H2 card {i}: the headline year {tok} is not a date of its proving rows')
                continue
            if s['kind'] == 'lead' and tok == hn.get('text'):
                continue
            key = tok.lower()
            if key not in {k.lower() for k in hc}:
                F.append(f'H2 card {i}: the headline number {tok!r} is not declared in spec.headline_counts')
                continue
            expr = next(v for k, v in hc.items() if k.lower() == key)
            head_exprs.append((mt.start(), mt.end(), expr))
            u = unit_word(got[mt.end():])
            if u and UNIT_OF[u] != expr.get('of', 'row_id'):
                F.append(f'P1 card {i}: the headline number {tok} stands beside {u!r}, but spec.headline_counts counts it of '
                         f'{expr.get("of", "row_id")!r} ({u} = {UNIT_OF[u]!r})')
            want = int(tok.replace(',', '')) if tok[0].isdigit() else NUMWORDS[key]
            v1, v2 = count_py(rows, expr), count_sql(rows, expr)
            if not (v1 == v2 == want):
                F.append(f'H2 card {i}: the headline says {tok}; the rows give {v1} (route 2: {v2})')
        # A2 act verbs in the headline need a done 'said' or 'did' row among the card's rows
        card_rows = {r['row_id'] for r in s['_proving']}
        for verb, typ in headline_claims(got, person):
            need = 'said' if typ == 'speech' else 'did'
            if not any(by_id[r]['kind'] == need and by_id[r]['how_shown'] == 'done' for r in card_rows if r in by_id):
                kinds = sorted({by_id[r]['kind'] for r in card_rows if r in by_id})
                F.append(f'A2 card {i}: the headline says she {verb!r}, but no proving row of the card is a done {need!r} row (kinds: {kinds})')
        # A2 (round 2): a headline that says something took place, was held, or that she met someone needs rows with role = held;
        # a number in that clause must be counted over role held only
        for a0, b0 in held_clauses(got):
            phrase = HELD_RE.search(mask_quotes(got)[a0:b0]).group(0)
            if not inp.has_role:
                if not inp.sample:
                    F.append(f'A2 card {i}: the headline says {phrase!r}, but role is empty in the rows: whether a passage reports it as held '
                             f'is the supervisor\'s judged field (episodes.tsv); a real build cannot prove it')
                continue
            nums = [x for x in head_exprs if a0 <= x[0] < b0]
            if nums:
                for _, _, ex in nums:
                    if not role_held_only(ex):
                        F.append(f'A2 card {i}: the headline says {phrase!r}; its number is not counted over role held only ({json.dumps(ex, sort_keys=True)})')
            elif not any(by_id[r].get('role') == 'held' for r in card_rows if r in by_id):
                F.append(f'A2 card {i}: the headline says {phrase!r}, but no proving row of the card has role held')
        qboxes = re.findall(r'<div class="qblk (\w+)" data-qkind="(\w+)">', raw)
        for bi, (cls_, qk) in enumerate(qboxes):
            if QCLASS.get(qk) != cls_:
                F.append(f'A1 card {i}: quotation box {bi + 1} is drawn {cls_!r} for a {qk} row (must be {QCLASS.get(qk)!r})')
        if s['kind'] == 'quote':
            # A4 the key names exactly the box styles the card draws
            drawn = {c for c, _ in qboxes}
            keys_ = byk.get('quote_key', [])
            if not keys_:
                F.append(f'A4 card {i}: no key under the quotations')
            for e in keys_:
                named = {c for c, pat in QKEY_FIND.items() if re.search(pat, e['text'])}
                if named != drawn:
                    F.append(f'A4 {e["id"]}: the key names {sorted(named)}; the card draws {sorted(drawn)}')
        # P1 (round 2): a table cell's count agrees with its column head
        heads = {e['attrs'].get('data-col'): e for e in byk.get('th', []) if e['attrs'].get('data-col')}
        for e in els:
            col = e['attrs'].get('data-col')
            if col and e['attrs'].get('data-rec') and e['id'].split('.', 1)[1].rstrip('0123456789') != 'th':
                r = rec_tsv.get(e['attrs']['data-rec'])
                u = unit_word(heads[col]['text']) if col in heads else None
                if r and u and UNIT_OF[u] != rec_of(r):
                    F.append(f'P1 {e["id"]}: the column reads {heads[col]["text"]!r}; the record counted it of {rec_of(r)!r}')
        for e in els:
            k = e['id'].split('.', 1)[1].rstrip('0123456789')
            text = ws(e['text'])
            # Q1 quotation = the row's quote or a contiguous piece of it, cut at word boundaries
            if k == 'quote':
                r = by_id.get(e['rows'][0]) if e['rows'] else None
                if not r:
                    F.append(f'Q1 {e["id"]}: a quotation with no row')
                else:
                    full = ws(r['quote'])
                    pos = full.find(text)
                    if len(text) < 15 or pos < 0:
                        F.append(f'Q1 {e["id"]}: the quotation is not the row {r["row_id"]} quote or a contiguous piece of it')
                    elif (pos > 0 and full[pos - 1].isalnum() and text[0].isalnum()) or \
                            (pos + len(text) < len(full) and full[pos + len(text)].isalnum() and text[-1].isalnum()):
                        F.append(f'Q1 {e["id"]}: the piece of row {r["row_id"]} is cut inside a word')
            # A1 the quote label, its note and its box are set by the row's kind
            if k in ('quote_label', 'quote_note'):
                r = by_id.get(e['rows'][0]) if e['rows'] else None
                want = (QLABEL if k == 'quote_label' else QNOTE).get(r['kind']) if r else None
                if r and text != ws(want):
                    F.append(f'A1 {e["id"]}: row {r["row_id"]} is {r["kind"]}; its {k.replace("_", " ")} reads {text!r} (must be {want!r})')
                if r and k == 'quote_label' and e['attrs'].get('data-kind') != r['kind']:
                    F.append(f'A1 {e["id"]}: the slot is marked {e["attrs"].get("data-kind")!r}, the row is {r["kind"]}')
            if k == 'quote_speaker':
                r = by_id.get(e['rows'][0]) if e['rows'] else None
                if r and text != ws(r['speaker']):
                    F.append(f'A1 {e["id"]}: speaker {text!r}; the row records {r["speaker"]!r}')
            # D1 every printed date is the row's date_printed
            if k in ('row_date', 'quote_date') or (k == 'landmark_label'):
                rid = e['attrs'].get('data-date-row') or (e['rows'][0] if e['rows'] else '')
                r = by_id.get(rid)
                if not r:
                    F.append(f'D1 {e["id"]}: a date with no row')
                elif k == 'landmark_label':
                    if not text.endswith(' · ' + ws(r['date_printed'])):
                        F.append(f'D1 {e["id"]}: the landmark reads {text!r}; row {rid} prints {r["date_printed"]!r}')
                elif text != ws(r['date_printed']):
                    F.append(f'D1 {e["id"]}: the card prints {text!r}; row {rid} prints {r["date_printed"]!r}')
            # A3 how a row is shown is visible: tag and marker fill
            if k == 'row_tag':
                r = by_id.get(e['rows'][0]) if e['rows'] else None
                if r:
                    want = row_tag_text(r, inp.has_role)
                    solid = r['role'] == 'held' if inp.has_role else r['how_shown'] == 'done'
                    if text != want or (('hollow' in (e['attrs'].get('class') or '')) == solid):
                        F.append(f'A3 {e["id"]}: the tag reads {text!r} ({e["attrs"].get("class")}); row {r["row_id"]} is {r["kind"]}, '
                                 f'{r["how_shown"]}, role {r["role"] or "empty"}')
            if k == 'marker':
                lead = by_id.get(e['attrs'].get('data-lead'))
                if not lead or lead['row_id'] not in e['rows']:
                    F.append(f'T1 {e["id"]}: a marker whose lead row is not among its rows')
                    continue
                mkind = lead['passage_kind'] if str(e['attrs'].get('data-key', '')).startswith('passage:') else lead['kind']
                if e['attrs'].get('data-shape') != SHAPE.get(mkind) or e['attrs'].get('data-kind') != mkind:
                    F.append(f'A3 {e["id"]}: shape {e["attrs"].get("data-shape")} for a {mkind} ' + ('passage' if mkind != lead['kind'] or
                             str(e['attrs'].get('data-key', '')).startswith('passage:') else 'row'))
                solid = lead['role'] == 'held' if inp.has_role else lead['how_shown'] == 'done'
                if e['attrs'].get('data-fill') != ('solid' if solid else 'hollow') or (e['attrs'].get('fill') == '#FFFFFF') == solid:
                    F.append(f'A3 {e["id"]}: fill {e["attrs"].get("data-fill")} ({e["attrs"].get("fill")}) for a row shown {lead["how_shown"]}, '
                             f'role {lead["role"] or "empty"} (solid only for ' + ('role held)' if inp.has_role else 'done)'))
                if e['attrs'].get('data-iso') != lead['_iso']:
                    F.append(f'D1 {e["id"]}: the marker stands at {e["attrs"].get("data-iso")}; row {lead["row_id"]} is dated {lead["_iso"]}')
                timeline_keys.setdefault(i, {})[e['attrs'].get('data-key')] = e
            if k == 'row_date':
                rows_keys.setdefault(i, set()).add(tuple(sorted(e['rows'])))
            # T3 (round 2): a posted title printed whole, or cut at its end at a word boundary with "…"; never cut in front
            if k in ('quote_doc', 'row_doc', 'doc_title'):
                r = by_id.get(e['rows'][0]) if e['rows'] else None
                doc = e['attrs'].get('data-doc') or (r['doc_id'] if r else '')
                full = listing_titles.get(doc, '')
                printed = re.sub(r', p\. \d+$', '', text) if k != 'doc_title' else text
                if not full or not title_ok(printed, ws(full)):
                    F.append(f'T3 {e["id"]}: the title reads {printed!r}; the posted title of {doc} is {full!r} (whole, or cut at its end with "…")')
                if k in ('quote_doc', 'doc_title'):
                    printed_titles[doc].setdefault(k, set()).add(printed)
                if k == 'quote_doc' and s['kind'] == 'quote':
                    quoted_docs.add(doc)
            # P1 (round 2): a number printed beside a unit word was counted of that unit (passages = passage, files = doc_id, ...)
            seq = e.get('seq') or []
            for si, (typ, val) in enumerate(seq):
                if typ != 'rec':
                    continue
                r = rec_tsv.get(val)
                if not r or r['kind'] != 'count':
                    continue
                after, sj, first = [], si + 1, True
                while sj < len(seq) and seq[sj][0] != 'rec':
                    if seq[sj][0] == 't':
                        if first:
                            first = False
                        else:
                            after.append(seq[sj][1])
                    sj += 1
                u = unit_word(''.join(after))
                if u and UNIT_OF[u] != rec_of(r):
                    F.append(f'P1 {e["id"]}: {text[:60]!r}: the number stands beside {u!r} but was counted of {rec_of(r)!r} (record {val})')
            if k == 'hero_number' and e['attrs'].get('data-rec'):
                r = rec_tsv.get(e['attrs']['data-rec'])
                u = unit_word(byk.get('hero_unit', [{}])[0].get('text', ''))
                if r and u and UNIT_OF[u] != rec_of(r):
                    F.append(f'P1 {e["id"]}: the lead number stands beside {u!r} but was counted of {rec_of(r)!r}')
            # A2 (round 2) on the story's sentences: took place, held, met need rows with role = held
            if k in ('hero_sub', 'bullet', 'who_line', 'deal_label', 'landmark_label', 'checked_line', 'limit_extra', 'bracket_window', 'read_line'):
                marked, recs_ = [], []
                for typ, val in seq:
                    if typ == 'rec':
                        marked.append(f'§{len(recs_)}§'); recs_.append(val)
                    else:
                        marked.append(val)
                mtext = ''.join(marked) if seq else e['text']
                for a0, b0 in held_clauses(mtext):
                    phrase = HELD_RE.search(mask_quotes(mtext)[a0:b0]).group(0)
                    if not inp.has_role:
                        if not inp.sample:
                            F.append(f'A2 {e["id"]}: {text[:60]!r} says {phrase!r}, but role is empty in the rows: a real build cannot prove it')
                        continue
                    ids = [int(x) for x in re.findall(r'§(\d+)§', mtext[a0:b0])]
                    if ids:
                        for x in ids:
                            r = rec_tsv.get(recs_[x])
                            ex = json.loads(r['how']) if r and r['how'].startswith('{') else {}
                            if not role_held_only(ex):
                                F.append(f'A2 {e["id"]}: {text[:60]!r} says {phrase!r}; its count {recs_[x]} is not counted over role held only')
                    elif not any(by_id[r].get('role') == 'held' for r in e['rows'] if r in by_id):
                        F.append(f'A2 {e["id"]}: {text[:60]!r} says {phrase!r}, but none of its rows has role held')
            # N1 names: only her, people the posted titles name, and names the person file allows
            for a_, b_, nm in find_names(e['text'], tools):
                F.append(f'N1 {e["id"]}: names {nm!r}: other people appear by role ("a USAID official") unless the person file lists the '
                         f'name in allowed_names (a word that is no person goes in not_names)')
            # W1-W3 word lists (quotations and the fixed limit sentences are exempt)
            if k not in ('quote', 'limit', 'limit_tests', 'doc_title', 'quote_doc', 'row_doc', 'quote_note', 'quote_key', 'deal_note'):
                for lst, cid, what in ((MOTIVE, 'W1', 'a motive'), (SHARE, 'W2', 'a share of the agency’s work'), (PUBLIC, 'W3', 'what the public believes')):
                    for pat in lst:
                        if re.search(pat, e['text'], re.I):
                            F.append(f'{cid} {e["id"]}: {text[:70]!r} says or implies {what} (/{pat}/)')
        # C1 every count printed equals route 2 recomputed here from record.tsv's expression
        for m in re.finditer(r'<(\w+)\b[^>]*\bdata-rec="([^"]+)"[^>]*>([^<]*)</\1>', raw):
            m_rec, m_txt = m.group(2), m.group(3)
            for rec in m_rec.split():
                r = rec_tsv.get(rec)
                if r is None:
                    F.append(f'C1 card {i}: {rec} is not in record.tsv'); continue
                if r['kind'] != 'count':
                    continue
                printed = html.unescape(m_txt).strip()
                nums = re.findall(r'\d[\d,]*', printed)
                if len(m_rec.split()) == 1 and nums:
                    v = int(nums[-1].replace(',', ''))
                    if r['how'].startswith('{'):
                        v2 = count_sql(rows, json.loads(r['how']))
                    else:
                        v2 = int(r['route2'])
                    if v != v2 or str(r['route1']) != str(r['route2']):
                        F.append(f'C1 card {i} {rec}: printed {printed!r}; recomputed {v2} (record: route 1 {r["route1"]}, route 2 {r["route2"]})')
        # T1 the timeline: legend for every shape used, landmarks 2-4 and on markers, every dated row drawn once
        if s['kind'] == 'timeline':
            shapes = {e['attrs'].get('data-shape') for e in els if e['id'].split('.')[1].startswith('marker')}
            leg = {e['attrs'].get('data-shape') for e in els if e['id'].split('.')[1].startswith('legend') and e['attrs'].get('data-shape')}
            if shapes - leg:
                F.append(f'T1 card {i}: shapes drawn without a legend entry: {sorted(shapes - leg)}')
            if not {'solid', 'hollow'} <= {e['attrs'].get('data-fill') for e in els if e['id'].split('.')[1].startswith('legend')}:
                F.append(f'T1 card {i}: the legend lacks the fill key (solid = done, hollow = planned, prepared or asked)')
            nl = len(byk.get('landmark_label', []))
            if not 2 <= nl <= 4:
                F.append(f'T1 card {i}: {nl} labelled landmarks (two to four)')
            # (round 2) no landmark label stands across the leader of a label in a row above it, none overlaps one in its row
            lab = []
            for e in byk.get('landmark_label', []) + [e for e in byk.get('landmark_tag', []) if 'data-span' in e['attrs']]:
                try:
                    a, b = map(float, e['attrs']['data-span'].split())
                    xl = e['attrs']['data-leader']
                    lab.append((e['id'], a, b, float(xl) if xl else None, int(e['attrs']['data-lvl'])))
                except (KeyError, ValueError):
                    F.append(f'T1 {e["id"]}: the landmark label carries no data-span, data-leader and data-lvl')
            if byk.get('landmark_tag') and any(x[3] is not None for x in lab if '.landmark_label' in x[0]):
                F.append(f'T1 card {i}: a lettered key and a label with its own leader on one timeline')
            for ida, a, b, xl, lv in lab:
                for idb, a2, b2, xl2, lv2 in lab:
                    if ida != idb and lv > lv2 and xl2 is not None and a - 4.5 < xl2 < b + 4.5:
                        F.append(f'T1 {ida}: the label stands across the leader of {idb} (x={xl2:.1f}) in a row above it')
                    if ida < idb and lv == lv2 and not (b + 5 <= a2 or b2 + 5 <= a):
                        F.append(f'T1 {ida}: the label overlaps {idb} in the same row')
            sp = s['_spec']
            want = set()
            for r in rows:
                if match(r, sp.get('where')) and r['_iso'] and r['_prec'] in ('day', 'month'):
                    want.add(group_key_of(sp, r))
            got_k = set(timeline_keys.get(i, {}))
            if want != got_k:
                F.append(f'T1 card {i}: markers {len(got_k)}, dated rows or episodes in the filter {len(want)}; missing {sorted(want - got_k)[:5]}, extra {sorted(got_k - want)[:5]}')
            if 'window' in sp and not byk.get('bracket_window'):
                F.append(f'T1 card {i}: the headline\'s window is not drawn')
            # T2 marker positions follow the dates on the card's own scale
            svg = re.search(r'<svg [^>]*data-lo="([\d.]+)" data-hi="([\d.]+)" data-x0="([\d.]+)" data-x1="([\d.]+)"', raw)
            if svg:
                lo, hi, x0, x1 = map(float, svg.groups())
                for key, e in timeline_keys.get(i, {}).items():
                    want_x = x0 + (date_value(e['attrs']['data-iso']) - lo) / (hi - lo) * (x1 - x0)
                    got_x = float(e['attrs'].get('data-x', -1))
                    dm = re.match(r'M([\d.]+),', e['attrs'].get('d', ''))
                    if abs(want_x - got_x) > 0.6:
                        F.append(f'T2 {e["id"]}: drawn at x={got_x}, its date {e["attrs"]["data-iso"]} sits at x={want_x:.1f}')
        if s['kind'] == 'sources':
            # S1 (round 2): exactly the limit sentences person.json lists (default all five)
            texts = {ws(e['text']) for e in els}
            for k, sent in LIMITS.items():
                if k in inp.limits and ws(sent) not in texts:
                    F.append(f'S1 card {i}: the sentence {sent!r} is missing from the sources card (person.json limits: {inp.limits})')
                if k not in inp.limits and ws(sent) in texts:
                    F.append(f'S1 card {i}: the sentence {sent!r} stands on the sources card, but person.json limits {inp.limits} do not list {k!r}')
            sources_docs = {e['attrs'].get('data-doc') for e in byk.get('doc_title', [])}
            sources_card = i
        else:
            for e in els:
                k_ = lim_texts.get(ws(e['text']))
                if k_ and k_ not in inp.limits:
                    F.append(f'S1 {e["id"]}: the limit sentence {LIMITS[k_]!r} stands on card {i}, but person.json limits {inp.limits} do not list {k_!r}')
        if s['kind'] == 'tests':
            if ws(TESTS_SENTENCE) not in {ws(e['text']) for e in els}:
                F.append(f'S1 card {i}: the sentence that the tests are the author\'s is missing')
    if not any(story[i - 1]['kind'] == 'sources' for i, *_ in cards):
        F.append('S1 the set has no sources card')
    elif story[-1]['kind'] != 'sources':
        F.append('S1 the sources card is not the last card')
    # S1 (round 2): documents "quoted" are the files of the rows the quote cards print; a hand list that disagrees fails
    src = [s_ for s_ in story if s_['kind'] == 'sources']
    if src and src[-1]['_spec'].get('documents') == 'quoted' and sources_docs is not None:
        if sources_docs != quoted_docs:
            F.append(f'S1 card {sources_card}: the sources card lists files {sorted(sources_docs - quoted_docs)[:4]} the quote cards do not quote, '
                     f'and leaves out {sorted(quoted_docs - sources_docs)[:4]}')
        hand = src[-1]['_spec'].get('documents_rows')
        if hand is not None:
            hand_docs = {by_id[r]['doc_id'] for r in hand if r in by_id}
            if hand_docs != quoted_docs or any(r not in by_id for r in hand):
                F.append(f'S1 card {sources_card}: the hand list documents_rows names files {sorted(hand_docs)}; the quote cards print '
                         f'{sorted(quoted_docs)} (the list is no longer needed: the files are computed)')
    # T3 (round 2): the sources card and the quote cards print the same string for the same file
    for doc, by in printed_titles.items():
        if 'quote_doc' in by and 'doc_title' in by and by['quote_doc'] != by['doc_title']:
            F.append(f'T3 {doc}: the quote cards print {sorted(by["quote_doc"])}, the sources card {sorted(by["doc_title"])}')
    # W4 (round 2): no count of a real build rests on the free-text field counterparts, which no auditor judged
    if not inp.sample:
        for rec, r in rec_tsv.items():
            if r['kind'] == 'count' and r['how'].startswith('{') and 'counterparts' in (json.loads(r['how']).get('where') or {}):
                F.append(f'W4 {rec}: a count of a real build rests on counterparts (a free-text field no auditor judged); use the '
                         f'dealings table (who, by episode)')
        for ci, s_ in enumerate(story, 1):
            if s_['kind'] == 'who' and s_['_spec'].get('by') != 'episode':
                F.append(f'W4 card {ci}: the who card in its counterparts mode is for SAMPLE sets only (spec by: episode)')
    # R1 the rows card lists every marker of the timeline card (when both are in the set)
    for ti, keys in timeline_keys.items():
        ts = story[ti - 1]['_spec']
        for ri, ks in rows_keys.items():
            rs = story[ri - 1]['_spec']
            if (ts.get('where') or {}) == (rs.get('where') or {}) and ts.get('group') == rs.get('group'):
                drawn = {tuple(sorted(e['rows'])) for e in keys.values()}
                lead_sets = set()
                for e in keys.values():
                    lead_sets.add(e['attrs'].get('data-lead'))
                listed_leads = {x for tup in ks for x in tup}
                if not lead_sets <= listed_leads:
                    F.append(f'R1 card {ri}: does not list every marker of card {ti} (missing {sorted(lead_sets - listed_leads)[:5]})')
    # Q2 every row on a card: its quotation stands on its page in text/ of the data repository
    on_cards = sorted({r for _, _, els, _ in cards for e in els for r in e['rows']})
    for rid in on_cards:
        r = by_id.get(rid)
        if not r:
            continue
        pages = inp.pages(r['doc_id'])
        # 2026-12-08 (supervisor): the same folding as the reading lanes' checker (scripts/check_person.py qnorm: NFKC, zero-width
        # characters dropped, curly marks and long dashes straightened), on both sides; v1 compared without it and refused 16 rows
        # whose page prints a curly apostrophe or a zero-width space (build_person_cards.v1-20261208.py.txt).
        if fold_marks(r['quote']) not in fold_marks(pages.get(r['page'], '')):
            hit = [n for n, t in pages.items() if fold_marks(r['quote']) in fold_marks(t)]
            F.append(f'Q2 row {rid}: its quotation is not on page {r["page"]} of {r["doc_id"]}' + (f' (it is on page {hit[0]})' if hit else ''))
    missing = set(el_tsv) - seen_ids
    if missing:
        F.append(f'E1 elements.tsv lists {len(missing)} elements no card carries: {sorted(missing)[:5]}')
    return F


# ----------------------------------------------------------------------------------------------------------- writing
def write_build(b, pages, bdir, png):
    os.makedirs(bdir, exist_ok=True)
    pref = b.prefix
    for f in os.listdir(bdir):       # a rebuild into the same folder replaces only this script's own files
        if re.fullmatch(re.escape(pref) + r'(card-\d+\.(html|png)|set-long\.png|elements\.tsv|record\.tsv)', f) or f in ('BUILD.md', 'BUILD.json'):
            os.remove(os.path.join(bdir, f))
    for i, pg in enumerate(pages, 1):
        open(os.path.join(bdir, f'{pref}card-{i}.html'), 'w', encoding='utf-8').write(pg)
    with open(os.path.join(bdir, f'{pref}elements.tsv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['element', 'card', 'kind', 'text', 'rows', 'source', 'record'])
        for c in b.cards:
            for e in c.els:
                w.writerow([e['element'], e['card'], e['element'].split('.', 1)[1].rstrip('0123456789'), ws(e['text']), e['rows'], e['source'], e['record']])
    with open(os.path.join(bdir, f'{pref}record.tsv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['record', 'card', 'kind', 'printed', 'value', 'route1', 'route2', 'equal', 'how', 'of'])
        seen = set()
        for r in b.records:
            if r['record'] in seen:
                continue
            seen.add(r['record'])
            w.writerow([r['record'], r['card'], r['kind'], r['printed'], r['value'], r['route1'], r['route2'], r['equal'], r['how'],
                        r.get('of', '')])
    meta = dict(build_id=b.id, sample=b.inp.sample, trial=b.trial, prefix=pref, inputs={k: rel(v) for k, v in b.inp.paths.items()},
                sha256={k: sha(v) for k, v in b.inp.paths.items()}, cards=len(pages), date_text=b.date_text, planted=bool(b.plant))
    json.dump(meta, open(os.path.join(bdir, 'BUILD.json'), 'w', encoding='utf-8'), indent=1, sort_keys=True)
    cap = ''
    if png:
        cap = capture(bdir, pref, len(pages))
    return cap


def capture(bdir, pref, n):
    jobs = [dict(html=os.path.join(bdir, f'{pref}card-{i}.html'), png=os.path.join(bdir, f'{pref}card-{i}.png'), width=430, height=None, scale=3)
            for i in range(1, n + 1)]
    jf = os.path.join(bdir, '.capture_jobs.json')
    json.dump(jobs, open(jf, 'w'))
    import tempfile
    try:
        tmp = tempfile.mkdtemp(prefix='pcc')       # short: Chrome's socket path must stay under ~100 characters
    except OSError:
        tmp = os.path.join(bdir, '.ct')
        os.makedirs(tmp, exist_ok=True)
    # Playwright's own browsers stay where they were installed for the user who runs this (HOME is set to the temporary folder below)
    env = dict(os.environ, TMPDIR=tmp, HOME=tmp,
               PLAYWRIGHT_BROWSERS_PATH=os.environ.get('PLAYWRIGHT_BROWSERS_PATH', os.path.expanduser('~/.cache/ms-playwright')))
    r = subprocess.run([sys.executable, '-I', '-B', os.path.join(HERE, 'capture_person_cards.py'), jf, BROWSER], capture_output=True, text=True,
                       env=env, timeout=900)
    os.remove(jf)
    subprocess.run(['rm', '-rf', tmp])
    if r.returncode != 0:
        return 'CAPTURE FAILED: ' + (r.stdout + r.stderr)[-600:]
    try:
        out = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return 'CAPTURE FAILED: no result line'
    # set-long.png: every card in one column
    try:
        from PIL import Image
        ims = [Image.open(o['png']).convert('RGB') for o in out]
        gap = 36
        W = max(im.width for im in ims)
        H = sum(im.height for im in ims) + gap * (len(ims) - 1)
        canvas = Image.new('RGB', (W, H), (232, 228, 218))
        y = 0
        for im in ims:
            canvas.paste(im, (0, y)); y += im.height + gap
        canvas.save(os.path.join(bdir, f'{pref}set-long.png'), optimize=True)
    except Exception as x:
        return f'captured {len(out)} cards; set-long.png failed: {x}'
    return f'captured {len(out)} cards with {out[0].get("browser", "?")} {out[0].get("browser_version", "")}: ' + ', '.join(f'{os.path.basename(o["png"])} {o["px_w"]}x{o["px_h"]}' for o in out)


def write_md(b, bdir, fails, cap, inp):
    pref = b.prefix
    L = [f'# Card set {b.id}' + (' (SAMPLE: never to be shown)' if inp.sample else ''), '',
         'Built by build/build_person_cards.py of the pack posted/power_cards/ (the project\'s card builder, repackaged); page texts, '
         'posted titles and rows.jsonl from the data repository given with --data.', '', '## Inputs']
    for k, v in inp.paths.items():
        L.append(f'- {k}: `{rel(v)}` sha256 {sha(v)}')
    L += ['', '## Cards']
    for i, s in enumerate(inp.story, 1):
        L.append(f'{i}. `{s["kind"]}` · {s["headline"]} · elements {len(b.cards[i - 1].els) if i <= len(b.cards) else 0}')
    L += ['', f'Elements {sum(len(c.els) for c in b.cards)}; records {len({r["record"] for r in b.records})}; rows {len(inp.rows)}.', '',
          '## Checks', 'Q1 quotation = row quote or a contiguous piece · Q2 quote on its page · D1 dates = date_printed · C1 counts by two routes · '
          'N1 names · W1 motive · W2 share · W3 public belief · W4 no count rests on counterparts (real builds) · S1 limit sentences as '
          'person.json lists them, files quoted as computed · H1 headlines = story · H2 headline numbers · P1 unit word beside a number = '
          'what it counted (passages = passage) · A1 quote labels and boxes by kind · A2 act verbs need done said/did rows; took place, held, '
          'met need role held · A3 kind and role visible · A4 the quote key names exactly the box styles drawn · T1 timeline markers, '
          'legend, landmarks (no label across a leader) · T2 marker positions · T3 posted titles whole or cut at the end · R1 rows card lists every marker · K1 at '
          'most ten cards, numbered · E1 every string resolves · SMP sample and trial marking · V0 inputs (passage fields = rule A)', '']
    if fails:
        L.append(f'CHECKS FAIL {len(fails)}:')
        L += [f'- {x}' for x in fails]
    else:
        L.append('CHECKS PASS')
    L += ['', '## PNG', cap or 'not captured (run with --png)', '']
    open(os.path.join(bdir, 'BUILD.md'), 'w', encoding='utf-8').write('\n'.join(L))


def new_folder(base):
    p, n = base, 2
    while os.path.exists(p):
        p, n = f'{base}-{n}', n + 1
    return p


def main():
    global BROWSER
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--build-id')
    ap.add_argument('--analysis', help='root of the analysis repository (default: the one this file stands in)')
    ap.add_argument('--data', help='root of the data repository (text/, documents.tsv, rows.jsonl)')
    ap.add_argument('--rows', default=os.path.join(PACK, 'data', 'rows_checked.jsonl'))
    ap.add_argument('--story', default=os.path.join(PACK, 'data', 'story.tsv'))
    ap.add_argument('--person', default=os.path.join(PACK, 'data', 'person.json'))
    ap.add_argument('--sample', action='store_true')
    ap.add_argument('--png', action='store_true')
    ap.add_argument('--browser', choices=('auto', 'chromium', 'chrome'), default='auto')
    ap.add_argument('--date', default='')
    ap.add_argument('--check')
    ap.add_argument('--plant')
    ap.add_argument('--out')
    a = ap.parse_args()
    set_roots(a.analysis, a.data)
    BROWSER = a.browser
    if a.check:
        meta = json.load(open(os.path.join(a.check, 'BUILD.json'), encoding='utf-8'))
        inp = Inputs(meta['inputs']['rows'], meta['inputs']['story'], meta['inputs']['person'], meta['sample'])
        fails = list(inp.errors) + run_checks(a.check, inp)
        for x in fails[:80]:
            print('FAIL', x)
        print(f'cards {meta["cards"]}; failures {len(fails)}')
        print('CHECKS PASS' if not fails else f'CHECKS FAIL {len(fails)}')
        return 0 if not fails else 1
    if not a.build_id or not re.fullmatch(r'[A-Za-z0-9._-]+', a.build_id):
        ap.error('--build-id (letters, digits, . _ -) is required')
    if a.sample and not a.build_id.startswith('SAMPLE'):
        ap.error('a sample build id starts with SAMPLE')
    if not a.sample and 'SAMPLE' in a.build_id:
        ap.error('only a --sample build may carry SAMPLE in its id')
    bdir = os.path.abspath(a.out) if a.out else new_folder(os.path.abspath('power_cards_build'))
    if os.path.exists(bdir):
        ap.error(f'--out {a.out}: the folder exists; give a new folder (nothing is written over)')
    if os.path.abspath(bdir).startswith(PACK.rstrip('/') + '/') or os.path.abspath(bdir) == PACK:
        ap.error('--out may not stand inside the pack (the published pictures are never written over)')
    inp = Inputs(a.rows, a.story, a.person, a.sample)
    plant = json.load(open(a.plant, encoding='utf-8')) if a.plant else None
    if plant and not a.out:
        ap.error('a planted (control) build needs --out')
    b = Build(inp, a.build_id, a.date, plant)
    pages = b.build()
    cap = write_build(b, pages, bdir, a.png)
    fails = list(b.errors) + run_checks(bdir, inp)
    fails = list(dict.fromkeys(fails))
    write_md(b, bdir, fails, cap, inp)
    for x in fails[:80]:
        print('FAIL', x)
    print(f'build {a.build_id}: cards {len(pages)}; elements {sum(len(c.els) for c in b.cards)}; records {len({r["record"] for r in b.records})}')
    if cap:
        print(cap)
    print('CHECKS PASS' if not fails else f'CHECKS FAIL {len(fails)}')
    print(f'out {bdir}')
    if plant:
        return 0       # a control build is meant to fail its checks; the lane maker reads which
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
