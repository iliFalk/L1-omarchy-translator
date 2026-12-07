#!/usr/bin/env python3
"""Rasterise icon.svg into the two inks the plugin needs.

The omarchy bar draws an icon-font glyph or an image, never an SVG of the
plugin's own, so the mark ships as a PNG. A monochrome mark needs one file per
ink: light ink for a dark bar, dark ink for a light one. Both come from
`icon.svg`, the source of truth beside them.

The PNG is cropped to the ink: the source keeps its own square viewBox with
generous margins, and an image is drawn at its ink size in the bar. So the
viewBox is narrowed to the measured ink box here, and the mark is fitted into
the canvas at FIT of its side.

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
SOURCE = REPO / 'icon.svg'
SIZE = 512
FIT = 0.96
INKS = (('icon-on-dark.png', '#f5f5f5'), ('icon-on-light.png', '#101315'))
# The ink box inside the source's 1024 viewBox, measured from a render of
# icon.svg (2x the 512 px render's alpha bounding box 43,55 461x396... see repo
# history). Re-measure with scripts/make-icon.py --measure after editing paths.
INK_BOX = (86, 110, 836, 792)

PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><style>
html, body {{ margin: 0; padding: 0; background: transparent; }}
svg {{ display: block; width: {size}px; height: {size}px; }}
</style></head><body>{svg}</body></html>
"""


def tint(source, ink):
    return re.sub(r'fill="#[0-9a-fA-F]+"', 'fill="%s"' % ink, source)


def tight(svg_text):
    """Narrow the viewBox to the ink, plus a hair, and keep the aspect ratio."""
    x, y, w, h = INK_BOX
    side = max(w, h) * 1.04
    view = '%.1f %.1f %.1f %.1f' % (x - (side - w) / 2, y - (side - h) / 2, side, side)
    svg = re.sub(r'viewBox="[^"]*"', 'viewBox="%s"' % view, svg_text, count=1)
    svg = re.sub(r'<svg([^>]*)>', r'<svg\1 preserveAspectRatio="xMidYMid meet">', svg, count=1)
    return svg


def rasterise(svg_text, path):
    page = PAGE.format(size=SIZE, svg=svg_text)
    with tempfile.TemporaryDirectory(dir=str(REPO)) as work:
        html = Path(work) / 'mark.html'
        html.write_text(page, encoding='utf-8')
        svg_file = Path(work) / 'mark.svg'
        svg_file.write_text(svg_text, encoding='utf-8')
        rsvg = shutil.which('rsvg-convert')
        if rsvg:
            subprocess.run([rsvg, '-w', str(SIZE), '-h', str(SIZE), '-o', str(path), str(svg_file)],
                           check=True)
            return 'rsvg-convert'
        chromium = shutil.which('chromium') or shutil.which('chromium-browser')
        if chromium:
            subprocess.run([chromium, '--headless', '--disable-gpu', '--hide-scrollbars',
                            '--default-background-color=00000000',
                            '--window-size=%d,%d' % (SIZE, SIZE),
                            '--screenshot=%s' % path, html.as_uri()],
                           check=True, capture_output=True)
            return 'chromium'
    raise SystemExit('No rasteriser: install librsvg (rsvg-convert) or chromium.')


def main():
    source = SOURCE.read_text(encoding='utf-8')
    for name, ink in INKS:
        target = REPO / name
        tool = rasterise(tight(tint(source, ink)), target)
        print('%-20s %s  %d px  %s' % (name, ink, SIZE, tool))
    return 0


if __name__ == '__main__':
    sys.exit(main())
