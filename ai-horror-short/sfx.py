"""สังเคราะห์เสียงบรรยากาศสำหรับหนังสั้นสยองขวัญแนวอนิเมะ (ไม่มีพากย์)
ใช้แค่ numpy + scipy ไม่ต้องโหลดไฟล์เสียงจากที่ไหน

bed (เสียงพื้นยาวตลอดช่วง): piano, lullaby, lullaby_broken, drone, tension, warm, silence
sfx (เสียงจุดเดียว): screech, hit, boom, whoosh, riser, heartbeat, creak, stinger,
                     shimmer, tick, wind_up, breath, glitch
"""
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
RNG = np.random.default_rng(7)


# ---------- ตัวช่วยพื้นฐาน ----------
def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def env_ad(n, attack, decay):
    """envelope ขึ้นเร็ว-ลงแบบ exponential (วินาที)"""
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return a * np.exp(-np.maximum(t - attack, 0) / max(decay, 1e-4))


def fade(x, fin=0.02, fout=0.05):
    n = len(x)
    i, o = min(int(fin * SR), n), min(int(fout * SR), n)
    if i:
        x[:i] *= np.linspace(0, 1, i)
    if o:
        x[n - o:] *= np.linspace(1, 0, o)
    return x


def bandpass(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def lowpass(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, fs=SR, output="sos"), x)


def highpass(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, btype="high", fs=SR, output="sos"), x)


def noise(n):
    return RNG.standard_normal(n)


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) or 1.0
    return x / m * peak


def reverb(x, size=2.2, mix=0.35, damp=4000):
    """reverb แบบ convolution ด้วย IR ที่เป็น noise ลดหลั่น (ห้องมืดกว้าง ๆ)"""
    n = int(size * SR)
    ir = noise(n) * np.exp(-np.arange(n) / SR * (6.9 / size))
    ir = lowpass(ir, damp)
    ir /= np.sqrt(np.sum(ir ** 2))
    wet = signal.fftconvolve(x, ir)[: len(x)]
    return (1 - mix) * x + mix * wet * 0.6


def to_stereo(x, width=0.0):
    """width>0 ทำให้ซ้ายขวาต่างกันนิดหน่อย (delay ฝั่งขวา)"""
    if width <= 0:
        return np.stack([x, x], 1)
    d = int(width * 0.012 * SR)
    r = np.concatenate([np.zeros(d), x[: len(x) - d]])
    return np.stack([x, r], 1)


# ---------- BED ----------
def bed_drone(dur, base=55.0):
    """โทนต่ำหลอน ๆ: sine ต่ำสองตัว detune + noise ต่ำ ๆ ที่หายใจช้า ๆ"""
    t = t_axis(dur)
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t)
    x = (np.sin(2 * np.pi * base * t) + 0.7 * np.sin(2 * np.pi * base * 1.498 * t + 1)
         + 0.5 * np.sin(2 * np.pi * (base * 1.006) * t))
    air = lowpass(noise(len(t)), 300) * 2.5
    x = (x * 0.5 + air * 0.5) * lfo
    return to_stereo(fade(norm(x, 0.5), 1.0, 1.0), 0.6)


def bed_tension(dur, base=55.0):
    """drone + clustre เสียงสูงสั่น (tremolo) ที่ค่อย ๆ ดังขึ้น -> ลุ้น"""
    t = t_axis(dur)
    d = bed_drone(dur, base)[:, 0]
    grow = np.linspace(0.15, 1.0, len(t)) ** 1.5
    trem = 0.5 + 0.5 * np.sin(2 * np.pi * 7.5 * t)
    cl = sum(np.sin(2 * np.pi * f * t + p) for f, p in ((880, 0), (932.3, 1), (987.8, 2)))
    cl = cl * trem * grow * 0.12
    x = d + cl
    return to_stereo(fade(reverb(norm(x, 0.6), 1.8, 0.3), 0.3, 0.3), 0.8)


