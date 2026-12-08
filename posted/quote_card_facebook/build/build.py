#!/usr/bin/env python3
"""build.py: draws the quotation card "Facebook credited the USAID-supported ..." (posted by Kevin Bass on 2026-12-07) from its
card specification, inputs/card_spec.json, with cardlib.py (the drawing lane's card library, repackaged).

The specification is the one the drawing lane's build.py made for this card (its item W1, as its supervisor patched it after the
catalogue compiler's check): the headline (the card's claim), four rows (activity, catalogue row, document, page, place, short
description, grade word, the document's words, the citation, the red mark) and the type sizes and columns. It was written to JSON
by the pack's maker without change; this script only reads it. Every row rests on version 2026-12-07a of the catalogue
(versions/2026-12-07a/ of the analysis repository); check_figure.py checks each against the tables and pages.
Run:  python3 -I -B posted/quote_card_facebook/build/build.py [--spec <card_spec.json>] [--out <folder>] [--browser chromium|chrome]
  --spec     default: inputs/card_spec.json beside this file
  --out      default: a new folder ./quote_card_facebook_build (with -2, -3 ... added if it exists); nothing is overwritten
  --browser  chromium (default): Playwright's own Chromium, as the drawing lane used; chrome: the installed Google Chrome
Writes quote_card_facebook.html (the page) and quote_card_facebook.png (3000 x 3000). Needs Python with playwright and Pillow, and
the Inter font installed where the browser finds it (REPRODUCE.md).
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cardlib  # noqa: E402


def new_folder(base):
    p, n = base, 2
    while os.path.exists(p):
        p, n = f'{base}-{n}', n + 1
    return p


def main():
    ap = argparse.ArgumentParser(description='draw the quotation card from its specification')
    ap.add_argument('--spec', default=os.path.join(HERE, 'inputs', 'card_spec.json'))
    ap.add_argument('--out')
    ap.add_argument('--browser', choices=('chromium', 'chrome'), default='chromium')
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding='utf-8'))
    if cardlib.headline_html(spec['headline']) != spec['headline_html']:
        sys.exit('STOP: headline_html in the specification is not the headline as cardlib.py sets it')
    out = a.out or new_folder(os.path.abspath('quote_card_facebook_build'))
    cardlib.build_one(out, spec, a.browser)


if __name__ == '__main__':
    main()
