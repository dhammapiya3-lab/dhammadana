import re,glob,json,sys
fs=[(f,open(f,encoding='utf8').read().replace('\\n',' ')) for f in glob.glob('/home/claude/sb/ko/*/*.json')]
for w in sys.argv[1:]:
    r=[(f[len('/home/claude/sb/ko/'):-5],m.group()) for f,t in fs for m in re.finditer('.{0,28}(?:'+w+').{0,25}',t)]
    r.sort(key=lambda x:(not x[0].startswith(('Dhamm','Foremost')),x)); print('==',w,len(r)); [print('  ',a,'|',b) for a,b in r[:7]]
