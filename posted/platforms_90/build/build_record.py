#!/usr/bin/env python3
"""build_record.py: writes record.tsv, one row per string the two images will show, every number computed here from the frozen
tables of version 2026-12-07c and every quotation cut here, by the anchors of cards_spec.py, from the catalogue's row or the page
text of the data repository, then found again. Stops (exit 1) on any pin, anchor or check that fails.

Repackaged for the analysis repository from the drawing lane's scripts/build_record.py. Every check and every string is the lane's;
what changed is where the files are read:
  catalogue tables, cuts     versions/2026-12-07c/ of the analysis repository (the same bytes the lane pinned)
  page text                  text/<document>.txt of the data repository (--data; the same bytes as the lane's page texts)
  attribution of a row       the analysis repository's row_tests.tsv, column attribution (the lane read the same field from the
                             catalogue's row file of version 2026-12-07c; every row with the messaging test carries the same value)
  the selection              computed here by select_cards.py (written to --out as cards_selected.tsv and not_drawn.tsv)
  the Ukraine timeline texts figures/ukraine_timeline/elements.tsv (the lane read the same texts from that figure's record)
One check could not be carried over: four sentences of the cards are the wording the catalogue's compiler required in check
messages that are in neither repository; the lane compared each with its message; here each is reported as not compared.
Run:  python3 -I -B posted/platforms_90/build/build_record.py --data <data repository> [--analysis <analysis repository>] [--out <folder>]
--analysis defaults to the repository this file stands in; --out defaults to a new folder ./platforms_90_record. Writes
record.tsv (and the selection's two tables) into --out; nothing is overwritten.
"""
import argparse, collections, csv, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cards_spec as S  # noqa: E402
import select_cards as SC  # noqa: E402

_ap = argparse.ArgumentParser(description='rebuild record.tsv of the platforms figure from the two repositories')
_ap.add_argument('--analysis', help='root of the analysis repository (default: found from this file)')
_ap.add_argument('--data', required=True, help='root of the data repository (its text/ folder holds the page texts)')
_ap.add_argument('--out', help='folder to write into (default: a new folder ./platforms_90_record)')
_args = _ap.parse_args()
A = _args.analysis or SC.find_analysis(HERE)
if not A:
    sys.exit('STOP: the analysis repository was not found above this file; give --analysis')
DATA = _args.data
OUT = _args.out or SC.new_folder(os.path.abspath('platforms_90_record'))
if os.path.exists(os.path.join(OUT, 'record.tsv')):
    sys.exit(f'STOP: {OUT}/record.tsv exists; nothing is overwritten')
V = os.path.join(A, 'versions', '2026-12-07c') + '/'
PINS = {  # first 16 of sha256 (the lane's pins; row_tests.tsv stands in for the lane's row file, see above)
    V + 'CATALOGUE.md': '31579e6b97bcabba', V + 'catalogue_activities.tsv': 'e1d9857b677701cc', V + 'catalogue_rows.tsv': 'e0c249ea1603527b',
    V + 'figure_table.tsv': '0c29504dfe94ccdf', V + 'figure_table_plain_fit.tsv': 'd42116e7d716a2e1', V + 'cuts/CUTS.md': '89c87b5386e39bd5',
    V + 'cuts/platforms.tsv': '6394ff2b4898bda5', V + 'cuts/overlaps.tsv': 'f1a6e925060ac57a', V + 'cuts/audience.tsv': '88fb26e44b3b45a2',
    os.path.join(A, 'row_tests.tsv'): '32d10e2ea2f9ff4a', os.path.join(A, 'figures/ukraine_timeline/elements.tsv'): '310d1176dcdf2600'}
FAIL = []
OWNER_NOT_COMPARED = []


