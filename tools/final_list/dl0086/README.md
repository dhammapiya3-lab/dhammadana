# DL-0086 최종 교정 목록 만들기 (2026-12-23)
0. 사이트 본문은 종이책 쪽(3~94)이라 먼저 `python3 tools/dl0086_pages.py --a4 --write`, 다 만든 뒤 `--book --write` 로 되돌림 (목록의 쪽 번호는 화면용 PDF 쪽 1~53)
1. `git show 03802ac3:content/texts/DL-0086.json > /tmp/orig.json` (교정 전 본문)
2. `python3 rows.py /tmp/orig.json /tmp/rows.json` — tools/dl0086_fixes.json 을 차례로 적용, 결과가 사이트 본문과 다르면 멈춤
3. `python3 xlsx.py /tmp/rows.json 결과.xlsx` — '나중에 확인할 곳'(CHECK)도 여기에
Docs 판은 교정 목록의 줄(같은 고침 한 줄)로 묶음마다 표.
4. `python3 pdf.py 결과.xlsx 결과.pdf` — 엑셀과 같은 내용의 PDF, 글꼴이 파일 안에 들어가 미얀마 글자가 깨지지 않음(크롬 인쇄, 미얀마 글꼴은 public/fonts/noto-myanmar). LibreOffice 로 바꾸면 미얀마 글자가 깨지므로 쓰지 않음.
엑셀은 글꼴을 파일 안에 넣을 수 없어 윈도 기본 글꼴 Myanmar Text 로 지정하고 인쇄본 그림(orig_27·16·38.png)도 함께 넣음.
