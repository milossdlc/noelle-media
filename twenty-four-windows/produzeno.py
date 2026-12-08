"""Extension 12.-24.12. (US dates): one video + one pin per day, 0 credits.
Free promo 12.-14.12. gets a FREE tag and free hooks; afterwards a Christmas countdown tag.
Usage: python3 produzeno.py vid 12 13 ... | pin 12 13 ..."""
import sys, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import moderni as M
import brzi as B
import svetli_pin as S

W, H, FPS = B.W, B.H, B.FPS
T3 = B.T3

# day -> (format, hook, line2 / list head, scene A, scene B, pill)
PLAN = {
    12: ('D', "This Christmas romance is FREE on Kindle right now.", "Grumpy carpenter. Sunshine librarian. A secret from 1962.", 'w10_b', 'w13_a', 'FREE until Dec 14 · link in bio'),
    13: ('P', "POV: your next Christmas read is free this weekend.", "Cozy, clean, snowy Vermont. Free until Monday.", 'w12_b', 'w16_a', 'FREE until Dec 14 · link in bio'),
    14: ('D', "LAST DAY: this cozy Christmas romance is FREE.", "Free on Kindle until midnight. Then it's gone.", 'w15_b', 'w19_a', 'FREE today only · link in bio'),
    15: ('D', "He doesn't do Christmas. She runs the town advent.", "Guess who ends up hanging the lights.", 'w08_b', 'w11_a', 'read it tonight · link in bio'),
    16: ('L', "Read this before Christmas if you love:", None, 'w17_b', 'w14_a', 'read it tonight · link in bio'),
    17: ('D', "She has 24 days in his town.", "He has one window he won't light.", 'w09_b', 'w20_a', 'read it tonight · link in bio'),
    18: ('P', "POV: a 1962 postcard falls out of an old book.", "And it's signed only \"J.\"", 'w11_b', 'w22_a', 'read it tonight · link in bio'),
    19: ('D', "One week to Christmas. One window still dark.", "Clean, cozy, happy ending guaranteed.", 'w18_b', 'w07_a', 'read it this weekend · link in bio'),
    20: ('L', "Your Sunday cozy read if you love:", None, 'w21_b', 'w16_b', 'read it tonight · link in bio'),
    21: ('D', "A small town. 24 windows. One secret from 1962.", "The coziest Christmas read of the year.", 'w13_b', 'w23_a', 'read it tonight · link in bio'),
    22: ('P', "POV: 3 days to Christmas and you need a cozy read.", "Clean, sweet and set in snowy Vermont.", 'w19_b', 'w24_a', 'read it tonight · link in bio'),
    23: ('L', "Christmas Eve Eve reading list:", None, 'w22_b', 'w20_b', 'read it tonight · link in bio'),
    24: ('D', "Christmas Eve read: the whole town lights the last window.", "Grab a blanket and a cocoa.", 'w23_b', 'w24_b', 'Merry Christmas · link in bio'),
}


def tag_text(day):
    if day <= 14:
        return 'FREE ON KINDLE'
    if day == 24:
        return 'CHRISTMAS EVE'
    return f'{25 - day} DAYS TO CHRISTMAS'


def tag(layer, day):
    d = ImageDraw.Draw(layer)
    f = ImageFont.truetype(B.BOLD, 34)
    txt = tag_text(day)
    tw = d.textlength(txt, font=f)
    x1, y0 = W - 50, 70
    fill = (30, 140, 70, 235) if day <= 14 else (180, 30, 40, 230)
    d.rounded_rectangle((x1 - tw - 40, y0, x1, y0 + 60), radius=30, fill=fill)
    d.text((x1 - tw / 2 - 20, y0 + 31), txt, font=f, fill=(255, 255, 255, 255), anchor='mm')


