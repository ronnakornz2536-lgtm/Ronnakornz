import json, re
OUT = "/home/user/Ronnakornz/ai-horror-short/examples/patch-bear/"
ROOM = ("a small, sparse child's bedroom at night: a single wooden bed with round knobs on the bedposts against the back wall, "
        "a square air-conditioner vent high on the wall above the bed (its metal grille is blown off in the first shot, leaving a dark open hole for the rest of the film), "
        "a window on the left with blue curtains and a starry night sky, a strong diagonal volumetric moonlight beam shining from the window across the room, "
        "a wooden nightstand on the right with a small mushroom-shaped night lamp glowing warm yellow (the only warm light in the room), "
        "a round blue rug on a dark wooden floor, and plain bare dark-blue walls with no posters, no pictures, no clock and no other toys")
STYLE = ("Japanese 2D anime film look, like a high-budget 2020s anime movie: cel-shaded characters with clean thin lineart, softly painted backgrounds, "
         "a saturated deep cobalt-blue monochrome palette, high contrast with deep shadows, soft bloom around light sources, subtle film grain, 16:9 widescreen")
GIRL = ("a small 6-year-old girl with long black hair in two loose braids, a simple clean anime face, wearing light blue long-sleeve pajamas, "
        "sleeping on her side on a white pillow under a light blue blanket")
BEAR = ("a 35 cm old patchwork teddy bear sewn from mismatched fabric patches (brown corduroy, faded blue denim and cream felt) with thick visible stitched seams, "
        "round ears, a stitched brown nose, one small black button eye and one round amber glass bead eye, and a small split seam on its left shoulder "
        "with white stuffing peeking out; its weapons are two long steel knitting needles that it wields like twin swords, each swing leaving a glowing golden slash arc")
SNAKE = ("a huge, very long snake made of thick black shadow smoke with fuzzy flame-like edges that wisp and dissolve into the air, its body as thick as a man's arm, "
         "two glowing white slit eyes, a wide mouth with two long curved white fangs and a flicking forked black tongue; it pours out of the air vent like liquid smoke")
CH = {"girl": GIRL, "bear": BEAR, "snake": SNAKE}
SOUND = ("Sound: one second of eerie silence with a faint hiss at the start; then intense fast battle music with pounding taiko drums under the whole fight, loud and relentless, with rapid metallic swishes and clangs of the twin needles, slash after slash, explosions of impact, fabric ripping, "
         "the snake's loud hisses and screeches through the fight; silence on the black screen; a soft music-box lullaby plays over the calm shot; "
         "it stops, and the film ends on a quiet creepy hiss. No dialogue, no voices.")

