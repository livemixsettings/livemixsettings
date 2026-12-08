"""Monitor wedge placement and worn-mic fitting guide pages for Live Mix Settings."""
import html as _html
import math
from pathlib import Path
e = _html.escape

_GUIDE_DIR = Path(__file__).resolve().parent / 'data' / 'guides'

SHURE_LIVE = 'https://www.shure.com/damfiles/default/global/documents/publications/en/performance-production/microphone_techniques_for_live_sound_reinforcement_english.pdf-3df433145fca686a736beeb5da588efa.pdf'
SHURE_POLAR = 'https://www.shure.com/en-GB/insights/microphone-directionality-polar-pattern-basics'
SHURE_SM58 = 'https://www.shure.com/en-US/docs/guide/SM58'
SHURE_BETA58 = 'https://www.shure.com/en-US/docs/guide/BETA58A'
SHURE_THEATER = 'https://content-files.shure.com/Pubs/audio-systems-guide-for-theater-performances/theater_guide_ea.pdf'
SHURE_LAV = 'https://www.shure.com/en-US/insights/how-to-choose-the-best-lavalier-microphone'
AUDIX_OM7 = 'https://audixusa.com/cdn/shop/files/OM7_v3_0516.pdf'
DPA_SPEECH = 'https://www.dpamicrophones.com/mic-university/how-to-mic/how-to-mic-speech-on-stage-with-headworn-and-miniature-mics/'
DPA_4060 = 'https://www.dpamicrophones.com/microphones/lavalier/4060/'
CM_E6 = 'https://www.countryman.com/product/e6-earset/'
CM_E6_OMNI = 'https://www.countryman.com/wp-content/uploads/2017/07/e6-user-guide-omnidirectional.pdf'
CM_E6_DIR = 'https://www.countryman.com/wp-content/uploads/2017/07/e6-user-guide-directional.pdf'
CM_H6 = 'https://www.countryman.com/wp-content/uploads/2017/07/h6_booklet.pdf'
AT_LAV = 'https://www.audio-technica.com/en-us/support/basic-audio-techniques-video-hiding-lavalier-mic-part-1'
AT_LAV2 = 'https://www.audio-technica.com/en-us/support/basic-audio-techniques-video-hiding-lavalier-mic-part-2'
DPA_CLIPS = 'https://www.dpamicrophones.com/accessories/lavalier-clips-and-concealers/'
DPA_ADH0005 = 'https://www.dpamicrophones.com/accessories/lavalier-clips-and-concealers/adh0005/'
DPA_ADH0002 = 'https://www.dpamicrophones.com/accessories/lavalier-clips-and-concealers/adh0002/'
RYCOTE_STICKIES = 'https://www.rycote.com/products/lavalier-solutions/stickies/'
RYCOTE_COVERS = 'https://www.rycote.com/products/lavalier-solutions/covers/'
SENN_LAV_TAPE = 'https://www.sennheiser.com/en-us/catalog/products/microphones/mke-2-accessories/lav-tape-502756'
PSA_STAGE = 'https://www.point-sourceaudio.com/stage-mic-sound-stability/'
CM_B2D = 'https://countryman.com/download/169942/'

WEDGE_PATTERNS = [
    ('cardioid', 'Cardioid', 'SM58 example'),
    ('supercardioid', 'Supercardioid', 'Beta 58A example'),
    ('hypercardioid', 'Hypercardioid', 'OM7 example'),
    ('omnidirectional', 'Omnidirectional', 'No null'),
]
FITTING_TYPES = [
    ('lavalier', 'Lavalier (lapel)'),
    ('headset', 'Headset'),
    ('earset', 'Earset'),
]

def a(href, label, rel='noopener noreferrer'):
    return '<a href="%s" target="_blank" rel="%s">%s</a>' % (e(href), rel, label)

def sources_details(sid, items):
    lis = ''.join('<li>%s</li>' % x for x in items)
    return ('<details class="source-list" id="%s"><summary><h2>Sources</h2></summary>'
            '<div class="source-list-body"><ul>%s</ul></div></details>' % (sid, lis))

def pattern_subnav(current=None):
    links = ['<a href="/microphones/wedge-placement/">Overview</a>']
    for slug, label, _ in WEDGE_PATTERNS:
        cur = ' aria-current="page"' if slug == current else ''
        links.append('<a href="/microphones/wedge-placement/%s/"%s>%s</a>' % (slug, cur, e(label)))
    return '<nav class="subnav guide-subnav" aria-label="Wedge placement patterns">%s</nav>' % ''.join(links)

