#!/usr/bin/env python3
"""DL-0073 원서 부록 2 「CONTACT ADDRESSES」 — 개인 이름·전화번호·이메일을 뺌 (운영자 결정 2026-12-28).
수행 센터 이름·주소·누리집만 남김. 짝짓기를 다시 돌린 뒤 늘 돌림(run_dl0073.sh 끝), 두 번 돌려도 같음.
뺀 글은 이 파일에 적지 않음(저장소는 공개)."""
import json, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../content/parallel/DL-0073.en.json')
raw = open(P, encoding='utf-8').read(); d = json.loads(raw); O = d['orig']
i = max(n for n, o in enumerate(O) if o['t'].startswith('Appendix 2 CONTACT ADDRESSES'))
assert len(O) - i < 30 and not any(o >= i for g in d['groups'] for o in g.get('or') or []), '부록 2 뒤에 짝지은 글이 있음'
fn = next(o for o in O[i:] if o['t'].startswith('[^525]'))
A = {k: v for k, v in O[i].items() if k != 't'}; B = {**A, 'pg': '290' if isinstance(A['pg'], str) else 290, 'pdf': A['pdf'] + 1}
new = [(A, 'Appendix 2 CONTACT ADDRESSES'),
 (A, '[Names of individuals, telephone numbers and e-mail addresses printed in this list are left out on this site.]'),
 (A, 'Myanmar, Union of MEDITATION CENTRES • Pa-Auk Tawya Meditation Centre[^525] Mawlamyine, Mon State • International Buddhasāsana Meditation Centre (Pa-Auk Tawya Branch) Thilawar Road (Near Kyaik-Khauk Pagoda) Payargon Village, Than Lyin Township, Yangon'),
 None,
 (B, 'International (in alphabetical order)'),
 (B, 'CHINA,REPUBLIC OF (TAIWAN)'),
 (B, '• Buddhist Hong Shi College No. 121-5 Ta-Tung Village, Guan Yin Tao Yuan • Taiwandipa Theravada Buddhist College No.1 Lane 85 Ming Chuen Street 8 Guei Ren Siang 71148 Taiwan'),
 (B, 'MALAYSIA,FEDERATION OF'),
 (B, '• Nibbinda Forest Monastery Mukim 5 Tempat Bukit Balik Pulau, Penang • Tusita Hermitage (a monastery) • Bodhivana Buddhist Hermitage (a nunnery) c/o Kuching Bhagavan Buddhist Society'),
 (B, 'JAPAN'), (B, '• Myanmar Theravāda Buddhist Association'),
 (B, 'SINGAPORE,REPUBLIC OF'),
 (B, '• Cakkavala Meditation Centre • Pa-Auk Meditation Centre 15 Teo Kim Eng Road, Singapore 416385'),
 (B, '• Visuddha Meditation Centre'),
 (B, 'SRI LANKA'),
 (B, '• Nā-Uyana Ārañña Senāsana (a monastery) Pansiyagama 60554 • Dhammika Ashrama (a nunnery) Angulgamuwa, Pansiyagama 60554 Websites • AMERICA,UNITED STATES OF www.paauk.org • MALAYSIA (Chinese text) www.Dhamma-s.org • SINGAPORE,REPUBLIC OF (English text) www.paaukforestmonastery.org')]
d['orig'] = O[:i] + [fn if x is None else {**x[0], 't': x[1]} for x in new]
for sep in ((',', ':'), None):
    if json.dumps(json.loads(raw), ensure_ascii=False, separators=sep) == raw.strip(): break
else: raise SystemExit('파일 모양이 다름')
s = json.dumps(d, ensure_ascii=False, separators=sep) + raw[len(raw.rstrip()):]
if s != raw: open(P, 'w', encoding='utf-8').write(s); print('연락처를 뺌: 원서 문단', len(O), '→', len(d['orig']))
else: print('이미 뺌')
