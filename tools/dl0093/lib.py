import re,unicodedata
def pages(f='body.md'):
    s=open(f,encoding='utf8').read(); p=re.split(r'^<<< (\d+) >>>\n',s,flags=re.M)[1:]
    return {int(p[i]):p[i+1].rstrip('\n').split('\n') for i in range(0,len(p),2)}
def clean(l):
    l=re.sub(r'(\+-|\+)$','',l); l=re.sub(r'^(##\+ |#\+- |#\+ |## |# |> |%|:: |>> )','',l)
    return l.replace('**','').replace('__','').replace(' | ',' / ')
def nz(s):
    s=unicodedata.normalize('NFD',s); s=''.join(c for c in s if not unicodedata.combining(c)); s=unicodedata.normalize('NFC',s)
    return re.sub(r'''[\s\-–—_"'“”‘’`.,·•:;!?「」『』()（）*/|…~^■、。，]''','',s).lower()
