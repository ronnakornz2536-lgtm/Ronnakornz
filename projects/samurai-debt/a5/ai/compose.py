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

def read_clip(n):
    p = f"{HERE}/build/clip{n:02d}_{CW}x{CH}.mp4"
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
    cur = read_clip(i + 1)
    while k < total and k / FPS < l["e"]:
        t = k / FPS
        j = min(int(round((t - l["t"]) * FPS)), len(cur) - 1)
        fr = cur[j]
        if prev is not None and t - l["t"] < XF:          # เฟดจากท้ายคลิปก่อน (มีเฟรมเหลือเพราะเจนยาวเกินไว้)
            pj = min(int(round((t - R.lines[i - 1]["t"]) * FPS)), len(prev) - 1)
            a = (t - l["t"]) / XF
            fr = (prev[pj] * (1 - a) + fr * a).astype(np.uint8)
        ff.stdin.write(overlay(Image.fromarray(fr), l, i, t).tobytes())
        k += 1
    prev = cur
    print(f"บรรทัด {i+1} ถึงเฟรม {k}/{total}", flush=True)
ff.stdin.close(); ff.wait()
print("เสร็จ", out)