# ทำนองกล่องดนตรีแต่งใหม่ (pentatonic) : (โน้ต MIDI, จังหวะ)
LULLABY = [(76, 1), (79, 1), (81, 2), (79, 1), (76, 1), (74, 2),
           (72, 1), (74, 1), (76, 1), (79, 1), (76, 3), (0, 1),
           (81, 1), (84, 1), (81, 1), (79, 1), (76, 2), (74, 2),
           (72, 1), (76, 1), (74, 1), (72, 1), (72, 3), (0, 1)]


def bell(freq, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * freq * t) * env_ad(n, 0.002, 0.9)
         + 0.45 * np.sin(2 * np.pi * freq * 2.76 * t) * env_ad(n, 0.002, 0.25)
         + 0.2 * np.sin(2 * np.pi * freq * 5.4 * t) * env_ad(n, 0.001, 0.08))
    return x


def bed_lullaby(dur, bpm=96, detune=0.0, slow_down=False):
    """กล่องดนตรีกล่อมนอน วนซ้ำจนครบเวลา  detune>0 = เพี้ยน ๆ หลอน ๆ
    slow_down=True = กลไกลานหมด ค่อย ๆ ช้าลงและต่ำลงตอนท้าย"""
    out = np.zeros(int(dur * SR) + SR * 3)
    beat = 60 / bpm
    pos, i = 0.0, 0
    while pos < dur:
        note, beats = LULLABY[i % len(LULLABY)]
        k = 1.0
        if slow_down:
            k = 1 + 1.5 * (pos / dur) ** 2
        if note:
            f = 440 * 2 ** ((note - 69) / 12) * (1 + detune * RNG.uniform(-1, 1) * 0.03)
            if slow_down:
                f /= 1 + 0.12 * (pos / dur) ** 2
            b = bell(f, 2.0)
            s = int(pos * SR)
            out[s:s + len(b)] += b
        pos += beats * beat * 0.5 * k
        i += 1
    out = out[: int(dur * SR)]
    out = reverb(out, 2.5, 0.45, 6000)
    return to_stereo(fade(norm(out, 0.45), 0.05, 0.6), 0.5)


def bed_warm(dur):
    """pad อบอุ่นตอนจบ (คอร์ด C maj7 นุ่ม ๆ) ใช้ฉากเช้า/ฉากอบอุ่น"""
    t = t_axis(dur)
    x = np.zeros(len(t))
    for m in (48, 55, 64, 71, 76):
        f = 440 * 2 ** ((m - 69) / 12)
        for dt in (-0.004, 0.004):
            x += np.sin(2 * np.pi * f * (1 + dt) * t + RNG.uniform(0, 6))
    x = lowpass(x, 1800)
    x *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.2 * t)
    return to_stereo(fade(reverb(norm(x, 0.35), 3.0, 0.4), 1.2, 1.5), 0.7)


def bed_silence(dur):
    """'เงียบ' ที่ไม่เงียบสนิท: room tone เบามาก"""
    x = lowpass(noise(int(dur * SR)), 900) * 0.01
    return to_stereo(x)


def add_at(buf, x, t):
    """บวกเสียง x ลงใน buf ที่เวลา t (ตัดส่วนที่เกินท้าย buffer)"""
    s0 = int(t * SR)
    m = min(len(x), len(buf) - s0)
    if m > 0:
        buf[s0:s0 + m] += x[:m]


