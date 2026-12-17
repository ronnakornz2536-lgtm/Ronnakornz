"""บรรทัด 13 แบบ C01-puppet-test: ตัวละครจากแผ่น 3 มุมของผู้ใช้ (ชิ้นแข็ง) + ฉากวาดด้วยโค้ด
ใช้: python3 c13_puppet.py out.mp4
"""
import math, os, subprocess, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
A5 = os.path.dirname(HERE); PROJ = os.path.dirname(A5)
sys.path.insert(0, HERE); sys.path.insert(0, f"{A5}/anim"); sys.path.insert(0, PROJ)
import c01_puppet as P                 # ชิ้นหุ่น (หัว/ตัว/มือ/สีหน้า) จาก refs/samurai-ref.jpg
import anim as A                       # ตัวช่วยวาดฉาก SVG ชุดเดิม
import render as R                     # คำบรรยาย/ป้ายยุค/timeline
W, H, FPS = 1080, 1920, 30
K = (27, 27, 27)
LINE = 12                              # บรรทัด 13 (index 12)
T0, T1 = R.lines[LINE]["t"], R.lines[LINE]["e"]
seg, ease, clamp, lerp = P.seg, P.ease, P.clamp, P.lerp
UP = -300                              # ยกตัวละครขึ้นให้พ้นคำบรรยาย

# ---------- ฉาก: ถนนเอโดะร้าง ประตูปิด ----------
def scene_bg():
    o = A.sky("sk13", "#9FCDE6", "#F3E3C0")
    o += A.house(-120, 640, 340, 700, wall="#7A4E2C") + A.house(860, 640, 340, 700, wall="#7A4E2C")
    o += A.house(150, 900, 200, 330, wall="#8B5A33", lanterns=False) + A.house(730, 900, 200, 330, wall="#8B5A33", lanterns=False)
    for x in (230, 790):                 # บานประตูปิดสนิท
        o += A.p(f"M{x},1060 h60 v170 h-60 Z", "#5A3820", 6)
    o += A.p(f"M-20,1230 L1100,1230 L1100,{H + 20} L-20,{H + 20} Z", "#D9BE8C", 0)
    o += A.line(-20, 1230, 1100, 1230, 7)
    for i in range(-5, 7):
        o += A.line(540 + i * 30, 1240, 540 + i * 240, H, 3, "#C7A974")
    return o

