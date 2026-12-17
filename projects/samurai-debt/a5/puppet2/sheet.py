import sys, numpy as np
from PIL import Image
f = np.load(sys.argv[1])["frames"]; idx = list(map(int, sys.argv[3:]))
s = Image.new("RGB", (180 * len(idx), 225), (90, 160, 90))
for i, k in enumerate(idx):
    im = Image.fromarray(f[min(k, len(f) - 1)]).resize((180, 225)); s.paste(im, (i * 180, 0), im)
s.save(sys.argv[2])
