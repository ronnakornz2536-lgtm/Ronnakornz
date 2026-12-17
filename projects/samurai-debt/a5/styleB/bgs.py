"""ฉากหลังวาดด้วยโค้ด (SVG -> PNG ครั้งเดียว) สำหรับแบบ B ทั้ง 14 บรรทัด
ใช้: python3 bgs.py   -> build/bg/*.png
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
A5 = os.path.dirname(HERE)
sys.path.insert(0, f"{A5}/anim"); sys.path.insert(0, A5)
import anim as A
from anim import p, line, K
W, H = 1080, 1920
GROUND = 1300


def svg(body, w=W, h=H):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'


def road(y=GROUND, col="#D9BE8C", stripe="#C7A974"):
    o = p(f"M-20,{y} L1100,{y} L1100,{H+20} L-20,{H+20} Z", col, 0) + line(-20, y, 1100, y, 7)
    for i in range(-5, 7):
        o += line(540 + i * 34, y + 10, 540 + i * 250, H, 3, stripe)
    return o


def clouds(lst, op=0.9):
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" opacity="{op}"/>' for x, y, r in lst)


def sakura(x, y, s=1.0):
    o = p(f"M{x-14*s},{y+260*s} L{x-8*s},{y} L{x+8*s},{y} L{x+16*s},{y+260*s} Z", "#6B4426", 6)
    o += p(f"M{x},{y+60*s} L{x-90*s},{y-30*s}", "none", 12) + p(f"M{x},{y+40*s} L{x+80*s},{y-40*s}", "none", 12)
    for dx, dy, r in ((-90, -40, 80), (0, -90, 95), (90, -40, 80), (-40, 10, 70), (50, 10, 70)):
        o += f'<circle cx="{x+dx*s}" cy="{y+dy*s}" r="{r*s}" fill="#F6B9C8" stroke="{K}" stroke-width="6"/>'
    for dx, dy in ((-60, -60), (30, -110), (80, -20), (-10, -20), (-100, -10), (40, 30)):
        o += f'<circle cx="{x+dx*s}" cy="{y+dy*s}" r="{9*s}" fill="#FFFFFF" opacity="0.8"/>'
    return o


def fuji(cx, base, s=1.0):
    o = p(f"M{cx-420*s},{base} L{cx-90*s},{base-330*s} Q{cx},{base-350*s} {cx+90*s},{base-330*s} L{cx+420*s},{base} Z", "#6F8FB8", 6)
    o += p(f"M{cx-90*s},{base-330*s} Q{cx},{base-350*s} {cx+90*s},{base-330*s} L{cx+150*s},{base-250*s} L{cx+95*s},{base-270*s} "
           f"L{cx+40*s},{base-240*s} L{cx-10*s},{base-275*s} L{cx-60*s},{base-245*s} L{cx-150*s},{base-250*s} Z", "#FFFFFF", 5)
    return o


def shoji(x, y, w, h, torn=False):
    o = p(f"M{x},{y} h{w} v{h} h{-w} Z", "#F3EAD2", 7)
    for i in range(1, 4):
        o += line(x + w * i / 4, y, x + w * i / 4, y + h, 4, "#7A5532")
    for j in range(1, 6):
        o += line(x, y + h * j / 6, x + w, y + h * j / 6, 4, "#7A5532")
    if torn:
        o += p(f"M{x+w*0.3},{y+h*0.2} l30,-10 l12,26 l-20,30 l-30,-8 Z", "#3A2A1A", 4)
        o += p(f"M{x+w*0.65},{y+h*0.62} l26,6 l-4,30 l-30,4 Z", "#3A2A1A", 4)
    return o


def tatami(y, col="#C9C08A", dark="#A39B65"):
    o = p(f"M-20,{y} H1100 V{H+20} H-20 Z", col, 0) + line(-20, y, 1100, y, 7)
    for x in (180, 540, 900):
        o += line(x, y, x + (x - 540) * 1.6, H, 6, dark)
    for yy in (y + 180, y + 420):
        o += line(-20, yy, 1100, yy, 6, dark)
    return o


def coin_svg(x, y, r):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#E8B23A" stroke="{K}" stroke-width="6"/>'
            f'<rect x="{x-r*0.28}" y="{y-r*0.28}" width="{r*0.56}" height="{r*0.56}" fill="#7A5420" stroke="{K}" stroke-width="4"/>')


# ---------------- ฉากต่อบรรทัด ----------------
def bg01():
    return A.scene_c01_bg()


def bg02():
    o = A.sky("sk2", "#8FCBEA", "#FBE9C9")
    o += '<circle cx="860" cy="300" r="90" fill="#FFE59A" stroke="#1b1b1b" stroke-width="6"/>'
    o += clouds(((150, 330, 50), (220, 310, 62), (290, 335, 46)))
    o += fuji(540, 980, 1.25)
    o += p("M-20,980 Q300,940 540,970 Q800,940 1100,980 L1100,1100 L-20,1100 Z", "#86B06F", 6)
    for i, x in enumerate((-60, 170, 640, 870)):
        o += A.house(x, 930 + (i % 2) * 20, 250, 360, lanterns=(i in (1, 2)))
    o += road(GROUND)
    o += sakura(110, 880, 1.15) + sakura(980, 860, 1.25)
    return o


def bg03():
    o = A.sky("sk3", "#9DD0EE", "#F7EBCB")
    o += clouds(((180, 260, 46), (250, 240, 58), (820, 300, 44), (880, 285, 54)))
    o += A.castle(540, 900, 1.35)
    o += p("M-20,880 H1100 V1150 H-20 Z", "#A7A196", 7)
    for row, y in enumerate(range(900, 1150, 50)):
        for x in range(-40 + (row % 2) * 60, 1100, 120):
            o += f'<rect x="{x}" y="{y}" width="112" height="44" rx="8" fill="#B9B3A7" stroke="#1b1b1b" stroke-width="4"/>'
    o += p("M-20,1150 H1100 V1960 H-20 Z", "#EDE6D6", 0) + line(-20, 1150, 1100, 1150, 7)
    for y in range(1200, H, 70):
        for x in range(20 + (y % 140), 1080, 140):
            o += f'<circle cx="{x}" cy="{y}" r="5" fill="#CFC6B2"/>'
    return o


def bg04():
    o = p(f"M0,0 H{W} V{H} H0 Z", "#C49A62", 0)
    o += p("M0,0 H1080 V150 H0 Z", "#5A3820", 6)
    for i in range(5):                       # ผ้าโนเร็น
        x = 20 + i * 210
        o += p(f"M{x},150 h200 v260 q-100,20 -200,0 Z", "#2C4778", 6)
    o += '<circle cx="540" cy="280" r="60" fill="none" stroke="#F2EEE2" stroke-width="12"/>'
    o += line(540, 220, 540, 340, 10, "#F2EEE2")
    # ชั้นวางม้วนผ้า
    cols = ["#D7263D", "#3B4E8C", "#E7B343", "#2E8B8B", "#9B5DE5", "#F28C28", "#5C946E"]
    for r, y in enumerate((520, 700, 880)):
        o += p(f"M40,{y+120} H1040 V{y+140} H40 Z", "#6B4426", 5)
        for i in range(9):
            c = cols[(i + r * 3) % len(cols)]
            x = 70 + i * 110
            o += f'<rect x="{x}" y="{y}" width="92" height="118" rx="14" fill="{c}" stroke="#1b1b1b" stroke-width="5"/>'
            o += line(x + 10, y + 30, x + 82, y + 30, 3, "#FFFFFF")
    o += p("M-20,1070 H1100 V1960 H-20 Z", "#A8783F", 0) + line(-20, 1070, 1100, 1070, 7)
    for y in range(1140, H, 90):
        o += line(-20, y, 1100, y, 4, "#8C6232")
    return o


def bg05():
    return A.scene_c05_bg()


def counter05():
    return A.counter_c05()


def bg06():
    o = p(f"M0,0 H{W} V{H} H0 Z", "#D8C39A", 0)
    for x in range(0, 1100, 180):
        o += line(x, 0, x, 1080, 8, "#8B6A3E")
    o += p("M0,0 H1080 V90 H0 Z", "#5A3820", 6)
    # ตู้ลิ้นชัก + บัญชี
    o += p("M620,420 h420 v640 h-420 Z", "#7A4A22", 7)
    for r in range(4):
        for c in range(3):
            x, y = 640 + c * 134, 440 + r * 150
            o += f'<rect x="{x}" y="{y}" width="120" height="130" fill="#8F5A2A" stroke="#1b1b1b" stroke-width="5"/><circle cx="{x+60}" cy="{y+65}" r="9" fill="#E3B04B" stroke="#1b1b1b" stroke-width="3"/>'
    for i in range(5):
        o += f'<rect x="{90+i*58}" y="{520-i%2*12}" width="50" height="{220+i%2*12}" fill="#F3EAD2" stroke="#1b1b1b" stroke-width="5"/>'
    o += p("M60,740 H420 V770 H60 Z", "#6B4426", 5)
    o += '<rect x="230" y="200" width="180" height="250" fill="#F7F1E0" stroke="#1b1b1b" stroke-width="6"/>'
    o += coin_svg(320, 325, 56)
    o += p("M-20,1080 H1100 V1960 H-20 Z", "#B88A55", 0) + line(-20, 1080, 1100, 1080, 7)
    for y in range(1150, H, 90):
        o += line(-20, y, 1100, y, 4, "#9C7244")
    return o


def bg07(season):
    sky = {"spring": ("#BFE3F5", "#FCE3EC"), "summer": ("#7FC6F0", "#D9F2C8"),
           "autumn": ("#F6C68A", "#F7E2B8"), "winter": ("#C9D3DE", "#EEF2F6")}[season]
    o = A.sky("sk7" + season, *sky)
    tree = {"spring": "#F6B9C8", "summer": "#6DB25A", "autumn": "#E07A32", "winter": "#FFFFFF"}[season]
    for x, y, r in ((300, 520, 150), (460, 460, 170), (640, 520, 150), (800, 470, 160)):
        o += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{tree}" stroke="#1b1b1b" stroke-width="6"/>'
    if season == "winter":
        o += p("M-20,760 H1100 V900 H-20 Z", "#FFFFFF", 6)
    # ผนังห้อง + หน้าต่างกลม (เจาะรูด้วย evenodd)
    o += (f'<path d="M0,0 H{W} V{H} H0 Z M540,560 m-330,0 a330,330 0 1,0 660,0 a330,330 0 1,0 -660,0 Z" '
          f'fill="#D9C7A0" fill-rule="evenodd" stroke="#1b1b1b" stroke-width="8"/>')
    o += '<circle cx="540" cy="560" r="330" fill="none" stroke="#6B4426" stroke-width="26"/>'
    for dx in (-110, 0, 110):
        o += line(540 + dx, 240, 540 + dx, 880, 8, "#6B4426")
    o += line(220, 560, 860, 560, 8, "#6B4426")
    o += tatami(1150)
    return o


def bg08():
    o = p(f"M0,0 H{W} V{H} H0 Z", "#B9A57E", 0)
    o += shoji(40, 260, 300, 620, torn=True) + shoji(740, 260, 300, 620, torn=True)
    o += p("M440,300 l20,80 l-30,60 l26,90", "none", 5)        # รอยร้าว
    o += p("M0,0 H1080 V120 H0 Z", "#5A4630", 6)
    o += tatami(1080, "#B8AE78", "#968C58")
    return o


def table08():
    o = p("M120,1250 H960 V1300 H120 Z", "#7A4A22", 7)
    o += p("M160,1300 h40 v150 h-40 Z", "#5A3820", 6) + p("M880,1300 h40 v150 h-40 Z", "#5A3820", 6)
    return o


def bg09():
    o = A.sky("sk9", "#A9DBF2", "#FDF1D2")
    o += clouds(((200, 300, 50), (270, 280, 64), (800, 360, 48)))
    o += '<circle cx="880" cy="260" r="80" fill="#FFE59A" stroke="#1b1b1b" stroke-width="6"/>'
    for x in range(-10, 1100, 70):                         # รั้วไม้ไผ่
        o += f'<rect x="{x}" y="820" width="52" height="400" rx="20" fill="#B9C46A" stroke="#1b1b1b" stroke-width="5"/>'
        o += line(x + 4, 960, x + 48, 960, 4, "#7E8A3A") + line(x + 4, 1100, x + 48, 1100, 4, "#7E8A3A")
    o += line(-20, 900, 1100, 900, 10, "#6B4426") + line(-20, 1140, 1100, 1140, 10, "#6B4426")
    o += p("M-20,1220 H1100 V1960 H-20 Z", "#C9A56E", 0) + line(-20, 1220, 1100, 1220, 7)
    return o


def bg10():
    o = p(f"M0,0 H{W} V{H} H0 Z", "#4A3522", 0)
    for x in range(0, 1100, 150):
        o += line(x, 0, x, 1100, 10, "#3A2818")
    o += f'<circle cx="540" cy="600" r="480" fill="#FFD66B" opacity="0.28"/>'
    o += f'<circle cx="540" cy="600" r="300" fill="#FFE59A" opacity="0.3"/>'
    for i, (x, y) in enumerate(((60, 820), (240, 860), (760, 860), (900, 820), (130, 680), (850, 680))):
        o += p(f"M{x},{y} h150 v120 h-150 Z", "#7A2E1F", 6) + p(f"M{x},{y} h150 v28 h-150 Z", "#5A1F14", 5)
        o += f'<rect x="{x+60}" y="{y+40}" width="30" height="24" fill="#E3B04B" stroke="#1b1b1b" stroke-width="3"/>'
    o += p("M-20,1100 H1100 V1960 H-20 Z", "#6E4B2A", 0) + line(-20, 1100, 1100, 1100, 7)
    for y in range(1170, H, 90):
        o += line(-20, y, 1100, y, 4, "#5A3C20")
    return o


def bg11():
    o = A.sky("sk11", "#8EC9EC", "#F8EAC6")
    o += clouds(((150, 230, 44), (220, 215, 56), (860, 260, 48), (930, 245, 58)))
    o += A.castle(540, 700, 0.95)
    o += p("M-20,690 H1100 V820 H-20 Z", "#A7A196", 6)
    for x in (120, 960):                                   # ธงโนโบริ
        o += line(x, 560, x, 1000, 8, "#3A2A1A")
        o += p(f"M{x+4},580 h70 v300 h-70 Z", "#F7F1E0", 5) + f'<circle cx="{x+39}" cy="660" r="24" fill="#C8102E"/>'
    # ยกพื้นไม้ + ผ้าม่านแดงขาว
    o += p("M220,900 H860 V1040 H220 Z", "#8B5A2B", 7)
    for i in range(10):
        c = "#D23B2E" if i % 2 == 0 else "#F7F1E0"
        o += p(f"M{220+i*64},905 h64 v130 h-64 Z", c, 3)
    o += p("M200,880 H880 V905 H200 Z", "#A86F38", 6)
    o += p("M-20,1000 H1100 V1960 H-20 Z", "#E3D6B8", 0) + line(-20, 1000, 1100, 1000, 7)
    return o


def bg14():
    o = A.sky("sk14", "#5B4C8A", "#F59B4A")
    o += '<circle cx="540" cy="900" r="230" fill="#FFB347" stroke="#1b1b1b" stroke-width="6"/>'
    o += '<circle cx="540" cy="900" r="300" fill="#FFD27F" opacity="0.25"/>'
    o += clouds(((180, 420, 46), (250, 400, 58), (830, 480, 44), (890, 465, 54)), 0.55)
    o += A.house(-120, 900, 360, 420, roof="#2E2840", wall="#5A3B2E") + A.house(840, 900, 360, 420, roof="#2E2840", wall="#5A3B2E")
    o += road(GROUND, "#C98F5E", "#B07A4C")
    return o


def text_sprite(txt, size, fill, stroke="#1b1b1b", sw=10, w=900, h=None, weight=800):
    h = h or int(size * 1.6)
    return svg(f'<text x="{w/2}" y="{h*0.68}" text-anchor="middle" font-family="Prompt" font-weight="{weight}" font-size="{size}" '
               f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" paint-order="stroke" stroke-linejoin="round">{txt}</text>', w, h)


SPRITES = {
    "t_1789": text_sprite("ปี 1789", 120, "#C8102E", w=600),
    "t_clear": text_sprite("ล้างหนี้!", 110, "#C8102E", sw=0, w=520),
    "t_nextyear": text_sprite("ข้าวปีหน้า", 64, "#1b1b1b", sw=0, w=360),
    "t_contract": text_sprite("สัญญายืม", 46, "#1b1b1b", sw=0, w=260),
    "t_debt": text_sprite("หนี้", 70, "#FFFFFF", sw=12, w=240),
    "t_q": text_sprite("?", 160, "#C8102E", w=200),
    "t_ex": text_sprite("!!", 160, "#C8102E", w=240),
    "t_zz": text_sprite("z", 90, "#3B4E8C", sw=8, w=120),
    "t_fudasashi": text_sprite("ฟุดะซาชิ", 58, "#1b1b1b", sw=0, w=320),
    "t_money": text_sprite("เงิน", 64, "#1b1b1b", sw=0, w=200),
    "t_rent": text_sprite("ค่าเช่า", 50, "#1b1b1b", sw=0, w=240),
}


def umbrella(col):
    o = p("M20,160 Q20,20 160,20 Q300,20 300,160 Q270,140 240,160 Q210,140 180,160 Q150,140 120,160 Q90,140 60,160 Q40,140 20,160 Z", col, 7)
    for x in (60, 120, 180, 240):
        o += line(160, 24, x, 154, 4, "#1b1b1b")
    o += line(160, 160, 160, 330, 9, "#6B4426") + f'<circle cx="160" cy="20" r="10" fill="#1b1b1b"/>'
    return svg(o, 320, 340)


def lantern():
    o = line(70, 0, 70, 30, 5)
    o += f'<ellipse cx="70" cy="110" rx="58" ry="78" fill="#F4E9C9" stroke="#1b1b1b" stroke-width="7"/>'
    for y in (70, 95, 120, 145):
        o += line(20, y, 120, y, 3, "#B9A36A")
    o += f'<rect x="38" y="28" width="64" height="14" fill="#1b1b1b"/><rect x="38" y="180" width="64" height="14" fill="#1b1b1b"/>'
    return svg(o, 140, 200)


def paper(label=True):
    o = p("M10,10 H230 V300 H10 Z", "#FBF6E6", 7)
    for y in range(110, 260, 30):
        o += line(34, y, 200 - (y * 7) % 50, y, 4, "#B9B2A0")
    o += f'<circle cx="190" cy="262" r="24" fill="none" stroke="#C8102E" stroke-width="7"/>'
    if label:
        o += '<text x="120" y="78" text-anchor="middle" font-family="Prompt" font-weight="800" font-size="40" fill="#1b1b1b">สัญญายืม</text>'
    return svg(o, 240, 310)


def chest():
    o = p("M10,40 h220 v130 h-220 Z", "#7A2E1F", 7) + p("M10,40 h220 v36 h-220 Z", "#5A1F14", 6)
    o += f'<rect x="100" y="90" width="40" height="32" fill="#E3B04B" stroke="#1b1b1b" stroke-width="4"/>'
    return svg(o, 240, 180)


def pot():
    return svg(p("M20,20 H200 L176,170 H44 Z", "#A0522D", 7) + p("M10,10 H210 V44 H10 Z", "#B8693A", 7), 220, 180)


SPRITES.update({
    "bale": svg(A.bale(115, 80, 1.0), 230, 160),
    "coin": svg(coin_svg(40, 40, 32), 80, 80),
    "umb_r": umbrella("#D7263D"), "umb_b": umbrella("#3B4E8C"), "umb_y": umbrella("#E7B343"),
    "lantern": lantern(), "paper": paper(), "paper0": paper(False), "chest": chest(), "pot": pot(),
})


def build():
    out = os.path.join(HERE, "build", "bg"); os.makedirs(out, exist_ok=True)
    items = {f"bg{n:02d}": globals()[f"bg{n:02d}"]() for n in (1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 14)}
    for s in ("spring", "summer", "autumn", "winter"):
        items[f"bg07_{s}"] = bg07(s)
    items = {k: svg(v) for k, v in items.items()}
    for k, fn in (("ov_counter05", counter05), ("ov_table08", table08)):
        items[k] = svg(fn())
    items.update(SPRITES)
    for k, v in items.items():
        open(f"{out}/{k}.svg", "w").write(v)
    subprocess.run(["node", f"{HERE}/svg2png.js", out], check=True, cwd=A5)
    print(len(items), "png")


if __name__ == "__main__":
    build()
