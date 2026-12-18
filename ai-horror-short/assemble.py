#!/usr/bin/env python3
"""ประกอบหนังสั้นสยองแนวอนิเมะ AI จาก shotlist.json

    python assemble.py shotlist.json                # เรนเดอร์จริง 1920x1080
    python assemble.py shotlist.json --preview      # ทดลองเร็ว 640x360
    python assemble.py shotlist.json --prompts      # ส่งออก prompts.md ไว้ก๊อปไปเจนภาพ/วิดีโอ
    python assemble.py shotlist.json --audio-only   # ทำแค่เสียง (ฟังก่อน)
    python assemble.py shotlist.json --stills       # ดึงภาพนิ่งกลางแต่ละช็อตไว้ตรวจลุค

ต้องมี ffmpeg, numpy, scipy  (ดูรูปแบบ shotlist ใน README.md)
"""
import argparse
import json
import re
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfx  # noqa: E402

FONT = "/usr/local/share/fonts/prompt/Prompt-thai-Bold.ttf"
IMG_EXT = (".png", ".jpg", ".jpeg", ".webp")

GRADES = {
    # โทนน้ำเงินกลางคืนแบบคลิปตัวอย่าง (ทำให้คลิปจาก AI หลายตัวดูเป็นเรื่องเดียวกัน)
    # ใช้เฉพาะเมื่อคลิปจากหลายเครื่องมือสีไม่เข้ากัน — ถ้าภาพเจนมาถูกโทนแล้วอย่าใช้ (ทดสอบแล้วทำภาพมืด/เพี้ยน)
    "night_blue": "colorbalance=rs=-0.03:bs=0.04:rm=-0.02:bm=0.03",
    "warm_morning": "eq=contrast=1.02:brightness=0.02:saturation=1.08,"
                    "colorbalance=rs=0.05:bs=-0.04:rm=0.04:bm=-0.03",
    "none": "",
}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(" ".join(cmd) + "\n" + r.stderr[-3000:])
        raise SystemExit(f"ffmpeg ล้มเหลว (exit {r.returncode})")
    return r


def probe_dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def probe_wh(path):
    try:
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height", "-of", "csv=p=0", path],
                           capture_output=True, text=True).stdout.strip().split(",")
        return int(o[0]), int(o[1])
    except Exception:
        return None


def timeline(shots):
    """คืน [(shot, start_ของช็อต, gap_ดำก่อนหน้า)] และความยาวรวม"""
    t, out = 0.0, []
    for s in shots:
        gap = s.get("in_dur", 0.4) if s.get("in") == "black" else 0.0
        t += gap
        out.append((s, t, gap))
        t += s["dur"]
    return out, t


def resolve_time(v, starts, ends):
    """เวลาใน audio.beds รับได้ทั้งตัวเลข หรือ 's03' (ต้นช็อต) หรือ 's03.end'"""
    if isinstance(v, (int, float)):
        return float(v)
    if v.endswith(".end"):
        return ends[v[:-4]]
    return starts[v]


