set -e
# 순서 (운영자 요청, 2026-12-24): ① 새로 그린 그림책(new/)을 맨 먼저 사이트에 → ② 번역 그림을 BATCH 편씩 나누어 만들고
# 묶음마다 사이트에 내고 기록을 저장 → ③ 내려받기 파일 → ④ 다음 책 미리보기.
# 제한 시간(340분) 전에 스스로 멈추고, 남은 것은 다음 차례(storybooks.yml 의 turn)가 이어서 한다.
START=$(date +%s)
BATCH=${BATCH:-30}                               # 한 묶음 편수
RENDER_END=$((START + ${RENDER_MIN:-200} * 60))  # 이 뒤로는 새 이야기를 그리지 않음
export BUNDLES_END=$((START + ${BUNDLES_MIN:-275} * 60))  # 이 뒤로는 새 책의 내려받기 파일을 만들지 않음
REPO="https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}"
rm -rf out /tmp/site /tmp/qa /tmp/qa_all.jsonl
python3 pipeline/save_progress.py --start

# 그림책 사이트(storybooks 가지)를 새로 받음
fresh_site() {
  rm -rf /tmp/site
  git clone -q --depth 1 -b storybooks "$REPO" /tmp/site
  git -C /tmp/site config user.name storybooks-bot; git -C /tmp/site config user.email actions@users.noreply.github.com
}
# /tmp/site 에서 바뀐 자료를 올림 — 다른 대화와 부딪치면 다시 받아 올리기 (바뀐 것이 없으면 아무것도 안 함)
push_site() {
  # stamp.json: 이야기마다 그림 판 번호 — 그림을 다시 만들면 주소(?v=)가 바뀌어 예전 그림이 기기·CDN 에 남지 않음
  python3 -c "import json;d=json.load(open('data/rendered_stamp.json'));json.dump({k:v[:8] for k,v in d.items()},open('/tmp/site/storybooks/data/stamp.json','w'),indent=0)"
  cp data/rendered.json /tmp/site/storybooks/data/ready.json
  python3 pipeline/texts.py /tmp/site || echo '글로 보기 글 모으기 실패'
  git -C /tmp/site add storybooks/data
  if git -C /tmp/site diff --cached --quiet; then echo "사이트: 바뀐 것 없음"; return 0; fi
  git -C /tmp/site commit -qm "그림책: 한글판 이야기 목록·그림 판·내려받기 파일 갱신"
  local i
  for i in 1 2 3 4 5 6; do
    if git -C /tmp/site push -q; then echo "사이트에 냄 (${i}번째)"; return 0; fi
    sleep $((i * 3))
    git -C /tmp/site pull -q --rebase -X theirs || git -C /tmp/site rebase --abort || true
  done
  echo "사이트에 내지 못함 — 다음 묶음에서 다시"
}
# 자동 검수 보고서 + 검수용 800px 한글 그림을 storybooks-qa 가지에 (Claude 가 눈으로 확인)
push_qa() {
  [ -f out/img/qa.jsonl ] && cat out/img/qa.jsonl >> /tmp/qa_all.jsonl
  rm -f out/img/qa.jsonl
  python3 - <<'PY'
import json, os
p = "/tmp/qa_all.jsonl"
rows = [json.loads(l) for l in open(p, encoding="utf-8")] if os.path.exists(p) else []
os.makedirs("reports", exist_ok=True)
with open("reports/qa.md", "w", encoding="utf-8") as f:
    f.write(f"# 자동 검수 결과\n\n이번에 만든 그림 중 문제 의심 {len(rows)}곳\n\n")
    for r in rows:
        f.write(f"- {r['key']} {r['pic']:02d}번 그림, 상자 {r['box']} [{r['kind']}] {r['msg']}\n")
print("자동 검수: 문제 의심", len(rows), "곳 (이번 작업에서 지금까지)")
PY
  rm -rf /tmp/qa
  git clone -q --depth 1 -b storybooks-qa "$REPO" /tmp/qa 2>/dev/null || (mkdir -p /tmp/qa && cd /tmp/qa && git init -q -b storybooks-qa)
  local d k
  for d in out/img/*/*; do [ -d "$d/s" ] || continue; k=${d#out/img/}; rm -rf "/tmp/qa/$k"; mkdir -p "/tmp/qa/$k"; cp "$d"/s/*.jpg "/tmp/qa/$k/"; done
  cp reports/qa.md /tmp/qa/qa.md
  (cd /tmp/qa && git add -A && git -c user.name=storybooks-bot -c user.email=actions@users.noreply.github.com commit -qm "검수용 한글 그림 [skip ci]" && git push -q -f "$REPO" storybooks-qa) || true
}

# 운영자가 직접 받아 준 원본 그림(storybooks-orig 가지, 2026-12-26 반떼 지)을 보관함에 넣음 — 원작 사이트가 확인 화면을 보내는 책은 여기서만 받음
rm -rf /tmp/orig
if git clone -q --depth 1 -b storybooks-orig "$REPO" /tmp/orig 2>/dev/null; then
  rm -rf /tmp/orig/.git; mkdir -p cache/orig; cp -r /tmp/orig/. cache/orig/; echo "받아 둔 원본 $(find /tmp/orig -name '*.jpg' | wc -l)장을 보관함에 넣음"; rm -rf /tmp/orig
fi

# ① 새로 그린 그림책 (new/) — 바뀐 이야기만. 표지도 함께
timeout 300 python3 pipeline/covers.py || echo "표지 받기 실패 — 다음 작업 때 다시"   # 새 책의 빠진 표지만 받음 (2026-12-24)
python3 pipeline/new_books.py
python3 pipeline/upload_r2.py   # 이때는 그린 그림이 없으므로 표지만 올라감
fresh_site; push_site
python3 pipeline/save_progress.py "작업 기록: 새로 그린 그림책"

# ② 번역 그림: ko/ 에 번역이 있는데 아직 안 올렸거나 번역이 바뀐 이야기
python3 pipeline/todo.py > /tmp/todo.txt
total=$(wc -l < /tmp/todo.txt); echo "그릴 이야기 ${total}편, ${BATCH}편씩"
made=0; failed=0
while [ "$made" -lt "$total" ] && [ "$(date +%s)" -lt "$RENDER_END" ]; do
  rm -rf out
  while read -r book story <&3; do
    [ "$(date +%s)" -lt "$RENDER_END" ] || break
    made=$((made + 1))
    # 한 편이 잘못돼도 나머지는 계속. 만들다 만 그림은 올리지 않게 지움
    if ! python3 pipeline/render.py "$book" "$story" --src cache/orig --out out/img; then
      echo "::warning::그리기 실패 — $book/$story"; rm -rf "out/img/$book/$story"; failed=$((failed + 1))
    fi
  done 3< <(tail -n +$((made + 1)) /tmp/todo.txt | head -n "$BATCH")
  push_qa
  python3 pipeline/upload_r2.py
  # 공개 주소로 잘 보이는지 확인
  first=$(ls -d out/img/*/* 2>/dev/null | head -1 | sed 's#out/img/##')
  [ -z "$first" ] || curl -s -o /dev/null -w "공개 주소 확인: %{http_code} %{size_download}바이트\n" "https://files.dhammadana.kr/storybooks/$first/big/01.jpg" || true
  fresh_site; push_site
  python3 pipeline/save_progress.py "작업 기록: 그림 ${made}/${total}편"
  echo "== 묶음 끝: ${made}/${total}편, $(( ($(date +%s) - START) / 60 ))분 지남"
