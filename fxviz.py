"""Build-time FX illustrations (inline SVG) for Starting Points cards: send-level fader, reverb decay, delay taps.
Data lives in each source's "fx" block:
  send_db: {"min": -15, "max": -10, "label": "Modest"} or null for no send
  reverb:  {"type", "decay_s", "decay_example", "predelay_ms", "predelay_example"}
  delay:   {"time_ms": 100} or {"note": "1/4", "bpm": 120}, plus "feedback_pct": 25 (optional "example": true)"""
import math, html
from eqviz import STYLES, FAMILY
e = html.escape

# Approximate digital-console fader taper (X32-style 4-segment law); same scale drawn for every console.
def fader_pos(db):
    if db is None or db <= -90: return 0.0
    if db >= 10: return 1.0
    if db >= -10: return 0.5 + (db + 10) / 40
    if db >= -30: return 0.25 + (db + 30) / 80
    if db >= -60: return 0.0625 + (db + 60) / 160
    return max(0.0, 0.0625 * (db + 90) / 30)

def _svg_open(W, H, st, label):
    return [f'<svg class="fxviz" viewBox="0 0 {W} {H}" role="img" aria-label="{e(label)}" xmlns="http://www.w3.org/2000/svg" font-family=\'{st["font"]}\'>',
            f'<rect width="{W}" height="{H}" rx="10" fill="{st["bg"]}"/>']

def send_meter(fx, st, fam):
    W, H = 440, 130
    L, R = 24, 24; TW = W - L - R; ty = 74
    def X(db): return L + fader_pos(db) * TW
    o = _svg_open(W, H, st, 'FX send level illustration')
    o.append(f'<text x="{L}" y="24" font-size="15" font-weight="700" fill="{st["titlecol"]}">{"FX SEND" if fam == "x32" else "FX send level"}</text>')
    sd = fx.get('send_db')
    o.append(f'<rect x="{L}" y="{ty-4}" width="{TW}" height="8" rx="4" fill="{st["plot"]}" stroke="{st["grid"]}"/>')
    for db, lab in [(-90, '−∞'), (-50, '−50'), (-30, '−30'), (-20, '−20'), (-10, '−10'), (-5, '−5'), (0, '0'), (5, '+5'), (10, '+10')]:
        x = X(db); col = st['titlecol'] if db == 0 else st['label']
        o.append(f'<line x1="{x:.1f}" y1="{ty+9}" x2="{x:.1f}" y2="{ty+(17 if db == 0 else 14)}" stroke="{col}" stroke-width="{2 if db == 0 else 1}"/>')
        o.append(f'<text x="{x:.1f}" y="{ty+31}" font-size="13" fill="{col}" text-anchor="middle"{" font-weight=\"700\"" if db == 0 else ""}>{lab}</text>')
    if not sd:
        o.append(f'<rect x="{X(-90)-7:.1f}" y="{ty-14}" width="14" height="28" rx="3" fill="{st["zero"]}" stroke="{st["label"]}"/>')
        o.append(f'<text x="{W-R}" y="24" font-size="15" font-weight="700" fill="{st["label"]}" text-anchor="end">NO SEND</text>')
        o.append(f'<text x="{L+30}" y="{ty-18}" font-size="13" fill="{st["label"]}">Fader at −∞: keep this source dry</text>')
    else:
        lo, hi = sd['min'], sd['max']; mid = (lo + hi) / 2
        o.append(f'<rect x="{X(lo):.1f}" y="{ty-4}" width="{X(hi)-X(lo):.1f}" height="8" rx="4" fill="{st["curve"]}"/>')
        o.append(f'<rect x="{X(lo):.1f}" y="{ty-16}" width="{X(hi)-X(lo):.1f}" height="32" rx="4" fill="{st["curve"]}" fill-opacity="0.16"/>')
        cap = st['curve']
        o.append(f'<rect x="{X(mid)-7:.1f}" y="{ty-14}" width="14" height="28" rx="3" fill="{st["bg"]}" stroke="{cap}" stroke-width="2"/><line x1="{X(mid)-4:.1f}" y1="{ty}" x2="{X(mid)+4:.1f}" y2="{ty}" stroke="{cap}" stroke-width="2"/>')
        o.append(f'<text x="{W-R}" y="24" font-size="15" font-weight="700" fill="{st["curve"]}" text-anchor="end">{lo:g} to {hi:g} dB</text>')
        o.append(f'<text x="{X(mid):.1f}" y="{ty-22}" font-size="12.5" fill="{st["label"]}" text-anchor="middle">{e(sd.get("label", "Suggested"))}: start here, set by ear</text>')
    o.append('</svg>')
    return ''.join(o)

