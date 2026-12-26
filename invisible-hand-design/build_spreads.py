#!/usr/bin/env python3
"""Faithful spread replication for THE INVISIBLE HAND design samples.

A = Esther cover only (the reference is a cover).
B = quote page (left) + CHAPTER ONE opener (right) — true spread structure.
C = chapter title page (left) + body page (right) — true spread structure.
All words verbatim from the manuscript docx."""
import os, math
from PIL import Image, ImageFilter, ImageChops, ImageDraw, ImageOps, ImageEnhance
from docx import Document
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)
W, H = LETTER
ASSETS = os.path.join(ROOT, "assets"); os.makedirs(ASSETS, exist_ok=True)
FOG_SRC    = os.path.join(REPO, "image-search", "pexels-fog-mist-mountain-layers-moody-la-4.jpg")
MARBLE_SRC = os.path.join(REPO, "image-search", "unsplash-com-black-marble-gold-veins-tex-2.jpg")

# ------------------------------------------------------------------ fonts
def pick_font(directory, *needles):
    for f in os.listdir(directory):
        if all(n.lower() in f.lower() for n in needles):
            return os.path.join(directory, f)
    raise FileNotFoundError(needles)

def reg(name, path):
    pdfmetrics.registerFont(TTFont(name, path)); print("font", name)

EF = os.path.join(REPO, "ebook-2027", "fonts")
LF = os.path.join(ROOT, "fonts")
reg("Playfair",      pick_font(EF, "Playfair", "Regular"))
reg("Playfair-Bold", pick_font(EF, "Playfair", "Bold"))
reg("Allura",        os.path.join(LF, "Allura-Regular.ttf"))
reg("Oswald-Med",    os.path.join(LF, "Oswald-Medium.ttf"))
reg("Oswald-Semi",   os.path.join(LF, "Oswald-SemiBold.ttf"))
reg("Lora",          os.path.join(LF, "Lora-Regular.ttf"))
reg("Lora-Italic",   os.path.join(LF, "Lora-Italic.ttf"))
reg("Lora-Bold",     os.path.join(LF, "Lora-Bold.ttf"))

# ------------------------------------------------------------------ manuscript text (verbatim)
d = Document(os.path.join(REPO, "THE INVISIBLE HAND.docx"))
P = [p.text.strip() for p in d.paragraphs]
QUOTE_B  = P[28]     # big quote-page line (left page, Design B)
QUOTE_C  = P[100]    # italic script line (left page, Design C)
CH_TITLE = P[519]    # Closed Doors, Open Purposes
print("QUOTE_B:", QUOTE_B)
print("QUOTE_C:", QUOTE_C)

def flow_from(start, target_words):
    out, words, i = [], 0, start
    while words < target_words and i < len(P):
        t = P[i]
        if t and any(ch.isalpha() for ch in t): out.append(t); words += len(t.split())
        i += 1
    return out[0], out[1:], words

# ------------------------------------------------------------------ PIL backgrounds
def cover_crop(im, Wd, Hd, focus_y=0.42):
    s = max(Wd / im.width, Hd / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - Wd) // 2
    y = int(max(0, min(im.height - Hd, focus_y * im.height - Hd / 2)))
    return im.crop((x, y, x + Wd, y + Hd))

def vfade(Wd, Hd, top=255, span=0.55):
    m = Image.new("L", (1, Hd), 0); px = m.load(); lim = int(Hd * span)
    for y in range(Hd):
        if y < lim: px[0, y] = int(top * 0.5 * (1 + math.cos(math.pi * y / lim)))
    return m.resize((Wd, Hd), Image.BILINEAR)

def make_fog_cover():
    im = Image.open(FOG_SRC).convert("RGB")
    cov = cover_crop(im, 1300, 1680, 0.24)
    cov = Image.blend(cov, Image.new("RGB", cov.size, (255, 255, 255)), 0.48)
    cov = Image.composite(Image.new("RGB", cov.size, (255, 255, 255)), cov, vfade(1300, 1680, 70, 0.5))
    cov.save(os.path.join(ASSETS, "cover_bg2.jpg"), quality=88)
    print("cover_bg2 done")

