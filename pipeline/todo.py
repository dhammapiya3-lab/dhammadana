"""그릴 이야기 목록: 번역이 있는데 아직 안 올렸거나, 번역 파일이 올린 뒤에 바뀐 이야기. 한 줄에 "책 이야기".
python3 pipeline/todo.py            → 목록
python3 pipeline/todo.py --left     → 남은 일이 있으면 yes, 없으면 no (그림 또는 내려받기 파일)"""
import glob, hashlib, json, os, sys


def rd(p):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def todo():
    done, stamp, rv = rd("data/rendered.json"), rd("data/rendered_stamp.json"), rd("data/render_ver.json")
    out = []
    for f in sorted(glob.glob("ko/*/*.json")):
        key = f[3:-5]
        ver = rv.get(key, rv.get(key.split("/")[0], ""))  # render_ver: 책 전체를 다시 그릴 때 올림
        h = hashlib.md5(open(f, "rb").read() + ver.encode()).hexdigest()
        if key not in done or stamp.get(key) != h:
            out.append(key)
    return out


if __name__ == "__main__":
    t = todo()
    if "--left" in sys.argv:
        done, stamp, b = rd("data/rendered.json"), rd("data/rendered_stamp.json"), rd("data/bundles.json")
        dl = [k for k in done if b.get(k) != stamp.get(k)]
        print(f"남은 이야기 {len(t)}편, 내려받기 파일 {len(dl)}편", file=sys.stderr)
        print("yes" if t or dl else "no")
    else:
        for k in t:
            print(*k.split("/"))
