import json, re
OUT = "/home/user/Ronnakornz/ai-horror-short/examples/sock-bunny/"
ROOM = ("a small, sparse child's bedroom at night: a single wooden bed with round knobs on the bedposts against the back wall, "
        "a window on the left with blue curtains and a starry night sky, a strong diagonal volumetric moonlight beam shining from the window across the room, "
        "a wooden nightstand on the right with a small star-shaped night lamp glowing warm yellow (the only warm light in the room) that projects tiny star patterns onto the ceiling, "
        "a round blue rug on a dark wooden floor, and plain bare dark-blue walls with no posters, no pictures, no clock and no other toys")
STYLE = ("Japanese 2D anime film look, like a high-budget 2020s anime movie: cel-shaded characters with clean thin lineart, softly painted backgrounds, "
         "a saturated deep cobalt-blue monochrome palette, high contrast with deep shadows, soft bloom around light sources, subtle film grain, 16:9 widescreen")
BOY = ("a small 7-year-old boy with messy short brown hair, a simple clean anime face, wearing light blue long-sleeve pajamas, "
       "sleeping on his back on a white pillow under a light blue blanket")
BUNNY = ("a 30 cm handmade sock bunny doll sewn from a grey-and-white striped knitted sock with visible knit texture, two long floppy ears, "
         "one large round red button eye and one small black button eye sewn on with white thread, a stitched black smile, "
         "a small silver safety pin on its chest and a short white pom-pom tail; its weapon is a pair of large silver fabric scissors almost as big as itself")
SPIDER = ("a huge spider made of thick black shadow smoke with fuzzy flame-like edges that wisp and dissolve into the air, a round body as big as the bed, "
          "eight very long thin jointed legs with needle-sharp tips, a cluster of small glowing white eyes on the front of its head and two black hooked fangs; "
          "it spins sticky black shadow webs")
CH = {"boy": BOY, "bunny": BUNNY, "spider": SPIDER}
SOUND = ("Sound: one second of eerie silence with a faint hiss at the start; then heavy impacts, scissor clangs, fabric tearing, "
         "spider hisses and screeches through the fight; silence on the black screen; a soft music-box lullaby plays over the calm shot; "
         "it stops, and the film ends on a quiet creepy hiss. No dialogue, no voices.")

