"""หุ่นชิ้นแข็งจากแผ่น 3 มุมของผู้ใช้ (refs/samurai-ref.jpg, refs/merchant-ref.jpg)
แต่ละตัว = ตัว + หัว (หมุนรอบคอ) + มือ (แปะทับของที่ถือ) + สีหน้าวาดด้วยโค้ด
ไม่มีการยืดภาพ: ขยับด้วยการหมุน/เลื่อน/ย่อขยายทั้งชิ้นเท่านั้น
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
A5 = os.path.dirname(HERE)
K = (27, 27, 27)
SS = 3          # supersample สำหรับเส้นหน้า
M = 260         # ขอบเผื่อรอบตัว (ให้หัวหมุน/ของที่ถือยื่นออกได้)


def cut(ref, box, thresh=28):
    src = Image.open(os.path.join(A5, "refs", ref)).convert("RGB").crop(box)
    ff = src.copy(); cw, ch = ff.size
    for s in [(2, 2), (cw - 3, 2), (2, ch - 3), (cw - 3, ch - 3), (cw // 2, ch - 3), (2, ch // 2), (cw - 3, ch // 2), (cw // 2, 2)]:
        ImageDraw.floodfill(ff, s, (255, 0, 255), thresh=thresh)
    a = np.array(ff)
    alpha = ~((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255))
    al = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    return src, al


def recolor(src, h_from, h_to, width=30, sat=1.0, val=1.0, smin=50):
    """เปลี่ยนสีเสื้อผ้า: หมุน hue เฉพาะพิกเซลที่ hue ใกล้ h_from (องศา)"""
    hsv = np.array(src.convert("HSV")).astype(np.float32)
    h = hsv[..., 0] * 360 / 255
    d = np.abs((h - h_from + 180) % 360 - 180)
    m = (d < width) & (hsv[..., 1] > smin) & (hsv[..., 2] > 25)
    hsv[..., 0] = np.where(m, ((h + (h_to - h_from)) % 360) * 255 / 360, hsv[..., 0])
    hsv[..., 1] = np.where(m, np.clip(hsv[..., 1] * sat, 0, 255), hsv[..., 1])
    hsv[..., 2] = np.where(m, np.clip(hsv[..., 2] * val, 0, 255), hsv[..., 2])
    return Image.fromarray(hsv.astype(np.uint8)).convert("RGB") if False else Image.merge("HSV", [Image.fromarray(hsv[..., i].astype(np.uint8)) for i in range(3)]).convert("RGB")


class Puppet:
    def __init__(self, ref, box, neck_y, pivot_x, feet_y, face=None, blank=(), hands=(), rec=None, thresh=28, hat=None):
        src, al = cut(ref, box, thresh)
        if rec: src = recolor(src, *rec)
        self.src = src
        self.cw, self.ch = src.size
        full = src.convert("RGBA"); full.putalpha(al)
        self.full = full
        self.neck_y, self.px, self.feet_y = neck_y, pivot_x, feet_y
        hb = np.array(full); hb[neck_y:, :, 3] = 0
        self.head = Image.fromarray(hb).crop((0, 0, self.cw, neck_y + 120))
        bb = np.array(full); bb[:neck_y, :, 3] = 0
        self.body = Image.fromarray(bb)
        self.face = face
        self.waist = (pivot_x, int(feet_y * 0.58))
        self.hat = hat
        if face:
            ivory = src.getpixel(face["ivory"])
            d = ImageDraw.Draw(self.head)
            for b in blank:
                d.ellipse(b, fill=ivory + (255,))
        self.hands = []
        for box_ in hands:
            x0, y0, x1, y1 = box_
            reg = np.array(src.crop(box_)).astype(int)
            iv = reg.sum(-1) > 600
            m = Image.fromarray((iv * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(11))
            m = Image.fromarray(np.minimum(np.array(m), np.array(al.crop(box_))))
            pch = src.crop(box_).convert("RGBA"); pch.putalpha(m)
            self.hands.append((pch, (x0, y0)))
        self.cache = {}

    # ---------- สีหน้า ----------
    def head_img(self, kind, look=0.0, blink=False):
        key = (kind, round(look, 1), blink)
        if key in self.cache: return self.cache[key]
        h = self.head.copy()
        if self.face:
            L = Image.new("RGBA", (h.width * SS, h.height * SS), (0, 0, 0, 0))
            draw_face(ImageDraw.Draw(L), self.face, kind, look, blink)
            h.alpha_composite(L.resize(h.size, Image.LANCZOS))
        if self.hat: self.hat(h)
        if len(self.cache) > 80: self.cache.clear()
        self.cache[key] = h
        return h

    def pose(self, face="calm", look=0.0, head_ang=0.0, head_dy=0.0, blink=False, held=None, front=None, hands=True, bow=0.0):
        """ประกอบหุ่นบนผืนใสพิกัดเดิม (+ขอบ M) คืน RGBA"""
        C = Image.new("RGBA", (self.cw + 2 * M, self.ch + 2 * M), (0, 0, 0, 0))
        C.alpha_composite(self.body, (M, M))
        if held: held(C, M, M)                      # ของที่ถือ (อยู่ใต้มือ)
        if hands:
            for pch, (x, y) in self.hands:
                C.alpha_composite(pch, (M + x, M + y))
        hd = self.head_img(face, look, blink)
        if head_ang: hd = hd.rotate(head_ang, resample=Image.BICUBIC, center=(self.px, self.neck_y))
        C.alpha_composite(hd, (M, int(M + head_dy)))
        if front: front(C, M, M)                     # ของที่อยู่หน้าสุด (เหงื่อ ฯลฯ)
        if bow:                                      # โค้ง: หมุนครึ่งบนรอบเอว (ชิ้นแข็ง)
            wy = M + self.waist[1]
            up = C.copy(); a = np.array(up); a[wy:, :, 3] = 0; up = Image.fromarray(a)
            lo = np.array(C); lo[:wy, :, 3] = 0; C = Image.fromarray(lo)
            C.alpha_composite(up.rotate(bow, resample=Image.BICUBIC, center=(M + self.waist[0], wy)))
        return C

    def place(self, canvas, img, x, y, scale=1.0, tilt=0.0, flip=False, alpha=1.0):
        """วางให้จุดกลางเท้า (px, feet_y) อยู่ที่ (x, y) บนฉาก"""
        ax, ay = M + self.px, M + self.feet_y
        if tilt: img = img.rotate(tilt, resample=Image.BICUBIC, center=(ax, ay))
        if flip:
            img = img.transpose(Image.FLIP_LEFT_RIGHT); ax = img.width - ax
        if scale != 1.0:
            img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.LANCZOS)
            ax, ay = ax * scale, ay * scale
        if alpha < 1: img.putalpha(img.getchannel("A").point(lambda v: int(v * alpha)))
        canvas.alpha_composite(img, (int(round(x - ax)), int(round(y - ay))))

    def draw(self, canvas, x, y, scale=1.0, tilt=0.0, flip=False, alpha=1.0, **kw):
        self.place(canvas, self.pose(**kw), x, y, scale, tilt, flip, alpha)


def draw_face(g, f, kind, look, blink):
    s = SS; u = f["u"]
    (lx, ly), (rx, ry) = f["eyes"]
    ly += look * 14 * u; ry += look * 14 * u
    ew, eh = f["ew"], f["eh"]
    bw = f["bw"]; by = f["by"] + look * 8 * u
    mx, my = f["mouth"]; mw = f["mw"]
    lw = int(9 * u * s); mlw = int(6 * u * s)
    P = lambda x, y: (x * s, y * s)
    # ---- ตา ----
    closed = blink or kind in ("yawn", "sleepy")
    for i, (ex, ey) in enumerate(((lx, ly), (rx, ry))):
        if kind in ("happy", "proud", "cheer"):
            g.arc([*P(ex - ew * 1.6, ey - eh * 0.6), *P(ex + ew * 1.6, ey + eh * 1.4)], 200, 340, fill=K, width=mlw)
        elif closed:
            g.arc([*P(ex - ew * 1.6, ey - eh * 1.2), *P(ex + ew * 1.6, ey + eh * 0.5)], 20, 160, fill=K, width=mlw)
        elif kind == "shock":
            R = eh * 1.5
            g.ellipse([*P(ex - R, ey - R), *P(ex + R, ey + R)], fill=(255, 255, 255), outline=K, width=mlw)
            g.ellipse([*P(ex - ew * 0.55, ey - ew * 0.55), *P(ex + ew * 0.55, ey + ew * 0.55)], fill=K)
        else:
            g.ellipse([*P(ex - ew, ey - eh), *P(ex + ew, ey + eh)], fill=K)
    # ---- คิ้ว ---- (side: -1 = ซ้ายของภาพ)
    for side, ex in ((-1, lx), (1, rx)):
        a, b = ex - bw, ex + bw            # ปลายนอก/ใน สลับตามข้าง
        inner, outer = (b, a) if side < 0 else (a, b)
        if kind in ("worried", "sad", "yawn"):
            yi, yo = by - 14 * u, by + 6 * u
        elif kind in ("stern", "sly"):
            yi, yo = by + 10 * u, by - 6 * u
        elif kind in ("shock",):
            yi, yo = by - 30 * u, by - 24 * u
        elif kind in ("happy", "proud", "cheer"):
            yi, yo = by - 8 * u, by - 4 * u
        else:
            yi, yo = by, by
        if kind in ("calm", "happy", "proud", "cheer", "shock", "sleepy"):
            mid = (yi + yo) / 2
            g.arc([*P(min(a, b), mid - 12 * u), *P(max(a, b), mid + 12 * u)], 200, 340, fill=K, width=lw)
        else:
            g.line([P(inner, yi), P(outer, yo)], fill=K, width=lw)
    # ---- ปาก ----
    RED = (178, 52, 48)
    if kind in ("happy", "cheer"):
        hw = mw * (1.3 if kind == "cheer" else 1.0)
        g.chord([*P(mx - hw, my - hw * 0.9), *P(mx + hw, my + hw * (1.1 if kind == "cheer" else 0.8))], 0, 180, fill=RED, outline=K, width=mlw)
    elif kind == "shock":
        g.ellipse([*P(mx - mw * 0.5, my - mw * 0.5), *P(mx + mw * 0.5, my + mw * 0.9)], fill=RED, outline=K, width=mlw)
    elif kind == "yawn":
        g.ellipse([*P(mx - mw * 0.6, my - mw * 0.7), *P(mx + mw * 0.6, my + mw * 1.2)], fill=RED, outline=K, width=mlw)
    elif kind == "worried":
        pts = [P(mx - mw + i * mw / 12, my + 5 * u * math.sin(i / 1.6)) for i in range(25)]
        g.line(pts, fill=K, width=mlw, joint="curve")
    elif kind == "sad":
        g.arc([*P(mx - mw, my), *P(mx + mw, my + mw)], 200, 340, fill=K, width=mlw)
    elif kind in ("proud", "sly"):
        g.arc([*P(mx - mw, my - mw * 0.8), *P(mx + mw, my + mw * 0.5)], 30, 150, fill=K, width=mlw)
    elif kind == "stern":
        g.line([P(mx - mw * 0.8, my + 4 * u), P(mx + mw * 0.8, my + 4 * u)], fill=K, width=mlw)
    else:  # calm / sleepy
        g.line([P(mx - mw, my), P(mx + mw, my)], fill=K, width=mlw)


# ---------- ตัวละคร ----------
SAM_FACE = dict(eyes=((247, 237), (368, 237)), ew=9, eh=13, by=200, bw=26, mouth=(308, 312), mw=22, u=1.0, ivory=(308, 150))
SAM_BLANK = [(212, 178, 274, 216), (342, 178, 404, 216), (232, 218, 264, 258), (352, 218, 384, 258), (272, 298, 344, 326)]
SAM_HANDS = [(70, 730, 150, 870), (465, 740, 550, 870)]
SAM = dict(ref="samurai-ref.jpg", box=(300, 100, 960, 1449), neck_y=400, pivot_x=308, feet_y=1240,
           face=SAM_FACE, blank=SAM_BLANK, hands=SAM_HANDS)

MER_FACE = dict(eyes=((260, 290), (425, 290)), ew=12, eh=15, by=228, bw=30, mouth=(343, 375), mw=40, u=1.4, ivory=(343, 330))
MER_BLANK = [(200, 205, 325, 248), (360, 205, 485, 248), (240, 266, 282, 314), (403, 266, 447, 314), (283, 352, 405, 392)]
MER = dict(ref="merchant-ref.jpg", box=(150, 120, 850, 1360), neck_y=478, pivot_x=343, feet_y=1215,
           face=MER_FACE, blank=MER_BLANK, hands=[(15, 740, 115, 890), (565, 740, 665, 890)])


def eboshi(h):
    """หมวกดำทรงสูงของขุนนาง"""
    S = 3; L = Image.new("RGBA", (h.width * S, h.height * S), (0, 0, 0, 0)); g = ImageDraw.Draw(L)
    pts = [(250, 120), (370, 120), (390, 20), (330, -40), (270, 10)]
    g.polygon([(x * S, (y + 30) * S) for x, y in pts], fill=(30, 30, 34), outline=K)
    g.line([(240 * S, 152 * S), (380 * S, 152 * S)], fill=(60, 60, 70), width=8 * S)
    h.alpha_composite(L.resize(h.size, Image.LANCZOS))


samurai = Puppet(**SAM)
merchant = Puppet(**MER)
# ตัวละครรอง = ตัวหลักเปลี่ยนสีเสื้อ
steward = Puppet(**SAM, rec=(230, 95, 40, 0.9, 1.25))                # ขุนนางคลังข้าว: เสื้อเขียวมะกอก
official = Puppet(**SAM, rec=(230, 285, 40, 1.0, 1.1), hat=eboshi)   # ข้าหลวงโชกุน: เสื้อม่วง + หมวก
seller = Puppet(**MER, rec=(125, 215, 30, 2.2, 1.1, 25))                  # พ่อค้าผ้า: เสื้อฟ้าคราม
# มุมข้าง/หลัง (ไม่เปลี่ยนสีหน้า)
sam_side = Puppet("samurai-ref.jpg", (980, 100, 1560, 1449), neck_y=390, pivot_x=320, feet_y=1240)
sam_side.waist = (215, 700)            # โค้งรอบหลังเอว: ด้านหน้าซ้อนทับ ไม่มีช่องโหว่
sam_back = Puppet("samurai-ref.jpg", (1640, 100, 2260, 1449), neck_y=400, pivot_x=310, feet_y=1235)
mer_side = Puppet("merchant-ref.jpg", (1030, 120, 1560, 1360), neck_y=470, pivot_x=270, feet_y=1215)


if __name__ == "__main__":
    out = os.path.join(HERE, "build"); os.makedirs(out, exist_ok=True)
    kinds = ["calm", "worried", "happy", "cheer", "shock", "yawn", "sad", "proud", "sly", "stern"]
    tiles = []
    for pp in (samurai, merchant):
        for k in kinds:
            im = pp.pose(face=k).crop((M, M, M + pp.cw, M + pp.neck_y + 40))
            tiles.append(im.resize((im.width // 2, im.height // 2)))
    for pp in (steward, official, seller, sam_side, sam_back, mer_side):
        im = pp.pose().crop((M, M, M + pp.cw, M + pp.ch))
        tiles.append(im.resize((im.width // 4, im.height // 4)))
    Wt = 2400; x = y = rh = 0
    sheet = Image.new("RGBA", (Wt, 2000), (235, 228, 210, 255))
    for t in tiles:
        if x + t.width > Wt: x = 0; y += rh + 10; rh = 0
        sheet.alpha_composite(t, (x, y)); x += t.width + 10; rh = max(rh, t.height)
    sheet.crop((0, 0, Wt, y + rh)).convert("RGB").save(f"{out}/faces.png")
    print("ok")
