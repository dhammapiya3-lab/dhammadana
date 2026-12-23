#!/usr/bin/env python3
"""「법문집으로 배우는 한국어」 해설 전체를 PDF·DOCX·TXT 로 (운영자 요청 2026-12-20 — 『생각할 거리를 드립니다』부터)

  MY_EXPORT=1 npm run build            # tools/out/my-talklearn/<ID>.export.json (tools/my_talklearn.mjs, BOOKS 의 dl: true 책만)
  python3 tools/my_talklearn_export.py [<ID>…] [--force]
  → public/my-talk/<ID>/<ID>.pdf · .docx · .txt · index.json (쪽 수·크기·만든 날·src 판)

해설·본문(content/my-talklearn, content/parallel, content/texts)이 바뀌어 main 에 올라가면
.github/workflows/my-talklearn-files.yml 이 이 순서를 저절로 돌려 파일을 새로 올린다.
자료(export.json)와 이 도구가 그대로면 index.json 의 src 가 같아 다시 만들지 않는다(쓸데없는 커밋 막기).
글자는 화면(/my/talk/)과 같은 자료 그대로 — 해설이 없는(ko_check 가 맞지 않는) 잠언은 원문·번역만.
낱말·문법은 앞에서 나왔어도 문장마다 모두 그 자리에 다시 적는다 (운영자 결정 2026-12-20 '그냥 다 반복해서 쓰는 걸로' —
한때 다시 나온 것을 '(ရှေ့မှာ လေ့လာခဲ့ပြီး — 처음 자리 · 쪽)'·'→ (ရှေ့က ရှင်းလင်းချက်ကို ကြည့်ပါ …)' 한 줄로 줄였으나
문법 설명이 대부분 한두 줄이라 줄이는 효과보다 앞쪽을 찾아가는 불편이 커서 되돌림; 쪽 번호도 잠언 머리 쪽이라 어긋났음).
PDF 두 권 나눠 받기 (운영자 요청 2026-12-20 — 추가 선택, 전체 PDF 도 그대로): 내용 양이 반쯤 되는 잠언 앞에서
새 쪽으로 시작하게(break-before) 전체 PDF 를 만들고 그 쪽에서 잘라 <ID>-1.pdf(표지~앞 잠언) · <ID>-2.pdf(표지 + 그 잠언~끝).
쪽 번호는 전체 PDF 그대로 이어짐. index.json 의 parts.
장마다 따로 (운영자 요청 2026-12-24 — DL-0001, BOOKS 의 vol: 'ch'): 양이 많아 전체 한 파일이 25MB(Cloudflare Pages 한도)를 넘는 책은
전체 파일을 만들지 않고 책의 장마다 <ID>-<N>.pdf · .docx · .txt 를 만든다(표지마다 장 이름, 단락 번호는 책 전체 번호 그대로).
index.json 의 vols [{n, my, ko, a, b, pdf, docx, txt}]. 만든 파일이 하나라도 25MB 를 넘으면 멈춤.
"""
import sys, os, re, json, html, hashlib, subprocess, datetime, tempfile
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.oxml.document import CT_Body

# python-docx 는 문단을 더할 때마다 문서 끝의 sectPr 을 처음부터 찾아 문단이 많으면 아주 느려짐 — 늘 맨 끝이므로 바로 봄
_ffi = CT_Body.first_child_found_in
CT_Body.first_child_found_in = lambda self, *tags: self[-1] if tags == ('w:sectPr',) and len(self) and self[-1].tag == qn('w:sectPr') else _ffi(self, *tags)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT = os.path.join(ROOT, 'tools/out/my-talklearn')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
FORCE = '--force' in sys.argv
ids = args or sorted(f[:-12] for f in os.listdir(OUT) if f.endswith('.export.json'))

