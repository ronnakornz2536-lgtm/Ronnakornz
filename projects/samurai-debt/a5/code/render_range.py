"""เรนเดอร์เฉพาะช่วงเวลา (ทดสอบ)  ใช้: python render_range.py start end out.mp4"""
import os, subprocess, sys
import render_code as RC
a, b, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
tmp = out + ".v.mp4"
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "warning", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{RC.W}x{RC.H}",
                       "-r", str(RC.FPS), "-i", "-", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", tmp],
                      stdin=subprocess.PIPE)
for k in range(int((b - a) * RC.FPS)):
    ff.stdin.write(RC.frame_at(a + k / RC.FPS).tobytes())
ff.stdin.close(); assert ff.wait() == 0
subprocess.run(["ffmpeg", "-y", "-loglevel", "warning", "-i", tmp, "-i", f"{RC.PROJ}/assets/voice.wav",
                "-af", f"atrim={a}:{b},asetpts=PTS-STARTPTS",   # ไฟล์ wav นี้ใช้ -ss ไม่ได้ ต้องตัดด้วย atrim
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-movflags", "+faststart", out], check=True)
os.remove(tmp); print(out)
