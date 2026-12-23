#!/usr/bin/env python3
"""Makes the pictures of the page with all the apps (site/links/).

Run it only when a picture has to change:
    python3 scripts/links-page/pictures.py <folder with the original photos> [one name]
It writes into site/links/img/. Needs Pillow and numpy.

The originals are not in this repo (they are big):
    m-32814225.jpg   Fly agarics by Dmitriy Bochkov, CC BY 4.0, inaturalist-open-data photo 32814225
    mammatus-1.jpg   Mammatus by eviltomthai, CC BY 2.0, the photo CloudLock itself shows
    rose-girl.jpg    Merge Keeper's key art (animal-farm-merge/assets/raw/icon_rose_girl.jpg)
    gem-jar.webp     Gem Jar's key art (Happy-Fruit-merge/assets/fixes/fix6_feature_graphic.webp)
    cupid.png        OopsCupid's own mark (OopsCupid/public/logo.png)
    diamond.png      The Diamond of Gem Jar (Happy-Fruit-merge/assets/rocks/12_diamond.png)
A CC BY photo needs its credit: it stands at the bottom of the page.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

SRC = Path(sys.argv[1])
ONLY = sys.argv[2] if len(sys.argv) > 2 else None
OUT = Path(__file__).resolve().parents[2] / 'site/links/img'
rng = np.random.default_rng(7)


def save(im, name, q=76):
    im.save(OUT / name, quality=q, method=6)
    print(f'{name:22} {im.width}x{im.height}  {(OUT / name).stat().st_size // 1024} KB')


def noise(w, h, cells, stretch=1.0):
    """Soft random hills between 0 and 1: `cells` hills across, stretched sideways if asked."""
    gh = max(2, round(cells * h / w * stretch))
    g = Image.fromarray((rng.random((gh, cells)) * 255).astype('uint8'))
    return np.asarray(g.resize((w, h), Image.BICUBIC), dtype='float32') / 255


def fbm(w, h, cells, octaves=5, stretch=1.0):
    """Several layers of noise on top of each other: what clouds and star dust look like."""
    out, amp, total = np.zeros((h, w), 'float32'), 1.0, 0.0
    for _ in range(octaves):
        out += amp * noise(w, h, cells, stretch)
        total += amp
        amp *= 0.5
        cells *= 2
    return out / total


def smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def crop(im, x0, y0, x1, y1, width):
    im = im.crop((x0, y0, x1, y1))
    return im.resize((width, round(width * im.height / im.width)), Image.LANCZOS)


def grain(im, amount=5):
    """A little film grain: hides that a small photo was made bigger, and stops stripes in soft colours."""
    n = rng.normal(0, amount, (im.height, im.width, 1))
    return Image.fromarray(np.clip(np.asarray(im, dtype='float32') + n, 0, 255).astype('uint8'))


def milkyway():
    """The Milky Way behind the title: dust, dark lanes and thousands of faint stars. The bright stars are drawn by the page."""
    global rng
    for name, w, h, mid, tilt, wide, seed in (('milkyway.webp', 1080, 1900, (0.86, 0.26), (0.86, 0.51), 1.05, 5),
                                              ('milkyway-wide.webp', 1920, 1150, (0.70, 0.40), (0.62, 0.78), 1.5, 8)):
        rng = np.random.default_rng(seed)
        y, x = np.mgrid[0:h, 0:w].astype('float32')
        size = min(w, h)
        # A band from the bottom left to the top right, wavy at its edges.
        d = ((x - w * mid[0]) * tilt[0] + (y - h * mid[1]) * tilt[1]) / size + (fbm(w, h, 3) - 0.5) * 0.35
        band = np.exp(-(d / (0.23 * wide)) ** 2)
        dust = fbm(w, h, 7, 6)
        lanes = smooth(fbm(w, h, 7, 6), 0.42, 0.60) * np.exp(-(d / (0.11 * wide)) ** 2)
        light = band * smooth(dust, 0.28, 0.80) * (1 - 0.90 * lanes)
        warm = np.exp(-(d / (0.11 * wide)) ** 2) * smooth(fbm(w, h, 4), 0.42, 0.8) * (1 - lanes)
        rgb = np.array([5, 7, 20], 'float32') + light[..., None] * np.array([96, 100, 172]) + warm[..., None] * np.array([132, 70, 66])
        rgb += (smooth(fbm(w, h, 2), 0.5, 0.9) * 0.5)[..., None] * np.array([22, 14, 60])
        # Star dust: far more of it where the band is bright, hardly any in the dark lanes.
        chance = (0.0012 + 0.060 * light + 0.045 * warm) * (rng.random((h, w)) ** 2)
        grains = (rng.random((h, w)) < chance) * rng.gamma(1.3, 34, (h, w))
        glow = np.asarray(Image.fromarray(np.clip(grains, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.8)), 'float32')
        rgb += (glow * 2.6)[..., None] * np.array([1.0, 0.96, 0.98])
        save(Image.fromarray(np.clip(rgb, 0, 255).astype('uint8')), name, 58)


def nightclouds():
    """Night-shining clouds: thin blue threads, 50 miles up. White with see-through parts, coloured by the page."""
    w, h = 1100, 420
    y, x = np.mgrid[0:h, 0:w].astype('float32')
    bend = (fbm(w, h, 3, 3) - 0.5) * 150
    a = np.zeros((h, w), 'float32')
    for k, (freq, sharp, amp) in enumerate(((0.055, 5, 0.65), (0.105, 7, 0.5), (0.19, 9, 0.35))):
        wave = np.sin((y + bend * (1 + 0.25 * k) + x * (0.10 - 0.05 * k)) * freq + k)
        a += amp * np.power((wave + 1) / 2, sharp)
    a *= smooth(fbm(w, h, 4, 5, 2.2), 0.34, 0.72)
    a *= np.sin(np.pi * np.clip(y / h, 0, 1)) ** 1.3 * np.sin(np.pi * np.clip(x / w, 0, 1)) ** 0.5
    im = np.zeros((h, w, 4), 'uint8')
    im[..., 0], im[..., 1], im[..., 2] = 190, 232, 255
    im[..., 3] = np.clip(a * 235, 0, 255)
    save(Image.fromarray(im, 'RGBA').filter(ImageFilter.GaussianBlur(0.6)), 'nightclouds.webp', 60)


def cupid():
    """OopsCupid's mark the way an old star atlas would draw it: only the lines, in light, on nothing."""
    im = Image.open(SRC / 'cupid.png').convert('RGBA').crop((140, 104, 341, 470))
    im = im.resize((im.width * 4, im.height * 4), Image.LANCZOS)
    r = np.asarray(im, dtype='float32') / 255
    shape, dark = r[..., 3], 1 - r[..., :3].mean(-1)
    lines = smooth(dark, 0.20, 0.86) * smooth(shape, 0.25, 0.7)
    # The inside of the figure gets a breath of light, so that it reads as a body and not only as lines.
    a = np.clip(lines * 0.95 + shape * 0.085, 0, 1)
    out = np.zeros(r.shape, 'uint8')
    out[..., 0], out[..., 1], out[..., 2], out[..., 3] = 214, 226, 255, a * 255
    out = Image.fromarray(out, 'RGBA')
    save(out.resize((560, round(560 * out.height / out.width)), Image.LANCZOS), 'cupid-stars.webp', 40)


