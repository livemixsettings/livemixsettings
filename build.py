#!/usr/bin/env python3
"""Live Mix Settings static site generator. No dependencies: python3 build.py -> ./site/
Data lives in data/: mixers.json, sources/<source>.json (generic settings),
cards/<mixer>--<source>.json (one file per card, can override any generic field)."""
import json, os, shutil, html, glob, datetime, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eqviz, compviz, fxviz, gateviz, hpfviz, mdlite
import guides
ROOT = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(ROOT, 'data'); OUT = os.path.join(ROOT, 'site')
# Ask a Question form endpoint (Formspree). Empty = no backend: the form shows "Questions open when the site launches" and sends nothing.
# Formspree delivers submissions to ask@livemixsettings.com. Don't put a personal email here.
ASK_FORM_ACTION = ''  # Formspree form ID removed for the public repo; empty = no backend
CONTACT_EMAIL = 'ask@livemixsettings.com'
# Affiliate links: ON when at least one store template is filled. Each gear item gets one link per store that has a URL
# template ({q} = URL-encoded product name). Empty templates are skipped. Reverb goes through Awin deep links (see aff_url).
# Public tracking IDs only — never put passwords/tokens in this file.
# Awin/Reverb: programme joined and MID verified (see AWIN_REVERB_MID below). Links come from data/reverb-links.json.
SHOW_AFFILIATE_LINKS = False  # affiliate links off in the public repo (IDs removed). Set True after filling in your own IDs.
AWIN_PUBLISHER_ID = ''  # your Awin publisher ID (removed for the public repo)
AWIN_REVERB_MID = ''      # Reverb's Awin merchant ID (removed for the public repo)
# Sample only (2026-12-04: if Reverb is ready, start adding the links). One product, card Common gear.
# Destination is the Reverb product page, wrapped in an Awin deep link. Preview only.
REVERB_SAMPLE = {
    # 'Example Mic': 'https://reverb.com/p/example-product',
}
# Site-wide Reverb links (2026-12-04: make the link for all products across the entire site, especially the
# ones that zzounds didnt have a product"). One central file: data/reverb-links.json, keyed by the exact product name
# used on cards, /microphones/ and the IEM gear list. kind=catalog is a Reverb /p/ product page; kind=search is a
# Reverb marketplace search fallback. Every destination is wrapped in an Awin deep link by reverb_awin_url().
_RV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'reverb-links.json')
REVERB_LINKS = {k: v['url'] for k, v in (json.load(open(_RV_PATH)).get('products') or {}).items() if v.get('url')} if os.path.isfile(_RV_PATH) else {}
REVERB_LINKS.update(REVERB_SAMPLE)  # SM58 stays on its product page

def reverb_dest(name):
    return REVERB_LINKS.get(name)
ZZOUNDS_AFF_CODE = ''   # your zZounds affiliate code (removed for the public repo); keep two dashes in a--CODE
# Guitar Center (Impact) stays empty until the program is approved; add your Impact site verification meta tag to <head> if needed.
AFFILIATE_STORES = [
    ('reverb', 'Reverb', ''),  # search-template stays empty; sample uses a product-page deep link below
    ('zzounds', 'zZounds', f'https://www.zzounds.com/a--{ZZOUNDS_AFF_CODE}?q={{q}}'),
    ('guitar-center', 'Guitar Center', ''),
]
# Search measurement: HTML-tag method. Prefer DNS TXT for a Domain property when someone can click in the registrar/Cloudflare.
# Leave empty until you paste the token from Search Console / Bing Webmaster (do not invent tokens).
GOOGLE_SITE_VERIFICATION = ''  # meta name="google-site-verification" content="..."
BING_SITE_VERIFICATION = ''    # meta name="msvalidate.01" content="..."
SITE_NAME = 'Live Mix Settings'
# SEO: the ONE constant to swap when the domain is bought. No trailing slash. Canonicals, og:url, og:image, JSON-LD,
# sitemap.xml and robots.txt are all built from it as absolute URLs. TODO: 'https://livemixsettings.com' (or the bought domain).
BASE_URL = 'https://livemixsettings.com'
OG_IMAGE = '/static/og-default.png'  # 1200x630 share image
LOGO = '/static/logo-512.png'  # 512x512 square logo (Organization / publisher logo in JSON-LD); SVG twin: /static/logo.svg
ORG_ID = BASE_URL + '/#organization'
INSTAGRAM_URL = 'https://www.instagram.com/livemixsettings/'
ORG = {"@type": "Organization", "@id": ORG_ID, "name": SITE_NAME, "url": BASE_URL + '/',
       "logo": {"@type": "ImageObject", "url": BASE_URL + LOGO, "width": 512, "height": 512},
       "description": "Free live sound starting settings for digital consoles: HPF, gate, EQ and compression, explained in plain English.",
       "sameAs": [INSTAGRAM_URL]}
PUBLISHER = {"@type": "Organization", "@id": ORG_ID, "name": SITE_NAME, "url": BASE_URL + '/', "logo": {"@type": "ImageObject", "url": BASE_URL + LOGO, "width": 512, "height": 512}}
# Gear links for card "Common gear" blocks: one central file. Fill affiliateUrl there when a program is approved.
GEAR_LINKS = {k: v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'gear-links.json'))).items() if not k.startswith('_')}
# zZounds item-code cache (data/zzounds-items.json). Widen the sample sets after review.
_ZZ_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'zzounds-items.json')
ZZOUNDS_ITEMS = json.load(open(_ZZ_PATH)) if os.path.isfile(_ZZ_PATH) else {'mics': {}, 'cardGear': {}}

def zz_record(name, section):
    rec = (ZZOUNDS_ITEMS.get(section) or {}).get(name) or {}
    return rec

def zz_item_url(rec):
    """Affiliate product URL. Only exact, in-stock matches with a code and price."""
    if not rec or rec.get('confidence') != 'exact' or rec.get('available') is False:
        return None
    if rec.get('link') is False:  # e.g. PA821B: exact match, left unlinked on purpose
        return None
    code = rec.get('itemCode')
    if not code or rec.get('price') is None:
        return None
    url = f'https://www.zzounds.com/a--{ZZOUNDS_AFF_CODE}/item--{code}'
    if rec.get('siid'):
        url += f'?siid={rec["siid"]}'
    return url

# Rollout: every exact, in-stock, priced match. Close matches (including e835) are not linked.
MIC_ZZ_SAMPLE = frozenset(name for name, rec in (ZZOUNDS_ITEMS.get('mics') or {}).items() if zz_item_url(rec))
CARD_ZZ_ALL = True  # every card uses item URLs; no search-template ?q= links
# Rollout: the 7 approved exact IEM matches. PA821B is exact but left unlinked.
IEM_ZZ_SAMPLE = frozenset({
    'Shure SE215',
    'Sennheiser IE 100 PRO',
    'Shure SE425',
    'Shure SE846 Gen 2',
    'Sennheiser XSW IEM Set',
    'Shure PSM 300 (P3TRA215CL)',
    'Sennheiser ew IEM G4',
})

# Official maker IEM photos (manifest in data/iem-photos.json; files in static/iems/).
IEM_PHOTOS = {row['id']: row for row in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'iem-photos.json'))) if row.get('id')}
IEM_PHOTOS_ENABLED = frozenset(IEM_PHOTOS)  # all 28 after SE215 sample approval
IEM_PHOTO_LIGHT_BRANDS = frozenset({'shure', 'sennheiser'})

def iem_photo_html(p):
    """Product photo for an IEM gear card, or empty when not enabled / no file."""
    row = IEM_PHOTOS.get(p.get('id'))
    if not row or p.get('id') not in IEM_PHOTOS_ENABLED:
        return ''
    fname = row.get('file') or ''
    src_path = os.path.join(ROOT, 'static', 'iems', fname)
    if not fname or not os.path.isfile(src_path):
        return ''
    alt = row.get('altText') or p.get('name') or ''
    w, h = int(row['width']), int(row['height'])
    raw = (p.get('brand') or row.get('id') or '')
    brand = raw.split()[0].lower() if raw else ''
    if '-' in brand:
        brand = brand.split('-')[0]
    light = ' iem-photo-light' if brand in IEM_PHOTO_LIGHT_BRANDS else ''
    return (f'<img class="iem-photo{light}" src="/static/iems/{e(fname)}" alt="{e(alt)}" '
            f'width="{w}" height="{h}" loading="lazy" decoding="async">')

# What each console's cards were checked against (shown in the "Last checked" line under the card H1)
CHECKED_AGAINST = {'x32': 'the Behringer X32 / Midas M32 user manuals', 'xr18': 'the Behringer X AIR (XR18) user manual', 'avantis': 'the V1.30 Firmware Reference Guide; current Avantis firmware is V2.03'}
AUTHOR = {"@type": "Organization", "name": "Rock The Boat Studio"}
TODAY = datetime.date.today().isoformat()
e = html.escape

def load(p): return json.load(open(p))
mixers = load(f'{D}/mixers.json'); MIX = {m['slug']: m for m in mixers}
sources = {os.path.basename(p)[:-5]: load(p) for p in sorted(glob.glob(f'{D}/sources/*.json'))}
cites = load(f'{D}/citations.json')
# Skill levels. Cards without a skillLevel default to beginner: the six core steps on every card are beginner material,
# and the intermediate/advanced material lives in the optional goingFurther tips.
DEFAULT_SKILL = 'beginner'
SKILL_LABEL = {'beginner': 'Beginner', 'novice': 'Intermediate', 'intermediate': 'Intermediate', 'advanced': 'Advanced'}
def skill_key(v): return 'intermediate' if v in ('novice', 'intermediate') else (v if v in SKILL_LABEL else DEFAULT_SKILL)
def skill_tag(v): k = skill_key(v); return f'<span class="skill skill-{k}">{SKILL_LABEL[k]}</span>'
NAV = [('/', 'Library'), ('/faq/', 'FAQ'), ('/glossary/', 'Know the Lingo'), ('/line-check/', 'Line Check'), ('/in-ear-monitors/', 'In-Ear Monitors'), ('/microphones/', 'Mics'), ('/about/', 'About'), ('/ask/', 'Ask')]
# How people search for each source (titles, anchors). Card H1s keep the short names.
SEARCH_NAME = {'kick': 'Kick Drum', 'snare': 'Snare Drum', 'toms': 'Toms', 'overheads': 'Drum Overheads', 'bass-di': 'Bass DI',
               'electric-guitar': 'Electric Guitar', 'acoustic-guitar': 'Acoustic Guitar', 'keys': 'Keys', 'male-vocal': 'Male Vocal',
               'female-vocal': 'Female Vocal', 'backing-vocals': 'Backing Vocals',
               'speaker-presenter': 'Speaker / Presenter', 'choir': 'Choir', 'hi-hat': 'Hi-hat', 'violin': 'Violin'}
# Related sources for internal links (only ones that exist on the same console are shown)
RELATED = {'kick': ['snare', 'toms', 'bass-di', 'overheads'], 'snare': ['kick', 'toms', 'overheads'], 'toms': ['kick', 'snare', 'overheads'],
           'overheads': ['snare', 'toms', 'kick'], 'bass-di': ['kick', 'electric-guitar', 'keys'], 'electric-guitar': ['bass-di', 'acoustic-guitar', 'keys'],
           'acoustic-guitar': ['electric-guitar', 'male-vocal', 'female-vocal'], 'keys': ['acoustic-guitar', 'electric-guitar', 'bass-di'],
           'male-vocal': ['female-vocal', 'backing-vocals', 'acoustic-guitar'], 'female-vocal': ['male-vocal', 'backing-vocals', 'acoustic-guitar'],
           'backing-vocals': ['male-vocal', 'female-vocal', 'keys'],
           'speaker-presenter': ['male-vocal', 'female-vocal'],
           'choir': ['speaker-presenter', 'male-vocal', 'female-vocal'],
           'hi-hat': ['snare', 'overheads'],
           'violin': ['acoustic-guitar']}
SRC_ORDER = ['example-source', 'kick','snare','hi-hat','toms','overheads','bass-di','electric-guitar','acoustic-guitar','violin','keys','male-vocal','female-vocal','backing-vocals','speaker-presenter','choir']

