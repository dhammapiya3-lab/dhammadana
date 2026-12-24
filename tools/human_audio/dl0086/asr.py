import sys,json,os
from faster_whisper import WhisperModel
x=sys.argv[1]
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=1)
seg,info=m.transcribe(x+'.wav',language='ko',word_timestamps=True,vad_filter=False,condition_on_previous_text=False,beam_size=2)
with open(x+'.jsonl','w') as f:
  for s in seg:
    f.write(json.dumps({'s':s.start,'e':s.end,'t':s.text,'w':[[round(w.start,2),round(w.end,2),w.word] for w in s.words]},ensure_ascii=False)+'\n');f.flush()
print('DONE',x)
