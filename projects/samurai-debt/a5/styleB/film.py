"""ซามูไรมีหนี้ — ทั้งเรื่องแบบ B (หุ่นชิ้นแข็งจากแผ่น 3 มุม + ฉากวาดด้วยโค้ด)
ใช้: python3 film.py stills 1.0 4.5 ...      -> build/still_XX.X.png
     python3 film.py video out.mp4 [t0 t1]  -> วิดีโอ + เสียง voice.wav
"""
import math, os, random, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
A5 = os.path.dirname(HERE); PROJ = os.path.dirname(A5)
sys.path[:0] = [HERE, f"{A5}/puppet", f"{A5}/anim", A5, PROJ]
import puppets as PP
import render as R
import c13_puppet as C13
import c01_puppet as P

W, H, FPS = 1080, 1920, 30
K = (27, 27, 27)
XF = 0.25
BG = os.path.join(HERE, "build", "bg")
sam, mer, stew, off, sel = PP.samurai, PP.merchant, PP.steward, PP.official, PP.seller
sside, sback, mside = PP.sam_side, PP.sam_back, PP.mer_side


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def seg(t, a, b): return ease((t - a) / (b - a))
def lerp(a, b, k): return a + (b - a) * k
def pop(t, a, d=0.25):
    """สเกลเด้ง 0 -> 1.12 -> 1"""
    k = clamp((t - a) / d)
    return 0 if k <= 0 else (1 - (1 - k) ** 3) + 0.12 * math.sin(math.pi * k)


_cache = {}
def img(name, trim=True):
    if name not in _cache:
        im = Image.open(f"{BG}/{name}.png").convert("RGBA")
        if trim and im.size != (W, H): im = im.crop(im.getbbox())
        _cache[name] = im
    return _cache[name]


def bg(name): return img(name).copy()


def put(c, im, x, y, s=1.0, ang=0.0, alpha=1.0):
    """วางภาพโดยให้กึ่งกลางอยู่ที่ (x, y)"""
    if isinstance(im, str): im = img(im)
    if s <= 0.01 or alpha <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if ang: im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    c.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))


def sdraw(c, box, fn, S=3):
    """วาดเส้นคมแบบ supersample เฉพาะกรอบ box ของผืน c; fn(g, q, S) โดย q(x, y) แปลงพิกัด"""
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0, y1 - y0
    if w <= 0 or h <= 0: return
    L = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    fn(ImageDraw.Draw(L), lambda x, y: ((x - x0) * S, (y - y0) * S), S)
    c.alpha_composite(L.resize((w, h), Image.LANCZOS), (x0, y0))


def at(pp, X, Y, s, nx, ny, flip=False):
    """พิกัดในหุ่น (nx, ny) -> พิกัดฉาก"""
    dx = (nx - pp.px) * s
    return (X - dx if flip else X + dx), Y + (ny - pp.feet_y) * s


# ---------------- เอฟเฟกต์เล็ก ๆ ----------------
def star(c, x, y, r, rot=0.0, col=(255, 236, 140)):
    def f(g, q, S):
        pts = []
        for i in range(8):
            a = rot + i * math.pi / 4
            rr = r if i % 2 == 0 else r * 0.32
            pts.append(q(x + rr * math.cos(a), y + rr * math.sin(a)))
        g.polygon(pts, fill=col, outline=K, width=3 * S)
    sdraw(c, (x - r - 6, y - r - 6, x + r + 6, y + r + 6), f)


def bubble(c, x, y, w, h, k, tail=None):
    """ฟองความคิด: k = 0..1 สเกลเด้ง"""
    if k <= 0: return
    w2, h2 = w * k / 2, h * k / 2
    def f(g, q, S):
        if tail:
            tx, ty = tail
            for i, r in enumerate((10, 16, 24)):
                cx, cy = lerp(tx, x, 0.25 + i * 0.2), lerp(ty, y + h2 * 0.8, 0.25 + i * 0.2)
                g.ellipse([*q(cx - r * k, cy - r * k), *q(cx + r * k, cy + r * k)], fill=(255, 255, 255), outline=K, width=5 * S)
        g.ellipse([*q(x - w2, y - h2), *q(x + w2, y + h2)], fill=(255, 255, 255), outline=K, width=6 * S)
    pad = 40
    xs = [x - w2 - pad, x + w2 + pad] + ([tail[0] - pad, tail[0] + pad] if tail else [])
    ys = [y - h2 - pad, y + h2 + pad] + ([tail[1] - pad, tail[1] + pad] if tail else [])
    sdraw(c, (min(xs), min(ys), max(xs), max(ys)), f)


