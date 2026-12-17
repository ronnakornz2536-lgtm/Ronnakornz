"""สร้างท่า BVH เอง (โครง fair1 ของ AnimatedDrawings) จากฟังก์ชันมุมข้อต่อตามเวลา
pose(t) -> {"RightArm": (x, y, z), ..., "_root": (dx, dy, dz)}  หน่วยองศา / หน่วย BVH
"""
import math, os, re
AD = "/home/user/facebookresearch/animateddrawings"
SRC = f"{AD}/examples/bvh/fair1/wave_hello.bvh"
P = os.path.dirname(os.path.abspath(__file__))

def header():
    txt = open(SRC).read(); head = txt.split("MOTION")[0]
    chans = []; stack = []; cur = None
    for line in head.splitlines():
        s = line.split()
        if not s: continue
        if s[0] in ("ROOT", "JOINT"): cur = s[1]
        elif s[0] == "End": cur = None
        elif s[0] == "CHANNELS":
            for c in s[2:]: chans.append((cur, c))
    return head, chans
HEAD, CHANS = header()

def write(name, pose, seconds, fps=30):
    n = int(seconds * fps)
    lines = []
    for i in range(n):
        t = i / fps; p = pose(t); vals = []
        for j, c in CHANS:
            if c.endswith("position"):
                d = p.get("_root", (0, 0, 0)); vals.append({"X": d[0], "Y": d[1], "Z": 36 + d[2]}[c[0]])
            else:
                r = p.get(j, (0, 0, 0)); vals.append({"X": r[0], "Y": r[1], "Z": r[2]}[c[0]])
        lines.append(" ".join(f"{v:.4f}" for v in vals))
    bvh = f"{P}/build/motion_{name}.bvh"
    open(bvh, "w").write(HEAD + f"MOTION\nFrames: {n}\nFrame Time: {1/fps:.6f}\n" + "\n".join(lines) + "\n")
    yml = f"{P}/build/motion_{name}.yaml"
    open(yml, "w").write(f"filepath: {bvh}\nstart_frame_idx: 0\nend_frame_idx: {n}\ngroundplane_joint: LeftFoot\n"
                         "forward_perp_joint_vectors:\n  - - LeftShoulder\n    - RightShoulder\n  - - LeftUpLeg\n    - RightUpLeg\n"
                         "scale: 0.025\nup: +z\n")
    return yml
