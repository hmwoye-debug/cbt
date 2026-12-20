#!/usr/bin/env python3
"""exam/index.js를 읽어 sitemap.xml을 생성한다.

- 홈(https://manjeomgak.com/)은 항상 포함
- available: true 인 회차만 ?exam={date} 형식으로 포함
"""
import json
import os
from datetime import date

BASE = "https://manjeomgak.com/"
HERE = os.path.dirname(os.path.abspath(__file__))
INDEX_JS = os.path.join(HERE, "exams", "index.js")
OUT = os.path.join(HERE, "sitemap.xml")


def load_exams(path=INDEX_JS):
    src = open(path, encoding="utf-8").read()
    start = src.index("[")
    end = src.rindex("]") + 1
    return json.loads(src[start:end])


def load_other_subjects():
    """다른 종목(컴활 1급·공기업 NCS 등) 회차 목록. 없으면 빈 목록."""
    out = []
    for subj in ("c1", "c2", "iz", "j3", "sm", "kw", "kr", "kp", "nh", "ex", "np", "lh", "ic", "kh", "kg", "cw", "ka", "hi", "ko"):
        p = os.path.join(HERE, "exams", subj, "index.js")
        if not os.path.exists(p):
            continue
        for e in load_exams(p):
            if e.get("available"):
                e["subj"] = subj
                out.append(e)
    return out


def main():
    exams = [e for e in load_exams() if e.get("available")]
    others = load_other_subjects()
    # 가장 최근 회차 = 마지막 수정 시점으로 사용
    newest = max(e["date"] for e in exams)
    lastmod = f"{newest[:4]}-{newest[4:6]}-{newest[6:8]}"

    rows = [
        "  <url>",
        f"    <loc>{BASE}</loc>",
        f"    <lastmod>{lastmod}</lastmod>",
        "    <changefreq>daily</changefreq>",
        "    <priority>1.0</priority>",
        "  </url>",
    ]

    for e in sorted(exams, key=lambda x: x["date"], reverse=True):
        d = e["date"]
        rows += [
            "  <url>",
            f"    <loc>{BASE}?exam={d}</loc>",
            f"    <lastmod>{d[:4]}-{d[4:6]}-{d[6:8]}</lastmod>",
            "    <changefreq>monthly</changefreq>",
            "    <priority>0.8</priority>",
            "  </url>",
        ]

    xml = "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        *rows,
        "</urlset>",
        "",
    ])
    with open(OUT, "w", encoding="utf-8") as fp:
        fp.write(xml)
    for e in sorted(others, key=lambda x: x["date"], reverse=True):
        d = e["date"]
        rows += [
            "  <url>",
            f"    <loc>{BASE}?exam={d}&amp;subject={e['subj']}</loc>",
            f"    <lastmod>{d[:4]}-{d[4:6]}-{d[6:8]}</lastmod>",
            "    <changefreq>monthly</changefreq>",
            "    <priority>0.7</priority>",
            "  </url>",
        ]

    xml = "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        *rows,
        "</urlset>",
        "",
    ])
    with open(OUT, "w", encoding="utf-8") as fp:
        fp.write(xml)
    print(f"sitemap.xml: {len(exams) + len(others) + 1} URLs (exams available={len(exams)}, "
          f"other subjects={len(others)}, generated {date.today()})")


if __name__ == "__main__":
    main()