def petals(c, u, n=16, col=(246, 185, 200), seed=2):
    rnd = random.Random(seed)
    g = ImageDraw.Draw(c)
    for i in range(n):
        x0, sp, ph = rnd.uniform(-100, 1080), rnd.uniform(90, 170), rnd.uniform(0, 1)
        y = ((ph * 2000 + u * sp) % 2000) - 60
        x = x0 + u * 40 + 50 * math.sin(u * 1.7 + i)
        a = u * 3 + i
        rx, ry = 13 * abs(math.cos(a)) + 4, 9
        g.ellipse([x - rx, y - ry, x + rx, y + ry], fill=col, outline=(150, 90, 100))


def rays(c, x, y, k, u, n=14, R_=700, col=(255, 228, 120)):
    if k <= 0: return
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(L)
    for i in range(n):
        a = u * 0.4 + i * 2 * math.pi / n
        g.polygon([(x, y), (x + R_ * math.cos(a - 0.09), y + R_ * math.sin(a - 0.09)),
                   (x + R_ * math.cos(a + 0.09), y + R_ * math.sin(a + 0.09))], fill=col + (int(110 * k),))
    c.alpha_composite(L)


def coin_rain(c, u, k, n=26, seed=5):
    rnd = random.Random(seed)
    for i in range(n):
        x, sp, ph = rnd.uniform(40, 1040), rnd.uniform(600, 900), rnd.uniform(0, 1)
        y = ((ph * 1500 + u * sp) % 1500) - 80
        if k > 0 and y < 1300:
            put(c, "coin", x, y, 0.75 * abs(math.cos(u * 5 + i)) + 0.05, 0, k)


def motion_lines(c, x, y, k, n=3, sp=40):
    if k <= 0: return
    g = ImageDraw.Draw(c)
    for i in range(n):
        g.line([(x, y + i * sp), (x + 50, y + i * sp - 18)], fill=K, width=6)


def text_pop(c, name, x, y, t, s=1.0):
    put(c, name, x, y, s * pop(t, 0))


def camera(c, z, cx, cy):
    if abs(z - 1) < 1e-3: return c
    cw, ch = W / z, H / z
    l = clamp(cx * W - cw / 2, 0, W - cw); tp = clamp(cy * H - ch / 2, 0, H - ch)
    return c.resize((W, H), Image.BICUBIC, box=(l, tp, l + cw, tp + ch))


def keys(u, ks):
    """คีย์กล้อง [(t, z, cx, cy), ...] -> (z, cx, cy)"""
    if u <= ks[0][0]: return ks[0][1:]
    for a, b in zip(ks, ks[1:]):
        if u <= b[0]:
            k = ease((u - a[0]) / (b[0] - a[0]))
            return tuple(lerp(a[i], b[i], k) for i in (1, 2, 3))
    return ks[-1][1:]


SAM_HANDS = ((110, 800), (507, 805))           # มือหุ่นซามูไร (พิกัดหุ่น)
MER_HANDS = ((65, 815), (615, 815))


