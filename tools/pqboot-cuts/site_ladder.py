#!/usr/bin/env python3
"""Make or check the site copy of the cutladder table on the p06 power-cut page.

  site_ladder.py LADDER.md MAP.json PAGE.md           check the page (exit 0 = good, 1 = different)
  site_ladder.py LADDER.md MAP.json PAGE.md --write   replace the table on the page

The site copy is the tool's ladder.md with a fixed list of internal names replaced, and nothing else. The list (MAP.json)
and ladder.md are kept outside this public repository. Checked every time:
  - ladder.md has the sha256 that the list was written for;
  - each name occurs exactly as often as the list says, and no other internal name is left on the page;
  - replacing the names back gives ladder.md again, byte for byte, so no number, row or limit was changed by hand;
  - the page holds exactly this copy between its two markers, and names the sha256 of both files.
"""
import argparse, hashlib, json, re, sys

BEGIN, END = '<!-- site-ladder begin -->\n', '<!-- site-ladder end -->\n'


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def swap(text, pairs):
    """Replace all pairs in one pass, longest first, and count each."""
    table, seen = dict(pairs), dict.fromkeys((a for a, _ in pairs), 0)

    def one(m):
        seen[m[0]] += 1
        return table[m[0]]
    keys = sorted(table, key=len, reverse=True)
    return re.sub('|'.join(map(re.escape, keys)), one, text), seen


def make(source, spec):
    if sha(source) != spec['source_sha256']:
        sys.exit('refused: ladder.md is not the file this list was written for')
    pairs = [(e['from'], e['to']) for e in spec['map']]
    want = [e['count'] for e in spec['map']]
    if len({a for a, _ in pairs}) != len(pairs) or len({b for _, b in pairs}) != len(pairs):
        sys.exit('refused: a name stands twice in the list')
    site, seen = swap(source, pairs)
    if list(seen.values()) != want:
        sys.exit(f'refused: names found {list(seen.values())} times, the list says {want}')
    back, seen = swap(site, [(b, a) for a, b in pairs])
    if back != source or list(seen.values()) != want:
        sys.exit('refused: replacing the names back does not give ladder.md')
    return site


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ladder')
    ap.add_argument('map')
    ap.add_argument('page')
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    read = lambda p: open(p, encoding='utf-8', newline='').read()
    spec = json.loads(read(a.map))
    source = read(a.ladder)
    site = make(source, spec)
    page = read(a.page)
    if page.count(BEGIN) != 1 or page.count(END) != 1:
        sys.exit('refused: the page needs each marker exactly once')
    head, rest = page.split(BEGIN)
    old, tail = rest.split(END)
    if a.write:
        old = site
        page = head + BEGIN + site + END + tail
        with open(a.page, 'w', encoding='utf-8', newline='') as f:
            f.write(page)
    bad = []
    if old != site:
        bad.append('the table on the page is not the generated copy')
    if re.search(spec['forbidden'], page):
        bad.append('an internal name is left on the page')
    for name, h in (('source', sha(source)), ('site copy', sha(site))):
        if h not in head + tail:
            bad.append(f'the page does not name the sha256 of the {name}: {h}')
    print('\n'.join(bad) or f'good: site copy {sha(site)}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
