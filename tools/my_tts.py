#!/usr/bin/env python3
"""미얀마어 듣기 소리 만들기 (Azure Speech, Nilar) — GitHub Actions my-tts.yml 이 돌린다.
   열쇠는 환경 변수 AZURE_SPEECH_KEY·AZURE_SPEECH_REGION (GitHub 비밀 값)으로만 받고, 화면·파일에 적지 않는다.
   python3 tools/my_tts.py <ID> <결과 폴더> [--ch 1,2] [--max 글자 수]
   결과: NN.mp3 + NN.json {n, hash, dur, chars, ps:[{b,p,t,d,w:[[문단 안 글자 자리, 초]…]}]} — 원고가 같은(hash) 장은 건너뜀.
   무료 등급(F0)은 한 달 50만 글자를 다 쓰면 돈을 물리지 않고 멈춤 → 거기까지 만든 장은 남고 다음 달에 이어서."""
import argparse, json, os, subprocess, sys, time
from xml.sax.saxutils import escape
SR = 24000
def synth(key, region, voice, text):
    import azure.cognitiveservices.speech as sp
    c = sp.SpeechConfig(subscription=key, region=region)
    c.set_speech_synthesis_output_format(sp.SpeechSynthesisOutputFormat.Raw24Khz16BitMonoPcm)
    z = sp.SpeechSynthesizer(speech_config=c, audio_config=None); ev = []
    pre = f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="my-MM"><voice name="{voice}">'
    z.synthesis_word_boundary.connect(lambda e: ev.append([e.text_offset, e.audio_offset / 1e7, e.text]))
    for k in range(6):
        ev.clear(); r = z.speak_ssml_async(pre + escape(text) + '</voice></speak>').get()
        if r.reason == sp.ResultReason.SynthesizingAudioCompleted and r.audio_data:
            w = []; at = 0                                    # 글자 자리는 낱말 글로 다시 찾음(SSML 안 자리와 어긋나지 않게)
            for _, t, x in ev:
                i = text.find(x, at)
                if i >= 0: w.append([i, round(t, 3)]); at = i + len(x)
            return r.audio_data, w
        d = r.cancellation_details; msg = (d.error_details or str(d.reason)).replace(key, '***') if d else str(r.reason)
        if 'quota' in msg.lower() or '403' in msg: raise SystemExit('한도를 다 썼거나 열쇠가 맞지 않음: ' + msg[:300])
        if '401' in msg: raise SystemExit('열쇠(AZURE_SPEECH_KEY)나 지역(AZURE_SPEECH_REGION)이 맞지 않음: ' + msg[:200])
        print('  다시', k + 1, msg[:200], flush=True); time.sleep(15 * (k + 1))
    raise SystemExit('소리를 받지 못함')
def main():
    a = argparse.ArgumentParser(); a.add_argument('id'); a.add_argument('out'); a.add_argument('--ch', default=''); a.add_argument('--max', type=int, default=480000); a = a.parse_args()
    key, region = os.environ.get('AZURE_SPEECH_KEY', '').strip(), os.environ.get('AZURE_SPEECH_REGION', '').strip().lower().replace(' ', '')
    if not key or not region: sys.exit('GitHub 비밀 값 AZURE_SPEECH_KEY 와 AZURE_SPEECH_REGION 을 먼저 넣어 주세요')
    s = json.load(open(f'content/my-tts/{a.id}.script.json', encoding='utf8')); os.makedirs(a.out, exist_ok=True); used = 0
    only = {int(x) for x in str(a.ch).split(',') if x.strip()}
    for c in s['ch']:
        f = f"{a.out}/{c.get('f', c['n']):02d}"
        if only and c['n'] not in only: continue
        if os.path.exists(f + '.json') and os.path.exists(f + '.mp3') and json.load(open(f + '.json'))['hash'] == c['hash']: print(c['n'], '이미 있음'); continue
        if used + c['chars'] > a.max: print(c['n'], '이번에 쓸 글자 수를 넘어 멈춤'); break
        pcm = bytearray(b'\0\0' * int(SR * .3)); ps = []
        for q in c['ps']:
            t0 = time.time(); text = ' '.join(q['s']); b, w = synth(key, region, s['voice'], text); at = len(pcm) / 2 / SR
            pcm += b; ps.append({'b': q['b'], 'p': q['p'], 't': round(at, 3), 'd': round(len(b) / 2 / SR, 3), 'w': w})
            pcm += b'\0\0' * int(SR * (1.0 if q.get('h') else .7)); time.sleep(max(0, 3.1 - (time.time() - t0)))    # 무료 등급: 1분에 20번
        used += c['chars']
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '48k', f + '.mp3'], input=bytes(pcm), check=True)
        json.dump({'n': c['n'], 'hash': c['hash'], 'dur': round(len(pcm) / 2 / SR, 2), 'chars': c['chars'], 'ps': ps}, open(f + '.json', 'w'), separators=(',', ':'))
        print(c['n'], '문단', len(ps), '길이', round(len(pcm) / 2 / SR), '초', flush=True)
    print('이번에 쓴 글자', used)
if __name__ == '__main__': main()
