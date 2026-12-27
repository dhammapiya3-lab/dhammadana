"""번역문(ko/<책>/<이야기>.json)으로 한글 그림을 만든다.
python3 pipeline/render.py <책> <이야기id> [--src 원본폴더] [--out 출력폴더]
ko 파일 형식: [{"img": "images/...-01-Original.jpg", "boxes": [{"seed":[x,y], "ko":"...", "align":"left|center"}]}]
출력: <out>/<책>/<이야기id>/big/01.jpg (원본 크기), s/01.jpg (800px)
"""
import cv2, numpy as np, json, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from boxes import region_masks

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "GowunDodum-Regular.ttf")
LATIN = os.path.join(HERE, "fonts", "Inter-Italic.otf")  # 한글 없는 로마자 줄(빠알리 원문 ā ṃ ñ …)은 원작처럼 기울임 글꼴로
import re as _re


def is_latin(t):
    return bool(_re.search(r"[A-Za-zĀ-ỿ]", t)) and not _re.search(r"[가-힣]", t)


# 한글 글꼴에 없는 빠알리 글자(ṁ ṃ ṭ ḍ ṇ ḷ …)는 바른 로마자 글꼴로 섞어 그림 (네모로 깨지지 않게)
UPRIGHT = os.path.join(HERE, "fonts", "Inter-Regular.otf")
try:
    from fontTools.ttLib import TTFont as _TT
    KO_CMAP = set(_TT(FONT).getBestCmap())
except Exception:
    KO_CMAP = None
# 한자(戒壇 등)·「」 는 한글 글꼴에 없어 네모로 깨지므로 한자 글꼴로 섞어 그림 (KS X 1001 한자 4,888자, 2026-11-21)
HANJA = os.path.join(HERE, "fonts", "NotoSansKR-Hanja.otf")
try:
    HJ_CMAP = set(_TT(HANJA).getBestCmap()) if os.path.exists(HANJA) else set()
except Exception:
    HJ_CMAP = set()


class Fonts:
    def __init__(self, size):
        self.size = size
        self.ko = ImageFont.truetype(FONT, size)
        self.la = ImageFont.truetype(LATIN, max(9, round(size * 0.92)))
        self.up = ImageFont.truetype(UPRIGHT, max(9, round(size * 0.9))) if os.path.exists(UPRIGHT) else self.ko
        self.hj = ImageFont.truetype(HANJA, max(9, round(size * 0.95))) if HJ_CMAP else self.up

    def pick(self, t):
        return self.la if is_latin(t) else self.ko

    def runs(self, t):
        f = self.pick(t)
        if f is self.la or KO_CMAP is None:
            return [(t, f)]
        out = []
        for ch in t:
            g = self.ko if (ord(ch) in KO_CMAP or ch.isspace()) else (self.hj if ord(ch) in HJ_CMAP else self.up)
            if out and out[-1][1] is g: out[-1][0] += ch
            else: out.append([ch, g])
        return [tuple(r) for r in out]

    def width(self, draw, t):
        return sum(draw.textlength(a, font=g) for a, g in self.runs(t))
INK = (40, 30, 25)


