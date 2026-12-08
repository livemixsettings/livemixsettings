"""Build-time high-pass (low cut) illustrations (inline SVG) for Starting Points cards.
Reuses eqviz's RBJ biquad HPF (12 dB/oct, Q 0.707) and per-console palettes."""
import math, re, html
from eqviz import STYLES, FAMILY, biquad, mag_db, parse_freq, fmt_hz
e = html.escape
FMIN, FMAX, DTOP, DBOT = 20.0, 2000.0, 6.0, -36.0

def render(card, mixer_slug):
    txt = (card.get('hpf') or {}).get('freq') or ''
    if not re.search(r'\d', txt) or re.match(r'\s*(no|off|none)\b', txt, re.I): return ''
    fc, ranged = parse_freq(txt)
    pinned = (card.get('hpf') or {}).get('graph_hz')  # optional single number to plot when the text gives a range plus a start value
    if pinned: fc = float(pinned)
    if not fc: return ''
    # Split alternatives on commas. On the X32, don't also split on '/', so a
    # parenthetical like (solo/duo) stays intact in the caption.
    parts = re.split(r',' if mixer_slug in ('x32', 'xr18', 'avantis') else r',|/', txt)
    alt = parts[1].strip() if len(parts) > 1 else ''
    first = parts[0].split('(')[0].strip()
    fam = FAMILY.get(mixer_slug, 'x32'); st = STYLES[fam]
    coefs = biquad('hpf', fc, 0, 0.7071, st['fs'])
    W, H = 420, 300
    L, R, T, B = 50, 18, 40, 36
    PW, PH = W - L - R, H - T - B
    lf0, lf1 = math.log10(FMIN), math.log10(FMAX)
    def X(f): return L + (math.log10(f) - lf0) / (lf1 - lf0) * PW
    def Y(d): return T + (DTOP - max(DBOT, min(DTOP, d))) / (DTOP - DBOT) * PH
    title = (card.get('hpf') or {}).get('graph_title') or {'x32': 'LOW CUT', 'xair': 'Low Cut', 'avantis': 'HPF'}[fam]
    o = [f'<svg class="compviz hpfviz" viewBox="0 0 {W} {H}" role="img" aria-label="High-pass filter illustration" xmlns="http://www.w3.org/2000/svg" font-family=\'{st["font"]}\'>',
         f'<rect width="{W}" height="{H}" rx="10" fill="{st["bg"]}"/>',
         f'<rect x="{L}" y="{T}" width="{PW}" height="{PH}" fill="{st["plot"]}"/>',
         f'<rect x="{L}" y="{T}" width="{X(fc)-L:.1f}" height="{PH}" fill="{st["lccol"]}" opacity="0.10"/>',
         f'<text x="{L}" y="25" font-size="15" font-weight="700" fill="{st["titlecol"]}" letter-spacing="{1 if fam=="x32" else 0}">{title}</text>']
    # XR18: don't label the Low Cut drawing with a 12 dB/oct slope. Leave the rest of the drawing alone.
    if mixer_slug != 'xr18':
        o.append(f'<text x="{L+PW}" y="25" font-size="13" fill="{st["label"]}" text-anchor="end">12 dB/oct</text>')
    minors = [f * m for f in (10, 100, 1000) for m in range(2, 10)] + [100, 1000]
    for f in minors:
        if FMIN <= f <= FMAX:
            o.append(f'<line x1="{X(f):.1f}" y1="{T}" x2="{X(f):.1f}" y2="{T+PH}" stroke="{st["grid"] if f in (20,50,100,200,500,1000,2000) else st["minor"]}"/>')
    for d in range(-36, 7, 6):
        o.append(f'<line x1="{L}" y1="{Y(d):.1f}" x2="{L+PW}" y2="{Y(d):.1f}" stroke="{st["zero"] if d == 0 else st["grid"] if d % 12 == 0 else st["minor"]}"/>')
    for d in (0, -12, -24, -36):
        o.append(f'<text x="{L-7}" y="{Y(d)+5:.1f}" font-size="13" fill="{st["label"]}" text-anchor="end">{d}</text>')
    for f, lab in ((20, '20'), (50, '50'), (100, '100'), (200, '200'), (500, '500'), (1000, '1k'), (2000, '2k')):
        o.append(f'<text x="{X(f):.1f}" y="{T+PH+18}" font-size="13" fill="{st["label"]}" text-anchor="{"start" if f==20 else "end" if f==2000 else "middle"}">{lab}</text>')
    o.append(f'<text x="{L+PW/2:.1f}" y="{H-3}" font-size="12" fill="{st["label"]}" text-anchor="middle">Hz</text>')
    o.append(f'<text x="13" y="{T+PH/2:.1f}" font-size="12" fill="{st["label"]}" text-anchor="middle" transform="rotate(-90 13 {T+PH/2:.1f})">dB</text>')
    n = 160
    pts = [(X(f), Y(mag_db(coefs, f, st['fs']))) for f in (FMIN * (FMAX / FMIN) ** (i / n) for i in range(n + 1))]
    path = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    if fam in ('x32', 'xair'):
        o.append(f'<path d="{path} L{X(FMAX):.1f},{Y(DBOT):.1f} L{X(FMIN):.1f},{Y(DBOT):.1f} Z" fill="{st["fill"]}"/>')
    o.append(f'<path d="{path}" fill="none" stroke="{st["curve"]}" stroke-width="3" stroke-linejoin="round"/>')
    o.append(f'<line x1="{X(fc):.1f}" y1="{T}" x2="{X(fc):.1f}" y2="{T+PH}" stroke="{st["lccol"]}" stroke-width="1.2" stroke-dasharray="3 4" opacity="0.8"/>')
    kx, ky = X(fc), Y(mag_db(coefs, fc, st['fs']))
    if st['handle'] == 'square':
        o.append(f'<rect x="{kx-8:.1f}" y="{ky-8:.1f}" width="16" height="16" rx="2" fill="{st["curve"]}" stroke="#000" stroke-width="1.5"/>')
    elif st['handle'] == 'circle':
        o.append(f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="8" fill="{st["lccol"]}" stroke="#fff" stroke-width="1.8"/>')
    else:
        o.append(f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="12" fill="{st["lccol"]}" fill-opacity="0.25"/><circle cx="{kx:.1f}" cy="{ky:.1f}" r="7" fill="{st["lccol"]}"/>')
    o.append(f'<text x="{kx+12:.1f}" y="{ky+28:.1f}" font-size="15" font-weight="700" fill="{st["lccol"]}">{e(fmt_hz(fc))}</text>')
    o.append('</svg>')
    notes = [f'Illustration in the style of the {e(st["desk"])} low cut / HPF, not a screenshot.', 'Drawn at 12 dB/oct; the shaded area is what gets cut.']
    # XR18: don't claim a 12 dB/oct slope in the Low Cut caption.
    if mixer_slug == 'xr18':
        notes[1] = 'Illustration only.'
    if pinned: notes.append(f'Drawn at {e(fmt_hz(fc))}, the card\'s suggested starting point.')
    elif ranged: notes.append(f'Drawn at {e(fmt_hz(fc))}, the middle of the card\'s {e(first)}.')
    if alt: notes.append(f'The card also lists {e(alt)}.')
    return f'<figure class="compfig hpffig hpf-{fam}">{"".join(o)}<p class="eqcap">{" ".join(notes)}</p></figure>'
