"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation on its page of the saved paper again."""
import argparse
import csv
import hashlib
import re
import sys
from datetime import date
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', t.lower())


def quoted(t):
    return re.findall(r'"([^"]+)"', re.sub(r'\]\([^)]*\)', ']', t))


def check(args):
    S, P, Y, R = [draw_card.table(n) for n in ('the_sentences', 'the_same_test_in_six_papers', 'the_test_day_by_day', 'the_request')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    q = {r['key']: r['its words'] for r in S}
    need((len(S), len(P), len(Y), len(R)) == (43, 6, 4, 6), 'a row is missing')
    need([r['has the words No overall effect'] for r in P] == ['yes']+['no']*5, 'one paper of six has the words')
    need(sum(int(r['dollars asked for']) for r in R) == 10040000, 'the sum asked for')
    days = [(r['first day'], r['last day'], r['people']) for r in Y]
    need(days == [('2022-11-07', '2022-11-13', '2695'), ('2022-11-14', '2022-11-30', ''), ('2022-11-30', '2022-12-03', '1615'), ('2022-12-05', '2023-01-20', '13600000')], 'the days or the people')
    need((date.fromisoformat(days[3][0])-date.fromisoformat(days[2][1])).days == 2, 'two days between')
    need(42 <= (date.fromisoformat(days[3][1])-date.fromisoformat(days[3][0])).days <= 49, 'about six weeks')
    need('44percent' in flat(q['aware']) and '83percent' in flat(q['aware']) and 'sixweek' in flat(q['sixweeks']), 'the other survey or the six weeks')
    need(page.startswith('# USAID bought ads praising USAID. Its own test found "No overall effect"\n'), 'headline')
    body = page.split('](CARD.png)', 1)[1]
    need(all(f"| {r['step']} | {r['first day']} | {r['last day']} | "+(f"{int(r['people']):,} |" if r['people'] else '') in body for r in Y), 'a day on the page')
    need(all(f"| {r['what for']} | ${int(r['dollars asked for']):,} |" in body for r in R) and '| Together | $10,040,000 |' in body, 'a sum on the page')
    need(all(f"| {r['date']} | {r['has the words No overall effect']} | \"{r['what it says of the ads']}\" |" in body for r in P), 'one of the six on the page')
    need(all(q[k] in body for k in q if k not in ('nochange', 'online', 'pay', 'russia', 'asked', 'final', 'effective', 'measure')), 'a passage is wrong below the picture')
    need(all(q[k] in alt for k in ('question', 'none', 'group', 'young', 'reach', 'script', 'illusory', 'drum1')) and all(x in alt for x in ('2,695', '1,615', '13.6 million', '$50,000', '44 percent in 2021 to 83 percent in 2023', 'six weeks')), 'the description')
    known = flat(' '.join([*q.values(), *(' '.join(r.values()) for r in P), 'ads praising USAID', 'AS PREPARED', 'USAID Kenya, Sponsored', 'New Version']))
    for n, text in (('README.md', page), ('LIMITS.md', limits), ('ALT.txt', alt)):
        for x in quoted(text):
            need(flat(x) in known, n+' quotes what is in no table: '+x[:60])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = lambda n: (args.papers/n).read_text(encoding='utf-8')
        for r in S:
            need(flat(r['its words']) in flat(text(r['saved file']).split('\f')[int(r['page'])-1]), f"{r['saved file']}, page {r['page']}: {r['its words'][:60]}")
        for r in P:
            need(('nooveralleffect' in flat(text(r['saved file']))) == (r['has the words No overall effect'] == 'yes'), 'the words in '+r['paper'])
            need(flat(r['what it says of the ads']) in flat(text(r['saved file'])), r['paper'])
        need('nooveralleffect' not in flat(text('slides_other_version.txt')+text('briefer_power.txt')), 'the other slides or the briefing paper')
        need(not any(x in flat(text('final_report.txt')) for x in ('nooveralleffect', '3544')) , 'the final report gives the result of the test')
        four, eleven = [flat(text('slides.txt').split('\f')[n]) for n in (3, 10)]
        need(all(x in four for x in ('nov713', 'nov1430', 'nov30dec3', 'dec5jan20', '2695respondents', '1615', '50%ofbaselinerespondents')) and '136millionuniqueusersreached' in eleven, 'the days or the people on the slides')
        one = flat(text('request.txt').split('\f')[0])
        need(all(x in one for x in ('$3million', '$4million', '$15million', '$90000', '$1million', '$450000', '$10040000')), 'the sums of the request')
        print(len(S)+len(P), 'quotations found in their papers, the days and the sums again.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for n, im in draw_card.pictures():
        with Image.open(ROOT/n) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+n)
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
        sys.exit('count: FAIL — '+str(exc))
