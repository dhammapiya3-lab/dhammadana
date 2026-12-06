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
