"""Build-time gate transfer-curve illustrations (inline SVG) for Starting Points cards.
Static curve: 1:1 above threshold, a drop of `range_db` below it. Uses the console palettes from eqviz.STYLES.
Numbers come from the gate block of data/sources/*.json (threshold_db, threshold_example, range_db)."""
import re, html, math
from eqviz import STYLES, FAMILY
e = html.escape
LO = -60.0

def _range_from_text(s):
    nums = [float(x) for x in re.findall(r'\d+(?:\.\d+)?', (s or '').split('(')[0])][:2]
    return sum(nums) / len(nums) if nums else None

def render(card, mixer_slug):
    g = card.get('gate') or {}
    use = g.get('use', '')
    if not use or re.match(r'\s*no\b', use, re.I): return ''
    thr = g.get('threshold_db'); rng = g.get('range_db') or _range_from_text(g.get('range'))
    if thr is None or not rng: return ''
    thr_ex = g.get('threshold_example', True)
    fam = FAMILY.get(mixer_slug, 'x32'); st = STYLES[fam]
    W, H = 420, 400
    L, R, T, B = 50, 18, 40, 40
    PW, PH = W - L - R, H - T - B
    def X(db): return L + (db - LO) / (0 - LO) * PW
    def Y(db): return T + (0 - max(LO, min(0, db))) / (0 - LO) * PH
    title = 'GATE' if fam == 'x32' else 'Gate'
    o = [f'<svg class="compviz gateviz" viewBox="0 0 {W} {H}" role="img" aria-label="Gate transfer curve illustration" xmlns="http://www.w3.org/2000/svg" font-family=\'{st["font"]}\'>',
         f'<rect width="{W}" height="{H}" rx="10" fill="{st["bg"]}"/>',
         f'<rect x="{L}" y="{T}" width="{PW}" height="{PH}" fill="{st["plot"]}"/>',
         f'<text x="{L}" y="25" font-size="15" font-weight="700" fill="{st["titlecol"]}" letter-spacing="{1 if fam=="x32" else 0}">{title}</text>']
    for d in range(-60, 1, 5):
        col = st['grid'] if d % 10 == 0 else st['minor']
        o.append(f'<line x1="{X(d):.1f}" y1="{T}" x2="{X(d):.1f}" y2="{T+PH}" stroke="{col}"/>')
        o.append(f'<line x1="{L}" y1="{Y(d):.1f}" x2="{L+PW}" y2="{Y(d):.1f}" stroke="{col}"/>')
    for d in range(-60, 1, 10):
        o.append(f'<text x="{X(d):.1f}" y="{T+PH+18}" font-size="14" fill="{st["label"]}" text-anchor="{"start" if d==-60 else "end" if d==0 else "middle"}">{d}</text>')
        o.append(f'<text x="{L-7}" y="{Y(d)+5:.1f}" font-size="14" fill="{st["label"]}" text-anchor="end">{d}</text>')
    o.append(f'<text x="{L+PW/2:.1f}" y="{H-5}" font-size="13" fill="{st["label"]}" text-anchor="middle">Input level (dB)</text>')
    o.append(f'<text x="13" y="{T+PH/2:.1f}" font-size="13" fill="{st["label"]}" text-anchor="middle" transform="rotate(-90 13 {T+PH/2:.1f})">Output level (dB)</text>')
    # 1:1 reference (shows through below the threshold, where the gate pulls the level down)
    o.append(f'<line x1="{X(LO):.1f}" y1="{Y(LO):.1f}" x2="{X(0):.1f}" y2="{Y(0):.1f}" stroke="{st["zero"]}" stroke-width="1.5" stroke-dasharray="6 5"/>')
    ang = math.degrees(math.atan2(Y(0) - Y(LO), X(0) - X(LO)))
    lx = X(max(thr + 8, -22)); ly = Y(max(thr + 8, -22)) - 10
    o.append(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="13" fill="{st["label"]}" transform="rotate({ang:.1f} {lx:.1f} {ly:.1f})">1:1 = gate open</text>')
    # threshold line
    o.append(f'<line x1="{X(thr):.1f}" y1="{T}" x2="{X(thr):.1f}" y2="{T+PH}" stroke="{st["lccol"]}" stroke-width="1.2" stroke-dasharray="3 4" opacity="0.8"/>')
    # curve: attenuated segment (clipped at the axis floor), vertical drop at threshold, then 1:1
    x0 = min(thr, LO + rng)
    pts = [(X(x0), Y(x0 - rng)), (X(thr), Y(thr - rng)), (X(thr), Y(thr)), (X(0), Y(0))]
    path = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    if fam in ('x32', 'xair'):
        o.append(f'<path d="{path} L{X(0):.1f},{Y(LO):.1f} L{X(x0):.1f},{Y(LO):.1f} Z" fill="{st["fill"]}"/>')
    o.append(f'<path d="{path}" fill="none" stroke="{st["curve"]}" stroke-width="3" stroke-linejoin="round"/>')
    # range bracket beside the drop
    ya, yb = Y(thr), Y(thr - rng)
    bx = X(thr) + 14
    o.append(f'<line x1="{bx:.1f}" y1="{ya:.1f}" x2="{bx:.1f}" y2="{yb:.1f}" stroke="{st["titlecol"]}" stroke-width="2"/>')
    for yy in (ya, yb):
        o.append(f'<line x1="{bx-5:.1f}" y1="{yy:.1f}" x2="{bx+5:.1f}" y2="{yy:.1f}" stroke="{st["titlecol"]}" stroke-width="2"/>')
    o.append(f'<text x="{bx+10:.1f}" y="{(ya+yb)/2+5:.1f}" font-size="14.5" font-weight="700" fill="{st["titlecol"]}">−{rng:g} dB range</text>')
    # threshold handle + label (top-left of the line, which is always empty)
    kx, ky = X(thr), Y(thr)
    if st['handle'] == 'square':
        o.append(f'<rect x="{kx-8:.1f}" y="{ky-8:.1f}" width="16" height="16" rx="2" fill="{st["curve"]}" stroke="#000" stroke-width="1.5"/>')
    elif st['handle'] == 'circle':
        o.append(f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="8" fill="{st["curve"]}" stroke="#fff" stroke-width="1.8"/>')
    else:
        o.append(f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="12" fill="{st["curve"]}" fill-opacity="0.25"/><circle cx="{kx:.1f}" cy="{ky:.1f}" r="7" fill="{st["curve"]}"/>')
    left = kx - L > 150
    tx, anc = (kx - 8, 'end') if left else (kx + 8, 'start')
    o.append(f'<text x="{tx:.1f}" y="{T+22:.1f}" font-size="14.5" font-weight="700" fill="{st["lccol"]}" text-anchor="{anc}">Threshold {thr:g} dB</text>')
    if thr_ex:
        o.append(f'<text x="{tx:.1f}" y="{T+38:.1f}" font-size="12.5" fill="{st["label"]}" text-anchor="{anc}">example, set by ear</text>')
    o.append('</svg>')
    timing = [f'<span><b>{lab}</b> {e(g[k])}</span>' for k, lab in (('attack', 'Attack'), ('hold', 'Hold'), ('release', 'Release')) if g.get(k)]
    notes = [f'Illustration in the style of the {e(st["desk"])} gate screen, not a screenshot.']
    if re.search(r'optional', use, re.I): notes.append('The gate is optional here' + (f' ({e(use.split("(",1)[1].rstrip(")"))})' if '(' in use else '') + '; the graph shows it in case you use it.')
    rtxt = g.get('range', '')
    if rtxt and re.search(r'\d+\s*-\s*\d+', rtxt): notes.append(f'Range drawn at {rng:g} dB, the middle of the card\'s {e(rtxt.split("(")[0].strip())}.')
    if thr_ex: notes.append('The threshold is an example only; set it by ear.')
    tl = f'<p class="comptiming">{" &middot; ".join(timing)}</p>' if timing else ''
    return f'<figure class="compfig gatefig gate-{fam}">{"".join(o)}{tl}<p class="eqcap">{" ".join(notes)}</p></figure>'