def deep_merge(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out

cards = []
for p in sorted(glob.glob(f'{D}/cards/*.json')):
    c = load(p); s = sources[c['source']]; m = MIX[c['mixer']]
    merged = deep_merge(s, c.get('overrides', {}))
    modes = []
    for md in c.get('modes', []):  # e.g. overheads Mode A / Mode B: each mode's overrides deep-merge on top of the card
        ov = {k: v for k, v in md.get('overrides', {}).items() if k != 'cites'}
        modes.append(dict(deep_merge(merged, ov), mode=md))
    if modes:  # the card-level values (tile, meta description, search) follow the default mode
        dm = next((x for x in modes if x['mode']['id'] == c.get('defaultMode')), modes[0])
        merged = {k: v for k, v in dm.items() if k != 'mode'}
    merged['modes'] = modes
    merged.update(mixer=m, card=c, url=f"/{m['slug']}/{s['slug']}/")
    merged['skill'] = skill_key(c.get('skillLevel', DEFAULT_SKILL)); merged['further'] = c.get('goingFurther', [])
    merged['levels'] = sorted({merged['skill']} | {skill_key(g.get('skillLevel')) for g in merged['further']}, key=list(SKILL_LABEL).index)
    cards.append(merged)
cards.sort(key=lambda c: (list(MIX).index(c['mixer']['slug']), SRC_ORDER.index(c['slug']) if c['slug'] in SRC_ORDER else 99))

def abs_url(path): return BASE_URL + path

def jsonld(*objs):
    """JSON-LD script tags. json.dumps guarantees valid JSON; '</' is escaped so text can't close the script tag."""
    return ''.join('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", **o}, ensure_ascii=False).replace('</', '<\\/') + '</script>' for o in objs)

def crumbs_ld(items):
    """items = [(name, path), ...] from Home down to the current page."""
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": abs_url(u)} for i, (n, u) in enumerate(items)]}

SEO_LOG = []  # (path, title, desc) for the build-time length/uniqueness check


def externalize_links(html_):
    """Add target=_blank rel=noopener noreferrer to off-site http(s) links; leave internal alone."""
    def fix(m):
        attrs = m.group(1)
        hm = re.search(r'\bhref="([^"]*)"', attrs)
        if not hm:
            return m.group(0)
        href = hm.group(1)
        if not (href.startswith('http://') or href.startswith('https://')):
            return m.group(0)
        host = href.split('/', 3)[2].lower() if '//' in href else ''
        if host.endswith('livemixsettings.com') or host.endswith('livemixsettings.pages.dev') or host == 'livemixsettings.com':
            return m.group(0)
        # strip existing target/rel so we can rebuild cleanly; keep other attrs
        attrs2 = re.sub(r'\s*\btarget="[^"]*"', '', attrs)
        rel_m = re.search(r'\brel="([^"]*)"', attrs2)
        tokens = set()
        if rel_m:
            tokens.update(rel_m.group(1).split())
            attrs2 = re.sub(r'\s*\brel="[^"]*"', '', attrs2)
        tokens.update(['noopener', 'noreferrer'])
        # preserve sponsored/nofollow when already present
        rel = ' '.join(sorted(tokens, key=lambda t: {'noopener':0,'noreferrer':1,'nofollow':2,'sponsored':3}.get(t, 9)))
        # preferred order: noopener noreferrer then others
        ordered = []
        for t in ('me', 'noopener', 'noreferrer', 'nofollow', 'sponsored'):
            if t in tokens and t not in ordered:
                ordered.append(t)
        for t in tokens:
            if t not in ordered:
                ordered.append(t)
        rel = ' '.join(ordered)
        attrs2 = attrs2.rstrip()
        return f'<a{attrs2} target="_blank" rel="{rel}">'
    return re.sub(r'<a\b([^>]*)>', fix, html_)


def instagram_link(label, extra_class=''):
    """Plain Instagram profile link with a small monochrome glyph. rel=me for site identity."""
    cls = (' class="%s"' % extra_class) if extra_class else ''
    glyph = ('<svg class="ig-icon" xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" '
             'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
             '<rect x="2" y="2" width="20" height="20" rx="5" ry="5"/>'
             '<circle cx="12" cy="12" r="5"/>'
             '<circle cx="17.5" cy="6.5" r="1.2" fill="currentColor" stroke="none"/>'
             '</svg>')
    return f'<a{cls} href="{INSTAGRAM_URL}" rel="me noopener" target="_blank">{glyph}{label}</a>'

def page(title, desc, body, path, extra_head='', og_type='website', noindex=False):
    SEO_LOG.append((path, title, desc, noindex))
    robots = '<meta name="robots" content="noindex">' if noindex else ''
    canon = '' if noindex else f'<link rel="canonical" href="{abs_url(path)}">'
    verify = ''
    if GOOGLE_SITE_VERIFICATION:
        verify += f'<meta name="google-site-verification" content="{e(GOOGLE_SITE_VERIFICATION)}">'
    if BING_SITE_VERIFICATION:
        verify += f'<meta name="msvalidate.01" content="{e(BING_SITE_VERIFICATION)}">'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">{verify}
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{robots}
{canon}
<meta property="og:site_name" content="{SITE_NAME}"><meta property="og:type" content="{og_type}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{abs_url(path)}"><meta property="og:image" content="{abs_url(OG_IMAGE)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Live Mix Settings: starting settings for the console in front of you"><meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{abs_url(OG_IMAGE)}">
<meta name="theme-color" content="#0f1115"><link rel="icon" href="/favicon.ico?v=2" sizes="any"><link rel="icon" href="/static/favicon-32.png?v=2" type="image/png" sizes="32x32"><link rel="icon" href="/static/favicon.svg?v=2" type="image/svg+xml"><link rel="apple-touch-icon" href="/static/apple-touch-icon.png"><link rel="stylesheet" href="/static/style.css">{extra_head}</head><body>
<header class="top"><div class="wrap nav"><a class="logo" href="/"><span class="dot"></span>Live&nbsp;Mix&nbsp;Settings</a>
<nav>{''.join(f'<a href="{u}"{' aria-current="page"' if u == path else ''}>{t}</a>' for u, t in NAV)}<a href="/#newsletter" class="btn-sm">Newsletter</a></nav></div></header>
<main>{body}</main>
<footer class="foot"><div class="wrap"><p><strong>Live Mix Settings</strong> &middot; Free starting settings for the console in front of you. Made in central Ohio by Rock The Boat Studio.</p>
<p class="foot-social">{instagram_link('Follow on Instagram: @livemixsettings', 'ig-link')}</p>
<p class="foot-links">{' &middot; '.join(f'<a href="{u}">{t}</a>' for u, t in NAV)}</p>
<p class="foot-links">Settings by console: {' &middot; '.join(f'<a href="/{m["slug"]}/">{e(m["short"])} starting settings</a>' for m in mixers if m['status'] == 'active')}</p>
<p class="muted">Every setting is a starting point, not a rule. Trust your ears, the room and the band. Some gear links are affiliate links; see <a href="/about/#disclosure">disclosure</a>. Not affiliated with Behringer, Midas, Allen &amp; Heath or Yamaha. <a href="/privacy/">Privacy</a> &middot; <a href="/contact/">Contact</a></p></div></footer>
<button type="button" class="to-top" aria-label="Back to top" title="Back to top" hidden><span aria-hidden="true">&#8593;</span></button>
<script src="/static/app.js" defer></script></body></html>'''

KIT_FORM_ACTION = ''  # Kit newsletter form URL (removed for the public repo)
NEWSLETTER = f'''<section id="newsletter" class="newsletter"><div class="wrap"><h2>Get new settings in your inbox</h2>
<p>New starting points, line-check tips and console how-tos. First issue coming soon. No spam, unsubscribe anytime.</p>
<form class="nl-form" action="{KIT_FORM_ACTION}" method="post"><label for="nl-email" class="sr">Email address</label><input id="nl-email" type="email" name="email_address" placeholder="you@example.com" autocomplete="email" required><button type="submit">Sign up</button></form>
<p class="muted small">You'll get one email to confirm. See the <a href="/privacy/#newsletter">privacy policy</a>.</p></div></section>'''

def tile(c, hpf_label=None):
    m, cd = c['mixer'], c['card']
    hpf = hpf_label if hpf_label is not None else c['hpf']['freq']
    text = ' '.join([m['name'], c['name'], c['group'], hpf, c['listen']]).lower()
    return f'''<a class="tile" href="{c['url']}" data-mixer="{m['slug']}" data-source="{c['slug']}" data-levels="{' '.join(c['levels'])}" data-text="{e(text)}">
<div class="tile-top"><span class="chip">{e(m['short'])}</span></div>
<div class="tile-tags">{skill_tag(c['skill'])}{f'<span class="gf-count">2 modes</span>' if len(c['modes']) == 2 else (f'<span class="gf-count">{len(c["modes"])} modes</span>' if c['modes'] else '')}{f'<span class="gf-count">+{len(c["further"])} going further</span>' if c['further'] else ''}</div>
<h3>{e(c['name'])}</h3><p class="muted">{e(c['group'])}</p>
<dl class="mini"><div><dt>HPF</dt><dd>{e(hpf)}</dd></div><div><dt>Comp</dt><dd>{e(c['comp']['ratio'])}</dd></div></dl></a>'''

def reverb_awin_url(dest):
    """Awin deep link to a specific Reverb page. Uses AWIN_PUBLISHER_ID and AWIN_REVERB_MID."""
    from urllib.parse import quote
    return (f'https://www.awin1.com/cread.php?awinmid={AWIN_REVERB_MID}'
            f'&awinaffid={AWIN_PUBLISHER_ID}&ued={quote(dest, safe="")}')

def aff_url(store_key, template, product_name):
    """Build a store affiliate URL. Reverb via Awin only when MID + publisher ID are both set and verified."""
    from urllib.parse import quote, quote_plus
    dest = template.format(q=quote_plus(product_name))
    if store_key == 'reverb':
        if not (AWIN_REVERB_MID and AWIN_PUBLISHER_ID):
            raise RuntimeError('Reverb/Awin template set but AWIN_REVERB_MID/AWIN_PUBLISHER_ID unverified — leave template empty')
        return (f'https://www.awin1.com/cread.php?awinmid={AWIN_REVERB_MID}'
                f'&awinaffid={AWIN_PUBLISHER_ID}&ued={quote(dest, safe="")}')
    return dest

def gear_html(c):
    stores = [(k, n, u) for k, n, u in AFFILIATE_STORES if u] if SHOW_AFFILIATE_LINKS else []
    use_item_links = SHOW_AFFILIATE_LINKS and CARD_ZZ_ALL
    def links(g):
        if use_item_links:
            bits = []
            href = zz_item_url(zz_record(g['name'], 'cardGear'))
            if href:
                bits.append(f'<a href="{e(href)}" rel="sponsored nofollow noopener" '
                            f'data-affiliate="zzounds" class="aff-link">zZounds</a>')
            dest = reverb_dest(g['name'])
            if dest:
                bits.append(f'<a href="{e(reverb_awin_url(dest))}" rel="sponsored nofollow noopener" '
                            f'data-affiliate="reverb" class="aff-link">Reverb</a>')
            if not bits:
                return ''
            return '<div class="aff">' + ''.join(bits) + '</div>'
        if not stores: return ''
        return '<div class="aff">' + ''.join(
            f'<a href="{e(aff_url(k, u, g["name"]))}" rel="sponsored nofollow noopener" data-affiliate="{k}" class="aff-link">{e(n)}</a>'
            for k, n, u in stores) + '</div>'
    def maker(g):
        gl = GEAR_LINKS.get(g['name'], {}); out = ''
        if gl.get('officialUrl'): out += f' <a class="maker-link" href="{e(gl["officialUrl"])}" rel="noopener">Maker\'s page</a>'
        if gl.get('affiliateUrl'): out += f' <a class="maker-link aff-link" href="{e(gl["affiliateUrl"])}" rel="sponsored noopener">{e(gl.get("affiliateProgram") or "Buy")}</a> <span class="link-note paid">Paid link: we may earn a commission</span>'
        return out
    if use_item_links:
        paid = (any(zz_item_url(zz_record(g['name'], 'cardGear')) for g in c['gear'])
                or any(reverb_dest(g['name']) for g in c['gear'])
                or any(GEAR_LINKS.get(g['name'], {}).get('affiliateUrl') for g in c['gear']))
    else:
        paid = bool(stores) or any(GEAR_LINKS.get(g['name'], {}).get('affiliateUrl') for g in c['gear'])
    if not c.get('gear'):
        return ''
    items = ''.join(f'''<li><div><strong>{e(g['name'])}</strong><span class="muted"> &middot; {e(g['type'])}</span>{maker(g)}</div>{links(g)}</li>''' for g in c['gear'])
    note = '<p class="muted small">Paid links: we may earn a commission. See the <a href="/about/#disclosure">disclosure</a>.</p>' if paid else ''
    iem = '<p class="muted small">Moving the band to in-ears? See the <a href="/in-ear-monitors/gear/">IEM gear list</a> and the <a href="/in-ear-monitors/">in-ear monitor guide</a>. Comparing mics? See the <a href="/microphones/">live microphone list</a>.</p>'
    return f'''<section class="block"><h2>Common gear for {e(c['name'])}</h2>{note}<ul class="gear">{items}</ul>{iem}</section>'''

def tip_html(t):
    """Escape tip text and turn bare URLs into links."""
    t = e(t or '')
    return re.sub(r'(https?://[^\s<>()]+[^\s<>().,;:!?)])', r'<a href="\1" rel="noopener">\1</a>', t)

def going_further(c):
    if not c['further']: return ''
    items = ''.join(f'''<li><div class="gf-head">{skill_tag(g.get('skillLevel'))}<strong>{e(g['tip'])}</strong></div>
<p>{tip_html(g['why'])}</p>{f'<p class="where">{tip_html(g["onConsole"])}</p>' if g.get('onConsole') else ''}</li>''' for g in c['further'])
    return f'''<details class="block going-further" id="going-further"><summary><h2>Going further <span class="muted">({len(c['further'])} optional tips)</span></h2></summary>
<p class="muted">Not needed to get a good start. Try these once the basics above sound right.</p><ul class="gf">{items}</ul></details>'''

LEVEL_FILTER = '<select id="fl" aria-label="Skill level"><option value="">All skill levels</option><option value="beginner">Beginner</option><option value="intermediate">Has intermediate tips</option><option value="advanced">Has advanced tips</option></select>'

def lc(name): return name.lower().replace(' di', ' DI')  # 'Bass DI' -> 'bass DI' in running text

def eq_table_bands(c):
    """EQ rows shown in tables; graph_only bands are drawn on the curve but not listed as settings."""
    return [b for b in c.get('eq') or [] if not b.get('graph_only')]


def label_svg(svg, text):
    """Give an inline SVG graph a descriptive accessible name (aria-label + <title>), e.g. 'EQ curve for kick drum on X32 / M32'."""
    # every top-level <svg> in the string (EQ renders a wide and a narrow copy for mobile)
    return re.sub(r'<svg([^>]*?)aria-label="[^"]*"([^>]*)>', lambda mo: f'<svg{mo.group(1)}aria-label="{e(text)}"{mo.group(2)}><title>{e(text)}</title>', svg)

def answer_summary_html(c, m):
    """Compact HPF / gate / EQ / comp block at the top of each card (answer-first for snippets)."""
    co, g = c['comp'], c['gate']
    eq_rows = ''.join(
        f'<tr><td data-l="Frequency">{e(b["freq"])}</td><td data-l="Gain">{e(b["gain"])}</td><td data-l="Q / width">{e(b["q"])}</td></tr>'
        for b in eq_table_bands(c)[:4])
    return (
        '<section class="block answer-summary" aria-label="Starting settings summary">'
        f'<table class="answer-kv"><tbody>'
        f'<tr><th scope="row">HPF</th><td>{e(c["hpf"]["freq"])}</td></tr>'
        f'<tr><th scope="row">Gate</th><td>{e(g.get("use") or "—")}</td></tr>'
        f'<tr><th scope="row">Comp</th><td>{e(co["ratio"])}</td></tr>'
        f'</tbody></table>'
        f'<div class="tablewrap answer-eq"><p class="muted small">Key EQ moves</p>'
        f'<table><thead><tr><th>Frequency</th><th>Gain</th><th>Q / width</th></tr></thead><tbody>{eq_rows}</tbody></table></div>'
        f'<p class="muted small">Starting point for the {e(m["short"])}. Dial these in, then adjust by ear in the full mix.</p>'
        '</section>'
    )

def steps_html(c, m, w, hl='h2', mode_label=''):
    """Steps 1-5 for one card (or one mode of a card). w = merged 'where this lives' text."""
    def where(k):
        if not w.get(k):
            return ''
        # Don't add a mixer lead-in when the body already has one, or when it is a
        # complete stand-alone how-to (XR18 Low Cut / EQ blurbs start this way).
        # A card can set whereForceLeadIn (e.g. ["hpf"]) to add the green
        # "On the {console}:" label anyway, keeping the body text the same.
        raw = c.get('card') or {}
        force = k in (raw.get('whereForceLeadIn') or c.get('whereForceLeadIn') or [])
        if not force and (w[k].startswith('On the ') or w[k].startswith('The XR18 ')
                or w[k].startswith('The channel EQ tab ')):
            return f'<p class="where">{e(w[k])}</p>'
        return f'<p class="where"><span>On the {e(m["short"])}:</span> {e(w[k])}</p>'
    g = c['gate']
    gate_rows = ''.join(f'<div><dt>{lab}</dt><dd>{e(g[k])}</dd></div>' for k, lab in [('use','Use'),('threshold','Threshold'),('attack','Attack'),('hold','Hold'),('release','Release'),('range','Range')] if g.get(k))
    eq_vis = eq_table_bands(c)
    show_eq_why = any((b.get('why') or '').strip() for b in eq_vis)
    if show_eq_why:
        eq_head = '<tr><th>Frequency</th><th>Gain</th><th>Q / width</th><th>Why</th></tr>'
        eq_rows = ''.join(f'<tr><td data-l="Frequency">{e(b["freq"])}</td><td data-l="Gain">{e(b["gain"])}</td><td data-l="Q / width">{e(b["q"])}</td><td data-l="Why">{e(b["why"])}</td></tr>' for b in eq_vis)
    else:
        eq_head = '<tr><th>Frequency</th><th>Gain</th><th>Q / width</th></tr>'
        eq_rows = ''.join(f'<tr><td data-l="Frequency">{e(b["freq"])}</td><td data-l="Gain">{e(b["gain"])}</td><td data-l="Q / width">{e(b["q"])}</td></tr>' for b in eq_vis)
    eq_note = f'<p>{e(c["eqNote"])}</p>' if c.get('eqNote') else ''
    co = c['comp']
    comp_rows = ''.join(f'<div><dt>{lab}</dt><dd>{e(co[k])}</dd></div>' for k, lab in [('ratio','Ratio'),('attack','Attack'),('release','Release'),('gr','Gain reduction')] if co.get(k) is not None and co.get(k) != '')
    who = f"{lc(SEARCH_NAME.get(c['slug'], c['name']))} on {m['short']}" + (f" ({mode_label})" if mode_label else '')
    sn_q = lc(SEARCH_NAME.get(c['slug'], c['name']))
    # 1–2 question-form headings (troubleshooting tone). Keep EQ/comp/FX as numbered short labels.
    hpf_q = f"What HPF for {sn_q} on the {m['short']}?"
    gate_q = f"Should I gate the {sn_q}?"
    hpf_svg = label_svg(hpfviz.render(c, m['slug']), f"High-pass filter curve for {who}")
    gate_svg = label_svg(gateviz.render(c, m['slug']), f"Gate transfer curve for {who}")
    eq_svg = label_svg(eqviz.render(c, m['slug']), f"EQ curve for {who}")
    comp_svg = label_svg(compviz.render(c, m['slug']), f"Compressor curve for {who}")
    fx_svg = label_svg(fxviz.render(c, m['slug']), f"FX send level for {who}")
    H = lambda n, t: f'<{hl} class="sh"><span class="step">{n}</span>{t}</{hl}>'
    return f'''<div class="grid2">
<section class="block">{H(1, e(hpf_q))}<p class="big">{e(c['hpf']['freq'])}</p>{hpf_svg}<p>{e(c['hpf']['why'])}</p>{where('hpf')}</section>
<section class="block">{H(2, e(gate_q))}{gate_svg}<dl class="kv">{gate_rows}</dl><p>{e(g['why'])}</p>{where('gate')}</section>
</div>
<section class="block">{H(3, 'EQ')}{eq_svg}<div class="tablewrap"><table><thead>{eq_head}</thead><tbody>{eq_rows}</tbody></table></div>{eq_note}{where('eq')}</section>
<div class="grid2">
<section class="block">{H(4, 'Compression')}{comp_svg}<dl class="kv">{comp_rows}</dl><p>{e(co['why'])}</p>{where('comp')}</section>
<section class="block">{H(5, 'FX send')}<p class="big sm">{e(c['fx']['send'])}</p>{fx_svg}<p>{e(c['fx']['why'])}</p>{where('fx')}</section>
</div>'''

def listen_html(c, m, hl='h2'):
    al = c.get('alignment')
    sub = 'h4' if hl == 'h3' else 'h3'
    al_html = (f'<{sub}>Phase and time alignment</{sub}><p>{e(al["check"])}</p><p class="muted">{e(al["why"])}</p>'
               + (f'<p class="where">{e(al["onConsole"])}</p>' if al.get('onConsole') else '')) if al else ''
    return f'<section class="block listen"><{hl} class="sh">&#127911; What to listen for</{hl}><p>{e(c["listen"])}</p>{al_html}</section>'

def modes_html(c, m, w):
    cd = c['card']; ms = c['modes']; dflt = cd.get('defaultMode', ms[0]['mode']['id'])
    tabs = ''.join(f'<button type="button" class="mode-tab" role="tab" id="tab-mode-{x["mode"]["id"].lower()}" aria-controls="mode-{x["mode"]["id"].lower()}" '
                   f'aria-selected="{"true" if x["mode"]["id"] == dflt else "false"}" tabindex="{0 if x["mode"]["id"] == dflt else -1}" data-mode="{x["mode"]["id"].lower()}">'
                   f'<b>Mode {e(x["mode"]["id"])}</b> {e(x["mode"]["label"])}</button>' for x in ms)
    panels = ''.join(f'''<section class="mode-panel" id="mode-{x["mode"]["id"].lower()}" data-mode-panel="{x["mode"]["id"].lower()}" aria-labelledby="tab-mode-{x["mode"]["id"].lower()}">
<h2 class="mode-h"><span class="mode-badge">Mode {e(x["mode"]["id"])}</span> {e(x["mode"]["label"])}{' <span class="muted mode-dflt">(default)</span>' if x["mode"]["id"] == dflt else ''}</h2>
<p class="mode-use"><strong>Use when:</strong> {e(x["mode"].get("useWhen", ""))}</p>
{steps_html(x, m, {**w, **x["mode"].get("where", {})}, 'h3', 'Mode ' + x["mode"]["id"] + ', ' + x["mode"]["label"].split(':')[0].lower())}{listen_html(x, m, 'h3')}</section>''' for x in ms)
    return f'''<section class="modes" data-modes data-default="{dflt.lower()}">
<div class="block which-mode"><h2>Which mode?</h2><p>{e(re.sub(r"^Which mode\?\s*", "", cd.get("whichMode", "")))}</p>
<div class="mode-tabs" role="tablist" aria-label="{e(c['name'])} mode" hidden>{tabs}</div></div>
{panels}</section>'''

# ---------- SEO helpers ----------
def fit(cands, lo, hi):
    """First candidate whose length is within [lo, hi]; else the longest one under hi; else the shortest, trimmed at a word."""
    for x in cands:
        if lo <= len(x) <= hi: return x
    under = [x for x in cands if len(x) <= hi]
    if under: return max(under, key=len)
    x = min(cands, key=len)
    return x[:hi - 1].rsplit(' ', 1)[0].rstrip(',;:') + '.'

def fit_title(cands): return fit(cands, 30, 60)
def fit_desc(cands): return fit(cands, 140, 160)

def src_date(c):
    """Last-modified date for a card: newest of its 'added' date and its data files' mtimes."""
    fs = [f"{D}/cards/{c['card']['mixer']}--{c['card']['source']}.json", f"{D}/sources/{c['card']['source']}.json"]
    ds = [datetime.date.fromtimestamp(os.path.getmtime(f)).isoformat() for f in fs if os.path.exists(f)]
    return max([c['card'].get('lastChecked') or c['card'].get('updated') or c['card'].get('added') or TODAY] + ds)

def mdate(*names): return max(datetime.date.fromtimestamp(os.path.getmtime(os.path.join(D, n))).isoformat() for n in names)

def checked_date(c):
    """Visible 'Last checked' date: the recorded verification date, else today. Same value feeds dateModified and sitemap lastmod."""
    return src_date(c)

def nice_date(iso):
    d = datetime.date.fromisoformat(iso); return f'{d.strftime("%b")} {d.day}, {d.year}'

# Glossary terms, for anchors on /glossary/ and "terms on this card" links
# Keep existing card-link labels and anchors when a heading is extended or merged.
GLOSS_ID_FREEZE = {
    'HPF / Low Cut / LCUT / LC': 'term-hpf-low-cut-lcut',
    'Insert / Insert A and B': 'term-insert',
}
GLOSS_CARD_TERM = {
    'HPF / Low Cut / LCUT / LC': 'HPF / Low Cut / LCUT',
    'Insert / Insert A and B': 'Insert',
}
# New glossary-only terms: do not auto-link them on setting cards.
GLOSS_CARD_SKIP = {
    'LPF / High Cut / HCut', 'PEQ', 'Filter slope (Butterworth / Bessel)', 'VEQ',
    'DI (direct box)', 'Phantom power / 48V', 'Pad', 'Scene', 'Show file / snapshot',
    'Recall safe / scene filter', 'Mute group', 'IEM (in-ear monitor)', 'Wedge',
    'Line check', 'Sound check', 'Dyn8', 'DEEP', 'RackExtra', 'Limiter', 'Pan', 'Bleed',
    'Polar pattern', 'Cardioid / supercardioid / hypercardioid / omnidirectional',
    'Proximity effect', 'Ring out', 'Condenser / dynamic / ribbon',
    'Lavalier / headset / earset', 'Ground lift', '+M (Pre Fader +M)', 'Sends on fader',
    'RF / UHF', 'Frequency coordination / scan and sync', 'WMAS', 'Guard band / duplex gap',
    'Digital audio links (AES50 / Ultranet / Dante / SLink / A-Net)',
    'Personal mixer (P16 / ME)', 'MixMode / Focus', 'Matrix', 'Gain staging',
    'dBFS / LUFS / true peak (dBTP) / SPL / dBA', 'NIOSH / OSHA / exchange rate / TWA',
    'Sibilance', 'Combinator', 'Talkback', 'Bodypack / transmitter / receiver',
    'Latency', 'Isolation', 'GEQ (graphic EQ)', 'Virtual soundcheck', 'User In',
    '3-to-1 rule', 'Ambient / audience mic', 'Preamp',
    'FOH (front of house)', 'Solo / PFL / AFL (PAFL)',
}

def gloss_plain(definition):
    t = re.sub(r'`([^`]+)`', r'\1', definition)
    t = re.sub(r'\*\*(.+?)\*\*', r'\1', t)
    t = re.sub(r'\s*\(\[Source\]\([^)]+\)\)\s*$', '', t)
    t = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', t)
    return re.sub(r'\s+', ' ', t).strip()

GLOSS = []
for ln in open(os.path.join(D, 'pages', 'glossary.md'), encoding='utf-8'):
    mo = re.match(r'^- \*\*(.+?)\*\*:\s*(.+)$', ln.strip())
    if not mo: continue
    term, definition = mo.group(1), mo.group(2)
    aliases = []
    for part in term.split(' / '):
        base = re.sub(r'\s*\(.*?\)', '', part).strip()
        if base: aliases.append(base)
        par = re.search(r'\((.*?)\)', part)
        if par and ' on ' not in par.group(1) and '/' not in par.group(1) and par.group(1).lower() != 'width': aliases.append(par.group(1))
    item = {'term': term, 'id': GLOSS_ID_FREEZE.get(term, 'term-' + mdlite.slugify(term)), 'aliases': aliases, 'def': gloss_plain(definition)}
    if term in GLOSS_CARD_TERM:
        item['card_term'] = GLOSS_CARD_TERM[term]
    GLOSS.append(item)
CORE_TERMS = {'HPF / Low Cut / LCUT', 'Gate', 'EQ', 'Compressor', 'Ratio', 'Threshold', 'Attack', 'Release', 'Send'}
# Original term order, so regrouping the glossary does not change "Terms on this card".
GLOSS_CARD_ORDER = [
    'Gain / trim', 'Headroom', 'Clipping', 'Feedback', 'FOH (front of house)',
    'HPF / Low Cut / LCUT', 'EQ', 'Bell / peak', 'Shelf', 'Q (width)', 'Gate',
    'Expander', 'Threshold', 'Range (Depth on Avantis)', 'Attack', 'Hold', 'Release',
    'Compressor', 'Ratio', 'GR (gain reduction)', 'Knee', 'Makeup gain', 'Send', 'Bus',
    'Aux', 'Return', 'Pre / post fader', 'DCA', 'Sidechain / key filter',
    'Solo / PFL / AFL (PAFL)', 'De-esser', 'Playback', 'Dynamic EQ',
    'Multiband compression', 'Parallel compression', 'Ducking', 'Key source', 'Insert',
    'Insert FX vs send FX', 'Transient', 'Expander ratio', 'Peak vs RMS', 'Subgroup',
    'Gang / link', 'Time alignment / channel delay', 'Polarity', 'dPack',
    'Intermodulation (intermod)',
]

def card_text(c):
    bits = [c['hpf'].get('why', ''), c['gate'].get('why', ''), c['comp'].get('why', ''), c['fx'].get('why', ''), c['fx'].get('send', ''), c.get('listen', '')]
    bits += [b.get('why', '') + ' ' + b.get('freq', '') + ' ' + b.get('q', '') for b in eq_table_bands(c)]
    bits += [g.get('tip', '') + ' ' + g.get('why', '') + ' ' + g.get('onConsole', '') for g in c['further']]
    for x in c['modes']: bits.append(card_text({**x, 'modes': [], 'further': []}))
    al = c.get('alignment') or {}
    bits += [al.get('check', ''), al.get('why', '')]
    return ' '.join(bits)

def gloss_card_label(g):
    return g.get('card_term', g['term'])

def card_terms(c, cap=14):
    txt = card_text(c); out = []
    by_term = {g['term']: g for g in GLOSS}
    by_label = {gloss_card_label(g): g for g in GLOSS}
    ordered = []
    seen = set()
    for name in GLOSS_CARD_ORDER:
        g = by_term.get(name) or by_label.get(name)
        if g and id(g) not in seen:
            ordered.append(g); seen.add(id(g))
    for g in GLOSS:
        if id(g) not in seen:
            ordered.append(g); seen.add(id(g))
    for g in ordered:
        # Keep card pages unchanged when adding glossary-only terms whose
        # aliases collide with existing card wording (Avantis Solo, solo/duo,
        # "solo it briefly", "at FOH" on bass DI). Skip new terms too.
        if g['term'] in GLOSS_CARD_SKIP or gloss_card_label(g) in GLOSS_CARD_SKIP:
            continue
        hit = gloss_card_label(g) in CORE_TERMS or g['term'] in CORE_TERMS
        for a in g['aliases']:
            if hit: break
            if len(a) <= 3 and a.isupper(): hit = re.search(r'(?<![\w-])' + re.escape(a) + r'(?![\w-])', txt) is not None
            else: hit = re.search(r'(?<![\w-])' + re.escape(a) + r's?(?![\w-])', txt, re.I) is not None
        if hit: out.append(g)
    return out[:cap]

def src_label(c): return SEARCH_NAME.get(c['slug'], c['name'])

def format_print_value(key, val):
    """Human-readable print values for nested FX/settings dicts and lists."""
    if isinstance(val, dict):
        if key == 'send_db':
            bits = []
            if val.get('label'): bits.append(str(val['label']))
            if val.get('min') is not None and val.get('max') is not None:
                bits.append(f"{val['min']} to {val['max']} dB")
            elif val.get('min') is not None:
                bits.append(f"{val['min']} dB")
            elif val.get('max') is not None:
                bits.append(f"{val['max']} dB")
            return ', '.join(bits) if bits else str(val)
        if key == 'reverb':
            parts = []
            if val.get('type'): parts.append(str(val['type']))
            if val.get('decay_s') is not None:
                t = f"decay {val['decay_s']} s"
                if val.get('decay_example'): t += ' (example)'
                parts.append(t)
            if val.get('predelay_ms') is not None:
                t = f"pre-delay {val['predelay_ms']} ms"
                if val.get('predelay_example'): t += ' (example)'
                parts.append(t)
            return ', '.join(parts) if parts else str(val)
        skip = {'decay_example', 'predelay_example', 'threshold_example'}
        parts = []
        for k, v in val.items():
            if k in skip or v is None:
                continue
            if k in ('type', 'label', 'use'):
                parts.append(str(v))
                continue
            name, unit = k, ''
            if name.endswith('_s'):
                name, unit = name[:-2], ' s'
            elif name.endswith('_ms'):
                name, unit = name[:-3], ' ms'
            elif name.endswith('_db'):
                name, unit = name[:-3], ' dB'
            parts.append(f"{name.replace('_', ' ')} {v}{unit}")
        return ', '.join(parts) if parts else str(val)
    if key == 'fx_slot':
        return f'Slot {val}'
    if isinstance(val, list):
        return ', '.join(format_print_value(key, x) if isinstance(x, (dict, list)) else str(x) for x in val)
    return str(val)

def print_settings_sheet(c, m):
    """Print-only settings, using the same merged values as the detailed card."""
    # Readable nested FX/settings values + compact one-page print styling for every setting card.
    labels = {'use': 'Use', 'threshold': 'Threshold', 'attack': 'Attack',
              'hold': 'Hold', 'release': 'Release', 'range': 'Range',
              'ratio': 'Ratio', 'gr': 'Gain reduction', 'send': 'Send',
              'send_db': 'Send level', 'reverb': 'Reverb', 'fx_slot': 'FX slot'}
    def cell(key, val):
        return e(format_print_value(key, val))
    def rows(values, keys=None):
        keys = keys if keys is not None else values.keys()
        return '<dl>' + ''.join(
            f'<div><dt>{e(labels.get(k, k.replace("_", " ").capitalize()))}</dt><dd>{cell(k, values[k])}</dd></div>'
            for k in keys if k in values and values[k] is not None
            and k not in ('why', 'onConsole', 'cites')
        ) + '</dl>'
    def section(title, values, keys=None):
        optional = any('optional' in str(v).lower() for v in values.values())
        return f'<section><h2>{title}{" — Optional" if optional else ""}</h2>{rows(values, keys)}</section>'
    def settings_blocks(values):
        eq_rows = ''.join(f'<tr><td>{e(b["freq"])}</td><td>{e(b["gain"])}</td><td>{e(b["q"])}</td></tr>' for b in eq_table_bands(values))
        return (f'<section><h2>HPF</h2><p>{e(values["hpf"]["freq"])}</p></section>'
                + section('Gate', values['gate'], ['use', 'threshold', 'attack', 'hold', 'release', 'range'])
                + '<section><h2>EQ</h2><table><thead><tr><th>Frequency</th><th>Gain</th><th>Q / width</th></tr></thead><tbody>' + eq_rows + '</tbody></table></section>'
                + section('Compression', values['comp']) + section('FX send', values['fx']))
    if c['modes']:
        default = c['card'].get('defaultMode', c['modes'][0]['mode']['id'])
        content = ''.join(
            f'<div class="print-mode"><h2 class="print-mode-heading">Mode {e(x["mode"]["id"])} — {e(x["mode"]["label"])}{" (default)" if x["mode"]["id"] == default else ""}</h2>'
            + settings_blocks(x) + '</div>' for x in c['modes'])
    else:
        content = settings_blocks(c)
    return (f'<article class="settings-sheet settings-sheet-compact" aria-label="Printable settings sheet"><header><p>Live Mix Settings · https://livemixsettings.com</p><p class="sheet-title">{e(m["short"])} {e(c["name"])}</p></header>'
            + content + '</article>')


def card_page(c):
    m, cd = c['mixer'], c['card']; w = {**m.get('where', {}), **cd.get('where', {})}
    co = c['comp']; sn = src_label(c)
    mode_cites = [k for x in c['modes'] for k in x['mode'].get('overrides', {}).get('cites', [])]
    ck = list(dict.fromkeys(c['cites'] + mode_cites + m.get('cites', []) + [k for g in c['further'] for k in g.get('cites', [])]))
    cite_html = ''.join(f'<li><a href="{e(cites[k]["url"])}" rel="noopener">{e(cites[k]["title"])}</a></li>' for k in ck)
    # internal links: same source on other consoles, related sources on this console, the hub, glossary terms
    same = [o for o in cards if o['slug'] == c['slug'] and o is not c]
    near = [o for s_ in RELATED.get(c['slug'], []) for o in cards if o['mixer'] is m and o['slug'] == s_]
    pill = lambda o, txt: f'<a class="rel" href="{o["url"]}">{e(txt)}</a>'
    rel = ''
    if same: rel += f'<h3>{e(sn)} settings on other consoles</h3><div class="rels">' + ''.join(pill(o, f"{o['mixer']['short']} {lc(sn)} settings") for o in same) + '</div>'
    if near: rel += f'<h3>Related sources on the {e(m["short"])}</h3><div class="rels">' + ''.join(pill(o, f"{m['short']} {lc(src_label(o))} settings") for o in near) + '</div>'
    rel += f'<p class="hub-link"><a href="/{m["slug"]}/">All {e(m["short"])} channel starting settings</a></p>'
    terms = card_terms(c)
    terms_html = (f'<h3>Terms on this card</h3><div class="rels">' + ''.join(f'<a class="rel" href="/glossary/#{g["id"]}">{e(gloss_card_label(g))}</a>' for g in terms)
                  + '</div><p class="muted small">Plain-English definitions in the <a href="/glossary/">live sound glossary</a>.</p>') if terms else ''
    tp = 'Allen & Heath Avantis' if m['slug'] == 'avantis' else m['short']
    title = fit_title([f"{tp} {sn} Settings: EQ, Gate & Compression | {SITE_NAME}",
                       f"{tp} {sn} Settings: EQ, Gate & Compression",
                       f"{tp} {sn} Settings: EQ & Compression",
                       f"{tp} {sn} EQ & Compression Settings",
                       f"A&H Avantis {sn} Settings: EQ & Compression" if m['slug'] == 'avantis' else f"{tp} {sn} Settings"])
    if c['modes']:
        ml = ' or '.join(x['mode']['label'].split(':')[0].lower() for x in c['modes'])
        lead = f"Free {m['name']} {lc(sn)} settings in two modes ({ml}): high-pass, gate, EQ and compression"
    else:
        cphr = 'optional 2:1 compression' if str(co['ratio']).lower().startswith('none') else f"{co['ratio']} compression"
        lead = f"Free {m['name']} {lc(sn)} settings: high-pass at {c['hpf']['freq']}, gate, EQ and {cphr}"
        lead2 = f"Free {m['name']} {lc(sn)} settings: high-pass, gate, EQ and {cphr}"
    tails = [', with plain-English reasons and where each control lives on the console.', ', with plain-English reasons and where each control lives.',
             ', with the reasons and where each control lives.', ', explained in plain English.', '. Where each control lives, explained in plain English.',
             ' for live sound, with plain-English reasons and where each control lives on the console.', ', in plain English.', '.']
    leads = [lead] + ([] if c['modes'] else [lead2])
    desc = fit_desc([l + t for l in leads for t in tails])
    url = abs_url(c['url'])
    article = {"@type": "TechArticle", "headline": f"{m['short']} {sn} Settings: EQ, Gate & Compression Starting Point"[:110], "description": desc,
               "url": url, "mainEntityOfPage": {"@type": "WebPage", "@id": url}, "image": abs_url(OG_IMAGE), "inLanguage": "en-US",
               "author": AUTHOR, "publisher": PUBLISHER,
               "datePublished": cd.get('added') or TODAY, "dateModified": src_date(c), "proficiencyLevel": SKILL_LABEL[c['skill']],
               "about": [{"@type": "Thing", "name": m['name']}, {"@type": "Thing", "name": f"{lc(sn)} mixing"}],
               "keywords": f"{m['short']} {lc(sn)} settings, {lc(sn)} EQ, {lc(sn)} compression, {lc(sn)} gate, live sound",
               "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": abs_url('/')}}
    ld = jsonld(crumbs_ld([('Library', '/'), (m['short'], f"/{m['slug']}/"), (c['name'], c['url'])]), article)
    specifics = ('<section class="block"><h2>' + e(m['short']) + ' specifics</h2><ul class="extra">' + ''.join('<li>' + e(x) + '</li>' for x in m['extra']) + '</ul></section>') if m.get('extra') else ''
    summary = answer_summary_html(c, m)
    if c['modes']:
        lede = summary + '<p class="lede">Two starting points for this source: pick the mode that matches your room, dial it in, then adjust by ear in the full mix.</p>'
        main = modes_html(c, m, w) + specifics
        steps_word = 'Skill level for both modes below.'
    else:
        note = f'<p class="muted small">{e(c["summaryNote"])}</p>' if c.get('summaryNote') else ''
        lede = summary + note
        main = steps_html(c, m, w) + '\n' + specifics + '\n' + listen_html(c, m)
        steps_word = 'Skill level for the five steps below.'
    body = f'''<div class="wrap card-page">
<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Library</a> / <a href="/{m['slug']}/">{e(m['short'])}</a> / {e(c['name'])}</nav>
<h1>{e(m['short'])} {e(c['name'])} <span class="h1-sub">starting point</span></h1>
<p class="last-checked muted small">Last checked <time datetime="{src_date(c)}">{nice_date(src_date(c))}</time> against {CHECKED_AGAINST.get(m['slug'], 'the manufacturer manual')}.</p>
<p class="skill-line">{skill_tag(c['skill'])} <span class="muted">{steps_word}{' Optional intermediate and advanced tips are in <a href="#going-further">Going further</a>.' if c['further'] else ''}</span></p>
{lede}
{f'<p class="mixer-note"><strong>{e(m["short"])} note:</strong> {e(cd["notes"])}</p>' if cd.get('notes') else ''}
{main}
{going_further(c)}
{gear_html(c)}
<section class="block"><h2>Scene / preset file</h2><p class="muted">Coming later: downloadable {e(m['short'])} channel preset for this card.</p><button class="ghost" disabled>Download preset (coming soon)</button></section>
<section class="block sources"><h2>Sources</h2><ul>{cite_html}</ul></section>
<section class="related"><h2>Related cards</h2>{rel}{terms_html}</section>
{ASK_LINK}
</div>{NEWSLETTER}'''
    # Approved settings-only print template, scoped to mixer setting cards.
    body = body.replace('class="wrap card-page"', 'class="wrap card-page card-print"', 1)
    body = body.replace('<nav class="crumbs"', '<p class="card-print-controls"><button type="button" class="ghost" onclick="window.print()">Print this card</button> <span class="muted small">Print or save a settings-only gig sheet as PDF.</span></p><nav class="crumbs"', 1)
    body = body.replace('</div>' + NEWSLETTER, print_settings_sheet(c, m) + '</div>' + NEWSLETTER, 1)
    return page(title, desc, body, c['url'], ld, og_type='article')

def home_tile(c):
    # Home library Overheads tiles show both modes, matching each mixer's hub tile.
    if c['slug'] == 'overheads':
        slug = c['mixer']['slug']
        if slug == 'avantis':
            return tile(c, hpf_label='Mode A 300–700 Hz; Mode B 80–150 Hz')
        if slug == 'x32':
            return tile(c, hpf_label='Mode A 300–700 Hz (EQ LOW in LCUT); Mode B 80–150 Hz')
        if slug == 'xr18':
            return tile(c, hpf_label='Mode A 300–700 Hz (EQ band 1 in LCut); Mode B 80–150 Hz (channel Low Cut)')
    return tile(c)

def home():
    mopts = ''.join(f'<option value="{m["slug"]}">{e(m["name"])}{" (coming soon)" if m["status"]!="active" else ""}</option>' for m in mixers)
    sopts = ''.join(f'<option value="{s}">{e(sources[s].get("filterName") or sources[s]["name"])}</option>' for s in SRC_ORDER if s in sources)
    chips = ''.join(f'<button class="mchip" data-mixer-chip="{m["slug"]}"{" data-soon" if m["status"]!="active" else ""}>{e(m["short"])}</button>' for m in mixers)
    body = f'''<section class="hero"><div class="wrap"><p class="eyebrow">Free &middot; Settings for your exact console &middot; Plain English</p>
<h1>Starting settings for the <span class="accent">console in front of you.</span></h1>
<p class="lede">Be ready before load-in.</p>
<div class="filters" role="search">
<input id="q" type="search" placeholder="Search: &quot;xr18 vocal&quot;, &quot;kick eq&quot;, &quot;bass di&quot;..." aria-label="Search cards">
<select id="fm" aria-label="Mixer"><option value="">All mixers</option>{mopts}</select>
<select id="fs" aria-label="Source"><option value="">All sources</option>{sopts}</select>{LEVEL_FILTER}</div>
<div class="mchips"><button class="mchip on" data-mixer-chip="">All</button>{chips}</div></div></section>
<section class="wrap how"><h2 class="sr">How it works</h2><div class="how3"><div><h3>1. Pick your console</h3><p>X32/M32, XR18 and A&amp;H Avantis now; WING, CQ-18T, SQ, TF/DM3 coming soon.</p></div>
<div><h3>2. Pick the source</h3><p>Kick, hi-hat, vocals, choir, speaker / presenter and more. Each card has HPF, gate, EQ, comp and FX.</p></div>
<div><h3>3. Then use your ears</h3><p>Every card ends with what to listen for, because the room always wins.</p></div></div></section>
<section class="wrap"><h2 class="sr">All starting-point cards</h2><p id="count" class="muted"></p><div id="grid" class="grid">{''.join(home_tile(c) for c in cards)}</div><p class="muted small">Picking a mic? See the <a href="/microphones/">live microphone list</a> by type and use.</p>
<div id="empty" class="empty" hidden><h3>No cards for that yet.</h3><p>Cards for this mixer or source are coming soon.</p></div></section>
{NEWSLETTER}'''
    site = {"@type": "WebSite", "name": SITE_NAME, "url": abs_url('/'), "inLanguage": "en-US",
            "description": "Free live sound starting settings for the console in front of you: HPF, gate, EQ and compression, explained in plain English.",
            "publisher": {"@id": ORG_ID}}
    return page('Live Mix Settings: Free Live Sound Settings for Your Console',
                'Free starting settings for the console in front of you: X32 / M32, XR18 and Avantis HPF, gate, EQ and compression, kick to vocals. Be ready before load-in.', body, '/', jsonld(ORG, site))

def hub(m):
    mc = [c for c in cards if c['mixer'] is m]
    def hub_tile(c):
        # Show both Overheads modes on the mixer hub tile (not the home library).
        if m['slug'] == 'x32' and c['slug'] == 'overheads':
            return tile(c, hpf_label='Mode A 300–700 Hz (EQ LOW in LCUT); Mode B 80–150 Hz')
        if m['slug'] == 'xr18' and c['slug'] == 'overheads':
            return tile(c, hpf_label='Mode A 300–700 Hz (EQ band 1 in LCut); Mode B 80–150 Hz (channel Low Cut)')
        if m['slug'] == 'avantis' and c['slug'] == 'overheads':
            return tile(c, hpf_label='Mode A 300–700 Hz; Mode B 80–150 Hz')
        return tile(c)
    inner = ''.join(hub_tile(c) for c in mc) if mc else '<div class="empty"><h2>Coming soon</h2><p>Cards for this console are in the works.</p></div>'
    lf = f'<div class="hub-filter"><label class="muted" for="fl">Show:</label> {LEVEL_FILTER} <span id="count" class="muted"></span></div>' if any(c['further'] for c in mc) else ''
    grid_h = f'<h2 class="hub-h">All {len(mc)} {e(m["short"])} cards</h2>' if mc else ''
    others = ' &middot; '.join(f'<a href="/{o["slug"]}/">{e(o["short"])} starting settings</a>' for o in mixers if o is not m and o['status'] == 'active')
    lede = (f'{len(mc)} channel starting points for the {e(m["name"])}: HPF, gate, EQ, compression and FX, with where each control lives.' if mc
            else f'Starting settings for the {e(m["name"])} are in the works. Until then, the <a href="/faq/">FAQ</a> and <a href="/glossary/">glossary</a> apply to any console.')
    # XR18 hub only: inputs 17-18 are not full mic channels (2023 X AIR User Manual, hookup item 16).
    xr18_note = ''
    if m['slug'] == 'xr18':
        xr18_note = (
            '<p>XR18 inputs 17–18 are balanced TRS line inputs with limited processing compared with channels 1–16. '
            'Use them for line, playback or utility sources, not as full mic channels.</p>'
            '<p class="muted small">Source: <a href="https://www.behringer.com/en/products/0605-AAD" rel="noopener">'
            'Behringer X Air (XR18) User Manual (2023), hookup item 16</a>.</p>'
        )
    body = f'<section class="hero slim"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Library</a> / {e(m["short"])}</nav><h1>{e(m["name"])} starting settings</h1><p class="lede">{lede}</p>{xr18_note}{lf}</div></section><section class="wrap">{grid_h}<div id="grid" class="grid">{inner}</div><div id="empty" class="empty" hidden><h3>No cards match that skill level yet.</h3></div><p class="muted hub-others">Other consoles: {others}</p></section>{NEWSLETTER}'
    path = f'/{m["slug"]}/'
    if not mc:  # thin "coming soon" page: keep it out of the index until it has cards
        return page(fit_title([f'{m["name"]} Settings: Coming Soon | {SITE_NAME}', f'{m["name"]} Settings: Coming Soon']), f'Live sound starting settings for the {m["name"]} are coming soon. Until then, the FAQ, glossary and line check checklist work on any console.', body, path, noindex=True)
    names = [lc(src_label(c)) for c in mc]
    listing = ', '.join(names[:-1]) + ' and ' + names[-1]
    title = fit_title([f'{m["short"]} Channel Settings for Live Sound | {SITE_NAME}', f'{m["short"]} Settings: EQ, Gate & Compression | {SITE_NAME}', f'{m["short"]} Channel Settings: EQ, Gate & Compression', f'{m["short"]} Channel Settings for Live Sound'])
    desc = fit_desc([f'Free {m["name"]} starting settings for {listing}: HPF, gate, EQ and compression, with where each control lives.',
                     f'Free {m["name"]} starting settings for {len(mc)} channels, kick to vocals: HPF, gate, EQ and compression, with where each control lives on the console.',
                     f'Free {m["name"]} starting settings for {len(mc)} channels: HPF, gate, EQ and compression, with where each control lives.',
                     f'Free {m["name"]} starting settings for {len(mc)} channels, kick to vocals: HPF, gate, EQ and compression, with where each control lives.',
                     f'Free {m["name"]} starting settings for {listing}: HPF, gate, EQ and compression, with the why behind every number and where each control lives.'])
    ld = jsonld(crumbs_ld([('Library', '/'), (m['short'], path)]),
                {"@type": "CollectionPage", "name": title, "description": desc, "url": abs_url(path), "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": abs_url('/')},
                 "mainEntity": {"@type": "ItemList", "numberOfItems": len(mc), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": abs_url(c['url']), "name": f"{m['short']} {src_label(c)} settings"} for i, c in enumerate(mc)]}})
    return page(title, desc, body, path, ld)

def about():
    body = '''<div class="wrap prose"><h1>About Live Mix Settings</h1>
<p>If you&#39;ve ever walked up to an unfamiliar console with a band waiting, this site is for you. I&#39;ve been there more times than I can count. I started mixing at church when I was 8, taught myself everything, and I&#39;ve mixed well over 1,500 shows since. I&#39;ve led sound for several churches, run full theatrical productions and full-band live streams, and covered every genre from metal to worship. I&#39;ve worked everything from small rooms to big ones, and from cheap old DJ speakers to full production line arrays.</p>
<p>I&#39;m not a set-it-and-forget-it mixer. I&#39;m listening the whole night, tweaking and adjusting. Every song gets treated as its own, and I&#39;m always asking what should stand out in that song or that moment: the vocal, a guitar lead, the kick in the breakdown. And I never forget who I work for. The band and the artists come first, and I&#39;m there to serve them, not the other way around. When I do my job right, nobody talks about the mix. They just say the band sounded great.</p>
<p>Today I run Rock The Boat Studio, mixing live sound for bands and venues across central Ohio.</p>
<p>Every new console and every new band starts the same way: a blank channel and not enough soundcheck time. Live Mix Settings is the cheat sheet I wish I'd had. It's a free, console-by-console library of <strong>sensible starting settings</strong>, with the reasoning behind every number and where to find each control on the console in front of you. It's not a set of magic presets. Rooms, mics, players and PAs all differ, so each card ends with what to listen for.</p>
<h2>How the cards are made</h2><p>Every card starts from common practice and the console makers' manuals, then I check it against what actually works at real gigs.</p>
<h2>What's coming</h2><ul><li>New cards every week. Consoles so far: X32/M32, XR18/X AIR and Allen &amp; Heath Avantis / Avantis Solo. More consoles coming soon.</li><li>Downloadable scene and channel preset files.</li><li>A weekly newsletter: this week's starting point and one mixing tip.</li></ul>
<h2 id="disclosure">Affiliate disclosure</h2><p>Some gear links on the site are affiliate links (currently zZounds and Reverb). If you buy through one, the site may earn a small commission at no extra cost to you, and those links are marked as paid links. Gear mentions are what's common on local stages, not paid placements.</p>
<h2>Trademarks</h2><p>Behringer, Midas, X32, M32, X AIR, WING, Allen &amp; Heath, Avantis, CQ, SQ, Yamaha, TF and DM3 are trademarks of their respective owners. Live Mix Settings is independent and not affiliated with or endorsed by them.</p></div>''' + NEWSLETTER
    return page('About Live Mix Settings: Who Makes It and Why', 'Who makes Live Mix Settings, how each live sound starting setting is sourced and checked, what is coming next, and the affiliate disclosure for gear links.', body, '/about/',
                jsonld(crumbs_ld([('Library', '/'), ('About', '/about/')]), {"@type": "AboutPage", "name": "About Live Mix Settings", "url": abs_url('/about/')}))

# ---------- content pages (data/pages/*.md, data/iem-gear.json) ----------
PAGES = os.path.join(D, 'pages')
def md_file(name): return open(os.path.join(PAGES, name), encoding='utf-8').read()

def prose_page(md, extra_top='', extra_bottom=''):
    return f'<div class="wrap prose md">{extra_top}{mdlite.render(md)}{extra_bottom}</div>'

def glossary():
    def anchor(mo):
        g = next((g for g in GLOSS if e(g['term'], quote=False) == mo.group(1)), None)
        return f'<li id="{g["id"]}"><strong>{mo.group(1)}</strong>' if g else mo.group(0)
    body = prose_page(md_file('glossary.md'), extra_bottom='<p class="muted">See also the <a href="/faq/">FAQ</a> and the <a href="/line-check/">line check checklist</a>.</p>') + NEWSLETTER
    body = re.sub(r'<li><strong>(.+?)</strong>', anchor, body)
    url = abs_url('/glossary/')
    terms = {"@type": "DefinedTermSet", "@id": url + "#terms", "name": "Live sound glossary", "url": url,
             "hasDefinedTerm": [{"@type": "DefinedTerm", "name": g['term'], "description": g['def'], "url": f"{url}#{g['id']}", "inDefinedTermSet": url + "#terms"} for g in GLOSS]}
    return page('Live Sound Glossary: Mixing Terms Explained', f'Plain-English glossary of {len(GLOSS)} live sound terms: gain, HPF, gate, compressor, ratio, sends, buses, DCAs, de-essers and more, as used on every card.', body, '/glossary/',
                jsonld(crumbs_ld([('Library', '/'), ('Glossary', '/glossary/')]), terms))

LINE_CHECK_SOURCES = [
    ('Q-SYS power on/off sequence', 'https://support.qsys.com/application-notes/how-to-%7C-use-the-proper-power-onoff-sequence-for-q-sys-cores-and-peripherals'),
    ('Sennheiser EW G3/G4 multichannel', 'https://help.sennheiser.com/hc/en-us/articles/30314044496274-EW-G3-G4-Multichannel-systems'),
    ('Sennheiser scan and sync', 'https://help.sennheiser.com/hc/en-us/articles/23203500167314-Evolution-Wireless-G2-G3-and-G4-systems-RF-Scan-and-Sync-Procedure'),
    ('Shure phantom power', 'https://www.shure.com/de-CH/insights/what-is-phantom-power-why-do-i-need-it'),
    ('Shure wireless guide', 'https://content-files.shure.com/Pubs/selection-and-operation-of-wireless-microphone-systems/selection_and_operation_of_wireless_microphone_systems_english.pdf'),
    ('Radial DI FAQ', 'https://www.radialeng.com/what-di-faq'),
    ('Meyer Sound (AC ground)', 'https://docs.meyersound.com/products/en/operating-instructions---usw-112p.html'),
]

def line_check():
    md = md_file('line-check-checklist.md')
    tip = '<p class="muted print-hide">Tick the boxes as you go (they reset when you reload the page). <button class="ghost" onclick="window.print()">Print checklist</button></p>'
    sources = ('<section class="block sources"><h2>Sources</h2><ul>'
               + ''.join(f'<li><a href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(label)}</a></li>'
                         for label, url in LINE_CHECK_SOURCES)
               + '</ul></section>')
    body = prose_page(md, extra_bottom=sources + tip + '<p class="muted print-hide">Terms you don\'t know? See the <a href="/glossary/">glossary</a>.</p>')
    body = f'<div class="line-check">{body}</div>'  # scope for the print rules in style.css
    i = body.find('</p>', body.find('</h1>')) + 4  # 'Simple checklist' button right under the intro (screen only)
    body = body[:i] + '<p class="print-hide lc-switch"><a class="btn-line" href="/line-check/simple/">Simple checklist</a></p>' + body[i:]
    return page(f'Line Check Checklist for Live Sound | {SITE_NAME}', 'A printable pre-show line check checklist for live sound: scene recall, phantom power, gain, every input, monitor mixes, FX and the final walk of the room.', body, '/line-check/',
                jsonld(crumbs_ld([('Library', '/'), ('Line Check', '/line-check/')])))

def line_check_simple():
    md = md_file('line-check-simple.md')
    top = ('<nav class="crumbs print-hide" aria-label="Breadcrumb"><a href="/">Library</a> / <a href="/line-check/">Line Check</a> / Simple checklist</nav>'
           '<p class="print-hide lc-switch"><a class="btn-line" href="/line-check/">Full checklist</a></p>')
    tip = '<p class="muted print-hide">Tick the boxes as you go (they reset when you reload the page). <button class="ghost" onclick="window.print()">Print checklist</button></p>'
    body = prose_page(md, extra_top=top, extra_bottom=tip + '<p class="muted print-hide">Terms you don\'t know? See the <a href="/glossary/">glossary</a>.</p>')
    body = f'<div class="line-check line-check-simple">{body}</div>'  # .line-check-simple: one-page print rules in style.css
    return page(f'Simple Line Check Checklist for Live Sound | {SITE_NAME}', 'A one-page printable line check checklist for live sound: power-up order, scene recall, phantom power, every input, monitors and the last look before doors.', body, '/line-check/simple/',
                jsonld(crumbs_ld([('Library', '/'), ('Line Check', '/line-check/'), ('Simple checklist', '/line-check/simple/')])))

def collapse_bibliography(html_, h2_id, display_title='Sources', note=None):
    """Wrap a long source bibliography in a collapsed-by-default details/summary."""
    m = re.search(rf'<h2 id="{re.escape(h2_id)}">.*?</h2>', html_)
    if not m:
        raise SystemExit(f'collapse_bibliography: heading not found for #{h2_id}')
    after = m.end()
    ends = []
    for marker in ('<h2 ', '<p class="muted">Terms you', '<p><a class="btn-line"'):
        j = html_.find(marker, after)
        if j >= 0:
            ends.append(j)
    j = min(ends) if ends else len(html_)
    body = html_[after:j].strip()
    if not body:
        raise SystemExit(f'collapse_bibliography: empty body after #{h2_id}')
    if note:
        body = f'<p class="muted small">{e(note)}</p>' + body
    wrapped = (f'<details class="source-list" id="{h2_id}">'
               f'<summary><h2>{e(display_title)}</h2></summary>'
               f'<div class="source-list-body">{body}</div></details>')
    return html_[:m.start()] + wrapped + html_[j:]


def faq():
    md = md_file('faq.md'); lines = md.split('\n'); out, skip = [], False
    for ln in lines:  # replace the plain-text Contents list with linked contents built from the section headings
        if ln.startswith('## '): skip = ln.strip() == '## Contents'
        if ln.strip() == '## Contents': out.append('#FAQ_TOC#'); continue
        if not skip: out.append(ln)
    secs = [ln[3:].strip() for ln in lines if ln.startswith('## ') and ln[3:4].isdigit()]
    qs = sum(1 for ln in lines if ln.startswith('### Q'))
    toc = '<h2 id="contents">Contents</h2><ol class="toc">' + ''.join(f'<li><a href="#{mdlite.slugify(t)}">{e(t.split(". ", 1)[1] if ". " in t else t)}</a></li>' for t in secs) + '</ol>'
    html_ = mdlite.render('\n'.join(out)).replace('<p>#FAQ_TOC#</p>', toc)
    def _qwrap(m):  # each question becomes a native <details> dropdown; answer stays in the HTML for search engines
        return f'<details class="faq-q" id="{m.group(1)}"><summary><h3>{m.group(2)}</h3></summary><div class="faq-a">{m.group(3)}</div></details>'
    html_ = re.sub(r'<h3 id="([^"]+)">(Q\d+\..*?)</h3>(.*?)(?=<h[23][ >]|$)', _qwrap, html_, flags=re.S)
    html_ = html_.replace('<h2 id="1-', '<div class="faq-tools"><input type="search" id="faq-search" placeholder="Search the FAQ" aria-label="Search the FAQ"><button type="button" data-faq="open">Expand all</button><button type="button" data-faq="close">Collapse all</button><span id="faq-count" class="muted"></span></div><h2 id="1-', 1)
    html_ = re.sub(r'<p>More: ', r'<p class="faq-more">More: ', html_)
    html_ = collapse_bibliography(html_, 'all-sources', 'Sources')
    body = f'<div class="wrap prose md faq">{html_}<p class="muted">Terms you don\'t know? See the <a href="/glossary/">glossary</a>.</p>{ASK_LINK}</div>' + NEWSLETTER
    ld = jsonld(crumbs_ld([('Library', '/'), ('FAQ', '/faq/')]), {"@type": "FAQPage", "url": abs_url('/faq/'), "mainEntity": faq_items(lines)})
    return page(f'Live Sound FAQ: {qs} Questions Answered | {SITE_NAME}', 'Plain answers to the most-asked live sound questions: gain, feedback, hum, church volume, vocals, drums, in-ear monitors, wireless, plus X32 / M32 and Avantis.', body, '/faq/', ld)

def md_plain(t):
    t = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', t); t = re.sub(r'`([^`]+)`', r'\1', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'\1', t); t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'\1', t)
    return re.sub(r'\s+', ' ', t).strip()

def faq_items(lines):
    """Question/Answer pairs for FAQPage JSON-LD: every '### Qn.' heading and its answer text (minus the Level and Sources lines)."""
    items, q, buf = [], None, []
    def flush():
        if q and buf: items.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": md_plain(' '.join(buf))}})
    for ln in lines + ['## end']:
        if ln.startswith('#'):
            flush(); buf = []
            mo = re.match(r'^### Q\d+\.\s*(.+)$', ln); q = md_plain(mo.group(1)) if mo else None
            continue
        t = ln.strip().lstrip('>').strip()
        if q and t and not t.startswith('**Level:**') and not t.startswith('**Sources:**') and t != '---': buf.append(t)
    return items

IEM_DISCLOSURE = ('<aside class="disclosure" role="note"><strong>Affiliate disclosure:</strong> Some links in this section may become affiliate links in the future. '
    'Right now none of them are: no affiliate programs have been joined, and product links go straight to the maker\'s own page. '
    'If that changes, links that earn a commission will be labelled next to the link, and buying through one won\'t cost you extra. No brand pays for placement. '
    '<a href="/about/#disclosure">Full disclosure</a>.</aside>')
# Gear-list disclosure only. Do not use this on the IEM guide, which has no zZounds links.
IEM_GEAR_DISCLOSURE = (
    '<aside class="disclosure" role="note"><strong>Affiliate disclosure:</strong> Some links on this page go to zZounds or Reverb as affiliate links. '
    'If you buy through one, the site may earn a small commission at no extra cost to you. Maker\'s page links are not affiliate links. '
    '<a href="/about/#disclosure">Full disclosure</a>.</aside>'
    '<p class="muted small">Links marked zZounds or Reverb are paid links: we may earn a commission. See the <a href="/about/#disclosure">disclosure</a>.</p>')
IEM_NAV = '<nav class="subnav"><a href="/in-ear-monitors/">IEM guide</a><a href="/in-ear-monitors/gear/">IEM gear list</a></nav>'

def iem_guide():
    top = IEM_NAV + IEM_DISCLOSURE
    bottom = '<p><a class="btn-line" href="/in-ear-monitors/gear/">See the IEM gear list &rarr;</a></p>'
    body = prose_page(md_file('iem-guide.md'), top, bottom)
    body = collapse_bibliography(body, 'sources-checked-2026-10-29', 'Sources', note='Last checked 2026-10-29')
    body = body + NEWSLETTER
    return page(f'In-Ear Monitor (IEM) Guide for Live Sound and Church', 'In-ear monitor guide for churches and bands: wired vs wireless, personal mixers, building an IEM mix, M32 and Avantis Solo setup, FCC bands and hearing safety.', body, '/in-ear-monitors/',
                jsonld(crumbs_ld([('Library', '/'), ('In-Ear Monitors', '/in-ear-monitors/')]),
                       {"@type": "TechArticle", "headline": "In-Ear Monitors (IEMs): The Complete Guide", "url": abs_url('/in-ear-monitors/'),
                        "description": "In-ear monitor guide for churches and bands: wired vs wireless, personal mixers, building an IEM mix, M32 and Avantis Solo setup, FCC bands and hearing safety.",
                        "mainEntityOfPage": {"@type": "WebPage", "@id": abs_url('/in-ear-monitors/')}, "author": AUTHOR, "publisher": PUBLISHER, "inLanguage": "en-US", "image": abs_url(OG_IMAGE),
                        "datePublished": "2026-10-29", "dateModified": mdate('pages/iem-guide.md'), "proficiencyLevel": "Beginner",
                        "about": [{"@type": "Thing", "name": "In-ear monitors"}, {"@type": "Thing", "name": "Monitor mixing"}],
                        "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": abs_url('/')}}))

SPEC_LABEL = {'frequencyRange': 'Frequency range', 'frequencyResponse': 'Frequency response', 'inBox': 'In the box', 'madeIn': 'Made in', 'rfPower': 'RF power'}
def spec_label(k): return SPEC_LABEL.get(k) or re.sub(r'([a-z])([A-Z])', r'\1 \2', k).capitalize()

def gear_card(p):
    specs = ''.join(f'<div><dt>{e(spec_label(k))}</dt><dd>{e(v if isinstance(v, str) else json.dumps(v))}</dd></div>' for k, v in (p.get('keySpecs') or {}).items())
    links = []
    if p.get('officialUrl'):
        links.append(f'<a class="maker-link" href="{e(p["officialUrl"])}" rel="noopener">Maker\'s page</a> <span class="link-note">(not an affiliate link)</span>')
    if p.get('affiliateUrl'):  # only filled once a program is joined
        links.append(f'<a class="maker-link" href="{e(p["affiliateUrl"])}" rel="sponsored noopener">{e(p.get("affiliateProgram") or "Buy")}</a> <span class="link-note paid">Paid link: we may earn a commission</span>')
    use_zz = SHOW_AFFILIATE_LINKS and p.get('name') in IEM_ZZ_SAMPLE
    rec = zz_record(p['name'], 'iemGear') if use_zz else None
    href = zz_item_url(rec) if rec else None
    if href:
        a = f'${rec["price"]:,.2f}'.replace('.00', '')
        links.append(
            '<span class="iem-zz">'
            f'<a class="maker-link aff-link" href="{e(href)}" rel="sponsored nofollow noopener" data-affiliate="zzounds">zZounds {a}</a>'
            f' <span class="muted small">zZounds 12/01/26</span>'
            '</span>'
        )
    rv = reverb_dest(p['name']) if SHOW_AFFILIATE_LINKS else None
    if rv:
        links.append(
            '<span class="iem-zz iem-rv">'
            f'<a class="maker-link aff-link" href="{e(reverb_awin_url(rv))}" rel="sponsored nofollow noopener" data-affiliate="reverb">Reverb</a>'
            '</span>'
        )
    price = p.get('price')
    if price and price.get('amount') is not None:
        amt = price['amount']
        # Show cents on the Pro X10 so the listed USD 249.99 is not rounded to 250.
        amt_s = f'{amt:,.2f}' if p.get('id') == 'westone-pro-x10' else f'{amt:,.0f}'
        price_html = f'<p class="muted small">Price on the maker\'s page: {e(price.get("currency",""))} {amt_s}, as of {e(price.get("date",""))}. Check the live price.</p>'
    else:
        price_html = ''
    # FCC UHF-band warning is for UHF wireless IEMs only. Xvive (2.4 GHz) and LEKATO (5.8 GHz) do not use those bands.
    if p.get('id') == 'lekato-ms-50':
        wireless = '<p class="warn small">This is a 5.8 GHz system. It shares the air with other 5.8 GHz devices, not the UHF mic/IEM bands.</p>'
    elif p.get('category') == 'wireless IEM system' and p.get('id') != 'xvive-u4':
        wireless = '<p class="warn small">US buyers: don\'t use 617&ndash;652 MHz or 663&ndash;698 MHz (FCC). Check the band before you buy.</p>'
    else:
        wireless = ''
    status = p.get('status', '')
    disc = '' if not status or status.startswith('current') else f'<p class="warn small">Status: {e(status)}</p>'
    mine = '<p class="mine"><strong>What I use:</strong> this is the in-ear I own.</p>' if p.get('ownedBySiteOwner') else ''
    unv = ''.join(f'<li>{e(u)}</li>' for u in p.get('unverified', []))
    unv_html = f'<details class="unv"><summary>Still to confirm ({len(p["unverified"])})</summary><ul>{unv}</ul></details>' if unv else ''
    notes = f'<p class="muted small">{e(p["notes"])}</p>' if isinstance(p.get('notes'), str) and p.get('notes') else ''
    photo = iem_photo_html(p)
    return f'''<article class="gear-card{' owned' if p.get('ownedBySiteOwner') else ''}"><div class="tile-top"><span class="chip">{e(p.get('tier','').capitalize())}</span><span class="muted small">{e(p.get('brand',''))}</span></div>
{photo}<h3>{e(p['name'])}</h3>{mine}<p>{e(p.get('whyItFits',''))}</p>{disc}{wireless}<dl class="kv specs">{specs}</dl>{price_html}{notes}
<div class="gear-links">{' '.join(links)}</div>{unv_html}<p class="muted small">Specs checked {e(p.get('verifiedOn',''))} ({e(p.get('verificationMethod',''))}).</p></article>'''

def iem_gear():
    g = load(f'{D}/iem-gear.json'); secs = []
    for cat in g['categories']:
        ps = [p for p in g['products'] if p.get('category') == cat['id']]
        note = f'<p class="muted">{e(cat["note"])}</p>' if cat.get('note') else ''
        if not ps and not note: continue
        secs.append(f'<section class="gear-sec"><h2 id="{mdlite.slugify(cat["label"])}">{e(cat["label"])}</h2>{note}' + (f'<div class="gear-grid">{"".join(gear_card(p) for p in ps)}</div>' if ps else '') + '</section>')
    body = f'''<div class="wrap card-page"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Library</a> / <a href="/in-ear-monitors/">In-Ear Monitors</a> / Gear list</nav>
<h1>IEM gear list</h1><p class="lede">Earphones, wireless systems, personal mixers and RF accessories at each price tier. Specs come from the makers' pages unless noted. Tier is a rough label (budget, mid, pro), not a price claim.</p>
{IEM_NAV}{IEM_GEAR_DISCLOSURE}{''.join(secs)}
<p class="muted">New to in-ears? Start with the <a href="/in-ear-monitors/">IEM guide</a>.</p></div>{NEWSLETTER}'''
    return page(f'IEM Gear List: In-Ears, Wireless & Personal Mixers', 'In-ear monitor gear by price tier: universal and custom earphones, wireless IEM systems, personal monitor mixers and antenna combiners, with makers\' specs.', body, '/in-ear-monitors/gear/',
                jsonld(crumbs_ld([('Library', '/'), ('In-Ear Monitors', '/in-ear-monitors/'), ('Gear list', '/in-ear-monitors/gear/')])))

MIC_TYPES = [('Dynamic', 'Dynamic'), ('Condenser - handheld vocal', 'Condenser, handheld vocal'), ('Wireless capsule (dynamic)', 'Wireless capsule (dynamic)'),
             ('Condenser - instrument (small/large diaphragm or clip-on)', 'Condenser, instrument'), ('Boundary', 'Boundary (PZM)'), ('Ribbon', 'Ribbon'),
             ('Headset / earset', 'Headset / earset'), ('Lavalier', 'Lavalier'), ('Hanging choir condenser', 'Hanging choir condenser')]
MIC_USES = ["lead vocal", "backing vocal", "speech/speaker", "theater", "choir", "kick", "snare", "toms", "hi-hat", "overheads", "percussion", "guitar amp", "bass amp", "acoustic guitar", "keys/piano", "horns"]
SHURE_PDF = 'https://content-files.shure.com/Pubs/microphone-techniques-for-live-sound-reinforcement/microphone_techniques_for_live_sound_reinforcement_english.pdf'
BOUNDARY_NOTE = ('A <strong>boundary mic</strong> (also called a <strong>PZM</strong>, pressure zone microphone) is a flat mic meant to sit on a surface — '
                 'for example inside a kick drum or under a piano lid.')

def mic_tip_html(t):
    """Escape tip text and turn bare URLs into links."""
    t = e(t or '')
    t = re.sub(r'(https?://[^\s<>()]+[^\s<>().,;:!?])', r'<a href="\1" rel="noopener">\1</a>', t)
    t = t.replace(
        'see the wedge placement note',
        'see the <a href="/microphones/wedge-placement/#other-patterns">wedge placement note</a>',
    )
    return t

def microphones():
    g = load(f'{D}/mics.json'); ms = g['mics']
    def gap(v): return 'not published' if not v or v.strip().upper() == 'GAP' else v
    # Pattern is a Notion select with a fixed option list; these three are sold as
    # separate versions or capsules, not a switch, so the table shows clearer wording.
    pattern_display = {
        'Countryman E6 Earset': 'Omni or directional (sold as separate versions)',
        'Countryman H6 Headset': 'Omni or directional (sold as separate versions)',
        'Shure MX202': 'Cardioid or supercardioid (swap the capsule)',
    }
    # No Price Note property exists; show this under the price for these two mics only.
    price_note = 'Price shown is for the Loud SPL version (4061 or 6061), the only one DPA lists a price for.'
    price_note_names = {'DPA 4060 CORE', 'DPA 6060 CORE Subminiature'}
    # Preview sample only: SM58 uses the zZounds item URL and zZounds price.
    # Expand MIC_ZZ_SAMPLE after review. Never add discontinued mics or mics with no price.
    def price(m):
        if m['price'] is None:
            rv = reverb_dest(m['name']) if SHOW_AFFILIATE_LINKS else None
            if not rv: return 'no current price'
            return ('no current price' f'<div class="small mic-price-note mic-reverb"><a href="{e(reverb_awin_url(rv))}" '
                    f'rel="sponsored nofollow noopener" data-affiliate="reverb">Reverb</a></div>')
        a = f'${m["price"]:,.2f}'.replace('.00', '')
        use_zz = (SHOW_AFFILIATE_LINKS and m['name'] in MIC_ZZ_SAMPLE
                  and m.get('status') != 'Discontinued')
        rec = zz_record(m['name'], 'mics') if use_zz else None
        href = zz_item_url(rec) if rec else None
        if href:
            a = f'${rec["price"]:,.2f}'.replace('.00', '')
            html = (f'<a href="{e(href)}" rel="sponsored nofollow noopener" data-affiliate="zzounds">{a}</a>'
                    f'<div class="muted small mic-price-note">zZounds 12/01/26</div>')
        else:
            html = f'<a href="{e(m["priceSource"])}" rel="noopener">{a}</a>' if (m.get('priceSource') or '').startswith('http') else a
        if m['name'] in price_note_names:
            html += f'<div class="muted small mic-price-note">{e(price_note)}</div>'
        rv = reverb_dest(m['name']) if SHOW_AFFILIATE_LINKS else None
        if rv:
            html += (f'<div class="small mic-price-note mic-reverb"><a href="{e(reverb_awin_url(rv))}" '
                     f'rel="sponsored nofollow noopener" data-affiliate="reverb">Reverb</a></div>')
        return html
    cols = ['Mic', 'Uses', 'Pattern', 'Range', 'Sensitivity', 'Max SPL', 'Phantom', 'Price']
    def mic_name_cell(m):
        name = e(m['name'])
        if m.get('status') == 'Discontinued':
            name = f'{name}<div class="mic-disc muted">(discontinued)</div>'
        img = m.get('image')
        thumb = (f'<img class="mic-thumb" src="{e(img)}" alt="{e(m["name"])}" width="56" height="56" loading="lazy" decoding="async">'
                 if img else '<span class="mic-thumb mic-thumb-empty" aria-hidden="true"></span>')
        return f'<div class="mic-namecell">{thumb}<div class="mic-name">{name}</div></div>'
    def uses_cell(m):
        return e(', '.join(m.get('usage') or []))
    def row(m):
        uses = m.get('usage') or []
        pat = pattern_display.get(m['name'], m['pattern'] or '')
        search_bits = ' '.join([m['name'], m.get('maker') or '', m.get('type') or '', pat, ' '.join(uses),
                                'discontinued' if m.get('status') == 'Discontinued' else ''])
        vals = [mic_name_cell(m), uses_cell(m), e(pat), e(gap(m['range'])), e(gap(m['sensitivity'])), e(gap(m['maxSpl'])), e(gap(m['phantom'])), price(m)]
        attrs = f' data-type="{e(m["type"])}" data-uses="{e("|".join(uses))}" data-text="{e(search_bits.lower())}"'
        return f'<tr{attrs}>' + ''.join(f'<td data-l="{c}">{v}</td>' for c, v in zip(cols, vals)) + '</tr>'
    head = '<thead><tr>' + ''.join(f'<th>{c}</th>' for c in cols) + '</tr></thead>'
    secs, toc = [], []
    type_label = dict(MIC_TYPES)
    for key, label in MIC_TYPES:
        rows = [m for m in ms if m['type'] == key]
        if not rows: continue
        sid = mdlite.slugify(label)
        toc.append(f'<li><a href="#{sid}"><span class="toc-label">{e(label)}</span> <span class="toc-count">({len(rows)})</span></a></li>')
        note = f'<p class="muted mic-type-note">{BOUNDARY_NOTE}</p>' if key == 'Boundary' else ''
        if key.startswith('Condenser - instrument'):
            note = '<p class="muted mic-type-note">Small/large diaphragm and clip-on condensers used on instruments.</p>'
        body_rows = ''.join(row(m) for m in rows)
        secs.append(
            f'<details class="mic-type" id="{sid}" data-type="{e(key)}">'
            f'<summary><h3><span class="toc-label">{e(label)}</span> <span class="toc-count">({len(rows)})</span></h3></summary>'
            f'<div class="mic-type-body">{note}<div class="tablewrap"><table class="mic-table">{head}<tbody>{body_rows}</tbody></table></div></div></details>'
        )
    adv = [m for m in ms if (m.get('advancedTip') or '').strip()]
    adv_items = ''.join(
        f'<li data-text="{e((m["name"] + " " + (m.get("advancedTip") or "")).lower())}" data-type="{e(m["type"])}" data-uses="{e("|".join(m.get("usage") or []))}">'
        f'<strong>{e(m["name"])}</strong> <span class="muted">({e(type_label.get(m["type"], m["type"]))})</span> — {mic_tip_html(m["advancedTip"])}</li>'
        for m in adv
    )
    type_opts = ''.join(f'<option value="{e(key)}">{e(label)}</option>' for key, label in MIC_TYPES if any(m['type'] == key for m in ms))
    use_opts = ''.join(f'<option value="{e(u)}">{e(u)}</option>' for u in MIC_USES)
    tools = (
        f'<div class="faq-tools mic-tools">'
        f'<input type="search" id="mic-search" placeholder="Search mics" aria-label="Search mics">'
        f'<label class="sr" for="mic-filter-type">Filter by type</label>'
        f'<select id="mic-filter-type" aria-label="Filter by type"><option value="">All types</option>{type_opts}</select>'
        f'<label class="sr" for="mic-filter-use">Filter by use</label>'
        f'<select id="mic-filter-use" aria-label="Filter by use"><option value="">All uses</option>{use_opts}</select>'
        f'<button type="button" data-mic="open">Expand all</button>'
        f'<button type="button" data-mic="close">Collapse all</button>'
        f'<span id="mic-count" class="muted"></span></div>'
    )
    makers = ", ".join(sorted({m["maker"] for m in ms}, key=str.lower))
    quick = (
        '<section class="prose quick-answer" id="wedge-quick-answer">'
        '<h2>Quick answer: where do the wedges go?</h2>'
        '<p>Aim each floor wedge at the mic\'s <strong>null</strong> (the quietest direction on the polar pattern). '
        '<strong>Cardioid:</strong> null is straight behind the mic, so put the wedge directly behind. '
        '<strong>Supercardioid:</strong> nulls sit about 120&ndash;126&deg; off-axis, so wedges go about 55&ndash;60&deg; either side of the rear, not dead behind (there is a small rear lobe). '
        '<strong>Hypercardioid:</strong> nulls near 110&deg; — wedges further off to the sides; the rear lobe is larger, so watch bleed from behind. '
        '<strong>Omni:</strong> there is no null to aim at. Keep the mic close, keep the wedge farther away and quieter, and use in-ears when feedback is the fight.</p>'
        '<p><a href="/microphones/wedge-placement/">Full diagrams and steps: Monitor wedge placement by mic pattern</a></p></section>'
    )
    body = (
        f'<div class="wrap card-page mics-page"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Library</a> / Microphones</nav>'
        f'<h1>Live sound microphone list</h1>'
        f'<p class="lede">{len(ms)} microphones you see on live stages, sorted by type and by use, with the specs that matter at the console: pattern, frequency range, sensitivity, max SPL and phantom power. No ranking is implied.</p>'
        f'<p><strong>How to read it:</strong> sensitivity tells you how much preamp gain the mic needs (a lower mV/Pa figure needs more gain). The pattern decides where the wedges go. The Uses column lists every live application tagged for that mic.</p>'
        f'{guides.mics_guides_block()}'
        f'{quick}'
        f'<aside class="disclosure" role="note"><strong>Prices and specs:</strong> specs were checked against maker pages and spec sheets around Oct 29, 2026; prices and production status were checked Nov 5, 2026. Prices change often, so re-check before buying. Some prices are zZounds prices, and those links are affiliate links, marked as paid links; the other prices link to the page the price came from. Links marked Reverb are also affiliate links. <a href="/about/#disclosure">Full disclosure</a>.</aside>'
        f'<nav class="toc-inline"><ol class="toc"><li><a href="#guides">Guides</a></li><li><a href="#wedge-quick-answer">Wedge quick answer</a></li><li><a href="#by-type">Mics by type</a><ol>{"".join(toc)}</ol></li><li><a href="#unusual-uses">Unusual mic usages <span class="toc-count">({len(adv)})</span></a></li><li><a href="#sources">Sources and method</a></li></ol></nav>'
        f'<section class="gear-sec mics-by-type"><h2 id="by-type">Mics by type</h2>'
        f'<p class="muted">"Not published" means the maker doesn\'t list that figure. Dynamic mics need no phantom power. On a small screen, scroll tables sideways. Open a type to see its table, or use search and the filters below.</p>'
        f'<p class="muted small">Prices marked zZounds and links marked Reverb are paid links: we may earn a commission. See the <a href="/about/#disclosure">disclosure</a>.</p>'
        f'{tools}{"".join(secs)}</section>'
        f'<section class="gear-sec prose unusual-uses"><h2 id="unusual-uses">Unusual mic usages</h2>'
        f'<p class="muted">Maker-published or widely cited uses that sit outside the mic\'s main job — for example a kick mic on tuba, or a vocal mic on snare. {len(adv)} tips from the mic notes.</p>'
        f'<ul class="mic-adv">{adv_items}</ul></section>'
        f'<section class="prose"><h2 id="sources">Sources and method</h2><p>Specs come from each maker\'s product page and spec sheet. Where a maker\'s page and spec sheet disagree, the table shows both. Placement notes follow the <a href="{SHURE_PDF}" rel="noopener">Shure live sound guide</a>. Makers covered: {e(makers)}.</p>'
        f'<p class="muted">New to the terms? See the <a href="/glossary/">glossary</a> and the <a href="/faq/">FAQ</a>.</p></section></div>{NEWSLETTER}'
    )
    return page('Live Sound Microphone List: Specs by Type and Use', f'{len(ms)} live sound mics by type and use: pattern, range, sensitivity, max SPL, phantom, price and uses, plus wedge placement and unusual usages.', body, '/microphones/',
                jsonld(crumbs_ld([('Library', '/'), ('Microphones', '/microphones/')])))
ASK_LINK = '<p class="ask-link">Didn\'t find your answer? <a href="/ask/">Ask a question</a></p>'

def ask():
    live = bool(ASK_FORM_ACTION.strip())
    netlify = ' data-netlify="true" netlify-honeypot="_gotcha" name="ask"' if live and ASK_FORM_ACTION.startswith('/') else ''
    attrs = f'action="{e(ASK_FORM_ACTION)}" method="post"{netlify}' if live else 'action="#" method="post" data-ask-offline'
    consoles = ''.join(f'<option value="{e(v)}">{e(t)}</option>' for v, t in [('x32-m32', 'X32 / M32'), ('xr18', 'XR18 / X AIR'), ('avantis', 'Avantis / Avantis Solo'), ('other', 'Other')])
    levels = ''.join(f'<option value="{v}">{t}</option>' for v, t in [('beginner', 'Beginner'), ('intermediate', 'Intermediate'), ('advanced', 'Advanced')])
    body = f'''<div class="wrap prose ask-page"><h1>Ask a question</h1>
<p class="lede">Stuck on a channel, a console screen or a mix problem? Ask it here. A real person reads every question; there's no bot.</p>
<p class="muted">Good questions may get answered in the <a href="/faq/">FAQ</a> or the newsletter. We won't use your name unless you say it's OK.</p>
<form class="ask-form" {attrs} data-ask-form>
{'<input type="hidden" name="form-name" value="ask">' if netlify else ''}
<input type="hidden" name="_subject" value="Live Mix Settings question">
<div class="hp" aria-hidden="true"><label for="ask-website">Leave this empty</label><input id="ask-website" name="_gotcha" type="text" tabindex="-1" autocomplete="off"></div>
<label for="ask-q">Your question <span class="req">(required)</span></label>
<textarea id="ask-q" name="message" rows="6" required maxlength="4000" placeholder="e.g. My snare gate keeps opening on the kick. What should I change?"></textarea>
<div class="ask-row">
<div><label for="ask-console">Console <span class="muted">(optional)</span></label><select id="ask-console" name="console"><option value="">Choose a console</option>{consoles}</select></div>
<div><label for="ask-source">Source / channel <span class="muted">(optional)</span></label><input id="ask-source" name="source" type="text" maxlength="120" placeholder="e.g. kick, snare, vocal"></div>
<div><label for="ask-level">Your skill level <span class="muted">(optional)</span></label><select id="ask-level" name="skill_level"><option value="">Choose a level</option>{levels}</select></div>
</div>
<div class="ask-row">
<div><label for="ask-name">Name <span class="muted">(optional)</span></label><input id="ask-name" name="name" type="text" maxlength="80" autocomplete="name"></div>
<div><label for="ask-email">Email <span class="muted">(optional, if you want a reply or to hear when it's answered)</span></label><input id="ask-email" name="email" type="email" maxlength="200" autocomplete="email"></div>
</div>
<label class="ask-check"><input type="checkbox" name="name_ok" value="yes"> It's OK to use my first name if this gets answered in the FAQ or newsletter.</label>
<button type="submit">Send question</button>
<p class="muted small">Sent through Formspree to {e(CONTACT_EMAIL)}. See the <a href="/privacy/">privacy policy</a>.</p>
<p class="ask-msg" role="status" aria-live="polite"></p>
{'' if live else '<noscript><p class="muted">Questions open when the site launches.</p></noscript>'}
</form></div>'''
    return page(f'Ask a Live Sound Question | {SITE_NAME}', 'Ask a live sound question about your console, a channel or a mix problem. A real person reads every one; good ones may be answered in the FAQ or newsletter.', body, '/ask/',
                jsonld(crumbs_ld([('Library', '/'), ('Ask', '/ask/')])))

def privacy():
    em = e(CONTACT_EMAIL)
    body = f'''<div class="wrap prose"><h1>Privacy policy</h1>
<p class="muted">Effective date: October 30, 2026</p>
<p>Live Mix Settings is run by Rock The Boat Studio in central Ohio. This page explains, in plain words, what information the site handles.</p>
<h2>The Ask form</h2><p>If you send a question through the <a href="/ask/">Ask form</a>, what you type (your question, plus your name, email and any optional details you add) is processed by <a href="https://formspree.io/legal/privacy-policy" rel="noopener">Formspree</a> and sent to {em}. We use it to read and answer your question. We won't publish your name unless you say it's OK.</p>
<h2>Hosting</h2><p>The site's hosting and DNS are provided by Cloudflare. Like most web hosts, Cloudflare may log basic request data, such as your IP address, browser type and the pages requested, to deliver the site and keep it secure.</p>
<h2>Analytics and cookies</h2><p>We use Cloudflare Web Analytics to count visits and see which pages are popular. It doesn't use cookies, doesn't collect personal information, and doesn't track you across other sites. The site doesn't set its own cookies.</p>
<h2>Affiliate links</h2><p>Some gear links are, or may be, affiliate links. If you click one, the retailer may set cookies to track the referral. See the <a href="/about/#disclosure">affiliate disclosure</a>.</p>
<h2 id="newsletter">Newsletter</h2><p>If you sign up for the newsletter, your email address is stored with our email provider, <a href="https://kit.com/" rel="noopener">Kit (kit.com)</a>. We use it only to send the Live Mix Settings newsletter. You confirm by email before you're added, every email has an unsubscribe link, and we never sell or share your address. Email <a href="mailto:{em}">{em}</a> to have it deleted.</p>
<h2>Contact</h2><p>Questions about this policy, or want something you sent deleted? Email <a href="mailto:{em}">{em}</a>.</p></div>'''
    return page(f'Privacy Policy | {SITE_NAME}', 'How Live Mix Settings handles your information: the Ask form via Formspree, Cloudflare hosting logs, Cloudflare Web Analytics (no cookies and no personal data), cookies retailers may set on affiliate gear links, and how to reach us.', body, '/privacy/',
                jsonld(crumbs_ld([('Library', '/'), ('Privacy', '/privacy/')])))

def contact():
    em = e(CONTACT_EMAIL)
    body = f'''<div class="wrap prose"><h1>Contact</h1>
<p class="lede">Got a question, a correction or a card you'd like to see? We'd love to hear from you.</p>
<p>Email: <a href="mailto:{em}">{em}</a></p>
<p>Have a mixing question? Use the <a href="/ask/">Ask a question</a> form.</p>
<p>You can also find us on Instagram at <a href="{INSTAGRAM_URL}" rel="me noopener" target="_blank">@livemixsettings</a>.</p></div>'''
    return page(f'Contact | {SITE_NAME}', 'Contact Live Mix Settings by email at ask@livemixsettings.com, or ask a live sound question about your console, a channel or a mix problem using the Ask form.', body, '/contact/',
                jsonld(crumbs_ld([('Library', '/'), ('Contact', '/contact/')]), {"@type": "ContactPage", "name": "Contact Live Mix Settings", "url": abs_url('/contact/')}))

EXTRA_PAGES = [('/faq/', faq), ('/glossary/', glossary), ('/line-check/', line_check), ('/line-check/simple/', line_check_simple), ('/in-ear-monitors/', iem_guide), ('/in-ear-monitors/gear/', iem_gear), ('/microphones/', microphones), ('/ask/', ask), ('/privacy/', privacy), ('/contact/', contact)]

def write(path, s):
    p = os.path.join(OUT, path.strip('/'), 'index.html') if not path.endswith('.html') and not path.endswith('.xml') and not path.endswith('.txt') else os.path.join(OUT, path.strip('/'))
    if p.endswith('.html'):
        s = externalize_links(s)
    if p.endswith('.html') and not p.endswith('404.html'):  # root-relative -> relative links, so pages work on any host path and via file://
        depth = os.path.relpath(os.path.dirname(p), OUT).count(os.sep) + (0 if os.path.dirname(p) == OUT else 1)
        pre = '../' * depth or './'
        s = s.replace('href="/', 'href="' + pre).replace('src="/', 'src="' + pre)
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)

if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT); shutil.copytree(os.path.join(ROOT, 'static'), os.path.join(OUT, 'static'))
shutil.copy(os.path.join(ROOT, 'static', 'favicon.ico'), os.path.join(OUT, 'favicon.ico'))
shutil.copy(os.path.join(ROOT, 'static', 'apple-touch-icon.png'), os.path.join(OUT, 'apple-touch-icon.png'))
write('/', home()); write('/about/', about())
for u, fn in EXTRA_PAGES: write(u, fn())
# Wedge placement + worn-mic fitting guides (linked from /microphones/)
for gpath, gtitle, gdesc, gbody, gcrumbs, gextra in guides.PAGES:
    objs = [crumbs_ld(gcrumbs)]
    if gextra == 'howto':
        objs.append(guides.howto_fitting())
        objs[-1]['url'] = abs_url(gpath)
    write(gpath, page(gtitle, gdesc, gbody() + NEWSLETTER, gpath, jsonld(*objs)))
for m in mixers: write(f'/{m["slug"]}/', hub(m))
for c in cards: write(c['url'], card_page(c))
write('/404.html', page(f'Page Not Found | {SITE_NAME}', 'This page does not exist. Browse the library of free live sound starting settings by console, or check the FAQ and glossary.',
      '<div class="wrap prose"><h1>No signal on this channel.</h1><p>That page doesn\'t exist (or it moved).</p><ul>'
      + ''.join(f'<li><a href="/{m["slug"]}/">{e(m["short"])} starting settings</a></li>' for m in mixers if m['status'] == 'active')
      + '<li><a href="/faq/">Live sound FAQ</a></li><li><a href="/glossary/">Live sound glossary</a></li></ul><p><a href="/">Back to the library</a></p></div>', '/404.html', noindex=True))
# sitemap: every indexable page (noindex pages such as 404 and empty "coming soon" hubs are left out)
newest = max([src_date(c) for c in cards] or [TODAY])
lastmod = {'/': newest, '/about/': TODAY, '/faq/': mdate('pages/faq.md'), '/glossary/': mdate('pages/glossary.md'), '/line-check/': mdate('pages/line-check-checklist.md'), '/line-check/simple/': mdate('pages/line-check-simple.md'),
           '/in-ear-monitors/': mdate('pages/iem-guide.md'), '/in-ear-monitors/gear/': mdate('iem-gear.json'), '/microphones/': mdate('mics.json'), '/ask/': TODAY, '/privacy/': '2026-11-13', '/contact/': TODAY}
lastmod.update({g[0]: TODAY for g in guides.PAGES})
lastmod.update({f'/{m["slug"]}/': max([src_date(c) for c in cards if c['mixer'] is m] or [TODAY]) for m in mixers})
lastmod.update({c['url']: src_date(c) for c in cards})
indexable = [x for x in SEO_LOG if not x[3]]
urls = [x[0] for x in indexable]
write('/sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{abs_url(u)}</loc><lastmod>{lastmod.get(u, TODAY)}</lastmod></url>\n' for u in urls) + '</urlset>\n')
open(os.path.join(OUT, '_redirects'), 'w').write('/m32/ /x32/ 301\n/m32 /x32/ 301\n')  # Preserve M32 alias across rebuilds
open(os.path.join(OUT, '_headers'), 'w').write('/*\n  Strict-Transport-Security: max-age=31536000; includeSubDomains\n/favicon.ico\n  Content-Type: image/x-icon\n')  # Cloudflare Pages response headers (no preload)
llms = [f'# {SITE_NAME}', '', '> Free starting settings for live sound engineers, by console and source: high-pass filter, gate, EQ, compression and FX send, with where each control lives on the console. Every setting is a starting point to adjust by ear.', '',
        'Covers Behringer X32 / Midas M32, Behringer XR18 (X AIR) and Allen & Heath Avantis. Each card cites the manufacturer manual. Written for church, school and bar-band volunteers and working engineers.', '',
        '## Key pages', f'- [Library of all cards]({abs_url("/")}): every starting-point card, filterable by console, source and skill level',
        f'- [Live sound FAQ]({abs_url("/faq/")}): gain staging, feedback, monitors, EQ, compression, IEMs, church sound, streaming',
        f'- [Glossary]({abs_url("/glossary/")}): plain-English definitions of live sound terms',
        f'- [Line check checklist]({abs_url("/line-check/")}): step-by-step line check before sound check',
        f'- [In-ear monitor guide]({abs_url("/in-ear-monitors/")}): wired vs wireless IEMs, personal mixers, building an IEM mix, console setup',
        f'- [IEM gear list]({abs_url("/in-ear-monitors/gear/")}): earphones, wireless IEM systems and personal mixers by price tier',
        f'- [Live microphone list]({abs_url("/microphones/")}): live mics by type and use with pattern, range, sensitivity, max SPL, phantom and price',
        f'- [Wedge placement by mic pattern]({abs_url("/microphones/wedge-placement/")}): where to put floor wedges for cardioid, supercardioid, hypercardioid and omni',
        f'- [Fitting lavs, headsets and earsets]({abs_url("/microphones/fitting-guide/")}): six-step fitting order and movement test for worn mics', '', '## Consoles']
llms += [f'- [{m["name"]} starting settings]({abs_url("/" + m["slug"] + "/")})' for m in mixers if m['status'] == 'active']
llms += ['', '## Cards'] + [f'- [{c["mixer"]["short"]} {c["name"]} settings]({abs_url(c["url"])}): HPF {c["hpf"]["freq"]}, comp {c["comp"]["ratio"]}' for c in cards]
llms += ['', '## Optional', f'- [About]({abs_url("/about/")})', f'- [Ask a question]({abs_url("/ask/")})']
write('/llms.txt', '\n'.join(llms) + '\n')
write('/robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {abs_url("/sitemap.xml")}\n')
# SEO sanity check: unique titles/descriptions and their lengths (warn, don't fail)
seen_t, seen_d = {}, {}
for pth, t, d_, ni in SEO_LOG:
    if t in seen_t: print(f'SEO warning: duplicate title on {pth} and {seen_t[t]}')
    if d_ in seen_d and not ni: print(f'SEO warning: duplicate description on {pth} and {seen_d[d_]}')
    seen_t[t] = pth; seen_d[d_] = pth
    if len(t) > 65: print(f'SEO warning: title {len(t)} chars on {pth}')
    if not ni and not 120 <= len(d_) <= 165: print(f'SEO warning: description {len(d_)} chars on {pth}')
print(f'Built {len(cards)} cards, {len(SEO_LOG)} pages ({len(urls)} in sitemap) -> {OUT}')
