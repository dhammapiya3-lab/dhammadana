# DL-0086 최종 교정 목록 만들기 (2026-12-23)
1. `git show 03802ac3:content/texts/DL-0086.json > /tmp/orig.json` (교정 전 본문)
2. `python3 rows.py /tmp/orig.json /tmp/rows.json` — tools/dl0086_fixes.json 을 차례로 적용, 결과가 사이트 본문과 다르면 멈춤
3. `python3 xlsx.py /tmp/rows.json 결과.xlsx` — '나중에 확인할 곳'(CHECK)도 여기에
Docs 판은 교정 목록의 줄(같은 고침 한 줄)로 묶음마다 표.