def fitting_subnav(current=None):
    hub_cur = ' aria-current="page"' if current is None else ''
    links = ['<a href="/microphones/fitting-guide/"%s>Fitting order</a>' % hub_cur]
    for slug, label in FITTING_TYPES:
        cur = ' aria-current="page"' if slug == current else ''
        links.append('<a href="/microphones/fitting-guide/%s/"%s>%s</a>' % (slug, cur, e(label)))
    return '<nav class="subnav guide-subnav" aria-label="Fitting guide sections">%s</nav>' % ''.join(links)

def crumbs_html(items):
    parts = []
    for i, (label, url) in enumerate(items):
        if url and i < len(items) - 1:
            parts.append('<a href="%s">%s</a>' % (e(url), e(label)))
        else:
            parts.append(e(label))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % ' / '.join(parts)

def guide_shell(crumbs, eyebrow, h1, lead, subnav, inner, cross):
    return ('<div class="wrap card-page guide-page">%s'
            '<p class="eyebrow">%s</p><h1>%s</h1><p class="guide-lead">%s</p>%s%s%s</div>'
            % (crumbs, e(eyebrow), h1, lead, subnav, inner, cross))

def cross_wedge():
    return ('<p class="muted guide-cross">Also see the <a href="/microphones/fitting-guide/">worn-mic fitting guide</a> '
            'and the full <a href="/microphones/">microphone list</a>. Ringing out monitors? Check the '
            '<a href="/faq/">FAQ</a> and the <a href="/line-check/">line check checklist</a>.</p>')

def cross_fitting():
    return ('<p class="muted guide-cross">Also see <a href="/microphones/wedge-placement/">wedge placement by pattern</a> '
            'and the full <a href="/microphones/">microphone list</a>. Prefer in-ears? Read the '
            '<a href="/in-ear-monitors/">in-ear monitor guide</a>.</p>')

def mics_guides_block():
    return ('<section class="prose guides-block" id="guides">'
            '<h2>Guides</h2><ul>'
            '<li><a href="/microphones/wedge-placement/"><strong>Monitor wedge placement by mic pattern</strong></a> — '
            'cardioid, supercardioid, hypercardioid and omni, with diagrams and a comparison table.</li>'
            '<li><a href="/microphones/fitting-guide/"><strong>Fitting lavs, headsets and earsets</strong></a> — '
            'six-step fitting order, movement test, and per-mic pages.</li>'
            '</ul></section>')

def howto_fitting():
    # EXAMPLE PLACEHOLDER: the guide text is not included in this repository.
    steps = [('Step 1', 'Example step'), ('Step 2', 'Example step')]
    return {'@type': 'HowTo', 'name': 'Example fitting guide', 'description': 'Example placeholder.',
        'step': [{'@type': 'HowToStep', 'position': i + 1, 'name': n_, 'text': t_} for i, (n_, t_) in enumerate(steps)]}
# ---------- SVG diagrams (fix1: no overlapping labels) ----------
def _stage_labels():
    return (
        '<text x="360" y="22" text-anchor="middle" fill="#9aa3b2" font-size="13" font-family="system-ui,sans-serif" letter-spacing="0.1em">AUDIENCE / DOWNSTAGE</text>'
        '<text x="360" y="512" text-anchor="middle" fill="#9aa3b2" font-size="13" font-family="system-ui,sans-serif" letter-spacing="0.1em">UPSTAGE / BAND</text>'
    )

def _singer(y=445):
    return (
        '<g transform="translate(360,%d)">'
        '<circle cx="0" cy="-16" r="14" fill="#1e222b" stroke="#e8eaef" stroke-width="2"/>'
        '<path d="M-24 6 Q0 22 24 6" fill="none" stroke="#e8eaef" stroke-width="2"/>'
        '<text x="0" y="42" text-anchor="middle" fill="#e8eaef" font-size="13" font-weight="700" font-family="system-ui,sans-serif">SINGER</text>'
        '</g>'
    ) % y

