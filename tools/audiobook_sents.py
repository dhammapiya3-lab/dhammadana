#!/usr/bin/env python3
"""오디오북 문장마다 시작 시각 찾기 → content/audio-sents/<ID>.json (운영자 요청 2026-12-25 — 듣는 문장에 노란 표시)

  npm run build   &&   node tools/audiobook_script.mjs <ID>
  python3 tools/audiobook_sents.py <ID> [소리폴더]        # 소리 폴더가 없으면 files.dhammadana.kr 에서 받아 둠(tools/out/audio-sents/<ID>/)
  python3 tools/audiobook_sents.py <ID> --check          # 자료 검사만 (소리 파일 크기·본문 글자 수·차례)

소리 파일은 그대로 두고, 문단 구간(sync) 안에서만 원고 글과 소리를 한 글자씩 맞춤(한국어 음성 인식 모델 kresnik/wav2vec2-large-xlsr-korean, CTC 강제 정렬).
자료 모양: {"book", "ch": {"<장 번호>": {"size": 소리 파일 크기, "s": [[시작 초, 쪽, 문단, 글자 a, 글자 b, (쪽을 넘어 이어지면) 쪽2, 문단2, a2, b2 …], …], "len": {"쪽:문단": 글자 수}}}}
  글자 a~b = 그 문단에 보이는 글에서 글자·숫자(\\p{L}\\p{N})만 센 자리 — 각주 번호·문장부호·빈칸은 세지 않음(한국어·미얀마어 화면 모두 같게).
빌드(build.mjs)가 소리 크기·본문 글자 수가 같은 장·문단만 /data/audio/<ID>.json 의 c.ss 로 넣음 — 소리나 본문을 바꾸면 이 도구를 다시 돌림(그 전에는 문단 표시만).
필요: torch, transformers, soundfile, regex, numpy, ffmpeg."""
import difflib, glob, json, os, subprocess, sys, urllib.request
import numpy as np, regex
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = [a for a in sys.argv[1:] if not a.startswith('--')]; ID = args[0]
J = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding='utf-8'))
A, TX = J('content/audiobooks', ID + '.json'), J('dist/texts', ID + '.json')
DST = os.path.join(ROOT, 'content/audio-sents', ID + '.json'); WK = os.path.join(ROOT, 'tools/out/audio-sents', ID); os.makedirs(WK, exist_ok=True)
CUT = r'''(?<=[.?!。…][”’"')\]」』]*)\s+(?=\S)'''
LET = regex.compile(r'[\p{L}\p{N}]'); HAN = regex.compile(r'[가-힣]')
PAR = [[p for p in regex.split(r'\n\s*\n', pg.get('text') or '') if p.strip()] for pg in TX['pages']]


def shown(t):   # 화면에 보이는 글 (꾸밈 표시·각주 번호·그림 뺌)
    t = regex.sub(r'!\[[^\]]*\]\([^)]*\)', '', t); t = regex.sub(r'\[\^[^\]]*\]', '', t)
    t = '\n'.join(regex.sub(r'^(?:\^\^|::|>>|\+\+|\|\||#{1,6}) ', '', l) for l in t.split('\n'))
    return regex.sub(r'\*\*|°°|@@|==|§§|\{\{|\}\}', '', t)


def body(p, s): return PAR[p - 1][s] if 0 < p <= len(PAR) and 0 <= s < len(PAR[p - 1]) else None
def plain(t): return t is not None and not regex.match(r'^\s*(?:\[\^[^\]]*\]:|%% |\||\[\[)', t) or (t or '').startswith('|| ')


def split(t):   # app.js splitSents 와 같은 규칙 → [(시작, 끝)]
    cut = [0] + [m.end() for m in regex.finditer(CUT, t)] + [len(t)]
    out = []
    for a, b in zip(cut, cut[1:]):
        if not t[a:b].strip(): continue
        if out and len(regex.sub(r'\s', '', t[out[-1][0]:out[-1][1]])) < 6: out[-1][1] = b
        else: out.append([a, b])
    return [o for o in out if LET.search(t[o[0]:o[1]])]


