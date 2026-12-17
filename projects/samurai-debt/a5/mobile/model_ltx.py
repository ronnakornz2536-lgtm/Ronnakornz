# ===== โหลดโมเดล LTX-Video ให้พอดีกับ GPU T4 ฟรีของ Colab (VRAM 15GB, RAM 12GB) =====
import gc, os, time, torch, numpy as np
from PIL import Image, ImageOps
from diffusers import LTXPipeline, LTXImageToVideoPipeline, AutoencoderKLLTXVideo, LTXVideoTransformer3DModel
from diffusers.utils import export_to_video
from transformers import T5EncoderModel, T5TokenizerFast, BitsAndBytesConfig

REPO = "Lightricks/LTX-Video"
# T4 ไม่มี bf16 ในตัว → ใช้ fp16 (ถ้าได้ภาพดำ/สีเพี้ยน ให้ลองตั้ง DTYPE = torch.bfloat16 แล้วรันเซลล์นี้ใหม่)
DTYPE = torch.bfloat16 if torch.cuda.is_bf16_supported(including_emulation=False) else torch.float16
print("ใช้ dtype:", DTYPE)

# ตัวเข้ารหัสข้อความ T5 ใหญ่มาก (~19GB แบบ fp32) → บีบเป็น 8 บิต เหลือ ~5GB
text_encoder = T5EncoderModel.from_pretrained(
    REPO, subfolder="text_encoder",
    quantization_config=BitsAndBytesConfig(load_in_8bit=True),
    torch_dtype=torch.float16, device_map={"": 0}, low_cpu_mem_usage=True)
tokenizer = T5TokenizerFast.from_pretrained(REPO, subfolder="tokenizer")
transformer = LTXVideoTransformer3DModel.from_pretrained(REPO, subfolder="transformer", torch_dtype=DTYPE).to("cuda")
vae = AutoencoderKLLTXVideo.from_pretrained(REPO, subfolder="vae", torch_dtype=DTYPE).to("cuda")
vae.enable_tiling()   # ถอดรหัสวิดีโอทีละแผ่น ลดการใช้ VRAM

t2v = LTXPipeline.from_pretrained(REPO, text_encoder=text_encoder, tokenizer=tokenizer,
                                  transformer=transformer, vae=vae, torch_dtype=DTYPE)
i2v = LTXImageToVideoPipeline(**t2v.components)   # ใช้ส่วนประกอบชุดเดียวกัน ไม่กินหน่วยความจำเพิ่ม
gc.collect(); torch.cuda.empty_cache()
print("โหลดเสร็จ ใช้ VRAM %.1f GB" % (torch.cuda.memory_allocated() / 1e9))

OUT = "/content/outputs" if os.path.isdir("/content") else "outputs"
os.makedirs(OUT, exist_ok=True)
FPS = 24

def fit_image(img, w, h):
    """ครอปกลางภาพให้ได้สัดส่วนเดียวกับวิดีโอ แล้วย่อ"""
    return ImageOps.fit(img.convert("RGB"), (w, h), Image.LANCZOS, centering=(0.5, 0.45))

def generate(prompt, negative, image, w, h, seconds, steps, guidance, seed, progress=None):
    frames = int(round(seconds * FPS / 8)) * 8 + 1          # LTX ต้องการจำนวนเฟรมแบบ 8k+1
    g = torch.Generator("cuda").manual_seed(int(seed))
    kw = dict(prompt=prompt, negative_prompt=negative, width=w, height=h, num_frames=frames,
              num_inference_steps=int(steps), guidance_scale=float(guidance), generator=g,
              max_sequence_length=256)
    if progress is not None:
        kw["callback_on_step_end"] = lambda p, i, t, k: (progress((i + 1) / steps, desc=f"ขั้นที่ {i+1}/{int(steps)}"), k)[1]
    t0 = time.time()
    with torch.inference_mode():
        if image is not None:
            video = i2v(image=fit_image(image, w, h), **kw).frames[0]
        else:
            video = t2v(**kw).frames[0]
    path = f"{OUT}/a5_{time.strftime('%H%M%S')}_s{int(seed)}.mp4"
    export_to_video(video, path, fps=FPS)
    torch.cuda.empty_cache()
    return path, f"เสร็จใน {time.time()-t0:.0f} วินาที · {frames} เฟรม · {w}x{h} · seed {int(seed)}"