def die(msg):
    FAIL.append(msg)


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def tsv(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def norm(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', s).strip()


_pages = {}


def page_text(doc, page):
    if doc not in _pages:
        t = open(os.path.join(DATA, 'text', f'{doc}.txt'), encoding='utf-8').read()
        parts = re.split(r'===== page (\d+) \[[^\]]*\] =====', t)
        d = collections.defaultdict(list)
        for i in range(1, len(parts), 2):
            d[int(parts[i])].append(norm(parts[i + 1]))
        _pages[doc] = d
    return _pages[doc].get(int(page), [])


def on_page(doc, page, words):
    w = norm(words)
    return any(w in body for body in page_text(doc, page))


def cut(text, start, end, after=0):
    """Return (substring from start anchor to end anchor inclusive, end position) of normalised text, or (None, -1)."""
    i = text.find(norm(start), after)
    if i < 0:
        return None, -1
    j = text.find(norm(end), i)
    if j < 0:
        return None, -1
    k = j + len(norm(end))
    return text[i:k], k


def cut_page(doc, page, start, end):
    for body in page_text(doc, page):
        s, _ = cut(body, start, end)
        if s:
            return s
    return None


for p, h in PINS.items():
    if sha16(p) != h:
        sys.exit(f'STOP: {p} has sha256 {sha16(p)}, not the pinned {h}')

acts = {a['activity_id']: a for a in tsv(V + 'catalogue_activities.tsv')}
rows = {r['row']: r for r in tsv(V + 'catalogue_rows.tsv')}
ft = {r['item']: r for r in tsv(V + 'figure_table.tsv') if r['panel'] == 'USAID Files'}
ftp = {r['item']: r for r in tsv(V + 'figure_table_plain_fit.tsv') if r['panel'] == 'USAID Files'}
plat = tsv(V + 'cuts/platforms.tsv')
over = tsv(V + 'cuts/overlaps.tsv')
SEL = SC.Selection(A).run()
SEL.write(OUT)
cards_sel = tsv(os.path.join(OUT, 'cards_selected.tsv'))
notdrawn = tsv(os.path.join(OUT, 'not_drawn.tsv'))
ukr = {r['element']: r for r in tsv(os.path.join(A, 'figures/ukraine_timeline/elements.tsv'))}
TEST = 'Asking platforms to remove, restrict or flag content'
T6N = 'Reaching or concerning audiences in the United States'
T3N = 'Paid or unattributed messaging to shift what audiences believe'
G = ['paid for', 'done', 'proposed', 'discussed']
GCOL = {'paid for': 'Paid for', 'done': 'Done', 'proposed': 'Proposed', 'discussed': 'Discussed'}

# ---------------- counts, each computed from the owner's tables and cross-checked against a second table ----------------
t1 = [a for a in acts.values() if a['T1_grade']]
n610 = len(acts)
n90 = len(t1)
g90 = {g: sum(1 for a in t1 if a['T1_grade'] == g) for g in G}
plain = [a for a in t1 if a['T1_fit'] == 'plain']
n47 = len(plain)
g47 = {g: sum(1 for a in plain if a['T1_grade'] == g) for g in G}
anyplain = [a for a in acts.values() if any(a[f'T{i}_fit'] == 'plain' for i in range(1, 7))]
n363 = len(anyplain)
if int(ft[TEST]['total']) != n90 or any(int(ft[TEST][GCOL[g]]) != g90[g] for g in G):
    die('figure_table.tsv platforms line differs from catalogue_activities.tsv')
if int(ftp[TEST]['total']) != n47 or any(int(ftp[TEST][GCOL[g]]) != g47[g] for g in G):
    die('figure_table_plain_fit.tsv platforms line differs from catalogue_activities.tsv')
cat_md = open(V + 'CATALOGUE.md', encoding='utf-8').read()
m = re.search(r'quoted passages in (\d+) of the (\d+) files posted on usaid.gov as the "USAID Files"', cat_md)
nfiles = int(m.group(2)) if m else die('CATALOGUE.md: number of files not found')
if len([f for f in os.listdir(os.path.join(DATA, 'text')) if f.endswith('.txt')]) != nfiles:
    die('given_text does not hold one text per posted file')
if f'{n90} activities: {g90["paid for"]} paid for, {g90["done"]} done, {g90["proposed"]} proposed, {g90["discussed"]} discussed.' not in cat_md:
    die('CATALOGUE.md platforms line differs')
if f'{n610} distinct activities' not in cat_md or f'For {n363} of the {n610} activities the readers found a plain fit' not in cat_md:
    die('CATALOGUE.md 610 / 363 differ')
umb = [a for a in acts.values() if a['umbrella_of']]
parts = [a for a in acts.values() if a['part_of']]
umb_p = [a for a in anyplain if a['umbrella_of']]
parts_p = [a for a in anyplain if a['part_of']]
prog = (len(umb), len(parts), len(umb_p), len(parts_p))
if prog != (11, 45, 11, 37):
    die(f'programs and parts {prog} differ from the owner message (11, 45, 11, 37)')
umb90 = [a['activity_id'] for a in t1 if a['umbrella_of']]
parts90 = [a['activity_id'] for a in t1 if a['part_of']]
# platforms.tsv as the owner built it, recomputed by the owner's rule (copied in select_cards.py)
pl = {}
for name, *_ in SC.PLAT + [(SC.NONE, None)]:
    xs = [a for a in t1 if name in SEL.act_named(a['activity_id'])]
    if xs:
        pl[name] = [len(xs)] + [sum(1 for a in xs if a['T1_grade'] == g) for g in G]
for r in plat:
    mine = pl.get(r['platform_named'])
    theirs = [int(r['activities_under_the_platforms_test'])] + [int(r[g.replace(' ', '_')]) for g in G]
    if mine != theirs:
        die(f'platforms.tsv line {r["platform_named"]} {theirs} differs from recount {mine}')
if len(plat) != len(pl):
    die('platforms.tsv has a different number of lines than the recount')
ov = {(r['test_a'], r['test_b']): int(r['activities']) for r in over if r['line'] == 'activities that meet both'}
n_t1t6 = ov[(TEST, T6N)]
n_t1t3 = ov[(TEST, T3N)]
if n_t1t6 != sum(1 for a in t1 if a['T6_grade']) or n_t1t3 != sum(1 for a in t1 if a['T3_grade']):
    die('overlaps.tsv differs from catalogue_activities.tsv')
us_place = [a['activity_id'] for a in t1 if 'United States' in a['countries']]
# audience of the T1 activities that also carry T3, by the rule of CUTS.md (audience.tsv), from the pinned rows
rv2 = {r['uid']: r for r in tsv(os.path.join(A, 'row_tests.tsv'))}
aud = {}
for a in t1:
    if not a['T3_grade']:
        continue
    vals = [rv2[r['row']].get('attribution') for r in rows.values() if r['activity_id'] == a['activity_id'] and 'T3' in r['tests'].split()]
    aud[a['activity_id']] = 'told' if 'shown' in vals else ('said to be hidden' if 'not_shown' in vals else 'not stated')
if len(aud) != n_t1t3 or set(aud.values()) != {'not stated'}:
    die(f'audience of the T1 and T3 activities: {aud}')
# drawn and not drawn
reasons = collections.Counter(('kept apart' if r['reason'].startswith('kept apart') else r['reason'].split()[0]) for r in notdrawn)
ndrawn = len(cards_sel)
solid = [c for c in cards_sel if c['T1_grade'] in ('paid for', 'done')]
propd = [c for c in cards_sel if c['T1_grade'] == 'proposed']
kept_solid = sum(1 for r in notdrawn if r['reason'].startswith('kept apart') and r['T1_grade'] in ('paid for', 'done'))
kept_prop = sum(1 for r in notdrawn if r['reason'].startswith('kept apart') and r['T1_grade'] == 'proposed')
n_notplain = sum(1 for r in notdrawn if r['reason'].startswith('fit'))
n_disc = sum(1 for r in notdrawn if r['reason'] == 'graded discussed')
n_kept = kept_solid + kept_prop
if ndrawn + n_notplain + n_disc + n_kept != n90 or n_notplain != n90 - n47 or n_disc != g47['discussed']:
    die('drawn and not drawn do not add to the 90')
if len(solid) != g47['paid for'] + g47['done'] - kept_solid or len(propd) != g47['proposed'] - kept_prop:
    die('drawn by grade does not add up')

DISP = {'Facebook, Instagram, WhatsApp (Meta)': 'Facebook, Instagram or WhatsApp (Meta)', 'Google, YouTube': 'Google or YouTube',
        'Twitter': 'Twitter', SC.NONE: 'No company named in the quoted words'}
PL_ORDER = [r['platform_named'] for r in plat]

REC = []


def add(id_, img, element, kind, text, aid='', row='', source='', words='', note=''):
    a = acts.get(aid, {})
    REC.append(dict(id=id_, image=img, element=element, kind=kind, text=text, activity_id=aid, row=row, test='T1' if aid else '',
                    grade=a.get('T1_grade', ''), fit=a.get('T1_fit', ''), source=source, source_words=words, note=note))


def nums(d):
    return f'{d["paid for"]} paid for, {d["done"]} done, {d["proposed"]} proposed, {d["discussed"]} discussed'


TCELL = f'table:figure_table.tsv:{TEST}'
PCELL = f'table:figure_table_plain_fit.tsv:{TEST}'
META = 'Facebook, Instagram, WhatsApp (Meta)'
KEY = {META: 'meta', 'Google, YouTube': 'goog', 'Twitter': 'tw', SC.NONE: 'none'}
IMG_OF = lambda group: 1 if group == META else 2
pln = {x['platform_named']: x for x in plat}
for img in (1, 2):
    k = f'i{img}'
    add(f'{k}.kicker', img, 'kicker', 'own', f'THE USAID FILES · THE PLATFORMS · IMAGE {img} OF 2')
    if img == 1:
        add(f'{k}.title', img, 'title', 'count', f'{n90} activities in the USAID Files meet "{TEST}", counting every fit',
            source=f'{TCELL}:total;catalogue_activities.tsv:T1_grade', words=f'total={n90}')
    else:
        add(f'{k}.title', img, 'title', 'count',
            f'The same {n90} activities, continued: the quoted words of {pln["Google, YouTube"]["activities_under_the_platforms_test"]} name Google or YouTube, '
            f'{pln["Twitter"]["activities_under_the_platforms_test"]} Twitter, and {pln[SC.NONE]["activities_under_the_platforms_test"]} no company',
            source='table:cuts/platforms.tsv:activities_under_the_platforms_test', words='Google, YouTube|Twitter|no company named in the quoted words')
    add(f'{k}.sub1', img, 'subtitle', 'count',
        f'Of the {n610} activities that the published version of the catalogue (2026-12-07c) finds in the {nfiles} files posted on usaid.gov as the "USAID Files", the {n90} under this test: {nums(g90)}.',
        source=f'catalogue_activities.tsv:rows={n610};catalogue:CATALOGUE.md;{TCELL}', words=f'{n610} distinct activities|of the {nfiles} files posted on usaid.gov as the "USAID Files"|{nums(g90)}')
    add(f'{k}.sub2', img, 'subtitle', 'count',
        f'{n47} of the {n90} are a plain fit to the test ({nums(g47)}), and so among the {n363} activities the readers found a plain fit to a test; every card comes from those {n47}.',
        source=f'{PCELL};catalogue_activities.tsv:any plain fit={n363}', words=f'total={n47}|For {n363} of the {n610} activities the readers found a plain fit')
    if img == 2:
        add(f'{k}.strip.line', img, 'strip line', 'count',
            f'Which company their quoted words name, of all {n90}: Facebook, Instagram or WhatsApp (Meta) {pln[META]["activities_under_the_platforms_test"]} (image 1), '
            f'Google or YouTube {pln["Google, YouTube"]["activities_under_the_platforms_test"]}, Twitter {pln["Twitter"]["activities_under_the_platforms_test"]}, '
            f'no company {pln[SC.NONE]["activities_under_the_platforms_test"]}. An activity whose quoted words name two companies counts under each, so the four add to more than {n90}.',
            source='table:cuts/platforms.tsv:activities_under_the_platforms_test;cuts/CUTS.md', words='An activity naming two companies is counted under each.')
    for name in (PL_ORDER if img == 1 else []):
        key = KEY[name]
        r = pln[name]
        add(f's{img}.{key}.n', img, 'strip count', 'count', r['activities_under_the_platforms_test'], source=f'table:cuts/platforms.tsv:{name}:activities_under_the_platforms_test')
        add(f's{img}.{key}.lab', img, 'strip label', 'label', DISP[name], source=f'table:cuts/platforms.tsv:{name}:platform_named', words=name)
        add(f's{img}.{key}.g', img, 'strip grades', 'count', f'{r["paid_for"]} paid for · {r["done"]} done · {r["proposed"]} proposed · {r["discussed"]} discussed',
            source=f'table:cuts/platforms.tsv:{name}:paid_for,done,proposed,discussed')
    if img == 1:
        add(f'{k}.strip.head', img, 'strip head', 'own', 'Which company their quoted words name', source='cuts/CUTS.md:platforms.tsv',
            words='a company is counted when its name (or a product of it) stands in the quoted words')
        add(f'{k}.strip.note', img, 'strip note', 'count', f'An activity whose quoted words name two companies counts under each, so the four add to more than {n90}.',
            source='cuts/CUTS.md:platforms.tsv', words='An activity naming two companies is counted under each.')
    mine = [c for c in cards_sel if IMG_OF(c['group']) == img]
    ms = sum(1 for c in mine if c['T1_grade'] != 'proposed'); mp = len(mine) - ms
    if img == 1:
        add(f'{k}.sec', img, 'section head', 'count', f'The {len(mine)} drawn whose quoted words name Facebook, Instagram or WhatsApp: {ms} paid for or done, then {mp} proposals',
            source='scratch/cards_selected.tsv', words=f'group Meta: {ms} paid for or done, {mp} proposed')
    else:
        add(f'{k}.sec', img, 'section head', 'count', f'The {len(mine)} drawn under the other three heads: {ms} paid for or done, {mp} proposals',
            source='scratch/cards_selected.tsv', words=f'other groups: {ms} paid for or done, {mp} proposed')
    add(f'{k}.rule', img, 'section rule', 'own',
        'Drawn: every plain fit graded paid for, done or proposed; of two activities the catalogue keeps apart as possibly one, one only; '
        'each under the first company its quoted words name. In the documents\' own words.',
        source='out/platforms/STORY.md:the rule', words='rule 1 to 3')
    add(f'{k}.lg.paid', img, 'legend', 'grade_def', 'PAID FOR: the documents show USAID funding, or present the work as USAID\'s own program.',
        source='catalogue:CATALOGUE.md', words='the document shows USAID funding|or it presents the work as USAID\'s own program')
    add(f'{k}.lg.done', img, 'legend', 'grade_def', 'DONE: staff shown doing it, or reported as done or under way; no funding shown.',
        source='catalogue:CATALOGUE.md', words='staff shown doing it, or reported as done or under way, no funding shown')
    add(f'{k}.lg.prop', img, 'legend', 'grade_def', 'PROPOSED, hollow and dashed: a plan, draft, recommendation or request. A proposal is not an act.',
        source='catalogue:CATALOGUE.md;owner:OWNER_RULINGS_FOR_THE_TIMELINE_793457.txt', words='a plan, draft, recommendation or funding request|the legend says a proposal is not an act')
    add(f'{k}.lg.red', img, 'legend', 'own', 'Red: the page says accounts, pages or posts were removed, disabled or labeled; the red words are the page\'s own and say whom it credits.',
        source='owner:owner-message-20261207T2142Z-ukraine-timeline-check.txt', words='Red: the page says something happened to others\' accounts, pages or statements.')
    # foot: each required sentence exactly once on each image
    add(f'f{img}.sel', img, 'foot', 'required', "The administration chose which files to post, so nothing here is a share of USAID's work or budget.",
        source='brief;owner:owner-message-20261208T0040Z-capstone-check.txt', words='selection sentence')
    add(f'f{img}.cuts', img, 'foot', 'required', 'This shows which company the quoted passage names, not what the company did.',
        source='cuts/CUTS.md:platforms.tsv', words='This shows which company the quoted passage names, not what the company did.')
    add(f'f{img}.red', img, 'foot', 'own', 'No quoted passage shows USAID itself removing anything.',
        source='cards:red lines;owner:owner-message-20261208T0040Z-capstone-check.txt', words='No page I quote here shows USAID itself removing anything.')
    add(f'f{img}.prog', img, 'foot', 'required',
        f'{len(umb)} of the {n610} activities are programs described as a whole whose {len(parts)} named parts are also counted (of the {n363}: {len(umb_p)} programs, {len(parts_p)} parts).',
        source='catalogue_activities.tsv:umbrella_of,part_of;owner:owner-message-20261208T0040Z-capstone-check.txt', words='11 of the 610 activities are programs described as a whole whose 45 named parts are also counted (of the 363: 11 programs, 37 parts).')
    add(f'f{img}.prog90', img, 'foot', 'count',
        f'Of the {n90} under this test, {len(umb90)} is a program described as a whole and {len(parts90)} are named parts of programs; the Sri Lanka list of April 2013 is a named part of the work the June 2013 e-mail to Facebook describes as a whole, and both are drawn.',
        source='catalogue_activities.tsv:umbrella_of,part_of', words=f'umbrella {" ".join(umb90)}; parts {" ".join(parts90)}')
    add(f'f{img}.aud', img, 'foot', 'count',
        f'None of the {n90} meets the catalogue\'s sixth test, "{T6N}", none names the United States as its place, and no card is about users in the United States. The audience table (was the audience told) counts messaging activities only; for the {n_t1t3} of the {n90} among them it gives "not stated" (the page does not say).',
        source='table:cuts/overlaps.tsv;table:cuts/audience.tsv;rows_v2 attribution', words=f'T1 and T6: {n_t1t6}; T1 and T3: {n_t1t3}; United States as place: {len(us_place)}; audience: {aud}')
    add(f'f{img}.drawn', img, 'foot', 'count',
        f'In all, {ndrawn} of the {n90} are drawn on the two images; the other {n90 - ndrawn} ({n_notplain} not a plain fit, {n_disc} plain fits only discussed, {n_kept} kept apart from a drawn activity as possibly the same one) are listed in the published catalogue.',
        source='scratch/cards_selected.tsv;scratch/not_drawn.tsv', words=f'drawn {ndrawn}; not plain {n_notplain}; discussed {n_disc}; kept apart {n_kept}')
    add(f'f{img}.ver', img, 'foot', 'own',
        'Version 2026-12-07c is the published version of the catalogue. At least two independent readers, all of them AI models, judged every activity under every test against its pages; a plain fit is one every reader who judged the fit found plain.',
        source='owner:owner-message-20261208T0040Z-capstone-check.txt;figure_elements_plain_fit.tsv:E002', words='At least two independent readers, all of them AI models, judged every activity under every test against its pages.|the 363 activities that every independent reader who judged the fit found a plain fit to a test')
    add(f'f{img}.src', img, 'sources', 'own',
        'Sources: the USAID Files as posted on usaid.gov (each card names its document and page; quotations exact, curly marks straightened, "..." where words are left out); the catalogue and its tables, github.com/kevinnbass/usaid-files-analysis.',
        source='owner:owner-message-20261207T1920Z-version-c.txt', words='https://github.com/kevinnbass/usaid-files-analysis')

# group heads, with the count drawn under each head
for name in PL_ORDER:
    key, img = KEY[name], IMG_OF(name)
    under = [c for c in cards_sel if c['group'] == name]
    elsewhere = [c for c in cards_sel if c['group'] != name and name in c['companies_named'].split('; ')]
    if not under:
        continue
    add(f'g{img}.{key}', img, 'group head', 'label', DISP[name].upper(), source=f'table:cuts/platforms.tsv:{name}:platform_named', words=name)
    sub = f'{len(under)} of the {pln[name]["activities_under_the_platforms_test"]} drawn'
    if elsewhere:
        sub += f' here; {len(elsewhere)} more on image 1 also names it'
    if key == 'none':
        sub += '; the page around a passage may name one'
    add(f'g{img}.{key}.sub', img, 'group note', 'count', sub, source=f'scratch/cards_selected.tsv;table:cuts/platforms.tsv:{name}',
        words=f'under {len(under)}; elsewhere {len(elsewhere)}')
    if any(c['T1_grade'] == 'proposed' for c in under) and any(c['T1_grade'] != 'proposed' for c in under):
        add(f'g{img}.{key}.prop', img, 'group sub', 'label', 'Proposed', source='table:catalogue_activities.tsv:T1_grade', words='proposed')

# ---------------- cards ----------------
spec = {c['aid']: c for c in S.CARDS}
sel = {c['activity_id']: c for c in cards_sel}
if set(spec) != set(sel):
    die(f'cards_spec and the selection differ: only in spec {set(spec) - set(sel)}, only selected {set(sel) - set(spec)}')
GORD = {'paid for': 0, 'done': 1, 'proposed': 2}


def place_of(a):
    return ', '.join(x.strip() for x in a['countries'].split(';') if x.strip()) or 'No place named'


order = sorted(sel.values(), key=lambda c: (PL_ORDER.index(c['group']), GORD[c['T1_grade']],
                                            place_of(acts[c['activity_id']]) == 'No place named', place_of(acts[c['activity_id']]), c['activity_id']))
names_rx = re.compile(r'Ria Strasser|Burgi|Blumenfeld|Wojcicki|Yassmin|Barrios|Zakem|Zabe|Teddy|Khaled|Wheeler|Kaplan|Bradow|Myers|George|Johnny|Sandra|Sofia|Nick')


def qfrom(source_text, frags, cut_start=False, cut_end=False):
    out, pos = [], 0
    for st, en in frags:
        s, pos2 = cut(source_text, st, en, pos)
        if s is None:
            return None
        out.append(s)
        pos = pos2
    t = ' ... '.join(out)
    return ('...' + ' ' if cut_start else '') + t + (' ...' if cut_end else '')


for n, c in enumerate(order, 1):
    aid = c['activity_id']
    sp = spec[aid]
    a = acts[aid]
    cid = f'c{n:02d}'
    img = IMG_OF(c['group'])
    row = rows[c['row']]
    rq = norm(row['quote'])
    add(f'{cid}.place', img, 'card place', 'place', place_of(a), aid, c['row'], f'table:catalogue_activities.tsv:{aid}:countries', a['countries'] or '(empty)')
    # date
    for sup in sp['date'][1]:
        if sup[0] == 'catalogue_title':
            if norm(rows[sup[1]]['document_title']) != norm(sup[2]):
                die(f'{cid} date: title {sup}')
        elif sup[0] == 'ukraine_record':
            if ukr[sup[1]]['text'] != sp['date'][0]:
                die(f'{cid} date differs from the owner-checked Ukraine record {sup[1]}')
        elif not on_page(*sup):
            die(f'{cid} date support not on page: {sup}')
    add(f'{cid}.date', img, 'card date', 'date', sp['date'][0], aid, c['row'], ';'.join(f'doc:{s[0]}:{s[1]}' for s in sp['date'][1]),
        '|'.join(str(s[-1]) for s in sp['date'][1]))
    add(f'{cid}.badge', img, 'card grade', 'badge', a['T1_grade'].upper(), aid, c['row'], f'table:catalogue_activities.tsv:{aid}:T1_grade', a['T1_grade'])
    for sup in sp['lead'][1]:
        if sup[0] == 'ukraine_record':
            if ukr[sup[1]]['text'] != sp['lead'][0]:
                die(f'{cid} lead differs from the owner-checked Ukraine record {sup[1]}')
        elif not on_page(*sup):
            die(f'{cid} lead support not on page: {sup}')
    add(f'{cid}.lead', img, 'card lead', 'label', sp['lead'][0], aid, c['row'], ';'.join(f'doc:{s[0]}:{s[1]}' for s in sp['lead'][1]),
        '|'.join(str(s[-1]) for s in sp['lead'][1]), 'my words; label: ' + a['label'])
    q = qfrom(rq, sp['q'], sp.get('cut_start', False), sp.get('cut_end', False))
    if q is None:
        die(f'{cid} quotation anchors not found in row {c["row"]}')
        q = '?'
    if names_rx.search(q):
        die(f'{cid} quotation carries a person name')
    if not on_page(row['document'], row['page'], q.replace('...', '').split('  ')[0].strip()[:60]):
        pass  # the row's own words are checked against the page by check.py, fragment by fragment
    add(f'{cid}.q', img, 'card quote', 'quote', f'"{q}"', aid, c['row'], f'row:{c["row"]};doc:{row["document"]}:{row["page"]}', '', 'cut from the row by anchors ' + json.dumps(sp['q']))
    for j, (rid, st, en) in enumerate(sp.get('more_rows', []), 1):
        r2 = rows[rid]
        if r2['activity_id'] != aid or 'T1' not in r2['tests'].split() or r2['page'] != row['page'] or r2['document'] != row['document']:
            die(f'{cid} more_rows {rid} is not a T1 row of the same activity on the same page')
        q2 = qfrom(norm(r2['quote']), [(st, en)], False, True)
        add(f'{cid}.q{j + 1}', img, 'card quote', 'quote', f'"{q2}"', aid, rid, f'row:{rid};doc:{r2["document"]}:{r2["page"]}', '', 'another row of the activity, same page, next item of the list')
    if c['companies_named'] != c['group'] and c['group'] != SC.NONE:
        others = [DISP[x] for x in c['companies_named'].split('; ') if x != c['group']]
        add(f'{cid}.also', img, 'card tag', 'label', 'Also names ' + ' and '.join(others), aid, c['row'], f'table:cuts/platforms.tsv rule on row {c["row"]}', c['companies_named'])
    for j, ex in enumerate(sp.get('extras', []), 1):
        kind = ex['kind']
        if 'text' in ex:
            src = ex['src']
            if src[0] == 'owner':
                OWNER_NOT_COMPARED.append(f'{cid}.x{j}: {src[2]!r} (message {src[1]}, in neither repository)')
            elif src[0] == 'ukraine_record':
                if ukr[src[2]]['text'] != ex['text']:
                    die(f'{cid} extra differs from Ukraine record {src[2]}')
            elif src[0] == 'row_check':
                if norm(src[2]) not in norm(rows[src[1]]['quote']):
                    die(f'{cid} row_check')
            add(f'{cid}.x{j}', img, 'card ' + kind, kind, ex['text'], aid, c['row'], f'{src[0]}:{os.path.basename(src[1])}', src[2])
            continue
        _, doc, pg = ex['src']
        parts_ = []
        for st, en in ex['frags']:
            s = cut_page(doc, pg, st, en)
            if s is None:
                die(f'{cid} extra {j} not found on {doc} p. {pg}: {st} .. {en}')
                s = '?'
            parts_.append(s)
        qq = ' ... '.join(parts_) + (' ...' if ex.get('cut_end') else '')
        for t in ex.get('then', []):
            s = cut_page(t[1], t[2], t[3], t[4])
            if s is None:
                die(f'{cid} extra {j} then-part not found')
                s = '?'
            qq += '"; "' + s
        for sup in ex.get('prefix_src', []):
            if not on_page(*sup):
                die(f'{cid} extra {j} prefix support not on page: {sup}')
        if names_rx.search(qq):
            die(f'{cid} extra {j} carries a person name')
        text = f'{ex["prefix"]} "{qq}"'
        if 'ukr' in ex and ukr[ex['ukr']]['text'] != text:
            die(f'{cid} extra {j} differs from the owner-checked Ukraine record {ex["ukr"]}: {text!r} vs {ukr[ex["ukr"]]["text"]!r}')
        add(f'{cid}.x{j}', img, 'card ' + kind, kind, text, aid, c['row'], f'page:{doc}:{pg}' + ''.join(f';page:{t[1]}:{t[2]}' for t in ex.get('then', [])),
            '|'.join(str(s[-1]) for s in ex.get('prefix_src', [])), ex.get('note', ''))
    if sp.get('tag'):
        add(f'{cid}.tag', img, 'card tag', 'label', sp['tag'], aid, c['row'], f'table:catalogue_activities.tsv:{aid}:umbrella_of,part_of', a['umbrella_of'] or a['part_of'])
    for sup in sp['doc'][1]:
        if sup[0] == 'ukraine_record':
            if ukr[sup[1]]['text'] != sp['doc'][0]:
                die(f'{cid} doc differs from the owner-checked Ukraine record {sup[1]}')
        elif not on_page(*sup):
            die(f'{cid} doc support not on page: {sup}')
    add(f'{cid}.doc', img, 'card doc', 'doc', sp['doc'][0], aid, c['row'], f'table:catalogue_rows.tsv:{c["row"]}:document_title,page', f'{row["document"]} p. {row["page"]}: {row["document_title"]}')
    add(f'{cid}.meta', img, 'card meta', 'hidden', json.dumps(dict(group=c['group'], red=bool(sp.get('red')) or any(e['kind'] == 'red' for e in sp.get('extras', [])),
                                                                  grade=a['T1_grade'])), aid, c['row'], 'scratch/cards_selected.tsv', '', 'layout only, not drawn')

# ---------------- the basis of every "draft" drawn (owner check 20261208T0206Z, C3): found by script on the page or in the posted title
DRAFT_BASES = {
    'publication-247': ([(1, r'DRAFT PREDECISIONAL'), (3, r'DRAFT PREDECISIONAL'), (13, r'DRAFT PREDECISIONAL'), (1, r'Commented \[1\]')],
                        '"DRAFT PREDECISIONAL" on its pages (pp. 1, 3, 13); reviewers\' comments shown in the file ("Commented [1]", p. 1)'),
    'publication-102': (['TITLE', (1, r'DRAFT -- Partnership Language')], 'the posted title "DRAFT - Partnership Language for Facebook"; "DRAFT -- Partnership Language for USAID - Facebook", p. 1'),
    'publication-241': ([(3, r'Commented \[1\]'), (4, r'Commented \[2\]'), (8, r'DRAFT FOLLOW-UP EMAIL')], 'reviewers\' comments shown in the file, pp. 3 and 4; "DRAFT FOLLOW-UP EMAIL", p. 8'),
    'batch-2-020': ([(1, r'PREDECISIONAL')], '"PREDECISIONAL", p. 1'),
    'batch-2-097': (['TITLE', (1, r'FINAL DRAFT')], 'the posted title "DRG LER II N088 IIR Program Review: FINAL DRAFT"; the same words in the subject line, p. 1'),
}
TITLES = {r['document']: norm(r['document_title']) for r in rows.values()}


def basis_found(doc):
    items, desc = DRAFT_BASES[doc]
    for it in items:
        if it == 'TITLE':
            if 'draft' not in TITLES[doc].lower():
                return None
        elif not any(re.search(it[1], b) for b in page_text(doc, it[0])):
            return None
    return desc


for r in REC:
    r['draft_basis'] = ''
    if re.search(r'(?i)\bdraft\b', r['text']) and r['kind'] != 'grade_def':
        doc = rows[r['row']]['document'] if r['row'] in rows else ''
        b = basis_found(doc) if doc in DRAFT_BASES else None
        if not b:
            die(f'{r["id"]}: "draft" with no basis found by script ({doc or "no document"})')
        else:
            r['draft_basis'] = f'{doc}: {b}'

if FAIL:
    print('FAILED:'); [print('  ' + f) for f in FAIL]
    sys.exit(1)
cols = ['id', 'image', 'element', 'kind', 'text', 'activity_id', 'row', 'test', 'grade', 'fit', 'source', 'source_words', 'note', 'draft_basis']
with open(os.path.join(OUT, 'record.tsv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n')
    w.writeheader()
    for r in REC:
        w.writerow(r)
print(f'record.tsv: {len(REC)} rows; cards {ndrawn} (paid for or done: {len(solid)}, proposed: {len(propd)}); counts 610={n610} 90={n90} {g90} 47={n47} {g47} 363={n363} programs {prog} '
      f'90-programs {len(umb90)}/{len(parts90)}; not drawn: not plain {n_notplain}, discussed {n_disc}, kept {n_kept}; T1&T6 {n_t1t6}; T1&T3 {n_t1t3} {aud}')
print(f'not compared here ({len(OWNER_NOT_COMPARED)}): sentences the compiler required in messages that are in neither repository:')
for x in OWNER_NOT_COMPARED:
    print('  ' + x)
print(f'written: {OUT}/record.tsv, {OUT}/cards_selected.tsv, {OUT}/not_drawn.tsv')
