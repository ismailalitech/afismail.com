#!/usr/bin/env python3
"""Build the figures of the hardware security platform page.

  tools/hsp-figures/make_figures.py

The chart is drawn from records/sw_u54.csv, a copy of the file the board run wrote (OpenSSL speed on one U54 core).
The block diagram shows the blocks and addresses of the design as built; it carries no measurement.
The SVG files go to static/hsp/diagrams/. Standard library only.
"""
import csv, os
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(SITE, 'static', 'hsp', 'diagrams')

BG, INK, MUTED, GRID = '#12171d', '#e6ecf1', '#9aa8b5', '#2a323c'
FONT = 'text{font-family:Inter, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif}'
# categorical slots in fixed order, dark steps, checked against the surface above
SERIES = [('AES-128-CBC', 'AES-128-CBC', '#338ced'), ('AES-256-CBC', 'AES-256-CBC', '#e76624'),
          ('sha256', 'SHA-256', '#00a888'), ('hmac(sha256)', 'HMAC-SHA256', '#d28e05')]


def head(w, h, alt):
    a = escape(alt)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-labelledby="t d">\n<title id="t">{a}</title><desc id="d">{a}</desc>\n<style>{FONT}</style>\n'
            f'<rect width="{w}" height="{h}" rx="12" fill="{BG}"/>\n')


def baseline():
    rows = list(csv.DictReader(open(os.path.join(HERE, 'records', 'sw_u54.csv'))))
    sizes = sorted({int(r['bytes_per_block']) for r in rows})
    val = {(r['algorithm'], int(r['bytes_per_block'])): float(r['throughput_kB_per_s']) / 1000 for r in rows}
    w, h, x0, x1, y0, y1, top = 860, 430, 70, 650, 360, 80, 10.0
    X = lambda i: x0 + (x1 - x0) * i / (len(sizes) - 1)
    Y = lambda v: y0 - (y0 - y1) * v / top
    last = sizes[-1]
    alt = ('OpenSSL 3.2.6 speed on one U54 core of the PolarFire SoC under Linux, software only, in megabytes per '
           'second against the block size. At 16384-byte blocks: ' +
           ', '.join(f'{n} {val[(k, last)]:.1f}' for k, n, _ in SERIES) + '. At 16-byte blocks: ' +
           ', '.join(f'{n} {val[(k, sizes[0])]:.1f}' for k, n, _ in SERIES) + '.')
    s = head(w, h, alt)
    s += f'<text x="24" y="34" fill="{INK}" font-size="16" font-weight="600">Software baseline on one U54 core</text>\n'
    s += (f'<text x="24" y="56" fill="{MUTED}" font-size="13">OpenSSL 3.2.6 speed, single thread, measured on the '
          f'board; MB/s (1 MB = 1,000,000 bytes)</text>\n')
    for v in range(0, 11, 2):
        s += f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x1}" y2="{Y(v):.1f}" stroke="{GRID}" stroke-width="1"/>\n'
        s += f'<text x="{x0 - 10}" y="{Y(v) + 4:.1f}" fill="{MUTED}" font-size="12" text-anchor="end">{v}</text>\n'
    for i, b in enumerate(sizes):
        s += f'<text x="{X(i):.1f}" y="{y0 + 22}" fill="{MUTED}" font-size="12" text-anchor="middle">{b}</text>\n'
    s += (f'<text x="{(x0 + x1) / 2}" y="{y0 + 46}" fill="{MUTED}" font-size="12" text-anchor="middle">bytes per '
          f'block (positions evenly spaced, not to scale)</text>\n')
    # end labels, pushed apart so they do not collide
    ends = sorted(((Y(val[(k, last)]), k, n, c) for k, n, c in SERIES))
    ly, prev = {}, -1e9
    for y, k, n, c in ends:
        prev = max(y, prev + 18); ly[k] = prev
    for k, n, c in SERIES:
        pts = ' '.join(f'{X(i):.1f},{Y(val[(k, b)]):.1f}' for i, b in enumerate(sizes))
        s += f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>\n'
        for i, b in enumerate(sizes):
            s += (f'<circle cx="{X(i):.1f}" cy="{Y(val[(k, b)]):.1f}" r="4" fill="{c}" stroke="{BG}" '
                  f'stroke-width="2"/>\n')
        ye = Y(val[(k, last)])
        s += f'<line x1="{x1 + 6}" y1="{ye:.1f}" x2="{x1 + 20}" y2="{ly[k]:.1f}" stroke="{c}" stroke-width="1"/>\n'
        s += f'<rect x="{x1 + 24}" y="{ly[k] - 5:.1f}" width="10" height="10" rx="2" fill="{c}"/>\n'
        s += (f'<text x="{x1 + 40}" y="{ly[k] + 4:.1f}" fill="{INK}" font-size="12">{n} '
              f'<tspan fill="{MUTED}">{val[(k, last)]:.1f}</tspan></text>\n')
    return s + '</svg>\n'


