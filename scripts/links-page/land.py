#!/usr/bin/env python3
"""Draws the hills, the farm, the pines and the roots of the page with all the apps (site/links/img/*.svg).

    python3 scripts/links-page/land.py

Every shape comes from a fixed random seed, so running it again gives the same land.
The drawings are 2400 wide: a phone shows the middle 900 or so, a computer shows all of it.
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / 'site/links/img'
W, H = 2400, 640
R = random.Random(11)


def n(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')


def path(points):
    return 'M' + 'L'.join(f'{n(x)} {n(y)}' for x, y in points) + 'Z'


def ridge(base, hills, step=24):
    """The top line of a chain of hills: a few waves of different length added together."""
    waves = [(R.uniform(0, 6.3), length, height) for length, height in hills]
    return lambda x: base - sum(math.sin(x / length + phase) * height for phase, length, height in waves)


def ground(line, step=16):
    return path([(0, H)] + [(x, line(x)) for x in range(0, W + step, step)] + [(W, H)])


def pine(x, base, h):
    """One pine: a narrow zigzag of drooping branches, never the same twice."""
    tiers = max(6, round(h / 13))
    half = h * R.uniform(0.17, 0.23)
    lean = R.uniform(-0.02, 0.02) * h
    right, left = [], []
    for side in (right, left):
        sign = 1 if side is right else -1
        for i in range(1, tiers + 1):
            t = i / tiers
            y = base - h + h * 0.95 * t
            reach = half * t ** 0.8 * R.uniform(0.72, 1.08)
            side.append((x + lean * (1 - t) + sign * reach, y + h * 0.012))
            side.append((x + lean * (1 - t) + sign * reach * 0.46, y - h * 0.004))
    trunk = h * 0.018 + 1
    return path([(x + lean, base - h)] + right + [(x + trunk, base - h * 0.04), (x + trunk, base + 14),
                (x - trunk, base + 14), (x - trunk, base - h * 0.04)] + left[::-1])


def pines(line, start, end, gap, low, high, clear=(), short=None):
    """A row of pines along a line. `clear` stays free for the farm, `short` = (from, to, height) has only small ones."""
    out, x = [], start
    while x < end:
        if not any(a < x < b for a, b in clear):
            tall = short[2] if short and short[0] < x < short[1] else high
            out.append(pine(x, line(x) + 6, R.uniform(min(low, tall * 0.5), tall)))
        x += gap * R.uniform(0.55, 1.5)
    return ''.join(out)


def svg(name, body, h=H, extra=''):
    text = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}">{extra}{body}</svg>'
    (OUT / name).write_text(text)
    print(f'{name:18} {len(text) // 1024} KB')


def farm(line, colour, lit):
    """A barn, a windmill and a bell tower. The tower's arch is empty: somebody took the Golden Bell."""
    out = []
    bx = 985
    by = line(bx) + 10
    out.append(f'<path fill="{colour}" d="M{bx - 62} {n(by)}v-62l16-34 46-26 46 26 16 34v62z"/>')
    out.append(f'<path fill="{lit}" d="M{bx - 9} {n(by - 84)}h18v16h-18zM{bx - 16} {n(by - 40)}h32v34h-32z"/>')
    out.append(f'<path fill="{colour}" d="M{bx - 1.5} {n(by - 41)}h3v36h-3z"/>')
    # The bell tower, a little apart so that its empty arch stands against the sky.
    tx = 1245
    ty = line(tx) + 10
    out.append(f'<path fill="{colour}" fill-rule="evenodd" d="M{tx - 30} {n(ty)}V{n(ty - 150)}h-7v-9h7l30-46 30 46h7v9h-7v150z'
               f'M{tx - 17} {n(ty - 88)}v-32a17 19 0 0 1 34 0v32z"/>')
    out.append(f'<path fill="{colour}" d="M{tx - 1.3} {n(ty - 226)}h2.6v24h-2.6zM{tx - 15} {n(ty - 224)}h20v-5l11 6-11 6v-5h-20z"/>')
    out.append(f'<path fill="{lit}" d="M{tx - 6} {n(ty - 58)}h12v17h-12z"/>')
    # The windmill.
    wx = 1455
    wy = line(wx) + 10
    out.append(f'<path fill="{colour}" d="M{wx - 26} {n(wy)}l10-104q16-20 32 0l10 104z"/>')
    blades = ''.join(f'<path d="M-3 0L-3.6-82h12V-8z" transform="rotate({a})"/>' for a in (22, 112, 202, 292))
    out.append(f'<g fill="{colour}" transform="translate({wx} {n(wy - 104)})">{blades}<circle r="5"/></g>')
    out.append(f'<path fill="{lit}" d="M{wx - 5} {n(wy - 52)}h10v13h-10z"/>')
    return ''.join(out)


