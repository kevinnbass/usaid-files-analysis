"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation on its page of the saved paper."""
import argparse
import csv
import hashlib
import html
import re
import sys
from datetime import date
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'The USAID official who wrote "without any leaks!" now works for California.'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$]', '', html.unescape(t).replace('\ufb01', 'fi').lower())


def pages(p):
    """The pages of a saved paper as plain letters; the state biography is one web page."""
    t = p.read_text(encoding='utf-8', errors='replace')
    if p.suffix == '.html':
        t = re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(script|style).*?</\1>', ' ', t))
        return [t]
    return re.split(r'===== page \d+ [^\n]*\n', t)[1:] if t.startswith('=====') else t.split('\f')


def check(args):
    R, O, V = [draw_card.table(n) for n in ('day_by_day', 'two_options_for_the_paper', 'two_elections')]
    K = {r['key']: r for r in R}
    need(len(K) == len(R) == 26, '26 passages')
    days = [r['day'] for r in R if r['day']]
    need(days == sorted(days), 'the order of the days')
    for r in R:
        need(flat(r['words on the card']) in flat(r['the passage']), 'words on the card: '+r['key'])
        if r['day']:
            x = date.fromisoformat(r['day'])
            m = 'Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.'.split()[x.month-1]
            need(r['day in words'] == f'{m} {x.day}, {x.year}', 'day in words: '+r['key'])
    d = {k: date.fromisoformat(r['day']) for k, r in K.items() if r['day']}
    need((d['house']-d['memo']).days == 28, '28 days from the memo to the briefing')
    need(((e0 := date(2022, 11, 8))-d['august']).days == 88 and (e0-d['avoid']).days == 49 and (d['title']-e0).days == 23, 'days around the midterms')
    need(all(r['words on the card'] for r in R if r['on the card'] in ('yes', 'print')), 'a passage on the card without words')
    e = [date.fromisoformat(v['day']) for v in V]
    need([x.isoformat() for x in e] == ['2022-11-08', '2024-11-05'] and (e[0]-d['leaks']).days == 32 and e[1].month-6 == 5, 'the elections')
    need('$192,000' in K['pay']['the passage'] and [o['for whom'] for o in O] == ['inside the government only', 'for the public'], 'pay or options')
    page, limits = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')]
    need(page.startswith('# '+TITLE+'\n') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
    need(all(r['the passage'] in page and r['address'] in page for r in R), 'passages on the page')
    need(not re.search(r'\b(he|him|his|himself)\b', re.sub(r'"[^"]*"|“[^”]*”', '', page+limits), re.I), 'a pronoun that no paper gives, outside a quotation')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        listed = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in listed:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        n, seen = 0, {}
        look = [(r['saved file'], r['page of the paper'], r['the passage'], r['key']) for r in R]
        look += [('memo_20231215.txt', o['page'], o['the memo’s words'], 'option '+o['option']) for o in O]
        look += [('memo_20231215.txt', '1', 'December 15, 2023', 'day of the memo'), ('memo_20231215.txt', '1', 'AtA/PLR', 'the memo comes from the planning bureau'),
                 ('memo_20231215.txt', '4', 'June 2024 Publication', 'planned month'), ('memo_20231215.txt', '2', 'USAID position papers are typically intended to be public', 'the other side'),
                 ('talking_points_undated.txt', '4', 'If made public, we will be able to showcase what we stand for', 'the other side, talking points'),
                 ('appointments_202502.txt', '1', 'She was Founder and Chief Executive Officer of Zakem Global Strategies', 'the pronoun she, in the governor’s release'),
                 ('chat_midterms_20220920.txt', '4', 'September 20, 2022 at 10:09:32 PM', 'message with the plan for October'), ('chat_midterms_20220920.txt', '5', 'September 20, 2022 at 10:24:26 PM', 'pretty benign, 14 seconds later'),
                 ('memo_20231215.txt', '2', 'USAID partners, researchers, and other audiences', 'readers of a public paper'),
                 ('midterms_email_20221007.txt', '1', 'tracking US 2020 election', 'the lines left out of the print'),
                 ('talking_points_undated.txt', '4', 'come under attack', 'risk, attacks'), ('talking_points_undated.txt', '4', 'received an inquiry from Congress', 'risk, Congress'),
                 ('civildefense.html', 'one', 'a short-lived Department of Homeland Security (DHS) effort to counter disinformation', 'the Homeland Security effort'),
                 ('civildefense.html', 'one', 'Taken out of context, it reads like she had something sinister to hide.', 'the answer against us'),
                 ('guide_approved_20240509.txt', '1', 'May 9, 2024', 'approval of the guide'), ('appointments_202502.txt', '1', 'Thursday, February 13, 2025', 'day of the release'),
                 ('chat_midterms_20220920.txt', '5', 'September 20, 2022 at 10:24:12 PM', 'first message'), ('chat_midterms_20220920.txt', '5', 'September 20, 2022 at 10:30:59 PM', 'second message'),
                 ('state_biography.html', 'one', 'efforts to strengthen information integrity', 'information integrity in the biography'),
                 ('state_biography.html', 'one', 'led strategy and research at Twitter', 'Twitter in the biography')]
        for f, where, words, key in look:
            if f not in seen:
                seen[f] = pages(args.papers/f)
            P = seen[f]
            a = re.findall(r'\d+', where)
            text = flat(' '.join(re.sub(r'\n\s*\d+\s*$|[●○■]', '', P[int(i)-1].rstrip()) for i in a)) if a else flat(' '.join(P))
            need(all(flat(w) in text and flat(w)+'zz' not in text for w in words.split('[town]')), f+': '+key)  # the town is left out
            n += 1
        s = re.sub(r'\s+', ' ', seen['state_biography.html'][0])
        bio = s[s.index('Vera Zakem has been appointed'):s.index('proud Californian')].lower()
        need(not any(w in bio for w in ('disinformation', 'misinformation', 'council', 'resilience')) and 'twitter' in bio, 'the biography')
        memo = flat(' '.join(seen['memo_20231215.txt'])).replace('zakemsupportsthisoption', '')
        need('election' not in memo and memo.count('zakem') == 1, 'the memo names no election, and Zakem only as supporter and policy lead')
        print(n, 'quotations found on their pages.')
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
    except (ValueError, KeyError, IndexError) as exc:
        sys.exit('count: FAIL: '+str(exc))