done
rm -rf out

# ③ 내려받기 파일 (이야기 PDF·ZIP, 책 PDF·ZIP) — 그림이 바뀐 이야기와 그 책만 다시 만듦 → dl.json
fresh_site
python3 pipeline/bundles.py /tmp/site || echo '내려받기 파일 만들기 실패 — 다음 작업 때 다시'
push_site
python3 pipeline/save_progress.py "작업 기록: 내려받기 파일"
echo "== 내려받기 파일 끝: $(( ($(date +%s) - START) / 60 ))분 지남. 그리기 실패 ${failed}편"

# ④ 이어서 하는 차례(turn 2·3)에서는 미리보기를 다시 만들지 않음
[ "${TURN:-1}" = 1 ] || exit 0
# 다음 책 글 상자 읽기 + 번역용 800px 미리보기 (jobs/next_books.txt 에 적은 책, 이미 읽은 이야기는 건너뜀)
if [ -s jobs/next_books.txt ] || [ -s jobs/review_stories.txt ]; then
  mkdir -p review
  # 시간 제한(PREVIEW_MIN, 기본 30분): 원작 사이트가 그림을 늦게 주면 여기서 몇 시간씩 걸려 다음 작업의 줄을 막았음 (운영자 요청, 2027-01-02).
  # 시간이 넘으면 만들다 만 미리보기는 올리지 않음 — storybooks-review 가지는 앞의 것이 그대로 남음. 받아 둔 원본은 보관함에 남아 다음에는 더 빨라짐
  cat > /tmp/preview.sh <<'PV'
  for b in $(cat jobs/next_books.txt 2>/dev/null); do
    python3 pipeline/fetch_ocr.py "$b" | tail -1
    python3 pipeline/preview.py "$b" | tail -1
  done
  # 검수 대화용: 이미 만든 책의 몇 이야기만 원본 미리보기 (한 줄에 "책 이야기.htm …")
  if [ -s jobs/review_stories.txt ]; then
    while read -r b rest; do [ -n "$b" ] && python3 pipeline/preview.py "$b" $rest | tail -1; done < jobs/review_stories.txt
  fi
  exit 0
PV
  if ! timeout "${PREVIEW_MIN:-30}m" bash /tmp/preview.sh; then
    echo "::warning::미리보기가 시간 안에 끝나지 않아 이번에는 건너뜀"; rm -rf review; exit 0
  fi
  cd review && git init -q -b storybooks-review && git add -A && git -c user.name=storybooks-bot -c user.email=actions@users.noreply.github.com commit -qm "번역용 미리보기 [skip ci]"
  git push -q -f "https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}" storybooks-review
  cd .. && rm -rf review
fi
