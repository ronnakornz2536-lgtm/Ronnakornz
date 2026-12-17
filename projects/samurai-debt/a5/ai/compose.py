"""ประกอบคลิป AI 14 ช่วง + คำบรรยาย + ป้ายยุค + เสียงพากย์ → a5_ai_full.mp4
ใช้:  python3 compose.py [W H]   (ขนาดของคลิปที่เจนไว้ ค่าเริ่ม 384 672)
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(f"{HERE}/../.."))
import render as R                      # ใช้ caps / era / confetti / timeline ชุดเดิมของโปรเจกต์
CW, CH = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (384, 672)
W, H, FPS, XF = R.W, R.H, 24, 0.2       # XF = วินาทีเฟดข้ามระหว่างคลิป
# กล้องโค้ด (ซูม/แพนช้า ๆ ทับคลิป AI): บรรทัด: ((cx0,cy0,z0),(cx1,cy1,z1))  ไม่ระบุ = ไม่ขยับ (AI ขยับกล้องเองแล้ว)
CAM = {1: ((.5,.5,1.0),(.5,.45,1.1)), 2: ((.5,.5,1.0),(.5,.7,1.15)), 3: ((.5,.5,1.0),(.45,.45,1.1)),
       5: ((.4,.5,1.08),(.6,.5,1.08)), 6: ((.5,.5,1.0),(.6,.4,1.12)), 7: ((.5,.5,1.0),(.5,.4,1.12)),
       8: ((.5,.5,1.0),(.5,.5,1.1)), 9: ((.5,.5,1.05),(.5,.45,1.15)), 10: ((.5,.5,1.12),(.5,.5,1.0)),
       12: ((.5,.6,1.1),(.5,.45,1.0)), 13: ((.5,.5,1.12),(.5,.5,1.0))}
STILL = set(map(int, os.environ.get("STILL", "").split(","))) - {0} if os.environ.get("STILL") else set()  # บรรทัดที่ใช้ภาพนิ่ง+กล้องโค้ดแทน AI

def camera(fr, n, k):
    if n not in CAM: return fr
    (x0, y0, z0), (x1, y1, z1) = CAM[n]; k = R.ease(k)
    cx, cy, z = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, z0 + (z1 - z0) * k
    if z <= 1.0001: return fr
    cw, ch = W / z, H / z
    left = min(max(cx * W - cw / 2, 0), W - cw); top = min(max(cy * H - ch / 2, 0), H - ch)
    return np.asarray(Image.fromarray(fr).resize((W, H), Image.BICUBIC, box=(left, top, left + cw, top + ch)))

def read_clip(n):
    p = f"{HERE}/build/clip{n:02d}_{CW}x{CH}.mp4"
    if os.path.exists(p.replace(".mp4", "_up.mp4")): p = p.replace(".mp4", "_up.mp4")   # ฉบับเพิ่มความคม
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-vf", f"scale={W}:{H}:flags=lanczos",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)

def overlay(f, l, i, t):
    if l.get("fx") == "confetti":
        R.confetti(f, t - l["t"])
    f = f.convert("RGBA")
    f.alpha_composite(R.era, (36, 48))
    c = R.caps[i]
    p = min(1, (t - l["t"]) / 0.18)
    s = 0.8 + 0.2 * (1 - (1 - p) ** 3) + 0.05 * math.sin(math.pi * p)
    cc = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))), Image.BICUBIC)
    if p < 1:
        cc.putalpha(cc.getchannel("A").point(lambda v: int(v * p)))
    f.alpha_composite(cc, ((W - cc.width) // 2, 1640 - cc.height // 2))
    return f.convert("RGB")

out = f"{HERE}/a5_ai_full.mp4"
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-i", f"{HERE}/../../assets/voice.wav", "-c:v", "libx264",
                       "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                       "-af", "apad", "-t", str(R.END), "-movflags", "+faststart", out], stdin=subprocess.PIPE)
prev = None
total = int(round(R.END * FPS))
k = 0
for i, l in enumerate(R.lines):
    cur = None if i + 1 in STILL else read_clip(i + 1)
    while k < total and k / FPS < l["e"]:
        t = k / FPS
        if cur is None:
            fr = np.asarray(R.view(l, t))
        else:
            j = min(int(round((t - l["t"]) * FPS)), len(cur) - 1)
            fr = camera(cur[j], i + 1, (t - l["t"]) / (l["e"] - l["t"]))
        if prev is not None and t - l["t"] < XF:          # เฟดจากท้ายคลิปก่อน (มีเฟรมเหลือเพราะเจนยาวเกินไว้)
            pl = R.lines[i - 1]
            pj = min(int(round((t - pl["t"]) * FPS)), len(prev) - 1)
            pf = camera(prev[pj], i, (t - pl["t"]) / (pl["e"] - pl["t"]))
            a = (t - l["t"]) / XF
            fr = (pf * (1 - a) + fr * a).astype(np.uint8)
        ff.stdin.write(overlay(Image.fromarray(fr), l, i, t).tobytes())
        k += 1
    prev = cur if cur is not None else None
    print(f"บรรทัด {i+1} ถึงเฟรม {k}/{total}", flush=True)
ff.stdin.close(); ff.wait()
print("เสร็จ", out)