def check():
    d = J('content/audio-sents', ID + '.json'); bad = 0; n = 0
    for c in A['chapters']:
        x = d['ch'].get(str(c['n']))
        if not x: print('  장', c['n'], '자료 없음'); bad += 1; continue
        if x['size'] != c['size']: print('  장', c['n'], '소리 파일이 바뀜'); bad += 1
        last = -1
        for r in x['s']:
            n += 1
            if r[0] <= last or r[0] > c['dur']: print('  시각 차례', c['n'], r); bad += 1
            last = r[0]
        for k, v in x['len'].items():
            p, s = map(int, k.split(':')); t = body(p, s)
            if t is None or len(LET.findall(shown(t))) != v: print('  본문이 바뀜', k); bad += 1
            sp = sorted(r[i + 2:i + 4] for r in x['s'] for i in range(1, len(r), 4) if r[i:i + 2] == [p, s])
            if not sp or sp[0][0] < 0 or sp[-1][1] > v or any(a[1] > b[0] for a, b in zip(sp, sp[1:])): print('  글자 자리', k, sp, v); bad += 1
    print(f'{ID}: 문장 {n}개, 확인할 곳 {bad}'); return bad


if '--check' in sys.argv: sys.exit(1 if check() else 0)
import soundfile as sf, torch
from transformers import Wav2Vec2ForCTC
torch.set_num_threads(os.cpu_count() or 2); M = 'kresnik/wav2vec2-large-xlsr-korean'; model = None
from huggingface_hub import hf_hub_download
VOC = json.load(open(hf_hub_download(M, 'vocab.json'))); BLANK = VOC['[PAD]']


def emis(mp3, n):
    global model
    f = os.path.join(WK, f'{n:02d}.npy')
    if os.path.exists(f): return np.load(f, mmap_mode='r'), None
    wav = f[:-4] + '.wav'; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mp3, '-ac', '1', '-ar', '16000', wav], check=True)
    if model is None: model = Wav2Vec2ForCTC.from_pretrained(M).eval()
    x, _ = sf.read(wav, dtype='float32'); L, C, out = 20 * 16000, 2 * 16000, []   # 20초씩, 앞뒤 2초를 겹쳐
    for a in range(0, len(x), L):
        s, e = max(0, a - C), min(len(x), a + L + C); y = x[s:e]
        if len(y) < 800: y = np.pad(y, (0, 800 - len(y)))
        y = (y - y.mean()) / (y.std() + 1e-7)
        with torch.inference_mode(): lp = torch.log_softmax(model(torch.from_numpy(y)[None]).logits[0], -1).numpy()
        q = (a - s) // 320; want = (min(len(x), a + L) - a + 319) // 320; z = lp[q:q + want]
        if len(z) < want: z = np.concatenate([z, np.repeat(z[-1:], want - len(z), 0)])
        out.append(z.astype('float16')); print(f'\r  {n}장 {min(len(x), a + L) / 16000 / 60:.1f}분', end='', flush=True)
    E = np.concatenate(out); np.save(f, E); print(); return E, None


