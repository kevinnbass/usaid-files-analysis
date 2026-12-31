"""Check the quotations, the award, the page and all image pixels.  python3 -IB build/count.py --check [--papers FOLDER]"""
import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent
T = ROOT/'tables'
FILE = {'data sheet': 'disinformation-activity-data-sheet-b61218963f8b.pdf',
        'e-mail': 're-proposed-sudan-training-participants-2ba49dc5bedd.pdf',
        'draft answers': 'draft_answers_page12.txt'}
LEFT = {'13': '207', '73': '166'}      # where the right column of the two tables begins, in points


def need(ok, what):
    if not ok:
        raise ValueError(what)


def rows(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def plain(s):
    return ' '.join(s.replace('’', "'").replace('\n> ', ' ').split())


def bare(s):
    """letters and digits only: the PDFs break lines and words"""
    return re.sub(r'[^a-z0-9]', '', s.lower())


def pdf(p, page):
    return subprocess.run(['pdftotext', '-f', page, '-l', page, '-x', LEFT.get(page, '0'), '-y', '0', '-W', '2000', '-H', '3000', str(p), '-'],
                          capture_output=True, text=True, check=True).stdout


def check(args):
    words = rows(T/'the_words.tsv')
    award = {r['what']: r['value'] for r in rows(T/'the_award.tsv')}
    early = sum(float(r['committed']) for r in rows(T/'committed_by_may_24_2021.tsv'))
    need(len(words) == 13, 'words')
    page, limits = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')]
    said = plain(page)
    for r in words:
        need(plain(r['words']).rstrip('.') in said, 'not on the page: '+r['id'])
    need(f"${float(award['committed']):,.2f}" in page and f"${float(award['paid out']):,.2f}" in page, 'the award on the page')
    need(f"{float(award['committed'])/1e6:.1f}" == '24.6' and f'${early:,.0f}' in page, 'the sums')
    for k in ('award number', 'description on the spending site', 'recipient on the spending site', 'place of the work'):
        need(award[k] in page, k)
    import draw_card
    need(draw_card.SITE == (award['description on the spending site'], '$24.6 million') and award['award number'] in draw_card.FOOT[2], 'the award on the card')
    yellow = ' '.join(r['words'] for r in rows(ROOT/'build/crops/yellow.tsv'))
    sheet = bare(' '.join(r['words'] for r in words if r['country'] == 'Belarus'))
    for s in re.split(r'(?=helps the)|(?=offer an alternative reform)', yellow):
        need(bare(s) in sheet, 'yellow: '+s)
    if args.papers:
        for r in words:
            p = args.papers/FILE[r['document']]
            t = p.read_text(encoding='utf-8') if p.suffix == '.txt' else pdf(p, r['page'])
            need(bare(r['words']) in bare(t), 'not on its page: '+r['id'])
        a = json.loads((args.papers/'usaspending_award_72011319LA00001.json').read_text(encoding='utf-8'))
        got = [a['fain'], a['description'], a['recipient']['recipient_name'], a['place_of_performance']['country_name'],
               a['period_of_performance']['start_date'], a['period_of_performance']['end_date'], a['total_obligation'], a['total_account_outlay']]
        want = [award[k] for k in ('award number', 'description on the spending site', 'recipient on the spending site',
                                   'place of the work', 'first day', 'last day')]+[float(award['committed']), float(award['paid out'])]
        need(got == want, 'the award on the spending site')
        for r in rows(ROOT/'sources.tsv'):
            if not r['address'].startswith('tables/'):
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
        print('Every quotation stands on its page, and the award is as on the spending site.')
    for r in rows(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            need(digest(T/r['file']) == r['sha256'], r['file'])
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for ln in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = ln.split('  ', 1)
        need(digest(ROOT/n) == h, n)
    print(f'{len(words)} quotations; ${float(award["committed"]):,.0f} committed, ${early:,.0f} of it by May 24, 2021.')
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit('count: FAIL — '+str(exc))