MYD = lambda n: str(n).translate(str.maketrans('0123456789', '၀၁၂၃၄၅၆၇၈၉'))
esc = lambda s: html.escape(str(s or ''), quote=False)
MY_FONT_DOCX, KO_FONT_DOCX = 'Myanmar Text', 'Malgun Gothic'   # 윈도 기본 글꼴 (맥은 Word 가 비슷한 글꼴로 바꿈)
ND_URL, SA_URL = 'https://creativecommons.org/licenses/by-nc-nd/4.0/', 'https://creativecommons.org/licenses/by-nc-sa/4.0/'
# 이용 조건 (운영자 요청 2026-12-20): 한국어 번역 글 CC BY-NC-ND 4.0 · 대역·단어 풀이·문법 등 학습 자료 CC BY-NC-SA 4.0 — 표지(PDF·DOCX)·머리(TXT)에
LIC_URLS = f'CC BY-NC-ND 4.0: {ND_URL}\nCC BY-NC-SA 4.0: {SA_URL}'
SELF = hashlib.md5(open(__file__, 'rb').read()).hexdigest()[:10]


def prepare(D):
    """잠언 머리 글"""
    ui = lambda k, l='my': (D['ui'].get(k) or {}).get(l, '')
    for ui_, u in enumerate(D['units']):
        u['head_my'] = ui('tl_title') if u['title'] else f"{MYD(u['n'])} {ui('tl_unit')}"
        u['head_ko'] = ui('tl_title', 'ko') if u['title'] else f"{u['n']}{ui('tl_unit', 'ko')}"
        u['_i'] = ui_
    return ui


def vol_my(v):
    return f"({MYD(v['n'])}) {v['my']}"


def pos_of(D, p):
    return f"{D['pos'].get(p, '')} ({p})" if p else ''


# ---------------- HTML → PDF ----------------
CSS = """
@font-face{font-family:NMy;src:url('file://%(f)s/NotoSansMyanmar-400.woff2');font-weight:400}
@font-face{font-family:NMy;src:url('file://%(f)s/NotoSansMyanmar-700.woff2');font-weight:700}
@page{size:A4;margin:18mm 17mm 18mm 17mm;@bottom-center{content:counter(page)}}
body{font-family:NMy,'Noto Sans CJK KR','Noto Sans KR',sans-serif;font-size:10.5pt;line-height:1.75;color:#222}
[lang=ko]{font-family:'Noto Sans CJK KR','Noto Sans KR',NMy,sans-serif}
h1{font-size:22pt;color:#7a3e1d;margin:0 0 6pt;line-height:1.5}
h2{font-size:14pt;color:#7a3e1d;border-bottom:1.5pt solid #d9b98a;padding-bottom:2pt;margin:0 0 8pt;break-after:avoid}
h2 small{font-size:10.5pt;color:#8c4a22;font-weight:400;margin-left:6pt}
.cover{text-align:center;padding-top:60mm;break-after:page}
.cover .ko{font-size:15pt;margin:4pt 0 14pt}.cover .by{font-size:12pt}
.cover .lt{margin-top:24pt;font-size:13pt;color:#8c4a22}.cover .d{margin:18pt auto 0;max-width:140mm;font-size:10pt;color:#555}
.cover .lic{margin-top:16pt;font-size:9pt;color:#444;border-top:0.6pt solid #e7d6b8;padding-top:8pt}
.cover.cv{padding-top:18mm}
.cover .vol{font-size:14pt;font-weight:700;color:#7a3e1d;margin:0 0 14pt}
.cover .u{margin-top:30pt;font-size:9.5pt;color:#666}
.unit{margin-top:22pt;padding-top:4pt}
.unit.brk{break-before:page;margin-top:0}
.whole{background:#fbf6ec;border:0.6pt solid #e7d6b8;border-radius:4pt;padding:6pt 10pt;margin-bottom:10pt}
.whole p{margin:2pt 0}.whole .ko{color:#333}.pg{font-size:8.5pt;color:#777}
ol.ss{padding-left:0;list-style:none;counter-reset:s}
li.s{margin:0 0 12pt;padding-top:6pt;border-top:0.5pt dashed #ccc}
li.s:first-child{border-top:0}
.smy{font-size:11pt;margin:0}.sko{font-size:11pt;margin:2pt 0 0;font-weight:700}
.rom{font-family:'Noto Sans','DejaVu Sans',sans-serif;font-size:9pt;color:#666;margin:1pt 0 4pt}
table.nis{border-collapse:collapse;margin:4pt 0;font-size:9.5pt;break-inside:auto}
table.nis td{border:0.5pt solid #d8cbb5;padding:1pt 6pt;vertical-align:top}
table.nis td:first-child{background:#fbf3e4;white-space:nowrap}
.note{font-size:9.5pt;background:#f4f4f4;padding:3pt 6pt;border-left:2pt solid #aaa;margin:4pt 0}
.lab{font-size:9pt;font-weight:700;color:#8c4a22;margin:6pt 0 2pt}
.w{margin:0 0 4pt 8pt;font-size:9.5pt;break-inside:avoid}
.w b{font-size:10.5pt}.w .p{color:#666}.w .f{color:#444}.w .x{color:#333}
.g{margin:0 0 4pt 8pt;font-size:9.5pt;break-inside:avoid}.g .pt{font-weight:700}.g .ex{color:#444}.g .at{color:#777;font-size:8.5pt}
.ai{font-size:9pt;color:#777}
"""


