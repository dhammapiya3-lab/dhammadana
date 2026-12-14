"""data/rendered_stamp.json 이 지금 ko 파일(+render_ver)과 맞는지 = 다시 그리기가 끝났는지
python3 tools/translate/review/stampchk.py 책"""
import json,glob,os,sys,hashlib
from _p import SB
book=sys.argv[1]; st=json.load(open(f'{SB}/data/rendered_stamp.json')); rv=json.load(open(f'{SB}/data/render_ver.json'))
for f in sorted(glob.glob(f'{SB}/ko/{book}/*.json')):
    key=f'{book}/'+os.path.basename(f)[:-5]; v=rv.get(key,rv.get(book,''))
    h=hashlib.md5(open(f,'rb').read()+v.encode()).hexdigest()
    print('맞음' if st.get(key)==h else '아직', key)
