"""작업 도중 '여기까지 했음' 기록(data/rendered.json·rendered_stamp.json·bundles.json)을 storybooks-src 에 바로 저장.
작업이 중간에 끊기거나 마지막 저장이 실패해도 다음 작업이 같은 이야기를 또 그리지 않게 (운영자 요청, 2026-12-24).
내가 바꾼 칸만 가장 최근 판에 얹으므로, 그사이 다른 대화가 올린 것은 그대로 남는다.
python3 pipeline/save_progress.py --start   (작업을 시작할 때 한 번: 비교할 판을 적어 둠)
python3 pipeline/save_progress.py "메시지"
저장하지 못해도 작업은 계속한다 (다음 묶음이나 '결과 저장'에서 다시 함)."""
import json, os, shutil, subprocess, sys, time

FILES = {"data/rendered.json": dict(ensure_ascii=False, indent=1, sort_keys=True),
         "data/rendered_stamp.json": dict(indent=1, sort_keys=True),
         "data/bundles.json": dict(indent=1, sort_keys=True)}
BASE = os.environ.get("SB_BASE", "/tmp/sb_base")
BRANCH = "storybooks-src"


def git(*a, inp=None, env=None):
    return subprocess.run(["git", *a], input=inp, capture_output=True, check=True, env={**os.environ, **(env or {})}).stdout.decode().strip()


def rd(p):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def merge(base, mine, theirs):
    out = dict(theirs)
    for k in base.keys() | mine.keys():
        if base.get(k) != mine.get(k):
            if k in mine: out[k] = mine[k]
            else: out.pop(k, None)
    return out


def snap():
    os.makedirs(BASE, exist_ok=True)
    for f in FILES:
        if os.path.exists(f): shutil.copyfile(f, os.path.join(BASE, os.path.basename(f)))


def keep(merged):  # 합친 판을 작업 폴더에도 적음 — 맨 끝 '결과 저장'이 다른 대화의 기록을 덮어쓰지 않게
    for f, t in merged.items():
        open(f, "w", encoding="utf-8").write(t)
    snap()


def save(msg):
    ix = {"GIT_INDEX_FILE": os.path.abspath(os.path.join(BASE, "index"))}
    for i in range(1, 9):
        try:
            git("fetch", "-q", "origin", BRANCH)
            tip = git("rev-parse", "FETCH_HEAD")
            git("read-tree", tip, env=ix)
            merged = {}
            for f, fmt in FILES.items():
                try: theirs = json.loads(git("show", f"{tip}:{f}"))
                except subprocess.CalledProcessError: theirs = {}
                new = merge(rd(os.path.join(BASE, os.path.basename(f))), rd(f), theirs)
                merged[f] = json.dumps(new, **fmt)
                if new == theirs: continue
                blob = git("hash-object", "-w", "--stdin", inp=merged[f].encode())
                git("update-index", "--add", "--cacheinfo", f"100644,{blob},{f}", env=ix)
            tree = git("write-tree", env=ix)
            if tree == git("rev-parse", tip + "^{tree}"):
                keep(merged); print("도중 저장: 바뀐 것 없음"); return
            c = git("commit-tree", tree, "-p", tip, "-m", msg + " [skip ci]")
            git("push", "-q", "origin", f"{c}:refs/heads/{BRANCH}")
            keep(merged); print(f"도중 저장함 ({i}번째): {msg}"); return
        except subprocess.CalledProcessError as e:
            print(f"도중 저장이 부딪침 ({i}번째):", e.stderr.decode()[-200:].strip())
            time.sleep(float(os.environ.get("SB_WAIT", 3)) * i)
    print("도중 저장 못 함 — 계속하고 다음에 다시 저장")


if __name__ == "__main__":
    snap() if sys.argv[1] == "--start" else save(sys.argv[1])