def to_html(D, ui):
    f = os.path.join(ROOT, 'public/fonts/noto-myanmar')
    vol = D.get('vol')
    o = [f"<section class='cover{' cv' if vol else ''}'><h1>{esc(D['title_my'])}</h1><p class='ko' lang='ko'>『{esc(D['title_ko'])}』</p>"
         + (f"<p class='vol'>{esc(vol_my(vol))}<br><span lang='ko'>{esc(vol['ko'])}</span></p>" if vol else '') +
         f"<p class='by'>{esc(D['by'])}<br><span lang='ko'>{esc(D['by_ko'])}</span></p>"
         f"<p class='lt'>{esc(ui('learn_talk'))}<br><span lang='ko'>{esc(ui('learn_talk', 'ko'))}</span></p>"
         f"<p class='d'>{esc(ui('tl_desc'))}</p><p class='d ai'>{esc(ui('tl_ai_note'))}<br><span lang='ko'>{esc(ui('tl_ai_note', 'ko'))}</span></p>"
         f"<p class='d lic'>{esc(ui('tl_license'))}<br><span lang='ko'>{esc(ui('tl_license', 'ko'))}</span><br>{esc(LIC_URLS).replace(chr(10), '<br>')}</p>"
         f"<p class='u'>{esc(D['url'])}<br>{esc(D['date'])}</p></section>"]
    for u in D['units']:
        d = u['d'] or {}
        o.append(f"<section class='unit{' brk' if u['_i'] == D.get('_split') else ''}'><h2>{esc(u['head_my'])}<small lang='ko'>{esc(u['head_ko'])}</small></h2><div class='whole'>")
        o += [f"<p>{esc(r[0])}</p>".replace('\n', '<br>') for r in u['rows']]
        o += [f"<p class='ko' lang='ko'>{esc(r[1])}</p>".replace('\n', '<br>') for r in u['rows']]
        if u['pg']:
            o.append(f"<p class='pg'>{esc(ui('orig_page').replace('{n}', MYD(u['pg'])))} · <span lang='ko'>『{esc(D['title_ko'])}』</span></p>")
        o.append("</div><ol class='ss'>")
        for si, (my, ko) in enumerate(u['rows']):
            s = (d.get('sents') or [None] * (si + 1))[si] if si < len(d.get('sents') or []) else None
            o.append(f"<li class='s'><p class='smy'>{esc(my)}</p><p class='sko' lang='ko'>{esc(ko)}</p>".replace('\n', '<br>'))
            if s:
                if s.get('rom'): o.append(f"<p class='rom'>{esc(s['rom'])}</p>")
                if s.get('nis'):
                    o.append(f"<p class='lab'>{esc(ui('tl_nissaya'))}</p><table class='nis'>" + ''.join(
                        f"<tr><td lang='ko'>{esc(k)}</td><td>{esc(m)}</td></tr>" for k, m in s['nis']) + '</table>')
                if s.get('note'): o.append(f"<p class='note'>{esc(s['note'])}</p>")
                if s.get('vocab'):
                    o.append(f"<p class='lab'>{esc(ui('tl_vocab'))}</p>")
                    for vi, v in enumerate(s['vocab']):
                        k, m, p = v[0], v[1], v[2] if len(v) > 2 else ''
                        fm, ex, r = (v[3] if len(v) > 3 else ''), (v[4] if len(v) > 4 else ''), (v[5] if len(v) > 5 else '')
                        o.append(f"<div class='w'><b lang='ko'>{esc(k)}</b>{' <span class=rom>' + esc(r) + '</span>' if r else ''}"
                                 f"{' · <span class=p>' + esc(pos_of(D, p)) + '</span>' if p else ''} — {esc(m)}"
                                 f"{'<br><span class=f lang=ko>' + esc(fm) + '</span>' if fm else ''}{'<br><span class=x>' + esc(ex) + '</span>' if ex else ''}</div>")
                if s.get('grammar'):
                    o.append(f"<p class='lab'>{esc(ui('tl_grammar'))}</p>")
                    for g in s['grammar']:
                        body = f"<br>{esc(g['my'])}" if g.get('my') else ''
                        o.append(f"<div class='g'><span class='pt' lang='ko'>{esc(g['pt'])}</span>{body}{'<br><span class=ex>' + esc(g['ex']) + '</span>' if g.get('ex') else ''}</div>")
            o.append('</li>')
        o.append('</ol></section>')
    return (f"<!DOCTYPE html><html lang='my'><head><meta charset='utf-8'><title>{esc(D['title_my'])}</title>"
            f"<style>{CSS % {'f': f}}</style></head><body>{''.join(o)}</body></html>")


