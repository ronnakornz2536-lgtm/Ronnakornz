# รวม model_ltx.py + app_ui.py + presets.json เป็นโน้ตบุ๊ก Colab ไฟล์เดียว
import json, pathlib
H = pathlib.Path(__file__).parent
md = lambda s: {"cell_type": "markdown", "metadata": {}, "source": s}
code = lambda s: {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s}
presets = (H / "presets.json").read_text(encoding="utf-8")
cells = [
 md("# 🎌 A5 Historical Cartoon — เจนวิดีโอ AI จากมือถือ (LTX-Video บน Colab ฟรี)\n\n"
    "1. เมนู **รันไทม์ → เปลี่ยนประเภทรันไทม์ → T4 GPU** → บันทึก\n"
    "2. เมนู **รันไทม์ → เรียกใช้ทั้งหมด** (Run all)\n"
    "3. รอประมาณ 10–15 นาที (ครั้งแรกต้องดาวน์โหลดโมเดล ~25GB)\n"
    "4. เซลล์สุดท้ายจะขึ้นลิงก์ `https://xxxx.gradio.live` → เปิดบนมือถือได้เลย\n\n"
    "ทำบนมือถือทั้งหมดก็ได้ (เปิด Colab ในเบราว์เซอร์มือถือ) แต่ห้ามปิดแท็บ Colab ระหว่างใช้งาน"),
 code("!nvidia-smi --query-gpu=name,memory.total --format=csv || echo '❌ ยังไม่ได้เลือก GPU: รันไทม์ → เปลี่ยนประเภทรันไทม์ → T4 GPU'"),
 code("%%capture\n!pip install -U \"diffusers>=0.32\" transformers accelerate bitsandbytes sentencepiece imageio imageio-ffmpeg \"gradio>=6,<7\""),
 code("%%writefile presets.json\n" + presets),
 code((H / "model_ltx.py").read_text(encoding="utf-8")),
 code((H / "app_ui.py").read_text(encoding="utf-8")),
 code("# ===== เปิดหน้าเว็บ → กดลิงก์ gradio.live ที่ขึ้นมา (เปิดบนมือถือได้) =====\n"
      "demo = build_ui(generate, \"presets.json\")\n"
      "demo.launch(share=True, debug=True, **demo.launch_kw)"),
 md("### (ไม่บังคับ) เก็บไฟล์ลง Google Drive\nวิดีโออยู่ที่ `/content/outputs` และจะหายเมื่อปิด Colab ถ้าต้องการเก็บ ให้กดหยุดเซลล์ด้านบนก่อน แล้วรันเซลล์นี้"),
 code("from google.colab import drive\ndrive.mount('/content/drive')\n!mkdir -p /content/drive/MyDrive/a5_videos && cp -v /content/outputs/*.mp4 /content/drive/MyDrive/a5_videos/"),
]
nb = {"cells": cells, "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4", "provenance": []},
      "kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 0}
json.dump(nb, open(H / "a5_video_colab.ipynb", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", len(cells), "cells")
