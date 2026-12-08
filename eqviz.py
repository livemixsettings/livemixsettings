"""Build-time EQ curve illustrations (inline SVG) for Starting Points cards.
Frequency response uses RBJ Audio-EQ-Cookbook biquads evaluated at z = e^{jw}."""
import math, re, cmath, html
e = html.escape

# ---------- parsing card text into numbers (midpoints of ranges) ----------
def _hz(v, unit):
    return float(v) * (1000 if unit and unit.lower() == 'khz' else 1)

def parse_freq(s):
    seg = re.split(r'[(/,]', s)[0]
    toks = re.findall(r'(\d+(?:\.\d+)?)\s*(kHz|Hz)?', seg, re.I)
    if not toks: return None, False
    vals, units = [t[0] for t in toks[:2]], [t[1] for t in toks[:2]]
    for i in range(len(units) - 1, -1, -1):          # unit-less numbers take the next unit ("3-4 kHz")
        if not units[i]: units[i] = units[i + 1] if i + 1 < len(units) else 'Hz'
    hz = [_hz(v, u) for v, u in zip(vals, units)]
    ranged = len(hz) > 1
    return (sum(hz) / len(hz)), ranged

def parse_gain(s):
    seg = s.split('(')[0]
    nums = [float(x) for x in re.findall(r'[+-]?\d+(?:\.\d+)?', seg)]
    if not nums: return None, False
    return sum(nums[:2]) / len(nums[:2]), len(nums) > 1

WORD_Q = [('narrow-medium', 2.5), ('medium-narrow', 2.5), ('narrow', 4.0), ('medium', 1.5), ('wide', 0.9)]
def parse_q(s):
    m = re.search(r'~\s*(\d+(?:\.\d+)?)(?:\s*-\s*(\d+(?:\.\d+)?))?', s)
    if m and not re.search(r'hz', s, re.I):
        a = float(m.group(1)); b = float(m.group(2)) if m.group(2) else a
        return (a + b) / 2
    low = s.lower()
    for w, q in WORD_Q:
        if w in low: return q
    return 1.0

def bands_from_card(c):
    out = _bands(c)
    labs = [b.get('band') for b in c['eq'] if b.get('graph') is not False]
    for bd, lab in zip(out, labs): bd['lab'] = lab
    out.sort(key=lambda bd: bd['f'] or 0)
    return out

def _bands(c):
    out = []
    for b in c['eq']:
        if b.get('graph') is False: continue
        f, fr = parse_freq(b['freq']); g, gr = parse_gain(b['gain'])
        if b.get('graph_hz') is not None:
            f = float(b['graph_hz']); fr = True
        qtxt = b['q']; low = (qtxt + ' ' + b['freq'] + ' ' + b['gain']).lower()
        gtype = (b.get('graph_type') or '').lower()
        if gtype == 'peak':
            out.append(dict(type='peak', f=f, g=g if g is not None else 0.0, q=parse_q(qtxt), ranged=fr or gr, legend=b.get('legend'))); continue
        if gtype == 'lpf' or (not gtype and ('lpf' in qtxt.lower() or 'high-cut' in low)):
            lf, _ = parse_freq(qtxt) if re.search(r'\d', qtxt) else (f, False)
            out.append(dict(type='lpf', f=lf or f, g=0.0, q=0.707, ranged=True, legend_slope=b.get('legend_slope', True), legend=b.get('legend'))); continue
        if gtype in ('hishelf', 'loshelf', 'shelf') or (not gtype and 'shelf' in low):
            typ = gtype if gtype in ('hishelf', 'loshelf') else ('hishelf' if f >= 2000 else 'loshelf')
            out.append(dict(type=typ, f=f, g=g or 0.0, q=0.707, ranged=fr or gr, legend=b.get('legend'))); continue
        out.append(dict(type='peak', f=f, g=g if g is not None else 0.0, q=parse_q(qtxt), ranged=fr or gr, legend=b.get('legend')))
    return out

def hpf_from_card(c):
    f, ranged = parse_freq(c['hpf']['freq'])
    if c['hpf'].get('graph_hz'): f = float(c['hpf']['graph_hz'])  # pinned start value for ranged text
    alt = bool(re.search(r'[,/]', c['hpf']['freq']))
    return f, ranged, alt

