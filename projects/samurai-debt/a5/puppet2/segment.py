"""ตัดตัวละครออกจากภาพฉากด้วย rembg (isnet-anime)  ใช้: python segment.py s13 x0 y0 x1 y1 name  (พิกัดสัดส่วน)"""
import sys, os, numpy as np
from PIL import Image
os.environ.setdefault("U2NET_HOME", "/tmp/claude-0/s/240979349070/scratchpad/models")
from rembg import new_session, remove
img, (x0, y0, x1, y1), name = sys.argv[1], map(float, sys.argv[2:6]), sys.argv[6]
P = os.path.dirname(os.path.abspath(__file__))
im = Image.open(f"{P}/../../assets/{img}.jpg").convert("RGB"); W, H = im.size
box = (int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H))
crop = im.crop(box)
m = remove(crop, session=new_session("isnet-anime"), only_mask=True, post_process_mask=True)
m = np.array(m) > 127
# เก็บเฉพาะก้อนใหญ่สุด (ตัวละครหลัก)
import scipy.ndimage as ndi
lab, n = ndi.label(m)
if n > 1:
    sizes = ndi.sum(m, lab, range(1, n + 1)); m = lab == (1 + int(np.argmax(sizes)))
m = ndi.binary_fill_holes(m)
Image.fromarray((m * 255).astype(np.uint8)).save(f"{P}/build/{name}_mask.png")
crop.save(f"{P}/build/{name}_crop.png")
open(f"{P}/build/{name}_box.txt", "w").write(" ".join(map(str, box)))
vis = np.array(crop) * 0.35 + 0.65 * np.where(m[..., None], np.array(crop), [0, 255, 0]); Image.fromarray(vis.astype(np.uint8)).save(f"{P}/build/{name}_vis.png")
print(name, box, m.mean())