def land():
    far = ridge(250, ((410, 58), (170, 24), (61, 7)))
    mid = ridge(372, ((520, 34), (210, 20), (90, 6)))
    svg('land-far.svg', f'<path fill="#8a4552" d="{ground(far)}"/>'
        f'<path fill="#5d2f49" d="{ground(ridge(330, ((330, 40), (120, 14))))}"/>')
    clear = ((880, 1080), (1190, 1300), (1390, 1520))
    svg('land-farm.svg', f'<path fill="#331a33" d="{ground(mid)}{pines(mid, 20, W, 46, 46, 92, clear)}"/>'
        + farm(mid, '#331a33', '#ffd27a'))
    near = ridge(520, ((460, 26), (150, 12)))
    svg('land-near.svg', f'<path fill="#0d0714" d="{ground(near)}{pines(near, -20, W + 20, 62, 130, 340, short=(925, 1540, 96))}"/>')


def roots():
    """Roots that branch down into the earth, and stones between them."""
    h, strokes, stones = 720, [], []

    def grow(x, y, angle, width, length):
        points = [(x, y)]
        for _ in range(length):
            angle += R.uniform(-0.42, 0.42) - (angle - math.pi / 2) * 0.06
            x += math.cos(angle) * 24
            y += math.sin(angle) * 24
            points.append((x, y))
            if width > 1.6 and R.random() < 0.2:
                grow(x, y, angle + R.choice((-1, 1)) * R.uniform(0.5, 1.0), width * 0.55, round(length * 0.55))
            if y > h - 30:
                break
        d = 'M' + 'L'.join(f'{n(a)} {n(b)}' for a, b in points)
        strokes.append(f'<path stroke-width="{n(width)}" d="{d}"/>')

    for x in range(60, W, 190):
        for k in range(2):
            grow(x + R.uniform(-60, 60), -12, math.pi / 2 + R.uniform(-0.9, 0.9), R.uniform(3, 8), R.randint(9, 21))
    for _ in range(90):
        y = R.uniform(60, h - 20)
        rx = R.uniform(5, 26)
        x = R.uniform(0, W)
        stones.append(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(rx * R.uniform(0.5, 0.8))}" '
                      f'transform="rotate({R.randint(-30, 30)} {n(x)} {n(y)})" opacity="{n(R.uniform(0.25, 0.8))}"/>')
    svg('roots.svg', f'<g fill="#3a241a">{"".join(stones)}</g>'
        f'<g fill="none" stroke="#6b4631" stroke-linecap="round" stroke-linejoin="round">{"".join(strokes)}</g>', h)


def stars():
    """A piece of night sky, 900 x 1500, that the page repeats sideways."""
    dots = []
    for _ in range(330):
        r = 0.35 + 1.25 * R.random() ** 5
        dots.append(f'<circle cx="{n(R.uniform(0, 900))}" cy="{n(R.uniform(0, 1500))}" r="{r:.2f}" '
                    f'opacity="{R.uniform(0.25, 1):.2f}"' + (' fill="#ffdcb8"' if R.random() < 0.12 else '') + '/>')
    text = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 1500" width="900" height="1500" fill="#e8efff">{"".join(dots)}</svg>'
    (OUT / 'stars.svg').write_text(text)
    print(f'{"stars.svg":18} {len(text) // 1024} KB')


land()
roots()
stars()
