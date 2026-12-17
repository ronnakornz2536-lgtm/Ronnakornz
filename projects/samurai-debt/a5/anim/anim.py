"""แอนิเมชันทดสอบสไตล์ A5 ด้วยโค้ด (C01, C05) — ใช้ตัวละครจาก turnaround.py
ใช้: python3 anim.py C01|C05  -> build/<clip>/f0000.svg ...
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from turnaround import (K, IVORY, CRES, SW, p, line, tabi, sword, abacus, STRIPES,
                        IND, IND_D, PALE, GRAY, GRAY_D, OBI, GREEN, GREEN_D, BROWN)

W, H, FPS = 1080, 1920, 30
HR = 118

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def seg(t, a, b): return ease((t - a) / (b - a))
def lerp(a, b, k): return a + (b - a) * k

# ---------------- หัว (หลายอารมณ์) ----------------
def head(cx, cy, view="front", face="calm", hair="samurai", look=0.0, sweat=0.0, blink=False):
    s = ""
    kw = 34 if hair == "samurai" else 56
    s += p(f"M{cx-kw/2},{cy-HR+12} Q{cx-kw/2-4},{cy-HR-30} {cx},{cy-HR-34} Q{cx+kw/2+4},{cy-HR-30} {cx+kw/2},{cy-HR+12} Z", K, 6)
    s += f'<circle cx="{cx}" cy="{cy}" r="{HR}" fill="{IVORY}"/>'
    sd = 1 if view != "side" else -1
    s += (f'<path d="M{cx+sd*HR*0.62},{cy-HR*0.78} A{HR},{HR} 0 0,{1 if sd>0 else 0} {cx+sd*HR*0.62},{cy+HR*0.78} '
          f'A{HR*1.18},{HR*1.05} 0 0,{0 if sd>0 else 1} {cx+sd*HR*0.62},{cy-HR*0.78} Z" fill="{CRES}"/>')
    if view == "side":
        tt = 0.62 if hair == "merchant" else 0.75
        s += (f'<path d="M{cx-HR*0.25},{cy-HR*0.97} A{HR},{HR} 0 0,0 {cx-HR*0.55},{cy+HR*0.83} '
              f'Q{cx-HR*tt},{cy} {cx-HR*0.25},{cy-HR*0.97} Z" fill="{K}"/>')
    else:
        for g in (-1, 1):
            if hair == "merchant":
                s += (f'<path d="M{cx+g*HR*0.99},{cy-HR*0.1} Q{cx+g*HR*0.72},{cy+HR*0.15} {cx+g*HR*0.78},{cy+HR*0.62} '
                      f'A{HR},{HR} 0 0,{0 if g>0 else 1} {cx+g*HR*0.99},{cy-HR*0.1} Z" fill="{K}"/>')
            else:
                s += (f'<path d="M{cx+g*HR*0.99},{cy+HR*0.02} Q{cx+g*HR*0.86},{cy+HR*0.2} {cx+g*HR*0.9},{cy+HR*0.45} '
                      f'A{HR},{HR} 0 0,{0 if g>0 else 1} {cx+g*HR*0.99},{cy+HR*0.02} Z" fill="{K}"/>')
    s += f'<circle cx="{cx}" cy="{cy}" r="{HR}" fill="none" stroke="{K}" stroke-width="11"/>'
    s += line(cx - kw/2 + 4, cy - HR + 2, cx + kw/2 - 4, cy - HR + 2, 6, "#EDE6D6")
    ey = cy - 8 + look * 16
    wb = face in ("worried", "sad")
    if view == "front":
        xs = (cx - 40, cx + 40)
        for i, ex in enumerate(xs):
            if blink:
                s += line(ex - 10, ey, ex + 10, ey, 6)
            else:
                s += f'<circle cx="{ex}" cy="{ey}" r="9" fill="{K}"/>'
        if wb:
            s += line(cx-58, ey-26, cx-24, ey-40) + line(cx+24, ey-40, cx+58, ey-26)
        elif face == "sly" or face == "happy":
            s += line(cx-58, ey-36, cx-24, ey-30) + line(cx+24, ey-34, cx+58, ey-38)
        else:
            s += line(cx-56, ey-34, cx-24, ey-34) + line(cx+24, ey-34, cx+56, ey-34)
        my = cy + 46
        if face == "worried":
            s += f'<path d="M{cx-18},{my+4} q6,-8 12,0 t12,0 t12,0" fill="none" stroke="{K}" stroke-width="6" stroke-linecap="round"/>'
        elif face == "sly":
            s += f'<path d="M{cx-22},{my-4} Q{cx+2},{my+8} {cx+26},{my-10}" fill="none" stroke="{K}" stroke-width="6" stroke-linecap="round"/>'
        elif face == "happy":
            s += f'<path d="M{cx-24},{my-8} Q{cx},{my+18} {cx+24},{my-8} Z" fill="{K}"/>'
        else:
            s += line(cx - 14, my, cx + 14, my)
    elif view == "side":
        ex = cx + 72
        s += line(ex - 6, ey, ex + 6, ey, 6) if blink else f'<circle cx="{ex}" cy="{ey}" r="9" fill="{K}"/>'
        s += line(ex - 16, ey - 26, ex + 16, ey - 38) if wb else line(ex - 16, ey - 34, ex + 18, ey - 34)
        my = cy + 46
        if face == "sad":
            s += f'<path d="M{cx+78},{my+6} Q{cx+92},{my-6} {cx+104},{my+6}" fill="none" stroke="{K}" stroke-width="6" stroke-linecap="round"/>'
        else:
            s += line(cx + 78, my, cx + 100, my)
    if sweat > 0:
        sx, sy, r = (cx + HR * 0.92, cy - HR * 0.35, 18 * sweat) if view == "front" else (cx - HR*0.1, cy - HR*1.05, 18 * sweat)
        s += f'<path d="M{sx},{sy-r*1.6} Q{sx+r},{sy} {sx},{sy+r} Q{sx-r},{sy} {sx},{sy-r*1.6}Z" fill="#7CC6F2" stroke="{K}" stroke-width="5"/>'
    return s

def mitten(x, y, flip=1, ang=0):
    d = "M-13,-8 Q-16,22 0,25 Q15,23 13,-2 Q23,-6 21,-14 Q16,-19 11,-13 Q4,-17 -13,-8 Z"
    return f'<path transform="translate({x},{y}) rotate({ang}) scale({flip},1)" d="{d}" fill="{IVORY}" stroke="{K}" stroke-width="6" stroke-linejoin="round"/>'

def arm(sx, sy, hx, hy, color, flip=1, bend=1, w=46):
    """แขนเสื้อกว้าง (มีขอบดำ) จากไหล่ไปข้อมือ + ข้อมือเส้นดำ + มือมิตเทน"""
    dx, dy = hx - sx, hy - sy
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    wx, wy = hx - ux * 34, hy - uy * 34          # ปลายแขนเสื้อ
    mx, my = (sx + wx) / 2 - uy * 12 * bend, (sy + wy) / 2 + ux * 12 * bend
    d = f"M{sx},{sy} Q{mx},{my} {wx},{wy}"
    s = f'<path d="{d}" fill="none" stroke="{K}" stroke-width="{w+16}" stroke-linecap="round"/>'
    s += f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
    s += line(wx, wy, hx - ux * 10, hy - uy * 10, 8)
    s += mitten(hx, hy, flip, math.degrees(math.atan2(dy, dx)) - 90)
    return s

def bale(x, y, s=1.0):
    rx, ry = 92 * s, 58 * s
    o = f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#E2BE6A" stroke="{K}" stroke-width="8"/>'
    for f in (-0.5, 0.5):
        o += f'<path d="M{x+f*rx},{y-ry*0.9} Q{x+f*rx*1.12},{y} {x+f*rx},{y+ry*0.9}" fill="none" stroke="#8E6B26" stroke-width="9" stroke-linecap="round"/>'
    for i in range(-3, 4):
        o += line(x - rx * 0.85, y + i * ry * 0.22, x - rx * 0.6, y + i * ry * 0.22, 3, "#B7913F")
    return o

def place(svg, x, y, s):   # วางตัวละคร (พิกัดต้นฉบับ: กลาง x=0, พื้น y=978)
    return f'<g transform="translate({x},{y-978*s}) scale({s})">{svg}</g>'

# ---------------- ซามูไร หน้าตรง ----------------
def samurai_front(hands, sink=0.0, head_dy=0.0, face="calm", look=0.0, sweat=0.0, blink=False, front_extra=""):
    cx = 0
    s = sword(cx - 105, 610 + sink, cx - 260, 700 + sink, 0.0)
    s += p(f"M{cx-115},610 L{cx+115},610 L{cx+160},950 L{cx+14},950 L{cx},700 L{cx-14},950 L{cx-160},950 Z", GRAY)
    for a, b in ((-70, -100), (-35, -52), (35, 52), (70, 100)):
        s += line(cx + a, 625, cx + b, 945, 5, GRAY_D)
    s += tabi(cx - 82, 978) + tabi(cx + 82, 978)
    g = f'<g transform="translate(0,{sink})">'
    g += p(f"M{cx-62},356 Q{cx-125},366 {cx-135},402 L{cx-122},602 L{cx+122},602 L{cx+135},402 Q{cx+125},366 {cx+62},356 Z", IND)
    g += p(f"M{cx-58},356 L{cx+18},595", "none", 6)
    g += p(f"M{cx-56},356 L{cx},468 L{cx+56},356 L{cx+36},356 L{cx},436 L{cx-36},356 Z", PALE, 6)
    g += f'<circle cx="{cx-78}" cy="420" r="13" fill="{PALE}" stroke="{K}" stroke-width="4"/><circle cx="{cx+78}" cy="420" r="13" fill="{PALE}" stroke="{K}" stroke-width="4"/>'
    g += p(f"M{cx-124},586 H{cx+124} V624 H{cx-124} Z", OBI)
    g += sword(cx + 168, 548, cx + 40, 610, 1.0) + sword(cx + 140, 582, cx + 40, 622, 1.0)
    g += '</g>'
    s += g
    s += front_extra
    (lx, ly), (rx, ry) = hands
    s += arm(cx - 122, 410 + sink, lx, ly, IND, 1, -1) + arm(cx + 122, 410 + sink, rx, ry, IND, -1, 1)
    s += head(cx, 250 + sink + head_dy, "front", face, look=look, sweat=sweat, blink=blink)
    return s

# ---------------- ซามูไร มุมข้าง (หันขวา) ----------------
def samurai_side(hand, sink=0.0, head_dy=0.0, face="calm", look=0.0, blink=False, held=""):
    cx = 0
    s = p(f"M{cx-72},610 L{cx+72},610 L{cx+112},950 L{cx-98},950 Z", GRAY)
    s += p(f"M{cx-84},600 L{cx-56},600 L{cx-60},660 L{cx-88},660 Z", GRAY_D, 5)
    s += line(cx + 30, 625, cx + 60, 945, 5, GRAY_D) + line(cx - 20, 625, cx - 30, 945, 5, GRAY_D)
    s += tabi(cx + 6, 978, 1)
    g = f'<g transform="translate(0,{sink})">'
    g += p(f"M{cx-42},356 Q{cx-74},372 {cx-78},420 L{cx-72},602 L{cx+76},602 L{cx+72},420 Q{cx+64},366 {cx+44},356 Z", IND)
    g += p(f"M{cx+22},356 L{cx+60},430 L{cx+70},420 L{cx+44},356 Z", PALE, 5)
    g += p(f"M{cx-74},586 H{cx+78} V624 H{cx-74} Z", OBI)
    g += sword(cx + 150, 548, cx - 230, 700, 0.27) + sword(cx + 112, 584, cx - 140, 676, 0.3)
    g += '</g>'
    s += g + held
    s += arm(cx + 4, 410 + sink, hand[0], hand[1], IND, 1, 1)
    s += head(cx + 8, 250 + sink + head_dy, "side", face, look=look, blink=blink)
    return s

# ---------------- พ่อค้า หน้าตรง ----------------
def merchant_front(hands, face="sly", blink=False, look=0.0):
    cx = 0
    s = p(f"M{cx-66},356 Q{cx-152},378 {cx-162},452 Q{cx-176},600 {cx-142},700 L{cx-124},950 L{cx+124},950 L{cx+142},700 Q{cx+176},600 {cx+162},452 Q{cx+152},378 {cx+66},356 Z", "url(#stripe)")
    s += p(f"M{cx-30},560 H{cx+30} V598 H{cx-30} Z", BROWN, 5)
    s += p(f"M{cx-56},356 L{cx},470 L{cx+56},356 L{cx+36},356 L{cx},440 L{cx-36},356 Z", PALE, 6)
    for g in (-1, 1):
        s += p(f"M{cx+g*66},356 Q{cx+g*152},378 {cx+g*164},452 Q{cx+g*178},560 {cx+g*156},648 L{cx+g*34},648 L{cx+g*30},420 Z", GREEN)
    s += line(cx - 30, 470, cx + 30, 470, 7, "#F2EEE2")
    (lx, ly), (rx, ry) = hands
    s += arm(cx - 140, 420, lx, ly, GREEN, 1, -1, 54) + arm(cx + 140, 420, rx, ry, GREEN, -1, 1, 54)
    s += head(cx, 250, "front", face, hair="merchant", look=look, blink=blink)
    return s

# ---------------- ฉาก ----------------
def sky(id_, top, bot):
    return (f'<defs><linearGradient id="{id_}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bot}"/></linearGradient>{STRIPES}</defs><rect width="{W}" height="{H}" fill="url(#{id_})"/>')

def castle(x, base, s=1.0):
    o = f'<g transform="translate({x},{base}) scale({s})">'
    o += p("M-150,0 L-120,-120 L120,-120 L150,0 Z", "#9A9488", 6)
    for i in range(1, 4):
        o += line(-140 + i * 6, -i * 30, 140 - i * 6, -i * 30, 3, "#7C766B")
    for i, (w, h) in enumerate(((210, 90), (160, 80), (110, 70))):
        y0 = -120 - i * 120
        o += p(f"M{-w/2},{y0} V{y0-h} H{w/2} V{y0} Z", "#F7F4EC", 6)
        o += p(f"M{-w/2-40},{y0-h+6} Q{-w/2},{y0-h-34} 0,{y0-h-42} Q{w/2},{y0-h-34} {w/2+40},{y0-h+6} Z", "#4A5262", 6)
        for wx in range(int(-w/2) + 22, int(w/2) - 10, 36):
            o += f'<rect x="{wx}" y="{y0-h/2-10}" width="14" height="22" fill="#3A3A3A"/>'
    o += '</g>'
    return o

def house(x, y, w, h, roof="#3E4658", wall="#8B5A33", lanterns=True):
    o = p(f"M{x},{y} h{w} v{h} h{-w} Z", wall, 7)
    for i in range(1, 5):
        o += line(x + w * i / 5, y + 10, x + w * i / 5, y + h - 4, 4, "#6E4526")
    o += p(f"M{x-30},{y+10} L{x+w/2},{y-90} L{x+w+30},{y+10} Z", roof, 7)
    for i in range(6):
        o += line(x - 20 + i * (w + 40) / 6, y + 4, x + w / 2, y - 80, 3, "#2E3546")
    o += p(f"M{x+20},{y+40} h{w-40} v90 q-{(w-40)/2},22 -{w-40},0 Z", "#2C4778", 6)
    if lanterns:
        for lx in (x + 30, x + w - 30):
            o += line(lx, y + 10, lx, y + 40, 4)
            o += f'<ellipse cx="{lx}" cy="{y+80}" rx="26" ry="38" fill="#E0413A" stroke="{K}" stroke-width="6"/>'
            o += f'<rect x="{lx-16}" y="{y+38}" width="32" height="8" fill="{K}"/><rect x="{lx-16}" y="{y+116}" width="32" height="8" fill="{K}"/>'
    return o

def scene_c01_bg():
    o = sky("sk1", "#86C5E8", "#F5E6BF")
    for cx_, cy_, r in ((180, 260, 50), (250, 240, 60), (320, 265, 45), (760, 330, 40), (820, 310, 52), (880, 335, 40)):
        o += f'<circle cx="{cx_}" cy="{cy_}" r="{r}" fill="#FFFFFF" opacity="0.9"/>'
    o += castle(820, 1060, 0.85)
    o += p("M-20,1050 Q300,1010 540,1040 Q800,1010 1100,1050 L1100,1200 L-20,1200 Z", "#7FA96B", 6)
    o += house(-80, 820, 300, 520) + house(880, 820, 300, 520)
    # โทริอิ
    o += p("M250,700 h44 v720 h-44 Z", "#D8412F", 7) + p("M786,700 h44 v720 h-44 Z", "#D8412F", 7)
    o += p("M200,770 h680 v34 h-680 Z", "#D8412F", 7)
    o += p("M160,640 Q540,600 920,640 L930,690 Q540,660 150,690 Z", K, 4)
    o += p("M190,690 Q540,668 890,690 L885,712 Q540,692 195,712 Z", "#D8412F", 6)
    o += f'<rect x="510" y="712" width="60" height="58" fill="#D8412F" stroke="{K}" stroke-width="6"/>'
    # ถนน
    o += p(f"M-20,1330 L1100,1330 L1100,{H+20} L-20,{H+20} Z", "#D9BE8C", 0)
    o += line(-20, 1330, 1100, 1330, 7)
    for i in range(-4, 6):
        o += line(540 + i * 40, 1340, 540 + i * 260, H, 3, "#C7A974")
    return o

def scene_c05_bg():
    o = sky("sk5", "#9FD0EC", "#F7EBCB")
    # โกดังขาว (คุระ) ริมคลอง
    for i, x in enumerate((-60, 240, 540, 840)):
        o += p(f"M{x},640 h260 v300 h-260 Z", "#F4F1E8", 7)
        o += p(f"M{x-24},650 L{x+130},560 L{x+284},650 Z", "#38404F", 7)
        o += p(f"M{x},860 h260 v80 h-260 Z", "#3A3F4C", 6)
        o += f'<rect x="{x+105}" y="700" width="50" height="60" fill="#2E2E2E" stroke="{K}" stroke-width="5"/>'
    o += p("M-20,940 H1100 V1060 H-20 Z", "#4F94BD", 6)
    for y in (975, 1015):
        for x in range(0, 1080, 160):
            o += f'<path d="M{x},{y} q20,-12 40,0 t40,0" fill="none" stroke="#9CCDE8" stroke-width="5" stroke-linecap="round"/>'
    o += p("M150,1000 Q200,1045 420,1045 Q470,1030 490,995 Z", "#7A4A22", 6)
    o += bale(260, 985, 0.45) + bale(340, 985, 0.45) + bale(300, 960, 0.45)
    # ร้าน: พื้นไม้ เสา ผ้าโนเร็น
    o += p(f"M-20,1060 H1100 V{H+20} H-20 Z", "#B88A55", 0)
    o += line(-20, 1060, 1100, 1060, 7)
    for y in range(1120, H, 90):
        o += line(-20, y, 1100, y, 4, "#9C7244")
    o += p(f"M470,380 h36 v1000 h-36 Z", "#6B4426", 7)
    o += p("M470,360 H1100 V420 H470 Z", "#5A3820", 7)
    for i in range(4):
        x = 520 + i * 142
        o += p(f"M{x},420 h132 v190 q-66,16 -132,0 Z", "#2C4778", 6)
    o += f'<circle cx="790" cy="505" r="44" fill="none" stroke="#F2EEE2" stroke-width="10"/>'
    for (x, y) in ((1020, 760), (1000, 880), (900, 790)):
        o += bale(x, y, 0.8)
    return o

def counter_c05():
    o = p("M500,1240 H1100 V1780 H500 Z", "#8B5A2B", 8)
    o += p("M480,1210 H1100 V1250 H480 Z", "#A86F38", 8)
    for x in (600, 760, 920):
        o += line(x, 1262, x, 1770, 4, "#6E4320")
    return o

# ---------------- C01 ----------------
def frame_c01(t):
    S = 1.25
    o = scene_c01_bg()
    hold = -470
    k_unroll = seg(t, 0.35, 1.5)
    k_look = seg(t, 1.5, 2.0)
    k_worry = seg(t, 2.0, 2.4)
    k_sink = seg(t, 2.5, 3.1)
    sink = 26 * k_sink + 4 * math.sin(t * 3)
    hands = ((-62, 498 + sink), (62, 498 + sink))
    # กระดาษบิล (พิกัดตัวละคร): ห้อยจากมือลงพื้น
    bottom = lerp(520, 960, clamp(k_unroll * 1.6))
    paper = p(f"M-78,{500+sink} H78 L78,{bottom} H-78 Z", "#FBF6E6", 6)
    for yy in range(int(540 + sink), int(bottom) - 10, 34):
        paper += line(-54, yy, 40 - (yy * 7) % 30, yy, 4, "#B9B2A0")
    paper += p(f"M-98,{486+sink} H98 V{514+sink} H-98 Z", "#C79A55", 5)
    face = "worried" if k_worry > 0.5 else "calm"
    body = samurai_front(hands, sink, 10 * k_look, face, look=k_look, sweat=k_worry, front_extra=paper)
    o += place(body, 540, 1700, S)
    # ส่วนที่คลี่ไปบนถนนเข้าหากล้อง
    k_floor = clamp((k_unroll - 0.62) / 0.38)
    if k_floor > 0:
        y0 = 1700
        y1 = lerp(1700, 1880, ease(k_floor))
        w0, w1 = 78 * S, lerp(78 * S, 140, ease(k_floor))
        o += p(f"M{540-w0},{y0} L{540+w0},{y0} L{540+w1},{y1} L{540-w1},{y1} Z", "#FBF6E6", 6)
        for i in range(1, 6):
            yy = lerp(y0, y1, i / 6)
            ww = lerp(w0, w1, i / 6)
            o += line(540 - ww * 0.7, yy, 540 + ww * 0.3, yy, 4, "#B9B2A0")
        o += f'<ellipse cx="540" cy="{y1}" rx="{w1+8}" ry="{22+18*ease(k_floor)}" fill="#EFE6CE" stroke="{K}" stroke-width="7"/>'
    if 0.35 < t < 1.6:   # เส้นเคลื่อนไหว
        o += f'<g opacity="{0.8*(1-k_unroll)}">' + line(380, 1250, 380, 1420, 6) + line(700, 1250, 700, 1420, 6) + '</g>'
    return o

# ---------------- C05 ----------------
def frame_c05(t):
    o = scene_c05_bg()
    # พ่อค้า (หลังเคาน์เตอร์)
    k_flick = seg(t, 1.2, 2.4)
    k_slide = seg(t, 2.4, 3.2)
    mhand_r = (lerp(150, 70, seg(t, 1.0, 1.3)) + 18 * math.sin(t * 22) * (0 < k_flick < 1), lerp(640, 540, seg(t, 1.0, 1.3)))
    mhand_l = (lerp(-120, -260, k_slide), lerp(560, 545, k_slide)) if t < 3.3 else (lerp(-260, -120, seg(t, 3.3, 3.8)), lerp(545, 560, seg(t, 3.3, 3.8)))
    blink = 3.6 < t < 3.72
    mface = "happy" if 2.2 < t < 3.4 else "sly"
    o += place(merchant_front((mhand_l, mhand_r), mface, blink), 790, 1660, 1.05)
    o += counter_c05()
    # ลูกคิด
    ax, ay = 800, 1172
    o += f'<rect x="{ax}" y="{ay}" width="210" height="46" rx="6" fill="#7A4E26" stroke="{K}" stroke-width="6"/>'
    for i in range(9):
        up = (int(t * 14) + i) % 3 == 0 and 0 < k_flick < 1
        o += f'<circle cx="{ax+20+i*22}" cy="{ay+(16 if up else 30)}" r="8" fill="#3A2412"/>'
    # ข้าว: จากอ้อมแขนซามูไรขึ้นเคาน์เตอร์ แล้วพ่อค้าดึงเข้า
    k_push = seg(t, 0.2, 1.1)
    bx = lerp(470, 640, k_push) + lerp(0, 120, k_slide)
    by = lerp(1240, 1160, k_push)
    o += bale(bx, by, 0.95)
    # เหรียญ 3 เหรียญ ไถลมาหาซามูไร แล้วถูกหยิบขึ้นฝ่ามือ
    k_pick = seg(t, 3.3, 3.9)
    k_raise = seg(t, 3.9, 4.4)
    hx = lerp(lerp(560, 530, seg(t, 1.1, 1.4)), 560, seg(t, 3.0, 3.3))
    hx = lerp(hx, 470, k_raise)
    hy = lerp(lerp(1150, 1300, seg(t, 1.1, 1.4)), 1205, seg(t, 3.0, 3.3))
    hy = lerp(hy, 1010, k_raise)
    if k_push < 1:
        hx, hy = bx - 70, by + 10
    coins = ""
    for i in range(3):
        cx0, cy0 = lerp(880 + i * 24, 600 + i * 22, k_slide), 1212
        if k_pick > 0:
            cx0, cy0 = lerp(cx0, hx - 8 + i * 9, k_pick), lerp(cy0, hy - 22, k_pick)
        coins += f'<ellipse cx="{cx0}" cy="{cy0}" rx="20" ry="12" fill="#C98B3E" stroke="{K}" stroke-width="5"/><rect x="{cx0-5}" y="{cy0-4}" width="10" height="8" fill="#6B4320"/>'
    o += coins if k_pick < 0.5 else ""
    # ซามูไร มุมข้าง
    S = 1.2
    k_sigh = seg(t, 4.4, 5.0)
    sink = 22 * k_sigh
    lx, ly = (hx - 300) / S, (hy - (1700 - 978 * S)) / S   # มือในพิกัดตัวละคร
    face = "sad" if t > 4.3 else "calm"
    o += place(samurai_side((lx, ly), sink, 8 * k_raise + 10 * k_sigh, face, look=0.6 * k_raise, blink=False), 300, 1700, S)
    if k_pick >= 0.5:
        o += coins
    if 4.45 < t < 5.0:   # ถอนหายใจ
        a = seg(t, 4.45, 5.0)
        o += f'<ellipse cx="{455+60*a}" cy="{1010-20*a}" rx="{18+14*a}" ry="{12+8*a}" fill="#FFFFFF" opacity="{0.9*(1-a)}" stroke="{K}" stroke-width="3"/>'
    return o

CLIPS = {"C01": (frame_c01, 4.0), "C05": (frame_c05, 5.2)}

if __name__ == "__main__":
    name = sys.argv[1]
    fn, dur = CLIPS[name]
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", name)
    os.makedirs(out, exist_ok=True)
    only = [float(x) for x in sys.argv[2:]]
    times = only or [i / FPS for i in range(int(dur * FPS))]
    for i, t in enumerate(times):
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{fn(t)}</svg>'
        open(os.path.join(out, f"f{i:04d}.svg"), "w").write(svg)
    print(name, len(times), "frames")
