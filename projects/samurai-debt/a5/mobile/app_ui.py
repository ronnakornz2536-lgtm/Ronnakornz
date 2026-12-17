# ===== หน้าเว็บภาษาไทยสำหรับมือถือ (Gradio) =====
import json, random, gradio as gr

def build_ui(generate, presets_path="presets.json"):
    data = json.load(open(presets_path, encoding="utf-8"))
    presets, NEG = data["presets"], data["negative"]
    names = list(presets)
    SIZES = {"9:16 เร็ว (384×672)": (384, 672), "9:16 คมขึ้น (448×800)": (448, 800), "2:3 (512×768)": (512, 768)}

    css = """
    .gradio-container {max-width: 560px !important; margin: auto; padding: 8px !important}
    #go {font-size: 1.2em; min-height: 56px}
    textarea {font-size: 16px !important}   /* กัน iPhone ซูมเข้าเองตอนแตะช่องพิมพ์ */
    """
    def run(name, prompt, negative, image, size, seconds, steps, guidance, seed, rand, progress=gr.Progress()):
        if not prompt.strip():
            raise gr.Error("ยังไม่มีพรอมต์")
        if rand:
            seed = random.randint(0, 2**31 - 1)
        w, h = SIZES[size]
        path, info = generate(prompt, negative, image, w, h, seconds, steps, guidance, seed, progress)
        return path, path, info, seed

    with gr.Blocks(title="A5 วิดีโอ AI") as demo:
        gr.Markdown("## 🎌 A5 Historical Cartoon — เจนวิดีโอจากมือถือ\nเลือกฉาก → (ใส่ภาพเฟรมแรกถ้ามี) → กด **สร้างวิดีโอ** แล้วรอ 3–8 นาที")
        preset = gr.Dropdown(names, value=names[0], label="ฉาก (พรอมต์สำเร็จรูป)")
        prompt = gr.Textbox(presets[names[0]], label="พรอมต์ (ภาษาอังกฤษ แก้ได้)", lines=6)
        image = gr.Image(type="pil", label="ภาพเฟรมแรก (ไม่ใส่ก็ได้ — ใส่แล้วตัวละครจะเหมือนภาพมากขึ้น)",
                         sources=["upload", "clipboard"], height=260)
        go = gr.Button("🎬 สร้างวิดีโอ", variant="primary", elem_id="go")
        info = gr.Markdown()
        video = gr.Video(label="ผลลัพธ์", autoplay=True, loop=True, height=480)
        file = gr.File(label="ดาวน์โหลด MP4")
        with gr.Accordion("ตั้งค่าเพิ่มเติม", open=False):
            size = gr.Radio(list(SIZES), value=list(SIZES)[0], label="ขนาด")
            seconds = gr.Slider(2, 6, value=4, step=0.5, label="ความยาว (วินาที)")
            steps = gr.Slider(10, 50, value=30, step=1, label="จำนวนขั้น (มาก = สวยขึ้นแต่ช้า)")
            guidance = gr.Slider(1, 6, value=3, step=0.5, label="ความเคร่งตามพรอมต์")
            with gr.Row():
                seed = gr.Number(42, label="seed", precision=0)
                rand = gr.Checkbox(True, label="สุ่ม seed ทุกครั้ง")
            negative = gr.Textbox(NEG, label="สิ่งที่ไม่ต้องการ", lines=3)
        gr.Markdown("💡 ทิปส์: ภาพเฟรมแรกควรเป็นภาพฉากแนวตั้ง 9:16 ภาพเดียว (เช่น s01.jpg) ไม่ใช่แผ่นตัวละคร 3 มุม\n\n"
                    "⚠️ ห้ามปิดแท็บ Colab บนคอมหรือมือถือ ระหว่างใช้งาน ลิงก์นี้ใช้ได้ราว 72 ชม. หรือจนกว่า Colab จะตัด")
        preset.change(lambda n: presets[n], preset, prompt)
        go.click(run, [preset, prompt, negative, image, size, seconds, steps, guidance, seed, rand],
                 [video, file, info, seed], concurrency_limit=1)
    demo.queue(max_size=8)
    demo.launch_kw = dict(css=css, theme=gr.themes.Soft())   # Gradio 6 รับ css/theme ตอน launch
    return demo
