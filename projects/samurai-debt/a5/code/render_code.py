"""ซามูไรก็มีหนี้ — เรนเดอร์ด้วยโค้ดล้วน (ไม่ใช้ AI ทำวิดีโอ)
ภาพของผู้ใช้เป็นฉาก + ดัดภาพเฉพาะจุด (หัวพยักหน้า/สั่น/เอียง, โคมแกว่ง) + เอฟเฟกต์วาดด้วยโค้ด
+ กล้องเคลื่อน + คำบรรยาย/ป้ายยุค/กระดาษสี + เสียงพากย์

ใช้:  python render_code.py stills 1.0 4.5 ...   → build/still_XX.X.png
      python render_code.py video                → a5_code_full.mp4
ต้องมี: numpy, pillow, opencv-python-headless
"""
import math, os, random, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(f"{HERE}/../..")
sys.path.insert(0, PROJ)
import render as R          # timeline, คำบรรยาย, ป้ายยุค, กระดาษสี, ease ชุดเดิม

W, H, FPS, XFADE = 1080, 1920, 30, 0.25
K = (27, 27, 27)
ease = R.ease

# ---------- ภาพ ----------
_img = {}
def base(name):
    if name not in _img:
        p = f"{HERE}/build/{name}_x2.png"            # ภาพที่ขยายด้วย Real-ESRGAN (ถ้ามี) ใช้กับฉากที่ซูมลึก
        if not os.path.exists(p): p = f"{PROJ}/assets/{name}.jpg"
        _img[name] = np.asarray(Image.open(p).convert("RGB"))
    return _img[name]

