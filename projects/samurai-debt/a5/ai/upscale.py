"""เพิ่มความคมคลิป AI ด้วย Real-ESRGAN realesr-animevideov3 (โมเดลสำหรับการ์ตูน/อนิเมะ, BSD-3, รันบนซีพียูได้)
ขยาย 4 เท่า (384x672 → 1536x2688) แล้วย่อลงเป็น 1080x1920
ใช้:  python upscale.py build/clip01_384x672.mp4 ...   → build/clip01_384x672_up.mp4
"""
import os, subprocess, sys, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
W, H = 1080, 1920
WEIGHTS = os.environ.get("ESR_WEIGHTS", "/tmp/claude-0/s/240979349070/scratchpad/esr/realesr-animevideov3.pth")
URL = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-animevideov3.pth"

class SRVGGNetCompact(nn.Module):           # โครงตามต้นฉบับ Real-ESRGAN
    def __init__(s, nf=64, nconv=16, up=4):
        super().__init__(); s.up = up
        b = [nn.Conv2d(3, nf, 3, 1, 1), nn.PReLU(nf)]
        for _ in range(nconv):
            b += [nn.Conv2d(nf, nf, 3, 1, 1), nn.PReLU(nf)]
        b += [nn.Conv2d(nf, 3 * up * up, 3, 1, 1)]
        s.body = nn.ModuleList(b)
    def forward(s, x):
        o = x
        for m in s.body: o = m(o)
        return F.pixel_shuffle(o, s.up) + F.interpolate(x, scale_factor=s.up, mode="nearest")

if not os.path.exists(WEIGHTS):
    os.makedirs(os.path.dirname(WEIGHTS), exist_ok=True)
    subprocess.run(["curl", "-sSL", "-o", WEIGHTS, URL], check=True)
net = SRVGGNetCompact(); net.load_state_dict(torch.load(WEIGHTS, map_location="cpu", weights_only=True)["params"]); net.eval()
torch.set_num_threads(os.cpu_count())

for src in sys.argv[1:]:
    dst = src.replace(".mp4", "_up.mp4")
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate",
                         "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(",")
    w, h, fps = int(pr[0]), int(pr[1]), pr[2]
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", fps, "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p",
                           dst + ".tmp.mp4"], stdin=subprocess.PIPE)
    t = time.time()
    with torch.inference_mode():
        for i in range(0, len(frames), 4):
            x = torch.from_numpy(frames[i:i + 4].copy()).permute(0, 3, 1, 2).float() / 255
            y = net(x).clamp(0, 1)
            y = F.interpolate(y, size=(H, W), mode="bicubic", antialias=True).clamp(0, 1)
            ff.stdin.write((y.permute(0, 2, 3, 1) * 255).round().byte().numpy().tobytes())
    ff.stdin.close(); ff.wait(); os.replace(dst + ".tmp.mp4", dst)
    print(f"{os.path.basename(dst)}: {len(frames)} เฟรม {time.time()-t:.0f}s", flush=True)
