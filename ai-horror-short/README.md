# ai-horror-short — ตัวประกอบหนังสั้นสยองแนวอนิเมะ AI

แนวเดียวกับคลิปตัวอย่าง: 16:9 โทนน้ำเงินกลางคืน ~35 วินาที ไม่มีพากย์ มีแต่ดนตรี + เอฟเฟกต์
ฟุตเทจคุณเจนเองด้วย AI (Kling / Veo / Hailuo ฯลฯ) — โค้ดนี้ทำส่วนที่เหลือ: ตัดต่อตามเวลา, แฟลช/จอดำ,
กล้องดัน/สั่น, ปรับสีให้เป็นเรื่องเดียวกัน, ไตเติลไทย และ **สังเคราะห์เสียงทั้งหมด** (ไม่ต้องหาเพลง)

ต้องมี: `ffmpeg`, `python3`, `numpy`, `scipy`

## ขั้นตอน
```bash
cd ai-horror-short
# 1) ส่งออก prompt ทุกช็อต ไปเจนภาพเฟรมแรก + image-to-video
python assemble.py examples/night-watch/shotlist.json --prompts
# 2) ฟังเสียงก่อน (ไม่ต้องมีคลิป)
python assemble.py examples/night-watch/shotlist.json --audio-only
# 3) (ถ้าอยากทดสอบ) สร้างคลิปปลอมแล้วเรนเดอร์พรีวิว 640x360
python make_placeholders.py examples/night-watch/shotlist.json
python assemble.py examples/night-watch/shotlist.json --preview
# 4) วางคลิปจริงทับใน clips/s01.mp4 ... แล้วดูภาพนิ่งกลางแต่ละช็อต
python assemble.py examples/night-watch/shotlist.json --stills
# 5) เรนเดอร์จริง 1920x1080
python assemble.py examples/night-watch/shotlist.json
```

## shotlist.json
ระดับเรื่อง: `name, title, width, height, fps, grade (night_blue|warm_morning|none), grain, vignette, style, characters, audio, shots`

แต่ละช็อต:
| key | ความหมาย |
|---|---|
| `id`, `dur` | ชื่อช็อต, ความยาวในหนัง (วินาที) |
| `file` | คลิปหรือรูป (ไม่ใส่ = จอดำ ใช้ทำไตเติล) |
| `start`, `speed` | ตัดหัวคลิปกี่วินาที, ความเร็ว (0.8 = ช้าลง) — คลิปสั้นไปจะค้างเฟรมสุดท้าย |
| `in` | `cut` / `fade` / `flash` (แฟลชขาว) / `black` (แทรกจอดำ `in_dur` วินาทีก่อนช็อต) |
| `out` | `fade` (เฟดดำท้ายช็อต, `out_dur`) |
| `push` | กล้องดันเข้าช้า ๆ เช่น 0.05 (ค่าติดลบ = ถอยออก) |
| `shake` | `{"at":1.2, "amount":14, "len":0.6}` กล้องสั่นตอนปะทะ |
| `grade` | ปรับสีเฉพาะช็อต |
| `text`, `text_size` | ข้อความกลางจอ (ไตเติล) ฟอนต์ Prompt |
| `sfx` | `[{"type":"hit","at":0.4,"gain":-2,"dur":?}]` เวลานับจากต้นช็อต |
| `image_prompt`, `video_prompt`, `note` | ไว้ส่งออก prompts.md |

`audio.beds`: `[{"type":"lullaby","from":0,"to":"s02.end","gain":-1}]` — `from/to` เป็นวินาที, `"s03"` (ต้นช็อต) หรือ `"s03.end"`

เสียงที่มี — bed: `lullaby, lullaby_broken, drone, tension, warm, silence`
sfx: `hit, boom, whoosh, riser, heartbeat, creak, stinger, shimmer, tick, wind_up, breath, glitch`
ฟังทุกเสียงเรียงกัน: `python sfx.py demo.wav`

Skill ที่คู่กัน: `../skills/ai-anime-horror-short/SKILL.md`