def piano_note(freq, dur=3.0, vel=1.0):
    """โน้ตเปียโนสังเคราะห์: harmonic ที่เพี้ยนนิด ๆ (inharmonic) + เสียงค้อนกระทบ"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    B = 0.0004
    for k in range(1, 9):
        fk = freq * k * np.sqrt(1 + B * k * k)
        if fk > SR / 2.2:
            break
        x += (1 / k ** 1.3) * np.sin(2 * np.pi * fk * t) * np.exp(-t * (0.9 + 0.7 * k) * (freq / 440) ** 0.3)
    x *= np.clip(t / 0.004, 0, 1)
    x += bandpass(noise(n), 800, 4000) * env_ad(n, 0.001, 0.01) * 0.05
    return x * vel


# คอร์ดเบสมือซ้าย (MIDI) วนทีละห้อง: C - Am - F - G
PIANO_BASS = [48, 45, 41, 43]


def bed_piano(dur, bpm=72):
    """เพลงกล่อมเปียโนช้า ๆ (ทำนองแต่งเอง) แบบช่วงต้น/ท้ายของคลิปต้นฉบับ"""
    out = np.zeros(int(dur * SR) + SR * 4)
    beat = 60 / bpm
    # มือขวา: ทำนอง LULLABY (C5-C6) เล่นเป็นโน้ตเขบ็ตหนึ่งชั้น
    pos, i = 0.0, 0
    while pos < dur:
        note, beats = LULLABY[i % len(LULLABY)]
        if note:
            b = piano_note(440 * 2 ** ((note - 69) / 12), 3.0, 0.8 * RNG.uniform(0.85, 1.0))
            add_at(out, b, pos)
        pos += beats * beat * 0.5
        i += 1
    # มือซ้าย: เบสเบา ๆ + คอร์ดกระจาย (ราก-ห้า-ทบ-ห้า) ช่วง 170-520 Hz ทุกห้อง
    bar = 0
    while bar * 4 * beat < dur:
        r = PIANO_BASS[bar % len(PIANO_BASS)]
        for m, off, v in ((r, 0, 0.25), (r + 12, 0, 0.45), (r + 19, 1.0, 0.45), (r + 24, 2.0, 0.42), (r + 19, 3.0, 0.4)):
            b = piano_note(440 * 2 ** ((m - 69) / 12), 4.0, v)
            add_at(out, b, (bar * 4 + off) * beat)
        bar += 1
    out = out[: int(dur * SR)]
    out = reverb(out, 2.8, 0.4, 5000)
    return to_stereo(fade(norm(out, 0.5), 0.05, 0.8), 0.5)


BEDS = {"piano": bed_piano, "drone": bed_drone, "tension": bed_tension, "lullaby": bed_lullaby,
        "lullaby_broken": lambda d: bed_lullaby(d, detune=1.0, slow_down=True),
        "warm": bed_warm, "silence": bed_silence}


# ---------- SFX จุดเดียว ----------
def sfx_hit(dur=1.6):
    """ตูมหนัก ๆ ตอนตัดฉาก/ปะทะ: sub ลงพิทช์ + เสียงแตก"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 30 + 90 * np.exp(-t * 18)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, 0.002, 0.45)
    crack = highpass(noise(n), 1500) * env_ad(n, 0.001, 0.04)
    x = reverb(sub + 0.5 * crack, 1.5, 0.25)
    return to_stereo(norm(x, 0.95))


def sfx_boom(dur=3.0):
    """boom แบบหนังตัวอย่าง (ต่ำ ยาว ก้อง)"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 28 + 50 * np.exp(-t * 6)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, 0.005, 1.0)
    x += lowpass(noise(n), 200) * env_ad(n, 0.01, 0.5) * 0.6
    return to_stereo(norm(reverb(x, 3.0, 0.35), 0.95), 0.5)


def sfx_whoosh(dur=0.7):
    """วูบ: noise กรองความถี่กวาดขึ้นแล้วลง (เงาพุ่ง/กล้องสะบัด)"""
    n = int(dur * SR)
    x = noise(n)
    out = np.zeros(n)
    hop = 512
    for s in range(0, n, hop):
        p = s / n
        c = 300 + 2500 * np.sin(np.pi * p)
        seg = x[s:s + hop * 4]
        out[s:s + hop] += bandpass(seg, c * 0.6, min(c * 1.6, 20000))[:hop][: len(out[s:s + hop])]
    out *= np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return to_stereo(norm(lowpass(out, 6000), 0.7), 1.0)


def sfx_riser(dur=2.0):
    """เสียงไต่ขึ้นก่อนตัดฉากตกใจ (วาง at = เวลาตัด - dur)"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    f = 200 * (8 ** p)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
    nz = highpass(noise(n), 2000) * p
    x = (tone * 0.4 + nz * 0.6) * p ** 2
    x[-int(0.005 * SR):] *= np.linspace(1, 0, int(0.005 * SR))
    return to_stereo(norm(reverb(x, 1.0, 0.2), 0.8), 0.8)


