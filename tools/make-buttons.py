#!/usr/bin/env python3
"""Generate the painted-in button art and the dialog font for Gizli Resmi Tahmin Et.

Writes:
  img/buttons/yeni-resim.svg       Yeni Resim lettering (outlines, no font needed)
  img/buttons/yeni-resim-bg.svg    parchment patch that hides the red star
  img/buttons/resmi-goster.svg     Resmi Göster lettering (outlines, tilted)
  img/buttons/resmi-goster-bg.svg  blank gift tag that hides the painted one
  fonts/itim.woff2                 Itim subset (Latin + Turkish) for the dialog
  fonts/OFL.txt                    Itim's license

All SVG coordinates are stage pixels of the 1536x1024 background (img/arkaplan.jpg),
so each SVG's viewBox doubles as its placement box on the stage. After a change to
a box, copy the printed percentages into the .art-button--yeni / --resmi rules in
styles.css.

Setup (once):
  python -m pip install fonttools brotli uharfbuzz

Run from anywhere:
  python tools/make-buttons.py                 # downloads Itim from github.com/google/fonts
  python tools/make-buttons.py --font Itim-Regular.ttf --license OFL.txt   # use local copies

To move or re-letter a button, edit the constants in the "Yeni Resim" or
"Resmi Göster" section below and run the script again.
"""
import argparse
import hashlib
import math
import os
import shutil
import sys
import tempfile
import urllib.request

try:
    import uharfbuzz as hb
    from fontTools import subset
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
except ImportError:
    sys.exit('Missing packages. Run: python -m pip install fonttools brotli uharfbuzz')

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_URL = 'https://raw.githubusercontent.com/google/fonts/main/ofl/itim/Itim-Regular.ttf'
LICENSE_URL = 'https://raw.githubusercontent.com/google/fonts/main/ofl/itim/OFL.txt'
STAGE_W, STAGE_H = 1536, 1024


# --------------------------------------------------------------------- helpers

def fmt(v):
    """Compact number formatting for SVG output."""
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return '0' if s == '-0' else s


def fetch(url, cache_dir):
    path = os.path.join(cache_dir, os.path.basename(url))
    if not os.path.exists(path):
        print(f'Downloading {url}')
        with urllib.request.urlopen(url) as res, open(path, 'wb') as f:
            shutil.copyfileobj(res, f)
    return path


class Typesetter:
    """Shapes text with HarfBuzz (kerning included) and emits SVG outline paths."""

    def __init__(self, font_path):
        font_bytes = open(font_path, 'rb').read()
        self.tt = TTFont(font_path)
        self.glyphset = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.upm = self.tt['head'].unitsPerEm
        self.cap_h = getattr(self.tt['OS/2'], 'sCapHeight', 0) or int(self.upm * 0.7)
        self.hb_font = hb.Font(hb.Face(font_bytes))
        self.hb_font.scale = (self.upm, self.upm)

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb_font, buf, {'kern': True, 'liga': True})
        return buf.glyph_infos, buf.glyph_positions

    def width(self, text, size):
        _, pos = self.shape(text)
        return sum(p.x_advance for p in pos) * size / self.upm

    def path(self, lines, size, cx, cy, line_gap=1.0, angle=0.0):
        """Outline `lines`, each centered horizontally, with the block of cap heights
        centered on (cx, cy), rotated clockwise by `angle` degrees around that point."""
        s = size / self.upm
        lh = size * line_gap
        block = (len(lines) - 1) * lh + self.cap_h * s
        first_base = cy - block / 2 + self.cap_h * s
        pen = SVGPathPen(self.glyphset, ntos=fmt)
        a = math.radians(angle)
        ca, sa = math.cos(a), math.sin(a)
        for i, text in enumerate(lines):
            infos, pos = self.shape(text)
            x = -sum(p.x_advance for p in pos) * s / 2
            base = first_base + i * lh - cy  # relative to the center
            for info, p in zip(infos, pos):
                gx = x + p.x_offset * s
                gy = base - p.y_offset * s
                # Glyph point (X, Y), y up -> local (u, v) = (gx + s*X, gy - s*Y), y down
                # -> rotate by `angle` -> translate to (cx, cy).
                tx = gx * ca - gy * sa + cx
                ty = gx * sa + gy * ca + cy
                m = (s * ca, s * sa, s * sa, -s * ca, tx, ty)
                self.glyphset[self.order[info.codepoint]].draw(TransformPen(pen, m))
                x += p.x_advance * s
        return pen.getCommands()


