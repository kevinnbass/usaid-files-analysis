"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved paper and counts the two sums again out of the papers."""
import argparse
import csv
import hashlib
import html
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
from draw_card import MILL, OLD, money, table
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'Harris announced $1 billion in new investments. $697 million was already online.'
ENTRIES = {'2021-05-27': 12, '2021-12-13': 7, '2022-06-07': 10, '2023-02-06': 10, '2024-03-25': 9}
LIST, STATE = 'wh_20240325_5_2_billion.html', 'arch_state_20230901.html'
WL, WS = 'words on the White House list, March 25, 2024', 'words on the State Department’s page, September 22, 2023'
# dollars in the nine entries that aren't the promise itself: a larger program, what was built before, and the parts of the $42 million
ASIDE = {'Acceso': ['30 million'], 'Pantaleon': ['11M', '40M', '15M', '25M', '1.5M']}
NAME_ON_STATE = {'JA (Junior Achievement) Worldwide': 'JA Worldwide'}


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$]', '', html.unescape(t).lower())


def plain(t):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()


def dollars(t):
    return re.findall(r'\$([\d.,]*\d ?(?:million|billion|M)\b)', t)


def second_count(papers):
    """Out of the two papers alone, without the tables: every dollar in the nine entries, and whether it stands in the entry of the same name on the State Department's page."""
    s = (papers/LIST).read_text(encoding='utf-8')
    s = s[s.index('NEW COMMITMENTS'):s.index('IMPACT OF PREVIOUS')]
    mine = [plain(x) for x in re.findall(r'(?s)<li[^>]*>(.*?)</li>', s)]
    need(len(mine) == 9, 'nine entries in the paper')
    state = re.split(r'<p><(?:strong|b)>', (papers/STATE).read_text(encoding='utf-8'))
    blocks = {plain(re.split(r'</(?:strong|b)>', b)[0]): plain(b) for b in state[1:]}
    need(len(blocks) > 40 and 'Yazaki' in blocks, 'the entries of the State Department')
    old, rest, names = 0, 0, []
    for r, e in zip(table('the_nine_names'), mine):
        n = r['name on the list']
        need(e.startswith(n), 'name in the paper: '+n)
        b = blocks.get(NAME_ON_STATE.get(n, n), '')
        got = dollars(e)
        for a in ASIDE.get(n, []):
            got.remove(a)
        for g in got:
            v = float(g.split(' ')[0])
            if g in dollars(b):
                old += v
            else:
                rest += v
        if (got and all(g in dollars(b) for g in got)) or (not got and flat('train 250,000 youth') in flat(e) and flat('train 250,000 youth') in flat(b)):
            names.append(n)
    return round(old, 1), round(rest, 1), names