# ---------------- TXT ----------------
def to_txt(D, ui):
    vol = D.get('vol')
    o = [D['title_my'], f"『{D['title_ko']}』"] + ([vol_my(vol), vol['ko']] if vol else []) + [D['by'], D['by_ko'], '', ui('learn_talk'), ui('learn_talk', 'ko'), '',
         ui('tl_desc'), '', ui('tl_ai_note'), ui('tl_ai_note', 'ko'), '', ui('tl_license'), ui('tl_license', 'ko'), LIC_URLS, '', D['url'], D['date'], '']
    for u in D['units']:
        d = u['d'] or {}
        o += ['', '=' * 40, f"{u['head_my']}  ({u['head_ko']})", '=' * 40, '']
        o += [r[0] for r in u['rows']] + [''] + [r[1] for r in u['rows']]
        if u['pg']: o.append(f"({ui('orig_page').replace('{n}', MYD(u['pg']))})")
        for si, (my, ko) in enumerate(u['rows']):
            s = (d.get('sents') or [])[si] if si < len(d.get('sents') or []) else None
            o += ['', f"■ {MYD(si + 1)}.", my, ko]
            if not s: continue
            if s.get('rom'): o.append(s['rom'])
            if s.get('nis'):
                o += ['', f"[{ui('tl_nissaya')}]"] + [f"  {k} — {m}" for k, m in s['nis']]
            if s.get('note'): o += ['', '※ ' + s['note']]
            if s.get('vocab'):
                o += ['', f"[{ui('tl_vocab')}]"]
                for vi, v in enumerate(s['vocab']):
                    v = list(v) + [''] * (6 - len(v))
                    o.append(f"  • {v[0]}{' (' + v[5] + ')' if v[5] else ''}{' · ' + pos_of(D, v[2]) if v[2] else ''} — {v[1]}")
                    if v[3]: o.append(f"    {v[3]}")
                    if v[4]: o.append(f"    {v[4]}")
            if s.get('grammar'):
                o += ['', f"[{ui('tl_grammar')}]"]
                for g in s['grammar']:
                    o.append(f"  • {g['pt']}")
                    if g.get('my'): o.append(f"    {g['my']}")
                    if g.get('ex'): o.append(f"    {g['ex']}")
    return '\ufeff' + re.sub(r'\n{3,}', '\n\n', '\n'.join(o)) + '\n'