def ctc(E, toks):   # 글자마다 [첫 틀, 끝 틀, 점수]
    E = np.asarray(E, dtype='float32'); T, S = len(E), len(toks); star = np.max(np.delete(E, BLANK, 1), 1) - 2.5
    em = np.stack([E[:, VOC[c]] if c in VOC else star for c in toks], 1); em = np.maximum(em, star[:, None] - 4); bl = E[:, BLANK]   # 다르게 읽은 글자 하나 때문에 전체가 틀어지지 않게
    N = 2 * S + 1; lab = np.empty((T, N), 'float32'); lab[:, 0::2] = bl[:, None]; lab[:, 1::2] = em
    skip = np.zeros(N, bool); skip[3::2] = [toks[i] != toks[i - 1] for i in range(1, S)]
    d = np.full(N, -1e9, 'float32'); d[0] = lab[0, 0]; d[1] = lab[0, 1]; bp = np.zeros((T, N), 'int8')
    for t in range(1, T):
        a = d; b = np.concatenate([[-1e9], d[:-1]]); c = np.where(skip, np.concatenate([[-1e9, -1e9], d[:-2]]), -1e9)
        k = np.where((a >= b) & (a >= c), 0, np.where(b >= c, 1, 2)); bp[t] = k; d = np.choose(k, [a, b, c]).astype('float32') + lab[t]
    j = N - 1 if d[N - 1] >= d[N - 2] else N - 2; out = [[None, None, []] for _ in toks]
    for t in range(T - 1, -1, -1):
        if j % 2: o = out[j // 2]; o[0] = t; o[1] = t if o[1] is None else o[1]; o[2].append(em[t, j // 2] - max(star[t] + 2.5, bl[t]))
        j -= int(bp[t, j])
    return [[a, b, float(np.mean(s))] for a, b, s in out]


scr = {}
for f in glob.glob(os.path.join(ROOT, 'tools/out/audiobook', ID, '*.map.json')):
    m = json.load(open(f)); scr[int(os.path.basename(f)[:2])] = list(zip(map(tuple, m['map']), open(f[:-9] + '.txt', encoding='utf-8').read().strip().split('\n\n')))
SRC = args[1] if len(args) > 1 else None
out = {'book': ID, 'made': subprocess.check_output(['date', '+%F']).decode().strip(), 'ch': {}}; rep = []
for c in A['chapters']:
    n = c['n']; mp3 = (glob.glob(os.path.join(SRC, f'{n:02d}*.mp3')) if SRC else [None])[0] or os.path.join(WK, f'{n:02d}.mp3')
    if not os.path.exists(mp3): urllib.request.urlretrieve(urllib.request.Request('https://files.dhammadana.kr/' + c['file'] + f'?v={c["size"]}').full_url, mp3) if False else subprocess.run(['curl', '-sSf', '-o', mp3, f'https://files.dhammadana.kr/{c["file"]}?v={c["size"]}'], check=True)
    if os.path.getsize(mp3) != c['size']: sys.exit(f'{n}장: 소리 파일 크기가 자료와 다름 {os.path.getsize(mp3)} / {c["size"]}')
    E, _ = emis(mp3, n); wav = sf.SoundFile(os.path.join(WK, f'{n:02d}.wav')); FR = 0.02
    say = {}
    for q in ([p[0] for p in c['parts']] if c.get('parts') else [n]):
        prev = None
        for k, t in scr.get(q, []): say.setdefault(k, []).append(t)
    sy = c['sync']; keys = [tuple(x[1:]) for x in sy]; S, LN = [], {}
    for i, (t0, p, s) in enumerate(sy):
        if s < 0: S.append([t0, p, s, 0, 0]); continue
        t1 = sy[i + 1][0] if i + 1 < len(sy) else c['dur']; nk = keys[i + 1] if i + 1 < len(sy) else (c['to'] + 1, -1)
        # 이 구간에 읽는 문단: 이 문단 + 다음 sync 앞까지의 본문 문단 가운데 원고에 이어 붙은 것(쪽을 넘어 이어진 글)
        cand = [(p, s)]; P, Q = p, s + 1
        while (P, Q) < tuple(nk) and P <= c['to']:
            if P - 1 >= len(PAR) or Q >= len(PAR[P - 1]): P, Q = P + 1, 0; continue
            if plain(PAR[P - 1][Q]): cand.append((P, Q))
            Q += 1
        spoken = ' '.join(say.get((p, s), [])); sh = HAN.findall(spoken)
        texts = [shown(body(*k)) if plain(body(*k)) else '' for k in cand]
        if not sh or not texts[0]: rep.append([ID, n, t0, p, s, '원고·본문 없음']); S.append([t0, p, s, 0, 0]); continue
        # 표시 글(한글) ↔ 원고 글(한글)
        while len(texts) > 1:
            h = HAN.findall(texts[-1]); r = difflib.SequenceMatcher(None, h, sh[-len(h) - 20:], autojunk=False).ratio() if h else 0
            if 2 * r * (len(h) + 10) / max(1, len(h)) > 1.3 and len(HAN.findall(texts[0])) < len(sh) - len(h) * .5: break
            texts.pop(); cand.pop()
        full = '\n'.join(texts); off = [sum(len(x) + 1 for x in texts[:j]) for j in range(len(texts))]
        st = split(full); pos = [m.start() for m in HAN.finditer(full)]; hh = [full[x] for x in pos]
        mp = {}
        for a, b, m in difflib.SequenceMatcher(None, hh, sh, autojunk=False).get_matching_blocks():
            for z in range(m): mp[a + z] = b + z
        f0, f1 = int(t0 / FR), min(len(E), int(np.ceil(t1 / FR)))
        al = ctc(E[f0:f1], sh) if len(st) > 1 else None
        # 한글이 없는 문장(영어 원문 등): 소리에서 건너뛴 것이면 표시하지 않음(SKIP), 한글 소리로 읽은 것(빠알리어)이면 앞뒤 문장 사이 글자 자리에서
        info = [[mp[z] for z, x in enumerate(pos) if a <= x < b and z in mp] for a, b in st]; use = {}
        for q, (a, b) in enumerate(st):
            if any(a <= x < b for x in pos): continue
            pv = max([-1] + [max(v) for v in info[:q] if v]); nx = min([len(sh)] + [min(v) for v in info[q + 1:] if v]); use[q] = pv + 1 if nx - pv - 1 >= 4 else None
        SKIP = {q for q, v in use.items() if v is None}
        if len(SKIP) == len(st): S.append([t0, p, s, 0, 0]); continue
        first = min(q for q in range(len(st)) if q not in SKIP); ts = []
        for q, (a, b) in enumerate(st):
            if q in SKIP: ts.append(None); continue
            if q == first: ts.append((t0, 9)); continue
            if q in use: fr, _, sc = al[use[q]]; ts.append((round(t0 + fr * FR - .06, 2), sc)); rep.append([ID, n, ts[-1][0], p, s, '로마자 문장', full[a:b][:40]]); continue
            hs = [z for z, x in enumerate(pos) if a <= x < b]; hit = next((z for z in hs if z in mp), None)
            if hit is None: ts.append(None); rep.append([ID, n, round(t0, 1), p, s, '원고에 없는 문장', full[a:b][:40]]); continue
            fr, _, sc = al[mp[hit]]; sc = float(np.mean([al[mp[z]][2] for z in hs if z in mp])); t = t0 + fr * FR - (hit - hs[0]) * .15
            # 말이 시작하는 자리: 그 앞 0.9초 안에서 0.1초 넘게 조용하다가 소리가 커지는 곳 (글자 안의 짧은 틈은 쉼으로 보지 않음)
            w0 = max(0, t - .9); wav.seek(int(w0 * 16000)); y = wav.read(int(1.02 * 16000)); e = np.sqrt(np.convolve(y ** 2, np.ones(160) / 160, 'same')[::80] + 1e-12)
            z = int((t - w0) / .005); thr = max(e.min() * 3, e.max() * .06); quiet = []; g = 0
            while g < min(z + 8, len(e)):
                h = g
                while h < len(e) and e[h] < thr: h += 1
                if h - g >= 20: quiet.append(min(h, z + 8))
                g = max(h, g + 1)
            gap = bool(quiet); t = w0 + quiet[-1] * .005 if quiet else t - .04
            ts.append((round(t, 2), sc)); 
            if sc < -2.5 or not gap: rep.append([ID, n, round(t, 1), p, s, f'점수 {sc:.1f}' + ('' if gap else ' 쉼 없음'), full[a:b][:40]])
        rows = []
        for q, (a, b) in enumerate(st):
            if q in SKIP: rep.append([ID, n, t0, p, s, '읽지 않은 문장 — 표시 안 함', full[a:b][:40]]); continue
            if ts[q] is None or (rows and ts[q][0] <= rows[-1][0] + .15):   # 소리에서 찾지 못한 문장은 앞 문장과 함께 표시
                if ts[q]: rep.append([ID, n, ts[q][0], p, s, '시각이 앞 문장과 겹침', full[a:b][:40]])
                rows[-1][2] = b; continue
            rows.append([ts[q][0], a, b])
        for t, a, b in rows:
            r = [round(t, 2)]
            for k, x, o in zip(cand, texts, off):
                u, v = max(a, o) - o, min(b, o + len(x)) - o
                if v > u and LET.search(x[u:v]): r += [*k, len(LET.findall(x[:u])), len(LET.findall(x[:v]))]
            if len(r) > 1: S.append(r)
        for k, x in zip(cand, texts): LN[f'{k[0]}:{k[1]}'] = len(LET.findall(x))
    out['ch'][str(n)] = {'size': c['size'], 's': S, 'len': LN}; print(f'  {n}장 {c["title"][:20]}: 문장 {len(S)}')
os.makedirs(os.path.dirname(DST), exist_ok=True); json.dump(out, open(DST, 'w'), ensure_ascii=False, separators=(',', ':')); open(DST, 'a').write('\n')
json.dump(rep, open(os.path.join(WK, 'report.json'), 'w'), ensure_ascii=False, indent=0); print('확인할 곳', len(rep), '→', os.path.join(WK, 'report.json')); check()
