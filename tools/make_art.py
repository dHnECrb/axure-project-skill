import math, random
from PIL import Image, ImageDraw, ImageFilter
random.seed(11)
OUT = r'D:\\Documents\\Axure_2\\build\\assets'
import os; os.makedirs(OUT, exist_ok=True)

def lerp(a, b, t): return tuple(int(a[i] + (b[i]-a[i])*t) for i in range(3))

def make_frame(path, w, h, top, bottom, glow, streak_color, seed, portrait=False):
    rnd = random.Random(seed)
    img = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h-1)
        d.line([(0, y), (w, y)], fill=lerp(top, bottom, t))
    # diagonal light wash
    wash = Image.new('RGBA', (w, h), (0,0,0,0))
    wd = ImageDraw.Draw(wash)
    for i in range(6):
        x0 = rnd.randint(-int(w*0.4), int(w*0.9))
        wd.polygon([(x0, h), (x0+int(w*0.22), 0), (x0+int(w*0.42), 0), (x0+int(w*0.2), h)], fill=streak_color + (rnd.randint(14, 40),))
    wash = wash.filter(ImageFilter.GaussianBlur(26))
    img = Image.alpha_composite(img.convert('RGBA'), wash)
    # radial glow
    gx, gy = rnd.randint(int(w*0.25), int(w*0.75)), int(h*0.62)
    g = Image.new('RGBA', (w, h), (0,0,0,0))
    gd = ImageDraw.Draw(g)
    r = int(max(w, h) * 0.55)
    for i in range(r, 0, -6):
        a = int(90 * (1 - i/r) ** 2)
        gd.ellipse([gx-i, gy-int(i*0.7), gx+i, gy+int(i*0.7)], fill=glow + (a,))
    g = g.filter(ImageFilter.GaussianBlur(30))
    img = Image.alpha_composite(img, g)
    # horizon light bars (city)
    bars = Image.new('RGBA', (w, h), (0,0,0,0))
    bd = ImageDraw.Draw(bars)
    base_y = int(h*0.78)
    for i in range(90):
        bx = rnd.randint(0, w)
        bw = rnd.randint(int(w*0.01), int(w*0.09))
        bh = rnd.randint(2, max(3, int(h*0.02)))
        by = base_y - rnd.randint(0, int(h*0.18))
        bd.rectangle([bx, by, bx+bw, by+bh], fill=streak_color + (rnd.randint(60, 190),))
    bars = bars.filter(ImageFilter.GaussianBlur(2))
    img = Image.alpha_composite(img, bars)
    # tower / mast silhouette
    sil = Image.new('RGBA', (w, h), (0,0,0,0))
    sd = ImageDraw.Draw(sil)
    mx = rnd.randint(int(w*0.32), int(w*0.68))
    sd.polygon([(mx-8, h), (mx-3, int(h*0.30)), (mx+3, int(h*0.30)), (mx+8, h)], fill=(6,8,16,235))
    for k in range(5):
        yy = int(h*0.32) + k*int(h*0.10)
        sd.rectangle([mx-int(w*0.055)*(1-k/6), yy, mx+int(w*0.055)*(1-k/6), yy+3], fill=(6,8,16,215))
    sd.ellipse([mx-7, int(h*0.27), mx+7, int(h*0.27)+14], fill=(255,90,80,230))
    img = Image.alpha_composite(img, sil)
    # rain
    rain = Image.new('RGBA', (w, h), (0,0,0,0))
    rd = ImageDraw.Draw(rain)
    for i in range(260):
        x = rnd.randint(-40, w); y = rnd.randint(0, h); L = rnd.randint(14, 46)
        rd.line([(x, y), (x-6, y+L)], fill=(190,225,255, rnd.randint(20, 60)), width=1)
    img = Image.alpha_composite(img, rain)
    # vignette + scanlines
    v = Image.new('L', (w, h), 0)
    vd = ImageDraw.Draw(v)
    vd.ellipse([-int(w*0.25), -int(h*0.25), int(w*1.25), int(h*1.25)], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(int(min(w,h)*0.16)))
    dark = Image.new('RGBA', (w, h), (2,3,8,190))
    dark.putalpha(Image.eval(v, lambda p: 190 - p))
    img = Image.alpha_composite(img, dark)
    sl = Image.new('RGBA', (w, h), (0,0,0,0))
    sd2 = ImageDraw.Draw(sl)
    for y in range(0, h, 3):
        sd2.line([(0, y), (w, y)], fill=(0,0,0,26))
    img = Image.alpha_composite(img, sl)
    img.convert('RGB').save(path, quality=92)
    print('wrote', path)

CY = (34, 211, 238); MG = (232, 86, 168); AM = (245, 166, 35)
specs = [
 ('shot01_tower.jpg', 900, 600, (10,12,26), (26,18,54), CY, CY, 3),
 ('shot02_street.jpg', 900, 600, (8,14,30), (12,46,62), CY, CY, 7),
 ('shot03_controlroom.jpg', 900, 600, (16,12,26), (58,32,16), AM, AM, 5),
 ('shot04_switch.jpg', 900, 600, (24,8,22), (10,36,46), MG, MG, 9),
 ('shot05_aerial.jpg', 900, 600, (6,10,24), (44,16,58), CY, CY, 13),
 ('shot06_beacon.jpg', 900, 600, (12,14,32), (58,16,30), MG, MG, 17),
 ('char01_lingyue.jpg', 600, 900, (12,16,34), (60,34,18), AM, AM, 21),
 ('char02_xiaoman.jpg', 600, 900, (18,10,34), (10,42,52), MG, CY, 25),
 ('char03_ai.jpg', 600, 900, (8,14,28), (16,52,60), CY, CY, 29),
 ('canvas01_tower_detail.jpg', 800, 600, (10,20,30), (8,44,52), CY, CY, 33),
]
for name, w, h, top, bottom, glow, streak, seed in specs:
    make_frame(os.path.join(OUT, name), w, h, top, bottom, glow, streak, seed)