# ---------- RBJ cookbook biquads ----------
def biquad(t, f0, g, q, fs):
    A = 10 ** (g / 40); w0 = 2 * math.pi * f0 / fs; cw, sw = math.cos(w0), math.sin(w0)
    al = sw / (2 * q)
    if t == 'peak':
        b = (1 + al * A, -2 * cw, 1 - al * A); a = (1 + al / A, -2 * cw, 1 - al / A)
    elif t == 'hpf':
        b = ((1 + cw) / 2, -(1 + cw), (1 + cw) / 2); a = (1 + al, -2 * cw, 1 - al)
    elif t == 'lpf':
        b = ((1 - cw) / 2, 1 - cw, (1 - cw) / 2); a = (1 + al, -2 * cw, 1 - al)
    elif t in ('loshelf', 'hishelf'):
        s2 = 2 * math.sqrt(A) * al
        if t == 'loshelf':
            b = (A * ((A + 1) - (A - 1) * cw + s2), 2 * A * ((A - 1) - (A + 1) * cw), A * ((A + 1) - (A - 1) * cw - s2))
            a = ((A + 1) + (A - 1) * cw + s2, -2 * ((A - 1) + (A + 1) * cw), (A + 1) + (A - 1) * cw - s2)
        else:
            b = (A * ((A + 1) + (A - 1) * cw + s2), -2 * A * ((A - 1) + (A + 1) * cw), A * ((A + 1) + (A - 1) * cw - s2))
            a = ((A + 1) - (A - 1) * cw + s2, 2 * ((A - 1) - (A + 1) * cw), (A + 1) - (A - 1) * cw - s2)
    return b, a

def mag_db(coefs, f, fs):
    z = cmath.exp(-1j * 2 * math.pi * f / fs)
    b, a = coefs
    h = (b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)
    return 20 * math.log10(max(abs(h), 1e-9))

def q_to_oct(q):
    return 2 / math.log(2) * math.asinh(1 / (2 * q))

# ---------- styles per console family ----------
STYLES = {
 'x32': dict(desk='X32 / M32', fs=48000, bg='#000000', plot='#070707', grid='#262626', minor='#151515', zero='#5a5a5a',
             curve='#ff8a1c', fill='rgba(255,138,28,0.30)', label='#a8a8a8', font='"DejaVu Sans Mono",Consolas,monospace',
             handle='square', hcol=['#ff8a1c'] * 6, htxt='#000', lc='LC', lccol='#ff8a1c', title='EQ  ·  LOW CUT + 4-BAND PEQ',
             titlecol='#ff8a1c', band_fill=False, qlabel='Q'),
 'xair': dict(desk='XR18 / X AIR (X AIR Edit)', fs=48000, bg='#22252a', plot='#1a1c20', grid='#353a42', minor='#24282e', zero='#6a707a',
              curve='#ffb52e', fill='rgba(255,181,46,0.18)', label='#c3c8d0', font='"Segoe UI",Roboto,"DejaVu Sans",sans-serif',
              handle='circle', hcol=['#e5533d', '#f2c230', '#3fbf6a', '#3d8fe5'], htxt='#fff', lc='LC', lccol='#a070e0',
              title='Equalizer', titlecol='#e8eaee', band_fill=False, qlabel='Q'),
 'avantis': dict(desk='Avantis', fs=96000, bg='#0c1015', plot='#10161d', grid='#223040', minor='#162029', zero='#4f6070',
                 curve='#ffd21f', fill='rgba(255,210,31,0.06)', label='#9fb0c0', font='"Segoe UI",Roboto,"DejaVu Sans",sans-serif',
                 handle='dot', hcol=['#ff6a5c', '#ff9f2e', '#4fd1c5', '#7aa2ff'], htxt='#0c1015', lc='HPF', lccol='#35d07f',
                 title='PEQ', titlecol='#e6edf3', band_fill=True, qlabel='Width'),
}
FAMILY = {'x32': 'x32', 'xr18': 'xair', 'avantis': 'avantis'}

DB = 15.0

def fmt_hz(f):
    return f'{f/1000:.3g} kHz' if f >= 1000 else f'{f:.0f} Hz'

def render(card, mixer_slug):
    wide = _render(card, mixer_slug, 800, 330, 1.0, 'eqviz eq-wide')
    narrow = _render(card, mixer_slug, 440, 300, 1.25, 'eqviz eq-narrow')
    return _merge(wide, narrow)

def _merge(wide, narrow):
    svg_n = narrow[narrow.index('<svg'):narrow.index('</svg>') + 6]
    i = wide.index('</svg>') + 6
    return wide[:i] + svg_n + wide[i:]

