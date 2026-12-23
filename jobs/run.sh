set -e
# 도구 설치가 실패해도 그림 만들기는 계속한다 (2026-11-11, 시간 제한)
# 한글 그림 만들기 → R2 올리기 (ko/ 에 번역이 있는 이야기 중 jobs/render.txt 에 적은 것)
rm -rf out
while read book story; do
  [ -n "$book" ] && python3 pipeline/render.py "$book" "$story" --src cache/orig --out out/img
done < <(python3 - <<'PY'
import glob, json, os
# 번역이 있는데 아직 안 올렸거나, 번역 파일이 올린 뒤에 바뀐 이야기
done = json.load(open("data/rendered.json")) if os.path.exists("data/rendered.json") else {}
stamp = json.load(open("data/rendered_stamp.json")) if os.path.exists("data/rendered_stamp.json") else {}
for f in sorted(glob.glob("ko/*/*.json")):
    key = f[3:-5]; book, story = key.split("/")
    ver = (json.load(open("data/render_ver.json")) if os.path.exists("data/render_ver.json") else {}).get(key, (json.load(open("data/render_ver.json")) if os.path.exists("data/render_ver.json") else {}).get(book, ""))
    h = __import__("hashlib").md5(open(f, "rb").read() + ver.encode()).hexdigest()  # render_ver: 책 전체를 다시 그릴 때 올림
    if key not in done or stamp.get(key) != h:
        print(book, story)
PY
)
# 자동 검수 보고서 + 검수용 800px 한글 그림을 storybooks-qa 가지에 (Claude 가 눈으로 확인)
python3 - <<'PY'
import json, os, collections
rows = [json.loads(l) for l in open("out/img/qa.jsonl", encoding="utf-8")] if os.path.exists("out/img/qa.jsonl") else []
os.makedirs("reports", exist_ok=True)
with open("reports/qa.md", "w", encoding="utf-8") as f:
    f.write(f"# 자동 검수 결과\n\n이번에 만든 그림 중 문제 의심 {len(rows)}곳\n\n")
    for r in rows:
        f.write(f"- {r['key']} {r['pic']:02d}번 그림, 상자 {r['box']} [{r['kind']}] {r['msg']}\n")
print("자동 검수: 문제 의심", len(rows), "곳")
PY
rm -f out/img/qa.jsonl
rm -rf /tmp/qa && git clone -q --depth 1 -b storybooks-qa "https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}" /tmp/qa 2>/dev/null || (mkdir -p /tmp/qa && cd /tmp/qa && git init -q -b storybooks-qa)
for d in out/img/*/*; do [ -d "$d/s" ] || continue; k=${d#out/img/}; rm -rf "/tmp/qa/$k"; mkdir -p "/tmp/qa/$k"; cp "$d"/s/*.jpg "/tmp/qa/$k/"; done
cp reports/qa.md /tmp/qa/qa.md
(cd /tmp/qa && git add -A && git -c user.name=storybooks-bot -c user.email=actions@users.noreply.github.com commit -qm "검수용 한글 그림 [skip ci]" && git push -q -f "https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}" storybooks-qa) || true
timeout 300 python3 pipeline/covers.py || echo "표지 받기 실패 — 다음 작업 때 다시"   # 새 책의 빠진 표지만 받음 (2026-12-24)
python3 pipeline/upload_r2.py
python3 pipeline/new_books.py   # 새로 그린 그림책 (new/) — 바뀐 이야기만
# 공개 주소로 잘 보이는지 확인
first=$(ls -d out/img/*/* 2>/dev/null | head -1 | sed 's#out/img/##')
curl -s -o /dev/null -w "공개 주소 확인: %{http_code} %{size_download}바이트\n" "https://files.dhammadana.kr/storybooks/$first/big/01.jpg"
rm -rf out
# 그림책 사이트에 '한글판 준비된 이야기' 목록 반영
git clone -q --depth 1 -b storybooks "https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}" /tmp/site
git -C /tmp/site config user.name storybooks-bot; git -C /tmp/site config user.email actions@users.noreply.github.com  # 겹쳐서 다시 받아 올릴 때(rebase)에도 이름이 필요함
# stamp.json: 이야기마다 그림 판 번호 — 그림을 다시 만들면 주소(?v=)가 바뀌어 예전 그림이 기기·CDN 에 남지 않음
python3 -c "import json;d=json.load(open('data/rendered_stamp.json'));json.dump({k:v[:8] for k,v in d.items()},open('/tmp/stamp.json','w'),indent=0)"
# 내려받기 파일 (이야기 PDF·ZIP, 책 PDF·ZIP) — 그림이 바뀐 이야기와 그 책만 다시 만듦 → dl.json
cp /tmp/site/storybooks/data/dl.json /tmp/dl_before.json 2>/dev/null || echo '{}' > /tmp/dl_before.json
python3 pipeline/bundles.py /tmp/site || echo '내려받기 파일 만들기 실패 — 다음 작업 때 다시'
cp /tmp/site/storybooks/data/texts.json /tmp/texts_before.json 2>/dev/null || echo '{}' > /tmp/texts_before.json
python3 pipeline/texts.py /tmp/site || echo '글로 보기 글 모으기 실패'
if ! cmp -s /tmp/texts_before.json /tmp/site/storybooks/data/texts.json || ! cmp -s data/rendered.json /tmp/site/storybooks/data/ready.json || ! cmp -s /tmp/stamp.json /tmp/site/storybooks/data/stamp.json || ! cmp -s /tmp/dl_before.json /tmp/site/storybooks/data/dl.json; then
  cp data/rendered.json /tmp/site/storybooks/data/ready.json
  cp /tmp/stamp.json /tmp/site/storybooks/data/stamp.json
  cd /tmp/site && git add storybooks/data && git -c user.name=storybooks-bot -c user.email=actions@users.noreply.github.com commit -qm "그림책: 한글판 이야기 목록·그림 판·내려받기 파일 갱신" && (git push -q || (git pull -q --rebase && git push -q) || (sleep 20 && git pull -q --rebase && git push -q)) && cd - >/dev/null
fi
# 다음 책 글 상자 읽기 + 번역용 800px 미리보기 (jobs/next_books.txt 에 적은 책, 이미 읽은 이야기는 건너뜀)
if [ -s jobs/next_books.txt ] || [ -s jobs/review_stories.txt ]; then
  mkdir -p review
  for b in $(cat jobs/next_books.txt 2>/dev/null); do
    python3 pipeline/fetch_ocr.py "$b" | tail -1
    python3 pipeline/preview.py "$b" | tail -1
  done
  # 검수 대화용: 이미 만든 책의 몇 이야기만 원본 미리보기 (한 줄에 "책 이야기.htm …")
  if [ -s jobs/review_stories.txt ]; then
    while read -r b rest; do [ -n "$b" ] && python3 pipeline/preview.py "$b" $rest | tail -1; done < jobs/review_stories.txt
  fi
  cd review && git init -q -b storybooks-review && git add -A && git -c user.name=storybooks-bot -c user.email=actions@users.noreply.github.com commit -qm "번역용 미리보기 [skip ci]"
  git push -q -f "https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}" storybooks-review
  cd .. && rm -rf review
fi
