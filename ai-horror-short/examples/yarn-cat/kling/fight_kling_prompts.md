# ฉากต่อสู้ s04–s09 — prompt สำหรับ Kling

ยังไม่มีภาพเฟรมแรกของฉากเหล่านี้ จึงใช้ **ภาพอ้างอิงตัวละคร** ที่ครอปจากเฟรม s02 (หน้าตาจะตรงกับ s02):

| ไฟล์ | ตัวละคร |
|---|---|
| `ref_cat.png` | ตุ๊กตาแมวไหมพรม |
| `ref_ink.png` | สัตว์ประหลาดหมึก |
| `ref_girl.png` | เด็กหญิง |

## ตั้งค่า
- โหมด: สร้างวิดีโอโดยใส่ **ภาพอ้างอิงหลายภาพ** (ใน Kling เรียก Elements / Multi-Image Reference — ชื่อเปลี่ยนตามเวอร์ชัน)
  ใส่เฉพาะภาพตัวละครที่อยู่ในช็อตนั้น (ดูหัวข้อแต่ละช็อต)
- สัดส่วน **16:9** · คุณภาพสูงสุดที่มี · ถ้ามีแถบ "ทำตาม prompt / ความสร้างสรรค์" ให้เลื่อนไปทาง **ทำตาม prompt**
- **เจน s06 ก่อนช็อตเดียว** ส่งมาให้ตรวจ ผ่านแล้วค่อยทำช็อตที่เหลือ

## Negative prompt (ใช้ช่องนี้ทุกช็อต)
```
3D render, realistic, photorealistic, extra eyes, extra limbs, extra characters, more than one cat doll, the girl waking up, text, subtitles, watermark, distorted face, bright daylight
```

---

## ⭐ s06 — ต่อสู้ช่วงยาว (ใช้ 6.0 วิ → เจน **10 วิ**) · อ้างอิง: cat, ink, girl
```
Wide shot of a dark moonlit child's bedroom. The knitted cat doll and the black ink creature from the reference images wrestle and tumble across the wooden floor beside the bed, the doll clinging to the creature, black ink splattering on the floor. The little girl from the reference image keeps sleeping in the bed, undisturbed. Fast smeared action motion with heavy motion blur, short impactful hits. Japanese 2D anime film, cel-shaded, clean thin lineart, deep cobalt blue palette, moonlight beam from the window, a warm crescent-moon nightlight on the bedside table.
```

## s04 — หมัดแมวเข้าขากรรไกร (ใช้ 1.1 วิ → เจน 5 วิ) · อ้างอิง: cat, ink, girl
```
Close shot over the sleeping girl's head in a dark bedroom. The knitted paw of the cat doll from the reference image punches up from the bottom of the frame into the needle-teeth jaw of the black ink creature, knocking the jaw upward. One fast hit with smeared motion blur. Japanese 2D anime film, cel-shaded, clean thin lineart, deep cobalt blue palette, cold moonlight.
```

## s05 — ตาลูกแก้วสว่างวาบ (ใช้ 0.8 วิ → เจน 5 วิ) · อ้างอิง: cat, ink
```
Extreme close-up of the knitted cat doll's face from the reference image, holding the black ink creature's jaw open with both paws. Its green glass marble eye suddenly flares with bright green light. Very little movement, static camera. Japanese 2D anime film, cel-shaded, clean thin lineart, deep cobalt blue palette, dark night.
```

## s07 — มุมฮีโร่ (ใช้ 2.0 วิ → เจน 5 วิ) · อ้างอิง: cat, ink
```
Very low angle from behind the knitted cat doll from the reference image, standing on a round blue rug, holding a long wooden knitting needle like a spear, a loose red yarn trailing from its paw. The black ink creature looms blurred in the background. The doll tightens its grip and the red yarn sways slightly. Static camera, subtle motion. Japanese 2D anime film, cel-shaded, clean thin lineart, deep cobalt blue palette, moonlight beam.
```

## s08 — มัดด้วยด้ายแดง (ใช้ 3.7 วิ → เจน 5 วิ) · อ้างอิง: cat, ink
```
Medium shot beside a bed in a dark bedroom. The black ink creature from the reference image is pinned flat on the wooden floor, wrapped tightly in red yarn, a long wooden knitting needle stuck through it into the floorboards, its two white eyes wide open. The knitted cat doll stands over it with its green marble eye glowing. The creature twitches weakly against the yarn. Static camera. Japanese 2D anime film, cel-shaded, clean thin lineart, deep cobalt blue palette, moonlight on the floor.
```

## s09 — ละลายเป็นแอ่งหมึก (ใช้ 1.6 วิ → เจน 5 วิ) · อ้างอิง: cat, ink
```
Medium shot in a dark bedroom. The black ink creature from the reference image collapses and melts into a spreading puddle of black ink on the wooden floor, wisps of black smoke rising. The knitted cat doll stands at the edge of the puddle. Fast smeared motion with motion blur. Japanese 2D anime film, cel-shaded, clean thin lineart, deep cobalt blue palette, moonlight.
```

---
ตอนประกอบ: โค้ดใส่ motion blur, กล้องสั่น, impact frame, เสียงกระแทก/กรีดร้อง และตัดช่วงที่ดีที่สุดให้เอง (ตั้งค่าไว้แล้วใน `shotlist.json`)