def _rand(seed):
    x = seed
    while True:
        x = (x * 1103515245 + 12345) & 0x7fffffff
        yield x / 0x7fffffff

def reverb_graph(fx, st, fam):
    rv = fx.get('reverb')
    if not rv or not rv.get('decay_s'): return ''
    rt, pd = float(rv['decay_s']), float(rv.get('predelay_ms', 0)) / 1000
    W, H = 440, 300
    L, R, T, B = 48, 16, 44, 40
    PW, PH = W - L - R, H - T - B
    tmax = math.ceil((pd + rt * 1.08) * 5) / 5
    def X(t): return L + t / tmax * PW
    def Y(db): return T + (-max(-70, min(0, db))) / 70 * PH
    o = _svg_open(W, H, st, 'Reverb decay illustration')
    o.append(f'<text x="{L}" y="24" font-size="15" font-weight="700" fill="{st["titlecol"]}">{e(rv.get("type", "Reverb"))}</text>')
    o.append(f'<rect x="{L}" y="{T}" width="{PW}" height="{PH}" fill="{st["plot"]}"/>')
    step = 0.2 if tmax <= 1.6 else 0.25
    n = int(round(tmax / step))
    for i in range(n + 1):
        t = i * step; x = X(t)
        o.append(f'<line x1="{x:.1f}" y1="{T}" x2="{x:.1f}" y2="{T+PH}" stroke="{st["grid"] if i % 2 == 0 else st["minor"]}"/>')
        if i % 2 == 0 or n <= 6:
            o.append(f'<text x="{x:.1f}" y="{T+PH+17}" font-size="13" fill="{st["label"]}" text-anchor="{"start" if i == 0 else "end" if i == n else "middle"}">{t:g}{" s" if i == n else ""}</text>')
    for d in (0, -20, -40, -60):
        o.append(f'<line x1="{L}" y1="{Y(d):.1f}" x2="{L+PW}" y2="{Y(d):.1f}" stroke="{st["grid"]}"/>')
        o.append(f'<text x="{L-7}" y="{Y(d)+5:.1f}" font-size="13" fill="{st["label"]}" text-anchor="end">{d}</text>')
    o.append(f'<text x="14" y="{T+PH/2:.1f}" font-size="12" fill="{st["label"]}" text-anchor="middle" transform="rotate(-90 14 {T+PH/2:.1f})">Level (dB)</text>')
    o.append(f'<text x="{L+PW/2:.1f}" y="{H-6}" font-size="12" fill="{st["label"]}" text-anchor="middle">Time</text>')
    # tail: linear in dB (exponential in amplitude), -60 dB after rt seconds from tail start
    t0, L0 = pd + 0.025, -8.0
    def tail(t): return L0 - 60 * (t - t0) / rt
    poly = [f'{X(t0):.1f},{Y(-70):.1f}'] + [f'{X(t0 + rt * k / 60):.1f},{Y(tail(t0 + rt * k / 60)):.1f}' for k in range(61)] + [f'{X(t0+rt):.1f},{Y(-70):.1f}']
    o.append(f'<polygon points="{" ".join(poly)}" fill="{st["curve"]}" fill-opacity="0.18"/>')
    rnd = _rand(7); t = t0
    while t < t0 + rt * 0.97:
        lvl = tail(t) - 9 * next(rnd)
        o.append(f'<line x1="{X(t):.1f}" y1="{Y(-70):.1f}" x2="{X(t):.1f}" y2="{Y(lvl):.1f}" stroke="{st["curve"]}" stroke-opacity="0.55" stroke-width="1"/>')
        t += tmax / 170
    o.append(f'<line x1="{X(t0):.1f}" y1="{Y(L0):.1f}" x2="{X(t0+rt):.1f}" y2="{Y(L0-60):.1f}" stroke="{st["curve"]}" stroke-width="2.6"/>')
    # early reflections
    rnd = _rand(3)
    for i in range(6):
        te = pd + 0.003 + i * 0.004 + 0.002 * next(rnd)
        lvl = -5 - i * 1.6 - 3 * next(rnd)
        o.append(f'<line x1="{X(te):.1f}" y1="{Y(-70):.1f}" x2="{X(te):.1f}" y2="{Y(lvl):.1f}" stroke="{st["hcol"][1 % len(st["hcol"])] if fam != "x32" else "#ffd29a"}" stroke-width="1.6"/>')
    # dry hit
    o.append(f'<line x1="{X(0)+1.5:.1f}" y1="{Y(-70):.1f}" x2="{X(0)+1.5:.1f}" y2="{Y(0):.1f}" stroke="{st["titlecol"]}" stroke-width="3"/>')
    # labels: dry, pre-delay, early reflections (stacked at top-left), decay bracket
    pdl = f'Pre-delay {rv.get("predelay_ms", 0):g} ms' + (' (example)' if rv.get('predelay_example') else '')
    o.append(f'<line x1="{X(0)+3:.1f}" y1="{T+6}" x2="{X(pd):.1f}" y2="{T+6}" stroke="{st["lccol"]}" stroke-width="3"/>')
    erc = st["hcol"][1 % len(st["hcol"])] if fam != "x32" else "#ffd29a"
    kx = L + PW - 10
    for i, (txt, col, sw) in enumerate([('Dry hit (t = 0)', st['titlecol'], 'bar'), (pdl, st['lccol'], 'line'), ('Early reflections', erc, 'bar'), ('Reverb tail', st['curve'], 'line')]):
        y = T + 20 + i * 19
        o.append(f'<text x="{kx-18}" y="{y}" font-size="13.5" font-weight="{700 if i < 2 else 400}" fill="{col}" text-anchor="end">{e(txt)}</text>')
        o.append(f'<rect x="{kx-10}" y="{y-11 if sw == "bar" else y-6}" width="{4 if sw == "bar" else 12}" height="{12 if sw == "bar" else 3}" fill="{col}"/>')
    dy = Y(-60)
    o.append(f'<line x1="{X(t0):.1f}" y1="{dy:.1f}" x2="{X(t0+rt):.1f}" y2="{dy:.1f}" stroke="{st["titlecol"]}" stroke-width="1.4" marker-end="url(#ar{fam})" marker-start="url(#ar{fam})"/>')
    o.insert(2, f'<defs><marker id="ar{fam}" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{st["titlecol"]}"/></marker></defs>')
    dl = f'Decay (RT60) {rt:g} s' + (' (example)' if rv.get('decay_example') else '')
    pw = len(dl) * 7.6 + 14; cx = X(t0 + rt / 2)
    o.append(f'<rect x="{cx-pw/2:.1f}" y="{dy-27:.1f}" width="{pw:.1f}" height="21" rx="5" fill="{st["bg"]}" fill-opacity="0.9" stroke="{st["grid"]}"/>')
    o.append(f'<text x="{cx:.1f}" y="{dy-12:.1f}" font-size="13" font-weight="700" fill="{st["titlecol"]}" text-anchor="middle">{e(dl)}</text>')
    o.append('</svg>')
    return ''.join(o)

