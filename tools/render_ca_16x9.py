"""« CAF Awards 2026 : le Sénégal lésé ? » — reportage 16:9 (3:00) + débat.
Hook bombe en ouverture (rétention) · SNGAL INFOS · Source : Afrik+1.
Run: pytools/bin/python tools/render_ca_16x9.py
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

W, H, FPS = 1280, 720, 24
DUR = 180.0

C_BG = (7, 13, 22)
C_PANEL = (15, 23, 34)
C_PANEL2 = (23, 33, 46)
C_LINE = (28, 41, 56)
C_TXT = (232, 238, 246)
C_MUT = (138, 154, 172)
C_WARM = (232, 92, 42)
C_GOLD = (232, 178, 42)
C_TEAL = (42, 184, 162)
C_STEEL = (110, 160, 220)
C_RED = (214, 64, 48)

SEGS = [
    ('intro',  0.0,  21.5),   # ca-1 @0.15 (18.16) HOOK bombe + plateau
    ('p1',    21.5,  36.8),   # ca-2 @21.65 (11.90) Hakimi
    ('p2',    36.8,  54.9),   # ca-3 @36.95 (14.76) palmarès
    ('p3',    54.9,  71.4),   # ca-4 @55.05 (13.13) chronologie
    ('p4',    71.4,  83.1),   # ca-5 @71.55 (8.31) calendrier
    ('p5',    83.1,  99.15),  # ca-6 @83.25 (12.67) Bounou/Mendy
    ('p6',    99.15, 116.6),  # ca-7 @99.3 (14.04) Sarr
    ('p7',   116.6, 132.3),   # ca-8 @116.75 (12.33) réactions
    ('p8',   132.3, 143.8),   # ca-9 @132.45 (8.10) Mané/votes
    ('debate', 143.8, 168.0), # ca-10 @143.95 (8.92) + tableau
    ('outro', 168.0, 180.0),
]
SRC_LINE = "Source : Afrik+1 · CAF Awards — Lagos, 2 décembre 2026"

PLATS = {
    'intro': (18.45, 'LA BOMBE DE LAGOS',
              ['Champion d\'Afrique... bredouille', 'Le Maroc rafla les grands trophées',
               'La date du vote change tout'], C_RED),
    'p1': (33.7, 'LE SACRE',
           ['Hakimi : 2e titre consécutif', 'Devance Mané et Pape Gueye',
            'Une finale à cinq'], C_GOLD),
    'p2': (51.85, 'LE MAROC TOUT ENTIER',
           ['Bounou devant Mendy', 'Ouahbi devant Pape Thiaw',
            'Zéro trophée majeur pour le Sénégal'], C_STEEL),
    'p3': (68.3, 'LA CHRONOLOGIE',
           ['Vote clos le 20 novembre', 'TAS rétablit le Sénégal le 24',
            'Les bulletins étaient scellés'], C_RED),
    'p4': (80.0, 'LE CALENDRIER',
           ['Cérémonie avancée : 7 → 2 décembre', 'Aucune image du sacre sénégalais',
            'La soirée de Lagos'], C_WARM),
    'p5': (96.05, 'LES CHOIX QUI DÉBATTENT',
           ['Bounou : 3e sacre', 'Mendy : CAN + Ligue des champions Asie',
            'Ouahbi arrivé après la CAN'], C_STEEL),
    'p6': (113.5, 'LE CAS ISMAÏLA SARR',
           ['Sorti du top 5', 'Conference League + 4 buts en Coupe du monde',
            'Kamara réclame les votes'], C_GOLD),
    'p7': (129.2, 'LES RÉACTIONS',
           ['« Mascarade » — la presse', 'Sani Malang dénonce',
            'FSF : « Pas besoin de légende »'], C_WARM),
    'p8': (140.7, 'EN SUSPENS',
           ['Un prix d\'excellence à Mané', 'Votes détaillés non publiés',
            'La transparence en question'], C_TEAL),
}

_LOGO_CACHE = {}

def logo(size):
    if size not in _LOGO_CACHE:
        lg = Image.open(os.path.join(ROOT, 'assets', 'logo-sngal.png')).convert('RGBA')
        _LOGO_CACHE[size] = lg.resize((size, size), Image.LANCZOS)
    return _LOGO_CACHE[size]

def seg_at(t):
    for i, (k, t0, t1) in enumerate(SEGS):
        if t0 <= t < t1:
            return i, k, t0, t1
    return len(SEGS) - 1, SEGS[-1][0], SEGS[-1][1], SEGS[-1][2]

def P(v, a, b):
    return max(0.0, min(1.0, (v - a) / (b - a))) if a != b else 1.0

def ease(p):
    return 1 - (1 - p) ** 3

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
    if im.width < w * 0.68 or im.height < h * 0.68:
        plate = cover(im, w, h).filter(ImageFilter.GaussianBlur(22))
        plate = Image.blend(plate, Image.new('RGB', (w, h), C_BG), 0.32)
        sw, sh = im.size
        scale = min(w * 0.84 / sw, h * 0.84 / sh)
        nw, nh = int(sw * scale), int(sh * scale)
        plate.paste(im.resize((nw, nh), Image.LANCZOS), (int((w - nw) * cx), int((h - nh) * cy)))
        return plate
    return cover(im, w, h)

def text(d, xy, s, f, fill, anchor=None, stroke=0):
    d.text(xy, s, font=f, fill=fill, anchor=anchor,
           stroke_width=stroke, stroke_fill=(0, 0, 0) if stroke else None)

def textw(s, f):
    return f.getbbox(s)[2]

def vsplit_bg(drift=0.0):
    img = Image.new('RGB', (W, H), C_BG)
    img.paste(Image.new('RGB', (W, H), (10, 18, 28)), (W // 2, 0))
    d = ImageDraw.Draw(img)
    for y in range(0, H, 26):
        a = 6 + int(5 * np.sin(2 * np.pi * (y / 240 + drift)))
        d.line([(W // 2, y), (W // 2, y + 12)], fill=(a + 20, a + 32, a + 48), width=2)
    return img

def blend_to_bg(base):
    grad = Image.new('RGB', (W, H))
    gd = ImageDraw.Draw(grad)
    for y in range(0, H, 2):
        k = y / H
        gd.rectangle([0, y, W, y + 2], fill=(int(6 + 10 * k), int(12 + 12 * k), int(20 + 14 * k)))
    return Image.blend(base, grad, 0.45)

def dim(img, x, y, w, h, a=120):
    ov = Image.new('RGBA', (w, h), (0, 0, 0, a))
    img.paste(ov, (x, y), ov)

def vignette(img, x, y, w, h):
    ov = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(26):
        d.rectangle([i * 2, i * 2, w - i * 2, h - i * 2], outline=(0, 0, 0, int(1 + i * 0.7)))
    img.paste(ov, (x, y), ov)

def header_bar(img):
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 0, W, 60], fill=(9, 15, 24, 225))
    d.line([(0, 60), (W, 60)], fill=C_LINE + (255,), width=2)
    d.rectangle([0, 0, 8, 60], fill=C_RED + (255,))
    lg = logo(44)
    img.paste(lg, (18, 8), lg)
    text(d, (72, 10), 'SNGAL INFOS', Oswald(30), (242, 246, 252), anchor='lm')
    d.rectangle([262, 12, 426, 48], fill=(178, 32, 22, 235))
    text(d, (344, 31), 'LE JOURNAL', Inter(18, True), (255, 232, 226), anchor='mm')
    text(d, (W - 26, 31), 'DAKAR · 2 DÉC 2026', Inter(19, True), C_MUT, anchor='rm')

def ticker(img, t):
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, H - 52, W, H], fill=(8, 13, 21, 235))
    d.line([(0, H - 52), (W, H - 52)], fill=C_RED + (255,), width=3)
    cycle = '     ·     '.join([
        'CAF AWARDS 2026 : HAKIMI RECONDUIT, LE MAROC DOMINE LE PALMARÈS À LAGOS',
        'LE SÉNÉGAL, CHAMPION D\'AFRIQUE, SANS TROPHÉE MAJEUR',
        'VOTE CLOS LE 20 NOVEMBRE · TAS LE 24 · CÉRÉMONIE AVANCÉE AU 2 DÉCEMBRE',
        'SOURCE : AFRIK+1 · LES VOTES DÉTAILLÉS NE SONT PAS PUBLIÉS',
    ]) + '     ·     '
    f = Inter(19)
    sp = textw(cycle, f)
    off = int((t * 75) % sp)
    y = H - 26
    text(d, (-off, y), cycle, f, (214, 224, 236), anchor='lm')
    text(d, (-off + sp, y), cycle, f, (214, 224, 236), anchor='lm')

def lower_third(img, kicker, headline, sub, verdict, accent, appear, caveat=None):
    d = ImageDraw.Draw(img, 'RGBA')
    y0 = 480
    h = 220
    ph = int(ease(P(appear, 0, 0.22)) * h)
    if ph > 2:
        panel = Image.new('RGBA', (W, ph), (10, 16, 26, 238))
        img.paste(panel, (0, y0), panel)
        d.line([(0, y0), (W, y0)], fill=accent + (200,), width=3)
    k1 = ease(P(appear, 0.08, 0.26))
    if k1 > 0:
        text(d, (40, y0 + 22 + (1 - k1) * 14), kicker, Inter(19, True), accent, anchor='lm')
        text(d, (W - 40, y0 + 22 + (1 - k1) * 14), 'SNGAL INFOS · SPORT', Inter(17, True), C_MUT, anchor='rm')
    k2 = ease(P(appear, 0.14, 0.34))
    if k2 > 0:
        size = 44
        f = Oswald(size)
        while textw(headline, f) > W - 90 and size > 28:
            size -= 2
            f = Oswald(size)
        text(d, (40, y0 + 78 + (1 - k2) * 22), headline, f, C_TXT, stroke=2)
    k3 = ease(P(appear, 0.26, 0.5))
    if k3 > 0 and sub:
        text(d, (40, y0 + 142 + (1 - k3) * 16), sub, Inter(21), C_MUT)
    if k3 > 0 and caveat:
        text(d, (40, y0 + 172), caveat, Inter(15), C_GOLD)
    k4 = ease(P(appear, 0.34, 0.6))
    if k4 > 0:
        fw = textw(verdict, Oswald(26)) + 44
        x = int(W - 40 - fw + (1 - k4) * 30)
        badge = Image.new('RGBA', (fw, 52), accent + (int(235 * k4),))
        img.paste(badge, (x, y0 + 128), badge)
        d2 = ImageDraw.Draw(img, 'RGBA')
        text(d2, (x + fw / 2, y0 + 155), verdict, Oswald(26), (12, 16, 24), anchor='mm')

def plateau(img, t, spec):
    if spec is None:
        return
    t0, title, lines, accent = spec
    a = ease(P(t, t0, t0 + 0.45))
    if a <= 0:
        return
    d = ImageDraw.Draw(img, 'RGBA')
    x0, y0, x1, y1 = 220, 132, 1060, 452
    card = Image.new('RGBA', (x1 - x0, y1 - y0), (11, 18, 29, int(238 * a)))
    img.paste(card, (x0, y0), card)
    d.rectangle([x0, y0, x1, y1], outline=C_LINE + (int(255 * a),), width=2)
    d.rectangle([x0, y0, x0 + 8, y1], fill=accent + (int(255 * a),))
    at = ease(P(t, t0 + 0.1, t0 + 0.6))
    if at > 0:
        text(d, (x0 + 40, y0 + 52), title, Oswald(42), accent, anchor='lm')
        bar = Image.new('RGBA', (int(560 * at), 5), accent + (255,))
        img.paste(bar, (x0 + 40, y0 + 88), bar)
    for i, line in enumerate(lines):
        al = ease(P(t, t0 + 0.55 + i * 0.4, t0 + 1.05 + i * 0.4))
        if al > 0:
            text(d, (x0 + 40 + (1 - al) * 26, y0 + 130 + i * 52), line, Inter(26),
                 C_TXT if al > 0.85 else C_MUT)
            d.ellipse([x0 + 22, y0 + 138 + i * 52, x0 + 34, y0 + 150 + i * 52],
                      fill=accent + (int(255 * al),))

def intro_scene(t):
    img = kb_src(os.path.join(ROOT, 'image-search/s-lection-s-n-gal-championne-can-2025-c--1.jpg'), W, H)
    img = blend_to_bg(img)
    dim(img, 0, 0, W, H, 132)
    vignette(img, 0, 0, W, H)
    d = ImageDraw.Draw(img, 'RGBA')
    text(d, (64, 104), 'CAF AWARDS 2026 · LAGOS · 2 DÉCEMBRE', Inter(20, True), C_GOLD, stroke=2)
    for i, line in enumerate(['CHAMPION', "D'AFRIQUE...", 'ET BREDOUILLE']):
        off = int((1 - ease(P(t, 0.1 + i * 0.1, 0.55 + i * 0.1))) * 30)
        col = C_TXT if i < 2 else C_RED
        text(d, (64 + off, 148 + i * 68), line, Oswald(66), col, stroke=2)
    p = ease(P(t, 0.7, 1.2))
    if p > 0:
        bar = Image.new('RGBA', (int(560 * p), 6), C_RED + (255,))
        img.paste(bar, (64, 384), bar)
        text(d, (64, 410), 'Le Maroc a raflé les grands trophées. La date du vote change tout.',
             Inter(21), C_TXT, stroke=2)
    rt = ease(P(t, 1.2, 1.8))
    if rt > 0:
        bw = textw('LA DATE QUI CHANGE TOUT · ON VOUS TOUT DIT', Inter(18, True)) + 36
        band = Image.new('RGBA', (int(bw * rt), 42), (198, 152, 22, 235))
        img.paste(band, (64, 442), band)
        if rt > 0.7:
            text(d, (64 + 18, 463), 'LA DATE QUI CHANGE TOUT · ON VOUS TOUT DIT', Inter(18, True),
                 (28, 20, 4), anchor='lm')
    lower_third(img, 'SPORT · CAF AWARDS 2026', 'LE SÉNÉGAL LÉSÉ AU PROFIT DU MAROC ?',
                'Palmarès, chronologie et réactions', 'LA BOMBE', C_RED,
                P(t, 0.9, 1.5), "Source : Afrik+1")
    plateau(img, t, PLATS['intro'])
    header_bar(img)
    ticker(img, t)
    return img

def point_scene(kind, t, t0):
    appear = P(t - t0, 0.02, 0.3)
    drift = t / 30
    img = vsplit_bg(drift)

    def insert_image(side, path, a=135, cy=0.42):
        x, w = (0, W // 2) if side == 'l' else (W // 2, W // 2)
        if path and os.path.exists(path):
            patch = kb_src(path, w, H, cy=cy)
        else:
            patch = vsplit_bg(drift)
        dim(patch, 0, 0, w, H, a)
        img.paste(patch, (x, 0))

    SG = 'image-search/s-lection-s-n-gal-championne-can-2025-c--1.jpg'
    H1 = 'image-search/caf-awards-2026-hakimi-troph-e-joueur-af-5.jpg'
    H2 = 'image-search/caf-awards-2026-hakimi-troph-e-joueur-af-4.webp'
    imgs = {
        'p1': (H1, H2), 'p2': (H2, H1), 'p3': (H2, SG), 'p4': (H2, SG),
        'p5': (H1, H2), 'p6': (SG, H1), 'p7': (SG, H2), 'p8': (H2, SG),
    }
    lpath, rpath = imgs[kind]
    insert_image('l', lpath, a=140)
    insert_image('r', rpath, a=112, cy=0.3)

    d = ImageDraw.Draw(img, 'RGBA')
    seam = int(ease(P(t - t0, 0, 0.25)) * H)
    if seam > 2:
        d.line([(W // 2, H // 2 - seam // 2), (W // 2, H // 2 + seam // 2)], fill=C_STEEL + (170,), width=3)

    i = int(kind[1])
    circle = int(ease(P(t - t0, 0, 0.2)) * 34)
    if circle > 2:
        d.ellipse([64 - 4, 112 - 4, 64 + circle * 2 + 4, 112 + circle * 2 + 4],
                  outline=C_GOLD + (255,), width=2)
        if circle >= 33:
            text(d, (64 + 34, 112 + 34), f'{i:02d}', Oswald(40), C_GOLD, anchor='mm')

    badges = {
        'p1': ('POINT 01 · LE SACRE', 'HAKIMI CONFIRME', '2e Ballon d\'Or africain consécutif', 'HAKIMI', C_GOLD, None),
        'p2': ('POINT 02 · LE PALMARÈS', 'LE MAROC TOUT ENTIER', 'Bounou · Ouahbi · sélection marocaine', 'PALMARÈS', C_STEEL, None),
        'p3': ('POINT 03 · LA RÉVÉLATION', 'LA CHRONOLOGIE', 'Le vote avant le verdict du TAS', 'LA BOMBE', C_RED, None),
        'p4': ('POINT 04 · LES DÉTAILS', 'LE CALENDRIER AVANCÉ', 'Cérémonie ramenée au 2 décembre', 'CALENDRIER', C_WARM, None),
        'p5': ('POINT 05 · LES CHOIX', 'BOUNOU DEVANT MENDY', 'Les trophées qui font débat', 'POLÉMIQUE', C_STEEL, None),
        'p6': ('POINT 06 · L\'INJUSTICE', 'LE CAS ISMAÏLA SARR', 'Sorti du top 5 malgré sa saison', 'SARR', C_GOLD, None),
        'p7': ('POINT 07 · LES RÉACTIONS', '« MASCARADE »', 'La presse sénégalaise réagit', 'RÉACTIONS', C_WARM, None),
        'p8': ('POINT 08 · EN SUSPENS', 'LA TRANSPARENCE', 'Les votes détaillés non publiés', 'QUESTIONS', C_TEAL, None),
    }
    kicker, headline, sub, verdict, accent, caveat = badges[kind]
    lower_third(img, kicker, headline, sub, verdict, accent, appear, caveat)
    plateau(img, t, PLATS.get(kind))
    header_bar(img)
    ticker(img, t)
    return img

def debate_scene(t, t0):
    img = vsplit_bg(t / 26)
    d = ImageDraw.Draw(img, 'RGBA')
    card = Image.new('RGBA', (W, 570), (11, 18, 29, 218))
    img.paste(card, (0, 76), card)

    def panel(x, w, name, role, side, appear):
        ph = int(ease(appear) * 290)
        if ph < 2:
            return
        panel_img = Image.new('RGBA', (w, ph), C_PANEL + (255,))
        img.paste(panel_img, (x, 150))
        d.rectangle([x, 150, x + w - 1, 150 + ph - 1], outline=C_LINE + (255,), width=2)
        head = Image.new('RGBA', (w, 44), (side + (255,)))
        img.paste(head, (x, 150), head)
        text(d, (x + 14, 172), name, Oswald(26), (12, 16, 24), anchor='lm')
        text(d, (x + 14, 208), role, Inter(16, True), C_MUT)

    p1 = ease(P(t - t0, 0.15, 0.7))
    p2 = ease(P(t - t0, 0.6, 1.15))
    panel(60, 540, 'LES TITRES DU TERRAIN', 'CHAMPION D\'AFRIQUE · CAN 2025', C_RED, p1)
    panel(680, 540, 'LE CALENDRIER DU VOTE', 'BULLETINS SCELLÉS LE 20 NOVEMBRE', C_STEEL, p2)

    cd = ease(P(t - t0, 1.5, 2.0))
    if cd > 0:
        b = Image.new('RGBA', (92, 52), C_GOLD + (int(255 * cd),))
        img.paste(b, (594, 269), b)
        text(d, (640, 296), 'VS', Oswald(32), (20, 16, 8), anchor='mm')

    def chip(x, y, w, label, appear, accent):
        a = ease(appear)
        if a <= 0:
            return
        ch = Image.new('RGBA', (w, 72), C_PANEL2 + (int(255 * a),))
        img.paste(ch, (x, y), ch)
        d.rectangle([x, y, x + w - 1, y + 71], outline=C_LINE + (int(255 * a),), width=2)
        d.rectangle([x, y, x + 6, y + 71], fill=accent + (int(255 * a),))
        text(d, (x + 22, y + 36), label, Inter(19, True), (222, 230, 240), anchor='lm')

    chip(60, 452, 540, 'Vote clos le 20 novembre', P(t - t0, 8.5, 9.2), C_RED)
    chip(680, 452, 540, 'TAS : Sénégal rétabli le 24', P(t - t0, 9.5, 10.2), C_STEEL)
    chip(60, 532, 540, 'Cérémonie avancée au 2 décembre', P(t - t0, 10.8, 11.5), C_WARM)
    chip(680, 532, 540, 'Votes détaillés non publiés', P(t - t0, 12.0, 12.7), C_TEAL)

    text(d, (640, 100), 'UN PARADOXE QUI RESTE À EXPLIQUER', Oswald(34), C_TXT, anchor='mm')
    text(d, (640, 132), 'Champion d\'Afrique, le Sénégal repart bredouille de Lagos',
         Inter(18), C_MUT, anchor='mm')

    ys = ease(P(t - t0, 16.0, 16.9))
    if ys > 0:
        sc = Image.new('RGBA', (1160, 50), (22, 32, 46, int(240 * ys)))
        img.paste(sc, (60, 606), sc)
        d.rectangle([60, 606, 1219, 655], outline=C_GOLD + (int(220 * ys),), width=2)
        text(d, (80, 631), 'SYNTHÈSE · Les critères du scrutin, eux, n\'ont jamais été détaillés publiquement.',
             Inter(17, True), (232, 236, 244), anchor='lm')

    text(d, (640, 660), SRC_LINE, Inter(13, True), C_MUT, anchor='mm')
    header_bar(img)
    ticker(img, t)
    return img

def outro_scene(t, t0):
    img = kb_src(os.path.join(ROOT, 'image-search/s-lection-s-n-gal-championne-can-2025-c--1.jpg'), W, H)
    img = blend_to_bg(img)
    dim(img, 0, 0, W, H, 165)
    d = ImageDraw.Draw(img, 'RGBA')
    appear = P(t - t0, 0, 0.3)
    text(d, (640, 235), 'LE DÉBAT EST OUVERT', Oswald(50), C_TXT, anchor='mm')
    p = ease(appear)
    bar = Image.new('RGBA', (int(560 * p), 6), C_RED + (255,))
    img.paste(bar, (360, 288), bar)
    lines = [
        'Un prix d\'excellence est revenu à Sadio Mané',
        'Les votes détaillés ne sont pas publiés',
        'La question reste entière : le Sénégal lésé ?',
    ]
    for i, line in enumerate(lines):
        a = P(t - t0, 0.4 + i * 0.5, 1.0 + i * 0.5)
        if a > 0:
            text(d, (640, 340 + i * 44), f'—  {line}', Inter(20),
                 C_TXT if a > 0.9 else C_MUT, anchor='mm')
    a = P(t - t0, 2.6, 3.3)
    if a > 0:
        lg = logo(56)
        img.paste(lg, (505, 500), lg)
        text(d, (685, 528), 'SNGAL INFOS', Oswald(44), C_GOLD, anchor='lm')
    text(d, (640, 600), SRC_LINE, Inter(15, True), C_MUT, anchor='mm')
    header_bar(img)
    ticker(img, t)
    return img

def frame(t):
    i, kind, t0, t1 = seg_at(t)
    if kind == 'intro':
        return intro_scene(t)
    if kind == 'debate':
        return debate_scene(t, t0)
    if kind == 'outro':
        return outro_scene(t, t0)
    return point_scene(kind, t, t0)

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'videos', 'caf-awards-16x9.mp4')
    tmp = out + '.tmp.mp4'
    proc = imageio_ffmpeg.write_frames(
        tmp, (W, H), pix_fmt_in='rgb24', fps=FPS, codec='libx264', quality=None,
        macro_block_size=1, ffmpeg_log_level='error',
        output_params=['-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p'])
    proc.send(None)
    n = int(DUR * FPS)
    for fi in range(n):
        proc.send(np.asarray(frame(fi / FPS), dtype=np.uint8))
        if fi % (FPS * 25) == 0:
            print(f'  frame {fi}/{n}')
    proc.close()
    import subprocess
    subprocess.run([FFMPEG, '-y', '-i', tmp, '-i', os.path.join(ROOT, 'audio', 'ca-master.wav'),
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ac', '2',
                    '-map', '0:v:0', '-map', '1:a:0', out],
                   capture_output=True, check=True)
    os.unlink(tmp)
    print('wrote', out, f'{DUR:.1f}s')

if __name__ == '__main__':
    main()