# (id, dur, size/camera, action, chars, fx-for-assembly, thai note)
S = [
 ("s01", 1.5, "Close-up from beside the pillow, the boy's sleeping face in the lower part of the frame, static camera.",
  "Two needle-sharp black shadow spider legs reach down from the darkness above and stop just above the boy's peaceful sleeping face; a cluster of small glowing white eyes and black fangs hover over him. The boy does not move. Instant dread.",
  ["boy", "spider"], {"in": "fade", "in_dur": 0.3}, "HOOK: ขาแมงมุมจ่อเหนือหน้าเด็กทันทีตั้งแต่เฟรมแรก"),
 ("s02", 1.0, "Close-up on the thick black spider thread above the bed, static camera, small impact shake.",
  "The large silver fabric scissors swing into frame and snap shut, cutting the black thread in one fast, hard motion with smeared motion blur; the cut thread whips upward.",
  ["bunny"], {"shake": {"at": 0.35, "amount": 14, "len": 0.4}}, "กรรไกรตัดเส้นใยขาด (ภาพสั่น)"),
 ("s03", 0.8, "Extreme close-up, straight on the sock bunny's face, static camera.",
  "The sock bunny's face fills the frame, gripping the scissors. Its large red button eye suddenly flares with bright glowing red light. The red eye glow is the brightest thing in the dark frame.",
  ["bunny"], {"in": "flash"}, "แฟลชขาว: ตากระดุมแดงสว่างวาบ"),
 ("s04", 3.5, "Wide shot of the floor area in front of the bed, eye level from across the room, the camera facing away from the bed so the bed is not in frame, static camera.",
  "The shadow spider crashes down onto the wooden floor, legs splayed, and rears up hissing. The sock bunny leaps down from the nightstand with the scissors raised and lands a first hard slash across the spider's face; black smoke bursts from the cut. Fast smeared anime action with motion blur.",
  ["bunny", "spider"], {}, "สู้ 1: แมงมุมตกพื้น กระต่ายกระโดดลงมาฟันหน้า ควันดำพุ่ง"),
 ("s05", 1.2, "Close shot, eye level, static camera, small impact shake.",
  "A needle-sharp spider leg stabs straight down at the sock bunny; the bunny blocks it with the crossed blades of the scissors, the impact pushing it back across the floorboards. Hard clash, sparks of black smoke.",
  ["bunny", "spider"], {"shake": {"at": 0.3, "amount": 14, "len": 0.4}}, "Close: ขาแมงมุมแทงลง กระต่ายเอากรรไกรรับ ไถลถอยหลัง"),
 ("s06", 1.0, "Medium shot, eye level, static camera.",
  "The sock bunny spins low and slashes through two of the spider's legs in one fast spinning cut; the severed legs burst into black smoke. Very fast, smeared motion blur.",
  ["bunny", "spider"], {}, "กระต่ายหมุนตัวฟันขาแมงมุมขาด 2 ขา แตกเป็นควัน"),
 ("s07", 3.5, "Wide shot of the floor and the wall, eye level, the bed not in frame, static camera.",
  "The enraged spider swipes a long leg and smashes the sock bunny into the wall; the bunny bounces off, tumbles, springs back up and charges again, sliding under the spider's body and slashing at its belly as it passes. The spider stamps and thrashes. Fast smeared anime action with motion blur and short impactful hits, chaotic but readable.",
  ["bunny", "spider"], {}, "สู้ 2: โดนปัดกระแทกผนัง เด้งกลับมาสไลด์ลอดใต้ท้องแมงมุมฟัน"),
 ("s08", 1.2, "Close shot, eye level, static camera.",
  "The spider spits a burst of sticky black web that wraps around the sock bunny's arm and pins it to the floor; the bunny twists and snips the web apart in one fast cut, shreds of black web flying.",
  ["bunny", "spider"], {}, "ใยรัดแขนตรึงพื้น กระต่ายตัดหลุด"),
 ("s09", 1.0, "Extreme close-up, static camera, small impact shake.",
  "The spider's black hooked fangs lunge straight at the camera; the open silver scissors jam between the fangs and hold them apart, trembling under the pressure. Close, violent, terrifying.",
  ["spider"], {"shake": {"at": 0.15, "amount": 16, "len": 0.5}}, "ECU: เขี้ยวพุ่งเข้าหากล้อง กรรไกรค้ำเขี้ยวไว้"),
 ("s10", 4.0, "Wide shot of the wall and ceiling, low angle from the floor looking up, static camera.",
  "The spider scuttles fast up the wall and across the ceiling through the tiny projected stars; the sock bunny clings to its back and rides it upside down, stabbing down with the scissors again and again while the spider thrashes, bucks and slams its back against the ceiling. Black smoke and shredded web rain down. Fast smeared anime action with motion blur.",
  ["bunny", "spider"], {}, "สู้ 3 บนผนัง-เพดาน: กระต่ายเกาะหลังแทงซ้ำ ๆ แมงมุมสะบัดกระแทกเพดาน"),
 ("s11", 2.2, "Medium shot under the ceiling, low angle, static camera.",
  "The spider throws the sock bunny off its back; the bunny falls, catches a hanging black web strand with one paw, swings in a wide arc and flies back up at the spider with the scissors open. Fast, acrobatic, smeared motion blur.",
  ["bunny", "spider"], {}, "โดนสะบัดหล่น คว้าเส้นใยแกว่งกลับขึ้นไป"),
 ("s12", 1.5, "Full shot, very low hero angle looking up, static camera.",
  "Upside down on the ceiling, the sock bunny stands on top of the spider's head and raises the open scissors high above its head with both paws, its red button eye glowing. Heroic silhouette against the moonlight beam and the projected stars.",
  ["bunny", "spider"], {}, "มุมฮีโร่: ยืนบนหัวแมงมุมบนเพดาน ชูกรรไกร"),
 ("s13", 3.5, "Medium shot of the floor, slightly high angle, static camera, small impact shake.",
  "The spider falls from the ceiling and slams onto the wooden floor with the sock bunny riding it down; the bunny drives the scissors straight down into the spider's head. The spider thrashes wildly, its remaining legs flailing, then the legs slowly curl inward. Violent, then still.",
  ["bunny", "spider"], {"shake": {"at": 0.4, "amount": 16, "len": 0.5}}, "ร่วงกระแทกพื้น ปักกรรไกรลงหัว ขาดิ้นแล้วหด"),
 ("s14", 1.0, "Medium shot, eye level, static camera, small impact shake.",
  "The spider bursts apart into black smoke and scattering shadow fragments that dissolve in the moonlight, with smeared motion blur; the scissors clatter onto the floor.",
  ["bunny", "spider"], {"shake": {"at": 0.1, "amount": 12, "len": 0.4}}, "แมงมุมระเบิดเป็นควันดำ"),
 ("s15", 0.8, "Medium shot, eye level, static camera.",
  "The sock bunny stands alone on the floor among fading wisps of black smoke, one floppy ear torn, the scissors at its feet. Its glowing red button eye slowly dims; the bunny sways as if about to fall.",
  ["bunny"], {"impact": {"at": 0.0, "dur": 0.12}, "out": "fade", "out_dur": 0.3}, "ยืนลำพัง หูขาด ตาหรี่ (impact frame + เฟดดำ)"),
 ("s16", 3.0, "Medium close-up, eye level beside the bed, static camera.",
  "The boy sleeps peacefully, now hugging the sock bunny under his arm; the star lamp glows warmly on the nightstand behind him and tiny stars dot the wall. Only gentle breathing. Soft and calm; the danger is gone.",
  ["boy", "bunny"], {"in": "black", "in_dur": 0.8}, "สงบ: เด็กหลับกอดกระต่าย"),
 ("s17", 3.5, "Close-up, low angle from the pillow looking up at the ceiling, the sock bunny's head blurred in the foreground at the bottom of the frame, static camera.",
  "Among the tiny projected stars on the dark ceiling, small glowing white spider eyes slowly open one after another, many of them, hidden between the stars. At about the 33-second mark, in the foreground, the sock bunny's red button eye lights up again and stays glowing until the end. Cold and creepy; the red eye glow is the final image.",
  ["bunny", "spider"], {"out": "fade", "out_dur": 0.25}, "หักมุม: ตาแมงมุมเล็ก ๆ ลืมขึ้นเต็มเพดาน — ตาแดงกระต่ายสว่างค้างจนจบ"),
]
NAMES = {"boy": "The boy", "bunny": "The sock bunny", "spider": "The shadow spider"}