def shot_filter(s, W, H, fps, cfg):
    dur = s["dur"]
    speed = s.get("speed", 1.0)
    f = []
    # ลบลายน้ำ: cfg["delogo"] = {"ref": [w, h], "boxes": [[x, y, w, h], ...]} พิกัดตามขนาด ref
    # (ย่อ/ขยายตามขนาดคลิปจริงอัตโนมัติ) ใช้ได้ดีบนพื้นมืด/เรียบ บนลายละเอียดจะเห็นรอยเบลอเล็กน้อย
    dl = s.get("delogo", cfg.get("delogo"))
    if dl and s.get("_src_wh"):
        sw, sh_ = s["_src_wh"]
        rw, rh = dl.get("ref", [sw, sh_])
        for x, y, w, h in dl["boxes"]:
            X, Y = max(1, round(x * sw / rw)), max(1, round(y * sh_ / rh))
            Wd, Hd = round(w * sw / rw), round(h * sh_ / rh)
            Wd, Hd = min(Wd, sw - X - 1), min(Hd, sh_ - Y - 1)
            f.append(f"delogo=x={X}:y={Y}:w={Wd}:h={Hd}")
    if speed != 1.0:
        f.append(f"setpts=PTS/{speed}")
    f.append(f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1")
    # interpolate: สร้างเฟรมแทรกให้ลื่น (เช่น 24 -> 60fps) ทำที่ความละเอียดต้นทาง ก่อนย่อ/ขยาย
    # ช้ามากบนเครื่องไม่มี GPU และฉากขยับเร็วอาจเห็นภาพบิด — ตั้งปิดต่อช็อตได้ด้วย "interpolate": false
    if s.get("interpolate", cfg.get("interpolate", False)):
        f.insert(len(f) - 1, f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    f.append(f"fps={fps}")
    # กล้องดันเข้าช้า ๆ (push) หรือถอยออก (pull) — ช่วยให้ภาพนิ่ง/คลิปนิ่งดูมีชีวิต
    push = s.get("push", 0.0)
    if push:
        z = f"(1+{abs(push)}*{'t' if push > 0 else f'({dur}-t)'}/{dur})"
        f.append(f"scale=w='ceil({W}*{z}/2)*2':h='ceil({H}*{z}/2)*2':eval=frame,"
                 f"crop={W}:{H}:x='(iw-{W})/2':y='(ih-{H})/2'")
    # กล้องสั่นตอนปะทะ: shake = {"at":0.0, "amount":14, "len":0.5}
    sh = s.get("shake")
    if sh:
        a, at, ln = sh.get("amount", 12), sh.get("at", 0.0), sh.get("len", 0.5)
        k = f"if(between(t,{at},{at + ln}),{a}*exp(-(t-{at})*{6 / ln}),0)"
        f.append(f"pad=iw+{2 * a}:ih+{2 * a}:{a}:{a}:color=black,"
                 f"crop={W}:{H}:x='{a}+{k}*sin(t*83)':y='{a}+{k}*cos(t*67)'")
    f.append(f"tpad=stop_mode=clone:stop_duration={dur}")
    f.append(f"trim=duration={dur},setpts=PTS-STARTPTS")
    opt = lambda k, d: s.get(k, cfg.get(k, d))  # noqa: E731  ค่าต่อช็อต > ค่าทั้งเรื่อง > ค่าเริ่มต้น
    # motion blur สำหรับช็อตแอ็กชัน (ต้นฉบับช็อตต่อสู้เบลอทั้งช็อต) ช่วยซ่อนภาพเละของ AI
    if s.get("blur"):
        f.append("tmix=frames=3:weights='1 2 1'")
    # ขยับแบบอนิเมะ "on twos": ต้นฉบับวัดได้ ~12 ภาพใหม่/วินาที ส่วนคลิป AI ลื่น 24-30 ภาพ/วินาที
    # จึงดูลอย -> ลดเหลือ 12 แล้วเล่นที่ fps เดิม (ค้างภาพละ 2-3 เฟรม)
    if opt("on_twos", True):
        f.append(f"fps=12,fps={fps}")
    # impact frame แบบอนิเมะ: แวบภาพขาว-ดำคอนทราสต์จัด (ตัวละครขาวบนพื้นดำ) ~0.1 วิ ตอนปะทะ
    # ต้นฉบับใช้ที่ 24.66 วิ  impact = {"at": 0.0, "dur": 0.12}
    imp = s.get("impact")
    if imp:
        a0, a1 = imp.get("at", 0.0), imp.get("at", 0.0) + imp.get("dur", 0.12)
        en = f"enable='between(t,{a0},{a1})'"
        f.append(f"hue=s=0:{en},curves=all='0/0 0.42/0 0.58/1 1/1':{en}")
    grade = opt("grade", "none")
    if grade == "flow_blue":
        # ปรับคลิปจาก Flow (เทาอมฟ้า) ให้เป็นน้ำเงินเข้มแบบต้นฉบับ โดยกันพื้นที่สีอุ่นไว้ (ไฟหัวเตียง/ตาเรือง)
        # วัดจากคลิปทดสอบ s02: sat 0.52 -> 0.78, RGB 0.15,0.22,0.29 -> 0.09,0.21,0.40 (ต้นฉบับ 0.10,0.24,0.41)
        warm = "clip((r(X,Y)-b(X,Y))*5,0,255)"
        f.append("format=gbrp,split=3[fg0][fo0][fm0];"
                 "[fg0]colorchannelmixer=rr=0.68:gg=1.08:bb=1.40,curves=all='0/0 0.25/0.21 0.75/0.81 1/1'[fg1];"
                 f"[fm0]scale=iw/4:ih/4,geq=r='{warm}':g='{warm}':b='{warm}',gblur=sigma=3,scale={W}:{H}[fm1];"
                 "[fg1][fo0][fm1]maskedmerge,format=yuv420p")
    else:
        g = GRADES.get(grade, "")
        if g:
            f.append(g)
    # bloom: แสงฟุ้งรอบจุดสว่าง (หน้าต่าง, ไฟหัวเตียง, ตาเรือง) แบบในต้นฉบับ
    bloom = opt("bloom", 0.2)
    if bloom:
        # ต้องผสมใน RGB (gbrp): ถ้าผสม screen ใน YUV ช่องสี U/V จะถูกดันจนภาพอมม่วง (บั๊กที่เจอจากคลิปทดสอบ s02)
        f.append(f"format=gbrp,split[m][g];[g]curves=all='0/0 0.72/0 1/1',gblur=sigma={max(2, W // 90)}[gb];"
                 f"[m][gb]blend=all_mode=screen:all_opacity={bloom},format=yuv420p")
    if opt("vignette", False):
        f.append("vignette=angle=PI/5")
    grain = opt("grain", 3)
    if grain:
        f.append(f"noise=alls={grain}:allf=t")
    if s.get("text"):  # ไตเติล/ข้อความบนจอ (เช่นชื่อเรื่องตอนจบ)
        txt = s["text"].replace("'", "\u2019").replace(":", "\\:")
        fs = int(H * s.get("text_size", 0.11))
        f.append(f"drawtext=fontfile={FONT}:text='{txt}':fontsize={fs}:fontcolor=white@0.92:"
                 f"x=(w-text_w)/2:y=(h-text_h)/2:alpha='min(1,max(0,(t-0.3)/0.8))'")
    tin = s.get("in", "cut")
    d = s.get("in_dur", 0.25)
    if tin == "flash":
        f.append(f"fade=t=in:st=0:d={s.get('flash_dur', 0.18)}:color=white")
    elif tin in ("fade", "black"):
        f.append(f"fade=t=in:st=0:d={d}")
    if s.get("out") == "fade":
        od = s.get("out_dur", 0.5)
        f.append(f"fade=t=out:st={dur - od}:d={od}")
    f.append("format=yuv420p")
    return ",".join(f)


def render_shot(s, path_out, W, H, fps, cfg, base, enc):
    dur = s["dur"]
    src = s.get("file")
    if src:
        src = os.path.join(base, src)
    if not src or not os.path.exists(src):
        (print(f"  ! {s['id']}: ไม่พบไฟล์ {src} -> ใช้จอดำแทน") if src else None)
        inp = ["-f", "lavfi", "-t", str(dur), "-i", f"color=c=0x0a0f1e:s={W}x{H}:r={fps}"]
    elif src.lower().endswith(IMG_EXT):
        inp = ["-loop", "1", "-framerate", str(fps), "-t", str(dur), "-i", src]
    else:
        need = dur * s.get("speed", 1.0)
        have = probe_dur(src)
        if have is not None and have - s.get("start", 0) < need - 0.05:
            print(f"  · {s['id']}: คลิปยาว {have:.2f}s ไม่พอ {need:.2f}s -> ค้างเฟรมสุดท้าย")
        # "end" = เวลาจบของช็อตในคลิปต้นทาง (เช่นคลิปหลายช็อตจาก Kling) ตั้งก่อนจุดตัดจริง ~1 เฟรม
        # (ffmpeg -t ยังหยิบเฟรมที่เริ่มตรงขอบมาด้วย) กันไม่ให้หยิบเฟรม
        # ของช็อตถัดไปมาตอนแปลง fps — ถ้าสั้นไปจะค้างเฟรมสุดท้ายแทน
        lim = ["-t", f"{s['end'] - s.get('start', 0):.3f}"] if "end" in s else []
        inp = ["-ss", str(s.get("start", 0)), *lim, "-i", src]
        s = dict(s, _src_wh=probe_wh(src))
    vf = shot_filter(s, W, H, fps, cfg)
    run(["ffmpeg", "-y", "-v", "error", *inp, "-an", "-vf", vf, "-t", str(dur),
         *enc, path_out])


def black_seg(path_out, dur, W, H, fps, enc):
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-t", str(dur), "-i",
         f"color=c=black:s={W}x{H}:r={fps}", "-vf", "format=yuv420p", *enc, path_out])


