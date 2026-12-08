---
name: "dhammadana-talk-materials"
description: "법보시 도서관(dhammadana.kr) '법문 바로 듣기' 재생목록 업데이트를 확인하거나 법문 강의자료(한글 파일·zip)를 강의·시리즈에 붙이고 검사할 때 사용."
---

# 법문 재생목록·강의자료

운영자는 컴퓨터 작업에 익숙하지 않다 — 보고는 쉬운 한국어로, 표·번호로 짧게.
기준 문서: 저장소 CLAUDE.md, 프로젝트 문서 「법문-강의자료-넣기-매뉴얼」(이 스킬과 같은 순서 — 하나를 고치면 다른 것도 고친다).

## 시작
1. 저장소 dhammapiya3-lab/dhammadana 를 붙여 받고(add_repo, push), `sh tools/whatsnew.sh` — 다른 대화의 변경이 있으면 한두 줄로 알림.
2. 자료: `content/playlists.json` 의 items[] (선원 id 마다 `materials` [{ep, title, name, url}]). ep = 팟빵 법문 번호, 시리즈 전체는 `s-<재생목록 번호>`(전체 법문은 `s-all`). url = `talk/<선원>/<ep>/<파일 이름>`.
3. 운영자 크롬 쓰기: 새 탭에 `https://dhammadana.kr/admin/upload/` — 관리자 열쇠 localStorage `dd-gh-token` 은 **읽어 내지 않고 페이지 안 fetch 에만** 쓴다. alert 를 띄우지 않고, 쓴 탭은 닫는다.

## A. 재생목록 업데이트 ("재생목록 업데이트해 줘")
1. 팟빵 목록은 빌드 때 받아 오고 작업 공간에서는 팟빵에 닿지 않는다 → 빈 커밋으로 다시 만들기:
   `git commit --allow-empty -m "다시 만들기: 법문 재생목록 업데이트"` → pull --rebase → push.
2. **4분쯤 기다린다**(배포 확인: `gh api repos/dhammapiya3-lab/dhammadana/commits/<sha>/check-runs`, 'dhamma-storybooks' 실패는 무시).
3. 운영자 크롬 /admin/upload/ 페이지 안에서 `fetch('/data/talk-eps.json?t='+Date.now(),{cache:'no-store'})` — [{id 선원, name, subs:[{id 재생목록('all' = 전체 법문), name, asc, eps:[{k 법문 번호, t 제목, ser}]}]}]. 앞 커밋의 dist 나 예전에 본 목록과 견준다.
4. 보고:
   - 선원별 **바뀐 재생목록**(새로 생김·이름 바뀜·법문 수 변화 '7개 → 13개').
   - **'전체 법문'에만 있고 어느 재생목록에도 없는 강의** — 제목에서 '(1) 3강'·'N강' 같은 번호를 떼어 강의 묶음별 개수 표. 없으면 '재생목록 없는 강의 0'.
   - 이어서 B 의 끊긴 연결 검사.

## B. 끊긴 연결 찾기
playlists.json materials 를 talk-eps.json 과 대조:
- `s-<번호>` 인데 그 선원에 그 재생목록이 없음(재생목록이 지워지거나 번호가 바뀜).
- ep 가 talk-eps 의 어느 법문 k 에도 없음.
- 재생목록 이름이 바뀌었는데 s- 항목 title('<재생목록> 시리즈 전체')이 예전 이름.
찾은 것은 목록으로 보여 주고, 새 번호가 분명하면 고칠지 묻는다(파일은 R2 에 그대로 있으니 연결만 고침).

## C. 강의자료 붙이기
파일이 많으면(시리즈 수십 강) 매뉴얼 1~3장대로: 드라이브에서 찾기(조건은 and 로만), HWP 머리 d0cf11e0a1b11ae1 확인, 이름 `N강. 제목-YYMMDD.hwp`(날짜는 hwp5txt 로 첫머리), zip + 목록 csv 를 보내 운영자가 '📚 이 시리즈 전체 자료'에 올림.

