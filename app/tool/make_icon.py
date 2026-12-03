"""Lumis app icon: the four-point star from lib/sparkle.dart (sparklePath) on night blue, with the same
three-layer glow and white-to-lavender gradient as the dark-mode logo. Renders 1024 px masters with Chrome."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT.mkdir(parents=True, exist_ok=True)


def star_d(plump=0.0):
    """sparklePath in a 100 x 100 box (same numbers as the Dart code)."""
    k1x, k1y = 52 + 6 * plump, 40 - 12 * plump
    k2x, k2y = 60 + 10 * plump, 48 - 6 * plump
    return (f"M50,4 C{k1x},{k1y} {k2x},{k2y} 96,50 "
            f"C{k2x},{100 - k2y} {k1x},{100 - k1y} 50,96 "
            f"C{100 - k1x},{100 - k1y} {100 - k2x},{100 - k2y} 4,50 "
            f"C{100 - k2x},{k2y} {100 - k1x},{k1y} 50,4 Z")


def star_group(size, glow_strength=0.8):
    """The star (box `size` in a 100-unit canvas, centered) with its glow. glow_strength ~ the app's breath."""
    off = (100 - size) / 2
    k = size / 100
    gs = 0.9 + 0.2 * glow_strength           # glowScale in the app
    ga = 0.3 + 0.7 * glow_strength           # glowAlpha in the app (dark palette)

    def glow(scale, plump, alpha, sigma, fid):
        return (f'<path d="{star_d(plump)}" fill="#D6D3FF" fill-opacity="{min(1, alpha * ga):.3f}" '
                f'transform="translate(50 50) scale({scale}) translate(-50 -50)" filter="url(#{fid})"/>')

    return f'''
  <g transform="translate({off} {off}) scale({k})">
    {glow(1.75 * gs, 0.25, 0.38, 6, 'b6')}
    {glow(1.3 * gs, 0.1, 0.6, 3, 'b3')}
    {glow(1.06, 0, 0.85, 1.4, 'b1')}
    <path d="{star_d()}" fill="url(#starfill)"/>
  </g>'''


DEFS = '''
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#1B1C42"/>
      <stop offset="1" stop-color="#0B0C1C"/>
    </linearGradient>
    <radialGradient id="halo" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#5A54E0" stop-opacity="0.55"/>
      <stop offset="0.55" stop-color="#4C46D1" stop-opacity="0.16"/>
      <stop offset="1" stop-color="#4C46D1" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="starfill" gradientUnits="userSpaceOnUse" x1="0" y1="50" x2="100" y2="50">
      <stop offset="0.3" stop-color="#FFFFFF"/>
      <stop offset="0.8" stop-color="#B9B5FF"/>
    </linearGradient>
    <filter id="b6" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="6"/></filter>
    <filter id="b3" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3"/></filter>
    <filter id="b1" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="1.4"/></filter>
  </defs>'''


def background():
    return ('<rect width="100" height="100" fill="url(#bg)"/>'
            '<circle cx="50" cy="50" r="46" fill="url(#halo)"/>')


def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="1024" height="1024">{DEFS}'
            f'{body}</svg>')


ICONS = {
    # iOS and the full Android legacy icon: square, the system rounds the corners
    'icon_full.png': svg(background() + star_group(66)),
    # Android adaptive icon (108 dp, the inner 66 dp is always visible): star layer and background layer
    'adaptive_foreground.png': svg(star_group(44)),
    'adaptive_background.png': svg(background()),
}

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 1024, 'height': 1024}, device_scale_factor=1)
    for name, s in ICONS.items():
        pg.set_content(f'<html><body style="margin:0;background:transparent">{s}</body></html>')
        pg.wait_for_timeout(200)
        pg.screenshot(path=str(OUT / name), omit_background=True,
                      clip={'x': 0, 'y': 0, 'width': 1024, 'height': 1024})
        (OUT / (name[:-4] + '.svg')).write_text(s)
    b.close()
print('rendered', list(ICONS))
