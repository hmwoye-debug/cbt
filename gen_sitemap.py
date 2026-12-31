#!/usr/bin/env python3
"""정적 콘텐츠 페이지 중심으로 sitemap.xml을 생성한다.

- 홈(https://manjeomgak.com/) — 최우선순위(1.0)
- 정적 안내 페이지(about·contact·privacy·terms) — 0.8~0.9
- 시험 가이드(/guide/) 목록과 개별 가이드 글 전체 — 0.8~0.9
- 종목별 허브(?subject={코드}, 산업안전산업기사는 san) — 0.8
- 개별 회차 화면(?exam=)은 본문이 JS로만 그려지는 얇은 URL이라 sitemap에서 제외한다.
  (회차 페이지 파일과 주소 자체는 그대로 두고, 홈·종목 허브에서 연결된다.)
- lastmod 는 모든 URL 공통으로 실제 수정일(오늘, KST).
"""
import json
import os
import sys
from datetime import datetime, timezone, timedelta

sys.dont_write_bytecode = True   # gen_search_index import 시 __pycache__ 를 남기지 않는다

BASE = "https://manjeomgak.com/"
HERE = os.path.dirname(os.path.abspath(__file__))
EXAMS_DIR = os.path.join(HERE, "exams")
INDEX_JS = os.path.join(EXAMS_DIR, "index.js")
GUIDE_DIR = os.path.join(HERE, "guide")
OUT = os.path.join(HERE, "sitemap.xml")

# 정적 콘텐츠 페이지: (파일명, 우선순위, 변경 빈도)
STATIC_PAGES = [
    ("about.html", "0.9", "monthly"),
    ("contact.html", "0.8", "monthly"),
    ("privacy.html", "0.8", "monthly"),
    ("terms.html", "0.8", "monthly"),
]


def today_kst():
    """실제 수정일 — 서버 시간대와 무관하게 한국 날짜(UTC+9)로 오늘 날짜를 구한다."""
    return datetime.now(timezone(timedelta(hours=9))).date().isoformat()


def load_exams(path=INDEX_JS):
    src = open(path, encoding="utf-8").read()
    start = src.index("[")
    end = src.rindex("]") + 1
    return json.loads(src[start:end])


def subject_codes():
    """exams/ 아래 종목 폴더(예: c1, sm, iz…) 목록. 산업안전산업기사는 최상위(exams/index.js)라 코드 "san"."""
    out = []
    for name in sorted(os.listdir(EXAMS_DIR)):
        p = os.path.join(EXAMS_DIR, name, "index.js")
        if os.path.isdir(os.path.join(EXAMS_DIR, name)) and os.path.exists(p):
            out.append(name)
    return out


def url_block(loc, lastmod, changefreq, priority):
    return [
        "  <url>",
        f"    <loc>{loc}</loc>",
        f"    <lastmod>{lastmod}</lastmod>",
        f"    <changefreq>{changefreq}</changefreq>",
        f"    <priority>{priority}</priority>",
        "  </url>",
    ]


def main():
    lastmod = today_kst()
    exams = [e for e in load_exams() if e.get("available")]

    rows = []

    # 1) 홈
    rows += url_block(BASE, lastmod, "daily", "1.0")

    # 2) 정적 안내 페이지 (독립 URL 정책 페이지)
    for name, prio, freq in STATIC_PAGES:
        rows += url_block(BASE + name, lastmod, freq, prio)

    # 3) 시험 가이드 (/guide/) — 목록 + 개별 글 전체
    rows += url_block(BASE + "guide/", lastmod, "weekly", "0.9")
    guide_pages = []
    if os.path.isdir(GUIDE_DIR):
        guide_pages = sorted(f for f in os.listdir(GUIDE_DIR) if f.endswith(".html") and f != "index.html")
    for name in guide_pages:
        rows += url_block(BASE + "guide/" + name, lastmod, "monthly", "0.8")

    # 4) 종목 허브(?subject=) — 산업안전산업기사(기본 종목)는 san
    hubs = 0
    if exams:
        rows += url_block(BASE + "?subject=san", lastmod, "weekly", "0.8")
        hubs += 1
    for subj in subject_codes():
        year_exams = [e for e in load_exams(os.path.join(EXAMS_DIR, subj, "index.js")) if e.get("available")]
        if year_exams:
            rows += url_block(f"{BASE}?subject={subj}", lastmod, "weekly", "0.8")
            hubs += 1

    # 5) 개별 회차(?exam=)는 얇은 JS 전용 URL이라 sitemap에서 제외한다.
    xml = "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        *rows,
        "</urlset>",
        "",
    ])
    with open(OUT, "w", encoding="utf-8") as fp:
        fp.write(xml)
    total = 1 + len(STATIC_PAGES) + 1 + len(guide_pages) + hubs
    print(f"sitemap.xml: {total} URLs (home=1, static={len(STATIC_PAGES)}, guide={1 + len(guide_pages)}, "
          f"subject hubs={hubs}; individual exam URLs omitted, lastmod={lastmod})")

    # 문제 키워드 검색 인덱스도 이어서 갱신한다 (04:10 자동 구축이 이 스크립트를 실행하므로 새 회차까지 자동 반영).
    # 인덱스만 다시 만들 때는 python3 gen_search_index.py 를 따로 실행하면 된다.
    if "--skip-search-index" not in sys.argv:
        try:
            import gen_search_index
            gen_search_index.build()
        except Exception as e:
            raise SystemExit(f"search-index.json 생성 실패: {e}")


if __name__ == "__main__":
    main()
