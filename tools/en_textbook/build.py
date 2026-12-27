#!/usr/bin/env python3
"""영어 교재 원고(<책>_en.md) → content/en-textbooks/<slug>.json + public/en-textbook/<이름>.pdf·docx·txt
만드는 코드는 미얀마어 교재 것(tools/my_textbook/build.py)을 그대로 쓰고 글꼴·언어만 바꿈.  usage: python3 tools/en_textbook/build.py [bk1 …]"""
import sys, os, shutil, tempfile
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..'); SRC = os.path.join(H, '..', 'my_textbook', 'build.py')
B = {'bk1': ('beginning-korean-1', 'Beginning_Korean_1_web_edition'), 'bk2': ('beginning-korean-2', 'Beginning_Korean_2_web_edition'),
     'bite': ('one-bite', 'Korean_in_One_Bite_web_edition'), 'folk': ('folktales', 'Korean_Through_Folktales_web_edition')}
code = open(SRC, encoding='utf-8').read().replace('lang="my"', 'lang="en"').replace("'[ပုံ — %s]'", "'[Picture — %s]'").replace("MY_FONT, KO_FONT = 'Padauk'", "MY_FONT, KO_FONT = 'Noto Sans'").replace("css = open(os.path.join(os.path.dirname(__file__), 'book.css')).read()", "css = open(os.path.join(os.path.dirname(__file__), 'book.css')).read().replace('\"Padauk\"', '\"Noto Sans\"')")
for d in ('content/en-textbooks', 'public/en-textbook'): os.makedirs(os.path.join(R, d), exist_ok=True)
for k in sys.argv[1:] or B:
    slug, name = B[k]; tmp = tempfile.mkdtemp(); out = os.path.join(tmp, 'o')
    sys.argv = ['build.py', os.path.join(H, k + '_en.md'), out]
    exec(compile(code, SRC, 'exec'), {'__name__': 'b', '__file__': SRC})
    shutil.copy(out + '.json', os.path.join(R, 'content/en-textbooks', slug + '.json'))
    for e in ('pdf', 'docx', 'txt'): shutil.copy(out + '.' + e, os.path.join(R, 'public/en-textbook', name + '.' + e))
    print(k, {e: os.path.getsize(out + '.' + e) // 1024 for e in ('pdf', 'docx', 'txt')}, 'KB')