def _render(card, mixer_slug, W, H, k, cls):
    L, R, T, B = int(52 * k) if W > 500 else 40, 14, 40, 34
    PW, PH = W - L - R, H - T - B
    def X(f): return L + (math.log10(f) - math.log10(20)) / 3.0 * PW
    def Y(db): return T + (DB - max(-DB, min(DB, db))) / (2 * DB) * PH
    def fz(n): return f'{n * k:.0f}'
    st = dict(STYLES[FAMILY.get(mixer_slug, 'x32')]); fs = st['fs']
    _h = card.get('hpf') or {}; off = _h.get('band_offset', 0); lc_eq = bool(_h.get('eq_lc_label'))
    if lc_eq: st['lc'] = _h['eq_lc_label']
    if _h.get('eq_title'): st['title'] = _h['eq_title']
    def blab(i, bd): return bd.get('lab') or str(i + 1 + off)
    bands = bands_from_card(card)
    hpf_f, hpf_ranged, hpf_alt = hpf_from_card(card)
    stages = [('hpf', biquad('hpf', hpf_f, 0, 0.7071, fs))] if hpf_f else []
    for bd in bands:
        stages.append((bd['type'], biquad(bd['type'], bd['f'], bd['g'], bd['q'], fs)))
    freqs = [20 * 10 ** (3 * i / 400) for i in range(401)]
    def total(f): return sum(mag_db(c, f, fs) for _, c in stages)
    pts = [(X(f), Y(total(f))) for f in freqs]
    path = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    fillp = path + f' L{X(20000):.1f},{Y(0):.1f} L{X(20):.1f},{Y(0):.1f} Z'
    o = [f'<svg class="{cls}" viewBox="0 0 {W} {H}" role="img" aria-label="EQ curve illustration" xmlns="http://www.w3.org/2000/svg" font-family=\'{st["font"]}\'>',
         f'<rect width="{W}" height="{H}" rx="10" fill="{st["bg"]}"/>',
         f'<rect x="{L}" y="{T}" width="{PW}" height="{PH}" fill="{st["plot"]}"/>',
         f'<text x="{L}" y="24" font-size="{fz(14)}" font-weight="700" fill="{st["titlecol"]}" letter-spacing="1">{e(st["title"])}</text>']
    # grid
    for dec in (10, 100, 1000, 10000):
        for mm in range(2, 10):
            f = dec * mm
            if 20 < f < 20000: o.append(f'<line x1="{X(f):.1f}" y1="{T}" x2="{X(f):.1f}" y2="{T+PH}" stroke="{st["minor"]}"/>')
    for f, lab in [(20, '20'), (50, '50'), (100, '100'), (200, '200'), (500, '500'), (1000, '1k'), (2000, '2k'), (5000, '5k'), (10000, '10k'), (20000, '20k')]:
        o.append(f'<line x1="{X(f):.1f}" y1="{T}" x2="{X(f):.1f}" y2="{T+PH}" stroke="{st["grid"]}"/>')
        if W < 500 and f in (2000, 10000): continue
        anchor = 'start' if f == 20 else 'end' if f == 20000 else 'middle'
        o.append(f'<text x="{X(f):.1f}" y="{H-12}" font-size="{fz(12)}" fill="{st["label"]}" text-anchor="{anchor}">{lab}</text>')
    for d in (-15, -10, -5, 0, 5, 10, 15):
        o.append(f'<line x1="{L}" y1="{Y(d):.1f}" x2="{L+PW}" y2="{Y(d):.1f}" stroke="{st["zero"] if d == 0 else st["grid"]}"{" stroke-width=\"1.4\"" if d == 0 else ""}/>')
        o.append(f'<text x="{L-6}" y="{Y(d)+4:.1f}" font-size="{fz(12)}" fill="{st["label"]}" text-anchor="end">{"+" if d > 0 else ""}{d}</text>')
    if W > 500: o.append(f'<text x="{L+PW}" y="24" font-size="{fz(12)}" fill="{st["label"]}" text-anchor="end">dB / Hz</text>')
    # per-band shaded curves (Avantis "Fill Curves" style)
    if st['band_fill']:
        for i, bd in enumerate(bands):
            c = biquad(bd['type'], bd['f'], bd['g'], bd['q'], fs); col = st['hcol'][i % len(st['hcol'])]
            bp = 'M' + ' L'.join(f'{X(f):.1f},{Y(mag_db(c, f, fs)):.1f}' for f in freqs) + f' L{X(20000):.1f},{Y(0):.1f} L{X(20):.1f},{Y(0):.1f} Z'
            o.append(f'<path d="{bp}" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-opacity="0.45" stroke-width="1"/>')
    o.append(f'<clipPath id="pc{W}"><rect x="{L}" y="{T}" width="{PW}" height="{PH}"/></clipPath>')
    o.append(f'<g clip-path="url(#pc{W})"><path d="{fillp}" fill="{st["fill"]}"/><path d="{path}" fill="none" stroke="{st["curve"]}" stroke-width="2.6" stroke-linejoin="round"/></g>')
    # handles
    def handle(x, y, lab, col, txt, shape):
        y = max(T + 12, min(T + PH - 12, y))
        if shape == 'square':
            return (f'<rect x="{x-11:.1f}" y="{y-11:.1f}" width="22" height="22" rx="3" fill="{col}" stroke="#000" stroke-width="1.5"/>'
                    f'<text x="{x:.1f}" y="{y+4.5:.1f}" font-size="{13 if len(lab) < 2 else 10}" font-weight="700" fill="{txt}" text-anchor="middle">{e(lab)}</text>')
        if shape == 'circle':
            return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{col}" stroke="#fff" stroke-width="1.8"/>'
                    f'<text x="{x:.1f}" y="{y+4.5:.1f}" font-size="{13 if len(lab) < 2 else 10}" font-weight="700" fill="{txt}" text-anchor="middle">{e(lab)}</text>')
        return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="13" fill="{col}" fill-opacity="0.25"/><circle cx="{x:.1f}" cy="{y:.1f}" r="8.5" fill="{col}"/>'
                f'<text x="{x:.1f}" y="{y-17:.1f}" font-size="12" font-weight="700" fill="{col}" text-anchor="middle">{e(lab)}</text>')
    if hpf_f:
        o.append(handle(X(hpf_f), Y(total(hpf_f)), st['lc'], st['lccol'], '#fff' if st['handle'] != 'square' else '#000', st['handle']))
    for i, bd in enumerate(bands):
        col = st['hcol'][i % len(st['hcol'])]
        if bd['type'] == 'lpf' and FAMILY.get(mixer_slug) == 'avantis':
            o.append(handle(X(bd['f']), Y(total(bd['f'])), 'LPF', '#ffd21f', '#000', 'dot')); continue
        o.append(handle(X(bd['f']), Y(total(bd['f'])), blab(i, bd), col, st['htxt'], st['handle']))
    o.append('</svg>')
    # legend
    leg = []
    if hpf_f:
        leg.append(f'<li><b style="color:{st["lccol"]}">{st["lc"]}</b> {"LCUT " if lc_eq else ""}{fmt_hz(hpf_f)}, 12 dB/oct</li>')
    for i, bd in enumerate(bands):
        col = st['hcol'][i % len(st['hcol'])]
        if bd.get('legend'):
            col_l = '#ffd21f' if (bd['type']=='lpf' and st['handle']=='dot') else col
            leg.append(f'<li><b style="color:{col_l}">{blab(i, bd)}</b> {e(bd["legend"])}</li>'); continue
        if bd['type'] == 'lpf':
            slope = ', 12 dB/oct' if bd.get('legend_slope', True) else ''
            leg.append(f'<li><b style="color:{col if st["handle"]!="dot" else "#ffd21f"}">{"LPF" if st["handle"]=="dot" else blab(i, bd)}</b> High cut {fmt_hz(bd["f"])}{slope}</li>'); continue
        kind = {'peak': 'Bell', 'loshelf': 'Low shelf', 'hishelf': 'High shelf'}[bd['type']]
        width = (f'width {q_to_oct(bd["q"]):.1f} oct' if st['qlabel'] == 'Width' else f'Q {bd["q"]:.1f}') if bd['type'] == 'peak' else ''
        leg.append(f'<li><b style="color:{col}">{blab(i, bd)}</b> {kind} {fmt_hz(bd["f"])}, {bd["g"]:+.1f} dB{", " + width if width else ""}</li>')
    notes = ['Curve shows the midpoint of the suggested ranges', 'HPF drawn at 12 dB/oct']
    if mixer_slug == 'xr18':
        notes[1] = 'Illustration only'
    if hpf_alt: notes.append('where the card lists alternatives, the first is drawn')
    if any(bd['type'] == 'peak' and bd['g'] == 0 for bd in bands): notes.append('a band whose range runs from cut to boost sits at 0 dB')
    cap = (f'<p class="eqcap">Illustration in the style of the {e(st["desk"])} EQ screen, not a screenshot. '
           f'{"; ".join(notes)}.</p>')
    return f'<figure class="eqfig eq-{FAMILY.get(mixer_slug, "x32")}">{"".join(o)}<ul class="eqlegend">{"".join(leg)}</ul>{cap}</figure>'
