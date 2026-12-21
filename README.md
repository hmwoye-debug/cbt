만점각 🎯 · 산업안전산업기사 필기 기출 실전 모의고사

- 포털: https://manjeomgak.com/
- 회차 바로 열기: https://manjeomgak.com/?exam=YYYYMMDD (예: ?exam=20200822)
- 수록: 56회차 중 45회차(2002-03-10 ~ 2020-08-22, 4,500문항). 2017~2020년 10회차와 2005-09-04(복원중)는 원본 자료 사이트의 일일 다운로드 한도로 미수집.
- 구조: exams/{YYYYMMDD}/questions.js + exams/{YYYYMMDD}/assets/*.png (다른 종목은 exams/{종목코드}/...)

## 빌드 스크립트 (회차를 추가·수정한 뒤 실행)

- `python3 gen_sitemap.py` — `sitemap.xml` 갱신에 이어 `search-index.json`(문제 키워드 검색 인덱스)도 다시 만든다.
  매일 04:10 `🎓 최강자격증 전종목 모의고사 자동 구축` 예약이 이 스크립트를 실행하므로 새 회차도 함께 반영된다.
- `python3 gen_search_index.py` — 검색 인덱스만 따로 다시 만들 때.
  `exams/index.js`·`exams/{종목}/index.js` 에서 `available` 회차를 index.html 의 allExams() 와 같은 순서로 읽어,
  각 회차 `questions.js` 의 발문(q)·보기(o)·해설(e)·참고(m)를 단어 토큰으로 색인한다.
- 생성한 `sitemap.xml`·`search-index.json` 을 커밋·푸시해야 라이브(manjeomgak.com)에 반영된다.

## 문제 키워드 검색 인덱스 (`search-index.json`)

- 통합 검색의 문제 영역과 🔎 문제 키워드 검색 도구가 이 파일 하나만 받아 찾는다
  (예전: 318개 회차 questions.js 순차 fetch → 15~30초 이상. 지금: 인덱스 1회 + 결과에 뜬 회차의 questions.js만).
- 형식: `{v, generated, n, occ, exams:[[date,subj,count],...], vocab, postings}`
  - `vocab`: 토큰을 사전순으로 늘어놓고 앞 토큰과의 공통 접두 길이를 첫 글자 `'A'+길이` 로 적은 front-coding(한 줄에 토큰 하나).
    토큰은 소문자로 바꾼 글을 공백으로 나눈 낱말에서 앞뒤의 기호(`[0-9a-z가-힣%/+-]` 가 아닌 문자)를 뗀 것.
  - `postings`: 각 토큰이 나오는 문항 번호(qid, exams 순서로 0부터)의 delta 를 varint 로 이어 붙이고 0 으로 토큰을 끝낸 base64.
- 검색 방식: 띄어쓰기 없는 검색어는 토큰 부분문자열로 기존과 같은 기준(발문·보기·해설·참고 전체 부분문자열)으로 찾고,
  띄어쓰기가 있는 검색어는 모든 낱말이 든 후보 회차만 골라 그 회차 questions.js 로 정확한 구문(scanExam)을 확인한다.
- 새 회차를 추가하면 위 빌드 스크립트를 실행해 `search-index.json` 도 함께 커밋해야 검색에 잡힌다.
- 인덱스 파일을 못 받으면 index.html 은 예전 방식(회차별 순차 fetch)으로 자동 대체한다.
