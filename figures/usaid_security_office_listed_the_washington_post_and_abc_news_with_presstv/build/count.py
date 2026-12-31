"""Check the quotations, the tables, the links, the pictures and the manifest."""
import argparse
import csv
import hashlib
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent


def need(ok, what):
    if not ok:
        raise ValueError(what)


def rows(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def plain(s):
    s = re.sub(r'\]\([^)]*\)', ' ', s)
    for a, b in ('“"', '”"', "’'", '● ', '○ ', '[ ', '> '):
        s = s.replace(a, b)
    return ' '.join(s.split())


def on_page(args, file, page):
    t = subprocess.run(['pdftotext', '-f', page, '-l', page, args.papers/file, '-'], capture_output=True, text=True, check=True).stdout
    need('zebras on the moon' not in plain(t), 'control')
    return plain(t)


def check(args):
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# ') and limits.startswith('# What this page does not show\n') and len(alt) < 1000, 'page, limits or alt')
    words, sources = rows(ROOT/'tables/the_words.tsv'), rows(ROOT/'sources.tsv')
    for r in words:
        need(plain(r['words']) in plain(page+limits), 'not on the page: '+r['words'][:60])
    lists = ROOT/'tables/the_ten_outlets.tsv'
    outlets = rows(lists) if lists.is_file() else []
    if outlets:
        need([r['heading'] for r in outlets] == ['Foreign News Sites']*8+['National News Sites']*2, 'outlets')
        need(all(r['outlet'] in page for r in outlets), 'an outlet is missing on the page')
        need('That is ten outlets, eight foreign and two national.' in page, 'the count of the outlets')
    for r in sources:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['address'])
    if args.papers:
        for r in sources:
            if r['address'].startswith('https:'):
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
        for r in words:
            need(plain(r['words']) in on_page(args, r['file'], r['page']), f"not on page {r['page']}: "+r['words'][:60])
        for r in outlets:
            need(plain(r['outlet']) in on_page(args, words[0]['file'], r['page']), 'outlet not on its page: '+r['outlet'])
        print('Every quotation stands on its page of the PDF.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    import draw_card
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    listed = set()
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = line.split('  ', 1)
        listed.add(n)
        need(digest(ROOT/n) == h, n)
    there = {str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file()} - {'MANIFEST.sha256'}
    need(there == listed, 'manifest and folder differ: '+str(there ^ listed))
    print(len(words), 'quotations. Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit('count: FAIL: '+str(exc))
