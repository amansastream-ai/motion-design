"""Teaser « Police nationale vs TikTok » 30 s — 16:9 + carré 300×300.
Run: pytools/bin/python tools/render_teaser_pt.py
"""
import os
import sys
import numpy as np
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FDIR = os.path.join(ROOT, 'assets', 'fonts')
Oswald = lambda s: ImageFont.truetype(os.path.join(FDIR, 'Oswald-700.ttf'), s)
Inter = lambda s, b=False: ImageFont.truetype(
    os.path.join(FDIR, 'Inter-600.ttf' if b else 'Inter-400.ttf'), s)

FPS = 24
DUR = 30.0

C_BG = (7, 13, 22)
C_TXT = (238, 242, 248)
C_MUT = (148, 162, 178)
C_GOLD = (232, 178, 42)
C_STEEL = (110, 160, 220)
C_RED = (214, 64, 48)

_LOGO_CACHE = {}

def logo(size):
    if size not in _LOGO_CACHE:
        lg = Image.open(os.path.join(ROOT, 'assets', 'logo-sngal.png')).convert('RGBA')
        _LOGO_CACHE[size] = lg.resize((size, size), Image.LANCZOS)
    return _LOGO_CACHE[size]

def P(v, a, b):
    return max(0.0, min(1.0, (v - a) / (b - a))) if a != b else 1.0

def ease(p):
    return 1 - (1 - p) ** 3

def textw_neq(s, f):
    return int(f.getbbox(s)[2])

def cover(img, w, h):
    im = img.convert('RGB')
    sw, sh = im.size
    scale = max(w / sw, h / sh)
    nw, nh = int(sw * scale + 0.5), int(sh * scale + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = (nw - w) // 2
    y = int((nh - h) * 0.38)
    return im.crop((x, y, x + w, y + h))

def kb_src(path, w, h, cx=0.5, cy=0.42):
    im = Image.open(path).convert('RGB')
    if im.width < w * 0.62 or im.height < h * 0.62:
        plate = cover(im, w, h).filter(ImageFilter.GaussianBlur(22))
        plate = Image.blend(plate, Image.new('RGB', (w, h), C_BG), 0.30)
        sw, sh = im.size
        scale = min(w * 0.88 / sw, h * 0.88 / sh)
        nw, nh = int(sw * scale), int(sh * scale)
        plate.paste(im.resize((nw, nh), Image.LANCZOS), (int((w - nw) * cx), int((h - nh) * cy)))
        return plate
    return cover(im, w, h)

def dim(img, x, y, w, h, a=120):
    ov = Image.new('RGBA', (w, h), (0, 0, 0, a))
    img.paste(ov, (x, y), ov)

def vignette(img, x, y, w, h):
    ov = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(26):
        d.rectangle([i * 2, i * 2, w - i * 2, h - i * 2], outline=(0, 0, 0, int(1 + i * 0.7)))
    img.paste(ov, (x, y), ov)

class Canvas:
    def __init__(self, W, H):
        self.W, self.H = W, H

    def bg(self, img_path):
        img = kb_src(os.path.join(ROOT, img_path), self.W, self.H)
        img = img.filter(ImageFilter.GaussianBlur(2))
        dim(img, 0, 0, self.W, self.H, 148)
        vignette(img, 0, 0, self.W, self.H)
        return img

    def brand(self, img):
        d = ImageDraw.Draw(img, 'RGBA')
        lg = logo(56)
        img.paste(lg, (28, 22), lg)
        d.text((96, 32), 'SNGAL INFOS', font=Oswald(34), fill=(242, 246, 252), anchor='lm')
        d.rectangle([28, self.H - 78, self.W - 28, self.H - 74], fill=C_RED + (255,))
        d.text((28, self.H - 46), 'LE JOURNAL · DAKAR', font=Inter(19, True), fill=C_MUT, anchor='lm')
        d.text((self.W - 28, self.H - 46), '2 DÉC 2026', font=Inter(19, True), fill=C_MUT, anchor='rm')
        return img

    def word_card(self, img, t, t0, t1, big, big2, accent, sub=None):
        d = ImageDraw.Draw(img, 'RGBA')
        a = ease(P(t, t0, t0 + 0.28))
        if a <= 0:
            return img
        cy = self.H * 0.42
        size = int(self.W * 0.085) if self.W > 500 else int(self.W * 0.11)
        f = Oswald(size)
        while (textw_neq(big, f) > self.W - 90 or (big2 and textw_neq(big2, f) > self.W - 90)) and size > 22:
            size -= 2
            f = Oswald(size)
        d.text((self.W / 2 + (1 - a) * 24, cy - size * 0.55), big, font=f,
               fill=C_TXT, anchor='lm', stroke_width=2, stroke_fill=(0, 0, 0))
        if big2:
            d.text((self.W / 2 + (1 - a) * 24, cy + size * 0.55), big2, font=f,
                   fill=accent, anchor='lm', stroke_width=2, stroke_fill=(0, 0, 0))
        bar = Image.new('RGBA', (int((self.W - 120) * a), 6), accent + (255,))
        img.paste(bar, (60, int(cy + size * 1.5)), bar)
        if sub:
            d.text((self.W / 2, int(cy + size * 2.0)), sub, font=Inter(int(self.W * 0.026) if self.W > 500 else 22),
                   fill=C_TXT, anchor='mm')
        return img

    def label_card(self, img, t, t0, t1, line1, line2, accent):
        d = ImageDraw.Draw(img, 'RGBA')
        a = ease(P(t, t0, t0 + 0.3))
        if a <= 0:
            return img
        y = self.H * 0.30
        d.rectangle([60, y - 12, 66, y + int(self.H * 0.22)], fill=accent + (255,))
        f1 = Oswald(int(self.W * 0.055) if self.W > 500 else 40)
        while textw_neq(line1, f1) > self.W - 160 and f1.size > 18:
            f1 = Oswald(f1.size - 2)
        d.text((90 + (1 - a) * 22, y), line1, font=f1, fill=C_TXT, anchor='lm',
               stroke_width=2, stroke_fill=(0, 0, 0))
        f2 = Oswald(int(self.W * 0.055) if self.W > 500 else 40)
        while textw_neq(line2, f2) > self.W - 160 and f2.size > 18:
            f2 = Oswald(f2.size - 2)
        d.text((90 + (1 - a) * 22, y + int(self.H * 0.10)), line2, font=f2,
               fill=accent, anchor='lm', stroke_width=2, stroke_fill=(0, 0, 0))
        return img

    def end_card(self, img, t, t0):
        d = ImageDraw.Draw(img, 'RGBA')
        a = ease(P(t, t0, t0 + 0.3))
        d.text((self.W / 2, self.H * 0.36), 'LA SUITE', font=Oswald(int(self.W * 0.07) if self.W > 500 else 52),
               fill=C_TXT, anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0))
        d.text((self.W / 2, self.H * 0.46), 'DANS NOTRE REPORTAGE', font=Oswald(int(self.W * 0.07) if self.W > 500 else 52),
               fill=C_GOLD, anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0))
        lg = logo(int(self.W * 0.14) if self.W > 500 else 84)
        img.paste(lg, (int(self.W / 2 - lg.size[0] * 1.6), int(self.H * 0.56)), lg)
        d.text((int(self.W / 2 + lg.size[0] * 0.4), int(self.H * 0.56 + lg.size[1] / 2)),
               'SNGAL INFOS', font=Oswald(int(self.W * 0.05) if self.W > 500 else 38),
               fill=C_GOLD, anchor='lm')
        d.text((self.W / 2, self.H * 0.72), 'Source : L\'Observateur · SeneNews',
               font=Inter(int(self.W * 0.022) if self.W > 500 else 18), fill=C_MUT, anchor='mm')
        return img