# timeline
t = 0.0; rows = []
for sid, dur, cam, act, chars, fx, note in S:
    if fx.get("in") == "black":
        rows.append(("black", t, t + fx["in_dur"])); t += fx["in_dur"]
    rows.append((sid, t, t + dur)); t += dur
total = round(t, 3)
assert abs(total - 35.0) < 1e-6, total

head = (f"A 35-second wordless anime horror short film in {len(S)} shots with hard cuts. Setting for every shot: {ROOM}. "
        f"Style for every shot: {STYLE}. Keep the characters, the room and the lighting exactly the same in every shot. "
        "Every shot uses a static camera unless stated. The boy never appears in the fight shots.")
chars = "Characters (identical in every shot): " + " ".join(f"{NAMES[k]} is {v}." for k, v in CH.items())
lines = []
i = 0
for r in rows:
    a, b = r[1], r[2]
    tc = f"[{a:04.1f}s–{b:04.1f}s]"
    if r[0] == "black":
        lines.append(f"{tc} Black screen."); continue
    sid, dur, cam, act, ch, fx, note = S[i]; i += 1
    lines.append(f"{tc} Shot {i}: {cam} {act}")
prompt = "\n\n".join([head, chars] + lines + [SOUND])
# checks
assert not re.findall(r"\b(\w+) \1\b", prompt), re.findall(r"\b(\w+) \1\b", prompt)