def inscribed(mask, aspect, W):
    """말풍선 모양(mask) 안에 들어가는 가장 큰 네모 (가로:세로 = aspect). 들어갈 수 있는 자리 가운데 말풍선 한가운데에 가장 가까운 곳."""
    m = max(2, W // 300)
    E = cv2.erode(mask.astype(np.uint8), np.ones((m, m), np.uint8))
    if not E.any():
        return None
    ys, xs = np.where(E > 0); gx, gy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    def fit_at(hh):
        hw = hh * aspect
        k = cv2.getStructuringElement(cv2.MORPH_RECT, (max(1, int(2 * hw) + 1), max(1, int(2 * hh) + 1)))
        R = cv2.erode(E, k, borderValue=0)
        return R if R.any() else None
    lo, hi = 1.0, float(max(E.shape)) / 2
    for _ in range(18):
        mid = (lo + hi) / 2
        if fit_at(mid) is not None: lo = mid
        else: hi = mid
    R = fit_at(lo)
    if R is None:
        return None
    ry, rx = np.where(R > 0); n = np.argmin((rx - gx) ** 2 + (ry - gy) ** 2); cx, cy = rx[n], ry[n]
    hw = lo * aspect
    return (int(cx - hw), int(cy - lo), int(cx + hw), int(cy + lo))


def solid(mask):
    """말풍선 모양의 바깥 테두리만 남기고 안의 구멍(지운 글자 자리·무늬)은 메움 — 가장자리 거리 잴 때 구멍을 테두리로 보지 않게"""
    m = (mask > 0).astype(np.uint8); out = np.zeros_like(m)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if cs: cv2.drawContours(out, cs, -1, 1, -1)
    return out > 0


def inner_rect(full, tb):
    x0, y0, x1, y1 = tb
    m = max(3, full.shape[1] // 300)
    er = cv2.erode(full, np.ones((m, m), np.uint8))
    def ok(a, b, c, d):
        return a >= 0 and b >= 0 and c <= er.shape[1] and d <= er.shape[0] and er[b:d, a:c].size and er[b:d, a:c].min() == 255
    # 영어 글이 있던 자리에서 너무 멀리 벗어나지 않게 (꼬리·틈으로 새는 것 막기)
    th, tw = y1 - y0, x1 - x0
    lim = (x0 - max(8, tw * .12), y0 - max(8, th * .45), x1 + max(8, tw * .12), y1 + max(8, th * .45))
    changed = True
    while changed:
        changed = False
        for d in [(-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)]:
            n = (x0 + d[0], y0 + d[1], x1 + d[2], y1 + d[3])
            if n[0] >= lim[0] and n[1] >= lim[1] and n[2] <= lim[2] and n[3] <= lim[3] and ok(*n):
                x0, y0, x1, y1 = n; changed = True
    return x0, y0, x1, y1


def wrap(draw, text, fonts, maxw):
    out = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split(" "):
            t = (cur + " " + word).strip()
            if fonts.width(draw, t) <= maxw or not cur:
                cur = t
            else:
                out.append(cur); cur = word
        out.append(cur)
    return out


TARGET = 16  # 그림 속 글자 크기 목표 (800px 기준)


def fit(draw, text, w, h, maxsize):
    for size in range(maxsize, 9, -1):
        f = Fonts(size)
        lines = wrap(draw, text, f, w)
        lh = size * 1.25
        if all(f.width(draw, l) <= w for l in lines) and lh * len(lines) <= h:
            return f, lines, lh
    f = Fonts(10)
    return f, wrap(draw, text, f, w), 13


def keep_lines(img, out, rect, W, depth=18):
    """rect(800px 기준) 둘레 띠에서 원본의 길이 40px 넘는 가는 가로·세로 선을 out 에 되살림.
    depth: 숫자면 네 변 모두 안쪽 depth px, {"t":7,"l":5} 처럼 주면 그 변만 (바깥은 늘 14px)."""
    H = img.shape[0]; kk = W / 800
    x0, y0, x1, y1 = [int(round(v * kk)) for v in rect]
    mo, L = int(14 * kk), max(20, int(40 * kk))
    dp = depth if isinstance(depth, dict) else {s: depth for s in "tblr"}
    a0, b0, a1, b1 = max(0, x0 - mo), max(0, y0 - mo), min(W, x1 + mo), min(H, y1 + mo)
    crop = img[b0:b1, a0:a1]
    thin = (np.abs(crop.astype(np.int16) - cv2.medianBlur(crop, 9).astype(np.int16)).max(2) > 40).astype(np.uint8)
    ln = cv2.morphologyEx(thin, cv2.MORPH_OPEN, np.ones((1, L), np.uint8)) | cv2.morphologyEx(thin, cv2.MORPH_OPEN, np.ones((L, 1), np.uint8))
    band = np.zeros_like(ln)
    for s_, d_ in dp.items():
        d_ = int(d_ * kk)
        if s_ == "t": band[0:max(0, y0 + d_ - b0), :] = 1
        if s_ == "b": band[max(0, y1 - d_ - b0):, :] = 1
        if s_ == "l": band[:, 0:max(0, x0 + d_ - a0)] = 1
        if s_ == "r": band[:, max(0, x1 - d_ - a0):] = 1
    ln = (ln & band).astype(np.uint8)
    # 상자 변 길이의 절반 넘게 이어진 선만 (화살표·두루마리 끝 같은 짧은 조각은 되살리지 않음)
    n_, lb_, st_, _ = cv2.connectedComponentsWithStats(ln, 8)
    keep_ = [q for q in range(1, n_) if st_[q, 2] >= 0.5 * (x1 - x0) or st_[q, 3] >= 0.5 * (y1 - y0)]
    ln = cv2.dilate(np.isin(lb_, keep_).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    res = out.copy(); sub = res[b0:b1, a0:a1]; sub[ln] = crop[ln]
    return res


def row_fill(out, rects, rect, angle, W, thr=12, vert=False, wide=False):
    """rects 안의 어두운 글자 획만 찾아(가로로 좁은 어두운 것 — 가로 테두리·그늘은 안 잡힘), 판 안(rects 를 모두 감싼 네모)의 가까운 바탕색으로 메움 — 처음엔 가로로 길게(위쪽 그늘 살림), 모자라면 넓게. wide: 옆으로 긴 낮은 판(위쪽 그늘이 첫 줄에 걸린 곳)에서 가로로만 넓힘. vert: 줄표(—)처럼 가로로 긴 획도 찾음"""
    kk = W / 800; H = out.shape[0]; w = out
    if angle:
        c_ = ((rect[0] + rect[2]) / 2 * kk, (rect[1] + rect[3]) / 2 * kk); M_ = cv2.getRotationMatrix2D(c_, -angle, 1.0)
        w = cv2.warpAffine(out, M_, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    mk = np.zeros((H, W), np.uint8); kc = int(13 * kk) | 1
    for r in rects:
        x0, y0, x1, y1 = [int(round(v * kk)) for v in r]; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        g = cv2.GaussianBlur(cv2.cvtColor(w[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY), (3, 3), 0)
        d = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((1, kc), np.uint8), borderType=cv2.BORDER_REPLICATE).astype(np.int16) - g
        if vert: d = np.maximum(d, cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((int(7 * kk) | 1, 1), np.uint8), borderType=cv2.BORDER_REPLICATE).astype(np.int16) - g)
        m = (d > thr).astype(np.uint8)  # 진한 획에 이어진 것만 (바탕 결은 남김)
        n, l = cv2.connectedComponents(m, connectivity=8); ok = np.zeros(n, bool); ok[np.unique(l[d > 45])] = True; ok[0] = False
        mk[y0:y1, x0:x1] |= cv2.dilate(ok[l].astype(np.uint8), np.ones((int(2.4 * kk) | 1, int(3.6 * kk) | 1), np.uint8))
    ys, xs = np.where(mk > 0)
    if len(xs) == 0: return out
    pd = int(40 * kk); a0, b0, a1, b1 = max(0, xs.min() - pd), max(0, ys.min() - pd), min(W, xs.max() + pd), min(H, ys.max() + pd)
    c = w[b0:b1, a0:a1].astype(np.float32); m = mk[b0:b1, a0:a1] > 0; g = (~m).astype(np.float32); bx = [int(round(v * kk)) for v in (min(r[0] for r in rects) - 3, min(r[1] for r in rects) - 3, max(r[2] for r in rects) + 3, max(r[3] for r in rects) + 3)]; ins = np.zeros_like(g); ins[max(0, bx[1] - b0):max(0, bx[3] - b0), max(0, bx[0] - a0):max(0, bx[2] - a0)] = 1; g *= ins; f = np.zeros_like(c); need = np.ones(m.shape, np.float32)
    for sx, sy in (((3, 1.0), (7, 1.6), (16, 2.5), (40, 5)) if wide else ((3, 1.2), (5, 3), (10, 7), (28, 18))):  # 가까운 바탕부터, 모자라면 더 넓게
        wt = cv2.GaussianBlur(g, (0, 0), sigmaX=sx * kk, sigmaY=sy * kk); v = cv2.GaussianBlur(c * g[..., None], (0, 0), sigmaX=sx * kk, sigmaY=sy * kk) / (wt[..., None] + 1e-6)
        al = need * np.clip(wt / 0.25, 0, 1) if sx < (40 if wide else 28) else need; f += v * al[..., None]; need = need - al
    rng = np.random.default_rng(1); nz = cv2.GaussianBlur(rng.normal(0, 1, m.shape).astype(np.float32), (0, 0), 0.5 * kk); f += (nz / (nz.std() + 1e-6) * 2.2)[..., None]  # 돌결처럼 아주 옅은 결
    a = cv2.GaussianBlur(m.astype(np.float32), (5, 5), 0)[..., None]; w2 = w.copy(); w2[b0:b1, a0:a1] = np.clip(c * (1 - a) + f * a, 0, 255).astype(np.uint8)
    if not angle: return w2
    Mi = cv2.getRotationMatrix2D(c_, angle, 1.0); bk = cv2.warpAffine(w2, Mi, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    am = cv2.GaussianBlur(cv2.warpAffine(cv2.dilate(mk, np.ones((3, 3), np.uint8)).astype(np.float32), Mi, (W, H)), (5, 5), 0)[..., None]
    return np.clip(out * (1 - am) + bk * am, 0, 255).astype(np.uint8)


def wipe(out, rects, W, dark=False, thr=22, grow=2.0, core=45, cut=False):
    """rects(800px 기준, 영어를 넉넉히 감싼 네모들) 안의 글자 획을 한꺼번에 지움 (2026-12-23, 마하시 16편부터).
    네모 밖으로 이어진 덩이(테두리·모서리 무늬·그림)는 지우지도, 메우는 색으로 쓰지도 않음 — 테두리 색이 번진 얼룩이 안 생김. 메움은 가까운 바탕색.
    cut: 네모 안의 획은 밖(테두리)에 붙어 있어도 네모에서 잘라 지움 — 네모를 테두리 안쪽에 바짝 잡을 때."""
    H = out.shape[0]; kk = W / 800; g0 = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY)
    if dark: g0 = 255 - g0
    kc = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(17 * kk) | 1,) * 2); IN = np.zeros((H, W), np.uint8); ins = np.zeros((H, W), bool); q = int(3 * kk)
    d = cv2.morphologyEx(g0, cv2.MORPH_CLOSE, kc, borderType=cv2.BORDER_REPLICATE).astype(np.int16) - g0  # 둘레보다 얼마나 어두운가
    for r in rects:
        x0, y0, x1, y1 = [int(round(v * kk)) for v in r[:4]]; ins[y0:y1, x0:x1] = True; IN[max(0, y0 - q):y1 + q, max(0, x0 - q):x1 + q] = 1
        a0, b0, a1, b1 = max(0, x0 - 4 * q), max(0, y0 - 4 * q), x1 + 4 * q, y1 + 4 * q
        d[b0:b1, a0:a1] = np.maximum(d[b0:b1, a0:a1], np.percentile(g0[y0:y1, x0:x1], 60).astype(np.int16) - 15 - g0[b0:b1, a0:a1])  # 획이 굵거나 빽빽한 곳
    cm_ = (d > core).astype(np.uint8); n, l = cv2.connectedComponents(cm_ & ins.astype(np.uint8) if cut else cm_, connectivity=8)  # 진한 획만으로 덩이를 나눔 — 흐린 가장자리로 이웃 글자·테두리가 붙지 않게
    al_ = np.bincount(l.ravel(), minlength=n); ok = np.bincount(l[ins], minlength=n) >= 0.7 * al_; ok[0] = False
    M = ok[l].astype(np.uint8); BAD = ((cm_ > 0) & (M == 0)).astype(np.uint8)
    e_ = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, int(round(1.5 * kk))) + 1,) * 2); M |= (cv2.dilate(M, e_) & (d > thr).astype(np.uint8) & (cv2.dilate(BAD, np.ones((3, 3), np.uint8)) == 0).astype(np.uint8))
    if not M.any(): return out
    BAD &= 1 - M; e = lambda v: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, int(round(v * kk))) + 1,) * 2)
    mk = cv2.dilate(M, e(grow)) & (1 - BAD); src = ((IN > 0) & (cv2.dilate(M, e(grow)) == 0) & (cv2.dilate(BAD, e(2.5)) == 0)).astype(np.float32)
    ys, xs = np.where(mk > 0); pd = int(40 * kk); a0, b0, a1, b1 = max(0, xs.min() - pd), max(0, ys.min() - pd), min(W, xs.max() + pd), min(H, ys.max() + pd)
    c = out[b0:b1, a0:a1].astype(np.float32); s_ = src[b0:b1, a0:a1]; f = np.zeros_like(c); need = np.ones(s_.shape, np.float32)
    for sg in (2.5, 5, 10, 22, 60, 160):  # 가까운 바탕부터, 모자라면 더 넓게 (글이 빽빽한 판은 가까이에 깨끗한 바탕이 없음). 넓은 것은 줄여서 셈
        z = max(1, int(sg * kk / 6)); h_, w_ = s_.shape; sz = (max(1, w_ // z), max(1, h_ // z)); sd = (sg * kk * sz[0] / w_, sg * kk * sz[1] / h_)
        wt = cv2.GaussianBlur(cv2.resize(s_, sz, interpolation=cv2.INTER_AREA), (0, 0), sigmaX=sd[0], sigmaY=sd[1]); v = cv2.GaussianBlur(cv2.resize(c * s_[..., None], sz, interpolation=cv2.INTER_AREA), (0, 0), sigmaX=sd[0], sigmaY=sd[1]) / (wt[..., None] + 1e-6)
        if z > 1: wt = cv2.resize(wt, (w_, h_), interpolation=cv2.INTER_LINEAR); v = cv2.resize(v, (w_, h_), interpolation=cv2.INTER_LINEAR)
        al = need * np.clip(wt / 0.3, 0, 1) if sg < 160 else need; al = np.where(wt > 1e-3, al, 0); f += v * al[..., None]; need = need - al
    f += c * need[..., None]; rng = np.random.default_rng(1); nz = cv2.GaussianBlur(rng.normal(0, 1, s_.shape).astype(np.float32), (0, 0), 0.6 * kk); f += (nz / (nz.std() + 1e-6) * 1.8)[..., None]
    a = np.minimum(cv2.GaussianBlur(mk[b0:b1, a0:a1].astype(np.float32), (3, 3), 0), 1); a = np.where(BAD[b0:b1, a0:a1] > 0, 0, a)[..., None]
    res = out.copy(); res[b0:b1, a0:a1] = np.clip(c * (1 - a) + f * a, 0, 255).astype(np.uint8); return res


def render(src_path, boxes):
    img = cv2.imread(src_path)
    H, W = img.shape[:2]
    out = img.copy()
    layout = []
    QA = []  # 자동 검수용: 상자마다 (원래 글 자리, 상자 자리, 직접 정한 네모인지, 글자 크기)
    for b in boxes:
        if not b.get("ko") and not b.get("parts"):
            continue
        if b.get("patch") and b.get("rect"):  # 미리 깨끗이 지워 둔 그림 조각(저장소 자리, 예: fix/책/patch/…png)을 patch_rect 에 덧대고 글을 rect 에 씀 — 그림(꽃 등) 위에 밝은·어두운 글자가 섞여 자동으로 못 지울 때 (2026-12-23, 법구경 4.1 6쪽)
            kk = W / 800; px0, py0, px1, py1 = [round(v * kk) for v in b.get("patch_rect", b["rect"])]
            pt_ = cv2.imread(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), b["patch"]))
            assert pt_ is not None, f"덧댈 그림 없음: {b['patch']}"
            pt_ = cv2.resize(pt_, (px1 - px0, py1 - py0), interpolation=cv2.INTER_AREA if pt_.shape[1] > px1 - px0 else cv2.INTER_CUBIC)
            f_ = max(3, int(5 * kk)); m_ = np.zeros((py1 - py0, px1 - px0), np.float32); m_[f_:-f_, f_:-f_] = 1  # 가장자리는 부드럽게 섞음
            if b.get("patch_edge"):  # 조각이 그림 끝(오른쪽·아래)에 닿으면 그쪽은 섞지 않고 끝까지 덮음 (2026-12-28, 반떼 지 27편 9쪽)
                if px1 >= W: m_[f_:-f_, -f_:] = 1
                if py1 >= H: m_[-f_:] = m_[-f_ - 1]
            m_ = cv2.GaussianBlur(m_, (f_ | 1, f_ | 1), 0, borderType=cv2.BORDER_REPLICATE if b.get("patch_edge") else cv2.BORDER_DEFAULT)[..., None]
            out[py0:py1, px0:px1] = np.clip(out[py0:py1, px0:px1] * (1 - m_) + pt_ * m_, 0, 255).astype(np.uint8)
            layout.append((tuple(round(v * kk) for v in b["rect"]), b["ko"], b.get("align", "center"), b.get("em", TARGET) * kk, b.get("dark", False), None, b.get("fs")))
            continue
        if b.get("inp") and b.get("rect"):  # 그림(나뭇잎·가사) 위에 바로 얹힌 굵고 진한 글자: 네모들 안의 진한 획만 찾아 둘레 그림으로 메움(cv2.inpaint). inp: 네모들(800px), ithr: 이보다 어두우면 글자, igrow: 획 둘레 넓히기 (2026-12-24, 아잔 리 20편 1쪽)
            kk = W / 800; z_ = min(1.0, 2 / kk); e_ = lambda v: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, round(v * kk * z_)) + 1,) * 2); pd = int(14 * kk)
            for r in b["inp"]:
                x0, y0, x1, y1 = [round(v * kk) for v in r]; a0, b0, a1, b1 = max(0, x0 - pd), max(0, y0 - pd), min(W, x1 + pd), min(H, y1 + pd); c_ = out[b0:b1, a0:a1]
                s_ = cv2.resize(c_, None, fx=z_, fy=z_, interpolation=cv2.INTER_AREA); g_ = cv2.cvtColor(s_, cv2.COLOR_BGR2GRAY); m_ = np.zeros_like(g_); q = [round(v * z_) for v in (x0 - a0, y0 - b0, x1 - a0, y1 - b0)]
                m_[q[1]:q[3], q[0]:q[2]] = (g_ < b.get("ithr", 90))[q[1]:q[3], q[0]:q[2]]; core_ = cv2.erode(m_, e_(0.9)) if b.get('icore', 1) else m_; n_, l_ = cv2.connectedComponents(m_, connectivity=8); ok_ = np.bincount(l_[core_ > 0], minlength=n_) > 0; ok_[0] = False
                m_ = cv2.dilate(ok_[l_].astype(np.uint8), e_(b.get("igrow", 2.5))); f_ = cv2.inpaint(s_, m_, 3 * kk * z_, cv2.INPAINT_TELEA); m_ = cv2.GaussianBlur(m_.astype(np.float32), (3, 3), 0)
                f_, m_ = [cv2.resize(v, (a1 - a0, b1 - b0), interpolation=cv2.INTER_LINEAR) for v in (f_, m_)]; m_ = m_[..., None]; out[b0:b1, a0:a1] = np.clip(c_ * (1 - m_) + f_ * m_, 0, 255).astype(np.uint8)
            continue
        if b.get("stretch") and b.get("rect"):  # 작은 글 카드를 그림 원본 크기에서 바로 키움 — stretch: [원래 카드 네모, 새 네모](800px 기준), poly: 카드 모양(원래 자리 좌표, 800px) 안만 옮김, f: 가장자리 흐림. 영어를 wipe 로 지운 뒤에 두고, 새 카드가 옛 카드를 다 덮게 (2026-12-24, 아잔 리 11편부터)
            kk = W / 800; (ox0, oy0, ox1, oy1), (nx0, ny0, nx1, ny1) = [[round(v * kk) for v in q] for q in b["stretch"]]
            c_ = cv2.resize(out[oy0:oy1, ox0:ox1], (nx1 - nx0, ny1 - ny0), interpolation=cv2.INTER_CUBIC); m_ = np.zeros(c_.shape[:2], np.uint8)
            sx_, sy_ = (nx1 - nx0) / (ox1 - ox0), (ny1 - ny0) / (oy1 - oy0); q_ = max(1, int(b.get("f", 1.0) * kk))
            if b.get("poly"): cv2.fillPoly(m_, [np.array([[(x * kk - ox0) * sx_, (y * kk - oy0) * sy_] for x, y in b["poly"]], np.float32).round().astype(np.int32)], 255, cv2.LINE_AA)
            else: m_[q_:-q_, q_:-q_] = 255
            m_ = (cv2.GaussianBlur(m_, (2 * q_ + 1,) * 2, 0).astype(np.float32) / 255)[..., None]
            u0, v0, u1, v1 = max(0, nx0), max(0, ny0), min(W, nx1), min(H, ny1); c_, m_ = [q[v0 - ny0:v1 - ny0, u0 - nx0:u1 - nx0] for q in (c_, m_)]  # 그림 밖으로 나간 곳은 자름
            out[v0:v1, u0:u1] = np.clip(out[v0:v1, u0:u1] * (1 - m_) + c_ * m_, 0, 255).astype(np.uint8)
            continue
        if "wipe" in b and b.get("rect"):  # wipe: 영어를 감싼 네모들(800px 기준)을 한꺼번에 지움. [] = 지우지 않고 글만 rect 에 씀 (2026-12-23, 마하시 16편부터)
            if b["wipe"]: out = wipe(out, b["wipe"], W, b.get("dark", False), b.get("wthr", 22), b.get("wgrow", 2.0), b.get("wcore", 45), b.get("wcut", False))
            if b.get("wkeep"):  # wkeep: 지우개가 그림까지 건드린 자리를 원본대로 되살림 — 영어가 없는 네모들(800px 기준). 그 쪽의 마지막 wipe 상자에 둘 것 (2026-12-26, 네 권 검수)
                kk = W / 800; m_ = np.zeros((H, W), np.float32); q_ = max(1, int(round(0.8 * kk)))
                for r in b["wkeep"]: m_[max(0, round(r[1] * kk)):round(r[3] * kk), max(0, round(r[0] * kk)):round(r[2] * kk)] = 1
                m_ = cv2.GaussianBlur(m_, (2 * q_ + 1,) * 2, 0)[..., None]; out = np.clip(out * (1 - m_) + img * m_, 0, 255).astype(np.uint8)
            if b["ko"].strip(): layout.append((tuple(round(v * W / 800) for v in b["rect"]), b["ko"], b.get("align", "center"), (b.get("em") or TARGET) * W / 800, b.get("dark", False), None, b.get("fs"), b.get("angle"), b.get("big")))
            continue
        if b.get("rowfill") and b.get("rect"):  # 밝은 판의 어두운 영어를 같은 가로줄의 바탕색으로 메움 — 판 위쪽 그늘처럼 세로로 변하는 바탕이 번지지 않음. rowfill: 글 자리 네모들(800px 기준), angle 이 있으면 rect 가운데를 축으로 기울인 좌표 (2026-12-23, 깨달음 이후)
            out = row_fill(out, b["rowfill"], b["rect"], b.get("angle"), W, b.get("rthr", 12), b.get("rvert", False), b.get("rwide", False))
            layout.append((tuple(round(v * W / 800) for v in b["rect"]), b["ko"], b.get("align", "center"), (b.get("em") or TARGET) * W / 800, b.get("dark", False), None, b.get("fs"), b.get("angle"), b.get("big")))
            continue
        if b.get("rect"):  # 직접 정한 네모(ellipse 면 타원) — 800px 기준. 상자가 그림으로 새는 곳에 씀
            kk = W / 800
            x0_, y0_, x1_, y1_ = [round(v * kk) for v in b["rect"]]
            full = np.zeros((H, W), np.uint8)
            if b.get("ellipse"):
                cv2.ellipse(full, ((x0_ + x1_) // 2, (y0_ + y1_) // 2), ((x1_ - x0_) // 2, (y1_ - y0_) // 2), 0, 0, 360, 255, -1)
            else:
                full[y0_:y1_, x0_:x1_] = 255
            if b.get("erase"):  # 지우는 자리를 글 자리(rect)와 따로: 영어 줄마다 바짝 잡은 네모들 [[x0,y0,x1,y1],…] (800px 기준) — 테두리·그림은 안 건드리고, 글은 whole 로 rect 에 (2026-12-23, 위대한 해탈)
                full[:] = 0
                for er_ in b["erase"]:
                    ex0, ey0, ex1, ey1 = [round(v * kk) for v in er_[:4]]; full[max(0, ey0):ey1, max(0, ex0):ex1] = 255
            inner = full.copy()
            for kp_ in b.get("keep", []):  # 네모 안에서 지우지 않고 남길 자리(잎·얼굴 등, 800px 기준 네모 목록) (2026-12-23, 법구경 4.4)
                inner[round(kp_[1] * kk):round(kp_[3] * kk), round(kp_[0] * kk):round(kp_[2] * kk)] = 0
        else:
            full, inner = region_masks(img, b["seed"])
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        bg = np.median(g[inner > 0])
        dark = b.get("dark", bg < 110)  # 어두운 말풍선: 밝은 글자
        if "dark" not in b and isinstance(b.get("cover"), (list, tuple)):  # 칠할 색이 정해져 있으면 그 색과의 명암비로 글자색을 고름 (2026-11-22, 밝은 바탕에 흰 글자가 나오던 일)
            c_ = np.asarray(b["cover"], float) / 255; c_ = np.where(c_ <= 0.03928, c_ / 12.92, ((c_ + 0.055) / 1.055) ** 2.4)
            L_ = 0.2126 * c_[0] + 0.7152 * c_[1] + 0.0722 * c_[2]
            dark = (1.05 / (L_ + 0.05)) > ((L_ + 0.05) / 0.05)
        if dark:
            text_px = ((g > bg + 45) & (inner > 0)).astype(np.uint8) * 255
        else:  # 상자 안쪽에서 바탕보다 뚜렷이 어두운 픽셀 = 글자
            text_px = ((g < bg - b.get("thr", 35)) & (inner > 0)).astype(np.uint8) * 255
        if b.get("lift") and dark:  # 어두운 바탕에 흐릿하게 비친 밝은 글자(배경 무늬 글) — 둘레보다 lift 만큼 밝은 곳 (2026-12-20, 사사나왕사 06c 15쪽)
            k2_ = b.get("lk") and max(9, round(b["lk"] * W / 800) | 1) or max(31, (W // 13) | 1)  # lk: 비교할 둘레 크기(800px 기준) — 작게 하면 넓고 밝은 빛줄기는 글자로 안 봄
            lb2_ = cv2.blur(g, (k2_, k2_)).astype(np.int16)
            text_px |= ((g.astype(np.int16) > lb2_ + b["lift"]) & (inner > 0)).astype(np.uint8) * 255
        if b.get("halo") and dark:  # 밝은 글자 둘레의 어두운 그림자도 함께 지움 — 둘레보다 halo 만큼 어두운 곳 (2026-12-13, 아시아의 빛 6편 13쪽)
            lb_ = cv2.blur(g, (max(31, (W // 13) | 1),) * 2).astype(np.int16)
            text_px |= ((g.astype(np.int16) < lb_ - b["halo"]) & (inner > 0)).astype(np.uint8) * 255
        if b.get("erase"):  # 글자 획만: 둘레 바탕(가운데값)과 thr 넘게 다른 가는 획. 상자 밖으로 이어지는 덩어리(테두리·그림)와 긴 선은 지우지 않음. 다섯째 값: 1=네모 안의 다른 획 모두, 2=네모 전체
            text_px[:] = 0; kk_ = W / 800
            for er_ in b["erase"]:
                ex0, ey0, ex1, ey1 = [int(round(v * kk_)) for v in er_[:4]]; md_ = er_[4] if len(er_) > 4 else 0; lh_ = max(8, ey1 - ey0); p_ = lh_
                a0, b0, a1, b1 = max(0, ex0 - p_), max(0, ey0 - p_), min(W, ex1 + p_), min(H, ey1 + p_)
                c_ = g[b0:b1, a0:a1]; q_ = 4; sm_ = cv2.resize(c_, (max(1, c_.shape[1] // q_), max(1, c_.shape[0] // q_)), interpolation=cv2.INTER_AREA)
                bk_ = cv2.resize(cv2.medianBlur(sm_, max(5, int(lh_ * 1.0 / q_) | 1)), (c_.shape[1], c_.shape[0])).astype(np.int16)
                df_ = c_.astype(np.int16) - bk_; t_ = b.get("ethr", 26)
                m_ = (np.abs(df_) > t_).astype(np.uint8)
                n_, l_, s_, _ = cv2.connectedComponentsWithStats(m_, 8)
                in_ = np.zeros(m_.shape, bool); in_[ey0 - b0:ey1 - b0, ex0 - a0:ex1 - a0] = True
                ins_ = np.bincount(l_[in_], minlength=n_); ok_ = np.zeros(n_, bool)
                for z_ in range(1, n_):
                    if ins_[z_] and (md_ == 1 or (ins_[z_] >= 0.6 * s_[z_, 4] and (s_[z_, 2] <= 2.2 * lh_ or (ins_[z_] >= 0.97 * s_[z_, 4] and s_[z_, 3] > 0.3 * lh_)))): ok_[z_] = True
                text_px[b0:b1, a0:a1][(ok_[l_] & in_) if md_ != 2 else in_] = 255
        if b.get("nobig"):  # 글자보다 훨씬 큰 덩어리(상자에 걸친 그림: 사람·창틀·구름)는 지우지 않음 (2026-12-13, 아시아의 빛)
            n0_, l0_, s0_, _ = cv2.connectedComponentsWithStats(text_px, 8)
            h0_ = [s0_[q, 3] for q in range(1, n0_) if s0_[q, 4] > 6]
            if h0_:
                md_ = float(np.median(h0_)); ka_ = (W / 800) ** 2; f_ = b["nobig"] if not isinstance(b["nobig"], bool) else 2.5
                bigq = [q for q in range(1, n0_) if s0_[q, 4] > 400 * ka_ and (s0_[q, 3] > f_ * md_ or (s0_[q, 2] > 6 * md_ and s0_[q, 3] < 0.5 * md_))]  # 키 큰 그림 조각, 또는 가늘고 긴 선 (붙은 영어 낱말은 키가 글자만 해서 지움)
                if bigq:  # 큰 덩어리라도 영어 글자 곁(글자 높이만큼)은 지움 — 붙어 있는 낱말·글자에 닿은 그림 끝
                    bm_ = np.isin(l0_, bigq); sm_ = ((text_px > 0) & ~bm_).astype(np.uint8)
                    kd_ = max(3, int(md_ * 1.2)) | 1
                    near_ = cv2.dilate(sm_, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kd_, kd_))) > 0
                    text_px[bm_ & ~near_] = 0
        # 글자 자리 재기는 테두리에서 더 떨어진 안쪽에서만 (울퉁불퉁한 테두리를 글자로 잘못 재지 않게)
        deep = cv2.erode(inner, np.ones((max(5, W // 160),) * 2, np.uint8))
        ys, xs = np.where((text_px > 0) & (deep > 0))
        if len(xs) == 0:
            ys, xs = np.where(text_px > 0)
        if len(xs) == 0:
            continue
        tb = (xs.min(), ys.min(), xs.max(), ys.max())
        k = max(3, W // 400)
        mk = cv2.dilate(text_px, np.ones((k, k), np.uint8), iterations=b.get("grow", 2))
        yy, xx = np.where(mk > 0)
        if len(xx):  # 상자 둘레만 잘라서 메움 (그림 전체를 메우면 느림)
            m_ = 24
            a0, b0, a1, b1 = max(0, xx.min() - m_), max(0, yy.min() - m_), min(W, xx.max() + m_ + 1), min(H, yy.max() + m_ + 1)
            if b.get("cover"):  # 네모 전체를 밝은 바탕색 카드로 덮음 (기울어진 딱지·지우기 어려운 글)
                px = img[inner > 0].reshape(-1, 3)
                col = np.percentile(px, 92, axis=0) if b["cover"] is True else np.array(b["cover"][::-1])
                if b.get("outline") and b.get("ellipse") and b.get("rect"):  # 넓힌 말풍선: 원래 말풍선(꼬리 포함)과 합친 모양으로 칠하고 둘레에 테두리 (옛 말풍선이 삐져나와 두 겹으로 보이지 않게)
                    kk_ = W / 800; U = (inner > 0).astype(np.uint8)
                    if b.get("seed"):
                        try:
                            of, _ = region_masks(img, b["seed"])
                            if (of > 0).sum() < 0.25 * H * W:
                                U = ((U > 0) | (cv2.dilate((of > 0).astype(np.uint8), np.ones((max(5, W // 150),) * 2, np.uint8)) > 0)).astype(np.uint8)
                        except Exception:
                            pass
                    # 둘레 매끈하게 (2026-11-29 운영자: 테두리가 울퉁불퉁) — 흐리게 한 뒤 반으로 잘라 부드러운 곡선
                    kb_ = max(9, (W // 60) | 1)
                    U = (cv2.GaussianBlur(U.astype(np.float32), (kb_, kb_), 0) > 0.5).astype(np.uint8)
                    U = cv2.morphologyEx(U, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(5, W // 200),) * 2))
                    out[U > 0] = col
                    b["_umask"] = U
                    cs, _ = cv2.findContours(U, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
                    cs = [cv2.approxPolyDP(c_, max(1.0, W / 1600), True) for c_ in cs]
                    cv2.drawContours(out, cs, -1, (30, 30, 30), max(2, int(2.4 * kk_)), cv2.LINE_AA)
                else:
                    out[inner > 0] = col
                    if b.get("outline") and b.get("rect"):  # 네모 상자를 크게 다시 그림 (2026-11-29 운영자: 작은 상자는 말상자를 다시 그려 글씨 키우기)
                        kk_ = W / 800; x0_, y0_, x1_, y1_ = [int(round(v * kk_)) for v in b["rect"]]
                        cv2.rectangle(out, (x0_, y0_), (x1_, y1_), (45, 45, 45), max(2, int(2 * kk_)), cv2.LINE_AA)
            elif b.get("fill"):  # 단색 이름표: 바탕색으로 칠함 (메우기가 번지는 작은 흰 딱지)
                col = np.median(img[(inner > 0) & (text_px == 0)], axis=0)
                out[(cv2.dilate(mk, np.ones((3, 3), np.uint8)) > 0) & (inner > 0)] = col
            elif b.get("smooth"):  # 둘레 색을 넓게 흐려서 메움(줄무늬 없이 부드럽게) — smooth: 흐림 폭(800px 기준) (2026-12-14, 아시아의 빛 6편 13쪽 제목 그림자)
                ks_ = max(5, int(b["smooth"] * W / 800) | 1)
                m2_ = max(ks_, 24); a0, b0, a1, b1 = max(0, xx.min() - m2_), max(0, yy.min() - m2_), min(W, xx.max() + m2_ + 1), min(H, yy.max() + m2_ + 1)
                sub_ = out[b0:b1, a0:a1].astype(np.float32); v_ = (mk[b0:b1, a0:a1] == 0).astype(np.float32)
                num_ = cv2.GaussianBlur(sub_ * v_[..., None], (ks_, ks_), 0); den_ = cv2.GaussianBlur(v_, (ks_, ks_), 0)[..., None]
                fl_ = num_ / np.maximum(den_, 1e-3)
                k3_ = ks_ * 3 | 1; num3_ = cv2.GaussianBlur(sub_ * v_[..., None], (k3_, k3_), 0); den3_ = cv2.GaussianBlur(v_, (k3_, k3_), 0)[..., None]
                fl_ = np.where(den_ > 0.05, fl_, num3_ / np.maximum(den3_, 1e-3))  # 둘레가 멀어 비는 곳은 더 넓게
                kf_ = max(5, int(12 * W / 800) | 1)
                mm_ = np.maximum(1 - v_, cv2.GaussianBlur(cv2.dilate(1 - v_, np.ones((kf_ // 2 | 1,) * 2, np.uint8)), (kf_, kf_), 0))[..., None]  # 가장자리 넓게 섞어 네모 자국 없앰
                out[b0:b1, a0:a1] = np.clip(sub_ * (1 - mm_) + fl_ * mm_, 0, 255).astype(np.uint8)
            else:
                out[b0:b1, a0:a1] = cv2.inpaint(out[b0:b1, a0:a1], mk[b0:b1, a0:a1], max(3, W // 300), cv2.INPAINT_TELEA)
                # 말풍선·상자 테두리 지키기 (2026-11-15): 테두리 선과 바깥은 원래 그림 그대로 되돌림
                sd_ = b.get("seed")
                if sd_ and not isinstance(sd_[0], (list, tuple)):
                    try:
                        fs_, _ = region_masks(img, sd_)
                        if 0 < (fs_ > 0).sum() < 0.25 * H * W:
                            keep = cv2.erode(fs_, np.ones((max(3, W // 400),) * 2, np.uint8)) == 0
                            kb = np.zeros((H, W), bool); kb[b0:b1, a0:a1] = True
                            # 바깥의 작은 어두운 조각(영어 글자)은 되살리지 않음 — 길게 이어진 테두리 선만
                            gg = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                            dk = ((gg < np.median(gg[fs_ > 0]) - 60) & keep & kb).astype(np.uint8)
                            n_, lb_, st_, _ = cv2.connectedComponentsWithStats(dk, 8)
                            ys_, xs_ = np.where(fs_ > 0); rs_ = max(xs_.max() - xs_.min(), ys_.max() - ys_.min())
                            small = np.isin(lb_, [q for q in range(1, n_) if max(st_[q, 2], st_[q, 3]) < 0.25 * rs_])
                            m_ok = keep & kb & ~small
                            out[m_ok] = img[m_ok]
                    except Exception:
                        pass
        if b.get("blurbox") and b.get("rect"):  # 지운 뒤 상자 안을 크게 흐려 남은 그림자 얼룩을 고른 띠로 (가장자리는 부드럽게 섞음) (2026-12-14, 아시아의 빛 6편 13쪽)
            kk_ = W / 800; x0_, y0_, x1_, y1_ = [int(round(v * kk_)) for v in b["rect"]]
            kb_ = max(5, int(b["blurbox"] * kk_) | 1); pd_ = kb_
            a0, b0, a1, b1 = max(0, x0_ - pd_), max(0, y0_ - pd_), min(W, x1_ + pd_), min(H, y1_ + pd_)
            sub_ = out[b0:b1, a0:a1].astype(np.float32); bl_ = cv2.GaussianBlur(sub_, (kb_, kb_), 0)
            m_ = np.zeros(sub_.shape[:2], np.float32); m_[y0_ - b0:y1_ - b0, x0_ - a0:x1_ - a0] = 1
            kf_ = max(5, int(14 * kk_) | 1); m_ = cv2.GaussianBlur(cv2.erode(m_, np.ones((kf_ // 2 | 1,) * 2, np.uint8)), (kf_, kf_), 0)[..., None]
            out[b0:b1, a0:a1] = np.clip(sub_ * (1 - m_) + bl_ * m_, 0, 255).astype(np.uint8)
        if b.get("keepline") and b.get("rect"):  # 덮은 뒤 원본 상자 테두리의 곧은 선(가는 겹선·이름표 테두리)을 되살림 (2026-12-06 운영자: 테두리 지워짐)
            out[:] = keep_lines(img, out, b["rect"], W, 18 if b["keepline"] is True else b["keepline"])
        full = inner
        # 원래 글자 크기 재기: 글자 조각들의 높이 중앙값 (대문자 높이 ≈ 글자 크기의 0.7)
        n_, lab, st, _ = cv2.connectedComponentsWithStats(text_px)
        hs = [st[i, 3] for i in range(1, n_) if st[i, 4] > 6 and st[i, 3] < (tb[3] - tb[1] + 1)]
        if hs:
            big_ = max(hs); hs = [h_ for h_ in hs if h_ >= 0.5 * big_]  # 점·쉼표 같은 작은 조각은 빼고
        em = (np.median(hs) / 0.68) if hs else None
        if b.get("em"):  # 글자 크기 직접 지정 (800px 기준)
            em = b["em"] * W / 800
        if b.get("parts"):  # 이어 붙은 말풍선 여럿: 지우기는 한 번에, 글은 칸마다 (rect 는 800px 기준)
            kk = W / 800
            for pt in b["parts"]:
                r = [round(v * kk) for v in pt["rect"]]
                layout.append((tuple(r), pt["ko"], pt.get("align", "center"), em, dark))
            continue
        ys2, xs2 = np.where(full > 0)
        QA.append(dict(tb=tuple(int(v) for v in tb), region=(int(xs2.min()), int(ys2.min()), int(xs2.max()), int(ys2.max())),
                       area=int((full > 0).sum()), rect=bool(b.get("rect")), ko=b["ko"], em=em, seed=b.get("seed"), li=len(layout), mask=(full > 0) if not b.get("cover") and not b.get("rect") else None))
        if b.get("cover"):  # 덮은 카드: 글 자리는 네모 전체
            ys3, xs3 = np.where(inner > 0); tb = (int(xs3.min()), int(ys3.min()), int(xs3.max()), int(ys3.max()))
            if b.get("ellipse"):  # 타원 말풍선: 글은 타원 안쪽 네모에만 (가장자리에 닿지 않게)
                cx_, cy_, hw_, hh_ = (tb[0] + tb[2]) / 2, (tb[1] + tb[3]) / 2, (tb[2] - tb[0]) / 2 * 0.80, (tb[3] - tb[1]) / 2 * 0.74
                tb = (int(cx_ - hw_), int(cy_ - hh_), int(cx_ + hw_), int(cy_ + hh_))
        if b.get("rect") and b.get("whole"):  # 글을 정한 네모 전체에 (글자를 키우려고 넓힌 자리, 2026-11-15)
            kk = W / 800; tb = tuple(round(v * kk) for v in b["rect"])
            um = b.pop("_umask", None); seedin = False
            sd_ = b.get("seed")
            if um is None and not b.get("cover") and sd_ and not isinstance(sd_[0], (list, tuple)):
                try:  # 덮지 않은 말풍선·상자: 글은 원래 말풍선 안쪽에만 (테두리·바깥으로 나가지 않게)
                    fs_, in_ = region_masks(img, sd_)
                    if 0 < (fs_ > 0).sum() < 0.25 * H * W:
                        um = np.zeros((H, W), np.uint8)  # 구멍(지운 글자 자리·무늬)은 메운 바깥 모양
                        cs_, _ = cv2.findContours((fs_ > 0).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                        if cs_: cv2.drawContours(um, [cv2.convexHull(np.vstack(cs_))], -1, 1, -1)  # 말풍선은 대개 볼록: 무늬로 갈린 곳도 메움
                        seedin = True
                except Exception:
                    pass
            if b.get("ellipse") or seedin:  # 말풍선 모양 안의 가장 큰 네모에 (가운데 맞춤)
                if um is None:
                    um = np.zeros((H, W), np.uint8); cv2.ellipse(um, ((tb[0] + tb[2]) // 2, (tb[1] + tb[3]) // 2), ((tb[2] - tb[0]) // 2, (tb[3] - tb[1]) // 2), 0, 0, 360, 1, -1)
                sc_ = 2 if W < 1600 else 1; d_ = ImageDraw.Draw(Image.new("RGB", (8, 8)))
                cap_ = int(W * sc_ / 24); cap_ = min(cap_, max(10, int(max(b.get("em") or 0, TARGET) * W / 800 * sc_ * 1.05)))
                best = None
                for asp in (0.9, 1.2, 1.5, 1.9, 2.4, 3.0, 4.0):  # 여러 모양 중 글자가 가장 크게 들어가는 네모
                    r_ = inscribed(um > 0, asp, W)
                    if not r_: continue
                    f_, l_, h_ = fit(d_, b["ko"], (r_[2] - r_[0]) * sc_, (r_[3] - r_[1]) * sc_, cap_)
                    ex_ = (len(l_) - (b["ko"].count("\n") + 1)) if "\n" in b["ko"] else 0  # 정해 둔 줄 나눔이 깨지면 덜 좋게
                    key = (f_.size - 3 * sc_ * ex_, -abs(asp - 1.6))
                    if best is None or key > best[0]: best = (key, r_)
                # 비교: 말풍선(rect) 타원 안쪽 네모 — 글자가 확연히 더 커지면 그쪽을 씀
                cx_, cy_, hw_, hh_ = (tb[0] + tb[2]) / 2, (tb[1] + tb[3]) / 2, (tb[2] - tb[0]) / 2 * 0.80, (tb[3] - tb[1]) / 2 * 0.74
                r0 = (int(cx_ - hw_), int(cy_ - hh_), int(cx_ + hw_), int(cy_ + hh_))
                f0, l0, _ = fit(d_, b["ko"], (r0[2] - r0[0]) * sc_, (r0[3] - r0[1]) * sc_, cap_)
                if seedin: tb = best[1] if best else tb
                elif best and best[0][0] >= f0.size - 1.5 * sc_: tb = best[1]
                else: tb = r0
            kl_ = b.get("keepline")
            if kl_ and not b.get("ellipse"):  # 되살린 테두리 선과 글이 겹치지 않게 글 자리를 선 안쪽으로 (2026-12-06)
                kl_ = {s_: 18 for s_ in "tblr"} if kl_ is True else kl_; kk_ = W / 800
                ins_ = {s_: max(0, kl_.get(s_, 0) - 5) * kk_ for s_ in "tblr"}  # 얕은 선은 글 여백(pad) 안이라 그대로
                tb = (tb[0] + int(ins_["l"]), tb[1] + int(ins_["t"]), tb[2] - int(ins_["r"]), tb[3] - int(ins_["b"]))
            layout.append((tb, b["ko"], b.get("align", "center"), em, dark, None, b.get("fs"), b.get("angle"), b.get("big"))); continue  # fs: 글자 크기 상한(800px 기준, 16 아래로도 됨 — 글이 판 가장자리에 닿을 때). angle: 글을 rect 가운데를 축으로 기울임(도, 왼쪽 아래→오른쪽 위가 +) (2026-12-23, 깨달음 이후 36-38편 14쪽 비탈 판)
        layout.append((inner_rect(full, tb), b["ko"], b.get("align", "left" if b.get("shape") == "box" else "center"), em, dark,
                       solid(full) if not b.get("cover") else None, b.get("max")))  # max: 이 상자 글자 상한(800px 기준)  # 말풍선 모양(구멍 메움): 글줄이 안에 드는지 그릴 때 확인
    scale = 2 if W < 1600 else 1
    pil = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
    if scale > 1:
        pil = pil.resize((W * scale, H * scale), Image.LANCZOS)
    d = ImageDraw.Draw(pil)
    drawn = []
    for it in layout:
        (x0, y0, x1, y1), ko, align, em, dark = it[:5]; shp = it[5] if len(it) > 5 else None
        mx = it[6] if len(it) > 6 else None
        pad = max(2, W // 250)  # 글이 테두리에 붙지 않게 (약 3px)
        X0, Y0, X1, Y1 = [v * scale for v in (x0 + pad, y0 + pad, x1 - pad, y1 - pad)]
        cap = int(W * scale / 24)
        # 글자 크기 목표 16 (800px 기준, 운영자 결정 2026-11-21) — 자리가 모자라면 fit 이 알아서 줄임
        cap = min(cap, max(10, int(max(em or 0, TARGET * W / 800) * scale * 1.05)))
        if mx: cap = min(cap, max(10, int(mx * W / 800 * scale)))
        big_ = it[8] if len(it) > 8 else None  # big=[크기(800px 기준), [r,g,b]]: 원작 제목이 아주 클 때만 — 상한 33 을 넘겨 크게, 원작 글자 색으로 (2026-12-26, 반떼 지 11편 1쪽)
        if big_: cap = int(big_[0] * W / 800 * scale)
        f, lines, lh = fit(d, ko, X1 - X0, Y1 - Y0, cap)
        if shp is not None and not mx:  # max 를 정한 상자는 자동으로 줄이지 않음. 글줄 끝이 말풍선 테두리에 닿으면 한 단계씩 줄임 (2026-11-21, 글자 16 목표로 키운 뒤 생긴 일)
            dist_ = cv2.distanceTransform(shp.astype(np.uint8), cv2.DIST_L2, 3); mg_ = max(3.0, W * 0.004)
            def touches(f_, ls_, lh_):
                yy_ = Y0 + ((Y1 - Y0) - lh_ * len(ls_)) / 2
                for l_ in ls_:
                    lw_ = f_.width(d, l_); xa_ = X0 if align == "left" else X0 + ((X1 - X0) - lw_) / 2
                    for px_, py_ in ((xa_, yy_ + lh_ * .15), (xa_ + lw_, yy_ + lh_ * .15), (xa_, yy_ + lh_ * .85), (xa_ + lw_, yy_ + lh_ * .85)):
                        px_, py_ = int(min(W - 1, max(0, px_ / scale))), int(min(H - 1, max(0, py_ / scale)))
                        if dist_[py_, px_] < mg_: return True
                    yy_ += lh_
                return False
            # 지키는 선 (2026-11-21): ① 16 으로 바꾸기 전 크기(원래 영어 크기 상한)보다 작게는 줄이지 않음
            # ② 말풍선 모양을 믿을 수 있을 때만(글 네모의 90% 이상이 그 안) — 모양을 잘못 잡은 상자에서 글이 지나치게 작아졌던 일
            cap_old = int(W * scale / 24)
            if em: cap_old = min(cap_old, max(10, int(em * scale * 1.05)))
            floor_ = fit(d, ko, X1 - X0, Y1 - Y0, cap_old)[0].size
            ia, ib, ic, id_ = [int(v / scale) for v in (X0, Y0, X1, Y1)]
            inside_ = shp[max(0, ib):max(ib + 1, id_), max(0, ia):max(ia + 1, ic)].mean() if id_ > ib and ic > ia else 0
            if mx: floor_ = min(floor_, cap)
            while inside_ >= 0.9 and f.size > floor_ and touches(f, lines, lh):
                f, lines, lh = fit(d, ko, X1 - X0, Y1 - Y0, f.size - 1)
        y = Y0 + ((Y1 - Y0) - lh * len(lines)) / 2
        drawn.append(dict(size=f.size / scale, box=[(x0 + pad), y0 + pad, x1 - pad, y1 - pad], ty=(y / scale, (y + lh * len(lines)) / scale),
                          texts=list(lines), tw=max((f.width(d, l) for l in lines), default=0) / scale, overflow=lh * len(lines) > (Y1 - Y0) + 1))
        ang_ = it[7] if len(it) > 7 else None; dt_ = d
        if ang_: lay_ = Image.new("RGBA", pil.size, INK + (0,)); dt_ = ImageDraw.Draw(lay_)
        for l in lines:
            lw = f.width(d, l)
            x = X0 if align == "left" else X0 + ((X1 - X0) - lw) / 2
            xx = x
            for a, g in f.runs(l):
                dy = (f.ko.getmetrics()[0] - g.getmetrics()[0]) if g is not f.ko else 0
                sw_ = int(round(dark * scale * W / 800)) if (type(dark) in (int, float) and dark > 1) else 0  # dark 에 숫자(2·3)를 주면 밝은 글자 둘레에 그만큼 어두운 테두리 (2026-12-19, 사사나왕사 05 13쪽: 밝은 달 위 글)
                dt_.text((xx, y + dy), a, font=g, fill=tuple(big_[1]) if big_ else (245, 240, 230) if dark else INK, **({"stroke_width": sw_, "stroke_fill": (60, 30, 15)} if sw_ else {}))
                xx += d.textlength(a, font=g)
            drawn[-1].setdefault("lines", []).append((x / scale, (y + lh * .15) / scale, (x + lw) / scale, (y + lh * .85) / scale))
            y += lh
        if ang_:
            lay_ = lay_.rotate(ang_, resample=Image.BICUBIC, center=((X0 + X1) / 2, (Y0 + Y1) / 2)); pil.paste(lay_, (0, 0), lay_)
    render.drawn = drawn  # 글자 크기 확인용
    render.drawn = drawn  # 글자 크기 확인용
    render.QA = QA
    render.qa = check(img, out, QA, drawn, W, H)
    return pil


def check(img, out, QA, drawn, W, H):
    """자동 검수: 상자마다 문제를 찾아 [(상자 번호, 문제, 설명)] 로 돌려줌.
    - 자리: 한글이 영어 글이 있던 자리에서 크게 벗어남 (상자를 잘못 잡아 글이 상자 밖에 그려짐)
    - 번짐: 상자로 잡은 곳이 영어 글 자리보다 지나치게 넓음 (그림 바탕까지 상자로 잡음)
    - 넘침: 한글이 상자에 다 들어가지 않음
    - 작음: 한글 글자가 원래 글자보다 지나치게 작음
    - 남은 영어: 지운 자리에 영어 글자가 아직 읽힘"""
    import subprocess
    bad = []
    for n, q in enumerate(QA, 1):
        if q["li"] >= len(drawn):
            continue
        dr = drawn[q["li"]]
        x0, y0, x1, y1 = q["tb"]
        tw_, th_ = x1 - x0, y1 - y0
        bx = dr["box"]
        cx = (bx[0] + bx[2]) / 2
        cy = (dr["ty"][0] + dr["ty"][1]) / 2
        mx, my = max(tw_ * .25, W * .03), max(th_ * .6, H * .04)
        if not (x0 - mx <= cx <= x1 + mx and y0 - my <= cy <= y1 + my):
            bad.append((n, "자리", f"한글이 원래 글 자리({x0},{y0}-{x1},{y1})에서 벗어남 ({int(cx)},{int(cy)})"))
        if q["seed"] and not q["rect"]:  # 한글 글 덩어리 가운데가 상자를 찍은 점(seed)에서 너무 멀면 상자를 잘못 잡은 것
            sd = q["seed"][0] if isinstance(q["seed"][0], (list, tuple)) else q["seed"]
            sx, sy = sd[0] * W / 800, sd[1] * W / 800
            bh = dr["ty"][1] - dr["ty"][0]
            if abs(cy - sy) > max(0.1 * H, bh) or abs(cx - sx) > max(0.3 * W, dr["tw"]):
                bad.append((n, "자리", f"한글 글({int(cx)},{int(cy)})이 상자 점({int(sx)},{int(sy)})에서 멀리 그려짐"))
        if q.get("mask") is not None:  # 글 줄이 말풍선(상자) 가장자리에 너무 붙거나 밖으로 나갔는지
            dist = cv2.distanceTransform(solid(q["mask"]).astype(np.uint8), cv2.DIST_L2, 3)  # 구멍은 메우고
            lim = max(1.5, W * 0.0022)
            worst = 1e9
            for lx0, ly0, lx1, ly1 in dr.get("lines", []):
                for px, py in ((lx0, ly0), (lx1, ly0), (lx0, ly1), (lx1, ly1), (lx0, (ly0+ly1)/2), (lx1, (ly0+ly1)/2)):
                    px, py = int(min(W - 1, max(0, px))), int(min(H - 1, max(0, py)))
                    worst = min(worst, float(dist[py, px]))
            x0_, y0_, x1_, y1_ = [int(v) for v in dr["box"]]
            trust = solid(q["mask"])[y0_:max(y0_ + 1, y1_), x0_:max(x0_ + 1, x1_)].mean() >= 0.9
            if worst < lim and trust:
                bad.append((n, "삐져나옴", f"글이 말풍선·상자 가장자리에 닿거나 밖으로 나감 (여백 {worst:.0f}px)"))
        tb_area = max(1, tw_ * th_)
        if not q["rect"] and q["area"] > 6 * tb_area and q["area"] > 0.06 * W * H:
            bad.append((n, "번짐", f"상자로 잡은 곳이 글 자리의 {q['area'] / tb_area:.0f}배 (그림 바탕까지 잡았을 수 있음)"))
        if dr["overflow"]:
            bad.append((n, "넘침", "한글이 상자에 다 들어가지 않음"))
        if q["em"] and dr["size"] < 0.5 * q["em"] and dr["size"] < W / 70:
            bad.append((n, "작음", f"글자 크기 {dr['size']:.0f} (원래 {q['em']:.0f})"))
    # 남은 영어: 지운 상자 자리를 다시 읽어 봄 (한글 그리기 전 그림 out 에서)
    for n, q in enumerate(QA, 1):
        a0, b0, a1, b1 = q["region"]
        crop = out[max(0, b0):b1 + 1, max(0, a0):a1 + 1]
        if crop.size == 0:
            continue
        ok, png = cv2.imencode(".png", crop)
        try:
            tsv = subprocess.run(["tesseract", "stdin", "stdout", "--psm", "6", "-l", "eng", "tsv"], input=png.tobytes(), capture_output=True, timeout=60).stdout.decode("utf-8", "ignore")
        except Exception:
            continue
        keep = q["ko"].lower()
        words = []
        for line in tsv.splitlines()[1:]:
            c = line.split("\t")
            if len(c) >= 12 and c[11].strip():
                w = _re.sub(r"[^A-Za-z]", "", c[11])
                if len(w) >= 3 and float(c[10]) >= 75 and w.lower() not in keep and _re.search(r"[aeiouy]", w.lower()):
                    words.append(w)
        if len(words) >= 2:
            bad.append((n, "남은 영어", " ".join(words[:8])))
    return bad


def _orig_ok(sp):
    return os.path.exists(sp) and os.path.getsize(sp) > 0 and cv2.imread(sp) is not None


def main():
    slug, story = sys.argv[1], sys.argv[2]
    src = sys.argv[sys.argv.index("--src") + 1] if "--src" in sys.argv else "cache/orig"
    outd = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "out/img"
    pages = json.load(open(f"ko/{slug}/{story}.json", encoding="utf-8"))
    # 원본을 먼저 모두 확인: 보관함에 없거나 그림이 아니면(원 사이트의 '잠시 기다려 주세요' 쪽이 저장된 경우, 2026-12-19) 다시 받음.
    # 끝내 못 받으면 이 이야기만 건너뜀 — 다른 이야기 그리기까지 멈추지 않게 (다음 작업 때 다시 시도됨)
    # 원작 그림이 원전과 어긋나 우리가 다시 그린 쪽(2026-12-21~): 저장소 fix/<책>/<그림 파일> 이 있으면 원본 대신 그것을 씀
    for p in pages:
        fx = os.path.join("fix", slug, p["img"])
        if os.path.exists(fx):
            sp = os.path.join(src, slug, p["img"])
            os.makedirs(os.path.dirname(sp), exist_ok=True)
            import shutil; shutil.copyfile(fx, sp)
    for p in pages:
        sp = os.path.join(src, slug, p["img"])
        if not _orig_ok(sp):
            from fetch_ocr import get, BASE
            os.makedirs(os.path.dirname(sp), exist_ok=True)
            for t in range(4):
                try:
                    data = get(BASE + slug + "/" + p["img"])
                except Exception:
                    data = b""
                if data[:3] == b"\xff\xd8\xff" or data[:8] == b"\x89PNG\r\n\x1a\n":
                    open(sp, "wb").write(data)
                    break
                import time; time.sleep(8 * (t + 1))
            if not _orig_ok(sp):
                if os.path.exists(sp):
                    os.remove(sp)  # 잘못 받은 파일을 보관함에 남기지 않음
                print(f"원본 못 받음 — 건너뜀: {slug}/{story} {p['img']}")
                return
    for i, p in enumerate(pages, 1):
        sp = os.path.join(src, slug, p["img"])
        im = render(sp, p.get("boxes", []))
        for n, kind, msg in render.qa:  # 자동 검수 결과를 모아 둠 (jobs/run.sh 가 보고서로)
            print(f"검수 {slug}/{story} {i:02d}번 그림 상자{n} [{kind}] {msg}")
            os.makedirs(outd, exist_ok=True)
            with open(os.path.join(outd, "qa.jsonl"), "a", encoding="utf-8") as q:
                q.write(json.dumps(dict(key=f"{slug}/{story}", pic=i, box=n, kind=kind, msg=msg), ensure_ascii=False) + "\n")
        # 큰 그림: 원본과 같은 크기·JPEG 고화질 / 미리보기: 800px (원 사이트와 같게)
        W0 = Image.open(os.path.join(src, slug, p["img"])).width
        for sub, w, q in (("big", W0, 92), ("s", 800, 85)):
            o = os.path.join(outd, slug, story, sub, f"{i:02d}.jpg")
            os.makedirs(os.path.dirname(o), exist_ok=True)
            im.convert("RGB").resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(o, "JPEG", quality=q, optimize=True, progressive=True)
    print(slug, story, len(pages), "장")


if __name__ == "__main__":
    main()