# (id, dur, size/camera, action, chars, fx-for-assembly, thai note)
S = [
 ("s01", 1.5, "Close-up of the square metal air-conditioner vent grille high on the dark wall, static camera, small impact shake.",
  "A thin wisp of black smoke leaks between the dark slats; then the grille bursts off the wall with a bang and flies straight at the camera, and a huge black shadow snake shoots out headfirst, glowing white slit eyes and long white fangs, jaws wide open. Sudden and explosive.",
  ["snake"], {"shake": {"at": 0.6, "amount": 16, "len": 0.5}}, "HOOK: ฝาช่องแอร์ระเบิดหลุดพุ่งเข้ากล้อง งูเงาพุ่งออกมาอ้าปาก"),
 ("s02", 1.0, "Close-up above the pillow, the girl's sleeping face at the bottom of the frame, static camera, small impact shake.",
  "The snake's open jaws plunge down toward the sleeping girl; at the last instant two steel knitting needles cut across the frame in a fast X-shaped double slash, leaving two glowing golden slash arcs, and smash the snake's head away; black smoke bursts from the hit. The girl stays asleep.",
  ["girl", "snake"], {"shake": {"at": 0.3, "amount": 14, "len": 0.4}}, "งูพุ่งลงหาเด็ก เข็มคู่ฟันกากบาทกระแทกหัวงูกระเด็นในวินาทีสุดท้าย"),
 ("s03", 0.8, "Extreme close-up, straight on the patchwork bear's face, static camera.",
  "The patchwork bear's face fills the frame, a knitting needle in each paw crossed in front of it. Its round amber glass bead eye suddenly flares with bright glowing golden light. The golden eye glow is the brightest thing in the dark frame.",
  ["bear"], {"in": "flash"}, "แฟลชขาว: ตาอำพันสว่างวาบ เข็มคู่ไขว้หน้า"),
 ("s04", 3.5, "Low-angle tracking shot along the floor in front of the bed, the camera moving sideways fast with the bear, facing away from the bed so the bed is not in frame.",
  "The shadow snake pours down onto the wooden floor and rises up in a tall coil, hissing. The patchwork bear leaps down and unleashes a rapid flurry of slashes with both needles, left-right-left-right, carving the snake's body again and again as it advances; every cut sprays black smoke. Rapid slash flurry with glowing golden slash arcs, sparks and embers.",
  ["bear", "snake"], {}, "สู้ 1 (กล้องแทร็กตามหมี): ฟันรัวซ้ายขวาใส่ลำตัวงู รอยฟันทองเรือง"),
 ("s05", 1.2, "Close shot, eye level, static camera, small impact shake.",
  "The snake strikes; the bear parries the fangs with one needle and slashes back with the other in the same instant, then again and again, a blur of clashing steel and fangs, each clash throwing a shower of golden sparks and a ring-shaped shockwave. Rapid slash flurry with glowing golden slash arcs, sparks and embers.",
  ["bear", "snake"], {"shake": {"at": 0.3, "amount": 14, "len": 0.4}}, "Close: ปัดเขี้ยวด้วยเข็มหนึ่ง ฟันสวนด้วยอีกเข็ม รัว ๆ"),
 ("s06", 1.0, "Medium shot, eye level, static camera.",
  "The bear spins like a top with both needles out, a whirlwind of glowing golden slash arcs that slices the snake's body in several places at once; black smoke explodes outward. Rapid slash flurry with glowing golden slash arcs, sparks and embers.",
  ["bear", "snake"], {}, "หมุนตัวเป็นลูกข่างฟันรอบตัว ลำตัวงูขาดหลายท่อน ควันระเบิด"),
 ("s07", 3.5, "Very wide shot of the floor and the wall from a low angle, the tiny bear dwarfed by the huge snake rearing above it, the bed not in frame, static camera.",
  "The snake's tail whips around and smashes the bear into the wall; the bear kicks off the wall like a spring, shoots back across the room and slashes through the snake in a blur, lands, turns and dashes through it again from the other side, slash after slash, faster and faster. Rapid slash flurry with glowing golden slash arcs, sparks and embers.",
  ["bear", "snake"], {}, "สู้ 2 (ภาพกว้าง หมีตัวจิ๋ว vs งูยักษ์): ถีบผนังพุ่งกลับฟันทะลุไปมา"),
 ("s08", 1.2, "Close shot, eye level, static camera.",
  "The snake coils tightly around the bear and squeezes; the split seam on its shoulder rips and white stuffing bursts out; the bear's needles flash and slice the coils apart from the inside in a burst of rapid cuts, smoke spraying everywhere. Rapid slash flurry with glowing golden slash arcs, sparks and embers.",
  ["bear", "snake"], {}, "งูรัด ตะเข็บปริ นุ่นทะลัก หมีฟันรัวจากข้างในจนขดขาด"),
 ("s09", 1.0, "Extreme close-up, static camera, small impact shake.",
  "The snake's wide jaws lunge straight at the camera, fangs first; two crossed knitting needles slam up between the jaws and block them in a burst of golden sparks, trembling under the pressure. Close, violent, terrifying.",
  ["snake"], {"shake": {"at": 0.15, "amount": 16, "len": 0.5}}, "ECU: ปากงูพุ่งเข้ากล้อง เข็มคู่ไขว้รับไว้"),
 ("s10", 4.0, "Wide shot of the wall above the bed, low angle from the floor, the camera tilting up fast to follow the climb, the girl not in frame.",
  "The snake flees fast up the wall toward the air-conditioner vent; the patchwork bear runs straight up the wall after it, slashing nonstop with both needles as it climbs, dozens of glowing golden slash arcs crisscrossing the wall, chunks of black smoke flying off the snake. Rapid slash flurry with glowing golden slash arcs, sparks and embers.",
  ["bear", "snake"], {}, "สู้ 3 บนผนัง: งูหนีขึ้นช่องแอร์ หมีวิ่งขึ้นผนังไล่ฟันไม่หยุด รอยฟันขาวไขว้เต็มผนัง"),
 ("s11", 2.2, "Medium shot at the air vent high on the wall, slightly low angle, static camera.",
  "The snake's head is already half inside the dark open vent hole; the bear braces against the wall, hooks a needle into the snake and rips it back out, then both fall away from the wall while the bear keeps slashing in mid-air. Rapid slash flurry with glowing golden slash arcs, sparks and embers.",
  ["bear", "snake"], {}, "หัวงูมุดช่องแอร์ หมีเกี่ยวกระชากออกมา ร่วงลงพร้อมฟันกลางอากาศ"),
 ("s12", 1.5, "Full shot, very low hero angle looking up, static camera.",
  "The patchwork bear lands on top of the snake's coiled body on the floor and raises both knitting needles high in an X above its head, its amber eye glowing gold, stuffing spilling from its shoulder. Heroic silhouette against the moonlight beam.",
  ["bear", "snake"], {}, "มุมฮีโร่: ยืนบนขดงู ชูเข็มคู่ไขว้เป็น X ตาทองเรือง"),
 ("s13", 3.5, "Medium shot of the floor, slightly high angle, static camera, small impact shake.",
  "The bear unleashes a final storm of slashes on the snake's head, so fast the needles become a blur and dozens of glowing golden slash arcs crisscross the frame, then drives both needles straight down through the snake's head, pinning it to the floorboards. The snake thrashes wildly, then its coils go limp. Rapid slash flurry with glowing golden slash arcs, sparks and embers.",
  ["bear", "snake"], {"shake": {"at": 0.4, "amount": 16, "len": 0.5}}, "ฟันรัวสุดท้ายจนเข็มเบลอเป็นแสงขาว แล้วปักเข็มคู่ทะลุหัวงู"),
 ("s14", 1.0, "Medium shot, eye level, static camera, small impact shake.",
  "With a blinding golden flash, the snake bursts apart along every glowing slash line into black smoke and scattering shadow fragments that dissolve in the moonlight, embers swirling; the two needles stay standing in the floorboards.",
  ["bear", "snake"], {"shake": {"at": 0.1, "amount": 12, "len": 0.4}}, "งูแตกตามรอยฟันทุกเส้นเป็นควัน เข็มคู่ยังปักพื้น"),
 ("s15", 0.8, "Medium shot, eye level, static camera.",
  "The patchwork bear stands alone next to the two needles among fading wisps of black smoke, stuffing hanging from its torn shoulder. Its glowing amber eye slowly dims; the bear sways as if about to fall.",
  ["bear"], {"impact": {"at": 0.0, "dur": 0.12}, "out": "fade", "out_dur": 0.3}, "หมียืนลำพัง ไหล่ขาด ตาหรี่ (impact frame + เฟดดำ)"),
 ("s16", 3.0, "Medium close-up, eye level beside the bed, static camera.",
  "The girl sleeps peacefully on her side, now hugging the patchwork bear under her arm; the mushroom lamp glows warmly on the nightstand behind her. Only gentle breathing; the blanket rises and falls slightly. Soft and calm; the danger is gone.",
  ["girl", "bear"], {"in": "black", "in_dur": 0.8}, "สงบ: เด็กหลับกอดหมี"),
 ("s17", 3.5, "Close-up, low angle from the pillow looking up at the dark open air-conditioner vent hole high on the wall, the patchwork bear's head blurred in the foreground at the bottom of the frame, static camera.",
  "Deep in the darkness inside the open vent hole, pairs of glowing white slit eyes slowly open one after another, many of them, crowded inside the duct. At about the 33-second mark, in the foreground, the patchwork bear's amber eye lights up gold again and stays glowing until the end. Cold and creepy; the golden eye glow is the final image.",
  ["bear", "snake"], {"out": "fade", "out_dur": 0.25}, "หักมุม: หลังช่องแอร์มีตางูลืมขึ้นอีกหลายคู่ — ตาทองของหมีสว่างค้างจนจบ"),
]
NAMES = {"girl": "The girl", "bear": "The patchwork bear", "snake": "The shadow snake"}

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
        "Every shot uses a static camera unless stated. The girl never appears in the fight shots after shot 2. "
        "Every fight shot is fast, high-impact anime sword-fight action like a top-tier TV anime battle: a rapid flurry of slashes where each swing leaves a big glowing golden crescent slash arc (warm gold, contrasting with the cobalt-blue scene), showers of sparks and glowing embers in the air, radial speed lines, smeared motion blur, afterimages and a bright flash on every hit.")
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
       "posters, wall decorations, text, subtitles, captions, logo, watermark, extra limbs, extra characters, a second bear, a second snake head, "
       "the girl waking up or opening her eyes, the girl in the fight shots, distorted face, morphing faces, flickering colors, dialogue, voices")
