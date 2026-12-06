import sys, glob, os; sys.path.insert(0,'/home/claude/tools'); from edgefix import run
book = sys.argv[1]; lst = open(sys.argv[2], 'w'); man = open(sys.argv[3], 'w')
for f in sorted(glob.glob(f'/home/claude/sb/ko/{book}/*.json')):
    st = os.path.basename(f)[:-5]
    for i, n, old, new, d in run(book, st):
        print(st, i, n, old, new, d)
        (man if d['tag'] else lst).write(f'{st} {i} {n} {" ".join(str(int(v)) for v in old)}\n')
