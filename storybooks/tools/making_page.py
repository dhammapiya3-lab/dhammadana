#!/usr/bin/env python3
"""그림책 '이 그림책을 만든 방법 · 프롬프트 공개' 쪽(data/making/<책>.html) 만들기.

  # 원작 안내 + 이 책 프롬프트 (가장 흔한 경우)
  python3 tools/making_page.py new <책 slug> <스펙.txt>
  # 다른 책의 쪽을 그대로 쓰기 (운영자가 '그대로 써' 라고 한 형제 책)
  python3 tools/making_page.py copy <원본 slug> <새 slug> [<새 slug> …]
  # 이미 있는 쪽에서 스펙 뽑기 (고칠 때 출발점)
  python3 tools/making_page.py spec <책 slug>

스펙.txt 모양 (줄 첫머리 '--- ' 가 칸 나눔):
  title: 「피안으로 가는 길」
  short: 「자따까말라」   (없어도 됨: 첫머리 다음부터 부를 짧은 제목)
  --- note            (없어도 됨: 프롬프트 앞 설명 문단, HTML 그대로)
  <p>…</p>
  --- prompt 첫 번째 프롬프트는 이렇게 쓸 수 있습니다.   (뒤 글은 프롬프트 앞 문단, 없어도 됨)
  운영자가 준 프롬프트 원문 — 한 글자도 바꾸지 않음
  --- ko
  - 우리말 풀이 한 줄
  --- after           (없어도 됨: 이 프롬프트 뒤 문단, HTML 그대로)
  (prompt/ko/after 묶음을 되풀이하면 프롬프트가 여럿)

바탕은 원작 안내 번역 After-Awakening.html — 그 둘째 문단 뒤에 이 책 묶음 + <hr class="mk-sep"> 을 넣는다.
"""
import html, os, re, sys

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'making')
BASE = 'After-Awakening.html'
CUT = '<p>먼저 <a href="https://notebook.google.com/"'


def base_parts():
    s = open(os.path.join(D, BASE), encoding='utf-8').read()
    i = s.index(CUT)
    return s[:i].rstrip('\n') + '\n', s[i:]


def parse(spec):
    title, short, note, prompts = None, None, '', []
    cur = None
    for line in spec.splitlines(keepends=True):
        m = re.match(r'--- (\w+) ?(.*)', line.rstrip('\n'))
        if m:
            cur = m.group(1)
            if cur == 'prompt':
                prompts.append({'label': m.group(2).strip(), 'text': '', 'ko': [], 'after': ''})
            continue
        if cur is None:
            if line.startswith('title:'):
                title = line.split(':', 1)[1].strip()
            elif line.startswith('short:'):
                short = line.split(':', 1)[1].strip()
            continue
        if cur == 'note':
            note += line
        elif cur == 'prompt':
            prompts[-1]['text'] += line
        elif cur == 'ko':
            if line.strip():
                prompts[-1]['ko'].append(re.sub(r'^-\s*', '', line.rstrip('\n')))
        elif cur == 'after':
            prompts[-1]['after'] += line
    if not title or not prompts:
        sys.exit('스펙에 title: 과 --- prompt 가 있어야 합니다')
    return title, short or title, note.strip('\n'), prompts


def block(title, short, note, prompts):
    single = len(prompts) == 1 and not note and not prompts[0]['label']
    out = f'<p>{title} 역시 아래와 같은 방법으로 만들어졌으며, 프롬프트만 {short}에 맞게 바뀌었습니다.'
    out += f' {short} 프롬프트는 다음과 같습니다.</p>\n' if single else '</p>\n'
    if note:
        out += note + '\n'
    for p in prompts:
        if p['label']:
            out += f"<p>{p['label']}</p>\n"
        out += '<pre>' + html.escape(p['text'].rstrip('\n'), quote=False) + '</pre>\n'
        if p['ko']:
            out += '<p>우리말로 옮기면:</p>\n<ul>\n' + ''.join(f'<li>{k}</li>\n' for k in p['ko']) + '</ul>\n'
        if p['after'].strip():
            out += p['after'].strip('\n') + '\n'
    return out + '<hr class="mk-sep">\n'


def cmd_new(slug, specf):
    head, tail = base_parts()
    t = block(*parse(open(specf, encoding='utf-8').read()))
    dst = os.path.join(D, f'{slug}.html')
    open(dst, 'w', encoding='utf-8').write(head + t + tail)
    print('만듦:', dst)


def cmd_copy(src, *dsts):
    s = open(os.path.join(D, f'{src}.html'), encoding='utf-8').read()
    for d in dsts:
        open(os.path.join(D, f'{d}.html'), 'w', encoding='utf-8').write(s)
        print('복사:', src, '→', d)


def cmd_spec(slug):
    s = open(os.path.join(D, f'{slug}.html'), encoding='utf-8').read()
    head, tail = base_parts()
    if not (s.startswith(head) and s.endswith(tail)):
        sys.exit('원작 안내 틀과 앞뒤가 달라 스펙을 뽑을 수 없습니다 (New-Jataka 같은 우리 책이거나 손으로 고친 쪽)')
    mid = s[len(head):len(s) - len(tail)]
    mid = mid[:mid.rindex('<hr class="mk-sep">')]
    m = re.match(r'<p>(「[^」]+」) 역시 .*?프롬프트만 (「[^」]+」)에 맞게.*?</p>\n', mid)
    title = m.group(1); mid = mid[m.end():]
    out = [f'title: {title}'] + ([f'short: {m.group(2)}'] if m.group(2) != title else [])
    parts = re.split(r'(<pre>.*?</pre>\n)', mid, flags=re.S)
    note = parts[0]; label = ''
    lm = re.search(r'<p>([^<]*)</p>\n$', note)
    if lm and len(parts) > 1:
        label = lm.group(1); note = note[:lm.start()]
    if note.strip():
        out += ['--- note', note.rstrip('\n')]
    i = 1
    while i < len(parts):
        out.append('--- prompt' + (' ' + label if label else ''))
        out.append(html.unescape(parts[i][5:-7]))
        rest = parts[i + 1] if i + 1 < len(parts) else ''
        ko = re.match(r'<p>우리말로 옮기면:</p>\n<ul>\n(.*?)</ul>\n', rest, re.S)
        if ko:
            out.append('--- ko')
            out += ['- ' + x for x in re.findall(r'<li>(.*?)</li>', ko.group(1), re.S)]
            rest = rest[ko.end():]
        label = ''
        if i + 2 < len(parts):
            lm = re.search(r'<p>([^<]*)</p>\n$', rest)
            if lm:
                label = lm.group(1); rest = rest[:lm.start()]
        if rest.strip():
            out += ['--- after', rest.rstrip('\n')]
        i += 2
    print('\n'.join(out))


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    {'new': cmd_new, 'copy': cmd_copy, 'spec': cmd_spec}[a[0]](*a[1:])
