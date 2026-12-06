import sys,json
from paths import REV
import render
sid,book=sys.argv[1],sys.argv[2]
pages=json.load(open(f'{__import__("paths").SB}/ko/{book}/{sid}.json'))
for i,p in enumerate(pages,1):
    render.render(f'{REV}/{book}/{sid}/{i:02d}.jpg',p['boxes'])
    for n,k,m in render.render.qa: print(i,n,k,m)
