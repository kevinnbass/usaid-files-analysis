"""Checks the quotations, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved document."""
import argparse
import csv
import hashlib
import re
import sys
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
    """one kind of quotation mark, one space, no line breaks; a word that the page breaks behind a slash is one word"""
    t = t.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'(?<=technology/) ', '', ' '.join(t.split()))


def common(args, page, limits, alt):
    words = draw_card.table('the_words')
    said = [flat(r['words']) for r in words]
    need(page.startswith('# '+draw_card.TITLE+'\n') and alt.startswith('Title: '+draw_card.TITLE.rstrip('.')+'.') and len(alt) <= 1000, 'title or description')
    body = flat(re.sub(r'(?m)^> ', '', page))
    for r in words:
        need(flat(r['words']) in body, 'not on the page: '+r['key'])
    for name, t in (('page', page), ('limits', limits), ('description', alt)):
        t = re.sub(r'!\[[^\]]*\]', '', t)
        for q in re.findall(r'"([^"\n]+)"', t):
            need(any(flat(q) in s for s in said) or q in ALLOWED, name+' quotes what is in no table: '+q[:70])
    for q in re.findall(r'(?m)^> (.+)$', page):
        rest = flat(q)
        for s in sorted(said, key=len, reverse=True):
            rest = rest.replace(s, '')
        need(not rest.strip() or any(flat(q) in s for s in said), 'a passage is in no table: '+rest[:70])
    for r in draw_card.table('../sources'):
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {n: flat((args.papers/n).read_text(encoding='utf-8')) for n in {r['saved file'] for r in words}}
        for r in words:
            need(flat(r['words']) in text[r['saved file']], 'not in its document: '+r['key'])
        need(not any('pineapple' in t for t in text.values()), 'control')
        print(len(words), 'quotations found in their documents.')
        papers(args.papers, text)
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need(link.startswith('../') or (ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = line.split('  ', 1)
        need(digest(ROOT/n) == h, n)
    print('Card, previews and manifest match.')
    print('count: PASS')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        args = p.parse_args()
        page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
        own(page, limits, alt)
        common(args, page, limits, alt)
    except (ValueError, KeyError, OSError) as exc:
        sys.exit('count: FAIL: '+str(exc))


ALLOWED = {'Director of its office for working with the military', 'CMC Director'}


def own(page, limits, alt):
    row = {r['key']: r for r in draw_card.table('the_words')}
    for m in draw_card.MARK:
        need(m in row['the sentence']['words'], 'yellow words')
    need('blacked out' in page and 'blacked out' in limits and 'whose' not in alt, 'the list')


def papers(folder, text):
    t = text['usaid_email_20220511_page1.txt']
    need(t.count('* [REDACTED]') == 8, 'eight items')
    print('Eight items of the list, all blacked out.')


if __name__ == '__main__':
    main()