# ---------------- DOCX ----------------
def fonts(run, size=None, bold=None, color=None):
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None: rf = OxmlElement('w:rFonts'); rpr.insert(0, rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs'): rf.set(qn(a), MY_FONT_DOCX)
    rf.set(qn('w:eastAsia'), KO_FONT_DOCX)
    if size:
        run.font.size = Pt(size); sc = OxmlElement('w:szCs'); sc.set(qn('w:val'), str(int(size * 2))); rpr.append(sc)
    if bold is not None: run.bold = bold
    if color: run.font.color.rgb = RGBColor.from_string(color)
    return run


def para(doc, t='', size=10.5, bold=False, color=None, indent=0, after=2, align=None):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(after)
    if indent: p.paragraph_format.left_indent = Cm(indent)
    if align: p.alignment = align
    if t: fonts(p.add_run(t), size, bold, color)
    return p


def shade(cell, hexcolor):
    tcPr = cell._element.get_or_add_tcPr(); s = OxmlElement('w:shd')
    s.set(qn('w:val'), 'clear'); s.set(qn('w:color'), 'auto'); s.set(qn('w:fill'), hexcolor); tcPr.append(s)


def to_docx(D, ui, path):
    doc = Document(); sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2)
    st = doc.styles['Normal']; st.font.size = Pt(10.5); st.paragraph_format.line_spacing = 1.25
    rpr = st.element.get_or_add_rPr(); rf = OxmlElement('w:rFonts')
    for a in ('w:ascii', 'w:hAnsi', 'w:cs'): rf.set(qn(a), MY_FONT_DOCX)
    rf.set(qn('w:eastAsia'), KO_FONT_DOCX); rpr.insert(0, rf)
    C = WD_ALIGN_PARAGRAPH.CENTER
    vol = D.get('vol')
    for _ in range(6): para(doc)
    para(doc, D['title_my'], 22, True, '7A3E1D', align=C)
    para(doc, f"『{D['title_ko']}』", 15, align=C, after=10)
    if vol: para(doc, vol_my(vol), 14, True, '7A3E1D', align=C); para(doc, vol['ko'], 13, True, '7A3E1D', align=C, after=10)
    para(doc, D['by'], 12, align=C); para(doc, D['by_ko'], 11, align=C, after=16)
    para(doc, ui('learn_talk'), 13, False, '8C4A22', align=C); para(doc, ui('learn_talk', 'ko'), 12, False, '8C4A22', align=C, after=12)
    para(doc, ui('tl_desc'), 10, align=C, after=8)
    para(doc, ui('tl_ai_note'), 9, color='777777', align=C); para(doc, ui('tl_ai_note', 'ko'), 9, color='777777', align=C, after=16)
    para(doc, ui('tl_license'), 9, color='444444', align=C); para(doc, ui('tl_license', 'ko'), 9, color='444444', align=C)
    for ln in LIC_URLS.split('\n'): para(doc, ln, 8.5, color='666666', align=C, after=0)
    para(doc, after=10)
    para(doc, D['url'], 9, color='666666', align=C); para(doc, D['date'], 9, color='666666', align=C)
    for u in D['units']:
        d = u['d'] or {}
        if u is not D['units'][0]: para(doc, after=10)
        else: doc.add_page_break()
        h = doc.add_heading(level=2); fonts(h.add_run(u['head_my']), 15, True, '7A3E1D'); fonts(h.add_run('   ' + u['head_ko']), 11, False, '8C4A22')
        t = doc.add_table(rows=1, cols=1); t.style = 'Table Grid'; c = t.rows[0].cells[0]; shade(c, 'FBF6EC')
        p0 = c.paragraphs[0]; first = True
        for r in u['rows']:
            p = p0 if first else c.add_paragraph(); first = False; fonts(p.add_run(r[0]), 10.5)
        for r in u['rows']:
            fonts(c.add_paragraph().add_run(r[1]), 10.5)
        if u['pg']: fonts(c.add_paragraph().add_run(f"{ui('orig_page').replace('{n}', MYD(u['pg']))} · 『{D['title_ko']}』"), 8.5, False, '777777')
        para(doc, after=4)
        for si, (my, ko) in enumerate(u['rows']):
            s = (d.get('sents') or [])[si] if si < len(d.get('sents') or []) else None
            para(doc, f"{MYD(si + 1)}.  {my}", 11, after=0)
            para(doc, ko, 11, True, after=2, indent=0.6)
            if s:
                if s.get('rom'): para(doc, s['rom'], 9, color='666666', indent=0.6)
                if s.get('nis'):
                    para(doc, ui('tl_nissaya'), 9, True, '8C4A22', after=1)
                    t = doc.add_table(rows=len(s['nis']), cols=2); t.style = 'Table Grid'
                    for ri, (k, m) in enumerate(s['nis']):
                        a, b = t.rows[ri].cells; shade(a, 'FBF3E4')
                        fonts(a.paragraphs[0].add_run(k), 9.5); fonts(b.paragraphs[0].add_run(m), 9.5)
                    para(doc, after=1)
                if s.get('note'): para(doc, '※ ' + s['note'], 9.5, color='444444', indent=0.3)
                if s.get('vocab'):
                    para(doc, ui('tl_vocab'), 9, True, '8C4A22', after=1)
                    for vi, v in enumerate(s['vocab']):
                        v = list(v) + [''] * (6 - len(v))
                        p = para(doc, indent=0.4, after=0)
                        fonts(p.add_run(v[0]), 10.5, True)
                        if v[5]: fonts(p.add_run('  ' + v[5]), 8.5, False, '666666')
                        if v[2]: fonts(p.add_run(' · ' + pos_of(D, v[2])), 9, False, '666666')
                        fonts(p.add_run(' — ' + v[1]), 9.5)
                        if v[3]: para(doc, v[3], 9, color='444444', indent=0.9, after=0)
                        if v[4]: para(doc, v[4], 9, indent=0.9, after=2)
                if s.get('grammar'):
                    para(doc, ui('tl_grammar'), 9, True, '8C4A22', after=1)
                    for g in s['grammar']:
                        p = para(doc, indent=0.4, after=0); fonts(p.add_run(g['pt']), 10, True)
                        if g.get('my'): para(doc, g['my'], 9.5, indent=0.9, after=0)
                        if g.get('ex'): para(doc, g['ex'], 9, color='444444', indent=0.9, after=2)
            para(doc, after=6)
    fp = sec.footer.paragraphs[0]; fp.alignment = C
    r = fp.add_run(); f1 = OxmlElement('w:fldChar'); f1.set(qn('w:fldCharType'), 'begin')
    it = OxmlElement('w:instrText'); it.text = 'PAGE'; f2 = OxmlElement('w:fldChar'); f2.set(qn('w:fldCharType'), 'end')
    r._r.append(f1); r._r.append(it); r._r.append(f2)
    doc.core_properties.title = f"{D['title_my']} — {ui('learn_talk')}"; doc.core_properties.author = 'dhammadana.kr'
    doc.save(path)


