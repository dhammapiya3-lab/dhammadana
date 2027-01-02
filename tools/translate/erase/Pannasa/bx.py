import json,glob,sys
R=json.load(open('refit.json'))
for k in sys.argv[1:]:
    b=json.load(open(glob.glob(f'base/{k[:2]}-*')[0]))[int(k[3:])-1]['boxes']
    for i,x in enumerate(b):
        v=R.get(f'{k}:{i}'); print(f'{k}:{i}',x['rect'],('c %d,%d fs %.1f'%(*v['c'],v['fs']) if v else '-'),x['ko'].replace('\n','/')[:38])
