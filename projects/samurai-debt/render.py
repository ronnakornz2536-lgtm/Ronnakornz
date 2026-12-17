"""ประกอบคลิป: ภาพ + กล้องเคลื่อน (Ken Burns) + คำบรรยาย + เสียง

ใช้:  python3 render.py stills 3.0 20.0 54.0   -> ภาพนิ่งเฉพาะวินาทีที่ระบุ
      python3 render.py video                  -> เรนเดอร์คลิปเต็ม out.mp4
"""
import json, math, random, subprocess, sys, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
XFADE = 0.25            # วินาทีที่ใช้เฟดข้ามเมื่อเปลี่ยนภาพ
tl = json.load(open(f"{HERE}/timeline.json"))
lines = tl["lines"]
END = tl["end"]
for i, l in enumerate(lines):
    l["e"] = lines[i + 1]["t"] if i + 1 < len(lines) else END

imgs = {}
def src(name):
    if name not in imgs:
        imgs[name] = Image.open(f"{HERE}/assets/{name}.jpg").convert("RGB")
    return imgs[name]

caps = [Image.open(f"{HERE}/build/cap{i+1:02d}.png").convert("RGBA") for i in range(len(lines))]
era = Image.open(f"{HERE}/build/era.png").convert("RGBA")

ease = lambda x: 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, x)))

def view(line, t):
    """ภาพของบรรทัดนี้ ณ เวลา t หลังผ่านกล้อง"""
    im = src(line["img"])
    sw, sh = im.size
    (x0, y0, z0), (x1, y1, z1) = line["cam"]
    k = ease((t - line["t"]) / (line["e"] - line["t"]))
    cx, cy, z = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, z0 + (z1 - z0) * k
    cw, ch = sw / z, sh / z
    left = min(max(cx * sw - cw / 2, 0), sw - cw)
    top = min(max(cy * sh - ch / 2, 0), sh - ch)
    return im.resize((W, H), Image.BICUBIC, box=(left, top, left + cw, top + ch))

random.seed(7)
CONF = [(random.uniform(0, W), random.uniform(-600, 0), random.uniform(300, 600),
         random.uniform(0, 6.28), random.choice(["#D7263D", "#F5C53A", "#2E8B8B", "#FFFFFF", "#3B4E8C"]))
        for _ in range(70)]

def confetti(frame, dt):
    from PIL import ImageDraw
    d = ImageDraw.Draw(frame)
    for x, y, v, ph, c in CONF:
        yy = y + v * dt
        xx = x + 40 * math.sin(ph + dt * 4)
        if -30 < yy < H:
            a = ph + dt * 6
            dx, dy = 16 * math.cos(a), 9
            d.polygon([(xx - dx, yy - dy), (xx + dx, yy - dy), (xx + dx, yy + dy), (xx - dx, yy + dy)],
                      fill=c, outline="#1b1b1b")

def frame_at(t):
    i = max(j for j, l in enumerate(lines) if l["t"] <= t)
    l = lines[i]
    f = view(l, t)
    # เฟดข้ามจากภาพก่อนหน้า (เฉพาะเมื่อเปลี่ยนภาพ)
    if i > 0 and lines[i - 1]["img"] != l["img"] and t - l["t"] < XFADE:
        f = Image.blend(view(lines[i - 1], t), f, (t - l["t"]) / XFADE)
    if l.get("fx") == "confetti":
        confetti(f, t - l["t"])
    f = f.convert("RGBA")
    f.alpha_composite(era, (36, 48))
    # คำบรรยายเด้งขึ้น
    c = caps[i]
    p = min(1, (t - l["t"]) / 0.18)
    s = 0.8 + 0.2 * (1 - (1 - p) ** 3) + 0.05 * math.sin(math.pi * p)
    cc = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))), Image.BICUBIC)
    if p < 1:
        a = cc.getchannel("A").point(lambda v: int(v * p))
        cc.putalpha(a)
    f.alpha_composite(cc, ((W - cc.width) // 2, 1640 - cc.height // 2))
    return f.convert("RGB")

if __name__ == "__main__":
    mode = sys.argv[1]
    os.makedirs(f"{HERE}/build", exist_ok=True)
    if mode == "stills":
        for s in sys.argv[2:]:
            frame_at(float(s)).save(f"{HERE}/build/still_{float(s):05.1f}.png")
    else:
        out = f"{HERE}/out.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", f"{HERE}/assets/voice.wav",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                               "-c:a", "aac", "-b:a", "192k", "-af", "apad", "-t", str(END),
                               "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        n = int(END * FPS)
        for k in range(n):
            ff.stdin.write(frame_at(k / FPS).tobytes())
            if k % 300 == 0:
                print(f"{k}/{n}", flush=True)
        ff.stdin.close()
        ff.wait()
        print("done", out)
