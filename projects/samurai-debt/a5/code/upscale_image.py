"""ขยายภาพนิ่ง 2 เท่าด้วย Real-ESRGAN anime (ใช้กับภาพที่ต้องซูมลึก เช่น s07 บรรทัด 10)"""
import sys, os, numpy as np, torch, torch.nn.functional as F
from PIL import Image
sys.argv, files = sys.argv[:1], sys.argv[1:]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../ai"))
import importlib.util
spec = importlib.util.spec_from_file_location("up", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../ai/upscale.py"))
up = importlib.util.module_from_spec(spec); spec.loader.exec_module(up)   # ได้ net (ไฟล์ว่าง → ไม่ประมวลวิดีโอ)
for f in files:
    im = np.asarray(Image.open(f).convert("RGB"))
    h, w = im.shape[:2]; out = np.zeros((h * 2, w * 2, 3), np.uint8); T = 256
    with torch.inference_mode():
        for y in range(0, h, T):
            for x in range(0, w, T):
                y0, x0 = max(y - 8, 0), max(x - 8, 0); y1, x1 = min(y + T + 8, h), min(x + T + 8, w)
                t = torch.from_numpy(im[y0:y1, x0:x1].copy()).permute(2, 0, 1)[None].float() / 255
                r = F.interpolate(up.net(t).clamp(0, 1), scale_factor=0.5, mode="bicubic", antialias=True).clamp(0, 1)
                r = (r[0].permute(1, 2, 0) * 255).round().byte().numpy()
                yy, xx = (y - y0) * 2, (x - x0) * 2; hh, ww = min(T, h - y) * 2, min(T, w - x) * 2
                out[y * 2:y * 2 + hh, x * 2:x * 2 + ww] = r[yy:yy + hh, xx:xx + ww]
    dst = f.replace(".jpg", "_x2.png").replace("/assets/", "/a5/code/build/")
    Image.fromarray(out).save(dst); print(dst, out.shape)