파일이 몇 개뿐이면 Claude 가 올린다 — **임시 가지**:
1. `git checkout -b tmp-upload`, 파일을 커밋해 `git push origin tmp-upload` (main 은 그대로).
2. 운영자 크롬 /admin/upload/ 페이지 안에서:
   ```js
   const tok=localStorage.getItem('dd-gh-token');
   const b=await fetch('https://api.github.com/repos/dhammapiya3-lab/dhammadana/contents/'+encodeURIComponent(경로)+'?ref=tmp-upload',{headers:{authorization:'Bearer '+tok,accept:'application/vnd.github.raw'}}).then(r=>r.blob());
   const key=`talk/${선원}/${ep}/${파일이름}`;
   const j=await fetch('/api/upload',{method:'POST',headers:{authorization:'Bearer '+tok,'x-key':encodeURIComponent(key)},body:b}).then(r=>r.json());
   const h=await fetch('https://files.dhammadana.kr/'+key.split('/').map(encodeURIComponent).join('/'),{method:'HEAD',cache:'no-store'});
   ({ok:j.ok,size:b.size,head:h.status,len:h.headers.get('content-length')})
   ```
   **HEAD 가 200 이고 길이 = 파일 크기**여야 함. 이미 R2 에 있는 파일을 다른 강의·시리즈로 옮길 때는 files.dhammadana.kr 에서 받아 같은 방법으로.
3. 임시 가지 지우기: `git push origin --delete tmp-upload`(안 되면 페이지 안에서 `DELETE .../git/refs/heads/tmp-upload`), `git branch -D tmp-upload`, `git ls-remote origin tmp-upload` 가 빈 것 확인.
4. main 에서 playlists.json materials 에 연결 더하기(같은 ep·name 이 있으면 건너뜀): 강의 하나 = {ep: 법문 번호, title: 강의 제목, name, url}, 시리즈 전체 = {ep: 's-<재생목록>', title: '<재생목록> 시리즈 전체', name, url}. 한글 파일이 한두 개뿐인 시리즈는 zip 없이 그 파일을 시리즈 전체 + 1강에 함께.

## D. 검사 (붙인 뒤 늘)
1. `git pull` 뒤 **강 번호 대조**: materials 마다 파일 이름의 강 번호 = 붙은 강의 title 의 강 번호. 붙여야 할 강 가운데 빠진 강, 자료가 없는 강도 셈(예: 초전법륜경 57개 모두 맞음).
   - 팟빵 제목이 'N-1강'처럼 나뉜 시리즈는 'N강' 자료가 첫 법문(N-1강)에 붙어야 맞음.
   - 어긋나면 R2 파일을 바른 열쇠로 복사(C-2 방법)하고 ep·title·url 고침.
2. **시리즈 전체 zip 은 하나로**: 새 자료를 더했으면 앞 zip 과 합쳐 처음~끝 강을 모두 담은 zip 하나를 `talk/<선원>/s-<재생목록>/` 에 올리고 s- 항목은 그 하나만(브라우저에서 두 zip 을 받아 압축을 풀지 않고 조각을 강 번호 차례로 이어 붙이고 가운데 목록을 다시 씀 → 다시 읽어 파일 수·첫 파일 HWP 머리 확인). zip 은 강의 줄에 붙이지 않음.
3. **팟빵 제목 오타**: 재생목록 안 번호가 앞뒤와 맞지 않는 제목(예: (1) 2강 · (2) 3강 · (1) 4강)은 고치지 말고 운영자에게 팟빵에서 고쳐 달라고 알린다.

## 마무리
- commit(`git commit`) → `git pull --rebase` → push → `sh tools/whatsnew.sh --mark`.
- 보고(쉬운 말, 짧게): ① 바뀐 재생목록 ② 붙인 강의자료와 보이는 곳('📄 강의자료' 상자·법문 줄 단추) ③ 재생목록 없는 강의 묶음 표 ④ 끊긴 연결 ⑤ 확인해 주실 것(팟빵 제목 오타, 날짜가 이상한 파일, 어느 시리즈인지 모르는 파일). 사이트는 몇 분 뒤 보이고, 예전 화면이면 Ctrl+Shift+R.
- 새로 정한 규칙은 CLAUDE.md 와 「법문-강의자료-넣기-매뉴얼」에 함께 적는다.