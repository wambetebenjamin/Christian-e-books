#!/usr/bin/env python3
"""Design samples for THE INVISIBLE HAND — 3 styles x (title page + chapter opener page).
Content is taken verbatim from the manuscript docx; nothing is rewritten."""
import os, math
from PIL import Image, ImageFilter
from docx import Document
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.colors import HexColor, white, black
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)
W, H = LETTER           # 612 x 792 — manuscript trim size
ASSETS = os.path.join(ROOT, "assets"); os.makedirs(ASSETS, exist_ok=True)
FOG_SRC   = os.path.join(REPO, "image-search", "pexels-fog-mist-mountain-layers-moody-la-4.jpg")
MARBLE_SRC= os.path.join(REPO, "image-search", "pexels-black-marble-texture-gold-veins-b-1.jpg")

# ---------------------------------------------------------------- fonts
def pick_font(directory, *needles):
    files = os.listdir(directory)
    for f in files:
        if all(n.lower() in f.lower() for n in needles):
            return os.path.join(directory, f)
    raise FileNotFoundError(f"{needles} not in {directory}: {files}")

def reg(name, path):
    pdfmetrics.registerFont(TTFont(name, path)); print("font", name, "->", os.path.basename(path))

EF = os.path.join(REPO, "ebook-2027", "fonts")
LF = os.path.join(ROOT, "fonts")
reg("Playfair",      pick_font(EF, "Playfair", "Regular"))
reg("Playfair-Bold", pick_font(EF, "Playfair", "Bold"))
try:
    reg("Playfair-Italic", pick_font(EF, "Playfair", "Italic"))
except Exception:
    reg("Playfair-Italic", pick_font(EF, "Playfair", "Regular"))
reg("Caveat-Bold",   pick_font(EF, "Caveat", "Bold"))
reg("Oswald-Med",    os.path.join(LF, "Oswald-Medium.ttf"))
reg("Oswald-Semi",   os.path.join(LF, "Oswald-SemiBold.ttf"))
reg("Lora",          os.path.join(LF, "Lora-Regular.ttf"))
reg("Lora-Italic",   os.path.join(LF, "Lora-Italic.ttf"))
reg("Lora-Semi",     os.path.join(LF, "Lora-SemiBold.ttf"))
reg("Lora-Bold",     os.path.join(LF, "Lora-Bold.ttf"))

# ---------------------------------------------------------------- manuscript text (verbatim)
d = Document(os.path.join(REPO, "THE INVISIBLE HAND.docx"))
P = [p.text.strip() for p in d.paragraphs]
TITLE_LINE   = P[1]                      # THE INVISIBLE HAND
CH_TITLE     = P[519]                    # Closed Doors, Open Purposes
SCRIPTURE    = P[527]
SCRIPTURE_REF= P[528]
BODY_FIRST   = P[534]                    # Every great story has a beginning.
BODY_REST    = [P[i] for i in (536, 538, 540, 542, 544)]
print("TITLE:", TITLE_LINE); print("CH:", CH_TITLE); print("BODY0:", BODY_FIRST[:60])

# ---------------------------------------------------------------- PIL backgrounds
def cover_crop(im, Wd, Hd, focus_y=0.42):
    s = max(Wd / im.width, Hd / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - Wd) // 2
    y = int(max(0, min(im.height - Hd, focus_y * im.height - Hd / 2)))
    return im.crop((x, y, x + Wd, y + Hd))

def fade_mask(Wd, Hd, top_alpha=120, span=0.55):
    """white overlay alpha: top_alpha at top -> 0 at span fraction."""
    m = Image.new("L", (1, Hd), 0); px = m.load(); lim = int(Hd * span)
    for y in range(Hd):
        if y < lim: px[0, y] = int(top_alpha * 0.5 * (1 + math.cos(math.pi * y / lim)))
    return m.resize((Wd, Hd), Image.BILINEAR)

def make_fog():
    im = Image.open(FOG_SRC).convert("RGB")
    cov = cover_crop(im, 1300, 1680, 0.30)
    cov = Image.blend(cov, Image.new("RGB", cov.size, (255, 255, 255)), 0.16)
    cov = Image.composite(Image.new("RGB", cov.size, (255, 255, 255)), cov, fade_mask(1300, 1680, 90, 0.5))
    cov.save(os.path.join(ASSETS, "cover_bg.jpg"), quality=88)
    wash = cover_crop(im, 1300, 1680, 0.45)
    wash = Image.blend(wash, Image.new("RGB", wash.size, (255, 255, 255)), 0.88)
    wash.save(os.path.join(ASSETS, "wash_bg.jpg"), quality=88)
    print("fog backgrounds done")