def build_source_audio(cfg, tl, total, base, out_wav, sr=48000):
    """audio.mode = "source": ใช้เสียงเดิมของคลิป ตัดตามช่วงเดียวกับภาพทุกช็อต (ไม่ใส่เสียงสังเคราะห์)
    ช่วงจอดำใช้เสียงต้นทางที่ต่อจากช็อตก่อนหน้า ต่อรอยด้วย fade สั้น ๆ กันเสียงคลิก"""
    import wave
    import numpy as np
    n = int(round(total * sr))
    mix = np.zeros((n, 2), np.float32)
    fade = int(0.008 * sr)

    def grab(src, t0, dur):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.4f}", "-t", f"{dur:.4f}", "-i", src,
                              "-vn", "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"],
                             capture_output=True).stdout
        return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

    def place(seg, at):
        if not len(seg):
            return
        k = min(fade, len(seg) // 2)
        if k:
            r = np.linspace(0, 1, k, dtype=np.float32)[:, None]
            seg[:k] *= r
            seg[-k:] *= r[::-1]
        i = int(round(at * sr))
        m = min(len(seg), n - i)
        if m > 0:
            mix[i:i + m] += seg[:m]

    prev = None  # (src, เวลาจบในต้นทาง)
    for s, st, gap in tl:
        src = s.get("file") and os.path.join(base, s["file"])
        if gap and prev:
            place(grab(prev[0], prev[1], gap), st - gap)
        if src and os.path.exists(src) and not src.lower().endswith(IMG_EXT):
            t0 = s.get("start", 0)
            place(grab(src, t0, s["dur"]), st)
            prev = (src, t0 + s["dur"])
        else:
            prev = None
    pk = float(np.abs(mix).max()) if n else 0
    lim = 10 ** (-1 / 20)
    if pk > lim:  # กันแตกเท่านั้น ไม่ปรับความดังอื่น
        mix *= lim / pk
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())