def vid(day):
    fmt, hook, line2, sa, sb, pilltxt = PLAN[day]
    a = cv2.imread(f'{T3}/{sa}.png'); b = cv2.imread(f'{T3}/{sb}.png')
    book_path = B.BOOKS[(day + 1) % 3]; book = cv2.imread(book_path)
    shots = [(a, 2.8, 1.00, 1.14, .5), (b, 2.6, 1.14, 1.02, .5), (book, 2.6, 1.00, 1.06, B.FOCUS[book_path])]
    starts = np.cumsum([0] + [s[1] for s in shots]); total = starts[-1]
    snow = M.Snow(n=110, seed=100 + day)
    tmp = f'/tmp/prod_{day}.mp4'
    out = f'/home/claude/noelle/video/nh_24w_x{day:02d}_1080x1920.mp4'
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
        elif k < 2:
            fr = (fr * B.BAND).astype(np.uint8)
        if k > 0 and lt < 2 / FPS:
            fr = cv2.addWeighted(fr, 0.7, np.full_like(fr, 255), 0.3, 0)
        pil = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert('RGBA')
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        snow.draw(ImageDraw.Draw(layer), t)
        if fmt == 'L' and k < 2:
            B.checklist(layer, hook, t, 0.0)
        elif k == 0:
            B.caption(layer, hook, 820, 100 if fmt == 'D' else 90, t, 0.0)
        elif k == 1:
            B.caption(layer, line2, 820, 92 if fmt == 'D' else 86, t, starts[1] + 0.05)
        else:
            B.pill(layer, pilltxt, 165 if book_path == B.BOOKS[1] else 200, t, starts[2] + 0.2)
        tag(layer, day)
        pil = Image.alpha_composite(pil, layer).convert('RGB')
        p.stdin.write(cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR).tobytes())
    p.stdin.close(); p.wait()
    mus, off = B.MUSIC[(day + 1) % 3]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-ss', str(off + 3), '-i', f'/home/claude/noelle/muzika/{mus}',
                    '-filter_complex', f'[1:a]atrim=0:{total},afade=t=out:st={total - 0.6}:d=0.6,loudnorm=I=-14:TP=-1.5[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', out], check=True)
    print(out)


PIN_TITLES = {
    12: "FREE Christmas Romance on Kindle This Weekend",
    13: "Free Kindle Christmas Romance: Clean and Cozy",
    14: "Last Day FREE: Cozy Small-Town Christmas Romance",
    15: "Grumpy x Sunshine Christmas Romance to Read Now",
    16: "Christmas Books to Read Before December 25",
    17: "Books That Feel Like a Hallmark Christmas Movie",
    18: "Christmas Romance with a Secret from 1962",
    19: "Clean Christmas Romance Books (No Spice)",
    20: "Cozy Christmas Books for a Snowy Weekend",
    21: "Small-Town Christmas Romance Set in Vermont",
    22: "Last-Minute Christmas Read: Sweet and Clean",
    23: "Christmas Eve Reading List: Cozy Romance",
    24: "Christmas Eve Book: Clean Small-Town Romance",
}


def pin(day):
    title = PIN_TITLES[day]
    img_path = B.BOOKS[day % 3] if day % 2 == 0 else f'{T3}/{PLAN[day][3]}.png'
    pinim = Image.new('RGB', (S.PW, S.PH), S.CREAM)
    d = ImageDraw.Draw(pinim)
    band = 470
    f = ImageFont.truetype(S.BOLD, 66)
    lines = S.wrap(d, title, f, S.PW - 110)
    lh = 80
    y = (band - 70 - len(lines) * lh) / 2 + lh / 2
    for ln in lines:
        d.text((S.PW / 2, y), ln, font=f, fill=S.INK, anchor='mm'); y += lh
    fs = ImageFont.truetype(S.SEMI, 34)
    d.text((S.PW / 2, band - 55), 'TWENTY-FOUR WINDOWS  ·  NOELLE HARTLEY', font=fs, fill=S.RED, anchor='mm')
    photo = S.cover_fit(Image.open(img_path).convert('RGB'), S.PW - 60, S.PH - band - 30)
    mask = Image.new('L', photo.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, photo.width, photo.height), radius=36, fill=255)
    pinim.paste(photo, (30, band), mask)
    if day <= 14:  # green FREE badge on the photo
        bd = ImageDraw.Draw(pinim)
        fb = ImageFont.truetype(S.BOLD, 48)
        txt = 'FREE ON KINDLE' if day < 14 else 'LAST DAY FREE'
        tw = bd.textlength(txt, font=fb)
        bd.rounded_rectangle(((S.PW - tw) / 2 - 40, band + 30, (S.PW + tw) / 2 + 40, band + 120), radius=45, fill=(30, 140, 70))
        bd.text((S.PW / 2, band + 76), txt, font=fb, fill=(255, 255, 255), anchor='mm')
    out = f'/home/claude/noelle/video/nh_24w_pin_x{day:02d}_1000x1500.jpg'
    pinim.save(out, quality=90)
    print(out)


if __name__ == '__main__':
    fn = pin if sys.argv[1] == 'pin' else vid
    for x in sys.argv[2:]:
        fn(int(x))
