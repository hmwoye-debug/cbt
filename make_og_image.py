#!/usr/bin/env python3
# 만점각 🎯 대표 공유 이미지(og-image.png, 1200x630) 생성
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
EMERALD_DARK = (12, 42, 32)
EMERALD = (31, 77, 56)
IVORY = (246, 241, 228)
GOLD = (214, 183, 120)
SEAL = (176, 52, 42)
INK = (24, 33, 28)

SANS = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf"
SERIF = "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.ttf"


def _site_stats():
    """index.js 들에서 종목·회차·문항 수를 세어 og 하단 문구를 만든다."""
    import json, os
    base = os.path.dirname(os.path.abspath(__file__))

    def load(path):
        src = open(path, encoding="utf-8").read()
        return json.loads(src[src.index("["):src.rindex("]") + 1])

    codes = ["", "c1", "c2", "iz", "j3", "j1", "w1", "sw1", "el", "sm", "kw", "kr", "kp", "nh", "ex", "np", "lh", "ic", "kh", "kg", "cw", "ka", "hi", "ko", "re1", "re2", "g9k", "g9e", "g9h", "j9k", "j9e", "j9h", "ad1", "lb1", "lb2", "lm1", "yc1", "yc2", "yc3", "tx1", "yj2", "yj3", "hm1", "sa", "ei", "cs", "ar", "fk1", "ck1", "bk1", "pk1", "ek1", "fe1", "fm1", "wi1", "wf1", "oa1", "hr1", "ev1", "ef1"]
    nsubj = rounds = qs = 0
    for code in codes:
        path = os.path.join(base, "exams", code, "index.js") if code else os.path.join(base, "exams", "index.js")
        if not os.path.exists(path):
            continue
        try:
            arr = [e for e in load(path) if e.get("available")]
        except Exception:
            continue
        if arr:
            nsubj += 1
            rounds += len(arr)
            qs += sum(int(e.get("count") or 0) for e in arr)
    return f"{nsubj}종목 {rounds:,}회차 · {qs:,}문항 무료"


def f(path, size):
    return ImageFont.truetype(path, size)


def bold_text(draw, xy, text, font, fill, weight=2):
    """가짜 볼드: 같은 글자를 살짝 겹쳐 그린다."""
    x, y = xy
    for dx in range(-weight, weight + 1):
        for dy in range(-weight, weight + 1):
            if dx * dx + dy * dy <= weight * weight + 1:
                draw.text((x + dx, y + dy), text, font=font, fill=fill)


img = Image.new("RGB", (W, H), EMERALD_DARK)
d = ImageDraw.Draw(img)

# 배경: 대각선 그라데이션
for i in range(W + H):
    t = i / (W + H)
    r = int(EMERALD_DARK[0] + (EMERALD[0] - EMERALD_DARK[0]) * t)
    g = int(EMERALD_DARK[1] + (EMERALD[1] - EMERALD_DARK[1]) * t)
    b = int(EMERALD_DARK[2] + (EMERALD[2] - EMERALD_DARK[2]) * t)
    d.line([(i, 0), (0, i)], fill=(r, g, b), width=2)

# 오른쪽 위 은은한 동심원 (과녁 모티프)
overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(overlay)
cx, cy = 1030, 120
for radius, alpha in ((300, 22), (238, 26), (176, 30), (114, 36)):
    od.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
               outline=(246, 241, 228, alpha), width=2)
img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
d = ImageDraw.Draw(img)

# 아이보리 라운드 카드
d.rounded_rectangle((64, 80, 1136, 556), radius=34, fill=IVORY)
d.rounded_rectangle((78, 94, 1122, 542), radius=26, outline=(226, 216, 192), width=2)

# 과녁 로고 (브랜드 로고 이미지 사용)
logo = Image.open("logo.png").convert("RGBA")
LOGO = 96
logo = logo.resize((LOGO, LOGO), Image.LANCZOS)
img.paste(logo, (120, 110), logo)
d = ImageDraw.Draw(img)

# 브랜드명
bold_text(d, (238, 96), "만점각", f(SERIF, 82), EMERALD, weight=2)

# 메인 카피
bold_text(d, (110, 218), "무료 자격증 기출 · NCS 실전 모의고사", f(SANS, 50), INK, weight=1)
d.text((112, 300), "산안산기·컴활 1·2급 기출 + 공기업 NCS 12곳 · 가입 없이 바로 풀기",
       font=f(SANS, 27), fill=(74, 90, 81))

# 구분선
d.line([(110, 362), (1090, 362)], fill=(214, 205, 182), width=2)

# 특징 칩 (폭이 넘치면 글자 크기를 줄여 한 줄에 맞춘다)
chips = ["실전 타이머", "OMR 답안지", "과락 자동 판정", "3단 해설·오답노트"]
CHIP_MAX = 1090 - 110
for size, pad, gap in ((26, 40, 14), (24, 34, 12), (22, 30, 10)):
    font = f(SANS, size)
    need = sum(d.textlength(c, font=font) + pad for c in chips) + gap * (len(chips) - 1)
    if need <= CHIP_MAX:
        break
x = 110
for chip in chips:
    tw = d.textlength(chip, font=font)
    box = (x, 386, x + tw + pad, 442)
    d.rounded_rectangle(box, radius=28, fill=(233, 242, 236), outline=(196, 216, 203), width=2)
    d.text((x + pad / 2, 400 + (26 - size) / 2), chip, font=font, fill=EMERALD)
    x = box[2] + gap

# 하단 정보
d.text((110, 476), _site_stats(),
       font=f(SANS, 24), fill=(108, 122, 113))
d.text((1090, 476), "manjeomgak.com", font=f(SANS, 24),
       fill=(122, 138, 128), anchor="ra")

# 하단 골드 라인
d.rectangle([0, H - 10, W, H], fill=GOLD)

img.save("og-image.png", "PNG", optimize=True)
print("saved og-image.png", img.size)