IMG_A = 'image-search/pt-tiktok-afrique.jpg'
IMG_B = 'image-search/pt-police.jpg'
IMG_C = 'image-search/pg-yoff-quai.jpg'
IMG_D = 'image-search/pg-mer-secours.jpg'

def frame(W, H, t):
    c = Canvas(W, H)
    if t < 5.0:
        img = c.bg(IMG_A)
    elif t < 10.5:
        img = c.bg(IMG_B)
    elif t < 15.0:
        img = c.bg(IMG_B)
    elif t < 24.0:
        img = c.bg(IMG_C)
    else:
        img = c.bg(IMG_D)
    if t < 5.0:
        img = c.word_card(img, t, 0, 5.0, 'LA POLICE', 'SAISIT TIKTOK', C_RED,
                          'Contenus incriminés : retrait exigé')
    elif t < 10.5:
        img = c.word_card(img, t, 5.0, 10.5, 'SAISINE', 'OFFICIELLE', C_GOLD,
                          'Ce lundi 30 novembre')
    elif t < 15.0:
        img = c.word_card(img, t, 10.5, 15.0, 'RETRAIT', 'IMMÉDIAT EXIGÉ', C_RED,
                          'Détection · signalement')
    elif t < 24.0:
        if t < 20.0:
            img = c.label_card(img, t, 15.0, 20.0, 'PROTÉGER', 'LA JEUNESSE', C_STEEL)
        else:
            img = c.label_card(img, t, 20.0, 24.0, 'LA RÉACTION DE', 'TIKTOK ?', C_GOLD)
    else:
        img = c.end_card(img, t, 24.0)
    return c.brand(img)

def render(W, H, out):
    tmp = out + '.tmp.mp4'
    proc = imageio_ffmpeg.write_frames(
        tmp, (W, H), pix_fmt_in='rgb24', fps=FPS, codec='libx264', quality=None,
        macro_block_size=1, ffmpeg_log_level='error',
        output_params=['-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p'])
    proc.send(None)
    n = int(DUR * FPS)
    for fi in range(n):
        proc.send(np.asarray(frame(W, H, fi / FPS), dtype=np.uint8))
    proc.close()
    import subprocess
    subprocess.run([FFMPEG, '-y', '-i', tmp, '-i', os.path.join(ROOT, 'audio', 'pt-teaser-master.wav'),
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ac', '2',
                    '-map', '0:v:0', '-map', '1:a:0', out],
                   capture_output=True, check=True)
    os.unlink(tmp)
    print('wrote', out)

if __name__ == '__main__':
    render(1280, 720, os.path.join(ROOT, 'videos', 'teaser-police-tiktok-16x9.mp4'))
    render(300, 300, os.path.join(ROOT, 'videos', 'teaser-police-tiktok-300x300.mp4'))