IMGSTYLE = ("Anime screenshot, modern Japanese TV anime key frame, high-budget 2020s anime movie look, cel shading with clean thin lineart, softly painted background, "
            "saturated deep cobalt-blue monochrome palette, high contrast with deep shadows, soft bloom around light sources, subtle film grain, 16:9 widescreen. "
            "Setting: a small, sparse child's bedroom at night with plain bare dark-blue walls, a square air-conditioner vent high on the wall, "
            "cold moonlight from a window, and a small mushroom-shaped night lamp glowing warm yellow.")
FIRST = ("Close-up of a square metal air-conditioner vent grille high on a plain dark-blue bedroom wall at night, its slats dark. "
         "A thin wisp of black smoke is just beginning to leak out between the slats; faint glowing white slit eyes are barely visible in the darkness behind the grille. "
         "Cold moonlight across the wall. No people, no other objects. Quiet, ominous, the moment before something bursts out. ") + IMGSTYLE
LAST = ("Close-up, low angle from a pillow looking up at a dark, open square air-conditioner vent hole high on a dark-blue bedroom wall, its grille missing. "
        "Deep in the darkness inside the vent hole, many pairs of glowing white slit snake eyes are open, crowded inside the duct. "
        "At the bottom of the frame in the foreground, slightly out of focus, the head of an old patchwork teddy bear sewn from mismatched brown corduroy, faded denim and cream felt patches "
        "with thick stitched seams, one small black button eye and one round amber glass bead eye glowing bright gold, the brightest thing in the frame. "
        "Cold, creepy, very dark frame. ") + IMGSTYLE