def build_audio(cfg, tl, total, out_wav):
    starts = {s["id"]: st for s, st, _ in tl}
    ends = {s["id"]: st + s["dur"] for s, st, _ in tl}
    beds = []
    for b in cfg.get("audio", {}).get("beds", []):
        beds.append({**b, "from": resolve_time(b["from"], starts, ends),
                     "to": resolve_time(b["to"], starts, ends)})
    events = []
    for s, st, _ in tl:
        for e in s.get("sfx", []):
            events.append({**e, "at": st + e.get("at", 0.0)})
    for e in cfg.get("audio", {}).get("events", []):
        events.append({**e, "at": resolve_time(e["at"], starts, ends) + e.get("offset", 0)})
    sfx.build_track(total, beds, events, out_wav,
                    master_peak_db=cfg.get("audio", {}).get("peak_db", -1.0))


def flow_text(text, names):
    """แทนชื่อตัวละครตัวพิมพ์ใหญ่ (GIRL, CAT's, the INK creature) ด้วยชื่อเรียกธรรมดา"""
    for k, v in names.items():
        text = re.sub(rf"\bthe {k}\b", v, text)
        text = re.sub(rf"\b{k}'s\b", f"{v}'s", text)
        text = re.sub(rf"\b{k}\b", v, text)
    text = re.sub(r"\b(\w+) \1\b", r"\1", text)  # คำซ้ำติดกัน เช่น "creature creature"
    return text[:1].upper() + text[1:]


