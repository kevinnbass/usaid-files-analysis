#!/usr/bin/env python3
"""Words broken at a line end of the page (owner's check 2026-12-08, F4): "communi-" at the end of a line and "cations" at the start
of the next are one word, "communications". The catalogue's quotations print such a break as "communi- cations".

Rule (general, the same for every quotation): a letter, a hyphen and then a line end of the page, followed by a lowercase letter,
is a word broken at a line end. When the two pieces joined are a word of /usr/share/dict/words, the hyphen and the line end go
("communi-" + "cations" -> "communications"); otherwise the word is a hyphenated word and only the line end goes ("fact-" +
"based" -> "fact-based"). A hyphen followed by a space on the SAME line of the page (no line end) is left as printed.

clean_quote(quote, raw_page): applies the rule to a quotation, deciding each "x- y" by the raw page text of its page.
clean_page(raw_page): applies the same rule to the page itself (for re-finding a cleaned quotation on its page).
Run python3 -I dehyph.py for the self-test (with controls); it prints DEHYPH SELF-TEST PASS or FAIL.

Repackaged for the analysis repository from the drawing lane's dehyph.py. The lane looked each joined word up in the word list
/usr/share/dict/words of the machine it ran on, which is in neither repository. Here the same answers are read from
inputs/line_end_joins.tsv: for every word broken at a line end in any quotation of versions/2026-12-07c/catalogue_rows.tsv and on
any page of a document that has a row (and the self-test's words), the joined word and whether that word list held it (made by the
pack's maker from the word list named in that table's header). A join that is not in the table stops the run, so no answer is guessed.
"""
import csv, os, re, sys

_JT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inputs', 'line_end_joins.tsv')
JOINS = {r['joined_lower']: r['in_word_list'] == 'yes' for r in csv.DictReader((l for l in open(_JT, encoding='utf-8') if not l.startswith('#')), delimiter='\t')}


class _Words:
    """`x in WORDS` answered from the table; a word the table does not cover is an error, not a guess."""
    def __contains__(self, w):
        if w not in JOINS:
            sys.exit(f'STOP: the joined word {w!r} is not in inputs/line_end_joins.tsv')
        return JOINS[w]


WORDS = _Words()
IN_QUOTE = re.compile(r"([A-Za-z]+)- ([a-z][A-Za-z]*)")
IN_PAGE = re.compile(r"([A-Za-z]+)-[ \t]*\n[ \t]*([a-z][A-Za-z]*)")


def join(w1, w2):
    return w1 + w2 if (w1 + w2).lower() in WORDS else w1 + '-' + w2


def clean_quote(quote, raw_page):
    def one(m):
        w1, w2 = m.group(1), m.group(2)
        if re.search(re.escape(w1) + r'-[ \t]*\n[ \t]*' + re.escape(w2), raw_page):
            return join(w1, w2)
        return m.group(0)
    return IN_QUOTE.sub(one, quote)


def clean_page(raw_page):
    return IN_PAGE.sub(lambda m: join(m.group(1), m.group(2)), raw_page)


def self_test():
    page = 'the communi-\n   cations team, a fact-\nbased story, a pro-democracy group, Partner- Internews, a well- known case,\nmessag-\nes'
    quote = 'the communi- cations team, a fact- based story, a pro-democracy group, Partner- Internews, a well- known case, messag- es'
    want = 'the communications team, a fact-based story, a pro-democracy group, Partner- Internews, a well- known case, messages'
    got = clean_quote(quote, page)
    ok1 = got == want
    ok2 = ' '.join(clean_page(page).split()) == want
    # controls: the check must be able to fail
    c1 = clean_quote('a fact- based story', 'a fact- based story') != 'a fact-based story'      # same line: no join
    c2 = clean_quote('a fact- based story', 'a fact-\nbased story') != 'a factbased story'      # real hyphenated word keeps its hyphen
    c3 = clean_quote('communi- cations', 'communi-\ncations') == 'communications'              # broken word joined
    return ok1 and ok2 and c1 and c2 and c3, (got, ok1, ok2, c1, c2, c3)


if __name__ == '__main__':
    ok, detail = self_test()
    print(detail)
    print('DEHYPH SELF-TEST PASS' if ok else 'DEHYPH SELF-TEST FAIL')
    sys.exit(0 if ok else 1)
