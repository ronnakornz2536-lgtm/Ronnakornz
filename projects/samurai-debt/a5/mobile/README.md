# เจนวิดีโอ AI (A5) จากโทรศัพท์

โทรศัพท์รันโมเดลวิดีโอเองไม่ไหว จึงใช้มือถือเป็นหน้าจอสั่งงาน แล้วให้ GPU ฟรีบนคลาวด์ทำงานแทน มี 2 ทาง

## ทาง 1 — ลองทันที: Hugging Face Spaces (เปิดในเบราว์เซอร์มือถือ)

ตรวจแล้วว่าสถานะ RUNNING (ธ.ค. 2026) ใช้ GPU ฟรีแบบ ZeroGPU: มีโควตาต่อวัน ถ้าไม่ล็อกอินจะได้โควตาน้อยมาก

| Space | ทำอะไร | เหมาะกับ |
|---|---|---|
| https://huggingface.co/spaces/Lightricks/ltx-video-distilled | LTX-Video ข้อความ/ภาพ → วิดีโอ เร็ว | ทดลองพรอมต์ |
| https://huggingface.co/spaces/zerogpu-aoti/wan2-2-fp8da-aoti-faster | Wan 2.2 ภาพ → วิดีโอ (เร็ว) | ใส่ภาพฉาก s01.jpg ให้ขยับ |
| https://huggingface.co/spaces/multimodalart/wan2-1-fast | Wan 2.1 ภาพ → วิดีโอ | ทางเลือกสำรอง |
| https://huggingface.co/spaces/multimodalart/wan-2-2-first-last-frame | Wan 2.2 กำหนดเฟรมแรก+เฟรมสุดท้าย | คุมท่าเริ่ม-จบ |

วิธีใช้: เปิดลิงก์ → อัปโหลดภาพฉาก (เช่น `assets/s05.jpg`) → วางพรอมต์ภาษาอังกฤษจาก `presets.json` → Generate
(Space ของคนอื่นอาจปิดหรือเปลี่ยนได้ทุกเมื่อ)

## ทาง 2 — ใช้ระยะยาว: Colab + หน้าเว็บภาษาไทยของเราเอง

เปิดโน้ตบุ๊ก (เปิดบนมือถือได้):
https://colab.research.google.com/github/ronnakornz2536-lgtm/Ronnakornz/blob/claude/beautiful-faraday-93s2j8/projects/samurai-debt/a5/mobile/a5_video_colab.ipynb

1. รันไทม์ → เปลี่ยนประเภทรันไทม์ → **T4 GPU**
2. รันไทม์ → **เรียกใช้ทั้งหมด** → รอ 10–15 นาที (ครั้งแรกดาวน์โหลดโมเดล)
3. กดลิงก์ `https://….gradio.live` ที่เซลล์สุดท้าย → ได้หน้าเว็บนี้บนมือถือ:
   เลือกฉาก C01–C14 (พรอมต์ A5 ใส่ไว้ให้) → ใส่ภาพเฟรมแรกได้ → กดสร้าง → ดู/ดาวน์โหลด MP4

ข้อจำกัด: Colab ฟรีใช้ GPU ได้ราววันละไม่กี่ชั่วโมง, คลิป 4 วินาทีบน T4 น่าจะใช้ 3–8 นาที, คุณภาพ LTX-Video ต่ำกว่า Veo/Gemini Omni ชัดเจน

## ไฟล์
- `a5_video_colab.ipynb` — โน้ตบุ๊กที่ใช้จริง (สร้างจาก `build_notebook.py`)
- `model_ltx.py` — โหลด LTX-Video ให้พอดี T4 (T5 แบบ 8 บิต, VAE tiling) + ฟังก์ชันเจน
- `app_ui.py` — หน้าเว็บ Gradio ภาษาไทย ออกแบบสำหรับจอมือถือ
- `presets.json` — พรอมต์ 14 ฉากที่ย่อจาก `../prompts.md` (สร้างจาก `build_presets.py`)