def export_flow(cfg, path):
    """prompt สำหรับ Google Flow แบบ Text to Video (ไม่ต้องมีภาพก่อน):
    ฉาก + คำบรรยายตัวละครเต็มทุกช็อต + การขยับ + สไตล์ เพราะแต่ละช็อตเจนแยกกัน AI จำตัวละครข้ามช็อตไม่ได้"""
    style = cfg.get("style", "")
    vstyle = cfg.get("video_style", {})
    chars = cfg.get("characters", {})
    names = cfg.get("flow_names", {k: k.lower() for k in chars})
    _, total = timeline(cfg["shots"])
    L = [f"# {cfg.get('title', 'untitled')} — prompt สำหรับ Flow (Text to Video)\n",
         f"รวม {len(cfg['shots'])} ช็อต ยาว {total:.1f} วินาที · ตั้งค่า: แนวนอน 16:9 · เลือกโมเดลคุณภาพสูงสุดที่มี (Quality ไม่ใช่ Fast)\n",
         "## ลำดับการเจน (ประหยัดเครดิต)",
         "1. เจน **ช็อตทดสอบ ⭐ อันเดียว** (ขอ 2 ผลลัพธ์ต่อครั้งพอ) → ส่งคลิปให้ Claude ตรวจลุค/การขยับก่อน",
         "2. ผ่านแล้วค่อยเจนช็อตอื่นทีละช็อต",
         "3. เสียงที่ Flow ใส่มาไม่ต้องสนใจ — ตอนประกอบเราตัดทิ้งและใส่เสียงของเราเอง",
         "4. คลิปยาว 8 วิ แต่เราใช้แค่ช่วงที่ดีที่สุดตามความยาวช็อต\n"]
    shots = sorted(cfg["shots"], key=lambda s: not s.get("test_shot"))
    for s in shots:
        if not (s.get("image_prompt") or s.get("video_prompt")):
            continue
        both = s.get("image_prompt", "") + " " + s.get("video_prompt", "")
        present = [k for k in chars if re.search(rf"\b{k}\b", both)]
        cdesc = " ".join(f"{names[k][0].upper() + names[k][1:]} is {chars[k]}." for k in present)
        scene = flow_text(s.get("image_prompt", ""), names)
        action = flow_text(s.get("video_prompt", ""), names)
        suf = vstyle.get(s.get("motion", "subtle"), "")
        prompt = f"{scene} {cdesc} Action: {action} Style: {style} {suf}".replace("  ", " ")
        tag = "  ⭐ ช็อตทดสอบ — เจนอันนี้อันเดียวก่อน" if s.get("test_shot") else ""
        L.append(f"## {s['id']} — ใช้ {s['dur']}s{tag}")
        if s.get("note"):
            L.append(f"_{s['note']}_\n")
        L.append(f"```\n{prompt}\n```\n")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    print("wrote", path)