# ================= บรรทัด 1: ม้วนบิลยาวเหยียด =================
def L01(u):
    c = bg("bg01"); X, Y, s = 540, 1495, 1.0
    k = seg(u, 0.15, 1.25); look = seg(u, 1.15, 1.5); worry = seg(u, 1.4, 1.65)
    dy = 3 * math.sin(u * 2.6) + 10 * seg(u, 1.7, 2.2)
    bottom = lerp(835, 1150, clamp(k * 1.6))

    def held(C, ox, oy):
        def f(g, q, S):
            g.rectangle([*q(ox + 150, oy + 805), *q(ox + 470, oy + bottom)], fill=(251, 246, 230), outline=K, width=7 * S)
            y = 845
            while y < bottom - 12:
                g.line([q(ox + 176, oy + y), q(ox + 430 - (y * 7) % 60, oy + y)], fill=(185, 178, 160), width=4 * S)
                y += 34
            g.rounded_rectangle([*q(ox + 115, oy + 789), *q(ox + 505, oy + 821)], radius=14 * S, fill=(199, 154, 85), outline=K, width=6 * S)
        sdraw(C, (ox + 100, oy + 770, ox + 520, oy + bottom + 10), f, 2)
    sam.draw(c, X, Y + dy, s, face="worried" if worry > 0.5 else "calm", look=look, head_ang=-6 * look, head_dy=10 * look, held=held,
             blink=0.7 < u < 0.8)
    kf = clamp((k - 0.62) / 0.38)
    if kf > 0:                                  # ส่วนที่ไหลลงถนนเข้าหากล้อง
        y0 = Y + dy + (1150 - 1240) * s; y1 = lerp(y0, 1900, ease(kf))
        w0, w1 = 160 * s, lerp(160 * s, 260, ease(kf))
        def f(g, q, S):
            g.polygon([q(X - w0, y0), q(X + w0, y0), q(X + w1, y1), q(X - w1, y1)], fill=(251, 246, 230), outline=K, width=7 * S)
            for i in range(1, 6):
                yy, ww = lerp(y0, y1, i / 6), lerp(w0, w1, i / 6)
                g.line([q(X - ww * 0.7, yy), q(X + ww * 0.3, yy)], fill=(185, 178, 160), width=4 * S)
            ry = 20 + 18 * ease(kf)
            g.ellipse([*q(X - w1 - 8, y1 - ry), *q(X + w1 + 8, y1 + ry)], fill=(239, 230, 206), outline=K, width=7 * S)
        sdraw(c, (X - 290, y0 - 10, X + 290, min(H, y1 + 60)), f, 2)
    P.sweat(c, worry, X + 200, Y + dy - 1050 + 10 * look)
    return c


# ================= บรรทัด 2: เมืองสงบ ซามูไรหาว =================
def L02(u):
    c = bg("bg02"); X, Y, s = 540, 1500, 0.9
    yawn = seg(u, 1.6, 2.0) * (1 - seg(u, 3.2, 3.5))
    face = "yawn" if yawn > 0.5 else ("sleepy" if 3.4 < u < 4.6 else "calm")
    sway = 2.0 * math.sin(u * 1.3)
    sam.draw(c, X, Y - 16 * yawn + 3 * math.sin(u * 2), s, tilt=sway, face=face, head_ang=6 * yawn * math.sin(u * 3) - 2,
             head_dy=-10 * yawn, blink=0.9 < u < 1.02)
    for i in range(3):                          # z z z
        k = clamp((u - 3.4 - i * 0.35) / 1.4)
        if 0 < k < 1:
            put(c, "t_zz", X + 170 + 60 * k + 20 * i, Y - 1000 - 220 * k, 0.6 + 0.5 * k, 10 * math.sin(k * 6), 1 - k ** 2)
    petals(c, u)
    return c


# ================= บรรทัด 3: เงินเดือนเป็นข้าว =================
def L03(u):
    c = bg("bg03")
    for x, y in ((90, 1440), (210, 1450), (150, 1385)):
        put(c, "bale", x, y, 0.9)
    k = seg(u, 0.45, 1.25); caught = u > 1.25
    stew.draw(c, 330, 1480, 0.78, face="stern" if u < 1.6 else "calm", head_ang=-6 * seg(u, 0.2, 0.5) * (1 - k),
              look=0.4 * (1 - k))
    wob = 5 * math.sin(u * 9) * math.exp(-2.2 * max(0, u - 1.25)) * caught
    sink = 14 * seg(u, 1.25, 1.5) * (1 - 0.6 * seg(u, 1.6, 2.2))

    def held(C, ox, oy):
        if caught: put(C, "bale", ox + 308, oy + 760, 1.75)
    face = "calm" if u < 1.1 else ("shock" if u < 1.55 else "happy")
    sam.draw(c, 780, 1480 + sink, 0.85, tilt=wob, face=face, held=held, head_ang=-wob * 0.6)
    if not caught:                              # ข้าวลอยโค้งจากขุนนางมาหาซามูไร
        x0, y0 = at(stew, 330, 1480, 0.78, 308, 760)
        x1, y1 = at(sam, 780, 1480, 0.85, 308, 760)
        bx = lerp(x0, x1, k); by = lerp(y0, y1, k) - 260 * math.sin(math.pi * k)
        put(c, "bale", bx, by, lerp(1.3, 1.5, k), -360 * k)
    if 1.25 < u < 1.7: motion_lines(c, 1010, 900, 1)
    return c


