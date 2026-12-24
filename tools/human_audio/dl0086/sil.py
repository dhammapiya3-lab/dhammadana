import wave,numpy as np
def rms(x):
    w=wave.open(x+'.wav');d=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)
    h=320;n=len(d)//h;r=np.sqrt((d[:n*h].reshape(n,h)**2).mean(1))+1
    db=20*np.log10(r/32768);k=np.ones(3)/3
    return np.convolve(db,k,'same')   # 0.02초마다
def silences(x,mind=.3):
    db=rms(x);lo,hi=np.percentile(db,5),np.percentile(db,75);th=lo+(hi-lo)*.35
    q=db<th;out=[];i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]:j+=1
            if (j-i)*.02>=mind:out.append((round(i*.02,2),round(j*.02,2)))
            i=j
        else:i+=1
    return out,(lo,hi,th)
if __name__=='__main__':
    import subprocess
    from faster_whisper import WhisperModel
    for x in 'ab':
        s,t=silences(x);print(x,len(s),t,'5초+',[z for z in s if z[1]-z[0]>5])
    m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
    s,_=silences('b')
    print([z for z in s if 3718<z[0]<3750 or 2690<z[0]<2730])
    for x,a,b in (('b',2688,2703),('b',2700,2712),('b',2710,2722),('b',2718,2730),('b',3720,3732),('b',3730,3742),('b',3738,3750),('a',788,800),('a',680,692),('b',0,14),('b',3890,3902)):
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-to',str(b),'-i',x+'.wav','g.wav'])
        z,_=m.transcribe('g.wav',language='ko',beam_size=5,condition_on_previous_text=False)
        print(x,a,b,[(round(a+t.start,1),t.text) for t in z])