def svg_doc(box, body, title):
    x0, y0, x1, y1 = box
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="{fmt(x0)} {fmt(y0)} {fmt(x1 - x0)} {fmt(y1 - y0)}" '
        f'width="{fmt(x1 - x0)}" height="{fmt(y1 - y0)}">\n'
        f'  <title>{title}</title>\n'
        f'{body}\n'
        '</svg>\n'
    )


def css_box(box):
    x0, y0, x1, y1 = box
    return (f'left: {x0 / STAGE_W * 100:.4f}%;  top: {y0 / STAGE_H * 100:.4f}%;  '
            f'width: {(x1 - x0) / STAGE_W * 100:.4f}%;  height: {(y1 - y0) / STAGE_H * 100:.4f}%;')


# ------------------------------------------------------------------ Yeni Resim

def yeni_resim(ts):
    # Painted star (with its side dashes): x 136-199, y 334-374, center (167, 354).
    # The ribbon tails end at about (127, 331) and (207, 330): keep the patch's top edge tight.
    cx, cy = 167, 356
    size = 36
    red = '#8a1e18'          # the painted star's red, a touch lifted for legibility
    half_w = max(ts.width('Yeni Resim', size) / 2 + 12, 75)
    box = (cx - half_w - 16, 322, cx + half_w + 16, 398)
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    fx0 = (cx - half_w - x0) / w
    fx1 = (cx + half_w - x0) / w
    vy = lambda y: (y - y0) / h          # noqa: E731
    # Vertical fade: transparent at 328, solid 333.5-378, transparent at 396.
    backing = f'''  <defs>
    <linearGradient id="paper" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#edcfad"/>
      <stop offset="1" stop-color="#f2d8ba"/>
    </linearGradient>
    <linearGradient id="fadeV" gradientUnits="objectBoundingBox" x1="0" y1="0" x2="0" y2="1">
      <stop offset="{fmt(vy(328))}" stop-color="#fff" stop-opacity="0"/>
      <stop offset="{fmt(vy(333.5))}" stop-color="#fff" stop-opacity="1"/>
      <stop offset="{fmt(vy(378))}" stop-color="#fff" stop-opacity="1"/>
      <stop offset="{fmt(vy(396))}" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="fadeH" gradientUnits="objectBoundingBox" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/>
      <stop offset="{fmt(fx0)}" stop-color="#fff" stop-opacity="1"/>
      <stop offset="{fmt(fx1)}" stop-color="#fff" stop-opacity="1"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <mask id="mv" maskUnits="userSpaceOnUse" x="{fmt(x0)}" y="{fmt(y0)}" width="{fmt(w)}" height="{fmt(h)}">
      <rect x="{fmt(x0)}" y="{fmt(y0)}" width="{fmt(w)}" height="{fmt(h)}" fill="url(#fadeV)"/>
    </mask>
    <mask id="mh" maskUnits="userSpaceOnUse" x="{fmt(x0)}" y="{fmt(y0)}" width="{fmt(w)}" height="{fmt(h)}">
      <rect x="{fmt(x0)}" y="{fmt(y0)}" width="{fmt(w)}" height="{fmt(h)}" fill="url(#fadeH)"/>
    </mask>
  </defs>
  <g mask="url(#mh)">
    <rect mask="url(#mv)" x="{fmt(x0)}" y="{fmt(y0)}" width="{fmt(w)}" height="{fmt(h)}" fill="url(#paper)"/>
  </g>'''
    lettering = f'  <path fill="{red}" d="{ts.path(["Yeni Resim"], size, cx, cy)}"/>'
    return box, {
        'yeni-resim-bg.svg': svg_doc(box, backing, 'Yeni Resim (backing)'),
        'yeni-resim.svg': svg_doc(box, lettering, 'Yeni Resim'),
    }


# ---------------------------------------------------------------- Resmi Göster

