"""ให้คะแนนคลิปหลาย seed: ตรวจการตัดภาพ (เฟรมกระโดด) และการหลุดจากเฟรมแรก แล้วเลือกตัวที่นิ่งที่สุด
ใช้:  python3 pick_best.py 2 7 9      → คัดลอกตัวที่ดีที่สุดเป็น build/clipNN_384x672.mp4
"""
import glob, os, shutil, subprocess, sys, numpy as np
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build")
CUT = 15.0      # ค่าเฟรมกระโดดเกินนี้ = น่าจะตัดภาพ/ตัวละครเปลี่ยน
def score(p):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-vf", "scale=96:168", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, 168, 96).astype(float)
    jump = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2)).max()
    drift = np.abs(f - f[0]).mean(axis=(1, 2)).mean()
    return jump, drift
for n in map(int, sys.argv[1:]):
    rows = []
    for p in sorted(glob.glob(f"{B}/clip{n:02d}_384x672_*.mp4")):
        if p.endswith("_up.mp4"): continue
        j, d = score(p); rows.append((j > CUT, d + j, j, d, p))
        print(f"  {os.path.basename(p):28s} กระโดดสูงสุด {j:5.1f}  หลุดเฉลี่ย {d:5.1f}")
    bad, _, j, d, best = min(rows)
    print(f"บรรทัด {n}: เลือก {os.path.basename(best)}" + ("  ⚠️ ทุกตัวมีการกระโดด" if bad else ""))
    shutil.copy(best, f"{B}/clip{n:02d}_384x672.mp4")
    for s in glob.glob(f"{B}/clip{n:02d}_384x672_up.mp4"): os.remove(s)   # ต้องขยายใหม่
