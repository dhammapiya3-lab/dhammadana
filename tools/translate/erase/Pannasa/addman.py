"""표준 입력의 글을 man.py 의 자동 묶음(AUTOPL) 앞에 끼워 넣음"""
import sys
m=open('man.py').read(); i=m.index("# ── 무늬까지 지우던 상자"); open('man.py','w').write(m[:i]+sys.stdin.read().rstrip('\n')+'\n'+m[i:])