def delay_graph(fx, st, fam):
    dl = fx.get('delay')
    if not dl: return ''
    if dl.get('time_ms'):
        ms = float(dl['time_ms']); tl = f'{ms:g} ms'
    else:
        bpm = float(dl.get('bpm', 120)); note = dl.get('note', '1/4')
        num, den = (float(x) for x in note.replace('.', '').split('/'))
        ms = 60000 / bpm * 4 * num / den * (1.5 if note.endswith('.') else 1)
        tl = f'{note} note at {bpm:g} BPM = {ms:.0f} ms'
    fb = max(0.0, min(0.95, float(dl.get('feedback_pct', 25)) / 100))
    taps = [(0, 1.0)]
    k = 1
    while k <= 8:
        a = 0.75 * fb ** (k - 1)              # first repeat drawn a bit below the dry hit, each later one scaled by feedback
        if k > 1 and a < 0.025: break
        taps.append((k * ms, a)); k += 1
    W, H = 440, 220
    L, R, T, B = 20, 16, 44, 36
    PW, PH = W - L - R, H - T - B
    tmax = taps[-1][0] * 1.08 or ms * 1.5
    def X(t): return L + 6 + t / tmax * (PW - 12)
    o = _svg_open(W, H, st, 'Delay repeats illustration')
    o.append(f'<text x="{L}" y="24" font-size="15" font-weight="700" fill="{st["titlecol"]}">Delay repeats</text>')
    o.append(f'<text x="{W-R}" y="24" font-size="13" fill="{st["curve"]}" font-weight="700" text-anchor="end">{e(tl)} · feedback {fb*100:.0f}%</text>')
    o.append(f'<rect x="{L}" y="{T}" width="{PW}" height="{PH}" fill="{st["plot"]}"/>')
    o.append(f'<line x1="{L}" y1="{T+PH}" x2="{L+PW}" y2="{T+PH}" stroke="{st["zero"]}"/>')
    for i, (t, a) in enumerate(taps):
        x = X(t); h = a * (PH - 22)
        col = st['titlecol'] if i == 0 else st['curve']
        o.append(f'<rect x="{x-5:.1f}" y="{T+PH-h:.1f}" width="10" height="{h:.1f}" rx="2" fill="{col}" fill-opacity="{1 if i == 0 else 0.85}"/>')
        o.append(f'<text x="{x:.1f}" y="{T+PH+17}" font-size="12" fill="{st["label"]}" text-anchor="middle">{"dry" if i == 0 else f"{t:.0f}"}</text>')
    o.append(f'<text x="{W-R}" y="{H-4}" font-size="12" fill="{st["label"]}" text-anchor="end">ms</text>')
    o.append('</svg>')
    return ''.join(o)

