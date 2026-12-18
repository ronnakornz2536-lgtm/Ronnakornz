# ai-horror-short — ตัวประกอบหนังสั้นสยองแนวอนิเมะ AI

แนวเดียวกับคลิปตัวอย่าง: 16:9 โทนน้ำเงินกลางคืน ~35 วินาที ไม่มีพากย์ มีแต่เปียโน + เอฟเฟกต์
ฟุตเทจคุณเจนเองด้วย AI (Flow/Veo, Kling ฯลฯ) — โค้ดนี้ทำส่วนที่เหลือ: ตัดตามเวลา, ขยับแบบอนิเมะ (on twos),
motion blur ช็อตแอ็กชัน, impact frame, แฟลช/จอดำ, กล้องดัน/สั่น, bloom และ **สังเคราะห์เสียงทั้งหมด**

ต้องมี: `ffmpeg`, `python3`, `numpy`, `scipy`  ·  skill คู่กัน: `../skills/ai-anime-horror-short/SKILL.md`

## ขั้นตอน (ประหยัดเครดิตเจน)
```bash
cd ai-horror-short
# 1) ส่งออก prompt: ตัวละครก่อน → ช็อตทดสอบ ⭐ → ช็อตที่เหลือ
python assemble.py examples/yarn-cat/shotlist.json --prompts
#    มีแค่ Google Flow (ไม่มีตัวเจนภาพ): ใช้ prompt แบบ Text to Video แทน
python assemble.py examples/yarn-cat/shotlist.json --flow
# 2) เจน "ภาพ" ตัวละคร + ภาพช็อตทดสอบ ส่งให้ Claude ตรวจก่อน แล้วค่อยเจนวิดีโอ/ช็อตอื่น
# 3) ฟังเสียงได้ก่อนมีคลิป
python assemble.py examples/yarn-cat/shotlist.json --audio-only     # -> examples/yarn-cat/build/audio.wav
# 4) วางคลิปจริงที่ clips/s01.mp4 ... ดูภาพนิ่งกลางแต่ละช็อต
python assemble.py examples/yarn-cat/shotlist.json --stills
# 5) เรนเดอร์จริงครั้งเดียว 1920x1080
python assemble.py examples/yarn-cat/shotlist.json
```
ทดสอบ pipeline โดยไม่มีคลิป: `python make_placeholders.py examples/yarn-cat/shotlist.json` แล้ว `--preview`

## shotlist.json
ระดับเรื่อง: `name, title, logline, width, height, fps, on_twos, bloom, grain, vignette, grade, style, video_style{subtle,action}, characters, audio, shots`
(ค่าระดับเรื่องตั้งซ้ำในช็อตได้)

| key ในช็อต | ความหมาย |
|---|---|
| `id`, `dur`, `file` | ชื่อ, ความยาวที่ใช้ (วิ), คลิป/รูป (ไม่ใส่ = จอดำ) |
| `start`, `speed` | เริ่มใช้คลิปที่วินาทีไหน (เลือกช่วงก่อน AI เพี้ยน), ความเร็ว |
| `motion` | `subtle` / `action` — เลือกคำต่อท้าย prompt วิดีโอ |
| `test_shot` | `true` = ช็อตทดสอบ ขึ้นก่อนในไฟล์ prompt |
| `on_twos` | ขยับ 12 ภาพ/วิ แบบอนิเมะ (ค่าเริ่มต้น true) |
| `blur` | motion blur (ช็อตต่อสู้) |
| `impact` | `{"at":0,"dur":0.12}` แวบภาพขาว-ดำคอนทราสต์จัด (ได้ผลดีเมื่อตัวละครสว่างกว่าพื้นหลัง) |
| `in` / `out` | `cut` `fade` `flash` `black`(+`in_dur`) / `fade`(+`out_dur`) |
| `push`, `shake` | กล้องดันช้า ๆ, กล้องสั่น `{"at","amount","len"}` |
| `grade`, `bloom`, `grain`, `vignette` | ค่าเริ่มต้น none / 0.2 / 3 / false (ทดสอบกับภาพอนิเมะจริงแล้ว) · คลิปจาก Flow ใช้ `grade: flow_blue` (เทา → น้ำเงินเข้มแบบต้นฉบับ กันไฟสีอุ่นไว้) |
| `text` | ข้อความกลางจอ ฟอนต์ Prompt |
| `sfx` | `[{"type","at","gain","dur"}]` เวลานับจากต้นช็อต (ติดลบได้) |
| `image_prompt`, `video_prompt`, `note` | ไปอยู่ในไฟล์ prompts |

`audio.beds`: `{"type","from","to","gain"}` — เวลาเป็นวินาที, `"s03"` หรือ `"s03.end"`
bed: `piano, lullaby, lullaby_broken, drone, tension, warm, silence`
sfx: `screech, hit, boom, whoosh, riser, heartbeat, creak, stinger, shimmer, tick, wind_up, breath, glitch` และ `mute` (`floor_db`)
ฟังทุก sfx: `python sfx.py demo.wav`
