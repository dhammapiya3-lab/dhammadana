#!/usr/bin/env python3
"""문장 시각 검수 — 문장마다 소리를 잘라 다른 음성 인식(whisper small)으로 받아 적고, 앞뒤 문장 글이 섞였는지 봄
  python3 tools/audiobook_sents_check.py <ID> [장 …]   (먼저 audiobook_sents.py — 소리는 tools/out/audio-sents/<ID>/NN.wav)
결과 tools/out/audio-sents/<ID>/check.json, 확인할 곳(첫머리·끝이 다름)을 보여 줌. 받아 적기 잘못도 섞이므로 하나씩 읽고 판단."""
import sys, os, json, difflib, re, regex
os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
import soundfile as sf
from faster_whisper import WhisperModel
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ID = sys.argv[1]; W = os.path.join(ROOT, 'tools/out/audio-sents', ID)
D = json.load(open(os.path.join(ROOT, 'content/audio-sents', ID + '.json'))); TX = json.load(open(os.path.join(ROOT, 'dist/texts', ID + '.json')))
A = {str(c['n']): c for c in json.load(open(os.path.join(ROOT, 'content/audiobooks', ID + '.json')))['chapters']}
def para(p, s): t = [q for q in re.split(r'\n\s*\n', TX['pages'][p - 1]['text']) if q.strip()][s]; return re.sub(r'\[\^[^\]]*\]|!\[[^\]]*\]\([^)]*\)', '', t)
def cut(r): return ''.join(''.join(regex.findall(r'[\p{L}\p{N}]', para(r[i], r[i + 1]))[r[i + 2]:r[i + 3]]) for i in range(1, len(r), 4))
han = lambda s: re.sub('[^가-힣]', '', s)
m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=2); out = []
for n, c in D['ch'].items():
    if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
    f = sf.SoundFile(os.path.join(W, f'{int(n):02d}.wav')); S = c['s']; cnt = {}
    for r in S: cnt[tuple(r[1:3])] = cnt.get(tuple(r[1:3]), 0) + 1
    for i, r in enumerate(S):
        if cnt[tuple(r[1:3])] < 2: continue   # 한 문장뿐인 문단은 문단 시각 그대로
        b = S[i + 1][0] if i + 1 < len(S) else A[n]['dur']; f.seek(int(r[0] * 16000)); y = f.read(int((b - r[0]) * 16000), dtype='float32')
        h = han(''.join(s.text for s in m.transcribe(y, language='ko', beam_size=1)[0])); t = han(cut(r))
        a1 = difflib.SequenceMatcher(None, t[:5], h[:6]).ratio(); a2 = difflib.SequenceMatcher(None, t[-5:], h[-6:]).ratio(); q = difflib.SequenceMatcher(None, t, h).ratio()
        out.append([n, r[0], r[1], r[2], round(q, 2), round(a1, 2), round(a2, 2), t, h])
json.dump(out, open(os.path.join(W, 'check.json'), 'w'), ensure_ascii=False, indent=0)
bad = [o for o in out if min(o[5], o[6]) < .5 or o[4] < .6]; print(ID, '문장', len(out), '평균', round(sum(o[4] for o in out) / max(1, len(out)), 3), '확인할 곳', len(bad))
for o in bad: print(*o[:7], '\n   글:', o[7][:18], '…', o[7][-12:], '\n   들림:', o[8][:18], '…', o[8][-12:])