NEGIMG = ("3D render, CGI, realistic, photorealistic, storybook illustration, watercolor, bright, daylight, text, watermark, logo, posters, toys, extra limbs, extra eyes on the girl")

tbl = "\n".join(f"| {r[0]} | {r[1]:.1f}–{r[2]:.1f} | {r[2]-r[1]:.1f} วิ | " +
                (next(x[6] for x in S if x[0] == r[0]) if r[0] != "black" else "จอดำ") + " |" for r in rows)
fight = sum(d for sid, d, *_ in S if sid in ("s02","s03","s04","s05","s06","s07","s08","s09","s10","s11","s12","s13","s14"))
md = f"""# หมีปะชุน (Patchwork Bear) — prompt ทั้งเรื่องสำหรับ Kling 4.5

หนังสั้นอนิเมะสยอง ไม่มีบทพูด {len(S)} ช็อต ยาว 35 วิ · 16:9 · โครงเดียวกับ "กระต่ายถุงเท้า" (hook สั้น สู้ยาว) แต่สู้แบบ **ฟันรัว ๆ ด้วยเข็มคู่**
เปิดเรื่องด้วย hook 1.5 วิ แล้วเข้าฉากสู้ทันที — ช่วงต่อสู้ ~{fight:.1f} วิ (วิที่ 1.5–26.9) เทียบกับเรื่องแมว ~16 วิ
สู้หลายที่: พื้น → ผนัง → ช่องแอร์ → ร่วงลงพื้น · ทุกช็อตแอ็กชันสั่งรอยฟันสีขาว (slash trail), speed lines, ภาพติดตา

**เรื่องย่อ:** เปิดมาฝาช่องแอร์ระเบิดหลุดพุ่งเข้ากล้อง งูเงาพุ่งออกมาจะงับเด็กหญิงที่หลับอยู่ — วินาทีสุดท้ายเข็มนิตติ้งคู่ฟันกากบาทกระแทกหัวงูกระเด็น
ตุ๊กตาหมีปะชุนตาอำพันวาบ แล้วฟันรัว ๆ ไล่จากพื้น ขึ้นผนัง ถึงช่องแอร์ จนงูแตกเป็นควันตามรอยฟัน — แต่หลังช่องแอร์ยังมีตางูลืมขึ้นอีกหลายคู่

## ลำดับช็อต
| ช็อต | เวลา | ยาว | เนื้อหา |
|---|---|---|---|
{tbl}

## ปรับตามคลิปตัวอย่างฉากต่อสู้ (อนิเมะทีวีวาดมือ 23 วิ)
ที่วัดได้ → ที่ใส่ใน prompt:
- **สีคู่ตรงข้าม:** ฉากแดงไฟ แต่รอยฟันเป็นแสงฟ้าเรืองตัดกัน → ของเราฉากน้ำเงิน รอยฟันเป็น **โค้งแสงสีทองเรือง** (สีเดียวกับตาหมี)
- **รอยฟันเป็นโค้ง/วงแหวนใหญ่รอบตัว + ประกายไฟ ถ่านลอยเต็มจอ + speed lines** → สั่งทุกช็อตสู้
- **สเกลต่างกันมาก:** ตัวละครจิ๋วกระเด็นหน้ามอนสเตอร์ยักษ์ → ช็อต 7 หมีตัวจิ๋ว vs งูยักษ์
- **กล้องเคลื่อนตามคนวิ่ง** (ไม่นิ่งตลอดแบบเรื่องแมว) → ช็อต 4 แทร็กข้าง, ช็อต 10 กล้องเงยตาม
- **แฟลชขาวเต็มจอ + แสงดาวสี่แฉก** ตอนปะทะใหญ่, ระเบิดแสงทุกครั้งที่ฟันโดน → ช็อต 13–14 แฟลชทอง
- **เสียงดังตลอด** (-14.6 LUFS ไม่มีช่วงเงียบ, กลองหนัก) → สั่งเพลงต่อสู้กลองไทโกะในส่วนเสียง
- **ตัดเร็วมาก** (~40 จุดตัดใน 23 วิ ช็อตละ ~0.3–1 วิ) — Kling ทำช็อตสั้นขนาดนี้ไม่ได้ ผมจะทำตอนตัดต่อแทน: ซอยช็อตแอ็กชันให้สั้นลง แทรกช็อตหน้าใกล้ แทรกแฟลชขาวตรงจังหวะฟันโดน

## บทเรียนที่ใส่ไว้แล้ว (จากเรื่องแมว)
- ฉากต่อสู้ทุกช็อต **กล้องหันออกจากเตียง / เด็กไม่อยู่ในเฟรม** — เรื่องแมวเด็กหายจากเตียงกลางฉากสู้
- ตอนจบให้ตาสว่างที่ ~วิที่ 33 และ "ค้างไว้จนจบ" — เรื่องแมวตาเขียวติดแค่ 0.6 วิสุดท้าย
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
ถ้าแอปให้ใส่ภาพอ้างอิงสไตล์ ใส่ภาพจากเรื่องแมว (`../yarn-cat/kling/s02_first_frame.png`) ให้สี/ลายเส้นตรงกัน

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
open(OUT + "patch_bear_kling45_prompt.md", "w").write(md)

# shotlist for assemble (start/end filled after measuring the generated clip)
shots = []
for sid, dur, cam, act, ch, fx, note in S:
    d = {"id": sid, "dur": dur, "file": "clips/kling45_draft.mp4", "start": None, "end": None, "motion": "action" if sid in ("s02","s04","s05","s06","s07","s08","s09","s10","s11","s13","s14") else "subtle", "note": note}
    d.update(fx); shots.append(d)
cfg = {"name": "patch_bear_kling45", "title": "หมีปะชุน (Patchwork Bear)",
       "logline": "ตุ๊กตาหมีปะชุนฟันรัวด้วยเข็มนิตติ้งคู่ สู้งูเงาที่ไหลออกจากช่องแอร์ เพื่อปกป้องเด็กหญิงที่หลับอยู่ — แต่หลังช่องแอร์ยังมีอีก",
       "width": 1920, "height": 1080, "fps": 60, "interpolate": True, "on_twos": False, "grade": "none", "bloom": 0.2, "grain": 3, "vignette": False,
       "delogo": {"ref": [848, 480], "boxes": [[17, 17, 36, 36], [683, 444, 150, 25]]},
       "audio": {"mode": "source"}, "shots": shots}
json.dump(cfg, open(OUT + "shotlist_kling45.json", "w"), ensure_ascii=False, indent=2)
print("total", total, "chars", len(prompt), "fight", fight, "first", len(FIRST), "last", len(LAST))