def sfx_heartbeat(dur=2.0, bpm=70):
    n = int(dur * SR)
    out = np.zeros(n)
    beat = 60 / bpm
    for s in np.arange(0, dur, beat):
        for off, g in ((0, 1.0), (0.22, 0.7)):
            i = int((s + off) * SR)
            m = min(int(0.25 * SR), n - i)
            if m <= 0:
                continue
            tt = np.arange(m) / SR
            out[i:i + m] += g * np.sin(2 * np.pi * (45 + 20 * np.exp(-tt * 30)) * tt) * env_ad(m, 0.003, 0.06)
    return to_stereo(norm(lowpass(out, 150), 0.9))


def sfx_creak(dur=1.5):
    """ประตูตู้เอี๊ยด: sawtooth ความถี่ต่ำที่สั่นไม่สม่ำเสมอ ผ่าน resonance"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 18 + 10 * np.sin(2 * np.pi * 0.7 * t) + 4 * lowpass(noise(n), 5) * 20
    saw = signal.sawtooth(2 * np.pi * np.cumsum(np.maximum(f, 5)) / SR)
    x = sum(bandpass(saw, c * 0.92, c * 1.08) for c in (720, 1450, 2600))
    x *= np.sin(np.pi * np.linspace(0, 1, n)) ** 0.5
    return to_stereo(norm(reverb(x, 1.6, 0.3), 0.6))


def sfx_stinger(dur=2.5):
    """เสียงประสานไม่ลงตัวกระแทกตอนเฉลยตอนจบ (jump scare)"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = sum(signal.sawtooth(2 * np.pi * f * t) for f in (110, 116.5, 155.6, 233, 246.9))
    x = lowpass(x, 2500) * env_ad(n, 0.004, 0.7)
    x += sfx_hit(dur)[:, 0] * 0.6
    return to_stereo(norm(reverb(x, 2.5, 0.35), 0.95), 0.6)


def sfx_shimmer(dur=2.0):
    """ประกายวิ้ง ๆ ตอนของเล่นตื่น/ไฟติด"""
    n = int(dur * SR)
    out = np.zeros(n)
    for k in range(9):
        s = int(k * 0.07 * SR)
        f = 440 * 2 ** ((84 + [0, 4, 7, 11, 12, 16, 19, 23, 24][k] - 69) / 12)
        b = bell(f, 1.2) * 0.4
        m = min(len(b), n - s)
        out[s:s + m] += b[:m]
    return to_stereo(norm(reverb(out, 2.0, 0.5), 0.5), 0.8)


def sfx_tick(dur=0.15):
    n = int(dur * SR)
    x = bandpass(noise(n), 2500, 6000) * env_ad(n, 0.0005, 0.008)
    return to_stereo(norm(x, 0.5))


def sfx_wind_up(dur=1.2):
    """เสียงไขลาน (คลิกถี่ ๆ)"""
    n = int(dur * SR)
    out = np.zeros(n)
    tk = sfx_tick()[:, 0]
    for s in np.arange(0, dur - 0.15, 0.085):
        i = int(s * SR)
        out[i:i + len(tk)] += tk * RNG.uniform(0.6, 1.0)
    return to_stereo(out)


def sfx_breath(dur=1.8):
    """ลมหายใจของสิ่งในความมืด"""
    n = int(dur * SR)
    x = bandpass(noise(n), 250, 1600) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    x = signal.resample_poly(x, 4, 5)[:n] if len(x) else x
    x = np.pad(x, (0, n - len(x)))
    return to_stereo(norm(reverb(x, 1.5, 0.3), 0.45), 0.4)


def sfx_glitch(dur=0.5):
    n = int(dur * SR)
    x = np.zeros(n)
    i = 0
    while i < n:
        m = int(RNG.uniform(0.01, 0.05) * SR)
        if RNG.random() < 0.6:
            x[i:i + m] = signal.square(2 * np.pi * RNG.uniform(80, 1200) * np.arange(min(m, n - i)) / SR) * 0.4
        i += m
    return to_stereo(lowpass(x, 5000))