def head_pages(D, pdf):
    """잠언마다 머리(h2 의 한국어 '12번째 잠언'·'책 제목')가 처음 보이는 쪽 — {잠언 차례: 쪽}"""
    txt = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout.split('\f')
    out = {}; pg = 0
    for u in D['units']:
        pat = re.compile(r'(?<![0-9])' + re.escape(u['head_ko']).replace('\\ ', '\\s*'))
        for j in range(pg, len(txt)):
            if pat.search(txt[j]): out[u['_i']] = j + 1; pg = j; break
    return out


def split_at(D):
    """두 권으로 나눌 자리 — 자료 글 양이 반을 넘는 잠언의 차례"""
    w = [len(json.dumps(u['rows'], ensure_ascii=False)) + len(json.dumps(u['d'] or {}, ensure_ascii=False)) for u in D['units']]
    half, acc = sum(w) / 2, 0
    for i, x in enumerate(w):
        if acc + x / 2 >= half and i >= 2: return i
        acc += x
    return len(w) // 2


def write_parts(D, base):
    """전체 PDF 를 나눔: 1권 = 1쪽~나눌 잠언 앞, 2권 = 표지(1쪽) + 나눌 잠언~끝 — 나눌 잠언 쪽은 머리 글로 찾고 그 쪽 첫머리인지 확인"""
    from pypdf import PdfReader, PdfWriter
    k = D['_split']; pk = head_pages(D, base + '.pdf').get(k)
    if not pk: sys.exit('나눌 잠언의 쪽을 찾지 못함')
    txt = subprocess.run(['pdftotext', '-f', str(pk), '-l', str(pk), '-layout', base + '.pdf', '-'], capture_output=True, text=True).stdout
    top = ' '.join([ln.strip() for ln in txt.splitlines() if ln.strip()][:3])
    if not re.search(r'(?<![0-9])' + re.escape(D['units'][k]['head_ko']).replace('\\ ', '\\s*'), top):
        sys.exit(f'나눌 쪽 {pk} 이 잠언 머리로 시작하지 않음: {top[:60]}')
    src = PdfReader(base + '.pdf'); n = len(src.pages); out = []
    for no, rng in ((1, list(range(0, pk - 1))), (2, [0] + list(range(pk - 1, n)))):
        w = PdfWriter()
        for i in rng: w.add_page(src.pages[i])
        w.add_metadata({'/Title': f"{D['title_my']} ({no}/2)"})
        p = f'{base}-{no}.pdf'
        with open(p, 'wb') as f: w.write(f)
        us = D['units'][:k] if no == 1 else D['units'][k:]
        out.append({'n': no, 'a': us[0]['n'], 'b': us[-1]['n'], 'pages': len(rng), 'bytes': os.path.getsize(p)})
    return out


