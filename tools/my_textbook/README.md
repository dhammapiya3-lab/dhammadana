# 한국어 교재 미얀마어판 (미얀마어 화면 /my/textbook/)

작업 순서·원칙 전체: [docs/guides/my-textbook.md](../../docs/guides/my-textbook.md)

- `orig/` — 원서 PDF (영어 설명판, 받은 그대로)
  - `Korean_In_One_Bite.pdf` — Kyuin Kim·Hyunjung Lee, University of Sheffield 2025, CC BY-NC-SA 4.0, https://open.umn.edu/opentextbooks/textbooks/1973
  - `Korean_Through_Folktales.pdf` — KyungAh Yoon, Portland State University Library 2017, CC BY-NC 4.0, https://pdxscholar.library.pdx.edu/pdxopen/11
  - 원서 안 사진·그림 일부(One Bite 의 Adobe Stock·Utoimage·Freepik)는 각 저작권자 것 — 번역판에는 넣지 않음.
- 원문 뽑기: `python3 dump_bite.py orig/Korean_In_One_Bite.pdf bite_pages.txt` (대화 화자 아이콘 → @사이몬/@규인/@현정), `python3 dump_folk.py orig/Korean_Through_Folktales.pdf folk_pages.txt`
- 번역 원고(고칠 곳): `bite_my.md`, `folk_my.md`
- 만들기: `python3 build.py bite_my.md "out/Korean in One Bite - Myanmar"` → HTML·TXT·DOCX·PDF·JSON. JSON 은 content/my-textbooks/, PDF·DOCX·TXT 는 public/my-textbook/ 로 복사.
- 검사: `python3 verify.py` (이 폴더에서 — 번역본의 한국어가 원서 그대로인지 대조), `colloq.py` 는 문어→구어 바꾸기 규칙(설명 부분에는 쓰지 않음, Tip 부분에만 썼음).
