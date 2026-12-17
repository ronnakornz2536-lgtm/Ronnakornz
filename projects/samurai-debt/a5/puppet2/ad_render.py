"""สร้างตัวละคร AnimatedDrawings จากชิ้นที่ตัดไว้ แล้วเรนเดอร์ท่าเป็นเฟรมโปร่งใส (npz)
ใช้: python ad_render.py name motion.yaml retarget.yaml [frames]   (joints อยู่ใน joints.py)
"""
import os, sys, yaml, numpy as np
os.environ["PYOPENGL_PLATFORM"] = "osmesa"
from PIL import Image
AD = "/home/user/facebookresearch/animateddrawings"
P = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, P); from joints import JOINTS
name, motion, retarget = sys.argv[1:4]; nmax = int(sys.argv[4]) if len(sys.argv) > 4 else 10**9
cd = f"{P}/build/char_{name}"; os.makedirs(cd, exist_ok=True)
crop = Image.open(f"{P}/build/{name}_crop.png").convert("RGB"); m = Image.open(f"{P}/build/{name}_mask.png").convert("L")
tx = crop.copy(); tx.putalpha(m); tx.save(f"{cd}/texture.png"); m.save(f"{cd}/mask.png")
J = JOINTS[name]
par = dict(root=None, hip="root", torso="hip", neck="torso", right_shoulder="torso", right_elbow="right_shoulder",
           right_hand="right_elbow", left_shoulder="torso", left_elbow="left_shoulder", left_hand="left_elbow",
           right_hip="root", right_knee="right_hip", right_foot="right_knee", left_hip="root", left_knee="left_hip",
           left_foot="left_knee")
sk = [dict(loc=list(J["hip" if k == "root" else k]), name=k, parent=v) for k, v in par.items()]
yaml.safe_dump(dict(width=crop.width, height=crop.height, skeleton=sk), open(f"{cd}/char_cfg.yaml", "w"))
out = f"{P}/build/{name}_{os.path.basename(motion).split('.')[0]}.gif"
cfg = dict(scene=dict(ANIMATED_CHARACTERS=[dict(character_cfg=f"{cd}/char_cfg.yaml", motion_cfg=motion, retarget_cfg=retarget)]),
           view=dict(USE_MESA=True, CLEAR_COLOR=[0, 0, 0, 0], WINDOW_DIMENSIONS=[1080, 1440], CAMERA_POS=[0.0, 0.45, 1.1], CAMERA_FWD=[0.0, 0.5, 2.0]),
           controller=dict(MODE="video_render", OUTPUT_VIDEO_PATH=out))
yaml.safe_dump(cfg, open(f"{cd}/mvc.yaml", "w"))
os.chdir(AD)
from animated_drawings.controller import video_render_controller as V
frames = []
V.GIFWriter.process_frame = lambda self, f: frames.append(f[:, :, [2, 1, 0, 3]].copy()) if len(frames) < nmax else None
V.GIFWriter.cleanup = lambda self: None
from animated_drawings import render
render.start(f"{cd}/mvc.yaml")
np.savez_compressed(out.replace(".gif", ".npz"), frames=np.stack(frames))
print("frames", len(frames), frames[0].shape)