def pdf_pages(p):
    b = open(p, 'rb').read()
    return len(re.findall(rb'/Type\s*/Page[^s]', b))


def chrome():
    for c in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser'):
        if subprocess.run(['which', c], capture_output=True).returncode == 0: return c
    sys.exit('크롬을 찾지 못함')


def build(D, ui, base, opts=()):
    """자료 하나 → base.txt · base.docx · base.pdf"""
    open(base + '.txt', 'w', encoding='utf-8').write(to_txt(D, ui))
    to_docx(D, ui, base + '.docx')
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as h:
        h.write(to_html(D, ui)); hp = h.name
    subprocess.run([chrome(), '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer', *opts,
                    '--allow-file-access-from-files', '--print-to-pdf=' + base + '.pdf', 'file://' + hp], check=True, capture_output=True)
    os.unlink(hp)
    return {'pdf': {'bytes': os.path.getsize(base + '.pdf'), 'pages': pdf_pages(base + '.pdf')},
            'docx': {'bytes': os.path.getsize(base + '.docx')}, 'txt': {'bytes': os.path.getsize(base + '.txt')}}


for bid in ids:
    raw = open(os.path.join(OUT, bid + '.export.json'), 'rb').read()
    src = hashlib.md5(raw).hexdigest()[:10] + '-' + SELF
    dst = os.path.join(ROOT, 'public/my-talk', bid); os.makedirs(dst, exist_ok=True)
    mf = os.path.join(dst, 'index.json')
    if not FORCE and os.path.exists(mf) and json.load(open(mf)).get('src') == src:
        print(bid, '그대로 (자료가 바뀌지 않음)'); continue
    D = json.loads(raw)
    D['date'] = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d')
    ui = prepare(D)
    base = os.path.join(dst, bid)
    meta = {'src': src, 'date': D['date'], 'units': len(D['units']), 'done': sum(1 for u in D['units'] if u['d'])}
    if D.get('vols'):   # 장마다 따로
        meta['vols'] = []
        for v in D['vols']:
            us = [u for u in D['units'] if u['ch'] == v['ch'] or (u['title'] and v['n'] == 1)]
            m = build({**D, 'vol': v, 'units': us}, ui, f"{base}-{v['n']}", ['--disable-pdf-tagging'])
            meta['vols'].append({'n': v['n'], 'my': v['my'], 'ko': v['ko'], 'a': max(1, us[0]['n']), 'b': us[-1]['n'], **m})
            print(bid, meta['vols'][-1], flush=True)
        if sum(v['b'] - v['a'] + 1 for v in meta['vols']) != len(D['units']) - 1: sys.exit('장으로 나눈 단락 수가 전체와 다름')
    else:
        D['_split'] = split_at(D)
        m = build(D, ui, base)
        meta.update({'pdf': m['pdf'], 'parts': write_parts(D, base), 'docx': m['docx'], 'txt': m['txt']})
    big = [f for f in os.listdir(dst) if os.path.getsize(os.path.join(dst, f)) > 25 * 1024 * 1024]
    if big: sys.exit(f'25MB 를 넘는 파일(Cloudflare Pages 에 올릴 수 없음): {big}')
    json.dump(meta, open(mf, 'w'), ensure_ascii=False, indent=1)
    print(bid, meta)
