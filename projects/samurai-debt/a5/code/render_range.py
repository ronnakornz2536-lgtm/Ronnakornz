"""เรนเดอร์เฉพาะช่วงเวลา (ทดสอบ)  ใช้: python render_range.py start end out.mp4"""
import subprocess, sys
import render_code as RC
a, b, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{RC.W}x{RC.H}",
                       "-r", str(RC.FPS), "-i", "-", "-ss", str(a), "-t", str(b - a), "-i", f"{RC.PROJ}/assets/voice.wav",
                       "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], stdin=subprocess.PIPE)
for k in range(int((b - a) * RC.FPS)):
    ff.stdin.write(RC.frame_at(a + k / RC.FPS).tobytes())
ff.stdin.close(); ff.wait(); print(out)