NEG = ("3D render, CGI, realistic, photorealistic, live action, storybook illustration, watercolor, bright daylight, orange color cast, "
       "posters, wall decorations, text, subtitles, captions, logo, watermark, extra limbs, extra characters, a second bunny, teddy bear, "
       "the boy waking up or opening his eyes, the boy in the fight shots, distorted face, morphing faces, flickering colors, dialogue, voices")
IMGSTYLE = ("Anime screenshot, modern Japanese TV anime key frame, high-budget 2020s anime movie look, cel shading with clean thin lineart, softly painted background, "
            "saturated deep cobalt-blue monochrome palette, high contrast with deep shadows, soft bloom around light sources, subtle film grain, 16:9 widescreen. "
            "Setting: a small, sparse child's bedroom at night with plain bare dark-blue walls, cold moonlight from a window, and a small star-shaped night lamp glowing warm yellow "
            "that projects tiny warm star patterns onto the dark ceiling.")
FIRST = ("Close-up from beside a white pillow: a small 7-year-old boy with messy short brown hair and a simple clean anime face, wearing light blue pajamas, "
         "sleeps peacefully in the lower part of the frame. From the darkness above, the needle-sharp tips of two long black shadow-smoke spider legs with fuzzy wispy edges "
         "reach down and stop just above his face; a cluster of small glowing white eyes is dimly visible in the darkness at the top of the frame. "
         "Cold blue moonlight on his face. Instant dread. ") + IMGSTYLE
LAST = ("Close-up, low angle from a pillow looking up at a dark-blue bedroom ceiling dotted with tiny warm projected star patterns. "
        "Hidden among the stars, many small glowing white spider eyes are open in the darkness. "
        "At the bottom of the frame in the foreground, slightly out of focus, the head of a handmade sock bunny doll sewn from a grey-and-white striped knitted sock, "
        "with long floppy ears, one small black button eye and one large round red button eye glowing bright red, the brightest thing in the frame. "
        "Cold, creepy, very dark frame. ") + IMGSTYLE
NEGIMG = ("3D render, CGI, realistic, photorealistic, storybook illustration, watercolor, bright, daylight, text, watermark, logo, posters, toys, people, extra limbs")

tbl = "\n".join(f"| {r[0]} | {r[1]:.1f}–{r[2]:.1f} | {r[2]-r[1]:.1f} วิ | " +
                (next(x[6] for x in S if x[0] == r[0]) if r[0] != "black" else "จอดำ") + " |" for r in rows)
