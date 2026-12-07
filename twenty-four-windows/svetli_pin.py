"""Bright, search-first Pinterest pins (1000x1500). Usage: python3 svetli_pin.py 12 13 ..."""
import sys, json
from PIL import Image, ImageDraw, ImageFont

PW, PH = 1000, 1500
K = '/home/claude/noelle/knjiga'
T3 = '/home/claude/noelle/talas3'
BOLD = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
SEMI = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
SERIF = '/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'
BOOKS = [f'{K}/out_blanket.png', f'{K}/out_window.png', f'{K}/out_cafe.png']
TITLES = [
    "Clean Christmas Romance Books to Read This December",
    "Cozy Small-Town Christmas Romance (No Spice)",
    "Books That Feel Like a Hallmark Christmas Movie",
    "Grumpy x Sunshine Christmas Romance to Read Now",
    "Sweet Christmas Romance with a Secret from 1962",
]
CREAM, INK, RED = (247, 240, 229), (38, 30, 36), (166, 28, 40)


def wrap(d, text, f, maxw):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if cur and d.textlength(t, font=f) > maxw:
            out.append(cur); cur = w
        else:
            cur = t
    out.append(cur)
    return out


def cover_fit(im, w, h, fx=.5):
    r = im.width / im.height
    if r > w / h:
        nw = int(im.height * w / h); x = int((im.width - nw) * fx); im = im.crop((x, 0, x + nw, im.height))
    else:
        nh = int(im.width * h / w); y = (im.height - nh) // 2; im = im.crop((0, y, im.width, y + nh))
    return im.resize((w, h), Image.LANCZOS)


def make(n):
    title = TITLES[n % 5]
    img_path = BOOKS[n % 3] if n % 2 == 0 else f'{T3}/w{n:02d}_a.png'
    pin = Image.new('RGB', (PW, PH), CREAM)
    d = ImageDraw.Draw(pin)
    band = 470
    f = ImageFont.truetype(BOLD, 66)
    lines = wrap(d, title, f, PW - 110)
    lh = 80
    y = (band - 70 - len(lines) * lh) / 2 + lh / 2
    for ln in lines:
        d.text((PW / 2, y), ln, font=f, fill=INK, anchor='mm'); y += lh
    fs = ImageFont.truetype(SEMI, 34)
    d.text((PW / 2, band - 55), 'TWENTY-FOUR WINDOWS  ·  NOELLE HARTLEY', font=fs, fill=RED, anchor='mm')
    photo = cover_fit(Image.open(img_path).convert('RGB'), PW - 60, PH - band - 30)
    mask = Image.new('L', photo.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, photo.width, photo.height), radius=36, fill=255)
    pin.paste(photo, (30, band), mask)
    out = f'/home/claude/noelle/video/nh_24w_pin_w{n:02d}_v3_1000x1500.jpg'
    pin.save(out, quality=90)
    return out, title


if __name__ == '__main__':
    res = {n: make(n)[1] for n in map(int, sys.argv[1:])}
    json.dump(res, open('/home/claude/noelle/video/pin_v3_titles.json', 'w'), indent=1)
    print(res)
