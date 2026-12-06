# 원고에 문단이 더해지거나 바뀐 장: 예전 소리는 그대로 쓰고 새 문단만 만들어 끼움 (2026-11-29 — 그림 표·지도 소리 글)
# 사용 (bash 에서 source /home/claude/tts/env.sh 뒤): python tools/audiobook_splice.py <책 ID> <소리 폴더> "NN_장 이름" […]
# 먼저 node tools/audiobook_script.mjs <ID> 로 원고를 다시 만듦. 바뀐 문단만 MeloTTS 로 새로 만들고 나머지는 예전 소리·쉼을 그대로 씀.
# 소리 폴더의 cache/ 가 없으면 만듦. 끝나면 content/audiobooks/<ID>.json 의 그 장 dur·size·sync 만 고치고 up 은 지움
# (문단 수가 바뀐 장·이웃 장과 합친 장(parts)은 고치지 않고 알려 줌 — 그때는 audiobook_publish.py → audiobook_merge_short.py).
# 2026-12-06 DL-0001 6장(78쪽 한 문단)에서 처음 저장소에 넣음 — 그 전엔 작업 공간 splice30b·30c·43.py.
import sys,os,re,json,hashlib,subprocess,difflib,numpy as np,soundfile as sf
sys.path.insert(0,os.environ['MELO_SRC'])
from melo.api import TTS
out=sys.argv[2]; srcd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out','audiobook',sys.argv[1])
def safe(t):
    t=t.replace(';',',').replace(':',',').replace('·',', ').replace('—',', ').replace('–',', ').replace('…','. ')
    t=re.sub(r'[“”"‘’「」『』《》〈〉<>\[\]{}()（）]',' ',t); t=re.sub(r'[^0-9가-힣A-Za-z.,?! ]',' ',t); return re.sub(r'\s+',' ',t).strip()
os.makedirs(out+'/cache',exist_ok=True)
m=TTS(language='KR',device='cpu'); spk=m.hps.data.spk2id['KR']; SR=m.hps.data.sampling_rate
def gen(p):
    line=re.sub(r'\s*\n\s*',', ',p); h=hashlib.sha1(f'1.0|{line}'.encode()).hexdigest()[:16]; w=f'{out}/cache/{h}.wav'
    if os.path.exists(w):
        a,sr=sf.read(w,dtype='int16')
        if sr==SR: return a
    try: m.tts_to_file(line,spk,w+'.tmp.wav',speed=1.0,quiet=True)
    except Exception: m.tts_to_file(safe(line),spk,w+'.tmp.wav',speed=1.0,quiet=True)
    os.replace(w+'.tmp.wav',w); a,sr=sf.read(w,dtype='int16'); assert sr==SR; return a
for name in sys.argv[3:]:
    paras=[p.strip() for p in open(f'{srcd}/{name}.txt').read().split('\n\n') if p.strip()]
    old=json.load(open(f'{out}/{name}.times.json')); ot=[t['text'] for t in old]
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'{out}/{name}.mp3','-ar',str(SR),'-ac','1','-f','s16le','-'],capture_output=True,check=True).stdout
    a=np.frombuffer(raw,dtype=np.int16); S=lambda t:int(round(t*SR))
    src={}  # 새 문단 번호 → 예전 문단 번호
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,ot,paras,autojunk=False).get_opcodes():
        if tag=='equal':
            for k in range(j2-j1): src[j1+k]=i1+k
    pieces=[a[:S(old[0]['start'])]]; pos=len(pieces[0])/SR; nt=[]; made=0
    for k,p in enumerate(paras):
        if k in src: o=old[src[k]]; seg=a[S(o['start']):S(o['end'])]
        else: seg=gen(p); made+=1
        nt.append({'k':k,'start':round(pos,2),'end':round(pos+len(seg)/SR,2),'text':p}); pos+=len(seg)/SR; pieces.append(seg)
        if k in src and k+1 in src and src[k+1]==src[k]+1: gap=a[S(old[src[k]]['end']):S(old[src[k]+1]['start'])]
        elif k+1==len(paras) and k in src and src[k]==len(old)-1: gap=a[S(old[-1]['end']):]
        else: gap=np.zeros(int(SR*(1.2 if k==0 else 0.6)),dtype=np.int16)
        pieces.append(gap); pos+=len(gap)/SR
    b=np.concatenate(pieces); tmp=f'{out}/{name}.tmp.mp3'
    subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar',str(SR),'-ac','1','-i','-','-b:a','64k',tmp],input=b.tobytes(),check=True)
    os.replace(tmp,f'{out}/{name}.mp3'); json.dump(nt,open(f'{out}/{name}.times.json','w'),ensure_ascii=False,indent=1)
    print('끼움',name,'새 문단',made,'전체',len(paras),'예전',len(old),flush=True)
    # content/audiobooks/<ID>.json 의 이 장만 고침 (dur·size·sync, up 지움)
    jp=os.path.join(os.path.dirname(srcd),'..','..','..','content','audiobooks',sys.argv[1]+'.json'); jp=os.path.normpath(jp)
    if not os.path.exists(jp): print('  (오디오북 JSON 없음 — audiobook_publish.py 를 쓰세요)'); continue
    d=json.load(open(jp)); nn=name[:2]
    ch=[c for c in d['chapters'] if c.get('file','').endswith('/'+nn+'.mp3')]
    if not ch: print('  ! JSON 에서',nn+'.mp3 장을 못 찾음 — 이웃 장과 합친 장이면 audiobook_merge_short.py 로 다시 합치세요'); continue
    ch=ch[0]
    if ch.get('parts') or len(old)!=len(nt): print('  ! 합친 장이거나 문단 수가 바뀜 — audiobook_publish.py → audiobook_merge_short.py 로 다시 펴내세요'); continue
    os_=[t['start'] for t in old]
    def mv(t):
        i=min(range(len(old)),key=lambda i:abs(os_[i]-t)); return round(t+(nt[i]['start']-old[i]['start']),2)
    ch['sync']=[[mv(x[0])]+x[1:] for x in ch['sync']]
    mp=f'{out}/{name}.mp3'
    ch['dur']=round(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',mp])),1)
    ch['size']=os.path.getsize(mp); d.get('up',{}).pop(str(ch['n']),None)
    open(jp,'w').write(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
    print('  JSON 고침:',jp,'장',ch['n'],'dur',ch['dur'],'size',ch['size'],'→ 운영자가 이 mp3 를',nn+'.mp3 로 올림',flush=True)
print('끝',flush=True)