def _mic(label, y=330, sub1='grille \u2192 mouth', sub2='rear \u2192 wedge', label_x=495):
    # Mic body at center; name/sub labels in a clear callout to the right (outside polar shapes)
    return (
        '<g transform="translate(360,%d)">'
        '<rect x="-9" y="-48" width="18" height="62" rx="5" fill="#2a2f3a" stroke="#e8eaef" stroke-width="1.5"/>'
        '<ellipse cx="0" cy="20" rx="14" ry="12" fill="#9aa3b2" stroke="#e8eaef" stroke-width="1.5"/>'
        '<ellipse cx="0" cy="20" rx="8" ry="7" fill="#171a21"/>'
        '</g>'
        '<rect x="%d" y="%d" width="175" height="58" rx="8" fill="#0f1115" stroke="#2a2f3a" stroke-width="1"/>'
        '<text x="%d" y="%d" fill="#e8eaef" font-size="13" font-weight="700" font-family="system-ui,sans-serif">%s</text>'
        '<text x="%d" y="%d" fill="#9aa3b2" font-size="11" font-family="system-ui,sans-serif">%s</text>'
        '<text x="%d" y="%d" fill="#9aa3b2" font-size="11" font-family="system-ui,sans-serif">%s</text>'
    ) % (y, label_x, y - 40, label_x + 12, y - 20, e(label), label_x + 12, y - 2, e(sub1), label_x + 12, y + 14, e(sub2))

def _wedge(x=360, y=88, label_side='right', rotate=0, aim_at=None):
    """Floor-wedge icon. Arrows default point +Y (down toward singer).
    Pass aim_at=(tx,ty) or rotate=degrees to turn the box+arrows toward the singer."""
    if aim_at is not None:
        tx, ty = aim_at
        ang = math.degrees(math.atan2(ty - y, tx - x))
        rotate = ang - 90.0
    if label_side == 'right':
        label = '<text x="82" y="5" fill="#33d17a" font-size="11" font-family="system-ui,sans-serif">aimed at singer</text>'
    elif label_side == 'left':
        label = '<text x="-82" y="5" text-anchor="end" fill="#33d17a" font-size="11" font-family="system-ui,sans-serif">aimed at singer</text>'
    else:
        label = ''
    rot_s = (' rotate(%.1f)' % rotate) if abs(float(rotate)) > 0.05 else ''
    return (
        '<g transform="translate(%d,%d)%s">'
        '<rect x="-58" y="-22" width="116" height="44" rx="7" fill="#1e222b" stroke="#ffb020" stroke-width="2"/>'
        '<text x="0" y="5" text-anchor="middle" fill="#ffb020" font-size="14" font-weight="700" font-family="system-ui,sans-serif">WEDGE</text>'
        '<path d="M-22 28 L-22 46 M-22 46 L-27 39 M-22 46 L-17 39" stroke="#33d17a" stroke-width="2" fill="none"/>'
        '<path d="M0 28 L0 46 M0 46 L-5 39 M0 46 L5 39" stroke="#33d17a" stroke-width="2" fill="none"/>'
        '<path d="M22 28 L22 46 M22 46 L17 39 M22 46 L27 39" stroke="#33d17a" stroke-width="2" fill="none"/>'
        '%s</g>'
    ) % (x, y, rot_s, label)

def _load_wedge_svg(filename):
    return (_GUIDE_DIR / filename).read_text(encoding='utf-8').strip()

def _wedge_diagram(filename, labelledby, caption):
    return (
        '<div class="diagram-wrap" aria-labelledby="%s">'
        '%s'
        '<p class="diagram-cap" id="%s">%s</p>'
        '</div>'
    ) % (labelledby, _load_wedge_svg(filename), labelledby, caption)

def svg_cardioid():
    return _wedge_diagram(
        'wedge-cardioid.svg',
        'diag-cardioid',
        'Example placeholder diagram caption.',
    )

def svg_supercardioid():
    return _wedge_diagram(
        'wedge-supercardioid.svg',
        'diag-super',
        'Example placeholder diagram caption.',
    )

def svg_hypercardioid():
    return _wedge_diagram(
        'wedge-hypercardioid.svg',
        'diag-hyper',
        'Example placeholder diagram caption.',
    )

def svg_omni():
    return _wedge_diagram(
        'wedge-omni.svg',
        'diag-omni',
        'Example placeholder diagram caption.',
    )


def wedge_aim(kind):
    # EXAMPLE PLACEHOLDER: the guide text is not included in this repository.
    return ('<aside class="guide-callout wedge-aim" role="note"><strong>Wedge aim:</strong> %s</aside>' % kind)
