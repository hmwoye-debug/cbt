#!/usr/bin/env python3
"""exams/index.js 등을 읽어 sitemap.xml을 생성한다.

- 홈(https://manjeomgak.com/)과 정적 안내 페이지(about·terms·privacy·contact)
- 종목 화면: ?subject={코드} (산업안전산업기사는 기본 종목이라 san)
- 회차 화면: available: true 인 회차만 ?exam={날짜} (&subject={코드})
- lastmod 는 모든 URL 공통으로 **실제 수정일(오늘, KST)** — 자체 출제 회차 날짜(2026-12-17~31)처럼
  미래 날짜를 lastmod 로 쓰지 않는다. 회차 날짜(?exam=) 자체는 그대로 둔다.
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

STATIC_PAGES = [
    ("about.html", "0.6", "monthly"),
    ("terms.html", "0.4", "monthly"),
    ("privacy.html", "0.4", "monthly"),
    ("contact.html", "0.4", "monthly"),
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
    """exams/ 아래 종목 폴더(예: c1, sm, iz…) 목록. 산업안전산업기사는 최상위(exams/index.js)라 코드 ""."""
    out = []
    for name in sorted(os.listdir(EXAMS_DIR)):
        p = os.path.join(EXAMS_DIR, name, "index.js")
        if os.path.isdir(os.path.join(EXAMS_DIR, name)) and os.path.exists(p):
            out.append(name)
    return out


def load_other_subjects():
    """다른 종목(컴활 1급·공기업 NCS 등) 회차 목록. 없으면 빈 목록."""
    out = []
    for subj in subject_codes():
        for e in load_exams(os.path.join(EXAMS_DIR, subj, "index.js")):
            if e.get("available"):
                e["subj"] = subj
                out.append(e)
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
    others = load_other_subjects()

    rows = []

    # 1) 홈
    rows += url_block(BASE, lastmod, "daily", "1.0")

    # 2) 정적 안내 페이지 (독립 URL 정책 페이지)
    for name, prio, freq in STATIC_PAGES:
        rows += url_block(BASE + name, lastmod, freq, prio)

    # 2-1) 시험 가이드 (/guide/) — 목록 + 개별 글
    rows += url_block(BASE + "guide/", lastmod, "weekly", "0.8")
    guide_pages = []
    if os.path.isdir(GUIDE_DIR):
        guide_pages = sorted(f for f in os.listdir(GUIDE_DIR) if f.endswith(".html") and f != "index.html")
    for name in guide_pages:
        rows += url_block(BASE + "guide/" + name, lastmod, "monthly", "0.7")

    # 3) 종목 화면 (?subject=)
    rows += url_block(BASE + "?subject=san", lastmod, "weekly", "0.9")
    for subj in subject_codes():
        if any(e["subj"] == subj for e in others):
            rows += url_block(f"{BASE}?subject={subj}", lastmod, "weekly", "0.9")

    # 4) 회차 화면 (?exam=) — 산업안전산업기사(기본 종목)는 subject 없이
    for e in sorted(exams, key=lambda x: x["date"], reverse=True):
        rows += url_block(f"{BASE}?exam={e['date']}", lastmod, "monthly", "0.8")
    for e in sorted(others, key=lambda x: x["date"], reverse=True):
        rows += url_block(f"{BASE}?exam={e['date']}&amp;subject={e['subj']}", lastmod, "monthly", "0.7")

    xml = "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        *rows,
        "</urlset>",
        "",
    ])
    with open(OUT, "w", encoding="utf-8") as fp:
        fp.write(xml)
    total = 1 + len(STATIC_PAGES) + 1 + len(guide_pages) + 1 + len({e["subj"] for e in others}) + len(exams) + len(others)
    print(f"sitemap.xml: {total} URLs (exams available={len(exams)}, other subjects={len(others)}, "
          f"guide={1 + len(guide_pages)}, lastmod={lastmod})")

    # 문제 키워드 검색 인덱스도 이어서 갱신한다 (04:10 자동 구축이 이 스크립트를 실행하므로 새 회차까지 자동 반영).
    # 인덱스만 다시 만들 때는 python3 gen_search_index.py 를 따로 실행하면 된다.
    try:
        import gen_search_index
        gen_search_index.build()
    except Exception as e:
        raise SystemExit(f"search-index.json 생성 실패: {e}")


if __name__ == "__main__":
    main()