def check(args):
    N, X, B, M, S, A = [table(n) for n in ('the_nine_names', 'the_promises_in_both_papers', 'the_bank_in_three_papers', 'metas_promise', 'names_on_harris_lists', 'who_says_that_harris_announced_it')]
    old, rest = draw_card.sums()
    need((old, rest, round(old+rest, 1)) == (697.2, 332.0, 1029.2) and round(100*old/(old+rest)) == 68, 'the sums')
    for r in N:
        n = r['name on the list']
        rows = [x for x in X if x['name'] == n]
        need(round(sum(money(x) for x in rows), 1) == money(r), 'sum of '+n)
        need((r[OLD] == 'yes') == all(not x[WS].startswith('not on') for x in rows), 'on the page or not: '+n)
        if r['days before the list']:
            need((date(2024, 3, 25)-date.fromisoformat(r['earliest public day we found'])).days == int(r['days before the list']), 'days: '+n)
    for x in X:
        for w in (x[WL], x[WS]):
            need(x[MILL] == 'none' or w.startswith('not on') or f'${x[MILL]} million' in w, 'sum in the words: '+x['name'])
    need([int(r['days after the e-mail']) for r in M] == [(date.fromisoformat(r['day'])-date(2022, 6, 1)).days for r in M] == [0, 117, 478, 663], 'the days of Meta')
    for day, k in ENTRIES.items():
        need([int(r['number on the list']) for r in S if r['day of the list'] == day] == list(range(1, k+1)), 'entries on the list of '+day)
    need([r['name on the list'] for r in S if r['day of the list'] == '2024-03-25'] == [r['name on the list'] for r in N], 'the nine names')
    need(not {r['name on the list'] for r in S if r['day of the list'] == '2023-02-06'} & {r['name on the list'] for r in N}, 'none of the nine in February 2023')
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE) and len(alt) < 1000, 'headline or ALT')
    for s, t in (('**$697.2 million of the $1,029.2 million**', page), ('68 percent', page), ('185 days earlier', page), ('$332 million was not on the page', page), ('$1,029.2 million is our sum', limits), ('together $697.2 million', alt), ('together $332.0 million', alt), ('663 days', alt)):
        need(s in t, 'number in the text: '+s)
    for r in N:
        need(r[MILL] == 'none' or f"${r[MILL]} million" in alt, 'ALT: '+r['name on the list'])
    need(all(r['address'] in page for r in S+B+M+A if r['address'].startswith('http')) and all(r['the words'] in page for r in M), 'addresses and words on the page')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        listed = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in listed:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers and r['file'] != 'left out':
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {}

        def words(f):
            if f not in text:
                p = args.papers/f
                if f.endswith('.pdf'):
                    s = subprocess.run(['pdftotext', '-layout', str(p), '-'], check=True, capture_output=True, text=True).stdout
                else:
                    s = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', p.read_text(encoding='utf-8', errors='replace'))))
                text[f] = flat(s)
            return text[f]
        want = [(r['saved file'], r['the words']) for r in B+M]+[(r['saved file'], r['name on the list']) for r in S]
        want += [(LIST, x[WL]) for x in X]+[(STATE, x[WS]) for x in X if not x[WS].startswith('not on')]
        want += re.findall(r'<!-- (\S+) -->"([^"]+)"', page)
        want += [('re-summit-of-americas-9dd45b91529d.pdf', 'On Wed, Jun 1, 2022 at 10:07 AM'), ('re-summit-of-americas-9dd45b91529d.pdf', 'another 100,000 in Costa Rica, Dominican Republic, and Panama'),
                 ('pca_meta_2022.html', 'September 26, 2022'), ('infobae.html', '490 millones de dólares durante los próximos cinco años'),
                 ('ein_202403.html', 'Since becoming a member of the Partnership for Central America (PCA) in July 2023, Ficohsa’s small and medium loan portfolio in Honduras has increased by US$60M'),
                 ('ein_202403.html', 'TEGUCIGALPA, HONDURAS, March 26, 2024'), (STATE, 'will invest $9.4 million'), ('bloomberglinea_20221118.html', 'embajadora estadounidense en Honduras'),
                 (LIST, 'more than $5.2 billion since May 2021'), ('wh_20230206_4_2_billion.html', 'More than $4.2 Billion')]
        for f, w in want:
            need(flat(w) in words(f) and flat(w)+'zz' not in words(f), f+': '+w[:70])
        need('article:modified_time" content="2023-09-18' in (args.papers/STATE).read_text(encoding='utf-8'), 'the day the page was changed')
        for n in ('Acceso', 'Cuscatl', 'Corporación AG', 'Ficohsa', 'Junior Achievement', 'Meta ', 'Pearson', 'Pantaleon', 'Conecta'):
            raw = plain((args.papers/'wh_20230206_4_2_billion.html').read_text(encoding='utf-8'))
            need(n not in raw and 'Millicom' in raw, 'in February 2023: '+n)
        speech = words('wh_20240325_remarks_arevalo.html')
        need(not [n for n in ('Acceso', 'Cuscatl', 'Corporación AG', 'Ficohsa', 'Junior Achievement', 'Pearson', 'Pantaleon', 'Conecta', '250,000') if flat(n) in speech] and 'arévalo'.replace('é', '') in speech, 'a company in the speech')
        o2, r2, names = second_count(args.papers)
        need((o2, r2) == (old, rest) and names == [r['name on the list'] for r in N if r[OLD] == 'yes'], f'second count out of the papers: {o2}, {r2}, {names}')
        print(len(want), 'quotations and names found in their papers. Second count out of the papers:', o2, 'and', r2, 'million;', ', '.join(names))
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL: '+str(exc))
