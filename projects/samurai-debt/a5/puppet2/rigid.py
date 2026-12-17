"""หุ่นชิ้นแข็ง (แบบ C01-puppet-test) จากตัวละครที่ตัดออกจากภาพฉากของผู้ใช้
แต่ละชิ้นหมุน/เลื่อนทั้งชิ้น ไม่บิดเหมือนยาง + วาดสีหน้าใหม่ด้วยโค้ด
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
B = f"{HERE}/build"
K = (27, 27, 27)
SS = 3
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def seg(t, a, b): return ease((t - a) / (b - a))

def load(name):
    crop = Image.open(f"{B}/{name}_crop.png").convert("RGB")
    m = Image.open(f"{B}/{name}_mask.png").convert("L").filter(ImageFilter.GaussianBlur(0.7))
    full = crop.convert("RGBA"); full.putalpha(m)
    box = list(map(int, open(f"{B}/{name}_box.txt").read().split()))
    return crop, full, box

def piece(full, poly=None, keep=None):
    """ตัดชิ้นจากตัวเต็ม: poly = รูปหลายเหลี่ยมที่เอา, keep(ys,xs)->bool array"""
    a = np.array(full).copy()
    sel = np.zeros(a.shape[:2], bool)
    if poly is not None:
        mi = Image.new("L", full.size, 0); ImageDraw.Draw(mi).polygon(poly, fill=255); sel |= np.array(mi) > 0
    if keep is not None:
        yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; sel |= keep(yy, xx)
    a[..., 3] = np.where(sel, a[..., 3], 0)
    return Image.fromarray(a), sel

def rot(img, ang, pivot, dx=0, dy=0):
    """หมุนชิ้นรอบจุด pivot (พิกัดในภาพ) แล้วเลื่อน"""
    return img.rotate(ang, resample=Image.BICUBIC, center=pivot, translate=(dx, dy))

# ---------------- ซามูไรบรรทัด 13 (s13) ----------------
class Sam13:
    NAME = "sam13"
    NECK = (330, 405)           # จุดหมุนหัว
    ELBOW = (525, 445)          # จุดหมุนแขนท่อนล่าง+กระเป๋า
    ARM = [(512, 392), (548, 345), (602, 326), (660, 330), (705, 455), (700, 590), (560, 590), (528, 470)]
    def __init__(s):
        crop, full, s.box = load(s.NAME)
        s.size = full.size
        # หัว = วงกลมหัว + จุกผม (ไม่เอาคอเสื้อ จะได้ไม่มีรอยตัด)
        s.head, hs = piece(full, keep=lambda y, x: (((x - 330) ** 2 + (y - 268) ** 2) < 146 ** 2) | ((y < 215) & (x < 360)) | ((x < 270) & (y < 372)))
        s.arm, asel = piece(full, poly=s.ARM)
        s.arm = Image.fromarray(np.where(~hs[..., None], np.array(s.arm), 0).astype(np.uint8))
        body = np.array(full).copy(); body[..., 3] = np.where(hs | asel, 0, body[..., 3])
        s.body = Image.fromarray(body)
        # หัวหน้าว่าง (ลบคิ้ว ตา ปาก ถุงใต้ตา) สำหรับวาดสีหน้าใหม่
        s.blank = s.head.copy(); d = ImageDraw.Draw(s.blank)
        for b in [(303, 245, 349, 271), (394, 245, 429, 270), (321, 289, 342, 320), (401, 290, 421, 319),
                  (305, 309, 330, 328), (329, 358, 389, 389)]:
            d.ellipse(b, fill=(255, 255, 255, 255))
        s._face = {}

    def face(s, kind):
        if kind in s._face: return s._face[kind]
        h = s.blank.copy(); L = Image.new("RGBA", (s.size[0] * SS, s.size[1] * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(L)
        S = lambda *p: [v * SS for v in p]
        if kind == "despair":
            g.line(S(303, 266, 345, 244), fill=K, width=8 * SS)               # คิ้วตก ปลายในชี้ขึ้น
            g.line(S(398, 244, 430, 263), fill=K, width=8 * SS)
            g.arc(S(318, 296, 344, 316), 200, 340, fill=K, width=7 * SS)      # ตาหลับเศร้า
            g.arc(S(398, 296, 424, 316), 200, 340, fill=K, width=7 * SS)
            pts = [S(334 + i * 2, 377 + 5 * math.sin(i * 0.55)) for i in range(27)]
            g.line([tuple(p) for p in pts], fill=K, width=6 * SS, joint="curve")  # ปากหยัก
        L = L.resize(s.size, Image.LANCZOS); h.alpha_composite(L)
        s._face[kind] = h; return h

    def layer(s, t, D):
        """คืนชั้น RGBA ขนาดเท่า crop ของเวลา t"""
        shake = seg(t, 0.15, 0.3) * (1 - seg(t, 1.0, 1.2))                     # จังหวะ 1: เขย่ากระเป๋า
        arm_ang = -10 * math.sin(t * 22) * shake - 8 * seg(t, 0.0, 0.25) * (1 - seg(t, 1.1, 1.4))
        drop = seg(t, 2.0, 2.9)                                                # จังหวะ 3: แขนตก
        arm_ang += -32 * drop + 4 * math.sin(t * 3) * drop                     # ลบ = หมุนตามเข็ม (กระเป๋าห้อยลง)
        sink = seg(t, 1.9, 2.9)
        breath = 2.5 * math.sin(t * 2.4) + 4 * math.sin(t * 1.2) * sink        # หายใจ / ถอนหายใจ
        look = seg(t, 1.1, 1.5)                                                # จังหวะ 2: หยุดมองกระเป๋า
        head_ang = -9 * look - 7 * sink + 1.5 * math.sin(t * 25) * shake
        despair = t > 1.6
        c = Image.new("RGBA", s.size, (0, 0, 0, 0))
        by = int(10 * sink + breath)
        c.alpha_composite(s.body, (0, by))
        ex, ey = s.ELBOW
        c.alpha_composite(rot(s.arm, arm_ang, (ex, ey), 0, by))
        hd = s.face("despair") if despair else s.head
        c.alpha_composite(rot(hd, head_ang, s.NECK, 6 * look, by + 16 * sink + 6 * look))
        return c, s.box

RIGS = {"sam13": Sam13}
