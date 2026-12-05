"""『대념처경 주석서 2』(DL-0051) 부록 도표 두 개를 그림(PNG)으로 — public/uploads/DL-0051-table1.png·table2.png
  python3 tools/dl0051_tables.py 책.hwp
글자·칸 합치기(rowspan·colspan)·칸 너비·칸 바탕색·굵게는 한글 파일의 표 그대로. 글자색(파랑·빨강)은 넣지 않음(색 강조를 쓰지 않는 지침).
PDF 412쪽은 한자 몇 자(尋·伺·精進)가 빠져 찍혀 있어 PDF 쪽을 잘라 쓰지 않고 한글 파일에서 다시 그림.
소리로 읽을 글(say)은 hwp2text_dl0051.py 가 같은 칸 글로 텍스트 JSON 에 넣음.
"""
import sys, os, subprocess, html, re, json
FIX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dl0051_fixes.json')))
import xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright

src = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/tmp/dl0051'; os.makedirs(WORK, exist_ok=True)
xmlp = os.path.join(WORK, 'book.xml')
if not os.path.exists(xmlp) or os.path.getmtime(xmlp) < os.path.getmtime(src):
    with open(xmlp, 'wb') as f: subprocess.run(['hwp5proc', 'xml', src], stdout=f, check=True)
root = ET.parse(xmlp).getroot()
DI = root.find('DocInfo')
CS = list(DI.iter('CharShape'))
FILL = {}
for k, b in enumerate(DI.iter('BorderFill'), 1):
    f = b.find('FillColorPattern')
    FILL[k] = f.get('background-color') if f is not None else '#ffffff'

def ctext(cell):
    out = []
    for p in cell.iter('Paragraph'):
        s = ''
        for e in p.iter('Text'):
            t = html.escape((e.text or '').replace('　', ' '))
            if not t: continue
            c = CS[int(e.get('charshape-id'))]
            s += f'<b>{t}</b>' if c.get('bold') == '1' and t.strip() else t
        s = s.strip()
        if s: out.append(s)
    h = '<br>'.join(out)
    for a, b, _ in FIX:   # 운영자가 정한 교정 — 굵게 표시가 낀 곳도 맞춤
        pat = ''.join(re.escape(ch) + '(?:</?b>)*' for ch in a)
        h = re.sub(pat, lambda m: b, h)
    return h

CSS = '''body{margin:0;background:#fff;font-family:"Inter","Noto Sans CJK KR","Noto Sans KR",sans-serif;color:#222}
.w{padding:28px 30px;display:inline-block}
table{border-collapse:collapse;font-size:17px;line-height:1.45;table-layout:fixed}
td{border:1px solid #555;padding:7px 10px;vertical-align:middle;word-break:keep-all}
td.n{text-align:center}'''
tables = list(root.find('BodyText').iter('TableControl'))
assert len(tables) == 2, len(tables)
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for k, t in enumerate(tables, 1):
        rows = {}
        for c in t.iter('TableCell'):
            rows.setdefault(int(c.get('row')), []).append(c)
        # 열 너비: 칸 하나짜리 칸의 너비로
        colw = {}
        for c in t.iter('TableCell'):
            if c.get('colspan') == '1': colw[int(c.get('col'))] = max(colw.get(int(c.get('col')), 0), int(c.get('width')))
        scale = 1100 / sum(colw.values())
        h = '<table><colgroup>' + ''.join(f'<col style="width:{round(colw[x] * scale)}px">' for x in sorted(colw)) + '</colgroup>'
        for r in sorted(rows):
            h += '<tr>'
            for c in sorted(rows[r], key=lambda c: int(c.get('col'))):
                last = int(c.get('col')) + int(c.get('colspan')) == len(colw)
                h += (f'<td rowspan="{c.get("rowspan")}" colspan="{c.get("colspan")}" class="{"" if last else "n"}" '
                      f'style="background:{FILL.get(int(c.get("borderfill-id")), "#fff")}">{ctext(c)}</td>')
            h += '</tr>'
        h += '</table>'
        pg = br.new_page(device_scale_factor=1.6)
        pg.set_content(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="w">{h}</div>')
        out = os.path.join(REPO, 'public/uploads', f'DL-0051-table{k}.png')
        pg.locator('.w').screenshot(path=out)
        print('→', out)
    br.close()