def oopsicon():
    """OopsCupid's mark for the row of icons: closer in and on the site's coral, so that it can be read at 60 pixels."""
    art = Image.open(SRC / 'cupid.png').convert('RGBA').crop((132, 96, 346, 310))
    art = art.resize((336, 336), Image.LANCZOS)
    out = Image.new('RGB', (336, 336), (236, 138, 102))
    out.paste(art, (0, 14), art)
    save(out.resize((168, 168), Image.LANCZOS), 'i-oopscupid.webp', 82)


def cloud():
    """The sky of the CloudLock scene: one tall cut for phones, one wide cut for computers."""
    im = Image.open(SRC / 'mammatus-1.jpg').convert('RGB')
    im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.22)).enhance(1.08)
    tall = crop(im, 330, 0, 330 + 440, 667, 1080).filter(ImageFilter.GaussianBlur(1.0))
    save(grain(tall, 4), 'cloud-tall.webp', 60)
    wide = crop(im, 0, 0, 1000, 667, 1800).filter(ImageFilter.GaussianBlur(1.0))
    save(grain(wide, 4), 'cloud-wide.webp', 58)


def shroom():
    im = Image.open(SRC / 'm-32814225.jpg').convert('RGB')
    im = ImageEnhance.Color(im).enhance(1.08)
    save(crop(im, 905, 0, 1965, 1536, 1080), 'shroom-tall.webp', 66)
    save(crop(im, 0, 0, 2048, 1536, 1800), 'shroom-wide.webp', 62)


def roses():
    im = Image.open(SRC / 'rose-girl.jpg').convert('RGB')
    save(crop(im, 300, 40, 1640, 1400, 1080), 'roses-tall.webp', 70)
    save(crop(im, 0, 0, 2000, 1400, 1800), 'roses-wide.webp', 66)


def jar():
    im = Image.open(SRC / 'gem-jar.webp').convert('RGB')
    save(crop(im, 404, 0, 1024, 1024, 1080), 'jar-tall.webp', 74)
    save(crop(im, 0, 0, 1024, 1024, 1300), 'jar-wide.webp', 70)



def diamond():
    im = Image.open(SRC / 'diamond.png').convert('RGBA')
    save(im.crop(im.getbbox()), 'diamond.webp', 80)   # it is small already: only the empty edge goes


for make in (milkyway, nightclouds, cupid, oopsicon, cloud, shroom, roses, jar, diamond):
    if ONLY in (None, make.__name__):
        make()
