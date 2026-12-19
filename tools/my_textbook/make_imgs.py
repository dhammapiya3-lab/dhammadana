# 원서 PDF 에서 연습 그림·대화 만화(저자 그림, CC BY-NC)를 잘라 public/my-textbook/img/ 에 둠 (운영자 요청 2026-12-19)
# 사진·남의 캐릭터·화면 갈무리(쇼터스톡·카카오 캐릭터·날씨 앱 등)는 넣지 않음.
import sys, os, warnings; warnings.filterwarnings('ignore')
import pymupdf as fitz
from PIL import Image, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'public', 'my-textbook', 'img')
CUT = {  # 이름: (책, PDF 쪽, (x0, y0, x1, y1) pt)
 'bk1-p29-dots2': (1, 29, (120, 490, 470, 705)),
 'bk1-p30-dots3': (1, 30, (150, 125, 470, 360)),
 'bk1-p30-dots4': (1, 30, (150, 410, 490, 700)),
 'bk1-p104-chair': (1, 104, (60, 196, 175, 290)),
 'bk1-p105-family': (1, 105, (80, 121, 530, 450)),
 'bk1-p117-map': (1, 117, (85, 420, 525, 728)),
 'bk1-p118-room-a': (1, 118, (60, 360, 545, 712)),
 'bk1-p119-room-b': (1, 119, (60, 381, 545, 716)),
 'bk1-p120-shops': (1, 120, (112, 98, 500, 398)),
}
for b, pages in ((1, (43, 75, 107, 143, 177, 215)), (2, (15, 53, 89, 125, 156, 189))):
    for p in pages: CUT[f'bk{b}-p{p}-comic'] = (b, p, (18, 42, 594, 722))
PDF = {1: 'orig/Beginning_Korean_1.pdf', 2: 'orig/Beginning_Korean_2.pdf'}
docs = {k: fitz.open(os.path.join(HERE, v)) for k, v in PDF.items()}
for name, (b, p, r) in CUT.items():
    if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
    pix = docs[b][p - 1].get_pixmap(dpi=150, clip=fitz.Rect(*r))
    im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    bg = Image.new('RGB', im.size, 'white')
    box = ImageChops.difference(im, bg).convert('L').point(lambda v: 255 if v > 24 else 0).getbbox()
    if box: im = im.crop((max(0, box[0] - 8), max(0, box[1] - 8), min(im.width, box[2] + 8), min(im.height, box[3] + 8)))
    im = im.convert('L') if name.endswith('comic') or 'dots' in name or 'room' in name or 'chair' in name else im
    im.save(os.path.join(OUT, name + '.png'), optimize=False)
    print(name, im.size, os.path.getsize(os.path.join(OUT, name + '.png')) // 1024, 'KB')