def marble_bg(out, keep):
    Wd, Hd = 1300, 1680
    m = Image.open(MARBLE_SRC).convert("RGB")
    s = max(1750 / m.width, 1750 / m.height)
    m = m.resize((round(m.width * s), round(m.height * s)), Image.LANCZOS)
    m = m.crop(((m.width - 1750) // 2, (m.height - 1750) // 2, (m.width - 1750) // 2 + 1750, (m.height - 1750) // 2 + 1750))
    m = m.rotate(-14, resample=Image.BICUBIC)
    base = Image.new("RGB", (Wd, Hd), (255, 255, 255)); base.paste(m, (-260, -140))
    # diagonal fade mask: strong at top-right -> 0 toward bottom-left.
    # Oversized gradient, rotate, centre-crop so corners keep real data.
    big = Image.linear_gradient("L").resize((2800, 2800)).rotate(38, resample=Image.BICUBIC, fillcolor=0)
    g = big.crop(((2800 - Wd) // 2, (2800 - Hd) // 2, (2800 - Wd) // 2 + Wd, (2800 - Hd) // 2 + Hd))
    def _tr(im):
        return im.load()[Wd - 5, 4]
    cands = [g, g.transpose(Image.FLIP_LEFT_RIGHT), g.transpose(Image.FLIP_TOP_BOTTOM), g.transpose(Image.ROTATE_180)]
    g = max(cands, key=_tr)
    print("mask TR value now:", _tr(g))
    lo = int(255 - 200 * keep)   # keep=1 -> lo=55 (gentle), keep<1 -> later cut
    lut = [0] * 256
    for i in range(256):
        v = (i - lo) / max(1, (255 - lo))
        lut[i] = int(max(0, min(1, v)) * 255 * keep)
    mask = g.point(lut).filter(ImageFilter.GaussianBlur(7))
    out_im = Image.composite(base, Image.new("RGB", (Wd, Hd), (255, 255, 255)), mask)
    out_im.save(os.path.join(ASSETS, out), quality=88)
    print("marble", out, "done")

make_fog()
marble_bg("marble_title.jpg", 1.00)
marble_bg("marble_body.jpg", 0.92)

# ---------------------------------------------------------------- drawing helpers
def spaced(c, s, font, size, cx, y, cs, color):
    c.saveState(); c.setFillColor(color); c.setFont(font, size)
    widths = [pdfmetrics.stringWidth(ch, font, size) for ch in s]
    total = sum(widths) + cs * (len(s) - 1)
    x = cx - total / 2
    for ch, w in zip(s, widths):
        c.drawString(x, y, ch); x += w + cs
    c.restoreState(); return total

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
                  cap_color, text_color, cap_size=40, cap_lines=3, cap_font="Lora-Bold", gap=11):
    cap = first[0]; body = first[1:]
    capw = pdfmetrics.stringWidth(cap, cap_font, cap_size)
    indent = capw + 9
    lines = wrap_manual(body, font, size, width - indent, width, cap_lines)
    c.saveState(); c.setFillColor(cap_color); c.setFont(cap_font, cap_size)
    c.drawString(x, y_top - cap_size * 0.74, cap); c.restoreState()
    yy = y_top
    c.saveState(); c.setFillColor(text_color); c.setFont(font, size)
    for i, ln in enumerate(lines):
        yy -= leading
        c.drawString(x + indent if i < cap_lines else x, yy + (leading - size) / 2 + size * 0.22, ln)
    c.restoreState()
    used = max(len(lines), cap_lines)
    y = y_top - used * leading - gap
    st = ParagraphStyle("dcbody", fontName=font, fontSize=size, leading=leading, textColor=text_color, alignment=TA_LEFT)
    for t in rest_paras:
        y = para(c, t, st, x, y, width) - gap
    return y

def crown(c, cx, cy, w, h, color):
    c.saveState(); c.setStrokeColor(color); c.setLineWidth(1.3)
    x0, x1 = cx - w / 2, cx + w / 2; yb, yt = cy - h / 2, cy + h / 2
    p = c.beginPath()
    p.moveTo(x0, yb); p.lineTo(x0, yt - h * 0.30); p.lineTo(cx - w * 0.26, yt - h * 0.52)
    p.lineTo(cx, yt - h * 0.10); p.lineTo(cx + w * 0.26, yt - h * 0.52); p.lineTo(x1, yt - h * 0.30)
    p.lineTo(x1, yb); p.lineTo(x0, yb)
    c.drawPath(p, stroke=1, fill=0)
    c.line(x0, yb + h * 0.24, x1, yb + h * 0.24)
    for tx, ty in [(x0, yt - h * 0.30), (cx, yt - h * 0.10), (x1, yt - h * 0.30)]:
        c.setLineWidth(1.1); c.circle(tx, ty + h * 0.13, 2.7, stroke=1, fill=0)
    c.line(cx, yt + h * 0.08, cx, yt + h * 0.30); c.line(cx - 3.6, yt + h * 0.21, cx + 3.6, yt + h * 0.21)
    c.restoreState()

# palette
SLATE_D = HexColor("#22303A"); SLATE = HexColor("#3E5563"); SLATE_M = HexColor("#5B7183")
GOLD = HexColor("#8A7B5C"); GOLD_LT = HexColor("#A08C66")
INK = HexColor("#1A1A1A"); INKC = HexColor("#2E2A26")
TERRA = HexColor("#B85C38"); BROWNC = HexColor("#77685A"); BROWND = HexColor("#463D33")

def new_pdf(fname, title):
    path = os.path.join(ROOT, fname)
    c = canvas.Canvas(path, pagesize=LETTER)
    c.setTitle(title); c.setAuthor("CHRISCO Youth Aflame")
    return c, path

# ================================================================ STYLE A — Esther (mist / elegant serif)
c, path = new_pdf("SAMPLE-A-Esther-style.pdf", "The Invisible Hand — Sample A (Esther style)")
c.drawImage(os.path.join(ASSETS, "cover_bg.jpg"), 0, 0, W, H)
spaced(c, "THE BOOK OF ESTHER", "Playfair-Bold", 12.5, W/2, H - 126, 3.2, SLATE)
crown(c, W/2, H - 168, 56, 36, GOLD)
spaced(c, "THE", "Playfair", 19, W/2, H - 222, 8, SLATE_D)
spaced(c, "INVISIBLE", "Playfair-Bold", 57, W/2, H - 282, 1.5, SLATE_D)
spaced(c, "HAND", "Playfair", 57, W/2, H - 344, 17, SLATE_D)
c.showPage()
# A2 interior (extrapolated in the same language)
c.drawImage(os.path.join(ASSETS, "wash_bg.jpg"), 0, 0, W, H)
spaced(c, "CHAPTER ONE", "Playfair-Bold", 14.5, W/2, H - 104, 3.5, SLATE)
st = ParagraphStyle("at", fontName="Playfair-Bold", fontSize=20, leading=24, textColor=SLATE_D, alignment=TA_CENTER)
y = para(c, CH_TITLE, st, 84, H - 122, W - 168)
c.saveState(); c.setStrokeColor(GOLD_LT); c.setLineWidth(1.2)
c.line(W/2 - 55, y - 8, W/2 + 55, y - 8); c.restoreState()
ss = ParagraphStyle("as", fontName="Lora-Italic", fontSize=10.5, leading=15.5, textColor=HexColor("#4A6173"), alignment=TA_CENTER)
y = para(c, SCRIPTURE, ss, 106, y - 26, W - 212) - 2
sr = ParagraphStyle("asr", fontName="Lora", fontSize=9.5, leading=13, textColor=HexColor("#4A6173"), alignment=TA_CENTER)
y = para(c, SCRIPTURE_REF, sr, 106, y - 2, W - 212) - 26
dropcap_block(c, BODY_FIRST, BODY_REST, 84, W - 168, y, "Lora", 11, 16.5,
              SLATE, HexColor("#3A3A38"), cap_size=42, cap_font="Playfair-Bold")
c.saveState(); c.setFillColor(HexColor("#7A8A93")); c.setFont("Playfair", 10)
c.drawCentredString(W/2, 52, "1"); c.restoreState()
c.showPage(); c.save(); print("wrote", path)

# ================================================================ STYLE B — Editorial monochrome
c, path = new_pdf("SAMPLE-B-Editorial-style.pdf", "The Invisible Hand — Sample B (Editorial style)")
c.setFillColor(white); c.rect(0, 0, W, H, stroke=0, fill=1)
# hatched fore-edge band
c.saveState(); c.setStrokeColor(HexColor("#9A9A9A")); c.setLineWidth(0.55)
_hp = c.beginPath(); _hp.rect(0, 0, 24, H); c.clipPath(_hp, stroke=0, fill=0)
yy = -H
while yy < H * 1.4:
    c.line(0, yy, 24, yy + 24); yy += 5
c.restoreState()
X = 108
c.saveState(); c.setFillColor(INK)
c.setFont("Lora", 32);   c.drawString(X, H - 212, "THE")
c.setFont("Lora", 54);   c.drawString(X, H - 268, "INVISIBLE")
c.drawString(X, H - 324, "HAND")
c.setLineWidth(2.4); c.line(X, H - 350, X + 36, H - 350)
c.restoreState()
c.showPage()
# B2 opener
c.setFillColor(white); c.rect(0, 0, W, H, stroke=0, fill=1)
c.saveState(); c.setFillColor(INK); c.setFont("Oswald-Semi", 29)
c.drawString(66, H - 98, "CHAPTER ONE"); c.restoreState()
c.saveState(); c.setStrokeColor(INK); c.setLineWidth(2.4)
c.line(66, H - 116, 98, H - 116); c.restoreState()
c.saveState(); c.setFillColor(INK); c.setFont("Lora-Italic", 16.5)
c.drawString(66, H - 144, CH_TITLE); c.restoreState()
c.saveState(); c.setFillColor(INK); c.setFont("Oswald-Med", 10.5)
c.drawRightString(W - 66, H - 84, "1"); c.restoreState()
c.saveState(); c.setStrokeColor(INK); c.setLineWidth(0.8)
c.line(W - 66 - 16, H - 90, W - 66, H - 90); c.restoreState()
dropcap_block(c, BODY_FIRST, BODY_REST, 66, W - 132, H - 196, "Lora", 11.5, 17.5,
              INK, INK, cap_size=41, cap_font="Lora-Bold")
c.showPage(); c.save(); print("wrote", path)

# ================================================================ STYLE C — Marble memoir
c, path = new_pdf("SAMPLE-C-Marble-style.pdf", "The Invisible Hand — Sample C (Marble style)")
c.drawImage(os.path.join(ASSETS, "marble_title.jpg"), 0, 0, W, H)
spaced(c, "THE", "Oswald-Med", 14, W/2, H - 330, 6, BROWNC)
c.saveState(); c.setFillColor(TERRA); c.setFont("Caveat-Bold", 68)
c.drawCentredString(W/2, H - 386, "Invisible Hand"); c.restoreState()
spaced(c, "THE BOOK OF ESTHER", "Oswald-Med", 12, W/2, H - 424, 4, BROWNC)
c.showPage()
# C2 opener (merged title + body over fading marble)
c.drawImage(os.path.join(ASSETS, "marble_body.jpg"), 0, 0, W, H)
spaced(c, "CHAPTER", "Oswald-Med", 12.5, 66, H - 100, 5, BROWNC) if False else None
c.saveState(); c.setFillColor(BROWNC); c.setFont("Oswald-Med", 12.5)
# manual left-aligned letterspaced CHAPTER
x = 66
for ch in "CHAPTER":
    c.drawString(x, H - 102, ch); x += pdfmetrics.stringWidth(ch, "Oswald-Med", 12.5) + 5
c.restoreState()
c.saveState(); c.setFillColor(TERRA); c.setFont("Caveat-Bold", 54)
c.drawString(64, H - 152, "One"); c.restoreState()
c.saveState(); c.setFillColor(BROWND); c.setFont("Oswald-Med", 13)
x = 66
for ch in CH_TITLE.upper():
    c.drawString(x, H - 182, ch); x += pdfmetrics.stringWidth(ch, "Oswald-Med", 13) + 2.2
c.restoreState()
dropcap_block(c, BODY_FIRST, BODY_REST, 66, W - 132, H - 222, "Lora", 11.5, 17.5,
              TERRA, INKC, cap_size=38, cap_font="Lora-Bold")
c.showPage(); c.save(); print("wrote", path)
print("ALL SAMPLES DONE")
