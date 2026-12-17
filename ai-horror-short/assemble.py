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
    "night_blue": "eq=contrast=1.06:brightness=-0.03:saturation=1.05,"
                  "colorbalance=rs=-0.06:gs=-0.02:bs=0.10:rm=-0.04:bm=0.06:rh=0.02:bh=0.03",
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
    if speed != 1.0:
        f.append(f"setpts=PTS/{speed}")
    f.append(f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1")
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
    g = GRADES.get(s.get("grade", cfg.get("grade", "night_blue")), "")
    if g:
        f.append(g)
    if cfg.get("vignette", True):
        f.append("vignette=angle=PI/5")
    grain = cfg.get("grain", 5)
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
        inp = ["-ss", str(s.get("start", 0)), "-i", src]
    vf = shot_filter(s, W, H, fps, cfg)
    run(["ffmpeg", "-y", "-v", "error", *inp, "-an", "-vf", vf, "-t", str(dur),
         *enc, path_out])


def black_seg(path_out, dur, W, H, fps, enc):
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-t", str(dur), "-i",
         f"color=c=black:s={W}x{H}:r={fps}", "-vf", "format=yuv420p", *enc, path_out])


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


def export_prompts(cfg, path):
    style = cfg.get("style", "")
    chars = cfg.get("characters", {})
    L = [f"# {cfg.get('title', 'untitled')} — prompts\n",
         f"**Style block (ต่อท้ายทุก prompt):** {style}\n"]
    if chars:
        L.append("## ตัวละคร (ใช้คำบรรยายเดิมทุกช็อต / ทำภาพอ้างอิงตัวละครก่อน)\n")
        for k, v in chars.items():
            L.append(f"- **{k}**: {v}")
        L.append("")
    _, total = timeline(cfg["shots"])
    L.append(f"รวม {len(cfg['shots'])} ช็อต ยาว {total:.1f} วินาที\n")
    for s in cfg["shots"]:
        L.append(f"## {s['id']} — {s['dur']}s  ({s.get('in', 'cut')})  ไฟล์: `{s.get('file', '')}`")
        if s.get("note"):
            L.append(f"_{s['note']}_\n")
        if s.get("image_prompt"):
            L.append(f"**Image (เฟรมแรก):**\n```\n{s['image_prompt']} {style}\n```")
        if s.get("video_prompt"):
            L.append(f"**Video (image-to-video, เจนยาว ≥ {max(5, round(s['dur'] + 1))}s):**\n"
                     f"```\n{s['video_prompt']}\n```")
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
    ap.add_argument("--audio-only", action="store_true")
    ap.add_argument("--stills", action="store_true")
    a = ap.parse_args()

    cfg = json.load(open(a.shotlist, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.shotlist))
    name = cfg.get("name", "short")
    if a.prompts:
        export_prompts(cfg, os.path.join(base, f"{name}_prompts.md"))
        return

    W, H = (640, 360) if a.preview else (cfg.get("width", 1920), cfg.get("height", 1080))
    fps = cfg.get("fps", 30)
    enc = ["-c:v", "libx264", "-preset", "ultrafast" if a.preview else "medium",
           "-crf", "23" if a.preview else "17", "-r", str(fps)]
    tl, total = timeline(cfg["shots"])
    work = os.path.join(base, "build" + ("_preview" if a.preview else ""))
    os.makedirs(work, exist_ok=True)

    wav = os.path.join(work, "audio.wav")
    print(f"เสียง: สังเคราะห์ {total:.2f}s ...")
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