def render(card, mixer_slug):
    fx = card.get('fx') or {}
    fam = FAMILY.get(mixer_slug, 'x32'); st = STYLES[fam]
    parts = [send_meter(fx, st, fam)] if 'send_db' in fx else []
    rv, dl = reverb_graph(fx, st, fam), delay_graph(fx, st, fam)
    parts += [p for p in (rv, dl) if p]
    if not parts: return ''
    notes = [f'Illustration in the style of the {e(st["desk"])} screen, not a screenshot.',
             'Send range is a starting point to set by ear; fader scale is approximate.']
    if rv: notes.append('Reverb graph shows level over time; RT60 is how long the tail takes to fall 60 dB. Values marked "example" are typical for this reverb type, not from the card.')
    if dl and (fx['delay'].get('example')): notes.append('Delay values are examples.')
    return f'<figure class="fxfig fx-{fam}">{"".join(parts)}<p class="eqcap">{" ".join(notes)}</p></figure>'


# ---------------------------------------------------------------------------
# Simplified FX section (current): one "where the send lives" bus-send view per card.
# The reverb/delay graphs above are kept but switched off.
SHOW_REVERB_GRAPH = False
SHOW_DELAY_GRAPH = False

# Per-console send layouts. Bus numbering is a typical setup; it depends on how the venue file is patched.
LAYOUTS = {
 'x32':     dict(title='SENDS', sub='Channel sends to mix buses 1-16',
                 groups=[('Mix buses 1-12 (monitors)', [str(i) for i in range(1, 13)], False),
                         ('FX buses 13-16', [str(i) for i in range(13, 17)], True)],
                 fx_name=lambda n: f'Bus {12 + n} → FX{n}'),
 'xair':    dict(title='Sends', sub='Channel sends: Bus 1-6 and FX 1-4',
                 groups=[('Bus 1-6 (monitors)', [str(i) for i in range(1, 7)], False),
                         ('FX 1-4', [f'FX{i}' for i in range(1, 5)], True)],
                 fx_name=lambda n: f'FX{n}'),
 'avantis': dict(title='Routing · Sends', sub='Channel sends: Aux 1-13 and FX sends 1-8 (FOH template)',
                 groups=[('Aux 1-13 (monitors)', [str(i) for i in range(1, 14)], False),
                         ('FX sends 1-8', [str(i) for i in range(1, 9)], True)],
                 fx_name=lambda n: f'FX send {n}'),
}

