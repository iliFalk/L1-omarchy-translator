#!/usr/bin/env python3
"""Rasterise l1-icon.svg into the two inks the plugin needs.

The omarchy bar draws an icon-font glyph or an image, never an SVG of the
plugin's own, so the mark ships as a PNG. A monochrome mark needs one file per
ink: light ink for a dark bar, dark ink for a light one. Both come from
`l1-icon.svg`, the source of truth beside them.

The PNG is cropped to the ink, not to the source's square viewBox: the bar draws
an image at its ink size, so a margin baked into the file would shrink the mark
twice. The crop keeps the mark's aspect ratio, and the widget sizes its box from
that ratio (`Model.markAspect`). `l1-icon-light.png` carries light ink for a dark
bar, `l1-icon-dark.png` dark ink for a light one.

    /usr/bin/python3 scripts/make-icon.py

Needs Chromium (headless screenshot, already present on Omarchy) or
`rsvg-convert`.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SOURCE = REPO / 'l1-icon.svg'
WIDTH = 512
# The ink box inside the source's 1024 viewBox, measured from a render of
# l1-icon.svg (the alpha bounding box, in source units). Re-measure after editing
# paths: render the SVG at 512 px and double the box that the alpha channel gives.
INK_BOX = (131, 180, 762, 645)
PAD = 0.02
# light ink is what a dark bar shows, dark ink what a light bar shows
INKS = (('l1-icon-light.png', '#f5f5f5'), ('l1-icon-dark.png', '#101315'))

PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><style>
html, body {{ margin: 0; padding: 0; background: transparent; }}
svg {{ display: block; width: {width}px; height: {height}px; }}
</style></head><body>{svg}</body></html>
"""


def tint(source, ink):
    return re.sub(r'fill="#[0-9a-fA-F]+"', 'fill="%s"' % ink, source)


def ink_height():
    return int(round(WIDTH * INK_BOX[3] / INK_BOX[2]))


def crop_to_ink(svg_text):
    """Narrow the viewBox to the ink, with a hair of padding on each side."""
    x, y, w, h = INK_BOX
    view = '%.1f %.1f %.1f %.1f' % (x - w * PAD, y - h * PAD, w * (1 + 2 * PAD), h * (1 + 2 * PAD))
    svg = re.sub(r'viewBox="[^"]*"', 'viewBox="%s"' % view, svg_text, count=1)
    svg = re.sub(r'width="\d+" height="\d+"',
                 'width="%d" height="%d"' % (WIDTH, ink_height()), svg, count=1)
    return svg


def rasterise(svg_text, path):
    height = ink_height()
    page = PAGE.format(width=WIDTH, height=height, svg=svg_text)
    with tempfile.TemporaryDirectory(dir=str(REPO)) as work:
        html = Path(work) / 'mark.html'
        html.write_text(page, encoding='utf-8')
        svg_file = Path(work) / 'mark.svg'
        svg_file.write_text(svg_text, encoding='utf-8')
        rsvg = shutil.which('rsvg-convert')
        if rsvg:
            subprocess.run([rsvg, '-w', str(WIDTH), '-h', str(height), '-o', str(path),
                            str(svg_file)], check=True)
            return 'rsvg-convert'
        chromium = shutil.which('chromium') or shutil.which('chromium-browser')
        if chromium:
            subprocess.run([chromium, '--headless', '--disable-gpu', '--hide-scrollbars',
                            '--default-background-color=00000000',
                            '--window-size=%d,%d' % (WIDTH, height),
                            '--screenshot=%s' % path, html.as_uri()],
                           check=True, capture_output=True)
            return 'chromium'
    raise SystemExit('No rasteriser: install librsvg (rsvg-convert) or chromium.')


def main():
    source = SOURCE.read_text(encoding='utf-8')
    for name, ink in INKS:
        target = REPO / name
        tool = rasterise(crop_to_ink(tint(source, ink)), target)
        print('%-20s %s  %dx%d  aspect %.3f  %s'
              % (name, ink, WIDTH, ink_height(), INK_BOX[2] / INK_BOX[3], tool))
    return 0


if __name__ == '__main__':
    sys.exit(main())
