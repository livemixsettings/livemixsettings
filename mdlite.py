"""Tiny Markdown -> HTML converter for the content pages (glossary, FAQ, line check, IEM guide).
Zero dependencies. Handles: # headings (with ids), paragraphs, nested - / 1. lists, - [ ] checkboxes,
> blockquotes, | tables |, ---, **bold**, *italic*, _italic_, `code`, [links](url) and bare URLs."""
import re, html
e = html.escape

def slugify(t):
    t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'[^a-z0-9]+', '-', html.unescape(t).lower()).strip('-')
    return t or 'section'

def inline(s):
    keep = []
    def stash(h):
        keep.append(h); return f'\x00{len(keep)-1}\x00'
    s = e(s, quote=False)
    s = re.sub(r'`([^`]+)`', lambda m: stash(f'<code>{m.group(1)}</code>'), s)
    s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: stash(f'<a href="{m.group(2)}" rel="noopener">{m.group(1)}</a>'), s)
    s = re.sub(r'(?<![\w"=/])(https?://[^\s<>()]+[^\s<>().,;:!?])', lambda m: stash(f'<a href="{m.group(1)}" rel="noopener">{m.group(1)}</a>'), s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', s)
    s = re.sub(r'(?<![\w])_(?!\s)(.+?)(?<!\s)_(?![\w])', r'<em>\1</em>', s)
    s = re.sub(r'\x00(\d+)\x00', lambda m: keep[int(m.group(1))], s)
    s = re.sub(r'\x00(\d+)\x00', lambda m: keep[int(m.group(1))], s)
    return s

LI = re.compile(r'^(\s*)([-*+]|\d+[.)])\s+(.*)$')

def render_list(lines, i, base):
    m = LI.match(lines[i]); ordered = m.group(2)[0].isdigit()
    out = ['<ol>' if ordered else '<ul>']
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            # blank line: list continues only if the next non-blank line is a list item at this depth or deeper
            j = i + 1
            while j < len(lines) and not lines[j].strip(): j += 1
            if j < len(lines) and LI.match(lines[j]) and len(LI.match(lines[j]).group(1)) >= base:
                i = j; continue
            break
        m = LI.match(line)
        if m:
            ind = len(m.group(1))
            if ind < base: break
            if ind == base and m.group(2)[0].isdigit() != ordered: break
            if ind > base:
                sub, i = render_list(lines, i, ind)
                out[-1] = out[-1][:-5] + sub + '</li>' if out[-1].endswith('</li>') else out[-1] + sub
                continue
            text = m.group(3)
            cb = re.match(r'\[( |x|X)\]\s+(.*)', text)
            if cb:
                chk = ' checked' if cb.group(1) != ' ' else ''
                out.append(f'<li class="check"><label><input type="checkbox"{chk}> {inline(cb.group(2))}</label></li>')
            else:
                out.append(f'<li>{inline(text)}</li>')
            i += 1
        elif len(line) - len(line.lstrip()) > base:  # continuation line of the previous item
            out[-1] = out[-1][:-5] + ' ' + inline(line.strip()) + '</li>'; i += 1
        else:
            break
    out.append('</ol>' if ordered else '</ul>')
    return ''.join(out), i

def render(md, heading_ids=True, shift=0):
    lines = md.replace('\r\n', '\n').split('\n')
    out, para, i, seen = [], [], 0, {}
    def flush():
        if para: out.append('<p>' + inline(' '.join(x.strip() for x in para)) + '</p>'); para.clear()
    while i < len(lines):
        line = lines[i]; st = line.strip()
        if not st: flush(); i += 1; continue
        h = re.match(r'^(#{1,6})\s+(.*?)\s*#*$', st)
        if h:
            flush(); lvl = min(6, len(h.group(1)) + shift); txt = inline(h.group(2))
            hid = ''
            if heading_ids:
                sid = slugify(h.group(2)); n = seen.get(sid, 0); seen[sid] = n + 1
                hid = f' id="{sid}{"-" + str(n) if n else ""}"'
            out.append(f'<h{lvl}{hid}>{txt}</h{lvl}>'); i += 1; continue
        if re.match(r'^(-{3,}|\*{3,}|_{3,})$', st): flush(); out.append('<hr>'); i += 1; continue
        if st.startswith('>'):
            flush(); q = []
            while i < len(lines) and lines[i].strip().startswith('>'):
                q.append(re.sub(r'^\s*>\s?', '', lines[i])); i += 1
            out.append('<blockquote>' + render('\n'.join(q), False) + '</blockquote>'); continue
        if st.startswith('|') and i + 1 < len(lines) and re.match(r'^\s*\|?\s*:?-{2,}', lines[i+1]):
            flush()
            cells = lambda r: [c.strip() for c in r.strip().strip('|').split('|')]
            head = cells(lines[i]); i += 2; rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                rows.append(cells(lines[i])); i += 1
            th = ''.join(f'<th>{inline(c)}</th>' for c in head)
            trs = ''.join('<tr>' + ''.join(f'<td data-l="{e(re.sub(r"[*_`]", "", head[k]) if k < len(head) else "")}">{inline(c)}</td>' for k, c in enumerate(r)) + '</tr>' for r in rows)
            out.append(f'<div class="tablewrap"><table class="mdtable"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'); continue
        if LI.match(line):
            flush(); lst, i = render_list(lines, i, len(LI.match(line).group(1))); out.append(lst); continue
        para.append(line); i += 1
    flush()
    return '\n'.join(out)
