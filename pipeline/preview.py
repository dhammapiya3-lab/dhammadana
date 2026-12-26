"""원본 그림을 800px 로 줄여 review/<책>/<이야기>/NN.jpg 로 (번역할 때 보는 용도)
python3 pipeline/preview.py <책> [이야기파일 ...]"""
import json, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from fetch_ocr import get, BASE
cat = json.load(open("data/catalog.json", encoding="utf-8"))
slug = sys.argv[1]; only = set(sys.argv[2:]); fails = 0
BIG = set(open("jobs/review_big.txt").read().split()) if os.path.exists("jobs/review_big.txt") else set()
for sf, st in cat["books"][slug]["stories"].items():
    if only and sf not in only: continue
    sid = sf.rsplit(".", 1)[0]
    for n, it in enumerate([i for i in st["items"] if "img" in i], 1):
        c = os.path.join("cache/orig", slug, it["img"])
        if slug in BIG and not os.path.exists(c):  # 큰 원본은 보관함에 있는 것만 — 원작 사이트에 새로 요청하지 않음 (2026-12-26)
            print("보관함에 없음:", it["img"], flush=True); continue
        try:
            if not os.path.exists(c):
                os.makedirs(os.path.dirname(c), exist_ok=True); open(c, "wb").write(get(BASE + slug + "/" + it["img"]))
            try:
                im = Image.open(c).convert("RGB")
            except Exception:
                if slug in BIG: print("보관함 그림이 깨짐:", it["img"], flush=True); continue
                open(c, "wb").write(get(BASE + slug + "/" + it["img"]))
                im = Image.open(c).convert("RGB")
        except Exception as e:
            # 한 장을 못 받아도 다른 책·이야기 미리보기는 계속 만든다
            print("그림을 못 받음:", it["img"], e, flush=True); fails += 1
            if fails >= 3:
                print(slug, ": 세 장 연속 못 받아 이 책 미리보기는 멈춤", flush=True); sys.exit(0)
            continue
        fails = 0
        if slug in BIG:  # 검수 대화용 큰 원본(1600px) — jobs/review_big.txt 에 적은 책만, 보관함에 있는 그림으로 (2026-12-24)
            g = f"review/_big/{slug}/{sid}/{n:02d}.jpg"; os.makedirs(os.path.dirname(g), exist_ok=True); im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS).save(g, quality=92)
        im = im.resize((800, round(im.height * 800 / im.width)), Image.LANCZOS)
        o = f"review/{slug}/{sid}/{n:02d}.jpg"; os.makedirs(os.path.dirname(o), exist_ok=True); im.save(o, quality=80)
    print(sid, flush=True)
