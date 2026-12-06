DL-0055 미얀마어 옮겨 적기 작업 도구 (작업 공간용 — 새 대화에서 다시 쓰려고 저장소에 둠)
준비: 원서 zip 을 https://files.dhammadana.kr/orig/DL-0055/DL-0055_원서_미얀마어.zip 에서 받아
 /home/claude/src/dl0055/z/v1.pdf·v2.pdf 로 풀고(zip 안 '연기법 법문 1·2.pdf'),
 pip install --break-system-packages pymupdf, mya.traineddata(매뉴얼 4장),
 작업 폴더 /home/claude/work/dl0055 에 이 파일들을 복사.
1) python3 ext.py            → img1/NNN.png, img2/NNN.png (PDF 원래 그림, 1비트)
2) ./ocr.sh 6 ; ./ocr.sh 4   → o6/, o4/ (tesseract mya, 쪽마다; 있는 쪽은 건너뜀)
   운영자 인식 결과: ou1.txt·ou2.txt (연기법_법문_1·2_ocr.txt, '━━━ 페이지 N ━━━' 로 쪽 나눔)
3) python3 view.py <권> <PDF쪽> 0 1 1050  → /tmp/v.png (여백 자른 쪽 전체, 폭 1050 — 이 크기로 읽힘)
4) python3 zoom.py <권> <PDF쪽> y0 y1 [x0 x1 폭] → /tmp/z.png (원래 그림 기준 비율, 애매한 낱말 확대)
(2026-12-06 더함)
- ocrq.sh 6 ; ocrq.sh 4  → 남은 쪽(1권 186~, 1권 1~38, 2권)부터 인식, 2개씩 나란히(먼저 tessdata 에 mya.traineddata — 매뉴얼 4장, tessdata_best 를 sparse 로)
- python3 ou.py <권> <PDF쪽>  → 운영자 인식 결과의 그 쪽 글
- python3 cmp.py <처음> <끝>  → 1권 옮긴 쪽을 ou·o6 와 견줘 '두 인식이 같은 꼴로 다르게 읽은 곳'만 보임 (검수 1회차 후보)
- python3 stack.py <권> 쪽:y0:y1:x0:x1 …  → 여러 곳을 잘라 한 그림(/tmp/s.png)에 쌓음 (비율은 원래 그림 기준)
- python3 draft.py <권> <PDF쪽>  → o6 인식 결과에서 쪽 머리글을 빼고 ! ; 1 ] → ၊ ။ 로 바꾼 초안(옮겨 적기 출발점 — 반드시 쪽 그림과 줄마다 대조)
- python3 nv.py <권> <쪽…>  → 옮긴 쪽에서 다른 쪽에 한 번도 안 나온 낱말(검수 때 오자 후보)
- python3 toc.py <PDF쪽> '<쪽 이름>' < 항목들  → 차례 쪽 파일(1권, '번호။ 제목<TAB>쪽', ## 줄은 그대로)