# ================= บรรทัด 4: ข้าวกินได้ แต่ซื้อของต้องใช้เงิน =================
def bowl(c, x, y, s, u):
    def f(g, q, S):
        g.chord([*q(x - 70 * s, y - 70 * s), *q(x + 70 * s, y + 70 * s)], 0, 180, fill=(196, 64, 52), outline=K, width=6 * S)
        g.chord([*q(x - 64 * s, y - 40 * s), *q(x + 64 * s, y + 26 * s)], 180, 360, fill=(255, 255, 255), outline=K, width=5 * S)
        for i in (-1, 0, 1):
            ph = u * 3 + i
            g.line([q(x + i * 30 * s + 8 * math.sin(ph + j / 3) * s, y - (60 + j * 8) * s) for j in range(8)], fill=(170, 170, 170), width=4 * S)
    sdraw(c, (x - 80 * s, y - 140 * s, x + 80 * s, y + 80 * s), f)


def L04(u):
    c = bg("bg04")
    lean = seg(u, 1.9, 2.4) * (1 - seg(u, 3.4, 3.8))
    shake = (u > 2.3) * (u < 3.6)
    sel.draw(c, 840, 1480, 0.76, face="stern" if u > 2.2 else "calm", head_ang=11 * math.sin(u * 13) * shake)
    sface = "happy" if u < 1.9 else ("calm" if u < 3.4 else "worried")

    def held(C, ox, oy):
        put(C, "bale", ox + 308, oy + 760, 1.75)
    bx = 255 + 60 * lean
    sam.draw(c, bx, 1480, 0.8, tilt=-4 * lean, face=sface, held=held, look=0.3 * seg(u, 3.4, 3.8),
             head_ang=-4 * seg(u, 3.4, 3.8), blink=0.5 < u < 0.62)
    # ฝัน: ข้าวสวยร้อน ๆ
    kb = pop(u, 0.15) * (1 - seg(u, 1.7, 1.95))
    bubble(c, 270, 420, 330, 250, kb, tail=(300, 620))
    if kb > 0.6: bowl(c, 270, 450, 1.0, u)
    # คนขายส่ายหน้า: อยากได้เงิน / ค่าเช่า
    kc = pop(u, 3.0) * (1 - seg(u, 6.0, 6.3))
    bubble(c, 800, 400, 400, 270, kc, tail=(820, 620))
    if kc > 0.6:
        for i in range(3):
            put(c, "coin", 700 + i * 52, 380 + 8 * math.sin(u * 4 + i), 1.1 * pop(u, 3.1 + i * 0.12))
        put(c, "t_money", 880, 388, pop(u, 3.4))
        put(c, "t_rent", 800, 470, pop(u, 4.4) * 0.9)
    if u > 4.0:
        P.sweat(c, seg(u, 4.0, 4.3), bx + 180, 640)
        put(c, "t_q", bx - 160, 540 + 10 * math.sin(u * 5), 0.8 * pop(u, 4.3))
    return c


# ================= บรรทัด 5: ฟุดะซาชิ รับข้าวแลกเงิน =================
def abacus(c, x, y, u, busy):
    def f(g, q, S):
        g.rounded_rectangle([*q(x, y), *q(x + 220, y + 50)], radius=6 * S, fill=(122, 78, 38), outline=K, width=6 * S)
        for i in range(9):
            up = busy and (int(u * 14) + i) % 3 == 0
            cy = y + (16 if up else 32)
            g.ellipse([*q(x + 22 + i * 22 - 9, cy - 8), *q(x + 22 + i * 22 + 9, cy + 8)], fill=(58, 36, 18))
    sdraw(c, (x - 6, y - 6, x + 226, y + 56), f)


