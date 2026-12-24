# 받아 적기에서 빠졌던 구간을 잘게 나눠 다시 받아 적은 낱말로 바꿔 넣음 → a2.jsonl·b2.jsonl
import json,subprocess
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
P={'a':[(210.6,227),(683.8,689.6)],'b':[(2693.4,2700.9),(2700.9,2708.0),(2708.0,2714.3),(2714.3,2720.4),(2720.4,2727.3)]}
for x in 'ab':
    W=[w for l in open(x+'.jsonl') for w in json.loads(l)['w']]
    lo,hi=P[x][0][0],P[x][-1][1]
    if x=='b': W=[w for w in W if not(lo<=(w[0]+w[1])/2<=hi)]
    else: W=[w for w in W if not any(l<=(w[0]+w[1])/2<=h for l,h in P[x])]
    for l,h in P[x]:
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(l),'-to',str(h),'-i',x+'.wav','g.wav'])
        z,_=m.transcribe('g.wav',language='ko',beam_size=5,word_timestamps=True,condition_on_previous_text=False)
        n=[[round(l+w.start,2),round(l+w.end,2),w.word] for s in z for w in s.words];print(x,l,''.join(w[2] for w in n));W+=n
    W.sort();open(x+'2.jsonl','w').write(json.dumps({'w':W},ensure_ascii=False)+'\n')