def sfx_screech(dur=0.8):
    """เสียงแหลมกรีดของสัตว์ประหลาด (~1.2 kHz สั่น) แบบที่ได้ยินในฉากต่อสู้ของต้นฉบับ"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 1150 + 60 * np.sin(2 * np.pi * 7 * t) + 80 * RNG.standard_normal() * t
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3.01 * ph)
    x += bandpass(noise(n), 900, 3000) * 0.6
    x *= env_ad(n, 0.02, dur * 0.5)
    return to_stereo(norm(reverb(x, 1.2, 0.25), 0.6), 0.6)


SFX = {"screech": sfx_screech, "hit": sfx_hit, "boom": sfx_boom, "whoosh": sfx_whoosh, "riser": sfx_riser,
       "heartbeat": sfx_heartbeat, "creak": sfx_creak, "stinger": sfx_stinger,
       "shimmer": sfx_shimmer, "tick": sfx_tick, "wind_up": sfx_wind_up,
       "breath": sfx_breath, "glitch": sfx_glitch}


# ---------- ประกอบทั้งเรื่อง ----------
def db(g):
    return 10 ** (g / 20)


def build_track(total, beds, events, out_path, xfade=0.4, master_peak_db=-1.0):
    """beds: [{type, from, to, gain}] ; events: [{type, at, gain, dur?}] (เวลาจริงทั้งเรื่อง)"""
    n = int(total * SR) + SR
    mix = np.zeros((n, 2))
    for b in beds:
        a, z = max(0.0, b["from"]), min(total, b["to"])
        if z <= a:
            continue
        x = BEDS[b["type"]](z - a + xfade) * db(b.get("gain", 0))
        x[: int(xfade * SR)] *= np.linspace(0, 1, int(xfade * SR))[:, None]
        x[-int(xfade * SR):] *= np.linspace(1, 0, int(xfade * SR))[:, None]
        s = int(a * SR)
        m = min(len(x), n - s)
        mix[s:s + m] += x[:m]
    mutes = [e for e in events if e["type"] == "mute"]
    for e in events:
        if e["type"] == "mute":
            continue
        f = SFX[e["type"]]
        x = (f(e["dur"]) if "dur" in e else f()) * db(e.get("gain", 0))
        s = int(max(0, e["at"]) * SR)
        m = min(len(x), n - s)
        if m > 0:
            mix[s:s + m] += x[:m]
    # mute: ตัดเสียงทั้งหมดเป็นช่วง ๆ (ความเงียบวูบก่อนแฟลช/ฉากตกใจ) {"type":"mute","at":t,"dur":d}
    for e in mutes:
        g = np.ones(n)
        a0, a1 = int(max(0, e["at"]) * SR), int((max(0, e["at"]) + e.get("dur", 0.5)) * SR)
        r = int(0.03 * SR)
        lo = db(e.get("floor_db", -30))  # เหลือเสียงจาง ๆ ไม่ให้เงียบสนิทแบบดิจิทัล
        g[a0:a1] = lo
        g[max(0, a0 - r):a0] = np.linspace(1, lo, a0 - max(0, a0 - r))
        g[a1:a1 + r] = np.linspace(lo, 1, len(g[a1:a1 + r]))
        mix *= g[:, None]
    mix = mix[: int(total * SR)]
    # limiter แบบง่าย: soft clip แล้วปรับ peak
    mix = np.tanh(mix * 1.2) / np.tanh(1.2)
    mix = mix / (np.max(np.abs(mix)) or 1) * db(master_peak_db)
    fade_out = int(0.3 * SR)
    mix[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
    wavfile.write(out_path, SR, (mix * 32767).astype(np.int16))
    return out_path


if __name__ == "__main__":
    import sys
    # ฟังตัวอย่างเสียงแต่ละแบบ: python sfx.py demo.wav
    out = sys.argv[1] if len(sys.argv) > 1 else "sfx_demo.wav"
    ev, t = [], 0.5
    for k in SFX:
        ev.append({"type": k, "at": t})
        t += 3.0
    build_track(t + 2, [{"type": "drone", "from": 0, "to": t + 2, "gain": -12}], ev, out)
    print("wrote", out, "order:", ", ".join(SFX))
