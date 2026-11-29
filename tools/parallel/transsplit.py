"""빠알리 글자로 짝지은 독송집(DL-0031·0032)의 번역 짝을 원서 문단마다 나눔.
묶음의 한국어 번역 줄 여럿 ↔ 원서 영어 번역 여럿을 한 덩어리로 짝지으면 '문장마다' 보기가 문단 대조처럼 보이므로,
한국어 번역 줄을 차례를 지켜 원서 영어 조각마다 나눔(LaBSE 뜻 비교 + 순서 지키는 동적 계획법, 영어 조각마다 한국어 줄 1개 넘게).
그리고 문장 짝 차례를 원서 문단 차례대로(빠알리 줄 → 그 번역) 늘어놓음."""
import re
_M = None
def _model():
    global _M
    if _M is None:
        from sentence_transformers import SentenceTransformer
        _M = SentenceTransformer('sentence-transformers/LaBSE')
    return _M
def _clean(t): return re.sub(r'\[\^[^\]]+\]|\*\*|°°|@@|\{\{|\}\}|^(\+\+|::|>>) ', '', t).strip()

def split(s, KO_T, O):
    """s: 문장 짝 목록(번역 짝은 _ids None). KO_T: 열쇠 → 한국어 문단 글. O: 원서 문단."""
    out = []
    for x in s:
        if x.get('_ids') is not None or len(x['or']) < 2:
            out.append(x); continue
        # 한국어 번역 줄 (빈 줄 빼고)
        lines = []
        for k, a, b in x['ko']:
            t = KO_T[k]; pos = a
            for l in t[a:b].split('\n'):
                if _clean(l): lines.append([k, pos, pos + len(l)])
                pos += len(l) + 1
        en = x['or']; m = len(en)
        if len(lines) < 2:
            out.append(x); continue
        mod = _model()
        import numpy as np
        ke = mod.encode([_clean(KO_T[k][a:b]) for k, a, b in lines], normalize_embeddings=True)
        ee = mod.encode([O[i]['t'][a:b] for i, a, b in en], normalize_embeddings=True)
        n = len(lines)
        # 묶음: 영어 조각 j..j2 ↔ 한국어 줄 i..i2 (영어 1~2 조각, 한국어 1~5 줄), 점수 = 덩어리 뜻 비교
        def sc(i, i2, j, j2):
            v = ke[i:i2].mean(0); w = ee[j:j2].mean(0)
            return float(v @ w / (np.linalg.norm(v) * np.linalg.norm(w)))
        NEG = -1e9
        D = [[NEG] * (m + 1) for _ in range(n + 1)]; P = [[None] * (m + 1) for _ in range(n + 1)]
        D[0][0] = 0
        for i in range(n + 1):
            for j in range(m + 1):
                if D[i][j] == NEG: continue
                for di in range(1, 6):
                    for dj in range(1, 3):
                        if i + di > n or j + dj > m: continue
                        v = D[i][j] + sc(i, i + di, j, j + dj) - 0.05 * (di + dj - 2)
                        if v > D[i + di][j + dj]: D[i + di][j + dj] = v; P[i + di][j + dj] = (i, j)
        if D[n][m] == NEG:   # 한국어 줄이 너무 적으면 그대로
            out.append(x); continue
        segs = []; i, j = n, m
        while (i, j) != (0, 0):
            pi, pj = P[i][j]; segs.append((pi, i, pj, j)); i, j = pi, pj
        for i, i2, j, j2 in segs[::-1]:
            # 같은 문단 안 이웃 줄은 한 조각으로
            ko = []
            for k, a, b in lines[i:i2]:
                if ko and ko[-1][0] == k and KO_T[k][ko[-1][2]:a].strip() == '': ko[-1][2] = b
                else: ko.append([k, a, b])
            out.append({'ko': ko, 'or': en[j:j2], 'sc': round(sc(i, i2, j, j2), 3), '_ids': None})
    # 원서 차례대로: 원서 문단 번호, 빠알리 짝 먼저
    def key(x):
        o = min(r[0] for r in x['or']) if x['or'] else 10**9
        return (o, 0 if x.get('_ids') is not None else 1)
    out.sort(key=key)
    return out