# ---------- ดัดภาพเฉพาะจุด ----------
def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def warp(img, ops):
    """ops: dict(c=(x,y), r=(rx,ry) หรือ r, d=(dx,dy), rot=องศา, s=(sx,sy), p=(จุดหมุน))  พิกัดเป็นสัดส่วนของภาพ
    r, d เป็นสัดส่วนของ 'ความกว้าง' ภาพ"""
    ih, iw = img.shape[:2]
    out = img.copy()
    for o in ops:
        rx, ry = (o["r"], o["r"]) if np.isscalar(o["r"]) else o["r"]
        rx, ry = rx * iw, ry * iw
        cx, cy = o["c"][0] * iw, o["c"][1] * ih
        px, py = (o["p"][0] * iw, o["p"][1] * ih) if "p" in o else (cx, cy)
        dx, dy = (o.get("d", (0, 0))[0] * iw, o.get("d", (0, 0))[1] * iw)
        a = math.radians(o.get("rot", 0)); sx, sy = o.get("s", (1, 1))
        reach = 1.7 + (abs(dx) + abs(dy)) / min(rx, ry)
        x0, x1 = int(max(cx - rx * reach, 0)), int(min(cx + rx * reach, iw))
        y0, y1 = int(max(cy - ry * reach, 0)), int(min(cy + ry * reach, ih))
        if x1 <= x0 or y1 <= y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32))
        # แปลงย้อนกลับ: จุดปลายทาง → จุดต้นทาง
        qx, qy = xs - dx - px, ys - dy - py
        ca, sa = math.cos(-a), math.sin(-a)
        qx, qy = qx * ca - qy * sa, qx * sa + qy * ca
        qx, qy = qx / sx + px, qy / sy + py
        dn = np.sqrt(((xs - cx - dx) / rx) ** 2 + ((ys - cy - dy) / ry) ** 2)
        w = 1 - smoothstep(0.8, 1.7, dn)
        mx = (xs + w * (qx - xs)).astype(np.float32); my = (ys + w * (qy - ys)).astype(np.float32)
        out[y0:y1, x0:x1] = cv2.remap(out, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out

# ---------- เอฟเฟกต์วาด ----------
class FX:
    def __init__(s, im):
        s.iw, s.ih = im.size
        s.lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.lay)
        s.lw = max(2, int(s.iw * 0.0032))
    def P(s, x, y): return x * s.iw, y * s.ih
    def poly(s, pts, fill, a=255, outline=True):
        f = fill + (a,) if len(fill) == 3 else fill
        s.d.polygon(pts, fill=f, outline=(K + (a,)) if outline else None, width=s.lw if outline else 0)
    def sweat(s, x, y, size, k):
        """หยดเหงื่อไหลลง k=0..1"""
        if not 0 < k < 1: return
        a = int(255 * min(1, k * 6, (1 - k) * 4))
        cx, cy = s.P(x, y); cy += k * size * s.iw * 2.2; r = size * s.iw * (0.7 + 0.3 * min(1, k * 4))
        pts = [(cx + r * 0.62 * math.sin(t) * math.sin(t / 2), cy - r * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 40)]
        s.poly(pts, (150, 205, 245), a)
        s.d.ellipse([cx - r * .18, cy + r * .1, cx + r * .02, cy + r * .45], fill=(255, 255, 255, a))
    def paper(s, x, y, w, ang, a=255):
        cx, cy = s.P(x, y); w *= s.iw; h = w * 1.25
        ca, sa = math.cos(ang), math.sin(ang)
        R_ = lambda u, v: (cx + u * ca - v * sa, cy + u * sa + v * ca)
        s.poly([R_(-w/2, -h/2), R_(w/2, -h/2), R_(w/2, h/2), R_(-w/2, h/2)], (250, 244, 228), a)
        for k in (-0.25, 0, 0.25):
            s.d.line([R_(-w*.32, k*h), R_(w*.3, k*h)], fill=(140, 130, 120, a), width=max(1, s.lw // 2))
    def petal(s, x, y, size, ang, a=255):
        cx, cy = s.P(x, y); r = size * s.iw
        pts = []
        for t in np.linspace(0, 2 * math.pi, 24):
            u, v = r * math.cos(t), r * 0.55 * math.sin(t) * (1 - 0.35 * math.cos(t))
            if abs(t - math.pi) < 0.35: u *= 0.75                       # รอยหยักปลายกลีบ
            pts.append((cx + u * math.cos(ang) - v * math.sin(ang), cy + u * math.sin(ang) + v * math.cos(ang)))
        s.d.polygon(pts, fill=(250, 182, 200, a), outline=(205, 105, 135, a), width=max(1, s.lw // 2))
    def coin(s, x, y, size, a=255):
        cx, cy = s.P(x, y); r = size * s.iw
        s.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(232, 178, 52, a), outline=K + (a,), width=s.lw)
        q = r * 0.28; s.d.rectangle([cx - q, cy - q, cx + q, cy + q], fill=(140, 95, 20, a))
    def star(s, x, y, size, a=255, col=(255, 248, 200)):
        cx, cy = s.P(x, y); r = size * s.iw
        pts = []
        for i in range(8):
            rr = r if i % 2 == 0 else r * 0.22; t = i * math.pi / 4
            pts.append((cx + rr * math.sin(t), cy - rr * math.cos(t)))
        s.d.polygon(pts, fill=col + (a,))
    def leaf(s, x, y, size, ang, a=255):
        cx, cy = s.P(x, y); r = size * s.iw
        pts = [(cx + r * math.cos(t) * math.cos(ang) - r * .4 * math.sin(t) ** 3 * math.sin(ang) * 2,
                cy + r * math.cos(t) * math.sin(ang) + r * .4 * math.sin(t) ** 3 * math.cos(ang) * 2)
               for t in np.linspace(0, 2 * math.pi, 24)]
        s.poly(pts, (176, 122, 62), a)
    def puff(s, x, y, size, k):
        if not 0 < k < 1: return
        a = int(200 * (1 - k)); cx, cy = s.P(x, y); r = size * s.iw * (0.5 + k)
        for ox, oy, f in ((0, 0, 1), (-.7, .2, .7), (.7, .25, .75), (.2, -.45, .6)):
            rr = r * f; s.d.ellipse([cx + ox * r - rr, cy + oy * r - rr, cx + ox * r + rr, cy + oy * r + rr],
                                    fill=(245, 240, 228, a), outline=(120, 110, 100, a), width=max(1, s.lw // 2))
    def moth(s, x, y, size, flap, a=255):
        cx, cy = s.P(x, y); r = size * s.iw; f = 0.35 + 0.65 * abs(math.sin(flap))
        for sgn in (-1, 1):
            s.poly([(cx, cy), (cx + sgn * r, cy - r * f), (cx + sgn * r * 0.8, cy + r * 0.25)], (150, 140, 128), a)
    def rays(s, x, y, n, length, rot, a):
        cx, cy = s.P(x, y); L = length * s.iw
        for i in range(n):
            t = rot + i * 2 * math.pi / n; dt = math.pi / n * 0.45
            s.d.polygon([(cx, cy), (cx + L * math.cos(t - dt), cy + L * math.sin(t - dt)),
                         (cx + L * math.cos(t + dt), cy + L * math.sin(t + dt))], fill=(255, 236, 160, a))
    def glow(s, x, y, size, a):
        cx, cy = s.P(x, y); r = size * s.iw
        for i in range(12, 0, -1):
            rr = r * i / 12; s.d.ellipse([cx - rr, cy - rr * .7, cx + rr, cy + rr * .7], fill=(255, 245, 200, int(a / 12)))
    def done(s, im):
        im = im.convert("RGBA"); im.alpha_composite(s.lay); return im.convert("RGB")

def cyc(u, period, offset=0):   # 0..1 วนซ้ำ
    return ((u + offset) % period) / period

def head(c, r, piv, rot=0, d=(0, 0), s=(1, 1)):
    return dict(c=c, r=r, p=piv, rot=rot, d=d, s=s)

# ---------- ฉาก (u = วินาทีในบรรทัด, D = ความยาวบรรทัด) ----------
def L01(u, D):     # s01 ซามูไรสั่นข้างกองบิล
    ops = [head((.38, .47), .2, (.38, .66), rot=1.6 * math.sin(u * 23), d=(.003 * math.sin(u * 41), 0)),
           dict(c=(.76, .42), r=(.17, .45), p=(.76, .95), rot=1.3 * math.sin(u * 4.5))]
    def fx(f):
        rnd = random.Random(1)
        for i in range(12):
            t0 = rnd.uniform(-1.5, 1.2); k = (u - t0) / 1.8
            if 0 < k < 1:
                x = rnd.uniform(.55, .95) + .06 * math.sin(k * 7 + i) - .15 * k
                f.paper(x, .05 + k * .95, rnd.uniform(.07, .1), k * rnd.uniform(4, 9) + i, int(255 * min(1, (1 - k) * 6)))
        f.sweat(.25, .40, .022, cyc(u, 1.1)); f.sweat(.53, .36, .018, cyc(u, 1.3, .5))
    return "s01", ops, fx

def L02(u, D):     # s02 หาวบนม้านั่ง กลีบซากุระปลิว
    ops = [head((.55, .52), .1, (.55, .62), rot=4 * math.sin(u * 1.2), d=(0, -.004 * math.sin(u * 1.2))),
           dict(c=(.52, .67), r=(.13, .07), p=(.52, .76), s=(1, 1 + .015 * math.sin(u * 2.2)))]
    def fx(f):
        rnd = random.Random(2)
        for i in range(30):
            sp, ph = rnd.uniform(.08, .16), rnd.random()
            k = (ph + u * sp) % 1
            x = rnd.uniform(.2, 1.2) - k * .6 + .03 * math.sin(u * 2 + i); y = -.05 + k * 1.1
            f.petal(x, y, rnd.uniform(.012, .02), u * rnd.uniform(1, 3) + i)
    return "s02", ops, fx

def L03(u, D, zoom=False):   # s03 ซามูไรแบกกระสอบ งง ? / ผู้ดูแลยิ้ม
    ops = [head((.33, .38), .085, (.33, .47), rot=7 * math.sin(u * 1.4)),
           dict(c=(.33, .27), r=.05, d=(0, -.012 * abs(math.sin(u * 3.5)))),
           dict(c=(.37, .56), r=(.13, .11), d=(0, .004 * math.sin(u * 6))),
           head((.68, .52), .08, (.68, .6), rot=3 * math.sin(u * 2.4))]
    def fx(f):
        f.sweat(.41, .33, .015, cyc(u, 1.4)); f.sweat(.27, .35, .012, cyc(u, 1.7, .8))
    return "s03", ops, fx

def L04(u, D): return L03(u + 3, D, True)

def L05(u, D):     # s05 แลกข้าวเป็นเหรียญ 3 เหรียญ
    ops = [head((.42, .41), .085, (.42, .5), d=(0, .008 * ease(u / D)), rot=-3 * ease(u / D)),
           head((.70, .39), .085, (.70, .48), rot=3 * math.sin(u * 2.6))]
    def fx(f):
        for i in range(3):
            k = ease((u - 0.8 - i * 0.6) / 0.6)
            if u > 0.8 + i * 0.6:
                f.coin(.68 - .1 * k - i * .03, .575 + .006 * i, .018)
            if 0 < u - 1.4 - i * 0.6 < 0.35:
                f.star(.58 - i * .03, .56, .03 * (1 - (u - 1.4 - i * .6) / .35))
        if int(u * 8) % 2 == 0: f.star(.76 + .03 * math.sin(u * 9), .555, .008)   # ลูกคิดดีด
        f.sweat(.49, .36, .015, cyc(u, 1.5))
    return "s05", ops, fx

def L06(u, D):     # s06 ซามูไรอ้อนวอน พ่อค้ายื่นสัญญา ฟองความคิดเต้น
    ops = [head((.42, .44), .085, (.44, .56), rot=5 * math.sin(u * 3)),
           head((.73, .37), .085, (.73, .46), rot=-3 * math.sin(u * 2)),
           dict(c=(.82, .2), r=(.11, .075), s=(1 + .05 * math.sin(u * 4),) * 2),
           dict(c=(.63, .55), r=.05, d=(0, .004 * math.sin(u * 3)))]
    def fx(f):
        for j, (x, y) in enumerate(((.34, .40), (.50, .38))):
            k = cyc(u, .9, j * .45)
            f.sweat(x + (k * .03 if j else -k * .03), y - .02 * math.sin(k * math.pi), .012, k)
    return "s06", ops, fx

def L07(u, D):     # s07 การ์ตูน 3 ช่อง: หนี้พอก กระดาษหล่นทับกอง
    ops = [head((.25, .11), .065, (.25, .17), rot=3 * math.sin(u * 2)),
           head((.27, .43), .065, (.27, .49), rot=-3 * ease(u / D)),
           head((.73, .43), .065, (.73, .49), d=(0, -.004 * abs(math.sin(u * 4)))),
           head((.27, .76), .065, (.27, .82), d=(0, .006 * ease(u / D))),
           head((.75, .75), .065, (.75, .81), rot=4 * math.sin(u * 5))]
    def fx(f):
        for i in range(6):
            k = (u - i * 0.7) / 0.5
            if 0 < k < 1: f.paper(.55 + .02 * math.sin(i), .37 + .1 * ease(k), .07, .3 * (1 - k) * math.sin(i * 2))
        f.sweat(.32, .40, .01, cyc(u, 1.2)); f.sweat(.33, .72, .01, cyc(u, 1.4, .6))
    return "s07", ops, fx

def L08(u, D):     # s08 ทำร่ม โคมแกว่ง
    ops = [head((.55, .5), .075, (.55, .57), rot=4 * math.sin(u * 2)),
           dict(c=(.42, .62), r=.05, d=(.006 * math.sin(u * 5), .003 * math.cos(u * 5)))]
    for i, (x, y) in enumerate(((.2, .2), (.41, .21), (.62, .15), (.8, .2), (.57, .27))):
        ops.append(dict(c=(x, y), r=.065, p=(x, y - .06), rot=3 * math.sin(u * 1.5 + i)))
    def fx(f):
        rnd = random.Random(8)
        for i in range(25):
            x = (rnd.random() + .01 * math.sin(u + i)) % 1; y = (rnd.random() - u * rnd.uniform(.004, .012)) % 1
            f.d.ellipse([x * f.iw - 3, y * f.ih - 3, x * f.iw + 3, y * f.ih + 3], fill=(255, 245, 210, 120))
        f.sweat(.6, .46, .011, cyc(u, 1.8))
    return "s08", ops, fx

def L09(u, D): return L08(u + 2, D)

def L10(u, D):     # s07 ช่องล่าง: พ่อค้าหัวเราะ เงินเด้ง
    ops = [head((.75, .75), .065, (.75, .81), d=(0, -.005 * abs(math.sin(u * 8))), rot=3 * math.sin(u * 4)),
           head((.27, .76), .065, (.27, .82), rot=-4 * ease(u / D))]
    def fx(f):
        rnd = random.Random(10)
        for i in range(10):
            k = cyc(u, 1.2, rnd.random())
            x0 = rnd.uniform(.42, .6); f.coin(x0 + (k - .5) * .1 * rnd.choice((-1, 1)), .86 - .1 * math.sin(k * math.pi), .012, int(255 * min(1, (1 - k) * 4)))
        for i in range(6):
            k = cyc(u, .8, i * .13); f.star(rnd.uniform(.4, .65), rnd.uniform(.8, .92), .015 * math.sin(k * math.pi))
        f.sweat(.32, .72, .01, cyc(u, 1.3))
    return "s07", ops, fx

def L11(u, D):     # s11 ประกาศล้างหนี้: แสงหมุน เรืองแสง ประกาย
    ops = [head((.47, .17), .06, (.47, .23), d=(0, -.002 * math.sin(u * 2)))]
    for i, (x, y) in enumerate(((.12, .72), (.37, .72), (.62, .74), (.87, .72))):
        ops.append(dict(c=(x, y), r=(.11, .08), d=(0, -.003 * abs(math.sin(u * 2 + i)))))
    def fx(f):
        f.rays(.5, .3, 14, .75, u * .25, 30 + int(12 * math.sin(u * 2)))
        f.glow(.5, .33, .32 + .03 * math.sin(u * 3), 120)
        rnd = random.Random(11)
        for i in range(10):
            k = cyc(u, 1.1, rnd.random()); f.star(rnd.uniform(.3, .7), rnd.uniform(.22, .42), .02 * math.sin(k * math.pi))
    return "s11", ops, fx

def L12(u, D):     # s11 ฝูงชนเฮ กระโดด (กระดาษสีวาดทับทีหลัง)
    ops = []
    for i, (x, y) in enumerate(((.12, .72), (.37, .72), (.62, .74), (.87, .72), (.25, .9), (.75, .9), (.5, .86))):
        ops.append(dict(c=(x, y), r=(.12, .085), d=(0, -.016 * abs(math.sin(u * 6 + i * 1.3)))))
    def fx(f):
        f.rays(.5, .3, 14, .75, (u + 7) * .25, 30)
        f.glow(.5, .33, .32, 110)
    return "s11", ops, fx

def L13(u, D):     # s13 ถนนร้าง ลมพัด ปิดประตูหนี
    k = ease(u / D)
    ops = [head((.33, .52), .07, (.33, .58), rot=-4 * k, d=(0, .004 * k)),
           dict(c=(.53, .66), r=(.04, .05), p=(.52, .6), rot=10 * math.sin(u * 3)),
           dict(c=(.57, .44), r=.035, d=(-.03 * k, 0)), dict(c=(.83, .47), r=.04, d=(.03 * k, 0)),
           dict(c=(.08, .44), r=.03, d=(-.03 * k, 0))]
    def fx(f):
        rnd = random.Random(13)
        for i in range(9):
            kk = cyc(u, rnd.uniform(1.6, 2.6), rnd.random())
            f.leaf(-.1 + kk * 1.2, rnd.uniform(.3, .9) + .04 * math.sin(kk * 9 + i), .018, kk * 12 + i)
        for i in range(3):
            f.puff(rnd.uniform(.4, .9), rnd.uniform(.6, .75), .025, cyc(u, 1.6, i * .5))
    return "s13", ops, fx

def L14(u, D):     # s14 ดาบคม กระเป๋าแบน: ประกายดาบ แมลงบินออกจากกระเป๋า
    ops = [head((.6, .4), .1, (.6, .5), rot=3 * math.sin(u * 2), d=(0, -.003 * math.sin(u * 2))),
           dict(c=(.85, .6), r=(.05, .06), p=(.85, .53), rot=8 * math.sin(u * 2.5))]
    def fx(f):
        g = cyc(u, 1.6)
        bx, by = .38 + (.53 - .38) * g, .44 + (.12 - .44) * g
        f.star(bx, by, .03 * math.sin(g * math.pi), 230, (255, 255, 255))
        f.star(.5, .14, .05 + .015 * math.sin(u * 6), 255)
        for i in range(4):
            k = cyc(u, 2.2, i * .25)
            f.moth(.85 + .06 * math.sin(k * 8 + i) + .05 * k, .62 - .3 * k, .012, u * 20 + i, int(255 * min(1, (1 - k) * 4, k * 8)))
    return "s14", ops, fx

# ---------- หุ่นเชิด AnimatedDrawings (ตัวละครขยับทั้งตัว) ----------
PDIR = os.path.abspath(f"{HERE}/../puppet2/build")
PUPPET = {13: ("sam13", "s13")}        # บรรทัด: (ชื่อตัวละคร, ภาพฉาก)
STYLE = os.environ.get("STYLE", "ad")    # ad = AnimatedDrawings, rigid = หุ่นชิ้นแข็ง (แบบ C01)
_rig = {}
def rigid(name):
    if name not in _rig:
        sys.path.insert(0, os.path.abspath(f"{HERE}/../puppet2")); import rigid as RG
        _rig[name] = RG.RIGS[name]()
    return _rig[name]
_pup = {}
def puppet(name, scene):
    if name not in _pup:
        fr = np.load(f"{PDIR}/{name}_motion_{name}.npz")["frames"]
        ys, xs = np.nonzero(fr[0][..., 3] > 0); b0 = (xs.min(), ys.min(), xs.max(), ys.max())
        bx = list(map(int, open(f"{PDIR}/{name}_box.txt").read().split()))
        m = np.array(Image.open(f"{PDIR}/{name}_mask.png")) > 127
        my, mx = np.nonzero(m); bm = (bx[0] + mx.min(), bx[1] + my.min(), bx[0] + mx.max(), bx[1] + my.max())
        sc = (bm[3] - bm[1]) / (b0[3] - b0[1])
        ox = (bm[0] + bm[2]) / 2 - sc * (b0[0] + b0[2]) / 2; oy = bm[3] - sc * b0[3]
        bg = np.asarray(Image.open(f"{PDIR}/{scene}_{name}_bg.png").convert("RGB"))
        ih, iw = bg.shape[:2]
        _pup[name] = dict(fr=fr, sc=sc, ox=ox, oy=oy, bg=bg, box=(bm[0] / iw, bm[1] / ih, bm[2] / iw, bm[3] / ih))
    return _pup[name]

SCENES = [L01, L02, L03, L04, L05, L06, L07, L08, L09, L10, L11, L12, L13, L14]

# ---------- ประกอบเฟรม ----------
def scene_view(i, t):
    l = R.lines[i]; D = l["e"] - l["t"]; u = t - l["t"]
    name, ops, fx = SCENES[i](u, D)
    if i + 1 in PUPPET:
        pp = puppet(*PUPPET[i + 1]); x0, y0, x1, y1 = pp["box"]
        ops = [o for o in ops if not (x0 <= o["c"][0] <= x1 and y0 <= o["c"][1] <= y1)]   # ส่วนของตัวละครให้หุ่นขยับแทน
        im = Image.fromarray(warp(pp["bg"], ops))
        im = im.convert("RGBA")
        if STYLE == "rigid":
            ch, bx = rigid(PUPPET[i + 1][0]).layer(u, D)
            im.alpha_composite(ch, (bx[0], bx[1]))
        else:
            fr = pp["fr"][min(int(u * 30), len(pp["fr"]) - 1)]
            ch = Image.fromarray(fr).resize((int(fr.shape[1] * pp["sc"]), int(fr.shape[0] * pp["sc"])), Image.LANCZOS)
            im.paste(ch, (int(pp["ox"]), int(pp["oy"])), ch)
        im = im.convert("RGB")
    else:
        im = Image.fromarray(warp(base(name), ops))
    f = FX(im); fx(f); im = f.done(im)
    sw, sh = im.size
    (x0, y0, z0), (x1, y1, z1) = l["cam"]
    k = ease(u / D)
    cx, cy, z = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, z0 + (z1 - z0) * k
    cw, ch = sw / z, sh / z
    left = min(max(cx * sw - cw / 2, 0), sw - cw); top = min(max(cy * sh - ch / 2, 0), sh - ch)
    return im.resize((W, H), Image.BICUBIC, box=(left, top, left + cw, top + ch))

def frame_at(t):
    i = max(j for j, l in enumerate(R.lines) if l["t"] <= t)
    l = R.lines[i]
    f = scene_view(i, t)
    if i > 0 and t - l["t"] < XFADE:
        f = Image.blend(scene_view(i - 1, t), f, (t - l["t"]) / XFADE)
    if l.get("fx") == "confetti":
        R.confetti(f, t - l["t"])
    f = f.convert("RGBA"); f.alpha_composite(R.era, (36, 48))
    c = R.caps[i]; p = min(1, (t - l["t"]) / 0.18)
    s = 0.8 + 0.2 * (1 - (1 - p) ** 3) + 0.05 * math.sin(math.pi * p)
    cc = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))), Image.BICUBIC)
    if p < 1: cc.putalpha(cc.getchannel("A").point(lambda v: int(v * p)))
    f.alpha_composite(cc, ((W - cc.width) // 2, 1640 - cc.height // 2))
    return f.convert("RGB")

if __name__ == "__main__":
    os.makedirs(f"{HERE}/build", exist_ok=True)
    if sys.argv[1] == "stills":
        for s in sys.argv[2:]:
            frame_at(float(s)).save(f"{HERE}/build/still_{float(s):04.1f}.png")
    else:
        out = f"{HERE}/a5_code_full.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", f"{PROJ}/assets/voice.wav",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                               "-c:a", "aac", "-b:a", "192k", "-af", "apad", "-t", str(R.END),
                               "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        n = int(R.END * FPS)
        for k in range(n):
            ff.stdin.write(frame_at(k / FPS).tobytes())
            if k % 150 == 0: print(f"{k}/{n}", flush=True)
        ff.stdin.close(); ff.wait(); print("เสร็จ", out)