def torn_marble(out, white_blend, max_alpha, bottom_cut=None, x_top=0.48, x_bottom=0.98):
    Wd, Hd = 1300, 1680
    m = Image.open(MARBLE_SRC).convert("RGB")
    sc = max(1750 / m.width, 1750 / m.height)
    m = m.resize((round(m.width * sc), round(m.height * sc)), Image.LANCZOS)
    m = m.crop(((m.width - 1750) // 2, (m.height - 1750) // 2, (m.width - 1750) // 2 + 1750, (m.height - 1750) // 2 + 1750))
    m = m.rotate(-18, resample=Image.BICUBIC)
    m = m.point(lambda v: int(255 * ((v / 255) ** 1.6)))  # deepen stone toward black
    m = ImageEnhance.Color(m).enhance(1.55)  # keep the gold gold
    m = ImageEnhance.Contrast(m).enhance(1.12)
    if white_blend > 0:
        m = Image.blend(m, Image.new("RGB", m.size, (255, 255, 255)), white_blend)
    base = Image.new("RGB", (Wd, Hd), (255, 255, 255)); base.paste(m, (-260, -140))
    # diagonal gradient, steepened
    big = Image.linear_gradient("L").resize((2800, 2800)).rotate(38, resample=Image.BICUBIC, fillcolor=0)
    g = big.crop(((2800 - Wd) // 2, (2800 - Hd) // 2, (2800 - Wd) // 2 + Wd, (2800 - Hd) // 2 + Hd))
    def _tr(im): return im.load()[Wd - 5, 4]
    g = max([g, g.transpose(Image.FLIP_LEFT_RIGHT), g.transpose(Image.FLIP_TOP_BOTTOM), g.transpose(Image.ROTATE_180)], key=_tr)
    g = g.point(lambda v: 0 if v < 118 else min(255, int((v - 118) / 137 * 255)))
    # torn plaster edge: multiply by blotchy noise (kept high so stone stays rich/dark)
    noise = Image.effect_noise((210, 270), 58).resize((Wd, Hd), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5))
    adj = noise.point(lambda v: max(200, min(255, int(v * 0.35 + 200))))
    mask = ImageChops.multiply(g, adj)
    # hard geographic boundary: marble only in top-right, white elsewhere (clean top-left/bottom)
    sw, sh = 325, 420
    bm = Image.new("L", (sw, sh), 0); bd = ImageDraw.Draw(bm)
    for row in range(sh):
        xb = int((x_top + (x_bottom - x_top) * (row / sh)) * sw)
        bd.line([(xb, row), (sw, row)], fill=255)
    bm = bm.filter(ImageFilter.GaussianBlur(9)).resize((Wd, Hd), Image.BICUBIC)
    mask = ImageChops.multiply(mask, bm)
    if bottom_cut:
        mask = ImageChops.multiply(mask, vfade(Wd, Hd, 255, bottom_cut))
    mask = mask.point([int(i * max_alpha / 255) for i in range(256)]).filter(ImageFilter.GaussianBlur(2))
    Image.composite(base, Image.new("RGB", (Wd, Hd), (255, 255, 255)), mask).save(os.path.join(ASSETS, out), quality=88)
    print("marble", out, "done")

make_fog_cover()
torn_marble("marble_torn_title.jpg", white_blend=0.0, max_alpha=255, bottom_cut=0.85, x_top=0.48, x_bottom=0.98)
torn_marble("marble_torn_body.jpg",  white_blend=0.38, max_alpha=205, bottom_cut=0.60, x_top=0.18, x_bottom=0.85)

# ------------------------------------------------------------------ drawing helpers
def spaced(c, s, font, size, cx, y, cs, color):
    c.saveState(); c.setFillColor(color); c.setFont(font, size)
    widths = [pdfmetrics.stringWidth(ch, font, size) for ch in s]
    total = sum(widths) + cs * (len(s) - 1); x = cx - total / 2
    for ch, w in zip(s, widths):
        c.drawString(x, y, ch); x += w + cs
    c.restoreState(); return total

def spaced_left(c, s, font, size, x, y, cs, color):
    c.saveState(); c.setFillColor(color); c.setFont(font, size)
    for ch in s:
        c.drawString(x, y, ch); x += pdfmetrics.stringWidth(ch, font, size) + cs
    c.restoreState(); return x

def para(c, text, style, x, y_top, w):
    p = Paragraph(escape(text), style)
    pw, ph = p.wrap(w, 10000); p.drawOn(c, x, y_top - ph)
    return y_top - ph

def wrap_manual(text, font, size, first_w, rest_w, first_n):
    words = text.split(); lines = []; cur = ""; avail = first_w
    for wd in words:
        trial = (cur + " " + wd).strip()
        if pdfmetrics.stringWidth(trial, font, size) <= avail or not cur:
            cur = trial
        else:
            lines.append(cur); cur = wd
            avail = first_w if len(lines) < first_n else rest_w
    if cur: lines.append(cur)
    return lines

def dropcap_block(c, first, rest_paras, x, width, y_top, font, size, leading,
                  cap_color, text_color, cap_size=64, cap_lines=3, cap_font="Lora-Bold", gap=10):
    cap = first[0]; body = first[1:]
    capw = pdfmetrics.stringWidth(cap, cap_font, cap_size)
    indent = capw + 10
    lines = wrap_manual(body, font, size, width - indent, width, cap_lines)
    c.saveState(); c.setFillColor(cap_color); c.setFont(cap_font, cap_size)
    c.drawString(x, y_top - cap_size * 0.70, cap); c.restoreState()
    yy = y_top
    c.saveState(); c.setFillColor(text_color); c.setFont(font, size)
    for i, ln in enumerate(lines):
        yy -= leading
        c.drawString(x + indent if i < cap_lines else x,
                     yy + (leading - size) / 2 + size * 0.22, ln)
    c.restoreState()
    y = y_top - max(len(lines), cap_lines) * leading - gap
    st = ParagraphStyle("dcb", fontName=font, fontSize=size, leading=leading,
                        textColor=text_color, alignment=TA_LEFT)
    for t in rest_paras:
        if y < 70: break
        y = para(c, t, st, x, y, width) - gap
    print("dropcap block ended at y=", round(y, 1))
    return y

def crown(c, cx, cy, w, h, color):
    c.saveState(); c.setStrokeColor(color); c.setLineWidth(1.15)
    x0, x1 = cx - w / 2, cx + w / 2; yb, yt = cy - h / 2, cy + h / 2
    p = c.beginPath()
    p.moveTo(x0, yb); p.lineTo(x0, yt - h * 0.30); p.lineTo(cx - w * 0.26, yt - h * 0.52)
    p.lineTo(cx, yt - h * 0.10); p.lineTo(cx + w * 0.26, yt - h * 0.52); p.lineTo(x1, yt - h * 0.30)
    p.lineTo(x1, yb); p.lineTo(x0, yb)
    c.drawPath(p, stroke=1, fill=0)
    c.line(x0, yb + h * 0.24, x1, yb + h * 0.24)
    for tx, ty in [(x0, yt - h * 0.30), (cx, yt - h * 0.10), (x1, yt - h * 0.30)]:
        c.setLineWidth(1.0); c.circle(tx, ty + h * 0.13, 2.7, stroke=1, fill=0)
    c.line(cx, yt + h * 0.08, cx, yt + h * 0.30); c.line(cx - 3.6, yt + h * 0.21, cx + 3.6, yt + h * 0.21)
    c.restoreState()

# palette
SLATE_D = HexColor("#1F2E3D"); SLATE = HexColor("#465E6B"); GOLD = HexColor("#8A7B5C")
INK = HexColor("#141414"); INKC = HexColor("#2B2723")
TERRA = HexColor("#B85C38"); TERRA_D = HexColor("#A85A38")
BROWNC = HexColor("#6E5F52"); BROWND = HexColor("#3A332C")

def new_pdf(fname, title):
    path = os.path.join(ROOT, fname)
    c = canvas.Canvas(path, pagesize=LETTER)
    c.setTitle(title); c.setAuthor("CHRISCO Youth Aflame")
    return c, path

# ================================================================ A — Esther cover (reference is a cover only)
c, path = new_pdf("SAMPLE-A-Esther-style.pdf", "The Invisible Hand — Sample A (Esther cover)")
c.drawImage(os.path.join(ASSETS, "cover_bg2.jpg"), 0, 0, W, H)
spaced(c, "THE BOOK OF ESTHER", "Playfair-Bold", 12, W/2, H - 150, 3.2, SLATE)
crown(c, W/2, H - 198, 64, 40, GOLD)
spaced(c, "THE", "Playfair", 19, W/2, H - 256, 9, SLATE_D)
spaced(c, "INVISIBLE", "Playfair-Bold", 58, W/2, H - 322, 3, SLATE_D)
spaced(c, "HAND", "Playfair", 58, W/2, H - 388, 22, SLATE_D)
c.showPage(); c.save(); print("wrote", path)

# ================================================================ B — Editorial spread (quote page | opener)
c, path = new_pdf("SAMPLE-B-Editorial-style.pdf", "The Invisible Hand — Sample B (Editorial spread)")
# B1 quote page
c.setFillColor(white); c.rect(0, 0, W, H, stroke=0, fill=1)
c.saveState(); c.setStrokeColor(HexColor("#9A9A9A")); c.setLineWidth(0.55)
_hp = c.beginPath(); _hp.rect(0, 0, 24, H); c.clipPath(_hp, stroke=0, fill=0)
yy = -H
while yy < H * 1.4:
    c.line(0, yy, 24, yy + 24); yy += 5
c.restoreState()
qs = ParagraphStyle("quote", fontName="Lora", fontSize=33, leading=44, textColor=INK, alignment=TA_LEFT)
y = para(c, QUOTE_B, qs, 104, H - 178, 245)
c.saveState(); c.setStrokeColor(INK); c.setLineWidth(2.4)
c.line(104, y - 22, 140, y - 22); c.restoreState()
c.showPage()
# B2 opener
c.setFillColor(white); c.rect(0, 0, W, H, stroke=0, fill=1)
c.saveState(); c.setFillColor(INK); c.setFont("Oswald-Semi", 30)
c.drawString(76, H - 102, "CHAPTER ONE"); c.restoreState()
c.saveState(); c.setStrokeColor(INK); c.setLineWidth(2.4)
c.line(76, H - 120, 108, H - 120); c.restoreState()
c.saveState(); c.setFillColor(INK); c.setFont("Lora-Italic", 16.5)
c.drawString(76, H - 148, CH_TITLE); c.restoreState()
c.saveState(); c.setFillColor(INK); c.setFont("Oswald-Med", 10.5)
c.drawRightString(W - 76, H - 88, "1"); c.restoreState()
c.saveState(); c.setStrokeColor(INK); c.setLineWidth(0.8)
c.line(W - 76 - 16, H - 94, W - 76, H - 94); c.restoreState()
bfirst, brest, bw = flow_from(534, 335)
dropcap_block(c, bfirst, brest, 76, W - 76 - 104, H - 204, "Lora", 11.5, 17.5,
              INK, INK, cap_size=64, cap_font="Lora-Bold")
print("B body words:", bw)
c.showPage(); c.save(); print("wrote", path)

# ================================================================ C — Marble spread (title page | body page)
c, path = new_pdf("SAMPLE-C-Marble-style.pdf", "The Invisible Hand — Sample C (Marble spread)")
# C1 chapter title page
c.drawImage(os.path.join(ASSETS, "marble_torn_title.jpg"), 0, 0, W, H)
CX = 264
spaced(c, "CHAPTER", "Oswald-Med", 13, CX, H - 262, 5, BROWNC)
c.saveState(); c.setFillColor(TERRA); c.setFont("Allura", 72)
c.drawCentredString(CX, H - 322, "One"); c.restoreState()
spaced(c, CH_TITLE.upper(), "Oswald-Med", 14.5, CX, H - 356, 2.4, BROWND)
cs_ = ParagraphStyle("cquote", fontName="Lora-Italic", fontSize=14.5, leading=20,
                     textColor=TERRA_D, alignment=TA_LEFT)
para(c, QUOTE_C, cs_, 84, H - 452, 350)
c.showPage()
# C2 body page
c.drawImage(os.path.join(ASSETS, "marble_torn_body.jpg"), 0, 0, W, H)
cfirst, crest, cw_ = flow_from(534, 355)
dropcap_block(c, cfirst, crest, 66, W - 132, H - 120, "Lora", 11.5, 17.5,
              TERRA, INKC, cap_size=62, cap_font="Lora-Bold")
print("C body words:", cw_)
c.showPage(); c.save(); print("wrote", path)
print("ALL SPREAD SAMPLES DONE")
