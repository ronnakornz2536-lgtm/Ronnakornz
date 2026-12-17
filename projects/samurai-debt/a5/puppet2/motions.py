"""ท่าทางของแต่ละฉาก (มุมเป็นองศา, ฐาน = ท่าในภาพวาด)
แกนที่ทดสอบแล้ว: Spine1 Y = เอียงข้าง, Arm Y = ยก/ลดแขน (ขวา: ลบ=ลง, ซ้าย: บวก=ลง), ForeArm Y = งอศอก, _root Z = ยุบ/กระโดด
"""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bvhgen
ease = lambda x: 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, x)))

def sam13(t):      # บรรทัด 13: ถือกระเป๋าเปล่า ค่อย ๆ ลดลง ตัวทรุด เท้าเขยิบ
    k = ease((t - 0.5) / 1.8)
    return {"RightArm": (0, -75 + 4 * math.sin(t * 3), 0), "RightForeArm": (0, 8 * math.sin(t * 3), 0),
            "LeftArm": (0, 60 + 12 * k, 0), "LeftForeArm": (0, -90 + 70 * k + 6 * math.sin(t * 7) * (1 - k), 0),
            "Spine1": (0, -7 * k + 2.5 * math.sin(t * 2.2), 0),
            "RightUpLeg": (0, 3 * math.sin(t * 4), 0), "LeftUpLeg": (0, -3 * math.sin(t * 4 + 1), 0),
            "_root": (0, 0, -0.8 * k + 0.25 * abs(math.sin(t * 4)))}

MOTIONS = {"sam13": (sam13, 4.0)}
if __name__ == "__main__":
    for n in sys.argv[1:]:
        f, d = MOTIONS[n]; print(bvhgen.write(n, f, d))