def resmi_goster(ts):
    # Painted tag corners (stage px), measured from the background, pushed out ~2px.
    tag = [(1369.5, 790.5), (1463, 801.5), (1479, 831), (1454.5, 969),
           (1323, 958.5), (1353, 806)]
    box = (1312, 780, 1490, 978)
    angle = 8.5              # the tag's clockwise tilt
    size = 40
    cx, cy = 1401, 884
    ink = '#21160d'          # the painted tag lettering
    hole = (1416.5, 812)
    pts = ' '.join(f'{fmt(x)},{fmt(y)}' for x, y in tag)
    backing = f'''  <defs>
    <linearGradient id="paper" gradientUnits="userSpaceOnUse" x1="1414" y1="796" x2="1392" y2="966">
      <stop offset="0" stop-color="#f3dfc9"/>
      <stop offset="0.6" stop-color="#f1dbc4"/>
      <stop offset="1" stop-color="#ebd2b6"/>
    </linearGradient>
    <filter id="aged" x="-5%" y="-5%" width="110%" height="110%">
      <feGaussianBlur stdDeviation="3"/>
    </filter>
    <clipPath id="tag"><polygon points="{pts}"/></clipPath>
  </defs>
  <polygon points="{pts}" fill="url(#paper)" stroke="#e7cdb0" stroke-width="1" stroke-linejoin="round"/>
  <g clip-path="url(#tag)">
    <polygon points="{pts}" fill="none" stroke="#c9a782" stroke-opacity="0.55" stroke-width="6" stroke-linejoin="round" filter="url(#aged)"/>
  </g>
  <path d="M1414.5 790 L1416 807" stroke="#a7843f" stroke-width="2.6" stroke-linecap="round"/>
  <circle cx="{hole[0]}" cy="{hole[1]}" r="5.2" fill="#6e2a1c"/>
  <circle cx="{hole[0]}" cy="{hole[1]}" r="3.1" fill="#2b0c07"/>'''
    lettering = (f'  <path fill="{ink}" d="'
                 f'{ts.path(["Resmi", "Göster"], size, cx, cy, line_gap=1.12, angle=angle)}"/>')
    return box, {
        'resmi-goster-bg.svg': svg_doc(box, backing, 'Resmi Göster (tag)'),
        'resmi-goster.svg': svg_doc(box, lettering, 'Resmi Göster'),
    }


# ------------------------------------------------------------------ dialog font

def write_dialog_font(font_path, license_path, fonts_dir):
    os.makedirs(fonts_dir, exist_ok=True)
    opts = subset.Options()
    opts.flavor = 'woff2'
    opts.layout_features = ['*']
    opts.name_IDs = ['*']
    opts.notdef_outline = True
    # Keep the source font's timestamp so reruns give byte-identical output.
    font = TTFont(font_path, recalcTimestamp=False)
    subsetter = subset.Subsetter(opts)
    # Basic Latin, Latin-1, Latin Extended-A (all Turkish letters), punctuation, lira sign.
    subsetter.populate(unicodes=list(range(0x20, 0x7F)) + list(range(0xA0, 0x180)) +
                       list(range(0x2010, 0x2027)) + [0x20BA])
    subsetter.subset(font)
    font.flavor = 'woff2'
    font.save(os.path.join(fonts_dir, 'itim.woff2'))
    shutil.copyfile(license_path, os.path.join(fonts_dir, 'OFL.txt'))


# ------------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--font', help='local Itim-Regular.ttf (default: download it)')
    ap.add_argument('--license', help="local copy of Itim's OFL.txt (default: download it)")
    ap.add_argument('--out', default=REPO, help='site root to write into (default: this repo)')
    args = ap.parse_args()

    cache = os.path.join(tempfile.gettempdir(), 'gizli-resim-font-cache')
    os.makedirs(cache, exist_ok=True)
    font_path = args.font or fetch(FONT_URL, cache)
    license_path = args.license or fetch(LICENSE_URL, cache)
    digest = hashlib.sha256(open(font_path, 'rb').read()).hexdigest()[:16]
    print(f'Font: {font_path} (sha256 {digest}...)')

    ts = Typesetter(font_path)
    out_dir = os.path.join(args.out, 'img', 'buttons')
    os.makedirs(out_dir, exist_ok=True)

    boxes = {}
    for label, make in (('.art-button--yeni ', yeni_resim), ('.art-button--resmi', resmi_goster)):
        box, files = make(ts)
        boxes[label] = box
        for name, doc in files.items():
            with open(os.path.join(out_dir, name), 'w', encoding='utf-8', newline='\n') as f:
                f.write(doc)
            print(f'Wrote img/buttons/{name}')

    write_dialog_font(font_path, license_path, os.path.join(args.out, 'fonts'))
    print('Wrote fonts/itim.woff2 and fonts/OFL.txt')

    print('\nPlacement for styles.css:')
    for label, box in boxes.items():
        print(f'  {label} {{ {css_box(box)} }}')


if __name__ == '__main__':
    main()
