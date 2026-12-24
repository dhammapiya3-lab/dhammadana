import json,random,subprocess,re
from align import pages,labels
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
random.seed(99);d=json.load(open('/home/claude/dhammadana/content/audiobooks/DL-0086.json'))
for c in d['chapters']:
    for t,p,s in sorted(random.sample(c['sync'][1:],30)):
        q=[z.strip() for z in re.split(r'\n\s*\n',pages[p-1].strip()) if z.strip()][s]
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-t','5','-i',f'out/{c["n"]:02d}.mp3','-ar','16000','s.wav'])
        z,_=m.transcribe('s.wav',language='ko',beam_size=3);print(labels[p-1],s,t,'책:',q[:26].replace('\n','/'),'| 소리:',''.join(g.text for g in z)[:40],flush=True)
