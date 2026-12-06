"""한 편의 미리보기(/tmp/pv/<이야기>)에서 원문 영어 낱말이 남았는지 글자 인식으로 찾기.
쓰는 법: python3 engscan.py <책> <이야기>   — 원문(OCR json)에 있던 4글자 이상 낱말만 잡음(빠알리 게송 등은 걸러짐)"""
import json, re, subprocess, sys, glob
from paths import SB
book, sid = sys.argv[1], sys.argv[2]
o = json.load(open(f'{SB}/data/ocr/{book}/{sid}.json'))
W = set()
for p in o:
    for t in [b['en'] for b in p['boxes']] + p.get('loose', []): W |= {w.lower() for w in re.findall(r'[A-Za-z]{4,}', t)}
W -= set('this that with from have were they them their there what when which will would your about into been than then also such only very more most some'.split())
bad = 0
for f in sorted(glob.glob(f'/tmp/pv/{sid}/*.jpg')):
    t = subprocess.run(['tesseract', f, '-', '-l', 'eng', '--psm', '11'], capture_output=True, text=True).stdout
    hit = sorted({w for w in re.findall(r'[A-Za-z]{4,}', t) if w.lower() in W})
    if len(hit) >= 2: bad += 1; print(f, hit)
print('남은 영어 의심:', bad, '장')
