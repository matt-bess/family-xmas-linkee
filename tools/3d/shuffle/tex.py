"""tex.py: the flat pictures the pub needs: a rug, tartan, a dartboard, prints for the walls. All drawn here from scratch. usage: tex.py"""
import os, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE + '/out/tex/'
os.makedirs(OUT, exist_ok=True)
r = random.Random(4)
nr = np.random.default_rng(4)


def grain(im, a=.06, s=1):
    x = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    h, w = x.shape[:2]
    n = nr.normal(0, 1, (h // s + 1, w // s + 1)).astype(np.float32)
    n = cv2.resize(n, (w, h), interpolation=cv2.INTER_LINEAR)
    return Image.fromarray((np.clip(x * (1 + n[..., None] * a), 0, 1) * 255).astype(np.uint8))


def rug(w=1536, h=3456):
    """an old Turkey carpet, a good deal walked on"""
    gold, cream, navy, deep, green, field = '#a87a34', '#c9b88f', '#152238', '#430b10', '#1f3f2f', '#64141a'
    im = Image.new('RGB', (w, h), navy)
    d = ImageDraw.Draw(im)
    def dia(x, y, a, b, c):
        d.polygon([(x, y - b), (x + a, y), (x, y + b), (x - a, y)], fill=c)
    def rect(i, c):
        d.rectangle((i, i, w - i - 1, h - i - 1), fill=c)
    rect(26, gold); rect(32, navy); rect(60, deep)
    def row(inset, step, a, cs):
        nx, ny = round((w - 2 * inset) / step), round((h - 2 * inset) / step)
        for i in range(nx + 1):
            x = inset + (w - 2 * inset) * i / nx
            for y in (inset, h - inset):
                dia(x, y, a, a, cs[i % len(cs)]); dia(x, y, a * .55, a * .55, navy)
        for i in range(1, ny):
            y = inset + (h - 2 * inset) * i / ny
            for x in (inset, w - inset):
                dia(x, y, a, a, cs[i % len(cs)]); dia(x, y, a * .55, a * .55, navy)
    row(92, 44, 20, [gold, cream, green])
    rect(124, gold); rect(129, field); rect(158, navy)
    row(196, 62, 27, [field, gold, green, cream])
    rect(236, cream); rect(241, field)
    # a field of small flowers and leaves on a lattice
    s = 78
    for j in range(int((h - 520) / s) + 1):
        for i in range(int((w - 520) / s) + 1):
            x, y = 262 + i * s + (s / 2 if j % 2 else 0), 262 + j * s
            if x > w - 262:
                continue
            c = [gold, cream, navy, green, gold][(i * 2 + j * 3) % 5]
            for k in range(8):
                t = math.pi * k / 4
                d.ellipse((x + 11 * math.cos(t) - 5, y + 11 * math.sin(t) - 5, x + 11 * math.cos(t) + 5, y + 11 * math.sin(t) + 5), fill=c)
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=deep)
            for q in (-1, 1):
                d.line([(x, y + 16), (x + q * 17, y + 34)], fill=green, width=4)
    for k in range(7):
        cy, cx = 480 + k * (h - 960) / 6, w / 2
        for a, b, c in ((300, 176, navy), (286, 166, gold), (278, 160, deep), (214, 122, navy), (204, 114, field), (128, 74, gold), (118, 66, green), (54, 32, cream), (44, 24, field)):
            pts = []
            for j in range(72):
                t = 2 * math.pi * j / 72
                q = 1 + .07 * math.cos(12 * t) + .05 * math.cos(4 * t)
                pts.append((cx + a * q * math.cos(t), cy + b * q * math.sin(t)))
            d.polygon(pts, fill=c)
    x = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    x *= (1 + .09 * np.sin(yy * 1.5) * np.sin(xx * .9))[..., None]
    wear = cv2.GaussianBlur(cv2.resize(nr.random((24, 12)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), 40)
    x = x * (.72 + .32 * wear[..., None]) + 8 * wear[..., None]
    Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)).save(OUT + 'rug.png')


def tartan(name, base, bars, n=512):
    x = np.zeros((n, n, 3), np.float32)
    def lin(h):
        return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    col = np.tile(lin(base), (n, 1))
    for p, w, c in bars:
        for q in range(-1, 3):
            a, b = int((p + q) * n / 2 - w * n / 2), int((p + q) * n / 2 + w * n / 2)
            col[max(0, a):max(0, min(n, b))] = lin(c)
    yy, xx = np.mgrid[0:n, 0:n]
    tw = ((yy + xx) // 3 % 2)[..., None]
    x = np.where(tw, col[None, :, :], col[:, None, :])
    x = .5 * x + .25 * (col[None, :, :] + col[:, None, :])
    Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)).save(OUT + name + '.png')