bg_png = os.path.join(HERE, "build", "bg_c13.png")
if not os.path.exists(bg_png):
    svg = os.path.join(HERE, "build", "bg13"); os.makedirs(svg, exist_ok=True)
    open(f"{svg}/bg.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{scene_bg()}</svg>')
    subprocess.run(["node", f"{A5}/anim/render_frames.js", svg], check=True)
    os.replace(f"{svg}/bg.png", bg_png)
BG = Image.open(bg_png).convert("RGBA")

def purse(c, x, y, ang, k_empty):
    """ถุงผ้าห้อยจากมือ หมุนรอบจุดหิ้ว"""
    S = 4; L = Image.new("RGBA", (300 * S, 300 * S), (0, 0, 0, 0)); g = ImageDraw.Draw(L)
    cx, cy = 150, 60
    pts = [(cx - 18, cy), (cx + 18, cy), (cx + 52, cy + 120), (cx + 40, cy + 165), (cx - 40, cy + 165), (cx - 52, cy + 120)]
    g.polygon([(a * S, b * S) for a, b in pts], fill=(176, 150, 112), outline=K, width=7 * S)
    g.line([((cx - 22) * S, (cy + 18) * S), ((cx + 22) * S, (cy + 18) * S)], fill=K, width=6 * S)   # เชือกรูด
    for i in (-1, 1):
        g.line([((cx + i * 10) * S, (cy + 165) * S), ((cx + i * 16) * S, (cy + 190) * S)], fill=(120, 95, 60), width=5 * S)
    L = L.resize((400, 400), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, center=(cx * 4 // 3, cy * 4 // 3))
    c.alpha_composite(L, (int(x - cx * 4 // 3), int(y - cy * 4 // 3)))

def moth(c, x, y, flap):
    g = ImageDraw.Draw(c); r = 26; f = 0.35 + 0.65 * abs(math.sin(flap))
    for s in (-1, 1):
        g.polygon([(x, y), (x + s * r, y - r * f), (x + s * r * 0.8, y + r * 0.25)], fill=(160, 150, 138), outline=K)

def leaves(c, t):
    g = ImageDraw.Draw(c)
    for i in range(8):
        k = ((t * 0.5 + i * 0.137) % 1)
        x, y = -60 + k * 1200, 1250 + 500 * ((i * 0.37) % 1) + 30 * math.sin(k * 9 + i)
        a = k * 12 + i; r = 18
        pts = [(x + r * math.cos(u) * math.cos(a) - r * .4 * math.sin(u) ** 3 * math.sin(a) * 2,
                y + r * math.cos(u) * math.sin(a) + r * .4 * math.sin(u) ** 3 * math.cos(a) * 2) for u in [j / 12 * 6.283 for j in range(12)]]
        g.polygon(pts, fill=(176, 122, 62), outline=K)

def scene(u):
    """u = วินาทีในบรรทัด (ฉาก+ตัวละคร ไม่มีคำบรรยาย)"""
    c = BG.copy(); leaves(c, u)
    shake = seg(u, 0.15, 0.3) * (1 - seg(u, 1.0, 1.2))
    look = seg(u, 1.1, 1.5); worry = seg(u, 1.4, 1.7); sink = seg(u, 1.9, 2.9)
    breath = 3 * math.sin(u * 2.4) + 5 * math.sin(u * 1.2) * sink
    dy = 14 * sink + breath + UP
    c.alpha_composite(P.body, (P.OX, int(P.OY + dy)))
    # ถุงเงินเปล่าในมือขวาของภาพ: เขย่า แล้วห้อยนิ่ง
    hx, hy = P.OX + 507, P.OY + 820 + dy
    purse(c, hx, hy, 18 * math.sin(u * 20) * shake + 4 * math.sin(u * 3), 0)
    for pch, (x, y) in P.hands:
        c.alpha_composite(pch, (P.OX + x, int(P.OY + y + dy)))
    for i in range(3):                  # แมลงบินออกจากถุงเปล่า
        k = clamp((u - 0.5 - i * 0.35) / 1.6)
        if 0 < k < 1:
            moth(c, hx + 30 * math.sin(k * 9 + i) + 60 * k * (1 if i % 2 else -0.6), hy + 150 - 520 * k, u * 25 + i)
    kind = "worried" if worry > 0.5 else "calm"
    hd = P.head_with(kind, look)
    ang = -7 * look - 4 * sink + 1.5 * math.sin(u * 25) * shake
    hr = hd.rotate(ang, resample=Image.BICUBIC, center=(308, P.NECK_Y))
    c.alpha_composite(hr, (P.OX, int(P.OY + dy + 12 * look + 10 * sink)))
    P.sweat(c, worry, P.OX + 500, P.OY + 190 + dy + 12 * look)
    return c

def frame(u):
    c = scene(u)
    # คำบรรยาย + ป้ายยุค
    c.alpha_composite(R.era, (36, 48))
    cap = R.caps[LINE]; p = min(1, u / 0.18)
    s = 0.8 + 0.2 * (1 - (1 - p) ** 3) + 0.05 * math.sin(math.pi * p)
    cc = cap.resize((max(1, int(cap.width * s)), max(1, int(cap.height * s))), Image.BICUBIC)
    if p < 1: cc.putalpha(cc.getchannel("A").point(lambda v: int(v * p)))
    c.alpha_composite(cc, ((W - cc.width) // 2, 1640 - cc.height // 2))
    return c.convert("RGB")

if __name__ == "__main__":
    out = sys.argv[1]; tmp = out + ".v.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(int((T1 - T0) * FPS)):
        ff.stdin.write(frame(k / FPS).tobytes())
    ff.stdin.close(); assert ff.wait() == 0
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", f"{PROJ}/assets/voice.wav",
                    "-af", f"atrim={T0}:{T1},asetpts=PTS-STARTPTS", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    os.remove(tmp); print(out)
