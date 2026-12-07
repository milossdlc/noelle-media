"""Format D: fast, hook-first advent video (~8 s). 0 credits.
Shot 1 (0-2.8 s): scene A + big hook on screen from frame 1.
Shot 2 (2.8-5.4 s): scene B + second line.
Shot 3 (5.4-8.0 s): book in hands + title + link in bio.
Small 'WINDOW N/24' tag in the top corner the whole time.
Usage: python3 brzi.py <n> [<n> ...]"""
import sys, json, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import moderni as M

W, H, FPS = 1080, 1920, 30
T3 = '/home/claude/noelle/talas3'
META = json.load(open(f'{T3}/meta.json'))
BOOKS = [f'{M.K}/out_blanket.png', f'{M.K}/out_window.png', f'{M.K}/out_cafe.png']
FOCUS = {BOOKS[0]: .53, BOOKS[1]: .52, BOOKS[2]: .48}
END_Y = {BOOKS[0]: 150, BOOKS[1]: 60, BOOKS[2]: 150}
MUSIC = [('m2.mp3', 6.0), ('m1.mp3', 4.0), ('m3.mp3', 10.0)]
BOLD = M.BOLD
_b = np.ones((H, 1), np.float32); _b[560:1240] = 0.72
BAND = cv2.GaussianBlur(_b, (1, 201), 0)[:, :, None]


FORMAT = {n: ['D', 'L', 'P'][(n - 10) % 3] for n in range(10, 25)}
LIST_HEAD = ["If you love Hallmark Christmas movies, read this:", "Books that feel like a Hallmark movie:",
             "Read this in December if you love:", "Your next cozy read if you love:", "Christmas romance checklist:"]
LIST_ITEMS = ["grumpy carpenter", "sunshine librarian", "snowy Vermont small town", "a secret from 1962", "clean, cozy, happy ending"]
POV = {12: ("POV: you moved to a tiny Vermont town for 24 days.", "And the grumpy carpenter won't light his window."),
       15: ("POV: you find a love letter that was never sent.", "Sixty years too late. Or right on time."),
       18: ("POV: Chicago offers you the dream job.", "But you just found a reason to stay."),
       21: ("POV: three windows left until Christmas Eve.", "And you're falling for the man who won't light his."),
       24: ("POV: the whole town gathers for the last window.", "And this time, it lights up.")}


def checklist(layer, head, t, t0, step=0.45):
    d = ImageDraw.Draw(layer)
    fh = ImageFont.truetype(BOLD, 76)
    y = 360
    for ln in wrap(d, head, fh, W - 140):
        d.text((W / 2, y), ln, font=fh, fill=(255, 255, 255, 255), anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0, 230)); y += 90
    fi = ImageFont.truetype(BOLD, 62)
    y += 60
    for i, it in enumerate(LIST_ITEMS):
        ts = t0 + 0.5 + i * step
        if t < ts:
            break
        k = min(1, (t - ts) / 0.12)
        a = int(255 * k)
        tw = d.textlength(it, font=fi)
        x = (W - tw) / 2 + 40
        cx, cy = x - 60, y
        d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=(240, 200, 110, a), outline=(0, 0, 0, a), width=4)
        d.line([(cx - 14, cy), (cx - 3, cy + 12), (cx + 16, cy - 12)], fill=(30, 30, 50, a), width=8)
        d.text((x, y), it, font=fi, fill=(255, 255, 255, a), anchor='lm', stroke_width=7, stroke_fill=(0, 0, 0, int(230 * k)))
        y += 108


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if cur and d.textlength(t, font=f) > maxw:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


def caption(layer, text, y, size, t, t0, color=(255, 255, 255)):
    """Big centred caption that pops in fast (0.15 s), with a dark outline."""
    if t < t0:
        return
    d = ImageDraw.Draw(layer)
    k = min(1, (t - t0) / 0.15)
    sc = 1 + 0.12 * (1 - k)
    f = ImageFont.truetype(BOLD, int(size * sc))
    lines = wrap(d, text, ImageFont.truetype(BOLD, size), W - 140)
    lh = size * 1.18
    for i, ln in enumerate(lines):
        d.text((W / 2, y + i * lh), ln, font=f, fill=color + (int(255 * k),), anchor='mm',
               stroke_width=9, stroke_fill=(0, 0, 0, int(230 * k)))


def tag(layer, n):
    d = ImageDraw.Draw(layer)
    f = ImageFont.truetype(BOLD, 34)
    txt = f'WINDOW {n}/24'
    tw = d.textlength(txt, font=f)
    x1, y0 = W - 50, 70
    d.rounded_rectangle((x1 - tw - 40, y0, x1, y0 + 60), radius=30, fill=(180, 30, 40, 230))
    d.text((x1 - tw / 2 - 20, y0 + 31), txt, font=f, fill=(255, 255, 255, 255), anchor='mm')


def pill(layer, text, y, t, t0):
    if t < t0:
        return
    d = ImageDraw.Draw(layer)
    a = min(1, (t - t0) / 0.2)
    f = ImageFont.truetype(M.SEMI, 46)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 40, y, (W + tw) / 2 + 40, y + 80), radius=40, fill=(255, 255, 255, int(235 * a)))
    d.text((W / 2, y + 41), text, font=f, fill=(25, 30, 60, int(255 * a)), anchor='mm')


