"""วาดภาพตัวละคร 3 มุม (หน้า / ข้าง / หลัง) สไตล์ A5 Historical Cartoon (Edo) ด้วย SVG
ใช้:  python3 turnaround.py   -> samurai-turnaround.svg, merchant-turnaround.svg
"""
K = "#1b1b1b"          # หมึก
IVORY = "#F6F0E1"
CRES = "#D6CFC1"       # เงาจันทร์เสี้ยวขอบหัว
SW = 9
BG = "#E7E2D8"

def p(d, fill, sw=SW, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{K}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'

def line(x1, y1, x2, y2, w=6, c=K):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'

# ---------- หัว ----------
HR = 118
def head(cx, cy, view, face="calm", hair="samurai"):
    s = ""
    # จุก + ผม (วาดก่อนหัว ส่วนที่อยู่หลังหัว)
    kw = 34 if hair == "samurai" else 56
    s += p(f"M{cx-kw/2},{cy-HR+12} Q{cx-kw/2-4},{cy-HR-30} {cx},{cy-HR-34} Q{cx+kw/2+4},{cy-HR-30} {cx+kw/2},{cy-HR+12} Z", K, 6)
    s += f'<circle cx="{cx}" cy="{cy}" r="{HR}" fill="{IVORY}"/>'
    # เงาจันทร์เสี้ยวที่ขอบนอก (ด้านขวาของภาพ หรือด้านหลังหัวในมุมข้าง)
    side = 1 if view != "side" else -1
    s += (f'<path d="M{cx+side*HR*0.62},{cy-HR*0.78} A{HR},{HR} 0 0,{1 if side>0 else 0} {cx+side*HR*0.62},{cy+HR*0.78} '
          f'A{HR*1.18},{HR*1.05} 0 0,{0 if side>0 else 1} {cx+side*HR*0.62},{cy-HR*0.78} Z" fill="{CRES}"/>')
    # ผม
    if view == "back":
        s += (f'<path d="M{cx-HR*0.97},{cy+HR*0.25} Q{cx},{cy+HR*0.05} {cx+HR*0.97},{cy+HR*0.25} '
              f'A{HR},{HR} 0 0,1 {cx-HR*0.97},{cy+HR*0.25} Z" fill="{K}"/>')
        if hair == "merchant":
            s += (f'<path d="M{cx-HR*0.99},{cy-HR*0.05} Q{cx},{cy-HR*0.15} {cx+HR*0.99},{cy-HR*0.05} '
                  f'A{HR},{HR} 0 0,1 {cx-HR*0.99},{cy-HR*0.05} Z" fill="{K}"/>')
    elif view == "side":
        # ผมด้านหลัง (ซ้ายของภาพ) รวบขึ้นไปที่จุก
        t = 0.62 if hair == "merchant" else 0.75
        s += (f'<path d="M{cx-HR*0.25},{cy-HR*0.97} A{HR},{HR} 0 0,0 {cx-HR*0.55},{cy+HR*0.83} '
              f'Q{cx-HR*t},{cy} {cx-HR*0.25},{cy-HR*0.97} Z" fill="{K}"/>')
        if hair == "merchant":
            s += f'<path d="M{cx-HR*0.1},{cy+HR*0.05} Q{cx-HR*0.02},{cy+HR*0.35} {cx-HR*0.12},{cy+HR*0.6} L{cx-HR*0.4},{cy+HR*0.62} Q{cx-HR*0.45},{cy+HR*0.1} {cx-HR*0.1},{cy+HR*0.05} Z" fill="{K}"/>'
    else:  # front
        if hair == "merchant":   # ผมข้างหนา
            for sg in (-1, 1):
                s += (f'<path d="M{cx+sg*HR*0.99},{cy-HR*0.1} Q{cx+sg*HR*0.72},{cy+HR*0.15} {cx+sg*HR*0.78},{cy+HR*0.62} '
                      f'A{HR},{HR} 0 0,{0 if sg>0 else 1} {cx+sg*HR*0.99},{cy-HR*0.1} Z" fill="{K}"/>')
        else:
            for sg in (-1, 1):
                s += (f'<path d="M{cx+sg*HR*0.99},{cy+HR*0.02} Q{cx+sg*HR*0.86},{cy+HR*0.2} {cx+sg*HR*0.9},{cy+HR*0.45} '
                      f'A{HR},{HR} 0 0,{0 if sg>0 else 1} {cx+sg*HR*0.99},{cy+HR*0.02} Z" fill="{K}"/>')
    s += f'<circle cx="{cx}" cy="{cy}" r="{HR}" fill="none" stroke="{K}" stroke-width="11"/>'
    # เชือกผูกจุก
    s += line(cx-kw/2+4, cy-HR+2, cx+kw/2-4, cy-HR+2, 6, "#EDE6D6")
    # หน้า 5 ขีด
    if view == "front":
        ey = cy - 8
        s += f'<circle cx="{cx-40}" cy="{ey}" r="9" fill="{K}"/><circle cx="{cx+40}" cy="{ey}" r="9" fill="{K}"/>'
        if face == "sly":
            s += line(cx-58, ey-36, cx-24, ey-30) + line(cx+24, ey-34, cx+58, ey-38)
            s += f'<path d="M{cx-22},{cy+42} Q{cx+2},{cy+54} {cx+26},{cy+36}" fill="none" stroke="{K}" stroke-width="6" stroke-linecap="round"/>'
        else:
            s += line(cx-56, ey-34, cx-24, ey-34) + line(cx+24, ey-34, cx+56, ey-34)
            s += line(cx-14, cy+46, cx+14, cy+46)
    elif view == "side":
        ey = cy - 8
        s += f'<circle cx="{cx+72}" cy="{ey}" r="9" fill="{K}"/>'
        s += line(cx+56, ey-34, cx+90, ey-34 if face != "sly" else ey-38)
        if face == "sly":
            s += f'<path d="M{cx+70},{cy+44} Q{cx+88},{cy+50} {cx+102},{cy+34}" fill="none" stroke="{K}" stroke-width="6" stroke-linecap="round"/>'
        else:
            s += line(cx+78, cy+46, cx+100, cy+46)
    return s

def mitten(x, y, flip=1):
    """มือมิตเทนสีงาช้างเล็ก + ติ่งนิ้วโป้ง ต่อกับข้อมือเส้นดำ"""
    d = "M-13,-8 Q-16,22 0,25 Q15,23 13,-2 Q23,-6 21,-14 Q16,-19 11,-13 Q4,-17 -13,-8 Z"
    return (line(x, y - 36, x, y - 10, 8)
            + f'<path transform="translate({x},{y}) scale({flip},1)" d="{d}" fill="{IVORY}" stroke="{K}" stroke-width="6" stroke-linejoin="round"/>')

def tabi(x, y, dirx=0, geta=False):
    s = ""
    if dirx == 0:
        s += f'<path d="M{x-26},{y-30} L{x-24},{y} Q{x},{y+12} {x+24},{y} L{x+26},{y-30} Z" fill="#FBF8F0" stroke="{K}" stroke-width="6"/>'
        if geta:
            s += f'<rect x="{x-34}" y="{y+2}" width="68" height="14" fill="#9A6A3A" stroke="{K}" stroke-width="5"/>'
            s += f'<rect x="{x-26}" y="{y+14}" width="12" height="16" fill="#7A5028" stroke="{K}" stroke-width="4"/><rect x="{x+14}" y="{y+14}" width="12" height="16" fill="#7A5028" stroke="{K}" stroke-width="4"/>'
        else:
            s += f'<rect x="{x-32}" y="{y+2}" width="64" height="10" rx="5" fill="#C9A86A" stroke="{K}" stroke-width="5"/>'
    else:
        s += f'<path d="M{x-24},{y-30} L{x-26},{y} L{x+44},{y} Q{x+54},{y-12} {x+30},{y-18} L{x+20},{y-30} Z" fill="#FBF8F0" stroke="{K}" stroke-width="6"/>'
        if geta:
            s += f'<rect x="{x-32}" y="{y+2}" width="86" height="14" fill="#9A6A3A" stroke="{K}" stroke-width="5"/>'
            s += f'<rect x="{x-24}" y="{y+14}" width="12" height="16" fill="#7A5028" stroke="{K}" stroke-width="4"/><rect x="{x+30}" y="{y+14}" width="12" height="16" fill="#7A5028" stroke="{K}" stroke-width="4"/>'
        else:
            s += f'<rect x="{x-30}" y="{y+2}" width="84" height="10" rx="5" fill="#C9A86A" stroke="{K}" stroke-width="5"/>'
    return s

def sword(x1, y1, x2, y2, hilt_frac):
    """ดาบในฝัก: เส้นจาก (x1,y1)=ปลายด้าม ไปยัง (x2,y2)=ปลายฝัก"""
    hx = x1 + (x2 - x1) * hilt_frac
    hy = y1 + (y2 - y1) * hilt_frac
    s = line(x1, y1, x2, y2, 24) + line(x1, y1, x2, y2, 14, "#24242a")
    s += line(x1, y1, hx, hy, 26) + line(x1, y1, hx, hy, 16, "#2b2b33")
    # ลายพันด้าม
    n = 4
    for i in range(1, n + 1):
        t = i / (n + 1)
        mx, my = x1 + (hx - x1) * t, y1 + (hy - y1) * t
        s += f'<circle cx="{mx}" cy="{my}" r="4" fill="#E9E2CF"/>'
    s += f'<ellipse cx="{hx}" cy="{hy}" rx="10" ry="16" fill="#C9A24A" stroke="{K}" stroke-width="4"/>'
    return s

# ---------- ซามูไร ----------
IND, IND_D, PALE, GRAY, GRAY_D, OBI = "#2F3F6E", "#24315A", "#ECE6D6", "#8C919B", "#6F747D", "#3A3F4C"

def samurai_front(cx):
    s = sword(cx - 105, 610, cx - 260, 700, 0.0)          # ปลายฝักโผล่ด้านหลัง
    s += p(f"M{cx-115},610 L{cx+115},610 L{cx+160},950 L{cx+14},950 L{cx},700 L{cx-14},950 L{cx-160},950 Z", GRAY)
    for a, b in ((-70, -100), (-35, -52), (35, 52), (70, 100)):
        s += line(cx + a, 625, cx + b, 945, 5, GRAY_D)
    s += tabi(cx - 82, 978) + tabi(cx + 82, 978)
    for sg in (-1, 1):   # แขนเสื้อ
        s += p(f"M{cx+sg*130},395 Q{cx+sg*205},440 {cx+sg*192},585 L{cx+sg*122},588 L{cx+sg*118},430 Z", IND)
    s += p(f"M{cx-62},356 Q{cx-125},366 {cx-135},402 L{cx-122},602 L{cx+122},602 L{cx+135},402 Q{cx+125},366 {cx+62},356 Z", IND)
    s += p(f"M{cx-58},356 L{cx+18},595", "none", 6)
    s += p(f"M{cx-56},356 L{cx},468 L{cx+56},356 L{cx+36},356 L{cx},436 L{cx-36},356 Z", PALE, 6)
    s += f'<circle cx="{cx-78}" cy="420" r="13" fill="{PALE}" stroke="{K}" stroke-width="4"/><circle cx="{cx+78}" cy="420" r="13" fill="{PALE}" stroke="{K}" stroke-width="4"/>'
    s += p(f"M{cx-124},586 H{cx+124} V624 H{cx-124} Z", OBI)
    s += sword(cx + 168, 548, cx + 40, 610, 1.0) + sword(cx + 140, 582, cx + 40, 622, 1.0)
    s += mitten(cx - 158, 616, 1) + mitten(cx + 158, 616, -1)
    s += head(cx, 250, "front")
    return s

def samurai_side(cx):   # หันขวา: เห็นด้านซ้ายของตัวละคร (ฝั่งที่เหน็บดาบ)
    s = p(f"M{cx-72},610 L{cx+72},610 L{cx+112},950 L{cx-98},950 Z", GRAY)
    s += p(f"M{cx-84},600 L{cx-56},600 L{cx-60},660 L{cx-88},660 Z", GRAY_D, 5)
    s += line(cx + 30, 625, cx + 60, 945, 5, GRAY_D) + line(cx - 20, 625, cx - 30, 945, 5, GRAY_D)
    s += tabi(cx + 6, 978, 1)
    s += p(f"M{cx-42},356 Q{cx-74},372 {cx-78},420 L{cx-72},602 L{cx+76},602 L{cx+72},420 Q{cx+64},366 {cx+44},356 Z", IND)
    s += p(f"M{cx+22},356 L{cx+60},430 L{cx+70},420 L{cx+44},356 Z", PALE, 5)
    s += p(f"M{cx-74},586 H{cx+78} V624 H{cx-74} Z", OBI)
    s += sword(cx + 150, 548, cx - 230, 700, 0.27) + sword(cx + 112, 584, cx - 140, 676, 0.3)
    s += p(f"M{cx-30},392 Q{cx-58},470 {cx-46},588 L{cx+58},588 Q{cx+56},470 {cx+34},392 Z", IND)
    s += line(cx - 30, 470, cx + 20, 560, 5, IND_D)
    s += mitten(cx + 18, 618, 1)
    s += head(cx + 8, 250, "side")
    return s

def samurai_back(cx):
    s = p(f"M{cx-115},610 L{cx+115},610 L{cx+160},950 L{cx-160},950 Z", GRAY)
    for a, b in ((-70, -100), (-25, -35), (25, 35), (70, 100)):
        s += line(cx + a, 640, cx + b, 945, 5, GRAY_D)
    s += tabi(cx - 82, 978) + tabi(cx + 82, 978)
    for sg in (-1, 1):
        s += p(f"M{cx+sg*130},395 Q{cx+sg*205},440 {cx+sg*192},585 L{cx+sg*122},588 L{cx+sg*118},430 Z", IND)
    s += p(f"M{cx-62},356 Q{cx-125},366 {cx-135},402 L{cx-122},602 L{cx+122},602 L{cx+135},402 Q{cx+125},366 {cx+62},356 Z", IND)
    s += line(cx, 380, cx, 590, 5, IND_D)
    s += p(f"M{cx-48},356 Q{cx},372 {cx+48},356 L{cx+40},376 Q{cx},392 {cx-40},376 Z", PALE, 5)
    s += p(f"M{cx-124},586 H{cx+124} V624 H{cx-124} Z", OBI)
    s += p(f"M{cx-62},598 L{cx+62},598 L{cx+54},672 L{cx-54},672 Z", "#9EA3AC", 6)   # แผ่นหลังฮากามะ
    s += sword(cx - 60, 612, cx - 250, 700, 0.0) + sword(cx - 50, 628, cx - 175, 690, 0.0)
    s += mitten(cx - 158, 616, -1) + mitten(cx + 158, 616, 1)
    s += head(cx, 250, "back")
    return s

# ---------- พ่อค้าข้าว ----------
GREEN, GREEN_D, BROWN = "#3E5A3A", "#2E4630", "#6B4A2E"
STRIPES = '''<pattern id="stripe" width="28" height="28" patternUnits="userSpaceOnUse">
  <rect width="28" height="28" fill="#D8C29A"/><rect width="12" height="28" fill="#8A6640"/></pattern>'''

def abacus(x, y, w=74, h=34):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#7A4E26" stroke="{K}" stroke-width="5"/>'
    for i in range(6):
        s += f'<circle cx="{x+10+i*11}" cy="{y+h/2}" r="5" fill="#3A2412"/>'
    return s

def merchant_front(cx):
    s = p(f"M{cx-66},356 Q{cx-152},378 {cx-162},452 Q{cx-176},600 {cx-142},700 L{cx-124},950 L{cx+124},950 L{cx+142},700 Q{cx+176},600 {cx+162},452 Q{cx+152},378 {cx+66},356 Z", "url(#stripe)")
    s += tabi(cx - 70, 966, geta=True) + tabi(cx + 70, 966, geta=True)
    s += p(f"M{cx-30},560 H{cx+30} V598 H{cx-30} Z", BROWN, 5)
    s += abacus(cx - 8, 544)
    s += p(f"M{cx-56},356 L{cx},470 L{cx+56},356 L{cx+36},356 L{cx},440 L{cx-36},356 Z", PALE, 6)
    for sg in (-1, 1):   # ฮาโอริ (เปิดหน้า)
        s += p(f"M{cx+sg*66},356 Q{cx+sg*152},378 {cx+sg*164},452 Q{cx+sg*178},560 {cx+sg*156},648 L{cx+sg*34},648 L{cx+sg*30},420 Z", GREEN)
        s += p(f"M{cx+sg*150},400 Q{cx+sg*228},450 {cx+sg*214},600 L{cx+sg*146},606 L{cx+sg*142},440 Z", GREEN)
    s += line(cx - 30, 470, cx + 30, 470, 7, "#F2EEE2")
    s += f'<circle cx="{cx}" cy="470" r="9" fill="#F2EEE2" stroke="{K}" stroke-width="4"/>'
    s += mitten(cx - 180, 636, 1) + mitten(cx + 180, 636, -1)
    s += head(cx, 250, "front", face="sly", hair="merchant")
    return s

def merchant_side_right(cx):   # วาดหันขวา แล้วกลับด้านเป็นหันซ้าย
    s = p(f"M{cx-64},356 Q{cx-96},380 {cx-100},450 Q{cx-104},600 {cx-90},700 L{cx-84},950 L{cx+104},950 L{cx+112},700 Q{cx+142},580 {cx+120},450 Q{cx+100},372 {cx+50},356 Z", "url(#stripe)")
    s += tabi(cx + 6, 966, 1, geta=True)
    s += p(f"M{cx+26},356 L{cx+76},440 L{cx+86},428 L{cx+48},356 Z", PALE, 5)
    s += p(f"M{cx-62},356 Q{cx-98},380 {cx-104},450 Q{cx-108},560 {cx-96},648 L{cx+80},648 Q{cx+104},560 {cx+92},450 L{cx+40},360 Z", GREEN)
    s += abacus(cx + 30, 556, 52, 30)
    s += p(f"M{cx-36},392 Q{cx-66},470 {cx-52},610 L{cx+62},610 Q{cx+62},470 {cx+38},392 Z", GREEN)
    s += line(cx - 36, 470, cx + 22, 590, 5, GREEN_D)
    s += mitten(cx + 22, 640, 1)
    s += head(cx + 8, 250, "side", face="sly", hair="merchant")
    return s

def merchant_back(cx):
    s = p(f"M{cx-66},356 Q{cx-152},378 {cx-162},452 Q{cx-176},600 {cx-142},700 L{cx-124},950 L{cx+124},950 L{cx+142},700 Q{cx+176},600 {cx+162},452 Q{cx+152},378 {cx+66},356 Z", "url(#stripe)")
    s += tabi(cx - 70, 966, geta=True) + tabi(cx + 70, 966, geta=True)
    for sg in (-1, 1):
        s += p(f"M{cx+sg*150},400 Q{cx+sg*228},450 {cx+sg*214},600 L{cx+sg*146},606 L{cx+sg*142},440 Z", GREEN)
    s += p(f"M{cx-66},356 Q{cx-152},378 {cx-164},452 Q{cx-178},560 {cx-156},648 L{cx+156},648 Q{cx+178},560 {cx+164},452 Q{cx+152},378 {cx+66},356 Z", GREEN)
    s += line(cx, 400, cx, 640, 5, GREEN_D)
    s += f'<circle cx="{cx}" cy="420" r="22" fill="#F2EEE2" stroke="{K}" stroke-width="5"/><circle cx="{cx}" cy="420" r="9" fill="{GREEN}"/>'
    s += p(f"M{cx-48},356 Q{cx},372 {cx+48},356 L{cx+40},376 Q{cx},392 {cx-40},376 Z", PALE, 5)
    s += mitten(cx - 180, 636, -1) + mitten(cx + 180, 636, 1)
    s += head(cx, 250, "back", hair="merchant")
    return s

def sheet(parts, defs=""):
    body = ""
    body += '<ellipse cx="{}" cy="995" rx="190" ry="22" fill="#000" opacity="0.08"/>'.format(370)
    body += '<ellipse cx="{}" cy="995" rx="150" ry="22" fill="#000" opacity="0.08"/>'.format(960)
    body += '<ellipse cx="{}" cy="995" rx="190" ry="22" fill="#000" opacity="0.08"/>'.format(1550)
    body += "".join(parts)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080"><defs>{defs}</defs><rect width="1920" height="1080" fill="{BG}"/><g transform="translate(0,20)">{body}</g></svg>'

if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    open(f"{here}/samurai-turnaround.svg", "w").write(
        sheet([samurai_front(370), samurai_side(960), samurai_back(1550)]))
    open(f"{here}/merchant-turnaround.svg", "w").write(
        sheet([merchant_front(370),
               f'<g transform="translate(1920,0) scale(-1,1)">{merchant_side_right(960)}</g>',
               merchant_back(1550)], STRIPES))
    print("ok")
