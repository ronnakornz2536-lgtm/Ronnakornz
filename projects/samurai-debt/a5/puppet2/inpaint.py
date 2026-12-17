"""ลบตัวละครออกจากฉากด้วย LaMa  ใช้: python inpaint.py s13 name [ellipse cx cy rx ry ...(พิกัดใน crop, เพิ่มเข้า mask)]"""
import sys, os, numpy as np, torch, cv2
from PIL import Image, ImageDraw
P = os.path.dirname(os.path.abspath(__file__))
img, name = sys.argv[1], sys.argv[2]; extra = list(map(float, sys.argv[3:]))
box = list(map(int, open(f"{P}/build/{name}_box.txt").read().split()))
m = np.array(Image.open(f"{P}/build/{name}_mask.png")) > 127
if extra:
    mi = Image.fromarray(m.astype(np.uint8) * 255); d = ImageDraw.Draw(mi)
    for i in range(0, len(extra), 4):
        cx, cy, rx, ry = extra[i:i + 4]; d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    m = np.array(mi) > 127
    Image.fromarray(m.astype(np.uint8) * 255).save(f"{P}/build/{name}_mask.png")
full = np.array(Image.open(f"{P}/../../assets/{img}.jpg").convert("RGB"))
H, W = full.shape[:2]
big = np.zeros((H, W), np.uint8); big[box[1]:box[3], box[0]:box[2]] = m * 255
big = cv2.dilate(big, np.ones((31, 31), np.uint8))          # กันขอบเส้นดำค้าง
ys, xs = np.nonzero(big); pad = 120
x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad, W); y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad, H)
x1 = x0 + (x1 - x0) // 8 * 8; y1 = y0 + (y1 - y0) // 8 * 8
im = torch.from_numpy(full[y0:y1, x0:x1]).permute(2, 0, 1)[None].float() / 255
mk = torch.from_numpy((big[y0:y1, x0:x1] > 0).astype(np.float32))[None, None]
model = torch.jit.load("/tmp/claude-0/s/240979349070/scratchpad/models/big-lama.pt", map_location="cpu").eval()
with torch.inference_mode():
    out = model(im, mk)[0].permute(1, 2, 0).clamp(0, 1).numpy() * 255
res = full.copy(); reg = res[y0:y1, x0:x1]; sel = big[y0:y1, x0:x1] > 0
reg[sel] = out[sel].astype(np.uint8)
Image.fromarray(res).save(f"{P}/build/{img}_{name}_bg.png"); print("ok", (x0, y0, x1, y1))
