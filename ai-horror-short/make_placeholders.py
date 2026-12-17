#!/usr/bin/env python3
"""สร้างคลิปทดสอบ (ภาพสีน้ำเงิน + เลขช็อต) แทนฟุตเทจจริง เพื่อทดสอบ pipeline
    python make_placeholders.py examples/night-watch/shotlist.json
ข้ามไฟล์ที่มีอยู่แล้ว จะไม่ทับคลิปจริงของคุณ"""
import json, os, subprocess, sys

cfg = json.load(open(sys.argv[1], encoding="utf-8"))
base = os.path.dirname(os.path.abspath(sys.argv[1]))
for s in cfg["shots"]:
    if not s.get("file"):
        continue
    p = os.path.join(base, s["file"])
    if os.path.exists(p):
        continue
    os.makedirs(os.path.dirname(p), exist_ok=True)
    d = s["dur"] + 1
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
        f"gradients=s=1280x720:c0=0x0b1a3a:c1=0x1f4fa0:x0=0:y0=0:x1=1280:y1=720:speed=0.02:d={d}:r=24",
        "-vf", f"drawtext=text='{s['id']}':fontsize=160:fontcolor=white@0.8:x=(w-text_w)/2:y=(h-text_h)/2-40,"
               f"drawtext=text='%{{pts\\:hms}}':fontsize=40:fontcolor=white:x=(w-text_w)/2:y=h/2+100",
        "-t", str(d), "-pix_fmt", "yuv420p", p], check=True)
    print("placeholder", p)