def bus_view(fx, st, fam):
    lay = LAYOUTS[fam]
    sd = fx.get('send_db'); slot = int(fx.get('fx_slot', 1)) if sd else 0
    strips = []
    for gi, (gname, labels, is_fx) in enumerate(lay['groups']):
        for j, lab in enumerate(labels):
            strips.append(dict(g=gi, lab=lab, fx=is_fx, hot=bool(sd) and is_fx and j + 1 == slot))
    n = len(strips); gap_groups = 14
    W, H = 440, 256
    L, R, T = 46, 12, 80
    TH = 108                              # track height
    sw = (W - L - R - gap_groups) / n
    o = _svg_open(W, H, st, 'Mix bus sends illustration')
    o.append(f'<text x="14" y="25" font-size="16.5" font-weight="700" fill="{st["titlecol"]}" letter-spacing="{1 if fam == "x32" else 0}">{e(lay["title"])}</text>')
    o.append(f'<text x="14" y="45" font-size="13" fill="{st["label"]}">{e(lay["sub"])}</text>')
    if sd:
        o.append(f'<text x="{W-14}" y="25" font-size="15.5" font-weight="700" fill="{st["curve"]}" text-anchor="end">{e(lay["fx_name"](slot))}</text>')
    else:
        o.append(f'<text x="{W-14}" y="25" font-size="15.5" font-weight="700" fill="{st["label"]}" text-anchor="end">No FX send</text>')
    def Yp(db): return T + TH - fader_pos(db) * TH
    for db, lab in [(10, '+10'), (0, '0'), (-10, '−10'), (-30, '−30'), (-90, '−∞')]:
        o.append(f'<text x="{L-8}" y="{Yp(db)+4:.1f}" font-size="12.5" fill="{st["titlecol"] if db == 0 else st["label"]}" text-anchor="end">{lab}</text>')
        o.append(f'<line x1="{L-4}" y1="{Yp(db):.1f}" x2="{W-R}" y2="{Yp(db):.1f}" stroke="{st["grid"] if db else st["zero"]}" stroke-width="{1.2 if db == 0 else 0.6}" stroke-dasharray="{"" if db == 0 else "2 4"}"/>')
    x = L; group_x = {}
    for i, s in enumerate(strips):
        if i and strips[i - 1]['g'] != s['g']: x += gap_groups
        cx = x + sw / 2
        group_x.setdefault(s['g'], [cx, cx]); group_x[s['g']][1] = cx
        op = 1 if s['hot'] else (0.55 if s['fx'] and sd is None else 0.35)
        tw = min(8, sw * 0.42)
        o.append(f'<rect x="{cx-tw/2:.1f}" y="{T}" width="{tw:.1f}" height="{TH}" rx="{tw/2:.1f}" fill="{st["plot"]}" stroke="{st["grid"]}" opacity="{op}"/>')
        if s['hot']:
            lo, hi = sd['min'], sd['max']; mid = (lo + hi) / 2
            o.append(f'<rect x="{cx-tw/2:.1f}" y="{Yp(mid):.1f}" width="{tw:.1f}" height="{T+TH-Yp(mid):.1f}" rx="{tw/2:.1f}" fill="{st["curve"]}" fill-opacity="0.55"/>')
            o.append(f'<rect x="{cx-sw/2+1:.1f}" y="{Yp(hi):.1f}" width="{sw-2:.1f}" height="{Yp(lo)-Yp(hi):.1f}" rx="3" fill="{st["curve"]}" fill-opacity="0.25" stroke="{st["curve"]}"/>')
            cw = max(12, sw - 4)
            o.append(f'<rect x="{cx-cw/2:.1f}" y="{Yp(mid)-6:.1f}" width="{cw:.1f}" height="12" rx="2" fill="{st["curve"]}" stroke="{st["bg"]}"/>')
            rng = f'{lo:g} to {hi:g} dB'
            tw_est = len(rng) * 9.2
            tx = min(max(cx, L + tw_est / 2), W - 10 - tw_est / 2)
            o.append(f'<text x="{tx:.1f}" y="{T-7}" font-size="15" font-weight="700" fill="{st["curve"]}" text-anchor="middle">{rng}</text>')
        else:
            o.append(f'<rect x="{cx-tw/2-2:.1f}" y="{Yp(-90)-5:.1f}" width="{tw+4:.1f}" height="8" rx="2" fill="{st["label"]}" opacity="{op}"/>')
        lab_col = st['curve'] if s['hot'] else st['label']
        fs_lab = 13
        idx = [k for k, t in enumerate(strips) if t['g'] == s['g']]
        show = s['fx'] or len(idx) <= 6 or i in (idx[0], idx[-1])
        short = s['lab'].replace('FX', '') if fam == 'xair' else s['lab']
        if show: o.append(f'<text x="{cx:.1f}" y="{T+TH+18}" font-size="{fs_lab}" font-weight="{700 if s["hot"] else 400}" fill="{lab_col}" text-anchor="middle" opacity="{1 if s["hot"] else 0.75}">{e(short)}</text>')
        x += sw
    for gi, (gname, labels, is_fx) in enumerate(lay['groups']):
        a, b = group_x[gi]
        col = st['curve'] if (is_fx and sd) else st['label']
        y = T + TH + 30
        o.append(f'<line x1="{a-sw/2+2:.1f}" y1="{y}" x2="{b+sw/2-2:.1f}" y2="{y}" stroke="{col}" stroke-width="1.5" opacity="{1 if is_fx and sd else 0.5}"/>')
        gw = len(gname) * 8.6
        gx = min(max((a + b) / 2, 10 + gw / 2), W - 8 - gw / 2)
        o.append(f'<text x="{gx:.1f}" y="{y+18}" font-size="14" fill="{col}" text-anchor="middle" opacity="{1 if is_fx and sd else 0.8}">{e(gname)}</text>')
    o.append('</svg>')
    return ''.join(o)

