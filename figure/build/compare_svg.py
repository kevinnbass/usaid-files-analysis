#!/usr/bin/env python3
"""Compare a rebuilt SVG of a main figure with the published one, setting aside the two things matplotlib makes new at every build.

Run:  python3 -I figure/build/compare_svg.py <rebuilt .svg> <published .svg>
matplotlib writes the time of the build into each SVG (<dc:date>) and names the clipping paths with a random suffix ("p" and ten
hexadecimal digits; the main build sets no svg.hashsalt). This script replaces the date with DATE and each such name with CLIPID<k>,
numbered in the order of first appearance, and compares the rest character for character. Prints both files' dates and names and
"equal after the date and the clip-path ids are set aside" (exit 0) or the number of lines that differ (exit 1). Reads only the two
files it is given; writes nothing.
"""
import re, sys


def norm(p):
    with open(p, encoding='utf-8') as f:
        s = f.read()
    dates = re.findall(r'<dc:date>[^<]*</dc:date>', s)
    s = re.sub(r'<dc:date>[^<]*</dc:date>', '<dc:date>DATE</dc:date>', s)
    ids = list(dict.fromkeys(re.findall(r'\b(p[0-9a-f]{10})\b', s)))
    for k, i in enumerate(ids):
        s = s.replace(i, f'CLIPID{k}')
    return s, dates, ids


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    a, da, ia = norm(sys.argv[1])
    b, db, ib = norm(sys.argv[2])
    for p, d, i, t in ((sys.argv[1], da, ia, a), (sys.argv[2], db, ib, b)):
        print(f'{p}: {len(t.splitlines())} lines; dates {[x[9:-10] for x in d]}; clip-path ids {i}')
    if a == b:
        print('equal after the date and the clip-path ids are set aside')
        sys.exit(0)
    la, lb = a.splitlines(), b.splitlines()
    print(f'DIFFERENT after the date and the clip-path ids are set aside: {sum(1 for x, y in zip(la, lb) if x != y) + abs(len(la) - len(lb))} lines')
    sys.exit(1)


if __name__ == '__main__':
    main()
