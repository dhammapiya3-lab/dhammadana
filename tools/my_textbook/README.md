# 한국어 교재 미얀마어판 (미얀마어 화면 /my/textbook/)

작업 순서·원칙 전체: [docs/guides/my-textbook.md](../../docs/guides/my-textbook.md)

- `orig/` — 원서 PDF (영어 설명판, 받은 그대로)
  - `Korean_In_One_Bite.pdf` — Kyuin Kim·Hyunjung Lee, University of Sheffield 2025, CC BY-NC-SA 4.0, https://open.umn.edu/opentextbooks/textbooks/1973
  - `Korean_Through_Folktales.pdf` — KyungAh Yoon, Portland State University Library 2017, CC BY-NC 4.0, https://pdxscholar.library.pdx.edu/pdxopen/11
  - `Beginning_Korean_1.pdf` — 같은 세 저자, University of Iowa 2022, 0과~6과, https://iro.uiowa.edu/esploro/outputs/textbook/Beginning-Korean-1/9984266053302771 (CC BY-NC 4.0). PDF 쪽 = 책 쪽 + 36 (0과는 PDF 7~36 = v~xxxiv)
  - `Beginning_Korean_2.pdf` — Sang-Seok Yoon·Joung-A Park·Jeehae Yoo, University of Iowa 2024, https://iro.uiowa.edu/esploro/outputs/textbook/Beginning-Korean-2/9984572928902771 (doi 10.25820/work.007028). 출처 사이트에는 CC BY-ND 4.0 으로 등록되어 있으나 책 속표지(PDF 3쪽)는 CC BY-NC 4.0 — 운영자 결정(2026-12-19)으로 책 속표지를 따름.
  - 원서 안 사진·그림 일부(One Bite 의 Adobe Stock·Utoimage·Freepik)는 각 저작권자 것 — 번역판에는 넣지 않음.
- 원문 뽑기: `python3 dump_bite.py orig/Korean_In_One_Bite.pdf bite_pages.txt` (대화 화자 아이콘 → @사이몬/@규인/@현정), `python3 dump_folk.py orig/Korean_Through_Folktales.pdf folk_pages.txt`, `python3 dump_bk2.py orig/Beginning_Korean_2.pdf bk2_pages.txt`
- 번역 원고(고칠 곳): `bite_my.md`, `folk_my.md`, `bk1_my.md`(Beginning Korean 1 — 0~6과, 원문 뽑기 dump_bk1.py → bk1_pages.txt), `bk2_my.md`(Beginning Korean 2 — 7~12과, 그림·만화·사진·소리는 넣지 않고 낱말마다 미얀마어 뜻을 더함)
- 만들기: `python3 build.py bite_my.md "out/Korean in One Bite - Myanmar"` → HTML·TXT·DOCX·PDF·JSON. JSON 은 content/my-textbooks/, PDF·DOCX·TXT 는 public/my-textbook/ 로 복사.
- 검사: `python3 verify.py` (이 폴더에서 — 번역본의 한국어가 원서 그대로인지 대조), `colloq.py` 는 문어→구어 바꾸기 규칙(설명 부분에는 쓰지 않음, Tip 부분에만 썼음).

- 링크 목록: `links_bk.tsv` — 1·2권 원서의 SoundCloud·YouTube 링크 171곳(쪽·종류·주소), 2026-12-19 에 158개 모두 재생 확인. 역방향 대조(원서 한국어 → 원고): `python3 revcheck.py bk1_my.md bk1_pages.txt 4`, 원고 → 원서: `python3 verify.py bk1` (bk2 도 같음)