def L05(u):
    c = bg("bg05")
    busy = 1.0 < u < 2.4
    mface = "happy" if 2.3 < u < 3.6 else "sly"
    mer.draw(c, 800, 1500, 0.85, face=mface, head_ang=3 * math.sin(u * 14) * busy, look=0.5 * busy, blink=3.9 < u < 4.02)
    c.alpha_composite(img("ov_counter05"))
    abacus(c, 790, 1160, u, busy)
    sign = pop(u, 0.5)                            # ป้าย ฟุดะซาชิ
    if sign:
        def f(g, q, S):
            g.rectangle([*q(640, 260), *q(960, 360)], fill=(247, 241, 224), outline=K, width=6 * S)
        sdraw(c, (630, 250, 970, 370), f)
        put(c, "t_fudasashi", 800, 310, sign)
        g = ImageDraw.Draw(c); g.line([(700, 200), (700, 260)], fill=K, width=5); g.line([(900, 200), (900, 260)], fill=K, width=5)
    k_push = seg(u, 0.2, 1.0); k_slide = seg(u, 2.4, 3.2); k_pick = seg(u, 3.3, 3.8)
    hx, hy = at(sside, 270, 1500, 0.85, 330, 800)
    if u < 1.0 or True:
        bx = lerp(hx + 60, 650, k_push) + 140 * k_slide; by = lerp(hy, 1150, k_push)
        if k_slide < 1: put(c, "bale", bx, by, 1.0, alpha=1 - seg(u, 2.9, 3.2))
    sside.draw(c, 270, 1500 - 8 * pop(u, 3.8) + 8 * (u > 3.8), 0.85, head_ang=-4 * seg(u, 3.4, 3.8))
    for i in range(3):
        x = lerp(900 + i * 26, 600 + i * 26, k_slide); y = 1205
        x, y = lerp(x, hx + i * 12, k_pick), lerp(y, hy - 30, k_pick) - 120 * math.sin(math.pi * k_pick)
        if u > 2.3: put(c, "coin", x, y, 0.7)
    if u > 3.8: star(c, hx, hy - 90, 26 * pop(u, 3.8), u * 2)
    return c


# ================= บรรทัด 6: ยืมเงิน เอาข้าวปีหน้าค้ำ =================
def L06(u):
    c = bg("bg06")
    bow = -16 * seg(u, 0.5, 1.2) * (1 - seg(u, 2.3, 2.9))
    nod = -6 * max(0, math.sin((u - 3.6) * 9)) * (3.6 < u < 4.3)
    sside.draw(c, 250, 1490, 0.85, bow=bow, head_ang=bow * 0.5 + nod)
    mside.draw(c, 850, 1490, 0.85, head_ang=4 * seg(u, 1.4, 1.8) * (1 - seg(u, 2.4, 2.8)))
    k = seg(u, 1.5, 2.3)                          # สัญญายืมเลื่อนมาตรงกลาง
    if u > 1.4:
        x0, y0 = at(mside, 850, 1490, 0.85, 340, 840)
        put(c, "paper", lerp(x0, 545, k), lerp(y0, 980, k), lerp(0.5, 1.15, k), lerp(-20, 4, k))
    if u > 4.2:                                   # ประทับตรา
        star(c, 590, 1080, 38 * pop(u, 4.2), 0.3, (230, 60, 60))
    kb = pop(u, 2.8)
    bubble(c, 760, 430, 430, 300, kb, tail=(720, 640))
    if kb > 0.6:
        put(c, "bale", 760, 400 + 6 * math.sin(u * 4), 1.2 * pop(u, 2.95))
        put(c, "t_nextyear", 760, 510, pop(u, 3.2))
    return c


# ================= บรรทัด 7: ยืมแล้วยืมอีก หนี้พอก =================
SEASONS = ("spring", "summer", "autumn", "winter")
def L07(u, D=5.2):
    k = clamp(u / D) * 3.0
    i = min(2, int(k)); f = seg(k - i, 0.6, 1.0)
    c = bg(f"bg07_{SEASONS[i]}")
    if f > 0: c = Image.blend(c, img(f"bg07_{SEASONS[i+1]}"), f)
    n = min(14, 1 + int(u / 0.36))
    sink = clamp(u / D)
    face = "worried" if u < 2.6 else "sad"
    sam.draw(c, 360, 1480 + 26 * sink + 3 * math.sin(u * 3), 0.85, tilt=-3 * sink, face=face, look=0.6 * sink,
             head_ang=-8 * sink, head_dy=10 * sink)
    P.sweat(c, seg(u, 1.0, 1.4), 520, 520 + 30 * sink)
    def f(g, q, S):
        for j in range(n):
            last = j == n - 1
            fall = 1 - seg((u - j * 0.36) / 0.36, 0, 1) if last else 0
            y = 1470 - j * 34 - 400 * fall
            x = 800 + 10 * math.sin(j * 2.3)
            g.rectangle([*q(x - 130, y - 30), *q(x + 130, y)], fill=(251, 246, 230), outline=K, width=5 * S)
            g.line([q(x - 100, y - 15), q(x + 60, y - 15)], fill=(185, 178, 160), width=3 * S)
    sdraw(c, (650, 900, 950, 1500), f, 2)
    put(c, "t_debt", 800, 1470 - n * 34 - 60, 0.7 + 0.04 * n, 0, min(1, u * 3))
    return c


