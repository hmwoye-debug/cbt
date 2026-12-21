#!/usr/bin/env python3
"""문제 키워드 검색 인덱스(search-index.json)를 생성한다.

만점각의 '문제 키워드 검색'(통합 검색 + 🔎 문제 키워드 검색 도구)은 예전에 318개 회차의
questions.js 를 하나씩(동시 3개) 내려받아 훑느라 15~30초 이상 걸렸다.
이 스크립트는 그 훑기를 미리 해 둔 토큰 역색인을 정적 파일 하나로 만들어, 브라우저가
그 파일 하나만 받아 1~3초 안에 같은 결과를 내게 한다.

- 수록 범위: exams/index.js(산업안전산업기사) + exams/{종목}/index.js 중
  available !== false && count > 0 인 회차만. 순서는 index.html 의 allExams() 와 같다
  (exams/index.js 먼저, 그다음 index.html RANDOM_CFG 에 적힌 종목 순서).
- 색인 대상 글: 각 문항의 q(발문) + o(보기) + e(해설) + m(참고) 를 "\n" 으로 이은 글을
  소문자로 바꾸고, 공백으로 나눈 낱말의 앞뒤에 붙은 기호([0-9a-z가-힣%/+-] 가 아닌 문자)를
  떼어낸 토큰. (문장 중간의 기호는 그대로 둔다 — "3.5", "A/S", "제38조의2" 도 한 토큰)
- 형식: {"v":1, "generated":날짜, "n":문항 수, "occ":토큰-문항 쌍 수,
         "exams":[[date,subj,count],...],
         "vocab":"front-coded tokens (한 줄에 토큰 하나, 첫 글자 'A'+공통접두길이)",
         "postings":"base64(varint delta qid..., 0 으로 토큰 끝)"}
  qid 는 exams 순서대로 문항을 0부터 붙인 번호다.
- 실행법과 새 회차 추가 시 갱신 방법은 README.md 참고. gen_sitemap.py 가 이 스크립트를
  이어서 실행하므로 04:10 자동 구축에서도 함께 갱신된다.
"""
import base64
import glob
import json
import os
import re
from datetime import datetime, timezone, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMS_DIR = os.path.join(HERE, "exams")
INDEX_HTML = os.path.join(HERE, "index.html")
OUT = os.path.join(HERE, "search-index.json")

CORE = re.compile(r"[0-9a-z가-힣%/+\-]")


def today_kst():
    return datetime.now(timezone(timedelta(hours=9))).date().isoformat()


def load_exams(path):
    src = open(path, encoding="utf-8").read()
    start = src.index("[")
    end = src.rindex("]") + 1
    return json.loads(src[start:end])


def cfg_order():
    """index.html RANDOM_CFG 에 적힌 종목 코드 순서 (allExams() 가 더하는 순서)."""
    src = open(INDEX_HTML, encoding="utf-8").read()
    block = src[src.index("var RANDOM_CFG = {"):]
    block = block[:block.index("\n  };")]
    keys = re.findall(r'^    "?([a-z0-9]*)"?: \{', block, re.M)
    return [k for k in keys if k]


def available_exams():
    """index.html 의 availExams() 와 같은 목록·순서로 [date, subj, count] 를 만든다."""
    out = []
    seen = set()
    sources = [("", os.path.join(EXAMS_DIR, "index.js"))]
    for code in cfg_order():
        p = os.path.join(EXAMS_DIR, code, "index.js")
        if os.path.exists(p):
            sources.append((code, p))
    for code, p in sources:
        if not os.path.exists(p):
            continue
        for e in load_exams(p):
            if e.get("available") is False or (e.get("count") or 0) <= 0:
                continue
            subj = str(e.get("subj") or code or "")
            key = (subj, e["date"])
            if key in seen:
                continue
            seen.add(key)
            out.append([e["date"], subj, int(e["count"])])
    return out


def questions_path(date, subj):
    return os.path.join(EXAMS_DIR, subj, date, "questions.js") if subj else os.path.join(EXAMS_DIR, date, "questions.js")


def trim_token(word):
    i, j = 0, len(word)
    while i < j and not CORE.match(word[i]):
        i += 1
    while j > i and not CORE.match(word[j - 1]):
        j -= 1
    return word[i:j]


def haystack(q):
    return "\n".join([q.get("q") or ""] + (q.get("o") or []) + [q.get("e") or ""] + (q.get("m") or [])).lower()


def varint(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            break
    return out


def build(out_path=OUT, verbose=True):
    exams = available_exams()
    vocab = {}
    qid = 0
    files = []
    for date, subj, count in exams:
        p = questions_path(date, subj)
        if not os.path.exists(p):
            raise SystemExit("questions.js 없음: %s" % p)
        qs = load_exams(p)
        if len(qs) != count:
            raise SystemExit("문항 수 불일치: %s (%d != %d)" % (p, len(qs), count))
        files.append(p)
        for q in qs:
            toks = set()
            for w in haystack(q).split():
                t = trim_token(w)
                if t:
                    toks.add(t)
            for t in toks:
                vocab.setdefault(t, []).append(qid)
            qid += 1

    tokens = sorted(vocab)
    fc = []
    prev = ""
    for t in tokens:
        k = 0
        limit = min(len(prev), len(t), 15)
        while k < limit and prev[k] == t[k]:
            k += 1
        fc.append(chr(65 + k) + t[k:])
        prev = t

    buf = bytearray()
    occ = 0
    for t in tokens:
        last = -1                      # 첫 delta 가 0(터미네이터)이 되지 않도록 qid+1 로 시작
        for i in vocab[t]:
            buf += varint(i - last)
            last = i
            occ += 1
        buf.append(0)

    data = {
        "v": 1,
        "generated": today_kst(),
        "n": qid,
        "occ": occ,
        "exams": exams,
        "vocab": "\n".join(fc),
        "postings": base64.b64encode(bytes(buf)).decode("ascii"),
    }
    with open(out_path, "w", encoding="utf-8") as fp:
        json.dump(data, fp, ensure_ascii=False, separators=(",", ":"))
    if verbose:
        size = os.path.getsize(out_path)
        print("search-index.json: %d exams, %d questions, %d tokens, %d postings, %.2f MB"
              % (len(exams), qid, len(tokens), occ, size / 1024 / 1024))
    return data


def main():
    build()


if __name__ == "__main__":
    main()
