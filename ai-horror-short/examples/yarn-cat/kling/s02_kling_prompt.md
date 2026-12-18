# s02 — ทดสอบ Kling (image-to-video)

**ภาพเฟรมแรก:** `s02_first_frame.png` (1280x720 ดึงจากคลิป Flow ครั้งที่ 2 เฟรมแรก = คมที่สุด)

## ตั้งค่า
- โหมด: **Image to Video** → อัปโหลด `s02_first_frame.png` เป็นเฟรมแรก (ไม่ต้องใส่เฟรมท้าย)
- ความยาว: **5 วินาที** (ช็อตนี้ใช้ 5.0 วิ)
- คุณภาพ: เลือกโหมดคุณภาพสูงสุดที่มี (เช่น Professional / Master — ชื่อเปลี่ยนตามเวอร์ชัน)
- สัดส่วน: ตามภาพ (16:9)
- ถ้ามีแถบ "ทำตาม prompt / ความสร้างสรรค์" ให้เลื่อนไปทาง **ทำตาม prompt**
- ถ้ามีตัวควบคุมกล้อง: เลือก **นิ่ง / ไม่ขยับ (static)**
- เจน **1 คลิป** พอ แล้วส่งมาให้ตรวจ

## Prompt (ช่องหลัก)
```
The black ink creature slowly lowers its head toward the sleeping girl, its long claws tightening on the bed frame, its smoky edges flickering slightly. The girl keeps sleeping without moving. The knitted cat doll on the rug stays completely still. The moonlight beam and the room stay still. Static camera, no camera movement. Japanese 2D anime, cel animation, limited animation with held poses, subtle motion only.
```

## Negative prompt (ช่องสิ่งที่ไม่ต้องการ)
```
camera movement, zoom, pan, camera shake, 3D render, realistic, photorealistic, morphing, extra eyes, extra limbs, new characters, the girl waking up, the cat doll moving, text, subtitles, watermark, blurry, distorted face
```

## จะตรวจอะไรเมื่อได้คลิป (เทียบกับ Flow ครั้งที่ 2 และต้นฉบับ)
- การขยับต่อเฟรม: ต้นฉบับ 0.33 · Flow 0.51 (ยิ่งใกล้ต้นฉบับยิ่งดี)
- กล้องเลื่อน: ต้นฉบับ 0 px · Flow 3 px
- ตาสัตว์ประหลาดคงที่ 2 ดวง, เด็กกับแมวไม่ขยับ, ลุคสีไม่เพี้ยนจากเฟรมแรก
