import re,sys,unicodedata
def norm(s):
    s=unicodedata.normalize('NFC',s)
    s=s.replace('à','→').replace('->','→')
    return re.sub(r'[\s_]+','',s)
pairs=[('bite_my.md','bite_pages.txt'),('folk_my.md','folk_pages.txt'),('bk2_my.md','bk2_pages.txt'),('bk1_my.md','bk1_pages.txt')]
if len(sys.argv)>1: pairs=[p for p in pairs if p[0] in sys.argv[1:]]
OK_EXTRA={'붓다담마','법보시','도서관','한국어','교재'}
for md,src in pairs:
    S=norm(open(src).read())
    bad=[]
    for i,ln in enumerate(open(md).read().split('\n'),1):
        if ln.startswith('%'):continue
        for m in re.finditer(r'[가-힣][가-힣0-9\s\.,!?“”‘’\'"()~\-:;/·…%+→=ㄱ-ㅣ]*[가-힣]|[가-힣]',ln):
            c=norm(m.group(0)).strip('()')
            if c and c not in S and not all(w in OK_EXTRA for w in re.findall('[가-힣]+',c)):
                # 더 짧게 쪼개서 다시 확인
                for part in re.split(r'[()“”‘’"\'/·—\-:;]',m.group(0)):
                    p=norm(part)
                    if re.search('[가-힣]',p) and p not in S and not all(w in OK_EXTRA for w in re.findall('[가-힣]+',p)):
                        bad.append((i,part.strip()))
    print(md,'not-in-source Korean pieces:',len(bad))
    for b in bad[:60]: print('  ',b)