fight = sum(d for sid, d, *_ in S if sid in ("s02","s03","s04","s05","s06","s07","s08","s09","s10","s11","s12","s13","s14"))
md = f"""# กระต่ายถุงเท้า (Sock Bunny) — prompt ทั้งเรื่องสำหรับ Kling 4.5

หนังสั้นอนิเมะสยอง ไม่มีบทพูด {len(S)} ช็อต ยาว 35 วิ · 16:9 · โครงเดียวกับ "แมวไหมพรม" แต่ฉากต่อสู้ยาวขึ้น
เปิดเรื่องด้วย hook 1.5 วิ แล้วเข้าฉากสู้ทันที — ช่วงต่อสู้ ~{fight:.1f} วิ (วิที่ 1.5–26.9) เทียบกับเรื่องแมว ~16 วิ
สู้หลายที่: พื้น → ผนัง → เพดาน → ร่วงลงพื้น

**เรื่องย่อ:** เปิดมาขาแมงมุมเงาจ่อเหนือหน้าเด็กชายที่หลับอยู่ทันที — กรรไกรตัดผ้าตัดเส้นใยขาด ตุ๊กตากระต่ายถุงเท้าตาแดงวาบ
แล้วสู้กันยาวจากพื้น ขึ้นผนัง ถึงเพดาน จนแมงมุมระเบิดเป็นควัน — แต่บนเพดานระหว่างดวงดาว มีตาแมงมุมเล็ก ๆ ลืมขึ้นอีกเต็มไปหมด

## ลำดับช็อต
| ช็อต | เวลา | ยาว | เนื้อหา |
|---|---|---|---|
{tbl}

## สิ่งที่แก้จากเรื่องแมว (บทเรียนจาก Draft แรก)
- ฉากต่อสู้ทุกช็อต **กล้องหันออกจากเตียง / เด็กไม่อยู่ในเฟรม** — เรื่องแมวเด็กหายจากเตียงกลางฉากสู้
- ตอนจบให้ตาแดงสว่างตั้งแต่ ~2 วิก่อนจบ และ "ค้างไว้จนจบ" — เรื่องแมวตาเขียวติดแค่ 0.6 วิสุดท้าย
- เปิดเสียงของ Kling และเขียนเสียงไว้ใน prompt (ใช้เสียงเดิมของคลิปตามที่ชอบ)

## ตั้งค่า Kling 4.5
1. Kling 4.5 · **16:9** · **35 วิ** · **เปิดเสียง**
2. **เจน Draft 480p ก่อน 1 ครั้ง แล้วส่งมาให้ผมตรวจ** ผ่านแล้วค่อยเจน 1080p
3. เฟรมแรก/เฟรมจบ: เจนภาพนิ่งจากหัวข้อ 🖼️ ด้านล่าง ส่งมาให้ผมเลือกก่อน แล้วใส่ช่อง start frame / end frame
4. Negative prompt (ถ้ามีช่อง) อยู่ด้านล่าง

## ⭐ Prompt หลัก (ก๊อปทั้งก้อน · {len(prompt):,} ตัวอักษร)
```
{prompt}
```

## Negative prompt
```
{NEG}
```

## 🖼️ ภาพเฟรมแรก + เฟรมจบ (เจนเป็นภาพนิ่ง 16:9 อย่างละ 2–4 ภาพ ส่งมาให้ผมเลือกก่อน)
ถ้าแอปให้ใส่ภาพอ้างอิงสไตล์ ใส่ภาพจากเรื่องแมว (เช่น `../yarn-cat/kling/s02_first_frame.png`) ให้สี/ลายเส้นตรงกัน

**ภาพแรก (start frame):**
```
{FIRST}
```
**ภาพจบ (end frame):**
```
{LAST}
```
**Negative prompt (ภาพนิ่ง):**
```
{NEGIMG}
```

---
ได้ Draft แล้วส่งมา ผมจะวัดจุดตัด ตั้ง `start`/`end` ใน `shotlist_kling45.json` แล้วประกอบ (ลบลายน้ำ + 60fps + เสียงเดิมของคลิป)
"""
open(OUT + "sock_bunny_kling45_prompt.md", "w").write(md)

# shotlist for assemble (start/end filled after measuring the generated clip)
shots = []
for sid, dur, cam, act, ch, fx, note in S:
    d = {"id": sid, "dur": dur, "file": "clips/kling45_draft.mp4", "start": None, "end": None, "motion": "action" if sid in ("s02","s04","s05","s06","s07","s08","s09","s10","s11","s13","s14") else "subtle", "note": note}
    d.update(fx); shots.append(d)
cfg = {"name": "sock_bunny_kling45", "title": "กระต่ายถุงเท้า (Sock Bunny)",
       "logline": "ตุ๊กตากระต่ายถุงเท้าสู้แมงมุมเงายักษ์ด้วยกรรไกรตัดผ้า จากพื้นถึงเพดาน เพื่อปกป้องเด็กชายที่หลับอยู่ — แต่บนเพดานยังมีอีกเต็มไปหมด",
       "width": 1920, "height": 1080, "fps": 60, "interpolate": True, "on_twos": False, "grade": "none", "bloom": 0.2, "grain": 3, "vignette": False,
       "delogo": {"ref": [848, 480], "boxes": [[17, 17, 36, 36], [683, 444, 150, 25]]},
       "audio": {"mode": "source"}, "shots": shots}
json.dump(cfg, open(OUT + "shotlist_kling45.json", "w"), ensure_ascii=False, indent=2)
print("total", total, "chars", len(prompt), "fight", fight, "first", len(FIRST), "last", len(LAST))