# ================= บรรทัด 8: งานเสริม ทำร่มกระดาษ โคมไฟ =================
def L08(u):
    c = bg("bg08")
    for i, (x, y, nm, t0) in enumerate(((150, 1150, "umb_r", 0.9), (930, 1140, "umb_b", 1.7), (140, 760, "umb_y", 2.5), (940, 760, "umb_r", 3.3))):
        put(c, nm, x, y, 0.9 * pop(u, t0), 8 * math.sin(u * 2 + i))
    for x, t0 in ((330, 3.9), (750, 4.5)):        # โคมไฟลดลงมาแขวน
        k = seg(u, t0, t0 + 0.5)
        if k > 0:
            ImageDraw.Draw(c).line([(x, 120), (x, 120 + 120 * k)], fill=K, width=5)
            put(c, "lantern", x, 220 + 120 * k, 1.0, 5 * math.sin(u * 3 + x))
    work = 0.5 + 0.5 * math.sin(u * 8)
    sam.draw(c, 540, 1530, 0.9, face="worried", look=0.8, head_ang=-4 - 3 * work, head_dy=6 + 6 * work)
    P.sweat(c, 1.0, 720, 560 + 8 * work)
    c.alpha_composite(img("ov_table08"))
    put(c, "umb_r", 540, 1170, 0.6, u * 140)          # ร่มที่กำลังทำ หมุนบนโต๊ะ
    if int(u * 4) % 2 == 0: motion_lines(c, 650, 1080, 1, 2)
    return c


# ================= บรรทัด 9: ปลูกดอกอาซางาโอะขาย =================
def L09(u):
    c = bg("bg09")
    sam.draw(c, 790, 1480 + 6 * abs(math.sin(u * 4)), 0.82, face="happy", head_ang=4 * math.sin(u * 3))
    cols = [(86, 118, 220), (160, 90, 200), (226, 110, 160)]
    for i, x in enumerate((140, 340, 540)):
        k = seg(u, 0.1 + i * 0.25, 1.4 + i * 0.25)
        h = 360 * k
        def f(g, q, S, x=x, h=h):
            pts = [q(x + 26 * math.sin(j / 3), 1370 - h * j / 20) for j in range(21)]
            g.line(pts, fill=(64, 140, 60), width=7 * S, joint="curve")
            for j in range(4, 21, 5):
                if j / 20 < k:
                    lx, ly = x + 26 * math.sin(j / 3), 1370 - h * j / 20
                    g.ellipse([*q(lx - 4, ly - 14), *q(lx + 34, ly + 10)], fill=(98, 176, 80), outline=K, width=3 * S)
        sdraw(c, (x - 60, 960, x + 80, 1390), f)
        put(c, "pot", x, 1430, 0.75)
        kb = pop(u, 1.3 + i * 0.3, 0.35)
        if kb > 0:                                # ดอกบาน
            fx, fy, r = x + 26 * math.sin(20 / 3), 1370 - 360, 52 * kb
            def ff(g, q, S, fx=fx, fy=fy, r=r, col=cols[i]):
                g.ellipse([*q(fx - r, fy - r), *q(fx + r, fy + r)], fill=col, outline=K, width=5 * S)
                pts = [q(fx + r * (0.45 if j % 2 else 0.12) * math.cos(j * math.pi / 5), fy + r * (0.45 if j % 2 else 0.12) * math.sin(j * math.pi / 5)) for j in range(10)]
                g.polygon(pts, fill=(255, 255, 255))
            sdraw(c, (fx - 70, fy - 70, fx + 70, fy + 70), ff)
    return c


# ================= บรรทัด 10: พ่อค้ารวยกว่าซามูไร =================
def L10(u):
    c = bg("bg10")
    rays(c, 620, 700, 0.6, u, R_=900)
    hop = abs(math.sin(u * 5)) * 26
    mer.draw(c, 630, 1450 - hop, 0.95, face="cheer" if int(u * 2) % 3 else "happy", head_ang=5 * math.sin(u * 5))
    def f(g, q, S):                               # กองเหรียญโตขึ้นเรื่อย ๆ
        for (x, base) in ((330, 1500), (900, 1500)):
            n = int(3 + 9 * seg(u, 0, 3.5))
            for j in range(n):
                y = base - j * 18; xx = x + 6 * math.sin(j * 1.9)
                g.ellipse([*q(xx - 70, y - 16), *q(xx + 70, y + 16)], fill=(232, 178, 58), outline=K, width=4 * S)
    sdraw(c, (240, 1250, 990, 1530), f, 2)
    coin_rain(c, u, seg(u, 0.2, 0.6))
    for i in range(4):
        star(c, 300 + i * 190, 1250 - 60 * (i % 2), 22 * abs(math.sin(u * 3 + i)), u)
    sam.draw(c, 135, 1500, 0.5, face="sad", look=0.6, head_ang=-6)
    P.sweat(c, 1.0, 190, 970)
    return c


