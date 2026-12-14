#!/usr/bin/env python3
"""exam/index.js를 읽어 sitemap.xml을 생성한다.

- 홈(https://hmwoye-debug.github.io/cbt/)은 항상 포함
- available: true 인 회차만 ?exam={date} 형식으로 포함
"""
import json
import os
from datetime import date

BASE = "https://hmwoye-debug.github.io/cbt/"
HERE = os.path.dirname(os.path.abspath(__file__))
INDEX_JS = os.path.join(HERE, "exams", "index.js")
OUT = os.path.join(HERE, "sitemap.xml")


def load_exams():
    src = open(INDEX_JS, encoding="utf-8").read()
    start = src.index("[")
    end = src.rindex("]") + 1
    return json.loads(src[start:end])


def main():
    exams = [e for e in load_exams() if e.get("available")]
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
    print(f"sitemap.xml: {len(exams) + 1} URLs (exams available={len(exams)}, "
          f"generated {date.today()})")


if __name__ == "__main__":
    main()
