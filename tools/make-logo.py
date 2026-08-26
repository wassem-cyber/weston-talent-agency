"""Regenerate Weston Talent Agency logo set from Instrument Serif.

The marks are outlined vector paths, not live text, so they render identically
everywhere and depend on no webfont. To rebuild them (after a name change, say):

    pip install fonttools
    curl -o /tmp/InstrumentSerif.ttf \
      "https://fonts.gstatic.com/s/instrumentserif/v5/jizBRFtNs2ka5fXjeivQ4LroWlx-2zI.ttf"
    python3 agency/tools/make-logo.py

Then re-inline the fragments it writes to /tmp/frag_*.txt into the page headers
and footers, and regenerate the colour variants in assets/logo/.
"""
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform

F = TTFont('/tmp/InstrumentSerif.ttf')
UPEM = F['head'].unitsPerEm
GS = F.getGlyphSet()
CMAP = F.getBestCmap()
HMTX = F['hmtx']

def gname(ch):
    return CMAP[ord(ch)]

def line_width(text, size, tracking):
    """Advance width of text at `size` with `tracking` (in size units) between chars."""
    w = sum(HMTX[gname(c)][0] for c in text) * size / UPEM
    return w + tracking * (len(text) - 1)

def line_paths(text, size, tracking, x, y):
    """Return one SVG path `d` for the whole line, baseline at y, starting at x."""
    pen_out = []
    cursor = x
    for ch in text:
        g = gname(ch)
        sp = SVGPathPen(GS)
        # flip Y (font up-is-positive -> SVG down-is-positive) and scale to `size`
        t = Transform(size / UPEM, 0, 0, -size / UPEM, cursor, y)
        GS[g].draw(TransformPen(sp, t))
        d = sp.getCommands()
        if d:
            pen_out.append(d)
        cursor += HMTX[g][0] * size / UPEM + tracking
    return ' '.join(pen_out), cursor - tracking - x

def track_to_width(text, size, target):
    """Tracking needed to stretch `text` to exactly `target` width."""
    natural = line_width(text, size, 0)
    return (target - natural) / (len(text) - 1)

def cap_height(size):
    return F['OS/2'].sCapHeight * size / UPEM


# ── 1. Horizontal wordmark: WESTON TALENT AGENCY, single line, tracked ──
SIZE = 100
TRACK = SIZE * 0.055
text = 'WESTON TALENT AGENCY'
d, w = line_paths(text, SIZE, TRACK, 0, 0)
ch = cap_height(SIZE)
pad = SIZE * 0.06
vb_w, vb_h = w + pad * 2, ch + pad * 2
# shift so the cap-height box sits inside the viewBox
d_shift, _ = line_paths(text, SIZE, TRACK, pad, ch + pad)
open('/home/user/sensible-commerce-wholesale-website/agency/assets/logo-wordmark.svg', 'w').write(
f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vb_w:.1f} {vb_h:.1f}" role="img" aria-label="Weston Talent Agency">
  <title>Weston Talent Agency</title>
  <path fill="currentColor" d="{d_shift}"/>
</svg>
''')
print(f'wordmark  viewBox 0 0 {vb_w:.1f} {vb_h:.1f}  ratio {vb_w/vb_h:.2f}')

# ── 2. Stacked plaque mark: WESTON over TALENT / AGENCY, all lines to one measure ──
BIG = 100
W = line_width('WESTON', BIG, 0)          # the surname sets the measure
SMALL = BIG * 0.36
gap_1 = BIG * 0.30                        # WESTON -> TALENT
gap_2 = BIG * 0.26                        # TALENT -> AGENCY
pad_s = BIG * 0.10

paths = []
y = pad_s + cap_height(BIG)
d1, _ = line_paths('WESTON', BIG, 0.0, pad_s, y)
paths.append(d1)
y += gap_1 + cap_height(SMALL)
d2, _ = line_paths('TALENT', SMALL, track_to_width('TALENT', SMALL, W), pad_s, y)
paths.append(d2)
y += gap_2 + cap_height(SMALL)
d3, _ = line_paths('AGENCY', SMALL, track_to_width('AGENCY', SMALL, W), pad_s, y)
paths.append(d3)

sw, sh = W + pad_s * 2, y + pad_s
open('/home/user/sensible-commerce-wholesale-website/agency/assets/logo-stacked.svg', 'w').write(
f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {sw:.1f} {sh:.1f}" role="img" aria-label="Weston Talent Agency">
  <title>Weston Talent Agency</title>
  <g fill="currentColor">
    <path d="{paths[0]}"/>
    <path d="{paths[1]}"/>
    <path d="{paths[2]}"/>
  </g>
</svg>
''')
print(f'stacked   viewBox 0 0 {sw:.1f} {sh:.1f}')

# ── 3. Monogram M, centred on its own cap-height box ──
MS = 100
dm, wm = line_paths('W', MS, 0, 0, 0)
mch = cap_height(MS)
box = mch * 1.52                     # tight plaque: the M should fill it, not float
dm_c, _ = line_paths('W', MS, 0, (box - wm) / 2, (box + mch) / 2)
open('/home/user/sensible-commerce-wholesale-website/agency/assets/logo-monogram.svg', 'w').write(
f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {box:.1f} {box:.1f}" role="img" aria-label="Weston Talent Agency">
  <title>Weston Talent Agency</title>
  <rect x="0.5" y="0.5" width="{box-1:.1f}" height="{box-1:.1f}" fill="none" stroke="currentColor" stroke-width="{box*0.024:.2f}"/>
  <path fill="currentColor" d="{dm_c}"/>
</svg>
''')
print(f'monogram  box {box:.1f}  M width {wm:.1f}')

# ── 4. Favicon: ink plaque, paper M, no font dependency ──
fs = 64
dm_f, wmf = line_paths('W', 56, 0, 0, 0)
mchf = cap_height(56)
dm_f, _ = line_paths('W', 56, 0, (fs - wmf) / 2, (fs + mchf) / 2)
open('/home/user/sensible-commerce-wholesale-website/agency/assets/favicon.svg', 'w').write(
f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" fill="#0b0b0c"/>
  <path fill="#f7f5f1" d="{dm_f}"/>
</svg>
''')
print('favicon   written')

# emit the inline header lockup fragment for the HTML pages
inline_word = f'<svg class="wordmark-svg" viewBox="0 0 {vb_w:.1f} {vb_h:.1f}" aria-hidden="true" focusable="false"><path fill="currentColor" d="{d_shift}"/></svg>'
inline_mono = f'<svg class="monogram-svg" viewBox="0 0 {box:.1f} {box:.1f}" aria-hidden="true" focusable="false"><rect x="0.5" y="0.5" width="{box-1:.1f}" height="{box-1:.1f}" fill="none" stroke="currentColor" stroke-width="{box*0.024:.2f}"/><path fill="currentColor" d="{dm_c}"/></svg>'
inline_stack = f'<svg class="stacked-svg" viewBox="0 0 {sw:.1f} {sh:.1f}" role="img" aria-label="Weston Talent Agency"><g fill="currentColor"><path d="{paths[0]}"/><path d="{paths[1]}"/><path d="{paths[2]}"/></g></svg>'
open('/tmp/frag_word.txt','w').write(inline_word)
open('/tmp/frag_mono.txt','w').write(inline_mono)
open('/tmp/frag_stack.txt','w').write(inline_stack)
print('fragments written')
