"""C01 แบบหุ่นเชิด: ใช้ภาพซามูไรที่ผู้ใช้เจน (refs/samurai-ref.jpg) ตัดเป็นชิ้น แล้วขยับด้วยโค้ด
ใช้: python3 c01_puppet.py [เวลา...]   (ไม่ใส่เวลา = เรนเดอร์ทุกเฟรมลง build/)
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
A5 = os.path.dirname(HERE)
W, H, FPS, DUR = 1080, 1920, 30, 4.0
K = (27, 27, 27)
SS = 2  # supersample สำหรับเส้นที่วาดเอง

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def seg(t, a, b): return ease((t - a) / (b - a))
def lerp(a, b, k): return a + (b - a) * k

# ---------- ตัดชิ้นหุ่นจากภาพอ้างอิง ----------
src = Image.open(os.path.join(A5, "refs/samurai-ref.jpg")).convert("RGB").crop((300, 100, 960, 1449))
ff = src.copy()
cw, ch = ff.size
for seed in [(2,2),(cw-3,2),(2,ch-3),(cw-3,ch-3),(cw//2,ch-3),(2,ch//2),(cw-3,ch//2),(cw//2,2)]:
    ImageDraw.floodfill(ff, seed, (255, 0, 255), thresh=28)
a = np.array(ff)
alpha = ~((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255))
alpha_img = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
full = src.convert("RGBA"); full.putalpha(alpha_img)

NECK_Y = 400                     # เส้นตัดหัว/ตัว (พิกัดภาพตัด)
HEAD_C = (308, 240)              # จุดกลางหัว
IVORY = src.getpixel((308, 150))

head = full.copy(); hb = np.array(head); hb[NECK_Y:, :, 3] = 0; head = Image.fromarray(hb)
body = full.copy(); bb = np.array(body); bb[:NECK_Y, :, 3] = 0; body = Image.fromarray(bb)

# มือ (ไว้แปะทับม้วนกระดาษ): พิกเซลสีงาช้าง + ขอบดำรอบ ๆ ในกรอบมือ
def hand_patch(box):
    x0, y0, x1, y1 = box
    reg = np.array(src.crop(box)).astype(int)
    iv = (reg.sum(-1) > 600)
    m = Image.fromarray((iv * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(11))
    m = Image.fromarray(np.minimum(np.array(m), np.array(alpha_img.crop(box))))
    pch = src.crop(box).convert("RGBA"); pch.putalpha(m)
    return pch, (x0, y0)
hands = [hand_patch((70, 730, 150, 870)), hand_patch((465, 740, 550, 870))]

# ลบหน้าเดิม (คิ้ว ตา ปาก) ให้เป็นสีงาช้างเรียบ แล้ววาดสีหน้าใหม่ได้
blank = head.copy()
d = ImageDraw.Draw(blank)
for box in [(212, 180, 274, 214), (342, 180, 404, 214), (232, 218, 264, 258), (352, 218, 384, 258), (274, 300, 342, 324)]:
    d.ellipse(box, fill=IVORY + (255,))

def face_layer(kind, look):
    """วาดคิ้ว ตา ปาก บนแผ่นใส ขนาดเท่าภาพตัว (supersample)"""
    L = Image.new("RGBA", (cw * SS, ch * SS), (0, 0, 0, 0))
    g = ImageDraw.Draw(L)
    s = SS
    ey = 237 + look * 16
    for ex in (247, 368):
        g.ellipse([(ex - 9) * s, (ey - 13) * s, (ex + 9) * s, (ey + 13) * s], fill=K)
    if kind == "worried":
        g.line([(218 * s, 206 * s), (268 * s, 186 * s)], fill=K, width=10 * s)
        g.line([(348 * s, 186 * s), (398 * s, 206 * s)], fill=K, width=10 * s)
        pts = [((285 + i * 2) * s, (314 + 5 * math.sin(i / 3.2)) * s) for i in range(0, 25)]
        g.line(pts, fill=K, width=6 * s, joint="curve")
    else:
        g.arc([218 * s, 190 * s, 270 * s, 214 * s], 200, 340, fill=K, width=10 * s)
        g.arc([346 * s, 190 * s, 398 * s, 214 * s], 200, 340, fill=K, width=10 * s)
        g.line([(286 * s, 312 * s), (330 * s, 312 * s)], fill=K, width=6 * s)
    return L.resize((cw, ch), Image.LANCZOS)

FACES = {}
def head_with(kind, look):
    key = (kind, round(look, 2))
    if key not in FACES:
        h = blank.copy()
        h.alpha_composite(face_layer(kind, look))
        # ตัดหน้าออกนอกหัวกลม (กันเส้นล้น)
        FACES[key] = h
    return FACES[key]

# ---------- ฉากหลัง ----------
bg_path = os.path.join(HERE, "build", "bg_c01.png")
BG = Image.open(bg_path).convert("RGBA")

OX, OY = 540 - 308, 1700 - 1150        # วางตัวละคร: กลางตัว x=540, เท้าที่ y=1700

def draw_paper(canvas, t, dy):
    """ม้วนบิล: ไม้ม้วนระหว่างมือ กระดาษห้อยลงพื้น แล้วไหลมาหากล้อง"""
    k = seg(t, 0.35, 1.5)
    S = SS
    L = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(L)
    top = OY + 805 + dy
    x0, x1 = OX + 150, OX + 470
    bottom = lerp(top + 30, OY + 1150, clamp(k * 1.6))
    paper = (251, 246, 230)
    g.rectangle([x0 * S, top * S, x1 * S, bottom * S], fill=paper, outline=K, width=7 * S)
    y = top + 40
    while y < bottom - 12:
        g.line([((x0 + 26) * S, y * S), ((x1 - 40 - (y * 7) % 60) * S, y * S)], fill=(185, 178, 160), width=4 * S)
        y += 34
    kf = clamp((k - 0.62) / 0.38)
    if kf > 0:
        y0, y1 = OY + 1150, lerp(OY + 1150, 1890, ease(kf))
        w0, w1 = (x1 - x0) / 2, lerp((x1 - x0) / 2, 230, ease(kf))
        cx = (x0 + x1) / 2
        g.polygon([((cx - w0) * S, y0 * S), ((cx + w0) * S, y0 * S), ((cx + w1) * S, y1 * S), ((cx - w1) * S, y1 * S)], fill=paper, outline=K, width=7 * S)
        for i in range(1, 6):
            yy, ww = lerp(y0, y1, i / 6), lerp(w0, w1, i / 6)
            g.line([((cx - ww * 0.7) * S, yy * S), ((cx + ww * 0.3) * S, yy * S)], fill=(185, 178, 160), width=4 * S)
        ry = 20 + 18 * ease(kf)
        g.ellipse([(cx - w1 - 8) * S, (y1 - ry) * S, (cx + w1 + 8) * S, (y1 + ry) * S], fill=(239, 230, 206), outline=K, width=7 * S)
    # ไม้ม้วน
    g.rounded_rectangle([(OX + 115) * S, (top - 16) * S, (OX + 505) * S, (top + 16) * S], radius=14 * S, fill=(199, 154, 85), outline=K, width=6 * S)
    canvas.alpha_composite(L.resize((W, H), Image.LANCZOS))

def sweat(canvas, k, hx, hy):
    if k <= 0.15: return
    S = SS
    L = Image.new("RGBA", (300 * S, 300 * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(L)
    r = 34 * (0.4 + 0.6 * k)
    cx, cy = 150, 150
    # หยดน้ำ: x = sin(a)·sin(a/2), y = cos(a)  (ปลายแหลมอยู่บน)
    pts = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        pts.append(((cx + r * 0.95 * math.sin(a) * math.sin(a / 2)) * S, (cy - r * 1.3 * math.cos(a)) * S))
    g.polygon(pts, fill=(124, 198, 242), outline=K, width=5 * S)
    g.ellipse([(cx - r * 0.35) * S, (cy + r * 0.1) * S, (cx - r * 0.05) * S, (cy + r * 0.55) * S], fill=(225, 244, 255))
    L = L.resize((300, 300), Image.LANCZOS)
    canvas.alpha_composite(L, (int(hx - 150), int(hy - 150)))

def frame(t):
    c = BG.copy()
    k_look = seg(t, 1.5, 2.0)
    k_worry = seg(t, 2.0, 2.35)
    k_sink = seg(t, 2.5, 3.1)
    breath = 3 * math.sin(t * 2.6)
    dy = 16 * k_sink + breath
    # ตัว
    c.alpha_composite(body, (OX, int(OY + dy)))
    draw_paper(c, t, dy)
    for pch, (hx, hy) in hands:
        c.alpha_composite(pch, (OX + hx, int(OY + hy + dy)))
    # หัว: ก้มเล็กน้อย + เปลี่ยนสีหน้า
    kind = "worried" if k_worry > 0.5 else "calm"
    hd = head_with(kind, k_look)
    ang = -6 * k_look * (1 - 0.3 * k_sink)
    pivot = (308, NECK_Y)
    hr = hd.rotate(ang, resample=Image.BICUBIC, center=pivot)
    c.alpha_composite(hr, (OX, int(OY + dy + 10 * k_look + 6 * k_sink)))
    sweat(c, k_worry, OX + 500, OY + 190 + dy + 10 * k_look)
    return c.convert("RGB")

if __name__ == "__main__":
    out = os.path.join(HERE, "build", "C01")
    os.makedirs(out, exist_ok=True)
    times = [float(x) for x in sys.argv[1:]] or [i / FPS for i in range(int(DUR * FPS))]
    for i, t in enumerate(times):
        frame(t).save(os.path.join(out, f"f{i:04d}.png"))
    print(len(times), "frames")