def dartboard(n=640):
    im = Image.new('RGB', (n * 2, n * 2), '#101010')
    d = ImageDraw.Draw(im)
    c = n
    def ring(a, k, col, s0):
        d.pieslice((c - a, c - a, c + a, c + a), s0, s0 + 18, fill=col)
    R0 = n * .74
    for i in range(20):
        s0 = -99 + i * 18
        dark = i % 2 == 0
        ring(R0, i, '#b3222a' if dark else '#1f7a3c', s0)
        ring(R0 * .955, i, '#17150f' if dark else '#e3d3a8', s0)
        ring(R0 * .63, i, '#b3222a' if dark else '#1f7a3c', s0)
        ring(R0 * .585, i, '#17150f' if dark else '#e3d3a8', s0)
    for a, col in ((R0 * .10, '#1f7a3c'), (R0 * .045, '#b3222a')):
        d.ellipse((c - a, c - a, c + a, c + a), fill=col)
    f = ImageFont.truetype(HERE + '/../art/fonts/Oswald-Semi.ttf', int(n * .15))
    for i, q in enumerate((20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5)):
        t = math.radians(-90 + i * 18)
        d.text((c + R0 * 1.15 * math.cos(t), c + R0 * 1.15 * math.sin(t)), str(q), font=f, fill='#d8d4c8', anchor='mm')
    im.resize((n, n), Image.LANCZOS).save(OUT + 'darts.png')


def card(name, bg, draw, w=420, h=520):
    s = 2
    im = Image.new('RGB', (w * s, h * s), '#efe6d0')
    d = ImageDraw.Draw(im)
    m = 46 * s
    d.rectangle((m, m, w * s - m, h * s - m), fill=bg)
    draw(d, im, w * s, h * s, s)
    d = ImageDraw.Draw(im)
    d.rectangle((m, m, w * s - m, h * s - m), outline='#3a2c1c', width=3 * s)
    grain(im.resize((w, h), Image.LANCZOS), .05).save(OUT + name + '.png')


def robin(d, im, W, H, s):
    for i in range(60):
        x, y = r.uniform(50 * s, W - 50 * s), r.uniform(50 * s, H - 50 * s)
        q = r.uniform(1.2, 3.4) * s
        d.ellipse((x - q, y - q, x + q, y + q), fill='#ffffff')
    d.line([(60 * s, 390 * s), (180 * s, 372 * s), (360 * s, 398 * s)], fill='#4a321e', width=14 * s)
    d.line([(250 * s, 382 * s), (320 * s, 330 * s)], fill='#4a321e', width=8 * s)
    d.line([(62 * s, 382 * s), (180 * s, 364 * s), (356 * s, 390 * s)], fill='#ffffff', width=7 * s)
    cx, cy = 205 * s, 268 * s
    d.polygon([(118 * s, 330 * s), (60 * s, 356 * s), (72 * s, 372 * s), (150 * s, 350 * s)], fill='#5e452f')
    d.ellipse((cx - 98 * s, cy - 78 * s, cx + 92 * s, cy + 96 * s), fill='#7a5a3c')
    d.ellipse((cx - 40 * s, cy - 60 * s, cx + 96 * s, cy + 84 * s), fill='#d8501e')
    d.ellipse((cx - 50 * s, cy + 24 * s, cx + 60 * s, cy + 98 * s), fill='#efe4cf')
    d.ellipse((cx - 6 * s, cy - 118 * s, cx + 104 * s, cy - 8 * s), fill='#7a5a3c')
    d.ellipse((cx + 30 * s, cy - 92 * s, cx + 106 * s, cy - 2 * s), fill='#d8501e')
    d.ellipse((cx + 60 * s, cy - 84 * s, cx + 76 * s, cy - 68 * s), fill='#140d08')
    d.ellipse((cx + 68 * s, cy - 81 * s, cx + 73 * s, cy - 76 * s), fill='#ffffff')
    d.polygon([(cx + 102 * s, cy - 70 * s), (cx + 132 * s, cy - 60 * s), (cx + 102 * s, cy - 52 * s)], fill='#c98a2c')
    d.pieslice((cx - 104 * s, cy - 50 * s, cx + 20 * s, cy + 70 * s), 80, 260, fill='#5e452f')
    for x in (190, 222):
        d.line([(x * s, 358 * s), (x * s, 380 * s)], fill='#3a2412', width=4 * s)


