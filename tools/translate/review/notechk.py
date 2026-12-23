"""다시 그린 그림(fix/<책>/images/)이 있는 이야기의 소개 글에 고친 안내(※)와 그 쪽 번호가 있는지 확인. 빠지면 끝값 1.
쓰기: python3 notechk.py [ko.json 자리]  (기본 /home/claude/dhammadana/storybooks/data/ko.json)"""
import glob,json,os,re,sys
SB=os.environ.get('SB','/home/claude/sb'); K=sys.argv[1] if len(sys.argv)>1 else '/home/claude/dhammadana/storybooks/data/ko.json'
D=json.load(open(K))['book_detail']; bad=0; n=0
for f in sorted(glob.glob(f'{SB}/fix/*/images/*')):
    book=f.split('/')[-3]; img='images/'+os.path.basename(f); hit=False
    for j in glob.glob(f'{SB}/ko/{book}/*.json'):
        for i,p in enumerate(json.load(open(j)),1):
            if p.get('img')!=img: continue
            hit=True; n+=1; s=os.path.basename(j)[:-5]; st=D.get(book,{}).get('stories',{})
            t=(st.get(s+'.htm') or st.get(s) or {}).get('intro',''); note=t.split('※',1)[1] if '※' in t else ''
            m=re.search(r'-(\d+)-Original',img); org=int(m[1]) if m else i
            pages=set()
            for a,b in re.findall(r'(\d+)(?:~(\d+))?쪽',note): pages|=set(range(int(a),int(b or a)+1))
            ok=bool(note) and bool(pages&{i,org}); bad+=not ok
            print('○' if ok else '✗ 안내 없음',book,s,f'{i}쪽(원작 {org}쪽)')
    if not hit: print('? 쓰는 이야기를 못 찾음',f)
print(f'다시 그린 그림 {n}장, 안내 빠진 곳 {bad}'); sys.exit(bad>0)
