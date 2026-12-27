import json,glob
from lists import *
P={'1yrtNbvIC1sKaBQhHZKAxVwOQ5Llis2Ut':1,'13M1PJzsLuHdHkc1rKLa8LD_gtkNaE3zC':2,'1co5XmcNLZObkU9uMVZSEiYkC3BGGIpbm':3,'11557iA0hhKYoHAqCa72Uz1JqsKCdPPyO':4,'1zCnYdg4fR8VoDGuLo3YP7AzBnoEEYrJW':6,'1MD2ofGKmrbazpPxY6Iw3NdvCsevBv4b1':7,'1uQ4GbcMowFZrAHS7OdDJpJxf1WoS8EPy':8,'1FW0DfTGcvHNGM_QVwYExrJkgUI7V5Bop':9,'1fvxCUi9zPrR-gAWYl0xttxlIhbKAN5rS':10,'1S814u-FZ7IaSG-MYL4xmjtJQL7SDwoPW':12,'1tqGbAycPeRwB3-SSTiDX5J54XjqHUGgw':13,'1pylYVVs_r1Unh6FmVeZ2sRvcN_7IPEOJ':14,'1UutlochCDLtIbj00zV2hfWkgQyYmqlHa':18,'1a4xXFxk9TAYaExuAoUPjrajrXtU4rMjM':19}
D={}
for f in glob.glob('/tmp/claude-tool-results/*/toolu_*.txt'):
  for x in json.load(open(f)).get('files',[]):
    if x['parentId'] in P: D[f"{P[x['parentId']]:03d}_{x['title'][6:8]}"]=(x['id'],x['fileSize'])
json.dump(D,open('drive.json','w'))
S=[D[k][1] for k in ALL if k in D]
print(len(MARK),len(ARMOR),len(SHIRT),len(GEM),len(ALL),'지우기만',len(MARK-GEM),'빠짐',[k for k in ALL if k not in D],'크기겹침',len(S)-len(set(S)))
for k in sorted(ALL):print(k,D[k][0])
