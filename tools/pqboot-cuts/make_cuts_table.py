#!/usr/bin/env python3
"""Build the p06 power-cut results table and chart from a cuts.jsonl file of the pqboot campaign.

  tools/pqboot-cuts/make_cuts_table.py CUTS.jsonl [--svg static/images/pqboot/cut-results.svg]

The campaign appends to cuts.jsonl while it runs, so copy the file first and pass the copy. A final line that is not
complete JSON is skipped. The script is re-runnable: the same snapshot always gives the same table.
Prints a Markdown table (class by phase, landing kind, 0-failure bound) to stdout. Classes F and G are the boot failures; classes N and R
(NV counter sector torn or rolled back) are counted in their own column. "0 failures in n" gives a one-sided 95% upper bound of about 3/n (rule of three).
"""
import argparse, collections, json, sys

ORDER = ['val_sec', 'swap_begin', 'op_0_s0', 'op_0_s1', 'op_0_s2', 'op_1_s0', 'op_1_s1', 'op_1_s2', 'finalize']
FAIL = {'F', 'G'}       # no valid image, or an image that should have been rejected
NV = {'N', 'R'}         # NV counter sector anomalies (torn, rollback): reported apart, never folded into 'safe'


def load(path):
    rows, meta = [], None
    with open(path) as f:
        for line in f:
            try:
                r = json.loads(line)
            except ValueError:
                continue  # partial last line of a live file
            if 'meta' in r:
                meta = r['meta']
            elif r.get('kind') == 'cut':
                rows.append(r)
    return meta, rows


def bound(fails, n):
    if n == 0:
        return 'n/a'
    return f'{3 / n * 100:.0f} %' if fails == 0 else 'not 0 failures'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cuts')
    ap.add_argument('--svg')
    a = ap.parse_args()
    meta, rows = load(a.cuts)
    phases = [p for p in ORDER if any(r['phase'] == p for r in rows)] + \
             sorted({r['phase'] for r in rows} - set(ORDER))
    classes = sorted({r['class'] for r in rows})
    landings = sorted({r.get('recovery', 'none') for r in rows})
    by = collections.defaultdict(list)
    for r in rows:
        by[r['phase']].append(r)
    planned = meta.get('cuts', {}) if meta else {}
    print(f'Snapshot: {len(rows)} cuts.\n')
    hdr = ['Phase', 'n'] + [f'class {c}' for c in classes] + [f'landing: {l}' for l in landings] + ['F+G', '95 % upper bound on F+G rate', 'N+R']
    print('| ' + ' | '.join(hdr) + ' |')
    print('|' + '---|' * len(hdr))
    for p in phases + ['all']:
        rs = rows if p == 'all' else by[p]
        n = len(rs)
        f = sum(r['class'] in FAIL for r in rs)
        nv = sum(r['class'] != 'X' for r in rs)      # class X has no result: not in the bound
        bd = bound(f, nv) + (f' (n = {nv})' if nv != n and f == 0 else '')
        cells = [p, str(n)] + [str(sum(r['class'] == c for r in rs)) for c in classes] + \
                [str(sum(r.get('recovery', 'none') == l for r in rs)) for l in landings] + [str(f), bd, str(sum(r['class'] in NV for r in rs))]
        print('| ' + ' | '.join(cells) + ' |')
    if a.svg:
        w, h, left, top, bw = 760, 60 + 28 * len(phases), 110, 40, 520
        mx = max(len(by[p]) for p in phases) or 1
        pal = ['#2b6cb0', '#c05621', '#2f855a', '#6b46c1', '#718096', '#b83280']
        s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="Cuts per phase by outcome class, {len(rows)} cuts" font-family="sans-serif" font-size="12">',
             f'<text x="10" y="20" font-size="13">Cuts per phase by class (n = {len(rows)}; campaign log)</text>']
        for i, p in enumerate(phases):
            y, x = top + 28 * i, left
            s.append(f'<text x="{left - 8}" y="{y + 14}" text-anchor="end">{p}</text>')
            for j, c in enumerate(classes):
                k = sum(r['class'] == c for r in by[p])
                if k:
                    wd = bw * k / mx
                    s.append(f'<rect x="{x:.1f}" y="{y}" width="{wd:.1f}" height="20" fill="{pal[j % len(pal)]}"><title>{p} class {c}: {k}</title></rect>')
                    x += wd
            s.append(f'<text x="{x + 6:.1f}" y="{y + 14}">{len(by[p])}</text>')
        for j, c in enumerate(classes):
            s.append(f'<rect x="{left + 140 * j}" y="{h - 16}" width="10" height="10" fill="{pal[j % len(pal)]}"/><text x="{left + 140 * j + 14}" y="{h - 7}">class {c}</text>')
        s.append('</svg>')
        open(a.svg, 'w').write('\n'.join(s) + '\n')


if __name__ == '__main__':
    main()