# ================= บรรทัด 11: ปี 1789 คำสั่งล้างหนี้ =================
CROWD = ((140, 1540, 0.55), (370, 1520, 0.6), (620, 1545, 0.56), (880, 1525, 0.6), (250, 1600, 0.62), (760, 1600, 0.62))
def crowd(c, u, excite):
    for i, (x, y, s) in enumerate(CROWD):
        j = abs(math.sin(u * 7 + i * 1.3)) * 30 * excite
        sback.draw(c, x, y - j, s, head_ang=5 * math.sin(u * 4 + i) * excite)


def L11(u):
    c = bg("bg11")
    k_un = seg(u, 1.0, 2.2); glow = seg(u, 2.2, 2.8)
    rays(c, 540, 640, glow, u, R_=820)
    off.draw(c, 540, 892, 0.5, face="stern" if u < 2.4 else "proud")
    if u > 0.8:                                   # ม้วนประกาศคลี่ออก
        w = 40 + 420 * k_un
        def f(g, q, S):
            g.rectangle([*q(540 - w / 2, 600), *q(540 + w / 2, 760)], fill=(251, 246, 230), outline=K, width=6 * S)
            for x in (540 - w / 2, 540 + w / 2):
                g.rounded_rectangle([*q(x - 14, 588), *q(x + 14, 772)], radius=10 * S, fill=(199, 154, 85), outline=K, width=5 * S)
        sdraw(c, (540 - w / 2 - 20, 580, 540 + w / 2 + 20, 780), f)
        if k_un > 0.95: put(c, "t_clear", 540, 680, 0.75 * pop(u, 2.2))
    put(c, "t_1789", 540, 215, 0.8 * pop(u, 0.25), 0, 1 - seg(u, 1.8, 2.2))
    crowd(c, u, seg(u, 2.6, 3.2))
    return c


# ================= บรรทัด 12: ซามูไรเฮ พ่อค้าช็อก =================
def L12(u):
    c = bg("bg11")
    rays(c, 540, 640, 0.5, u, R_=820)
    jump = abs(math.sin(u * 6.5)) * 120
    sam.draw(c, 370, 1480 - jump, 0.86, face="cheer", tilt=6 * math.sin(u * 6.5), head_ang=-6 * math.sin(u * 6.5))
    tremble = 5 * math.sin(u * 40) * (u > 0.3)
    mer.draw(c, 830 + tremble, 1490, 0.7, face="shock" if u > 0.25 else "sly", head_dy=-20 * seg(u, 0.25, 0.4))
    P.sweat(c, seg(u, 0.4, 0.7), 990, 760)
    put(c, "t_ex", 840, 600, 0.8 * pop(u, 0.35), 8)
    R.confetti(c, u)
    return c


# ================= บรรทัด 13: ไม่มีใครกล้าให้ยืม (ใช้ c13_puppet) =================
def L13(u):
    return C13.scene(u)


# ================= บรรทัด 14: ดาบคม แต่กระเป๋าแบน =================
def L14(u):
    c = bg("bg14")
    X, Y, s = 540, 1490, 0.95
    proud = u < 1.9
    face = "proud" if proud else ("calm" if u < 2.5 else "sad")
    shake = seg(u, 2.0, 2.15) * (1 - seg(u, 2.9, 3.1))
    def held(C, ox, oy):
        if u > 1.8: C13.purse(C, ox + 507, oy + 820, 18 * math.sin(u * 20) * shake + 4 * math.sin(u * 3), 0)
    sam.draw(c, X, Y - 8 * proud + 3 * math.sin(u * 2), s, face=face, held=held, look=0.7 * seg(u, 2.0, 2.4),
             head_ang=(4 if proud else -6 * seg(u, 2.0, 2.4)), head_dy=-6 * proud + 10 * seg(u, 2.0, 2.4))
    hx, hy = at(sam, X, Y, s, 360, 590)
    if u < 1.9: star(c, hx, hy, (34 + 16 * math.sin(u * 6)) * seg(u, 0.2, 0.4) * (1 - seg(u, 1.6, 1.9)), u * 2)
    px, py = at(sam, X, Y, s, 507, 820)
    for i in range(3):
        k = clamp((u - 2.4 - i * 0.3) / 1.6)
        if 0 < k < 1:
            C13.moth(c, int(px + 30 * math.sin(k * 9 + i) + 60 * k * (1 if i % 2 else -0.6)), int(py + 140 - 520 * k), u * 25 + i)
    if u > 2.4: P.sweat(c, seg(u, 2.4, 2.7), X + 180, Y - 1000)
    return c


