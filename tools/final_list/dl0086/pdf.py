#!/usr/bin/env python3
"""python3 pdf.py 결과.xlsx 결과.pdf — 최종 교정 목록 엑셀을 글꼴이 든 PDF 로 (크롬 인쇄)"""
import base64,html,os,sys
from openpyxl import load_workbook
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(H,'../../..')
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
e=lambda v:html.escape(str(v if v is not None else '')).replace('\n','<br>')
v=load_workbook(sys.argv[1],data_only=True); out=[]
for ws in v:
    out.append('<section>'); rows=[[c.value for c in r] for r in ws.iter_rows()]
    out.append(f'<h1>{e(rows[0][0])}</h1>'); body=rows[1:]
    if ws.title!='묶음별 합계':
        while body and any(body[0]): out.append(f'<p>{e(body.pop(0)[0])}</p>')
    body=[r for r in body if any(x is not None for x in r)]
    if ws.title=='미얀마어 원문':
        out.append('<table class="k">')
        pics=iter(['orig_27.png','orig_16.png','orig_38.png'])
        for r in body:
            if r[0]=='쪽' and out[-1]!='<table class="k">': out.append('</table><table class="k">')
            img=f'<img src="data:image/png;base64,{b(os.path.join(H,next(pics)))}">' if r[0]=='인쇄본 그림' else e(r[1])
            out.append(f'<tr><th>{e(r[0])}</th><td class="{"my" if r[0] in ("미얀마어 원문","낱말 뜻","원서") else ""}">{img}</td></tr>')
        out.append('</table>')
    else:
        w=[ws.column_dimensions[c].width for c in 'ABCDEFGH'[:len(body[0])]]
        out.append('<table>'+''.join(f'<col style="width:{100*x/sum(w):.1f}%">' for x in w)+'<thead><tr>'+''.join(f'<th>{e(x)}</th>' for x in body[0])+'</tr></thead>')
        out+=['<tr>'+''.join(f'<td>{e(x)}</td>' for x in r)+'</tr>' for r in body[1:]]; out.append('</table>')
    out.append('</section>')
css=f"""@font-face{{font-family:MM;src:url(data:font/woff2;base64,{b(R+'/public/fonts/noto-myanmar/NotoSansMyanmar-400.woff2')});unicode-range:U+1000-109F,U+AA60-AA7F,U+A9E0-A9FF}}
body{{font:9.5pt/1.55 MM,"Noto Sans","Noto Sans CJK KR",sans-serif;word-break:keep-all;overflow-wrap:anywhere}} section+section{{break-before:page}} h1{{font-size:14pt}}
table{{border-collapse:collapse;width:100%;table-layout:fixed}} th,td{{border:1px solid #cfd6e0;padding:4px 6px;text-align:left;vertical-align:top}} th{{background:#e8eef7}} tr{{break-inside:avoid}}
.k th{{width:15%}} .k{{font-size:9pt;line-height:1.45;break-inside:avoid;margin-bottom:8mm}} .my{{font-size:10.5pt;line-height:1.75}} img{{width:105mm}}"""
with sync_playwright() as p:
    br=p.chromium.launch(); g=br.new_page(); g.set_content(f'<html lang="ko"><style>{css}</style>{"".join(out)}</html>'); g.evaluate('document.fonts.ready')
    g.pdf(path=sys.argv[2],format='A4',landscape=True,margin=dict(top='14mm',bottom='14mm',left='12mm',right='12mm'),display_header_footer=True,header_template='<i></i>',footer_template='<div style="font-size:8px;width:100%;text-align:center"><span class="pageNumber"></span> / <span class="totalPages"></span></div>')
    br.close()
