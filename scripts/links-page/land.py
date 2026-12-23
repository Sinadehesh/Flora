#!/usr/bin/env python3
"""Draws the hills, the farm, the pines, the roots and the crystals of the page with all the apps (site/links/img/*.svg).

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
    # The windmill. Its sails turn, so the page itself draws them on this spot.
    wx = 1455
    wy = line(wx) + 10
    out.append(f'<path fill="{colour}" d="M{wx - 26} {n(wy)}l10-104q16-20 32 0l10 104z"/>')
    print(f'sails of the windmill: x {wx}, y {n(wy - 104)}')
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


def mix(a, b, t):
    return '#' + ''.join(f'{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02x}' for i in (1, 3, 5))


def crystals():
    """A cluster of amethysts that grows up out of the floor of the cave, 1160 x 520, dark at its foot."""
    w, h = 1160, 520
    # Each face runs from the dark of the cave at its foot to its own violet at the tip: back row, middle row, front row.
    rows = (('#32146a', '#45208c', '#2a1058'), ('#5a2bb0', '#7a45d6', '#43208a'), ('#8d55ea', '#c49bff', '#6533bd'))
    defs, out = [], []
    for r, faces in enumerate(rows):
        for f, colour in enumerate(faces):
            defs.append(f'<linearGradient id="g{r}{f}" x1="0" y1="1" x2="0" y2="0"><stop offset=".05" stop-color="#150b1c"/>'
                        f'<stop offset=".8" stop-color="{colour}"/><stop offset="1" stop-color="{mix(colour, "#c3a0ff", 0.2)}"/></linearGradient>')

    def crystal(x, angle, length, width, r):
        half, tip = width / 2, width * R.uniform(0.95, 1.25)
        turn = R.uniform(-0.12, 0.12)
        a, b, c, d = -half, half * (-0.36 + turn), half * (0.42 + turn), half
        top = (half * R.uniform(-0.15, 0.2), -length)
        sa, sb, sc, sd = (-(length - tip * k) for k in (1.0, 1.32, 1.2, 0.86))
        face = lambda f, pts: f'<path fill="url(#g{r}{f})" d="{path(pts)}"/>'
        glow = ('#8a5cff', '#c3a0ff', '#ffffff')[r]
        lit = mix(rows[r][1], glow, 0.55)
        body = (face(0, [(a, 0), (b, 0), (b, sb), (a, sa)]) + face(1, [(b, 0), (c, 0), (c, sc), (b, sb)])
                + face(2, [(c, 0), (d, 0), (d, sd), (c, sc)])
                + f'<path fill="{mix(rows[r][0], glow, 0.2)}" d="{path([(a, sa), (b, sb), top])}"/>'
                + f'<path fill="{mix(rows[r][1], glow, 0.5)}" d="{path([(b, sb), (c, sc), top])}"/>'
                + f'<path fill="{mix(rows[r][2], glow, 0.12)}" d="{path([(c, sc), (d, sd), top])}"/>'
                + f'<path fill="none" stroke="{lit}" stroke-width="1.6" stroke-linejoin="round" opacity=".7" '
                  f'd="M{n(b)} {n(sb * 0.35)}L{n(b)} {n(sb)}L{n(a)} {n(sa)}M{n(b)} {n(sb)}L{n(c)} {n(sc)}L{n(d)} {n(sd)}M{n(b)} {n(sb)}L{n(top[0])} {n(top[1])}L{n(c)} {n(sc)}"/>')
        out.append(f'<g transform="translate({n(x + 130)} {h + 30}) rotate({n(angle)})">{body}</g>')

    for x, angle, length, width in ((120, -34, 330, 62), (250, -22, 420, 74), (420, -6, 500, 86), (590, 9, 460, 80), (740, 25, 400, 70), (850, 38, 300, 58)):
        crystal(x, angle, length, width, 0)
    for x, angle, length, width in ((60, -42, 250, 60), (210, -27, 340, 78), (350, -11, 400, 88), (530, 5, 430, 92), (690, 18, 350, 82), (830, 34, 270, 64)):
        crystal(x, angle, length, width, 1)
    for x, angle, length, width in ((140, -36, 210, 58), (290, -18, 270, 76), (450, -3, 320, 90), (610, 13, 280, 78), (770, 30, 215, 60)):
        crystal(x, angle, length, width, 2)
    text = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{"".join(defs)}</defs>{"".join(out)}</svg>'
    (OUT / 'crystals.svg').write_text(text)
    print(f'{"crystals.svg":18} {len(text) // 1024} KB')


land()
roots()
stars()
crystals()