# ---------- Page bodies ----------
def wedge_hub_body():
    # EXAMPLE PLACEHOLDER: the guide text is not included in this repository.
    inner = ('<section class="block"><h2>Example section</h2><p>EXAMPLE PLACEHOLDER: the guide text is not included in this repository.</p></section>')
    return guide_shell(
        crumbs_html([('Library', '/'), ('Microphones', '/microphones/'), ('Guide', None)]),
        'Guide', 'Example guide page',
        'EXAMPLE PLACEHOLDER: the guide text is not included in this repository.',
        '', inner, '')

def _angle_note_super():
    # EXAMPLE PLACEHOLDER: the guide text is not included in this repository.
    return ''

def cardioid_body():
    # EXAMPLE PLACEHOLDER: the guide text is not included in this repository.
    inner = (svg_cardioid() + wedge_aim('cardioid') + '<section class="block"><h2>Example section</h2><p>EXAMPLE PLACEHOLDER: the guide text is not included in this repository.</p></section>')
    return guide_shell(
        crumbs_html([('Library', '/'), ('Microphones', '/microphones/'), ('Guide', None)]),
        'Guide', 'Example guide page',
        'EXAMPLE PLACEHOLDER: the guide text is not included in this repository.',
        '', inner, '')

def supercardioid_body():
    # EXAMPLE PLACEHOLDER: the guide text is not included in this repository.
    inner = (svg_supercardioid() + wedge_aim('supercardioid') + '<section class="block"><h2>Example section</h2><p>EXAMPLE PLACEHOLDER: the guide text is not included in this repository.</p></section>')
    return guide_shell(
        crumbs_html([('Library', '/'), ('Microphones', '/microphones/'), ('Guide', None)]),
        'Guide', 'Example guide page',
        'EXAMPLE PLACEHOLDER: the guide text is not included in this repository.',
        '', inner, '')
def hypercardioid_body():
    # EXAMPLE PLACEHOLDER: the guide text is not included in this repository.
    inner = (svg_hypercardioid() + wedge_aim('hypercardioid') + '<section class="block"><h2>Example section</h2><p>EXAMPLE PLACEHOLDER: the guide text is not included in this repository.</p></section>')
    return guide_shell(
        crumbs_html([('Library', '/'), ('Microphones', '/microphones/'), ('Guide', None)]),
        'Guide', 'Example guide page',
        'EXAMPLE PLACEHOLDER: the guide text is not included in this repository.',
        '', inner, '')

def omni_body():
    # EXAMPLE PLACEHOLDER: the guide text is not included in this repository.
    inner = (svg_omni() + wedge_aim('omnidirectional') + '<section class="block"><h2>Example section</h2><p>EXAMPLE PLACEHOLDER: the guide text is not included in this repository.</p></section>')
    return guide_shell(
        crumbs_html([('Library', '/'), ('Microphones', '/microphones/'), ('Guide', None)]),
        'Guide', 'Example guide page',
        'EXAMPLE PLACEHOLDER: the guide text is not included in this repository.',
        '', inner, '')
def fitting_hub_body():
    # EXAMPLE PLACEHOLDER: the guide text is not included in this repository.
    inner = ('<section class="block"><h2>Example section</h2><p>EXAMPLE PLACEHOLDER: the guide text is not included in this repository.</p></section>')
    return guide_shell(
        crumbs_html([('Library', '/'), ('Microphones', '/microphones/'), ('Guide', None)]),
        'Guide', 'Example guide page',
        'EXAMPLE PLACEHOLDER: the guide text is not included in this repository.',
        '', inner, '')


def lavalier_body():
    # EXAMPLE PLACEHOLDER: the guide text is not included in this repository.
    inner = ('<section class="block"><h2>Example section</h2><p>EXAMPLE PLACEHOLDER: the guide text is not included in this repository.</p></section>')
    return guide_shell(
        crumbs_html([('Library', '/'), ('Microphones', '/microphones/'), ('Guide', None)]),
        'Guide', 'Example guide page',
        'EXAMPLE PLACEHOLDER: the guide text is not included in this repository.',
        '', inner, '')



TAPE_PRODUCTS_HTML = ''  # EXAMPLE PLACEHOLDER: the guide text is not included in this repository.


def headset_body():
    # EXAMPLE PLACEHOLDER: the guide text is not included in this repository.
    inner = ('<section class="block"><h2>Example section</h2><p>EXAMPLE PLACEHOLDER: the guide text is not included in this repository.</p></section>')
    return guide_shell(
        crumbs_html([('Library', '/'), ('Microphones', '/microphones/'), ('Guide', None)]),
        'Guide', 'Example guide page',
        'EXAMPLE PLACEHOLDER: the guide text is not included in this repository.',
        '', inner, '')


