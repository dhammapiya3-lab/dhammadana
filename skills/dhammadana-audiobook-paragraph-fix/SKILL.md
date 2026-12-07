---
name: "dhammadana-audiobook-paragraph-fix"
description: "법보시 도서관(dhammadana.kr) 기계 음성(TTS) 오디오북에서 본문이 몇 문단만 고쳐졌을 때 그 문단만 다시 만들어 장 mp3 에 끼우고 JSON·운영자 전달까지 할 때 사용."
---

# 기계 음성 오디오북 — 바뀐 문단만 다시 만들기

운영자는 컴퓨터 작업에 익숙하지 않으니 쉬운 한국어로, 단계별로 알린다.

## 0. 시작
1. 저장소 폴더에서 `sh tools/whatsnew.sh` — 다른 대화 변경·지침(CLAUDE.md) 변경을 먼저 확인하고 바뀐 지침이 있으면 알린다.
2. `docs/books/<ID>.md` 를 읽는다(그 책의 오디오북 결정·남은 일).
3. `content/audiobooks/<ID>.json` 에 `"human": true` 이면 사람 녹음 — **절대 기계 음성으로 덮어쓰지 않는다.**
4. 본문을 고친 커밋을 `git show <커밋> --stat` 로 보고, `content/texts/<ID>.json` 이 바뀌었는지 확인한다.

## 1. 바뀐 장·문단 찾기
```
cp tools/out/audiobook/<ID>/*.txt /tmp/old<ID>/   # 예전 원고 보관
node tools/audiobook_script.mjs <ID>
for f in tools/out/audiobook/<ID>/*.txt; do cmp -s "$f" "/tmp/old<ID>/$(basename "$f")" || echo CHANGED $f; done
```
- 바뀐 장마다 `diff` 로 문단을 본다.
- 운영자가 말한 장만 다시 만든다. 원고 규칙만 바뀌어 소리가 거의 같은 다른 장(띄어쓰기 하나 등)은 그대로 두고 보고만 한다.

## 2. 그 문단만 새로 만들어 끼우기
```
bash -c 'source <TTS 작업 폴더>/env.sh; python tools/audiobook_splice.py <ID> <TTS 작업 폴더>/book<NN> "NN_장 이름"'
```
- 반드시 **bash** 로(`sh` 는 source 가 안 됨).
- 소리 폴더(예: <TTS 작업 폴더>/book01)에 예전 장 mp3·times.json 이 있어야 한다. 먼저 `cp` 로 mp3·times.json 을 /tmp 에 백업해 둔다.
- 도구가 하는 일: 바뀐 문단만 MeloTTS 로 만들고 나머지 문단 소리·쉼은 예전 mp3 그대로, times.json 다시 계산, `content/audiobooks/<ID>.json` 의 그 장 dur·size·sync 만 고치고 `up` 의 그 장은 지움.
- 문단 수가 바뀐 장·이웃 장과 합친 장(`parts`)은 JSON 을 고치지 않고 알린다 → 그때는 `audiobook_publish.py` → `audiobook_merge_short.py` 로 다시 펴낸다.
- cache 폴더가 없거나 16kHz 로 줄인 cache 면 도구가 다시 만든다.
- 오래 걸리면 foreground 로 `timeout 580` 안에서 돌린다(대화가 끝나면 뒤 작업은 몇 분 뒤 멈춤).

## 3. 검수
1. 출력의 '새 문단 N · 전체 · 예전' 수가 맞는지(전체 = 예전).
2. 새 times.json 과 예전을 견주어 바뀐 문단 번호·시작·길이 차이를 본다.
3. 바뀐 문단을 잘라(ffmpeg -ss -to, 16kHz 모노) faster-whisper small(language ko)로 받아 적어 고친 글로 읽는지 확인.
4. `git diff --stat` 으로 JSON 한 줄만 바뀌었는지, 파일 끝 줄바꿈이 예전과 같은지 확인.

## 4. 올리기·전달
```
git add content/audiobooks/<ID>.json && git commit -m "…" && git pull --rebase --autostash && git push && sh tools/whatsnew.sh --mark
```
- 새 장 mp3 하나를 `/tmp/send/NN.mp3` 로 복사해 SendUserFile 로 보낸다.
- 운영자 안내: `/admin/upload/` '🎧 오디오북 올리기' → 책 고르기 → 그 mp3 하나만 올림. 올리기 전까지는 예전 소리가 나온다.
- `docs/books/<ID>.md` 에 한 줄 기록(날짜·장·문단·길이 차이·커밋).

## 보고 (쉬운 말로)
- 무엇을 다시 만들었는지(몇 문단 가운데 몇 문단), 받아 적기 확인 결과, 길이 차이, 올리는 법.
- 고치지 않고 둔 다른 장과 그 까닭.