def export_prompts(cfg, path):
    style = cfg.get("style", "")
    vstyle = cfg.get("video_style", {})
    chars = cfg.get("characters", {})
    _, total = timeline(cfg["shots"])
    L = [f"# {cfg.get('title', 'untitled')} — prompts\n",
         f"{cfg.get('logline', '')}\n",
         f"รวม {len(cfg['shots'])} ช็อต ยาว {total:.1f} วินาที\n",
         "## ลำดับการเจน (ประหยัดเครดิต)",
         "1. เจน **ภาพ** อ้างอิงตัวละครก่อน (ด้านล่าง) เลือกแบบที่ใช่ แล้วใช้เป็นภาพอ้างอิงทุกช็อต",
         "2. เจนเฉพาะ **ช็อตทดสอบ** (ภาพก่อน → ส่งให้ Claude ตรวจ → ค่อยทำวิดีโอ) ห้ามเจนทั้งเรื่องทีเดียว",
         "3. ช็อตทดสอบผ่านแล้วค่อยเจนช็อตที่เหลือ: ภาพเฟรมแรก → วิดีโอจากภาพ (Frames to Video)",
         "4. คลิปวิดีโอยาวกว่าที่ใช้ได้ — เราใช้แค่ช่วงที่ดีที่สุดตามความยาวช็อต (ตั้ง `start` ใน shotlist)\n"]
    if chars:
        L.append("## ภาพอ้างอิงตัวละคร (เจนก่อน)\n")
        for k, v in chars.items():
            cstyle = cfg.get("character_style", style)
            L.append(f"**{k}**\n```\nCharacter reference sheet, {v}, front view and side view, "
                     f"neutral pose, plain dark blue background. {cstyle}\n```")
        L.append("")
    shots = sorted(cfg["shots"], key=lambda s: not s.get("test_shot"))
    for s in shots:
        if not (s.get("image_prompt") or s.get("video_prompt")):
            continue
        tag = "  ⭐ ช็อตทดสอบ — เจนอันนี้อันเดียวก่อน" if s.get("test_shot") else ""
        L.append(f"## {s['id']} — ใช้ {s['dur']}s  ไฟล์: `{s.get('file', '')}`{tag}")
        if s.get("note"):
            L.append(f"_{s['note']}_\n")
        if s.get("image_prompt"):
            L.append(f"**ภาพเฟรมแรก:**\n```\n{s['image_prompt']} {style}\n```")
        if s.get("video_prompt"):
            suf = vstyle.get(s.get("motion", "subtle"), "")
            L.append(f"**วิดีโอจากภาพ ({s.get('motion', 'subtle')}):**\n```\n{s['video_prompt']} {suf}\n```")
        L.append("")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    print("wrote", path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shotlist")
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument("--preview", action="store_true", help="640x360 เร็ว ๆ")
    ap.add_argument("--prompts", action="store_true")
    ap.add_argument("--flow", action="store_true", help="prompt สำหรับ Flow แบบ Text to Video")
    ap.add_argument("--audio-only", action="store_true")
    ap.add_argument("--stills", action="store_true")
    a = ap.parse_args()

    cfg = json.load(open(a.shotlist, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.shotlist))
    name = cfg.get("name", "short")
    if a.flow:
        export_flow(cfg, os.path.join(base, f"{name}_flow_prompts.md"))
        return
    if a.prompts:
        export_prompts(cfg, os.path.join(base, f"{name}_prompts.md"))
        return

    W, H = (640, 360) if a.preview else (cfg.get("width", 1920), cfg.get("height", 1080))
    fps = cfg.get("fps", 30)
    enc = ["-c:v", "libx264", "-preset", "ultrafast" if a.preview else "medium",
           "-crf", "23" if a.preview else "17", "-r", str(fps)]
    # ปัดความยาวทุกช็อต (และจอดำ) ให้ลงเฟรมพอดี ไม่งั้นภาพเลื่อนจากเสียงสะสมทีละช็อต
    for s in cfg["shots"]:
        s["dur"] = round(s["dur"] * fps) / fps
        if s.get("in") == "black":
            s["in_dur"] = round(s.get("in_dur", 0.4) * fps) / fps
    tl, total = timeline(cfg["shots"])
    work = os.path.join(base, "build" + ("_preview" if a.preview else ""))
    os.makedirs(work, exist_ok=True)

    wav = os.path.join(work, "audio.wav")
    print(f"เสียง: {'เสียงเดิมของคลิป' if cfg.get('audio', {}).get('mode') == 'source' else 'สังเคราะห์'} {total:.2f}s ...")
    if cfg.get("audio", {}).get("mode") == "source":
        build_source_audio(cfg, tl, total, base, wav)
    else:
        build_audio(cfg, tl, total, wav)
    if a.audio_only:
        print("wrote", wav)
        return

    if a.stills:
        sd = os.path.join(base, "stills")
        os.makedirs(sd, exist_ok=True)
        for s, _, _ in tl:
            p = os.path.join(work, f"{s['id']}.mp4")
            render_shot(s, p, W, H, fps, cfg, base, enc)
            run(["ffmpeg", "-y", "-v", "error", "-ss", str(s["dur"] / 2), "-i", p,
                 "-frames:v", "1", os.path.join(sd, f"{s['id']}.jpg")])
        print("stills ->", sd)
        return

    parts = []
    for i, (s, st, gap) in enumerate(tl):
        print(f"ช็อต {s['id']}  {st:6.2f}s  +{s['dur']}s  {s.get('in', 'cut')}")
        if gap:
            p = os.path.join(work, f"{i:02d}_black.mp4")
            black_seg(p, gap, W, H, fps, enc)
            parts.append(p)
        p = os.path.join(work, f"{i:02d}_{s['id']}.mp4")
        render_shot(s, p, W, H, fps, cfg, base, enc)
        parts.append(p)

    lst = os.path.join(work, "concat.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
    silent = os.path.join(work, "video_silent.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent])
    out = a.out or os.path.join(base, f"{name}{'_preview' if a.preview else ''}.mp4")
    tmp = out + ".tmp.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp])
    shutil.move(tmp, out)
    print(f"เสร็จ: {out}  ({probe_dur(out):.2f}s)")


if __name__ == "__main__":
    main()
