# ดึงฉาก C01–C14 จาก ../build_prompts.py มาย่อเป็นพรอมต์สำหรับ LTX-Video (ตัวเข้ารหัสข้อความรับได้จำกัด)
import json, pathlib
src = (pathlib.Path(__file__).parent.parent / "build_prompts.py").read_text()
ns = {}
exec(src.split("def prompt(")[0], ns)   # ได้ STYLE, ตัวละคร, SHOTS โดยไม่เขียนไฟล์
STYLE_SHORT = ("2D cel-shaded stickman cartoon, thick clean black outlines, flat colors, "
               "painted full-color Edo-period Japan background, warm sunlight.")
CHAR = ("Characters have oversized round ivory heads with a heavy black outline, two tiny dot eyes, "
        "short brows and a small mouth, no nose; thin black stick limbs and small ivory mitten hands.")
presets = {}
for sid, line, keep, cast, action, sound in ns["SHOTS"]:
    presets[f"{sid} — {line}"] = f"{STYLE_SHORT} {CHAR} {action}"
NEG = ("text, letters, subtitles, watermark, speech bubble, photorealistic, 3D render, "
       "nose, extra limbs, deformed, blurry, low quality, worst quality, jittery, flicker")
json.dump({"negative": NEG, "presets": presets}, open(pathlib.Path(__file__).parent / "presets.json", "w"),
          ensure_ascii=False, indent=1)
print(len(presets), "presets")