def box(x, y, w, h, title, lines, stroke, fill):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>\n'
    s += f'<text x="{x + w / 2}" y="{y + 24}" fill="{INK}" font-size="14" font-weight="600" text-anchor="middle">{escape(title)}</text>\n'
    for i, l in enumerate(lines):
        s += f'<text x="{x + w / 2}" y="{y + 44 + 16 * i}" fill="{MUTED}" font-size="12" text-anchor="middle">{escape(l)}</text>\n'
    return s


def arrow(x1, y1, x2, y2, label=None, lx=None, ly=None, anchor='middle'):
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#a)"/>\n'
    if label:
        s += f'<text x="{lx}" y="{ly}" fill="{MUTED}" font-size="12" text-anchor="{anchor}">{escape(label)}</text>\n'
    return s


def architecture():
    w, h = 900, 520
    alt = ('The platform in the FPGA fabric. A fabric AXI4 master goes through the memory firewall before it reaches '
           'FIC0 and DDR memory. Software on the processor cores reaches the firewall registers at 0x4000_0A00, the '
           'security monitor at 0x4000_0B00 and the secure mailbox at 0x4000_0C00 over the APB bus FIC3. The crypto '
           'block with the key store has no bus address and is reached only through the mailbox. The mailbox sends an '
           'authenticated policy to the firewall. Firewall, mailbox and crypto block report events to the monitor, '
           'which drives one security interrupt.')
    G, P, B = ('#5fbf84', '#1a3626'), ('#a58be0', '#2f2447'), ('#5aa7d6', '#16303f')
    s = head(w, h, alt)
    s += (f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
          f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{MUTED}"/></marker></defs>\n')
    s += f'<text x="24" y="34" fill="{INK}" font-size="16" font-weight="600">The platform in the fabric</text>\n'
    # processor side
    s += box(30, 70, 250, 84, 'Processor cores (MSS)', ['Linux on three U54 cores', 'supervisor on the fourth'], *B)
    s += box(620, 70, 250, 84, 'DDR memory', ['reached through FIC0', 'AXI4, 125 MHz'], *B)
    # fabric frame
    s += (f'<rect x="20" y="200" width="860" height="300" rx="12" fill="none" stroke="{GRID}" stroke-width="1.5" '
          f'stroke-dasharray="6 5"/>\n<text x="36" y="222" fill="{MUTED}" font-size="12">FPGA fabric</text>\n')
    s += box(40, 250, 200, 84, 'Secure mailbox', ['0x4000_0C00', 'tag, sequence, lockout'], *G)
    s += box(40, 390, 200, 84, 'Crypto block', ['no bus address', 'AES, SHA-256, HMAC, keys'], *P)
    s += box(350, 390, 200, 84, 'Security monitor', ['0x4000_0B00', 'event counters, FIFO, IRQ'], *G)
    s += box(350, 250, 200, 84, 'Memory firewall', ['0x4000_0A00', '8 rules, default deny, log'], *G)
    s += box(660, 250, 200, 84, 'Fabric AXI4 master', ['test master in this build', '0x4000_0D00'], *B)
    # APB from the MSS
    s += arrow(110, 154, 110, 248, "FIC3 (APB, 50 MHz), register pages", 122, 190, 'start')
    # mailbox <-> crypto
    s += arrow(120, 334, 120, 388, 'requests', 132, 366, 'start')
    s += arrow(160, 390, 160, 336)
    # mailbox -> firewall policy
    s += arrow(240, 292, 348, 292, 'policy', 294, 284)
    # master -> firewall -> FIC0/DDR
    s += arrow(660, 292, 552, 292, 'AXI4', 606, 284)
    s += arrow(470, 250, 700, 156, "allowed bursts", 600, 178, 'start')
    # events to the monitor
    s += arrow(450, 334, 450, 388, 'events', 462, 366, 'start')
    s += arrow(240, 432, 348, 432, 'events', 294, 424)
    # irq
    s += arrow(550, 432, 640, 432, 'security interrupt', 652, 436, 'start')
    return s + '</svg>\n'


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (('sw-baseline-u54.svg', baseline), ('architecture.svg', architecture)):
        open(os.path.join(OUT, name), 'w').write(fn())
        print('wrote', os.path.join(OUT, name))