def fx_line(fx):
    sd, rv = fx.get('send_db'), fx.get('reverb')
    if not sd: return 'Keep dry: no FX send.'
    bits = []
    if rv:
        bits.append(rv.get('type', 'Reverb'))
        if rv.get('decay_s'): bits.append(f'about {rv["decay_s"]:g} s decay')
    bits.append(f'send around {sd["min"]:g} to {sd["max"]:g} dB')
    s = ', '.join(bits)
    lab = sd.get('label', '')
    if 'only if' in lab.lower(): s += f' ({lab[lab.lower().index("only if"):]})'
    return s[0].upper() + s[1:] + '.'

def render(card, mixer_slug):
    fx = card.get('fx') or {}
    if 'send_db' not in fx: return ''
    fam = FAMILY.get(mixer_slug, 'x32'); st = STYLES[fam]
    parts = [bus_view(fx, st, fam)]
    if SHOW_REVERB_GRAPH: parts.append(reverb_graph(fx, st, fam))
    if SHOW_DELAY_GRAPH: parts.append(delay_graph(fx, st, fam))
    cap = (f'Illustration in the style of the {e(st["desk"])} sends view, not a screenshot. '
           'Bus numbering depends on how the venue file is patched; set the level by ear.')
    return (f'<figure class="fxfig fx-{fam}">{"".join(p for p in parts if p)}'
            f'<p class="fxline">{e(fx_line(fx))}</p><p class="eqcap">{cap}</p></figure>')