def stag(d, im, W, H, s):
    for i in range(7):
        x = 60 * s + i * 52 * s
        h0 = r.uniform(120, 200) * s
        d.polygon([(x - 34 * s, 440 * s), (x, 440 * s - h0), (x + 34 * s, 440 * s)], fill='#8ba89a')
    d.rectangle((46 * s, 420 * s, W - 46 * s, H - 46 * s), fill='#f2f0e6')
    c = '#5a3a22'
    d.ellipse((130 * s, 290 * s, 290 * s, 372 * s), fill=c)
    for x in (150, 172, 252, 274):
        d.line([(x * s, 350 * s), (x * s, 452 * s)], fill=c, width=11 * s)
    d.polygon([(256 * s, 330 * s), (292 * s, 226 * s), (318 * s, 240 * s), (292 * s, 340 * s)], fill=c)
    d.ellipse((284 * s, 206 * s, 346 * s, 244 * s), fill=c)
    d.ellipse((336 * s, 218 * s, 350 * s, 232 * s), fill='#140d08')
    for q in (-1, 1):
        x0, y0 = 300 * s, 210 * s
        d.line([(x0, y0), (x0 + q * 30 * s, y0 - 46 * s), (x0 + q * 22 * s, y0 - 96 * s)], fill='#a9834f', width=6 * s)
        d.line([(x0 + q * 30 * s, y0 - 46 * s), (x0 + q * 62 * s, y0 - 70 * s)], fill='#a9834f', width=5 * s)
        d.line([(x0 + q * 26 * s, y0 - 70 * s), (x0 + q * 52 * s, y0 - 104 * s)], fill='#a9834f', width=5 * s)


def sleigh(d, im, W, H, s):
    d.ellipse((270 * s, 76 * s, 340 * s, 146 * s), fill='#f7e7ae')
    for i in range(70):
        x, y = r.uniform(50 * s, W - 50 * s), r.uniform(50 * s, 300 * s)
        d.ellipse((x - s, y - s, x + s, y + s), fill='#ffffff')
    d.polygon([(46 * s, 470 * s), (46 * s, 380 * s), (150 * s, 330 * s), (260 * s, 390 * s), (374 * s, 350 * s), (374 * s, 470 * s)], fill='#dfe9f5')
    for x, h0 in ((90, 90), (128, 64), (318, 96), (350, 70)):
        d.polygon([((x - 26) * s, 392 * s), (x * s, (392 - h0) * s), ((x + 26) * s, 392 * s)], fill='#23414a')
    c = '#0d1524'
    d.pieslice((96 * s, 188 * s, 156 * s, 240 * s), 0, 180, fill=c)
    d.line([(90 * s, 244 * s), (160 * s, 236 * s)], fill=c, width=4 * s)
    d.ellipse((112 * s, 184 * s, 136 * s, 212 * s), fill=c)
    for i in range(4):
        x, y = (186 + i * 44) * s, (206 - i * 14) * s
        d.ellipse((x - 14 * s, y - 7 * s, x + 14 * s, y + 7 * s), fill=c)
        d.line([(x + 12 * s, y - 4 * s), (x + 20 * s, y - 16 * s)], fill=c, width=5 * s)
        d.line([(x + 20 * s, y - 16 * s), (x + 15 * s, y - 30 * s)], fill=c, width=2 * s)
        d.line([(x - 8 * s, y + 4 * s), (x - 16 * s, y + 18 * s)], fill=c, width=3 * s)
        d.line([(x + 8 * s, y + 4 * s), (x + 18 * s, y + 16 * s)], fill=c, width=3 * s)


if __name__ == '__main__':
    rug()
    tartan('tartan_r', '#8e1a20', [(.5, .16, '#17324a'), (.28, .03, '#e8d9a8'), (.72, .03, '#e8d9a8'), (1.0, .05, '#143a26')])
    tartan('tartan_g', '#1f4a34', [(.5, .16, '#17263f'), (.28, .03, '#d8c46a'), (.72, .03, '#d8c46a'), (1.0, .05, '#8e1a20')])
    dartboard()
    card('robin', '#bfd3d8', robin)
    card('stag', '#cdd9d2', stag)
    card('sleigh', '#22365c', sleigh)
    print('pictures done')