def build(n):
    m = dict(META[str(n)])
    fmt = FORMAT.get(n, 'D')
    if fmt == 'P':
        m['hook'], m['line2'] = POV[n]
    a = cv2.imread(f'{T3}/w{n:02d}_a.png'); b = cv2.imread(f'{T3}/w{n:02d}_b.png')
    book_path = BOOKS[n % 3]; book = cv2.imread(book_path)
    shots = [(a, 2.8, 1.00, 1.14, .5), (b, 2.6, 1.14, 1.02, .5), (book, 2.6, 1.00, 1.06, FOCUS[book_path])]
    starts = np.cumsum([0] + [s[1] for s in shots]); total = starts[-1]
    snow = M.Snow(n=110, seed=n)
    tmp = f'/tmp/brzi_{n}.mp4'
    out = f'/home/claude/noelle/video/nh_24w_w{n:02d}_d_1080x1920.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', tmp], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)):
        t = i / FPS
        k = min(int(np.searchsorted(starts, t, side='right') - 1), 2)
        img, dur, z0, z1, fx = shots[k]
        lt = t - starts[k]
        punch = 1 + 0.07 * max(0, 1 - lt / 0.2) if k > 0 else 1
        fr = M.frame_bg(img, lt / dur, z0 * punch, z1, 0, fx)
        if fmt == 'L' and k < 2:
            fr = (fr * 0.62).astype(np.uint8)
        elif k < 2:  # darken the middle band so the caption reads on any scene
            fr = (fr * BAND).astype(np.uint8)
        if k > 0 and lt < 2 / FPS:
            fr = cv2.addWeighted(fr, 0.7, np.full_like(fr, 255), 0.3, 0)
        pil = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert('RGBA')
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        snow.draw(ImageDraw.Draw(layer), t)
        if fmt == 'L' and k < 2:
            checklist(layer, LIST_HEAD[n % 5], t, 0.0)
        elif k == 0:
            caption(layer, m['hook'], 820, 104 if fmt == 'D' else 92, t, 0.0)
        elif k == 1:
            caption(layer, m['line2'], 820, 96 if fmt == 'D' else 88, t, starts[1] + 0.05)
        else:
            pill(layer, 'read it tonight · link in bio', 165 if book_path == BOOKS[1] else 200, t, starts[2] + 0.2)
        tag(layer, n)
        pil = Image.alpha_composite(pil, layer).convert('RGB')
        p.stdin.write(cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR).tobytes())
    p.stdin.close(); p.wait()
    mus, off = MUSIC[n % 3]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-ss', str(off), '-i', f'/home/claude/noelle/muzika/{mus}',
                    '-filter_complex', f'[1:a]atrim=0:{total},afade=t=out:st={total - 0.6}:d=0.6,loudnorm=I=-14:TP=-1.5[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', out], check=True)
    print(out, total)


def pin(n):
    m = META[str(n)]
    im = Image.open(f'{T3}/w{n:02d}_a.png').convert('RGB')
    PW, PH = 1000, 1500
    r = im.width / im.height
    if r > PW / PH:
        w = int(im.height * PW / PH); im = im.crop(((im.width - w) // 2, 0, (im.width + w) // 2, im.height))
    else:
        h = int(im.width * PH / PW); im = im.crop((0, (im.height - h) // 2, im.width, (im.height + h) // 2))
    im = im.resize((PW, PH), Image.LANCZOS).convert('RGBA')
    ov = Image.new('RGBA', (PW, PH)); d = ImageDraw.Draw(ov)
    for i in range(520):
        a = int(190 * (1 - i / 520)); d.line([(0, i), (PW, i)], fill=(8, 10, 25, a)); d.line([(0, PH - 1 - i), (PW, PH - 1 - i)], fill=(8, 10, 25, a))
    im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(BOLD, 74)
    y = 120
    for ln in wrap(d, m['hook'], f, PW - 120):
        d.text((PW / 2, y), ln, font=f, fill=(255, 255, 255), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0)); y += 88
    f2 = ImageFont.truetype(M.SEMI, 44)
    for ln in wrap(d, m['line2'], f2, PW - 140):
        d.text((PW / 2, y + 10), ln, font=f2, fill=(255, 236, 190), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0)); y += 56
    f3 = ImageFont.truetype(BOLD, 56)
    d.text((PW / 2, PH - 200), 'Twenty-Four Windows', font=f3, fill=(255, 236, 190), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    f4 = ImageFont.truetype(M.SEMI, 38)
    d.text((PW / 2, PH - 130), 'Noelle Hartley · clean Christmas romance', font=f4, fill=(255, 255, 255), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    out = f'/home/claude/noelle/video/nh_24w_pin_w{n:02d}_v2_1000x1500.jpg'
    im.convert('RGB').save(out, quality=90)
    return out


if __name__ == '__main__':
    mode = sys.argv[1]
    for x in sys.argv[2:]:
        (pin if mode == 'pin' else build)(int(x))
