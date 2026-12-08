"""Build-time compressor transfer-curve illustrations (inline SVG) for Starting Points cards.
Static (steady-state) curve: hard knee, no makeup gain. Uses the desk palettes from eqviz.STYLES."""
import re, html
from eqviz import STYLES, FAMILY
e = html.escape
PEAK = -6.0          # example peak level (dBFS) used to place the illustrative threshold
LO = -40.0           # axis range: -40..0 dB in and out

def parse_ratio(s):
    if not s or re.fullmatch(r'\s*(none|off|no|-)?\s*', s, re.I): return None, False, False
    nums = re.findall(r'(\d+(?:\.\d+)?)\s*:\s*1', s)
    if not nums: return None, False, False
    optional = bool(re.search(r'\bnone\b|\boff\b|optional', s, re.I))
    return float(nums[0]), len(nums) > 1, optional

def parse_gr(s):
    nums = [float(x) for x in re.findall(r'\d+(?:\.\d+)?', (s or '').split('(')[0])][:2]
    return (sum(nums) / len(nums)) if nums else None

def out_level(x, t, r):
    return x if x <= t else t + (x - t) / r

def render(card, mixer_slug):
    co = card.get('comp') or {}
    ratio, ranged, optional = parse_ratio(co.get('ratio', ''))
    if not ratio or ratio <= 1: return ''
    gr = parse_gr(co.get('gr', ''))
    if not gr: gr = 3.0
    gr = max(gr, 1.0)
    thr = PEAK - gr / (1 - 1 / ratio)
    thr = round(thr * 2) / 2
    gr_at_peak = (PEAK - thr) * (1 - 1 / ratio)
    fam = FAMILY.get(mixer_slug, 'x32'); st = STYLES[fam]
    W, H = 420, 400
    L, R, T, B = 50, 18, 40, 40
    PW, PH = W - L - R, H - T - B
    def X(db): return L + (db - LO) / (0 - LO) * PW
    def Y(db): return T + (0 - max(LO, min(0, db))) / (0 - LO) * PH
    o = [f'<svg class="compviz" viewBox="0 0 {W} {H}" role="img" aria-label="Compressor transfer curve illustration" xmlns="http://www.w3.org/2000/svg" font-family=\'{st["font"]}\'>',
         f'<rect width="{W}" height="{H}" rx="10" fill="{st["bg"]}"/>',
         f'<rect x="{L}" y="{T}" width="{PW}" height="{PH}" fill="{st["plot"]}"/>',
         f'<text x="{L}" y="25" font-size="15" font-weight="700" fill="{st["titlecol"]}" letter-spacing="{1 if fam=="x32" else 0}">{"DYNAMICS · COMP" if fam=="x32" else "Compressor" if fam=="xair" else "Compressor"}</text>',
         f'<text x="{L+PW}" y="25" font-size="14" font-weight="700" fill="{st["curve"]}" text-anchor="end">{ratio:g}:1</text>']
    for d in range(-40, 1, 5):
        col = st['grid'] if d % 10 == 0 else st['minor']
        o.append(f'<line x1="{X(d):.1f}" y1="{T}" x2="{X(d):.1f}" y2="{T+PH}" stroke="{col}"/>')
        o.append(f'<line x1="{L}" y1="{Y(d):.1f}" x2="{L+PW}" y2="{Y(d):.1f}" stroke="{col}"/>')
    for d in range(-40, 1, 10):
        o.append(f'<text x="{X(d):.1f}" y="{T+PH+18}" font-size="14" fill="{st["label"]}" text-anchor="{"start" if d==-40 else "end" if d==0 else "middle"}">{d}</text>')
        o.append(f'<text x="{L-7}" y="{Y(d)+5:.1f}" font-size="14" fill="{st["label"]}" text-anchor="end">{d}</text>')
    o.append(f'<text x="{L+PW/2:.1f}" y="{H-5}" font-size="13" fill="{st["label"]}" text-anchor="middle">Input level (dB)</text>')
    o.append(f'<text x="13" y="{T+PH/2:.1f}" font-size="13" fill="{st["label"]}" text-anchor="middle" transform="rotate(-90 13 {T+PH/2:.1f})">Output level (dB)</text>')
    # 1:1 reference
    o.append(f'<line x1="{X(LO):.1f}" y1="{Y(LO):.1f}" x2="{X(0):.1f}" y2="{Y(0):.1f}" stroke="{st["zero"]}" stroke-width="1.5" stroke-dasharray="6 5"/>')
    import math
    ang = math.degrees(math.atan2(Y(0) - Y(LO), X(0) - X(LO)))
    lx, ly = X(-33), Y(-33) - 8
    o.append(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="13" fill="{st["label"]}" transform="rotate({ang:.1f} {lx:.1f} {ly:.1f})">1:1 = no compression</text>')
    # threshold line
    o.append(f'<line x1="{X(thr):.1f}" y1="{T}" x2="{X(thr):.1f}" y2="{T+PH}" stroke="{st["lccol"]}" stroke-width="1.2" stroke-dasharray="3 4" opacity="0.8"/>')
    # curve (+ fill under it for the Behringer looks)
    pts = [(X(x), Y(out_level(x, thr, ratio))) for x in (LO, thr, 0)]
    path = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    if fam in ('x32', 'xair'):
        o.append(f'<path d="{path} L{X(0):.1f},{Y(LO):.1f} L{X(LO):.1f},{Y(LO):.1f} Z" fill="{st["fill"]}"/>')
    o.append(f'<path d="{path}" fill="none" stroke="{st["curve"]}" stroke-width="3" stroke-linejoin="round"/>')
    # gain reduction bracket at the example peak
    yi, yo = Y(PEAK), Y(out_level(PEAK, thr, ratio))
    o.append(f'<line x1="{X(PEAK):.1f}" y1="{yi:.1f}" x2="{X(PEAK):.1f}" y2="{yo:.1f}" stroke="{st["titlecol"]}" stroke-width="2"/>')
    o.append(f'<circle cx="{X(PEAK):.1f}" cy="{yi:.1f}" r="3" fill="{st["titlecol"]}"/><circle cx="{X(PEAK):.1f}" cy="{yo:.1f}" r="3" fill="{st["titlecol"]}"/>')
    gx = X(PEAK) - 12
    o.append(f'<line x1="{gx+4:.1f}" y1="{T+22:.1f}" x2="{X(PEAK)-2:.1f}" y2="{(yi+yo)/2:.1f}" stroke="{st["titlecol"]}" stroke-width="1" opacity="0.6"/>')
    o.append(f'<text x="{gx:.1f}" y="{T+20:.1f}" font-size="14.5" font-weight="700" fill="{st["titlecol"]}" text-anchor="end">−{gr_at_peak:.1f} dB gain reduction</text>')
    o.append(f'<text x="{gx:.1f}" y="{T+36:.1f}" font-size="12.5" fill="{st["label"]}" text-anchor="end">on a −6 dB peak</text>')
    # knee / threshold point
    kx, ky = X(thr), Y(thr)
    if st['handle'] == 'square':
        o.append(f'<rect x="{kx-8:.1f}" y="{ky-8:.1f}" width="16" height="16" rx="2" fill="{st["curve"]}" stroke="#000" stroke-width="1.5"/>')
    elif st['handle'] == 'circle':
        o.append(f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="8" fill="{st["curve"]}" stroke="#fff" stroke-width="1.8"/>')
    else:
        o.append(f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="12" fill="{st["curve"]}" fill-opacity="0.25"/><circle cx="{kx:.1f}" cy="{ky:.1f}" r="7" fill="{st["curve"]}"/>')
    tx = kx - 8
    o.append(f'<text x="{tx:.1f}" y="{T+PH-30:.1f}" font-size="14.5" font-weight="700" fill="{st["lccol"]}" text-anchor="end">Threshold {thr:g} dB</text>')
    o.append(f'<text x="{tx:.1f}" y="{T+PH-14:.1f}" font-size="12.5" fill="{st["label"]}" text-anchor="end">example, set by ear</text>')
    o.append('</svg>')
    timing = []
    if co.get('attack'): timing.append(f'<span><b>Attack</b> {e(co["attack"])}</span>')
    if co.get('release'): timing.append(f'<span><b>Release</b> {e(co["release"])}</span>')
    notes = [f'Illustration in the style of the {e(st["desk"])} compressor screen, not a screenshot.',
             f'The threshold is an example only: it is set so a −6 dB peak gets about {gr:g} dB of gain reduction, the middle of the card\'s target. Set yours by ear while watching the gain reduction (GR) meter.',
             'Drawn hard-knee with no makeup gain. Attack and release shape timing and don\'t change this curve.']
    if ranged: notes.insert(1, f'The card gives a ratio range ({e(co["ratio"])}); the graph shows the first value, {ratio:g}:1.')
    if optional: notes.insert(1, f'Compression is optional here ({e(co["ratio"])}); the graph shows {ratio:g}:1 in case you use it.')
    return (f'<figure class="compfig comp-{fam}">{"".join(o)}<p class="comptiming">{" &middot; ".join(timing)} <span class="muted">(timing, not shown on graph)</span></p>'
            f'<p class="eqcap">{" ".join(notes)}</p></figure>')
