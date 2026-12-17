"""เจนคลิป AI ทั้ง 14 บรรทัดด้วย LTX-Video 0.9.8 2B distilled บนซีพียู (ภาพของผู้ใช้เป็นเฟรมแรก)
ใช้:  python gen_clips.py [W H] [ลำดับบรรทัด เช่น 1 5 12]   (ข้ามคลิปที่มีแล้ว)
"""
import gc, json, math, os, sys, time, torch
from PIL import Image
from huggingface_hub import hf_hub_download, snapshot_download
from transformers import T5EncoderModel, T5TokenizerFast
from diffusers import LTXConditionPipeline, LTXVideoTransformer3DModel, AutoencoderKLLTXVideo
from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
from diffusers.utils import export_to_video

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(f"{HERE}/../..")
OUT = f"{HERE}/build"; os.makedirs(OUT, exist_ok=True)
args = sys.argv[1:]
W, H = (int(args[0]), int(args[1])) if len(args) >= 2 else (448, 800)
only = [int(a) for a in args[2:]]
SEEDS = [int(s) for s in os.environ.get("SEEDS", "42").split(",")]   # หลาย seed → ให้ pick_best.py เลือก
FPS, DT = 24, torch.bfloat16
torch.set_num_threads(os.cpu_count())

tl = json.load(open(f"{PROJ}/timeline.json")); lines = tl["lines"]
for i, l in enumerate(lines):
    l["e"] = lines[i + 1]["t"] if i + 1 < len(lines) else tl["end"]
LP = json.load(open(f"{HERE}/line_prompts.json"))
REUSED = {4, 9, 10, 12}   # บรรทัดที่ใช้ภาพข้างเคียง → เริ่มจากมุมซูมปลายทาง ให้ไม่ซ้ำกับฉากก่อนหน้า
CROP = {7: (0.3, 0.5, 3.35)}   # s07 เป็นการ์ตูน 3 ช่อง → ใช้ช่องกลางช่องเดียว

def first_frame(n, l):
    im = Image.open(f"{PROJ}/assets/{l['img']}.jpg").convert("RGB")
    cx, cy, z = CROP.get(n) or (l["cam"][1] if n in REUSED else l["cam"][0])
    sw, sh = im.size; cw, ch = sw / z, sh / z
    left = min(max(cx * sw - cw / 2, 0), sw - cw); top = min(max(cy * sh - ch / 2, 0), sh - ch)
    return im.resize((W, H), Image.LANCZOS, box=(left, top, left + cw, top + ch))

todo = []
for n, l in enumerate(lines, 1):
    if only and n not in only:
        continue
    frames = math.ceil((l["e"] - l["t"]) * FPS / 8) * 8 + 1
    for seed in SEEDS:
        path = f"{OUT}/clip{n:02d}_{W}x{H}" + ("" if SEEDS == [42] else f"_s{seed}") + ".mp4"
        if not os.path.exists(path):
            todo.append((n, path, frames, LP[str(n)], first_frame(n, l), seed))
print("จะเจน:", [t[0] for t in todo], f"{W}x{H}", flush=True)
if not todo: sys.exit()

ckpt = hf_hub_download("Lightricks/LTX-Video", "ltxv-2b-0.9.8-distilled.safetensors")
base = snapshot_download("Lightricks/LTX-Video-0.9.5", allow_patterns=["model_index.json", "scheduler/*", "tokenizer/*",
                         "transformer/config.json", "vae/config.json", "text_encoder/config.json"])
t5dir = snapshot_download("city96/t5-v1_1-xxl-encoder-bf16")
T = time.time()
# 1) อ่านพรอมต์ทั้งหมดด้วย T5 ทีเดียว แล้วปล่อยแรม
te = T5EncoderModel.from_pretrained(t5dir, torch_dtype=DT)
p = LTXConditionPipeline.from_pretrained(base, text_encoder=te, transformer=None, vae=None, torch_dtype=DT,
                                         tokenizer=T5TokenizerFast.from_pretrained(base, subfolder="tokenizer"))
emb = {}
with torch.inference_mode():
    for n, _, _, prompt, _, _ in todo:
        if n in emb: continue
        pe, pm, _, _ = p.encode_prompt(prompt, do_classifier_free_guidance=False, max_sequence_length=256, device="cpu", dtype=DT)
        emb[n] = (pe, pm)
del p, te; gc.collect()
# 2) ตัวทำวิดีโอ
tr = LTXVideoTransformer3DModel.from_single_file(ckpt, config=base, subfolder="transformer", torch_dtype=DT)
vae = AutoencoderKLLTXVideo.from_single_file(ckpt, config=base, subfolder="vae", torch_dtype=DT)
vae.enable_tiling()
pipe = LTXConditionPipeline.from_pretrained(base, text_encoder=None, tokenizer=None, transformer=tr, vae=vae, torch_dtype=DT)
pipe.set_progress_bar_config(disable=True)
print(f"โหลดเสร็จ {time.time()-T:.0f}s", flush=True)
for n, path, frames, _, img, seed in todo:
    t1 = time.time()
    img.save(f"{OUT}/first{n:02d}.png")
    with torch.inference_mode():
        v = pipe(conditions=[LTXVideoCondition(image=img, frame_index=0)], prompt_embeds=emb[n][0],
                 prompt_attention_mask=emb[n][1], width=W, height=H, num_frames=frames, frame_rate=FPS,
                 guidance_scale=1.0, timesteps=[1000, 993, 987, 981, 975, 909, 725, 0.03],
                 decode_timestep=0.05, decode_noise_scale=0.025, image_cond_noise_scale=0.0,
                 generator=torch.Generator().manual_seed(seed)).frames[0]
    export_to_video(v, path + ".tmp.mp4", fps=FPS); os.replace(path + ".tmp.mp4", path)
    print(f"คลิป {n:02d} seed {seed}: {frames} เฟรม {time.time()-t1:.0f}s", flush=True)
print(f"ครบ รวม {time.time()-T:.0f}s", flush=True)
