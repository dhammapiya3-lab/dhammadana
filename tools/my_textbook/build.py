#!/usr/bin/env python3
"""md(간단 표시) → HTML·TXT·DOCX·PDF·사이트용 JSON  — usage: build.py src.md outbase"""
import re, sys, json, html, subprocess, os, unicodedata
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

src, outbase = sys.argv[1], sys.argv[2]
lines = open(src, encoding='utf-8').read().split('\n')
meta = {}
blocks = []          # (kind, data)
vocab = []
i = 0
in_vocab = False
while i < len(lines):
    ln = lines[i].rstrip()
    if ln.startswith('%') and not ln.startswith('%toc') and not ln.startswith('%index'):
        k, _, v = ln[1:].partition(' '); meta[k] = v; i += 1; continue
    if not ln.strip():
        in_vocab = False; i += 1; continue
    if ln.startswith('|'):
        rows = []
        while i < len(lines) and lines[i].startswith('|'):
            rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')]); i += 1
        blocks.append(('table', rows)); continue
    if ln in ('%toc', '%index'):
        blocks.append((ln[1:], None)); i += 1; continue
    m = re.match(r'^(#{1,3}) (.*)', ln)
    if m:
        blocks.append(('h%d' % len(m.group(1)), m.group(2))); in_vocab = False; i += 1; continue
    if ln.startswith('**단어'):
        in_vocab = True
    if in_vocab and ln.startswith('- '):
        k, sep, v = ln[2:].partition(' — ')
        if sep: vocab.append((k.strip(), v.strip()))
    m = re.match(r'^@([^:]+): (.*)', ln)
    if m:
        blocks.append(('dlg', (m.group(1), m.group(2)))); i += 1; continue
    m = re.match(r'^!\[(.*?)\]\((\S+)\)$', ln)
    if m:
        blocks.append(('img', (m.group(1), m.group(2)))); i += 1; continue
    if ln.startswith('✎ '):
        blocks.append(('write', ln[2:])); i += 1; continue
    m = re.match(r'^( *)- (.*)', ln)
    if m:
        blocks.append(('li', (len(m.group(1)) // 2, m.group(2)))); i += 1; continue
    m = re.match(r'^ {2,}(.*)', ln)
    if m:
        blocks.append(('li', (2, m.group(1)))); i += 1; continue
    blocks.append(('p', ln)); i += 1

# 색인
seen = {}
for k, v in vocab:
    if k not in seen: seen[k] = v
index = sorted(seen.items(), key=lambda kv: kv[0])

heads = [(k, t) for k, t in blocks if k in ('h1', 'h2')]
def anchor(n): return 'h%d' % n

# ---------- inline ----------
def inl_html(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'(?<![\w*])\*([^*]+?)\*(?![\w*])', r'<i>\1</i>', t)
    t = re.sub(r'(https?://[^\s)<]+)', r'<a href="\1">\1</a>', t)
    return t
def inl_txt(t):
    t = re.sub(r'\*\*(.+?)\*\*', r'\1', t)
    return re.sub(r'(?<![\w*])\*([^*]+?)\*(?![\w*])', r'\1', t)

# ---------- HTML ----------
def to_html(for_pdf=True):
    out = []
    hn = 0
    out.append('<header class="cover"><h1 class="title">%s</h1><p class="sub">%s</p><p class="auth">%s</p></header>'
               % (inl_html(meta.get('title', '')), inl_html(meta.get('subtitle', '')), inl_html(meta.get('author', ''))))
    li_open = 0
    for k, d in blocks:
        if k != 'li' and li_open:
            out.append('</ul>' * li_open); li_open = 0
        if k in ('h1', 'h2', 'h3'):
            if k in ('h1', 'h2'):
                hn += 1; out.append('<%s id="%s">%s</%s>' % (k, anchor(hn), inl_html(d), k))
            else:
                out.append('<h3>%s</h3>' % inl_html(d))
        elif k == 'p':
            cls = ' class="ex"' if re.match(r'^(예|A:|B:|\(\d\)|\d\.)', d) else ''
            out.append('<p%s>%s</p>' % (cls, inl_html(d)))
        elif k == 'li':
            lv, t = d
            while li_open < lv + 1: out.append('<ul>'); li_open += 1
            while li_open > lv + 1: out.append('</ul>'); li_open -= 1
            out.append('<li>%s</li>' % inl_html(t))
        elif k == 'dlg':
            out.append('<div class="dlg"><span class="sp">%s</span><span class="tx">%s</span></div>' % (inl_html(d[0]), inl_html(d[1])))
        elif k == 'img':
            out.append('<figure class="fig"><img src="file://%s" alt="%s"></figure>' % (os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'public' + d[1])), html.escape(d[0])))
        elif k == 'write':
            out.append('<div class="wr"><span class="model" lang="ko">%s</span><span class="blank"></span></div>' % inl_html(d))
        elif k == 'table':
            out.append('<table>' + ''.join('<tr>' + ''.join('<td>%s</td>' % inl_html(c) for c in r) + '</tr>' for r in d) + '</table>')
        elif k == 'toc':
            out.append('<ol class="toc">')
            n = 0
            for hk, ht in heads:
                n += 1
                if 'မာတိကာ' in ht or '목차' in ht: continue
                out.append('<li class="%s"><a href="#%s">%s</a></li>' % (hk, anchor(n), inl_html(ht)))
            out.append('</ol>')
        elif k == 'index':
            out.append('<div class="idx">' + ''.join('<p><span lang="ko">%s</span> — %s</p>' % (html.escape(a), inl_html(b)) for a, b in index) + '</div>')
    if li_open: out.append('</ul>' * li_open)
    css = open(os.path.join(os.path.dirname(__file__), 'book.css')).read()
    return ('<!DOCTYPE html><html lang="my"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body>%s</body></html>'
            % (html.escape(meta.get('title', '')), css, '\n'.join(out)))

# ---------- TXT ----------
def to_txt():
    o = [inl_txt(meta.get('title', '')), inl_txt(meta.get('subtitle', '')), inl_txt(meta.get('author', '')), '']
    for k, d in blocks:
        if k == 'h1': o += ['', '=' * 40, inl_txt(d), '=' * 40, '']
        elif k == 'h2': o += ['', '■ ' + inl_txt(d), '']
        elif k == 'h3': o += ['', '[' + inl_txt(d) + ']']
        elif k == 'p': o.append(inl_txt(d))
        elif k == 'li': o.append('  ' * d[0] + '• ' + inl_txt(d[1]))
        elif k == 'dlg': o.append('%s: %s' % (d[0], inl_txt(d[1])))
        elif k == 'img': o.append('[ပုံ — %s]' % d[0])
        elif k == 'write': o.append('✎ %s   → ____________________' % d)
        elif k == 'table': o += [' | '.join(inl_txt(c) for c in r) for r in d]
        elif k == 'toc':
            for hk, ht in heads:
                if 'မာတိကာ' in ht or '목차' in ht: continue
                o.append(('' if hk == 'h1' else '   ') + inl_txt(ht))
        elif k == 'index': o += ['%s — %s' % (a, inl_txt(b)) for a, b in index]
    return '\n'.join(o).replace('\n\n\n', '\n\n') + '\n'

# ---------- DOCX ----------
MY_FONT, KO_FONT = 'Padauk', 'Noto Sans CJK KR'
def set_fonts(run, size=None, bold=None, italic=None, color=None):
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None: rf = OxmlElement('w:rFonts'); rpr.insert(0, rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs'): rf.set(qn(a), MY_FONT)
    rf.set(qn('w:eastAsia'), KO_FONT)
    if size: run.font.size = Pt(size);
    if size:
        szcs = OxmlElement('w:szCs'); szcs.set(qn('w:val'), str(int(size * 2))); rpr.append(szcs)
    if bold is not None: run.bold = bold
    if italic is not None: run.italic = italic
    if color: run.font.color.rgb = RGBColor.from_string(color)
def add_inline(par, t, size=11, bold=False, color=None):
    pos = 0
    for m in re.finditer(r'\*\*(.+?)\*\*|(?<![\w*])\*([^*]+?)\*(?![\w*])', t):
        if m.start() > pos: set_fonts(par.add_run(t[pos:m.start()]), size, bold, False, color)
        if m.group(1): set_fonts(par.add_run(m.group(1)), size, True, False, color)
        else: set_fonts(par.add_run(m.group(2)), size, bold, True, color)
        pos = m.end()
    if pos < len(t): set_fonts(par.add_run(t[pos:]), size, bold, False, color)
def shade(cell, hexcolor):
    tcPr = cell._element.get_or_add_tcPr(); s = OxmlElement('w:shd')
    s.set(qn('w:val'), 'clear'); s.set(qn('w:color'), 'auto'); s.set(qn('w:fill'), hexcolor); tcPr.append(s)
def to_docx(path):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for a in ('left_margin', 'right_margin'): setattr(sec, a, Cm(2.2))
    sec.top_margin = sec.bottom_margin = Cm(2.2)
    st = doc.styles['Normal']; st.font.size = Pt(11)
    st.paragraph_format.space_after = Pt(4); st.paragraph_format.line_spacing = 1.3
    rpr = st.element.get_or_add_rPr(); rf = OxmlElement('w:rFonts')
    for a in ('w:ascii', 'w:hAnsi', 'w:cs'): rf.set(qn(a), MY_FONT)
    rf.set(qn('w:eastAsia'), KO_FONT); rpr.insert(0, rf)
    for lvl, sz in ((1, 20), (2, 15), (3, 12.5)):
        hs = doc.styles['Heading %d' % lvl]
        hr = hs.element.get_or_add_rPr(); hrf = OxmlElement('w:rFonts')
        for a in ('w:ascii', 'w:hAnsi', 'w:cs'): hrf.set(qn(a), MY_FONT)
        hrf.set(qn('w:eastAsia'), KO_FONT); hr.insert(0, hrf)
        hs.font.size = Pt(sz); hs.font.color.rgb = RGBColor.from_string(['', '7A3E1D', '8C4A22', '444444'][lvl])
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_inline(p, meta.get('title', ''), 22, True, '7A3E1D')
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; add_inline(p, meta.get('subtitle', ''), 13)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; add_inline(p, meta.get('author', ''), 12)
    for k, d in blocks:
        if k in ('h1', 'h2', 'h3'):
            if k == 'h1': doc.add_page_break()
            h = doc.add_heading(level=int(k[1])); add_inline(h, d, {'h1': 20, 'h2': 15, 'h3': 12.5}[k], True, {'h1': '7A3E1D', 'h2': '8C4A22', 'h3': '444444'}[k])
        elif k == 'p':
            add_inline(doc.add_paragraph(), d)
        elif k == 'li':
            p = doc.add_paragraph(style='List Bullet' if d[0] == 0 else 'List Bullet 2'); add_inline(p, d[1])
        elif k == 'dlg':
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(2.2); p.paragraph_format.first_line_indent = Cm(-2.2)
            set_fonts(p.add_run(d[0] + ':\t'), 11, True, False, '8C4A22'); add_inline(p, d[1])
            p.paragraph_format.tab_stops.add_tab_stop(Cm(2.2))
        elif k == 'img':
            from PIL import Image as _I
            fp = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'public' + d[1]))
            w, h = _I.open(fp).size
            doc.add_picture(fp, width=Cm(min(15, 15 * w / 900)))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif k == 'write':
            t = doc.add_table(rows=1, cols=2); t.style = 'Table Grid'
            c0, c1 = t.rows[0].cells
            add_inline(c0.paragraphs[0], d, 14); shade(c0, 'FBF3E4'); c0.width = Cm(7); c1.width = Cm(9.6)
            doc.add_paragraph()
        elif k == 'table':
            ncol = max(len(r) for r in d)
            t = doc.add_table(rows=len(d), cols=ncol); t.style = 'Table Grid'
            for ri, r in enumerate(d):
                for ci, c in enumerate(r):
                    add_inline(t.rows[ri].cells[ci].paragraphs[0], c, 10)
            doc.add_paragraph()
        elif k == 'toc':
            for hk, ht in heads:
                if 'မာတိကာ' in ht or '목차' in ht: continue
                p = doc.add_paragraph();
                if hk == 'h2': p.paragraph_format.left_indent = Cm(0.8)
                add_inline(p, ht, 11, hk == 'h1')
        elif k == 'index':
            for a, b in index:
                p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(1)
                set_fonts(p.add_run(a), 11, True); add_inline(p, ' — ' + b, 11)
    # 쪽 번호
    fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run(); f1 = OxmlElement('w:fldChar'); f1.set(qn('w:fldCharType'), 'begin')
    it = OxmlElement('w:instrText'); it.text = 'PAGE'; f2 = OxmlElement('w:fldChar'); f2.set(qn('w:fldCharType'), 'end')
    r._r.append(f1); r._r.append(it); r._r.append(f2)
    doc.core_properties.title = meta.get('title', ''); doc.core_properties.author = meta.get('author', '')
    doc.save(path)

# ---------- 사이트용 JSON ----------
def to_json():
    return {'meta': meta, 'blocks': blocks, 'index': index}

h = to_html()
open(outbase + '.html', 'w', encoding='utf-8').write(h)
open(outbase + '.txt', 'w', encoding='utf-8').write(to_txt())
to_docx(outbase + '.docx')
json.dump(to_json(), open(outbase + '.json', 'w', encoding='utf-8'), ensure_ascii=False)
subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                '--print-to-pdf=' + os.path.abspath(outbase + '.pdf'), 'file://' + os.path.abspath(outbase + '.html')],
               check=True, capture_output=True)
print('blocks', len(blocks), 'vocab', len(index))