SCENES = [L01, L02, L03, L04, L05, L06, L07, L08, L09, L10, L11, L12, L13, L14]
CAM = {
    1: [(0, 1.0, .5, .5), (2.2, 1.06, .5, .5)],
    2: [(0, 1.3, .5, .36), (2.2, 1.0, .5, .5)],
    3: [(0, 1.0, .5, .5), (3.5, 1.05, .6, .5)],
    4: [(0, 1.04, .4, .5), (2.0, 1.0, .5, .5), (6.3, 1.04, .5, .45)],
    5: [(0, 1.0, .5, .5), (4.6, 1.06, .45, .55)],
    6: [(0, 1.0, .5, .5), (5.5, 1.06, .5, .45)],
    7: [(0, 1.0, .5, .5), (5.2, 1.08, .55, .55)],
    8: [(0, 1.05, .5, .5), (5.9, 1.0, .5, .5)],
    9: [(0, 1.0, .5, .5), (2.9, 1.06, .35, .55)],
    10: [(0, 1.0, .5, .5), (4.5, 1.05, .55, .5)],
    11: [(0, 1.0, .5, .5), (1.8, 1.0, .5, .5), (2.8, 1.4, .5, .36), (5.0, 1.4, .5, .36), (6.4, 1.0, .5, .5)],
    12: [(0, 1.0, .5, .5), (3.3, 1.05, .5, .5)],
    13: [(0, 1.0, .5, .5)],
    14: [(0, 1.0, .5, .5), (2.0, 1.0, .5, .5), (4.4, 1.25, .62, .55)],
}


def line_frame(i, u):
    c = SCENES[i](u)
    z, cx, cy = keys(u, CAM[i + 1])
    return camera(c, z, cx, cy)


def frame_at(t):
    i = max(j for j, l in enumerate(R.lines) if l["t"] <= t)
    l = R.lines[i]; u = t - l["t"]
    f = line_frame(i, u)
    if i > 0 and u < XF:                          # เฟดข้ามจากบรรทัดก่อน
        pl = R.lines[i - 1]
        f = Image.blend(line_frame(i - 1, t - pl["t"]), f, u / XF)
    f = f.copy()
    f.alpha_composite(R.era, (36, 48))
    cap = R.caps[i]; p = min(1, u / 0.18)
    s = 0.8 + 0.2 * (1 - (1 - p) ** 3) + 0.05 * math.sin(math.pi * p)
    cc = cap.resize((max(1, int(cap.width * s)), max(1, int(cap.height * s))), Image.BICUBIC)
    if p < 1: cc.putalpha(cc.getchannel("A").point(lambda v: int(v * p)))
    f.alpha_composite(cc, ((W - cc.width) // 2, 1640 - cc.height // 2))
    return f.convert("RGB")


def render_bytes(k): return frame_at(k / FPS).tobytes()


if __name__ == "__main__":
    mode = sys.argv[1]
    os.makedirs(f"{HERE}/build", exist_ok=True)
    if mode == "stills":
        for s in sys.argv[2:]:
            frame_at(float(s)).save(f"{HERE}/build/still_{float(s):05.2f}.png")
    else:
        out = sys.argv[2]
        t0, t1 = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (0.0, R.END)
        tmp = out + ".v.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                               "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        ks = range(int(round(t0 * FPS)), int(round(t1 * FPS)))
        with Pool(4) as pool:
            for n, b in enumerate(pool.imap(render_bytes, ks, chunksize=4)):
                ff.stdin.write(b)
                if n % 300 == 0: print(f"{n}/{len(ks)}", flush=True)
        ff.stdin.close(); assert ff.wait() == 0
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", f"{PROJ}/assets/voice.wav",
                        "-af", f"atrim={t0}:{t1},asetpts=PTS-STARTPTS,apad", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
        os.remove(tmp); print("done", out)