def earset_body():
    # EXAMPLE PLACEHOLDER: the guide text is not included in this repository.
    inner = ('<section class="block"><h2>Example section</h2><p>EXAMPLE PLACEHOLDER: the guide text is not included in this repository.</p></section>')
    return guide_shell(
        crumbs_html([('Library', '/'), ('Microphones', '/microphones/'), ('Guide', None)]),
        'Guide', 'Example guide page',
        'EXAMPLE PLACEHOLDER: the guide text is not included in this repository.',
        '', inner, '')



# path, title, desc, body_fn, crumbs, extra_schema ('howto'|None)
PAGES = [
    (
     '/microphones/wedge-placement/',
     'Wedge Placement by Mic Pattern | Live Mix Settings',
     'Example placeholder guide page. Guide text is not included.',
     wedge_hub_body,
     [('Library', '/'), ('Microphones', '/microphones/'), ('Wedge placement', '/microphones/wedge-placement/')],
     None,
     ),
    (
     '/microphones/wedge-placement/cardioid/',
     'Cardioid Wedge Placement (SM58) | Live Mix Settings',
     'Example placeholder guide page. Guide text is not included.',
     cardioid_body,
     [('Library', '/'), ('Microphones', '/microphones/'), ('Wedge placement', '/microphones/wedge-placement/'), ('Cardioid', '/microphones/wedge-placement/cardioid/')],
     None,
     ),
    (
     '/microphones/wedge-placement/supercardioid/',
     'Supercardioid Wedge Placement | Live Mix Settings',
     'Example placeholder guide page. Guide text is not included.',
     supercardioid_body,
     [('Library', '/'), ('Microphones', '/microphones/'), ('Wedge placement', '/microphones/wedge-placement/'), ('Supercardioid', '/microphones/wedge-placement/supercardioid/')],
     None,
     ),
    (
     '/microphones/wedge-placement/hypercardioid/',
     'Hypercardioid Wedge Placement | Live Mix Settings',
     'Example placeholder guide page. Guide text is not included.',
     hypercardioid_body,
     [('Library', '/'), ('Microphones', '/microphones/'), ('Wedge placement', '/microphones/wedge-placement/'), ('Hypercardioid', '/microphones/wedge-placement/hypercardioid/')],
     None,
     ),
    (
     '/microphones/wedge-placement/omnidirectional/',
     'Omni Mics and Wedges | Live Mix Settings',
     'Example placeholder guide page. Guide text is not included.',
     omni_body,
     [('Library', '/'), ('Microphones', '/microphones/'), ('Wedge placement', '/microphones/wedge-placement/'), ('Omnidirectional', '/microphones/wedge-placement/omnidirectional/')],
     None,
     ),
    (
     '/microphones/fitting-guide/',
     'Fitting Lavs, Headsets and Earsets | Live Mix Settings',
     'Example placeholder guide page. Guide text is not included.',
     fitting_hub_body,
     [('Library', '/'), ('Microphones', '/microphones/'), ('Fitting guide', '/microphones/fitting-guide/')],
     'howto',
     ),
    (
     '/microphones/fitting-guide/lavalier/',
     'Lavalier Mic Fitting | Live Mix Settings',
     'Example placeholder guide page. Guide text is not included.',
     lavalier_body,
     [('Library', '/'), ('Microphones', '/microphones/'), ('Fitting guide', '/microphones/fitting-guide/'), ('Lavalier', '/microphones/fitting-guide/lavalier/')],
     None,
     ),
    (
     '/microphones/fitting-guide/headset/',
     'Headset Mic Fitting | Live Mix Settings',
     'Example placeholder guide page. Guide text is not included.',
     headset_body,
     [('Library', '/'), ('Microphones', '/microphones/'), ('Fitting guide', '/microphones/fitting-guide/'), ('Headset', '/microphones/fitting-guide/headset/')],
     None,
     ),
    (
     '/microphones/fitting-guide/earset/',
     'Earset Mic Fitting | Live Mix Settings',
     'Example placeholder guide page. Guide text is not included.',
     earset_body,
     [('Library', '/'), ('Microphones', '/microphones/'), ('Fitting guide', '/microphones/fitting-guide/'), ('Earset', '/microphones/fitting-guide/earset/')],
     None,
     ),
]
