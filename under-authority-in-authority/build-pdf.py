#!/usr/bin/env python3
"""Build the A4 PDF replica edition of Under Authority, In Authority.

Royal blue gradient, sweeping cyan to lime ribbons, blue divider
pages, softly tinted reading pages carrying one quiet sermon
silhouette for each chapter, and photographs with varied faded edges.

Run with a venv that has reportlab and pillow:
    python build-pdf.py
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.pdfgen import canvas
import tempfile
from PIL import Image as PILImage, ImageDraw, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Under-Authority-In-Authority-CHRISCO-Youth-Aflame.pdf")
FONT_DIR = os.path.join(HERE, "assets", "fonts")
IMG = lambda *p: os.path.join(HERE, "assets", *p)

pdfmetrics.registerFont(TTFont("Mont", os.path.join(FONT_DIR, "Montserrat-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Mont-Bold", os.path.join(FONT_DIR, "Montserrat-Bold.ttf")))
pdfmetrics.registerFont(TTFont("Mont-SemiBold", os.path.join(FONT_DIR, "Montserrat-SemiBold.ttf")))
pdfmetrics.registerFont(TTFont("Mont-Medium", os.path.join(FONT_DIR, "Montserrat-Medium.ttf")))
pdfmetrics.registerFont(TTFont("Mont-Italic", os.path.join(FONT_DIR, "Montserrat-Italic.ttf")))
pdfmetrics.registerFont(TTFont("Mont-BoldItalic", os.path.join(FONT_DIR, "Montserrat-BoldItalic.ttf")))
pdfmetrics.registerFontFamily("Mont", normal="Mont", bold="Mont-Bold", italic="Mont-Italic", boldItalic="Mont-BoldItalic")

W, H = A4
MX = 54
CW = W - 2 * MX

BLUE = HexColor("#2e3bd8"); BLUE2 = HexColor("#1b238f"); NAVY = HexColor("#10175f")
DEEP = HexColor("#0d145e"); CYAN = HexColor("#19aee0"); TEAL = HexColor("#27c2a8")
LIME = HexColor("#b9e356"); INK = HexColor("#20243a"); MUTED = HexColor("#62677c")
SOFT = HexColor("#eef0ff"); SOFT2 = HexColor("#e3e7ff"); LINEC = HexColor("#dfe2f2")
PAGE_TINT = HexColor("#fbfcff"); PAGE_TINT_HEX = "#fbfcff"
SILHOUETTES = {0: "book", 1: "flame", 2: "key", 3: "heart", 4: "gate", 5: "peaks", 6: "crown"}

def style(name, **kw):
    base = dict(fontName="Mont", fontSize=9.2, leading=14.2, textColor=INK, alignment=TA_JUSTIFY)
    base.update(kw)
    return ParagraphStyle(name, **base)

ST = {
    "body": style("body", fontSize=10.6, leading=16.8),
    "body9": style("body9", fontSize=9.8, leading=15.4, alignment=TA_LEFT),
    "small": style("small", fontSize=8.2, leading=12.2, textColor=MUTED, alignment=TA_LEFT),
    "white": style("white", textColor=white, alignment=TA_LEFT),
    "h_sec": style("h_sec", fontName="Mont-Bold", fontSize=21, leading=25, textColor=BLUE),
    "h_big": style("h_big", fontName="Mont-Bold", fontSize=40, leading=42, textColor=white, alignment=TA_LEFT),
    "h_cover": style("h_cover", fontName="Mont-Bold", fontSize=43, leading=45, textColor=white, alignment=TA_LEFT),
    "h_cover2": style("h_cover2", fontName="Mont-Bold", fontSize=55, leading=57, textColor=white, alignment=TA_LEFT),
    "label": style("label", fontName="Mont-Bold", fontSize=7.2, leading=9, textColor=BLUE),
    "labelw": style("labelw", fontName="Mont-Bold", fontSize=7.2, leading=9, textColor=HexColor("#9ee7ff")),
    "quote": style("quote", fontName="Mont-Italic", fontSize=11.5, leading=17.5, textColor=INK, alignment=TA_LEFT),
    "scripture": style("scripture", fontName="Mont-Italic", fontSize=11.5, leading=17, textColor=white),
    "scripture_dark": style("scripture_dark", fontName="Mont-Italic", fontSize=13, leading=20, textColor=BLUE2, alignment=TA_LEFT),
    "num": style("num", fontName="Mont", fontSize=23, leading=26, textColor=BLUE, alignment=TA_LEFT),
}

class Book:
    def __init__(self):
        self.c = canvas.Canvas(OUT, pagesize=A4)
        self.c.setTitle("Under Authority, In Authority. Pastor Joel Karanja. CHRISCO Youth Aflame")
        self.c.setAuthor("Pastor Joel Karanja")
        self.page = 0
        self.chapter = 0

    # ---------- drawing helpers ----------
    def grad_blue(self, dark_bottom=True):
        c = self.c
        steps = 60
        top = (62, 78, 232); bottom = (13, 20, 94) if dark_bottom else (27, 35, 143)
        for i in range(steps):
            t = i / steps
            r = (top[0] + (bottom[0] - top[0]) * t) / 255
            g = (top[1] + (bottom[1] - top[1]) * t) / 255
            b = (top[2] + (bottom[2] - top[2]) * t) / 255
            c.setFillColorRGB(r, g, b)
            c.rect(0, H - (i + 1) * H / steps, W, H / steps + 1, stroke=0, fill=1)

    def ribbons(self, top=True, bottom=False):
        c = self.c
        c.saveState()
        try: c.setStrokeAlpha(0.92)
        except Exception: pass
        if top:
            cx, cy = W + 96, H + 138
            for r, col, lw in [(292, HexColor("#1d3bb8"), 30), (232, HexColor("#2458d8"), 27), (176, CYAN, 23), (124, TEAL, 20), (78, LIME, 18)]:
                c.setStrokeColor(col); c.setLineWidth(lw); c.circle(cx, cy, r, stroke=1, fill=0)
        if bottom:
            cx, cy = -26, -128
            for r, col, lw in [(286, HexColor("#1d3bb8"), 29), (228, HexColor("#2458d8"), 26), (174, TEAL, 21), (124, LIME, 17)]:
                c.setStrokeColor(col); c.setLineWidth(lw); c.circle(cx, cy, r, stroke=1, fill=0)
        c.restoreState()

    def img_cover(self, path, x, y, w, h, bg="white", feather=26, treatment="feather"):
        """One photograph, one lively edge. Treatments rotate through the book:
        feather, fade_bottom, fade_top_bottom, fade_lr, vignette and diagonal.
        All are soft fades into the page. No card, no border, no hard edge,
        and the photograph itself is never warped or distorted."""
        im, tw, th = self._rgba_cover(path, w, h)
        mask = PILImage.new("L", (tw, th), 255)
        dr = ImageDraw.Draw(mask)
        if treatment == "feather":
            f = int(feather * 2)
            mask = PILImage.new("L", (tw, th), 0)
            ImageDraw.Draw(mask).rectangle([f, f, tw - f, th - f], fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(f / 2))
        elif treatment == "fade_bottom":
            f = int(th * 0.45)
            for i in range(f):
                dr.line([(0, th - 1 - i), (tw, th - 1 - i)], fill=int(255 * i / f))
        elif treatment == "fade_top_bottom":
            f = int(th * 0.34)
            for i in range(f):
                dr.line([(0, i), (tw, i)], fill=int(255 * i / f))
                dr.line([(0, th - 1 - i), (tw, th - 1 - i)], fill=int(255 * i / f))
        elif treatment == "fade_lr":
            f = int(tw * 0.22)
            for i in range(f):
                v = int(255 * i / f)
                dr.line([(i, 0), (i, th)], fill=v)
                dr.line([(tw - 1 - i, 0), (tw - 1 - i, th)], fill=v)
        elif treatment == "vignette":
            mask = PILImage.new("L", (tw, th), 0)
            pad = int(min(tw, th) * 0.06)
            ImageDraw.Draw(mask).ellipse([pad, pad, tw - pad, th - pad], fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(int(min(tw, th) * 0.085)))
        elif treatment == "diagonal":
            grad = PILImage.new("L", (tw, th), 0)
            gd = ImageDraw.Draw(grad)
            for i in range(tw):
                gd.line([(i, 0), (i, th)], fill=int(105 + 150 * i / tw))
            mask = grad.rotate(-16, resample=PILImage.BICUBIC)
            soft = PILImage.new("L", (tw, th), 0)
            f = int(feather * 2)
            ImageDraw.Draw(soft).rectangle([f, f, tw - f, th - f], fill=255)
            soft = soft.filter(ImageFilter.GaussianBlur(f / 2))
            mask = PILImage.composite(mask, PILImage.new("L", (tw, th), 0), soft)
        if treatment not in ("feather", "vignette"):
            # soften any remaining straight edge so no treatment reads as a card
            f = int(feather * 2)
            edge = PILImage.new("L", (tw, th), 0)
            ImageDraw.Draw(edge).rectangle([f, f, tw - f, th - f], fill=255)
            edge = edge.filter(ImageFilter.GaussianBlur(f / 2))
            mask = ImageChops.multiply(mask, edge)
        im.putalpha(mask)
        im = self._flatten(im, x, y, w, h, bg)
        key = f"var{abs(hash((path, tw, th, feather, bg, treatment)))%999999}"
        self.c.drawImage(self._tmp_png(im, key), x, y, width=w, height=h, mask="auto")

    def _rgba_cover(self, path, w, h, scale=2):
        im = PILImage.open(path).convert("RGB")
        tw, th = max(2, int(w * scale)), max(2, int(h * scale))
        sc = max(tw / im.width, th / im.height)
        im = im.resize((int(im.width * sc + 0.5), int(im.height * sc + 0.5)), PILImage.LANCZOS)
        left = (im.width - tw) // 2; top = (im.height - th) // 2
        return im.crop((left, top, left + tw, top + th)).convert("RGBA"), tw, th

    def _tmp_png(self, im, key):
        if not hasattr(self, "_tmpdir"):
            self._tmpdir = tempfile.mkdtemp(prefix="bookfx_")
        if im.mode == "RGB":
            fp = os.path.join(self._tmpdir, key + ".jpg"); im.save(fp, quality=86)
        else:
            fp = os.path.join(self._tmpdir, key + ".png"); im.save(fp)
        return fp

    def _flatten(self, im, x, y, w, h, bg):
        tw, th = im.size
        if bg == "pagegrad":
            base = PILImage.new("RGB", (tw, th)); bd = ImageDraw.Draw(base)
            topc, botc = (62, 78, 232), (13, 20, 94)
            for r in range(th):
                page_y = y + h - (r * h / th)
                t = 1 - page_y / H
                bd.line([(0, r), (tw, r)], fill=tuple(int(topc[i] + (botc[i] - topc[i]) * t) for i in range(3)))
        else:
            rgb = (255, 255, 255)
            if isinstance(bg, str) and bg.startswith("#") and len(bg) == 7:
                rgb = tuple(int(bg[i:i + 2], 16) for i in (1, 3, 5))
            base = PILImage.new("RGB", (tw, th), rgb)
        return PILImage.alpha_composite(base.convert("RGBA"), im).convert("RGB")

    def _shape_path(self, x, y, w, h, kind, r=48, amp=13):
        """Curved silhouettes only. No square shape is drawn from here."""
        K = 0.5523
        pp = self.c.beginPath()
        if kind == "leaf":
            pp.moveTo(x, y); pp.lineTo(x + w - r, y)
            pp.curveTo(x + w - r + K * r, y, x + w, y + r - K * r, x + w, y + r)
            pp.lineTo(x + w, y + h); pp.lineTo(x, y + h); pp.close()
        elif kind == "sweep":
            pp.moveTo(x, y + h); pp.lineTo(x + w - r, y + h)
            pp.curveTo(x + w - r + K * r, y + h, x + w, y + h - r + K * r, x + w, y + h - r)
            pp.lineTo(x + w, y); pp.lineTo(x + r, y)
            pp.curveTo(x + r - K * r, y, x, y + r - K * r, x, y + r)
            pp.close()
        elif kind == "wave":
            pp.moveTo(x, y + amp)
            pp.curveTo(x + w * 0.25, y - amp, x + w * 0.45, y + amp * 1.6, x + w * 0.58, y + amp * 0.6)
            pp.curveTo(x + w * 0.72, y - amp * 0.4, x + w * 0.86, y + amp * 1.4, x + w, y + amp * 0.7)
            pp.lineTo(x + w, y + h - amp * 0.7)
            pp.curveTo(x + w * 0.78, y + h + amp * 0.5, x + w * 0.55, y + h - amp * 1.5, x + w * 0.42, y + h - amp * 0.5)
            pp.curveTo(x + w * 0.25, y + h + amp * 0.4, x + w * 0.12, y + h - amp * 1.2, x, y + h - amp * 0.4)
            pp.close()
        elif kind == "oval":
            cx, cy, rx, ry = x + w / 2, y + h / 2, w / 2, h / 2
            pp.moveTo(cx + rx, cy)
            pp.curveTo(cx + rx, cy + K * ry, cx + K * rx, cy + ry, cx, cy + ry)
            pp.curveTo(cx - K * rx, cy + ry, cx - rx, cy + K * ry, cx - rx, cy)
            pp.curveTo(cx - rx, cy - K * ry, cx - K * rx, cy - ry, cx, cy - ry)
            pp.curveTo(cx + K * rx, cy - ry, cx + rx, cy - K * ry, cx + rx, cy)
            pp.close()
        elif kind == "bandwave":
            pp.moveTo(x, y + h); pp.lineTo(x + w, y + h); pp.lineTo(x + w, y + amp)
            pp.curveTo(x + w * 0.75, y - amp * 0.6, x + w * 0.55, y + amp * 1.6, x + w * 0.4, y + amp * 0.5)
            pp.curveTo(x + w * 0.22, y - amp * 0.4, x + w * 0.1, y + amp * 1.2, x, y + amp * 0.7)
            pp.close()
        elif kind == "topround":
            pp.moveTo(x, y); pp.lineTo(x + w, y); pp.lineTo(x + w, y + h - r)
            pp.curveTo(x + w, y + h - r + K * r, x + w - r + K * r, y + h, x + w - r, y + h)
            pp.lineTo(x + r, y + h)
            pp.curveTo(x + r - K * r, y + h, x, y + h - r + K * r, x, y + h - r)
            pp.close()
        return pp

    def _fill_shape(self, x, y, w, h, kind, color, r=48, amp=13):
        self.c.setFillColor(color)
        self.c.drawPath(self._shape_path(x, y, w, h, kind, r, amp), stroke=0, fill=1)

    def _clipped(self, path, x, y, w, h, kind, r=48, amp=13):
        pad = amp + 4 if kind == "wave" else 0
        im = PILImage.open(path); iw, ih = im.size
        sc = max(w / iw, (h + 2 * pad) / ih); dw, dh = iw * sc, ih * sc
        c = self.c; c.saveState()
        c.clipPath(self._shape_path(x, y, w, h, kind, r, amp), stroke=0, fill=0)
        c.drawImage(path, x + (w - dw) / 2, y - pad + (h + 2 * pad - dh) / 2, width=dw, height=dh, mask="auto")
        c.restoreState()

    def img_fade(self, path, x, y, w, h, fade_top=0, fade_bottom=0, bg="white", clip=None):
        """The photograph dissolves into the page, held inside a curved sweep."""
        im, tw, th = self._rgba_cover(path, w, h)
        alpha = PILImage.new("L", (tw, th), 255); dr = ImageDraw.Draw(alpha)
        if fade_top:
            f = min(int(fade_top * 2), th)
            for i in range(f): dr.line([(0, i), (tw, i)], fill=int(255 * (i + 1) / f))
        if fade_bottom:
            f = min(int(fade_bottom * 2), th)
            for i in range(f): dr.line([(0, th - 1 - i), (tw, th - 1 - i)], fill=int(255 * (i + 1) / f))
        im.putalpha(alpha)
        im = self._flatten(im, x, y, w, h, bg)
        key = f"fade{abs(hash((path, tw, th, fade_top, fade_bottom, bg)))%999999}"
        fp = self._tmp_png(im, key)
        c = self.c
        if clip:
            c.saveState(); c.clipPath(self._shape_path(x, y, w, h, clip, 44), stroke=0, fill=0)
            c.drawImage(fp, x, y, width=w, height=h, mask="auto"); c.restoreState()
        else:
            c.drawImage(fp, x, y, width=w, height=h, mask="auto")

    def img_feather(self, path, x, y, w, h, feather=24):
        """Four side soft feathering. No boundary is visible at all."""
        im, tw, th = self._rgba_cover(path, w, h)
        f = int(feather * 2)
        mask = PILImage.new("L", (tw, th), 0)
        ImageDraw.Draw(mask).rectangle([f, f, tw - f, th - f], fill=255)
        im.putalpha(mask.filter(ImageFilter.GaussianBlur(f / 2)))
        im = self._flatten(im, x, y, w, h, "white")
        key = f"fth{abs(hash((path, tw, th, feather)))%999999}"
        self.c.drawImage(self._tmp_png(im, key), x, y, width=w, height=h, mask="auto")

    def img_leaf(self, path, x, y, w, h, r=64):
        self._clipped(path, x, y, w, h, "leaf", r)

    def img_sweep(self, path, x, y, w, h, r=48):
        self._clipped(path, x, y, w, h, "sweep", r)

    def img_wave(self, path, x, y, w, h, amp=13):
        self._clipped(path, x, y, w, h, "wave", amp=amp)

    def img_oval(self, path, x, y, w, h):
        self._clipped(path, x, y, w, h, "oval")

    def page_background(self):
        """A softly tinted page. Faint ribbon arcs breathe out of one corner,
        a low glow rests in the opposite corner, and the emblem of the chapter
        sits quietly in the lower margin. Nothing touches the text."""
        c = self.c
        c.saveState()
        c.setFillColor(PAGE_TINT); c.rect(0, 0, W, H, stroke=0, fill=1)
        if self.page % 2:
            gx, gy, ax, ay = -70, -50, W + 120, H + 150
        else:
            gx, gy, ax, ay = W + 70, H + 50, -120, -150
        c.setFillColor(CYAN)
        for i in range(7, 0, -1):
            try: c.setFillAlpha(0.012)
            except Exception: pass
            c.circle(gx, gy, i * 42, stroke=0, fill=1)
        for col, a, r, lw in [(BLUE2, 0.060, 210, 24), (BLUE, 0.055, 262, 21), (CYAN, 0.060, 314, 18)]:
            c.setStrokeColor(col); c.setLineWidth(lw)
            try: c.setStrokeAlpha(a)
            except Exception: pass
            c.circle(ax, ay, r, stroke=1, fill=0)
        c.restoreState()
        kind = SILHOUETTES.get(self.chapter)
        if kind:
            self.draw_silhouette(kind, W - 50, 96, 40, BLUE, 0.18)

    def draw_silhouette(self, kind, x, y, s, color, alpha):
        """One quiet sermon silhouette, drawn as a soft emblem in a unit box."""
        c = self.c
        c.saveState()
        c.translate(x, y); c.scale(s, s)
        c.setFillColor(color); c.setStrokeColor(color)
        try:
            c.setFillAlpha(alpha); c.setStrokeAlpha(alpha)
        except Exception:
            pass
        if kind == "flame":
            p = c.beginPath()
            p.moveTo(0.52, 0.97)
            p.curveTo(0.62, 0.74, 0.88, 0.56, 0.85, 0.33)
            p.curveTo(0.82, 0.13, 0.67, 0.04, 0.50, 0.04)
            p.curveTo(0.33, 0.04, 0.16, 0.16, 0.17, 0.38)
            p.curveTo(0.18, 0.56, 0.31, 0.63, 0.37, 0.75)
            p.curveTo(0.41, 0.85, 0.46, 0.93, 0.52, 0.97)
            p.close(); c.drawPath(p, stroke=0, fill=1)
        elif kind == "key":
            c.translate(0.5, 0.5); c.rotate(-30); c.translate(-0.5, -0.5)
            c.setLineWidth(0.085)
            c.circle(0.28, 0.62, 0.15, stroke=1, fill=0)
            p = c.beginPath()
            p.rect(0.40, 0.575, 0.50, 0.09)
            p.rect(0.71, 0.40, 0.075, 0.175)
            p.rect(0.825, 0.45, 0.075, 0.125)
            c.drawPath(p, stroke=0, fill=1)
        elif kind == "heart":
            p = c.beginPath()
            p.moveTo(0.50, 0.08)
            p.curveTo(0.35, 0.32, 0.10, 0.50, 0.10, 0.68)
            p.curveTo(0.10, 0.86, 0.26, 0.96, 0.37, 0.88)
            p.curveTo(0.44, 0.83, 0.48, 0.78, 0.50, 0.73)
            p.curveTo(0.52, 0.78, 0.56, 0.83, 0.63, 0.88)
            p.curveTo(0.74, 0.96, 0.90, 0.86, 0.90, 0.68)
            p.curveTo(0.90, 0.50, 0.65, 0.32, 0.50, 0.08)
            p.close(); c.drawPath(p, stroke=0, fill=1)
        elif kind == "gate":
            c.setLineWidth(0.13); c.setLineCap(1); c.setLineJoin(1)
            p = c.beginPath()
            p.moveTo(0.30, 0.05); p.lineTo(0.30, 0.58)
            p.arc(0.30, 0.38, 0.70, 0.78, startAng=180, extent=180)
            p.lineTo(0.70, 0.05)
            c.drawPath(p, stroke=1, fill=0)
        elif kind == "peaks":
            c.circle(0.71, 0.73, 0.105, stroke=0, fill=1)
            p = c.beginPath()
            p.moveTo(0.05, 0.08); p.lineTo(0.36, 0.64); p.lineTo(0.59, 0.08); p.close()
            p.moveTo(0.33, 0.08); p.lineTo(0.63, 0.50); p.lineTo(0.95, 0.08); p.close()
            c.drawPath(p, stroke=0, fill=1)
        elif kind == "crown":
            p = c.beginPath()
            p.moveTo(0.13, 0.34); p.lineTo(0.13, 0.68); p.lineTo(0.31, 0.48); p.lineTo(0.50, 0.74)
            p.lineTo(0.69, 0.48); p.lineTo(0.87, 0.68); p.lineTo(0.87, 0.34); p.close()
            p.rect(0.13, 0.14, 0.74, 0.14)
            c.drawPath(p, stroke=0, fill=1)
            for tx, ty in [(0.13, 0.735), (0.50, 0.795), (0.87, 0.735)]:
                c.circle(tx, ty, 0.048, stroke=0, fill=1)
        elif kind == "book":
            p = c.beginPath()
            p.moveTo(0.50, 0.70)
            p.curveTo(0.36, 0.81, 0.20, 0.85, 0.07, 0.80)
            p.lineTo(0.07, 0.24)
            p.curveTo(0.22, 0.18, 0.38, 0.16, 0.50, 0.12)
            p.close()
            p.moveTo(0.50, 0.70)
            p.curveTo(0.64, 0.81, 0.80, 0.85, 0.93, 0.80)
            p.lineTo(0.93, 0.24)
            p.curveTo(0.78, 0.18, 0.62, 0.16, 0.50, 0.12)
            p.close()
            c.drawPath(p, stroke=0, fill=1)
        c.restoreState()

    def header(self):
        c = self.c
        c.setFillColor(BLUE); c.setFont("Mont-Bold", 7)
        c.drawString(MX, H - 36, "CHRISCO YOUTH AFLAME")
        c.setFillColor(MUTED); c.setFont("Mont", 6.4)
        c.drawCentredString(W / 2 + 18, H - 30, "UNDER AUTHORITY, IN AUTHORITY")
        c.setFillColor(NAVY); c.setFont("Mont-Bold", 7)
        c.drawRightString(W - MX, H - 36, "PASTOR Joel KARANJA")

    def footer(self, dark=False):
        c = self.c
        col = white if dark else MUTED
        c.setFillColor(col); c.setFont("Mont", 7.5)
        c.drawString(MX, 33, f"{self.page:02d}")
        c.setFont("Mont", 6.4)
        c.drawCentredString(W / 2, 33, "CHRISCO NYABOKEKI Youth Camp, Litein Senior School, Kericho County")
        c.setFont("Mont-Bold", 6.4)
        c.drawRightString(W - MX, 33, "1 DECEMBER 2026")

    def open_block(self, y_top, label, title, text):
        """Sermon content as open flowing text. No box, no card, no panel.
        A small label, a bold line, the text, and room to breathe."""
        c = self.c
        yy = self.para(f'<font color="#2e3bd8"><b>{label}</b></font>', "label", MX, y_top, CW)
        if title:
            yy = self.para(f"<b>{title}</b>", "body9", MX, yy - 6, CW)
        yy = self.para(text, "body9", MX, yy - 4, CW)
        return yy - 34

    def heart_check(self, y_top, title, text, h=88):
        return self.open_block(y_top, "FROM THE MESSAGE", title, text)

    def blue_strip(self, y_top, title, text, h=84):
        return self.open_block(y_top, title, "", text)

    def item(self, head, text, y):
        """One teaching point, given its own space."""
        y = self.para(f'<font color="#2e3bd8"><b>{head}</b></font>', "body", MX, y - 10, CW)
        if text:
            y = self.para(text, "body", MX, y - 5, CW)
        return y - 20

    def photo(self, path, y_top, h=180, bg=PAGE_TINT_HEX, treatment="feather"):
        self.img_cover(path, MX, y_top - h, CW, h, bg=bg, treatment=treatment)
        return y_top - h - 20

    def content_head(self, title):
        self.new_page()
        y = self.para(title, "h_sec", MX, H - 74, CW)
        return y

    def para(self, text, sty, x, y_top, w):
        p = Paragraph(text, ST[sty]); pw, ph = p.wrap(w, 10000)
        p.drawOn(self.c, x, y_top - ph)
        return y_top - ph

    def rule_gradient(self, x, y, w):
        c = self.c; steps = 40
        cols = []
        for a, b in [(CYAN, TEAL), (TEAL, LIME)]:
            cols.append((a, b))
        for i in range(steps):
            t = i / steps
            a, b = cols[0] if t < 0.5 else cols[1]
            tt = t * 2 if t < 0.5 else (t - 0.5) * 2
            c.setFillColorRGB(a.red + (b.red - a.red) * tt, a.green + (b.green - a.green) * tt, a.blue + (b.blue - a.blue) * tt)
            c.rect(x + i * w / steps, y, w / steps + 1, 1.6, stroke=0, fill=1)

    def page_no(self, dark=False):
        c = self.c; c.setFillColor(white if dark else MUTED)
        c.setFont("Mont", 7.5); c.drawString(MX, 30, f"{self.page:02d}")

    def new_page(self, dark=False):
        if self.page > 0: self.c.showPage()
        self.page += 1
        if dark:
            self.grad_blue(); self.page_no(dark=True)
        else:
            self.page_background()
            self.header(); self.footer()

    def divider(self, number, title_markup, storyline=""):
        self.chapter = int(number)
        self.new_page(dark=True); self.ribbons(top=True, bottom=True)
        kind = SILHOUETTES.get(self.chapter)
        if kind:
            self.draw_silhouette(kind, W - 214, 384, 180, white, 0.14)
        c = self.c
        y = H * 0.34
        y = self.para(number, "h_big", MX, y + 45, CW)
        y = self.para(title_markup, "h_big", MX, y - 4, CW)
        if storyline:
            self.para(f'<font color="#dfe6ff">{storyline}</font>', "white", MX, y - 14, CW - 90)

    def heading_block(self, title):
        """Blue header band like 4.2 in template, white page below."""
        c = self.c
        self.page_background()
        self._fill_shape(0, H - 104, W, 104, "bandwave", BLUE2, amp=9)
        self.ribbons(top=True)
        c.setFillColor(HexColor("#9ee7ff")); c.setFont("Mont-Bold", 7)
        c.drawString(MX, H - 32, "CHRISCO YOUTH AFLAME")
        c.setFillColor(white); c.setFont("Mont-Bold", 7)
        c.drawRightString(W - MX, H - 32, "PASTOR Joel KARANJA")
        p = Paragraph(f'<font color="white">{title}</font>', ST["h_sec"]); pw, ph = p.wrap(CW, 100)
        p.drawOn(c, MX, H - 58 - ph)
        self.footer()
        return H - 118

    def numbered_grid(self, items, y, cols=2):
        gap = 26; colw = (CW - gap * (cols - 1)) / cols
        row_y = y
        for i, (title, body) in enumerate(items):
            col = i % cols
            if col == 0 and i > 0: row_y -= 92
            x = MX + col * (colw + gap)
            self.para(f"{i+1:02d}", "num", x, row_y, colw)
            self.rule_gradient(x, row_y - 34, colw)
            yy = row_y - 44
            if title: yy = self.para(f"<b>{title}</b>", "body9", x, yy, colw)
            self.para(body, "body9", x, yy, colw)
        return row_y - 96

    def scripture(self, ref, text, flow, y):
        """Scripture as an open passage with room around it, never boxed."""
        yy = self.para(ref.upper(), "label", MX, y - 6, CW)
        yy = self.para(text, "scripture_dark", MX, yy - 6, CW)
        if flow:
            yy = self.para(flow, "body", MX, yy - 6, CW)
        return yy - 20

    # ---------- pages ----------
    def build(self):
        c = self.c
        R = lambda name: IMG("relevant", name)

        # 1 COVER
        self.new_page(dark=True); self.ribbons(top=True)
        self.para('<font color="#bfeaff"><b>CHRISCO YOUTH AFLAME</b></font>', "labelw", MX, H - 64, CW)
        self.rule_gradient(MX, H - 80, 150)
        y = self.para("UNDER<br/>AUTHORITY,<br/>IN AUTHORITY", "h_cover2", MX, H - 118, CW)
        y = self.para('<i>Chini ya mamlaka, ndani ya mamlaka</i>', "scripture", MX, y - 14, CW)
        y = self.para('<font color="#c9d1ff">UNDERSTANDING SPIRITUAL AUTHORITY AND SUBMISSION</font>', "small", MX, y - 14, CW)
        c.setFillColor(TEAL); c.rect(MX, y - 78, 4, 32, stroke=0, fill=1)
        self.para('<i>God is rescuing a generation who in their time will be answers.</i>', "scripture", MX + 18, y - 44, CW - 150)
        c.setFillColor(DEEP); c.rect(0, 0, W, 150, stroke=0, fill=1)
        self.img_cover(R("worship-congregation.jpg"), MX, 168, CW, 218, bg="pagegrad", treatment="fade_top_bottom")
        c.setFillColor(white); c.setFont("Mont-Bold", 16)
        c.drawString(MX, 98, "Pastor Joel Karanja")
        self.rule_gradient(MX, 88, 130)
        c.setFont("Mont-Bold", 8.5); c.drawString(MX, 68, "CHRISCO NYABOKEKI YOUTH CAMP")
        c.setFillColor(HexColor("#aeb8ff")); c.setFont("Mont", 8)
        c.drawString(MX, 52, "Litein Senior School, Kericho County")
        c.setFillColor(white); c.setFont("Mont-Bold", 9)
        c.drawRightString(W - MX, 68, "1 DECEMBER 2026")
        c.setFillColor(HexColor("#aeb8ff")); c.setFont("Mont", 7.5)
        c.drawRightString(W - MX, 52, "CHRISCO Fellowship of Churches Worldwide")

        # 2 OPENING SUMMARY: one thought, flowing
        self.new_page()
        y = self.heading_block("Opening Summary")
        y = self.para("God is rescuing a generation, and the rescued will become answers in their own time. They will answer in their homes. They will answer in school, in church and in the life of the nation. <i>Kizazi hiki hakitaokolewa ili kibaki kimya. Kitasimama mahali pake na kubeba nuru ya Kristo kwa ujasiri.</i>", "body", MX, y - 6, CW)
        y = self.para("Such a generation must understand authority. A young person can be gifted and still be out of order. A voice can be strong and still lack permission. Every authority that truly stands has come from God, and every heart that learns to stand under God will know how to carry what God entrusts to it.", "body", MX, y - 8, CW)
        y = self.para("The message follows Scripture from Eden to the early church. It begins with God who rules. It comes to Jesus who submitted. It then calls every believer to recognise rightful authority, to submit from the heart and to carry authority with humility. <i>Moyo unaojua kunyenyekea leo ndio moyo unaoweza kuaminiwa kesho.</i> Today the heart learns. Tomorrow the hand may lead.", "body", MX, y - 8, CW)
        self.photo(R("bible-study.jpg"), y - 18, 250, treatment="feather")

        # 3 KEY OUTCOMES
        self.new_page()
        y = H - 74
        y = self.photo(R("worship-youth.jpg"), y, 200, treatment="fade_bottom")
        y = self.para("WHAT THIS BOOK WILL BUILD", "label", MX, y, CW)
        y = self.para("Key Outcomes", "h_sec", MX, y - 4, CW)
        outcomes = [
            ("01", "A clear understanding of authority, and of the difference between authority and power."),
            ("02", "A willing heart that submits to God and honours the authority God has placed over it."),
            ("03", "Biblical courage to resist the devil from a submitted position, just as James teaches."),
            ("04", "Humility to carry future authority as a trust from God and as service to people."),
        ]
        for num, text in outcomes:
            yy = self.para(f'<font color="#2e3bd8"><b>{num}</b></font>', "body", MX, y - 10, 40)
            self.para(text, "body", MX + 46, y - 10, CW - 46)
            y -= 52
        y = self.para("The teaching is drawn from Pastor Joel Karanja sermon notes and from the spoken message. The spoken illustrations have been kept close to the preaching, because the pictures carry the teaching into everyday life.", "body", MX, y - 8, CW)
        self.open_block(y - 14, "THE FOUNDATION, ROMANS 13:1", "", "<i>Hakuna mamlaka ila ile imetoka kwa Mungu.</i> There is no authority except that which has come from God, and the authority that exists has been placed by Him.")

        # 4 CONTENTS
        self.new_page(dark=True); self.ribbons(top=True)
        y = self.para("Table of<br/>Contents", "h_big", MX, H - 190, CW)
        contents = [
            ("A Generation Being Rescued", "05"), ("What Authority Truly Is", "10"),
            ("Submission From the Heart", "17"), ("Under Authority Before In Authority", "22"),
            ("Those Who Submitted and Rose", "28"), ("Recognise, Honour and Carry", "33"),
        ]
        yy = y - 44
        for title, num in contents:
            self.para(f'<font color="white">{title}</font>', "body", MX, yy, CW - 70)
            c.setFillColor(white); c.setFont("Mont-Bold", 9); c.drawRightString(W - MX, yy - 12, num)
            yy -= 42
        self.para('<font color="#aeb8ff">CHRISCO YOUTH AFLAME. UNDER CHRISCO FELLOWSHIP OF CHURCHES WORLDWIDE</font>', "small", MX, 78, CW)
        c.setFillColor(HexColor("#aeb8ff")); c.setFont("Mont", 6.4)
        c.drawCentredString(W / 2, 52, "Pastor Joel Karanja, CHRISCO NYABOKEKI Youth Camp, Litein Senior School, Kericho County")

        # 5 DIVIDER 01
        self.divider("01", "A Generation<br/>Being Rescued", "God is rescuing a generation who in their time will be answers.")

        # 6 THE GATE AND THE WATCHMAN
        y = self.content_head("1.1 The gate and the watchman")
        y = self.photo(R("Jerusalem-gate.jpg"), y - 8, 245, treatment="vignette")
        y = self.para("There is a gate in this teaching, and there is a watchman standing at the gate. The watchman does not begin by commanding the city. He begins by honouring the authority that placed him there. <i>Kama mlinzi wa lango, kwanza anasimama chini ya utaratibu wa lango. Ndipo anaaminiwa kulinda lango hilo.</i> His strength is not seen in noise. His strength is seen in order.", "body", MX, y, CW)
        y = self.para("God is raising a generation that will be answers, and answers must be aligned. Talent can open a room and character can keep a room, yet submission gives a life its rightful place under God. The young person who refuses every covering will struggle to carry weight later. The one who learns well under authority is being prepared in secret.", "body", MX, y - 8, CW)
        y = self.open_block(y - 14, "FROM THE MESSAGE", "Strength is seen in order", "The watchman does not begin by commanding. He begins by submitting, and the city is guarded by a man whose own heart is governed first.")

        # 7 WHY THIS MATTERS NOW
        y = self.content_head("1.2 Why this matters now")
        y = self.para("Our generation loves speed. A clip travels fast, a gift announces itself fast and a platform can appear in one night. Scripture moves with another wisdom. God forms a vessel before He fills a vessel in public.", "body", MX, y - 6, CW)
        y = self.para("Joseph served in a house and then in a prison. Samuel slept near the ark while learning the voice of God. David returned to the sheep after the oil had touched his head. None of these seasons was wasted, and none of them was public. God was forming the heart before He trusted the hand.", "body", MX, y - 8, CW)
        y = self.para("First God forms. The hidden season teaches the heart to hear, to wait and to obey. Then God aligns. Rightful authority gives covering, correction and direction. Then God entrusts. The submitted heart can serve people without pride, because pride was dealt with in the hidden place.", "body", MX, y - 8, CW)
        y = self.para("<i>Mungu hafanyi haraka ya kumtuma mtu ambaye bado hajafundishwa kukaa chini yake.</i> The seasons of being under are not wasted seasons. They are the workshop of authority.", "body", MX, y - 8, CW)
        y = self.open_block(y - 16, "FROM THE MESSAGE", "<i>Kunyenyekea sio udhaifu</i>", "Submission is not weakness. God does not look only at the action. He looks at the attitude of the heart with which the action is carried.")

        # 8 FOUNDATION SCRIPTURE
        y = self.content_head("1.3 The foundation Scripture")
        y = self.scripture("Romans 13:1", "Let every soul be subject unto the higher powers. For there is no power but of God: the powers that be are ordained of God.", "<i>Roho inayomcha Mungu hujifunza kusimama kwa heshima mahali ambapo Mungu ameisimamisha.</i>", y - 12)
        y = self.para("If every true authority has come from God, then the response to authority is never a small matter. Resistance does not stop with the visible person. Honour does not stop there either. Both travel upward to the throne that gave the placement.", "body", MX, y, CW)
        y = self.para("This is why the teaching begins with God and not with man. Before we speak about pastors, parents, teachers or rulers, we must settle the source. When the source is settled, the heart can rest, and obedience stops being a contest of personalities.", "body", MX, y - 8, CW)
        y = self.scripture("Daniel 2:21", "He removeth kings, and setteth up kings: he giveth wisdom unto the wise, and knowledge to them that know understanding.", "<i>Mungu ndiye anayenyanyua na kushusha. Hakuna kiti kinachosimama nje ya mkono wake.</i>", y - 12)

        # 9 HOW TO READ THIS BOOK
        y = self.content_head("1.4 How to read this book")
        y = self.para("Read slowly, and let every passage send you back to the Bible. This book is a companion to Scripture, never a replacement for Scripture.", "body", MX, y - 6, CW)
        y = self.item("Read slowly", "Let every passage in this book send you back to the Bible, and read the Bible passage in full.", y - 6)
        y = self.item("Hear the heart", "Listen for the posture God is forming in you, and not only for information to carry away.", y)
        y = self.item("Name the gate", "Recognise where God is teaching you to submit in this season, at home, at church, at school, at work and in the nation.", y)
        y = self.item("Take one step", "Turn each chapter into one act of obedience during the week, done quietly and done fully.", y)
        y = self.scripture("Psalm 24:1", "The earth is the Lord\u2019s, and the fulness thereof; the world, and they that dwell therein.", "<i>Dunia ni ya Bwana, na vyote vilivyomo ni vyake.</i> Authority began with God, who rules over all.", y - 10)

        # 10 DIVIDER 02
        self.divider("02", "What Authority<br/>Truly Is", "A rescued generation now asks a foundational question. Where does authority come from, and how is it different from power?")

        # 11 DETAILS
        y = self.content_head("2.1 Details")
        details = [("Title", "Under Authority, In Authority"), ("Occasion", "CHRISCO NYABOKEKI Youth Camp"), ("Venue", "Litein Senior School, Kericho County"), ("Date", "1 December 2026"), ("Format", "Camp teaching with Scripture, illustration and response"), ("Brand", "CHRISCO Youth Aflame")]
        for label, val in details:
            self.para(f'<font color="#2e3bd8"><b>{label}</b></font>', "body9", MX, y, 92)
            self.para(val, "body9", MX + 104, y, CW - 104)
            y -= 36
        y = self.para("The message was preached by Pastor Joel Karanja under CHRISCO Youth Aflame, part of CHRISCO Fellowship of Churches Worldwide.", "body", MX, y - 10, CW)
        y = self.para("The teaching carries the voice of the pulpit and the language of the people. English carries the explanation, and <i>Kiswahili huingia kama pumzi ya nyumbani, kikibeba hisia za moyo na uzito wa funzo.</i>", "body", MX, y - 8, CW)

        # 12 AUTHORITY AND POWER
        y = self.content_head("2.2 Authority and power")
        y = self.item("Authority", "Authority is the right to lead, the right to decide and the right to act, and that right is given by one who is higher. <i>Mamlaka haizaliwi ndani ya kiburi cha mtu. Hupewa, hubebwa kwa uaminifu na itatolewa hesabu mbele za Mungu.</i> We do not appoint ourselves into places God has not given us.", y - 4)
        y = self.item("Power", "Power is ability. A person may have strength, skill, money, knowledge or a voice that carries far. Ability alone does not create permission. Ability becomes safe and fruitful only when it moves under authority.", y)
        y = self.para("Put the two together and the foundation is settled. Power asks, can I do it. Authority asks, may I do it. The Kingdom blesses the second question, because the second question honours the Giver. A generation that learns to ask may I before can I will carry gifts without being destroyed by them.", "body", MX, y - 8, CW)
        y = self.open_block(y - 14, "FROM THE MESSAGE", "There is no authority except from God", "<i>Hakuna mamlaka ila ile imetoka kwa Mungu.</i> God gives kingdoms to whom He wills, and no leader rules without Him allowing it.")

        # 13 DELEGATION AND SPIRITUAL AUTHORITY
        y = self.content_head("2.3 Delegation and spiritual authority")
        y = self.item("Delegation", "Delegation is a trust placed in another hand. The trust still belongs to the giver, and the one who carries it will give an account to the giver. A delegated place is therefore carried with care, never with ownership.", y - 4)
        y = self.item("Spiritual authority", "Spiritual authority is authority received from God to serve, to protect, to teach and to advance His Kingdom. It is never received for display. It is received for people, and it is measured by service.", y)
        y = self.para("Authority did not begin with earthly governments. It began with God. The earth is the Lord\u2019s, and everything in it belongs to Him. He entrusted creation to humanity, and from that moment authority carried both honour and accountability. Daniel saw the same truth over kingdoms. The Most High rules, He lifts up and He brings down.", "body", MX, y - 6, CW)
        y = self.para("The Kingdom of God is not a democracy driven by appetite or by popular mood. <i>Katika ufalme wa Mungu, neno la Mfalme hubeba uzito wa mwisho.</i> When God appoints, heaven backs the appointment.", "body", MX, y - 8, CW)

        # 14 THE TRAFFIC OFFICER
        y = self.content_head("2.4 The traffic officer")
        y = self.para("A bus slows down because an officer raises a hand. The officer has not pushed the bus, and the driver may be older or stronger than the officer. Yet the bus stops.", "body", MX, y - 6, CW)
        y = self.para("<i>Askari hajasukuma gari, lakini mkono wake umebeba sauti ya serikali.</i> People respond to the office standing behind the person. The hand is small, but the authority behind the hand is great. Even where the light shows one thing, traffic can move in order when the officer gives direction, because an authorised voice is governing that place.", "body", MX, y - 8, CW)
        y = self.para("This is the difference the message keeps returning to. The officer has little power in his own body, yet he carries great authority in his office. Another man may have great power in his body and no authority at all on that road. Heaven honours the same order.", "body", MX, y - 8, CW)
        y = self.para("An authorised voice does not need to shout. Shouting is often the sound of a person trying to manufacture what only placement can give. The officer is calm because the government is behind him. The believer who is truly under authority can also be calm, because heaven is behind the word.", "body", MX, y - 8, CW)
        y = self.open_block(y - 14, "FROM THE MESSAGE", "The raised hand", "Authority is recognised before it is resisted or obeyed. Learn to recognise the office God has placed over you, and honour it.")

        # 15 THE THIEF AND THE PREACHER
        y = self.content_head("2.5 The thief and the preacher")
        y = self.item("The thief in the house", "A thief may know how to enter a house in silence, yet the house is not his. <i>Uwezo wa kuingia sio ruhusa ya kuingia.</i> He has power to enter, but he has no authority to enter. In the Kingdom, gifting must never be confused with permission, and skill must never be treated as a licence.", y - 4)
        y = self.item("The preacher at the meeting", "Pastor Joel Karanja had a voice to preach, yet he stood to preach because permission had been given for that assignment. He did the work God had assigned, and he honoured the order through which the assignment came.", y)
        y = self.para("Singers who had been leading made room when the one coordinating the meeting stood. Authority that is recognised rests at peace. Every person can serve, and serve well, in the place God has assigned.", "body", MX, y - 6, CW)
        y = self.para("<i>Neno linapopewa nafasi yake, moyo ulio chini ya utaratibu husema kwa amani.</i> When a word is given its rightful place, the heart under order speaks with peace. There is no striving to be seen, because the assignment itself is the honour.", "body", MX, y - 8, CW)

        # 16 THE JOURNEY OF THE MESSAGE
        y = self.content_head("2.6 The journey of the message")
        y = self.item("<i>Hatua</i> 1: God rules", "Authority begins with God, and it moves downward by His giving. No authority is self created.", y - 4)
        y = self.item("<i>Hatua</i> 2: Man receives", "Humanity receives a delegated trust, and every person answers to God for the use of that trust.", y)
        y = self.item("<i>Hatua</i> 3: The heart submits", "The believer learns willing obedience under rightful covering, at home, at church, at school, at work and in the nation.", y)
        y = self.item("<i>Hatua</i> 4: The servant leads", "The submitted life carries authority with humility, and its words build, guide and heal.", y)
        self.photo(R("mountain-path.jpg"), y - 10, 185, treatment="diagonal")

        # 17 DIVIDER 03
        self.divider("03", "Submission<br/>From the Heart", "Authority has been defined. Now the teaching moves from the mind to the heart, where true submission is born.")

        # 18 OBEDIENCE AND SUBMISSION
        y = self.content_head("3.1 Obedience and submission")
        y = self.para("Obedience is what you do. Submission is the attitude with which you do it. God does not look only at the action. He looks at the heart with which the action is carried.", "body", MX, y - 6, CW)
        y = self.item("Obedience", "Obedience is seen in the visible act. The instruction is carried out where people can see it. The task is finished and the order is fulfilled, and people can confirm what the hands have done.", y - 6)
        y = self.item("Submission", "Submission is seen in the heart. The heart agrees before the feet begin to move. <i>Moyo umekubali kabla miguu haijaanza kutembea.</i> The spirit stays honouring while the hands are working, and God receives what the heart has become.", y)
        y = self.para("A person can therefore obey without submitting. The body can be present while the heart is far away. The mouth can say yes while carrying a hidden complaint. The teaching of Jesus calls us deeper, into a heart that has bowed before the hands begin.", "body", MX, y - 6, CW)

        # 19 WHERE SUBMISSION IS LEARNED
        y = self.content_head("3.2 Where submission is learned")
        y = self.para("Rightful authority must be known. Not every loud voice has been assigned to govern your life. When a believer recognises the place of each authority, honour becomes specific, practical and peaceful.", "body", MX, y - 6, CW)
        y = self.item("<i>Nyumbani</i>: at home", "Parents carry a place given by God, a place of instruction, correction and blessing. The home is the first school of submission.", y - 6)
        y = self.item("<i>Kanisani</i>: at church", "Pastors and leaders watch over the flock and feed the people of God. Honour there is shown in listening, in gratitude and in prayer.", y)
        y = self.item("<i>Shuleni na kazini</i>: at school and at work", "Teachers and supervisors form discipline, excellence and character. Formation received well today becomes leadership carried well tomorrow.", y)
        y = self.item("<i>Taifani</i>: in the nation", "Lawful authority orders public life. The believer responds with prayer and honour, and with obedience that stops only where God has forbidden.", y)

        # 20 WILLINGLY, NOT BY FORCE
        y = self.content_head("3.3 Willingly, not by force")
        y = self.para("Submission is a willing placing of oneself under rightful authority. <i>Haujalazimishwa. Moyo umeamua, mwili umekubali na roho imesimama kwa amani chini ya utaratibu wa Mungu.</i>", "body", MX, y - 6, CW)
        y = self.para("Where willingness is absent, an instruction may still be enforced, yet enforcement is costly and the heart learns slowly. A willing heart travels lighter. It hears correction without suspicion. It learns faster, and it carries peace into rooms where a forced heart carries argument.", "body", MX, y - 8, CW)
        y = self.para("Submission is not weakness. It takes strength to bring the heart under God when pride wants a public victory. It takes maturity to honour an imperfect leader while still loving truth. It takes faith to believe that God sees the hidden posture and rewards in His time.", "body", MX, y - 8, CW)
        y = self.para("A submitted generation is not a dull generation. Joy remains. Fire remains. Song remains. The difference is that fire now burns in order, and zeal has learned to listen before it leaps.", "body", MX, y - 8, CW)
        y = self.open_block(y - 14, "FROM THE MESSAGE", "Fire in order", "<i>Moto ukiwa chini ya Mungu, huangaza bila kuchoma nyumba.</i> A submitted generation still burns. The fire has simply learned to burn in the order of God.")

        # 21 SITTING OUTSIDE, STANDING INSIDE
        self.new_page()
        y = self.heading_block("3.4 Sitting outside, standing inside")
        y = self.photo(R("kneeling-prayer.jpg"), y - 4, 225, treatment="fade_lr")
        y = self.para("A small child grew tired of being told to sit. Father said sit, mother said sit, and at last the body came down. Then the child announced that the inside was still standing. The room may have laughed, yet heaven teaches us through the sentence. The body had obeyed, while the heart was still arguing.", "body", MX, y, CW)
        y = self.para("Many believers know that address. The feet stand in the choir, the hands serve at church and the mouth says yes, yet inside there is a long complaint. <i>Mbona mimi, mbona hapa, mbona sasa?</i> God looks deeper than movement. He receives the spirit in which a thing is done. Submission begins when the inner argument bows.", "body", MX, y - 8, CW)
        y = self.item("The body, the mouth, the heart", "The body can be present while the heart is far away. The mouth can say yes while carrying a hidden complaint. The heart is the place where true submission is born, and the heart is where God is working first.", y - 6)

        # 22 DIVIDER 04
        self.divider("04", "Under Authority<br/>Before In Authority", "The heart is willing. Scripture now shows why the submitted life can resist darkness, and why Jesus is the pattern.")

        # 23 THE JOURNEY OF POSTURE
        y = self.content_head("4.1 The journey of posture")
        y = self.para("The capacity of a life grows where the heart accepts formation. The teaching moves a believer from an old posture to a formed posture, area by area.", "body", MX, y - 6, CW)
        y = self.item("Authority", "The old posture receives authority as a claim of the self. The formed posture receives authority as a gift from God.", y - 6)
        y = self.item("Power", "The old posture lets ability seek its own expression. The formed posture lets ability move under permission.", y)
        y = self.item("Submission", "The old posture sees submission as weakness or delay. The formed posture sees submission as strength and preparation.", y)
        y = self.item("Resistance to evil", "The old posture copies words without covering. The formed posture submits first, and then resists.", y)
        y = self.item("Leadership", "The old posture grasps for a place. The formed posture carries a trust in humility.", y)
        y = self.para("A person can only exercise authority to the measure in which that person is under authority. How a son honours his parents and how a daughter receives correction today will speak loudly when responsibility comes tomorrow.", "body", MX, y - 6, CW)

        # 24 THE DAMASCUS ROAD
        y = self.content_head("4.2 The Damascus road")
        y = self.para("Saul travelled with letters and with power to bind believers, yet on the road he met a higher authority. The light stopped him. The voice questioned him. The man who had come to arrest others was led by the hand into the city.", "body", MX, y - 6, CW)
        y = self.para("There he waited and prayed, and he received instruction through Ananias. Authority that has met God learns to listen before it speaks.", "body", MX, y - 8, CW)
        y = self.para("Ananias had to submit as well. The Lord sent him to a man who had been arresting believers, and Ananias answered honestly, then he went. He laid hands on Saul, called him brother and watched the persecutor become a preacher. Two men met under one authority on that day, and the church received an apostle.", "body", MX, y - 8, CW)
        y = self.scripture("Acts 9:6", "Lord, what wilt thou have me to do?", "The question of a stopped man. Saul arrived with his own orders, and he left the road asking for the orders of Another.", y - 12)
        y = self.open_block(y - 8, "FROM THE MESSAGE", "Led by the hand", "The man who came to bind others was led by the hand. God still leads strong people that way, until their strength has learned submission.")

        # 25 THE CENTURION
        y = self.content_head("4.3 The centurion understood")
        y = self.para("A Roman centurion sent word to Jesus concerning his servant. His faith astonished Jesus because the man understood how authority works. He lived under command, and soldiers lived under his command. A word sent from his mouth moved because his own life stood in an ordered chain.", "body", MX, y - 6, CW)
        y = self.para("The centurion did not ask Jesus to travel to his house. He confessed that he was not worthy for Jesus to come under his roof. Speak the word only, he said, and my servant shall be healed. He knew that a word sent by one who carries authority does not lose strength with distance, because the authority travels with the word.", "body", MX, y - 8, CW)
        y = self.scripture("Matthew 8:9", "For I am a man under authority, having soldiers under me: and I say to this man, Go, and he goeth; and to another, Come, and he cometh.", "<i>Neno la mtu aliye chini ya mamlaka hubeba mwelekeo, utulivu na nguvu.</i>", y - 12)
        y = self.para("The principle is plain for every believer. A person under authority speaks and things move, not because the person is loud, but because heaven recognises the order behind the voice.", "body", MX, y, CW)

        # 26 THE SONS OF SCEVA AND THE ORDER OF JAMES
        y = self.content_head("4.4 The sons of Sceva")
        y = self.para("The sons of Sceva tried to use the name of Jesus as a formula. The evil spirit answered with a question that still exposes empty religion. Jesus was known, and Paul was known, yet the men themselves were unknown in that realm. <i>Yesu anajulikana, Paulo anajulikana, lakini wewe umesimama chini ya nani?</i> Words without submission could not carry the weight of that battle.", "body", MX, y - 6, CW)
        y = self.para("Satan also met boundaries around Job. He could touch only what God permitted. Darkness understands limits even when believers ignore them. James therefore gives the order of victory.", "body", MX, y - 8, CW)
        y = self.scripture("James 4:7", "Submit yourselves therefore to God. Resist the devil, and he will flee from you.", "<i>Kunyenyekea hutangulia, upinzani hufuata, na adui hukimbia.</i>", y - 12)
        self.photo(R("doorway-light.jpg"), y - 8, 180, treatment="feather")

        # 27 REFLECTIONS FROM THE MESSAGE
        self.new_page()
        y = self.heading_block("4.5 Reflections from the message")
        y = self.para("These sayings are handles for carrying the teaching through the week.", "body", MX, y - 4, CW)
        y -= 18
        quotes = ["He that can submit to authority can be given authority.",
                  "<i>Mungu huangalia mtazamo wa moyo kabla hajapima ukubwa wa huduma.</i>",
                  "You can only exercise authority to the extent that you are under authority.",
                  "God does not look only at the action. He looks at the attitude of the heart with which the action is carried."]
        for q in quotes:
            self.para(q, "quote", MX + 18, y - 16, CW - 36)
            self.para('<font color="#2e3bd8"><b>FROM THE CAMP MESSAGE</b></font>', "label", MX + 18, y - 72, 220)
            c.setFillColor(TEAL); c.rect(MX, y - 94, 4, 78, stroke=0, fill=1)
            y -= 124

        # 28 DIVIDER 05
        self.divider("05", "Those Who Submitted<br/>and Rose", "The pattern becomes people. Samuel, Joseph, Ruth and David walked this road, while others fell through rebellion.")

        # 29 SAMUEL AND Joseph
        y = self.content_head("5.1 Samuel and Joseph")
        y = self.item("Samuel", "Samuel learned the voice of God under Eli. Eli carried deep failure in his own house, yet God still used the old priest to teach the boy how to answer. <i>Nena Bwana, maana mtumishi wako anasikia.</i> The sentence was learned under a flawed authority, and a prophet was formed.", y - 4)
        y = self.item("Joseph", "Joseph submitted to his father, served Potiphar with excellence and remained faithful in prison. Each place looked lower than the dream, yet each place became a stair. The house taught him stewardship. The prison taught him endurance. The palace received a man already formed.", y)
        y = self.para("Samuel and Joseph both served in places they did not choose. Samuel did not choose the house of Eli, and Joseph did not choose the house of Potiphar or the prison. Neither man wasted the place. They served the place, and the place formed them for what was coming.", "body", MX, y - 8, CW)
        y = self.para("God hides the vessel while He forms the vessel. The hidden season is not a wasted season, and faithfulness in a low place is never lost in heaven.", "body", MX, y - 8, CW)

        # 30 Ruth AND David
        y = self.content_head("5.2 Ruth and David")
        y = self.item("Ruth", "Ruth followed Naomi, an empty and grieving mother in law, into an unknown land. She did not follow comfort. She followed covenant. Doors of destiny opened in a foreign field for a woman who chose loyalty over ease.", y - 4)
        y = self.item("David", "David refused to kill Saul, though Saul hunted him and though opportunity stood close. David honoured the anointing on Saul and waited for God to settle the throne. The hand that refused revenge in the cave was later trusted with a kingdom.", y)
        y = self.para("Ruth and David both refused a shortcut. Ruth could have returned to Moab, and David could have taken the throne by his own hand in the cave. Submission kept Ruth walking with Naomi, and submission kept the sword of David in its place. God settled both stories in His time.", "body", MX, y - 8, CW)
        y = self.open_block(y - 14, "FROM THE MESSAGE", "The submitted rise", "<i>Moyo unaokubali kufundishwa leo ndio moyo unaoaminiwa kuongoza kesho.</i> The heart that accepts teaching today is the heart that is trusted to lead tomorrow.")

        # 31 WHEN REBELLION FOUND A VOICE
        y = self.content_head("5.3 When rebellion found a voice")
        y = self.para("Rebellion rarely introduces itself honestly. In Eden it came as a suggestion to Adam and Eve. With Miriam and Aaron it came through facts about the marriage of Moses, yet the issue before God was their handling of His appointed servant. With Korah it sounded spiritual, as if every voice carried the same placement. Scripture leaves each warning without decoration.", "body", MX, y - 6, CW)
        y = self.para("In Eden the first battle was over a word. The serpent did not begin by denying that God existed. He began by questioning what God had said, and whether God could be trusted. When the word of the highest authority is doubted, rebellion has already entered, long before the hand touches the fruit.", "body", MX, y - 8, CW)
        y = self.para("<i>Ukweli unaosemwa kwa roho ya uasi bado unaweza kuumiza, kwa sababu mdomo umesema lakini moyo umekataa utaratibu wa Mungu.</i> A believer must learn to ask more than whether a sentence is factual. The deeper question concerns the spirit carrying the sentence, and the authority touched by the sentence.", "body", MX, y - 8, CW)
        y = self.para("Lucifer fell through rebellion, and his kingdom still runs on that one fuel. Every act of rebellion gives that old school another student. Every act of submission gives heaven another witness. <i>Chagua shule ya ufalme wa nuru, na ukataa kiburi kinachojificha ndani ya sauti ya kawaida.</i>", "body", MX, y - 8, CW)

        # 32 THE PATTERN OF Jesus
        y = self.content_head("5.4 The pattern of Jesus")
        y = self.para("Jesus gives the pattern its face. The Creator became subject to Mary and Joseph at Nazareth. He received baptism from John, though John confessed his own need. He listened to the Father and spoke what the Father taught. Even where He could have asserted His rights, He chose the path that fulfilled righteousness.", "body", MX, y - 6, CW)
        y = self.scripture("Philippians 2", "He humbled Himself and became obedient unto death, even the death of the cross. Wherefore God also hath highly exalted Him.", "<i>Kabla ya kuinuliwa kulikuwa na kuinama, na kabla ya jina kupewa sifa kulikuwa na moyo uliokubali.</i>", y - 12)
        y = self.para("Submission is the pathway to exaltation, and the exaltation remains in the hand of God. <i>Mungu humwinua mtu kwa wakati wake, na kuinuliwa kwake hakuhitaji mikono ya kiburi.</i>", "body", MX, y, CW)
        watch = ["A correction that touches pride and asks for a quiet heart.",
                 "An instruction that seems small yet reveals the inner posture.",
                 "A season where God hides the vessel while forming the vessel.",
                 "A right that can be surrendered without surrendering truth."]
        yy = y - 8
        for entry in watch:
            self.para(entry, "body9", MX + 16, yy - 2, CW - 16)
            c.setFillColor(CYAN); c.rect(MX, yy - 13, 6, 6, stroke=0, fill=1); yy -= 24
        self.photo(R("shepherd.jpg"), yy - 12, 165, treatment="fade_top_bottom")

        # 33 DIVIDER 06
        self.divider("06", "Recognise, Honour<br/>and Carry", "The teaching now comes home to parents, church, school, work and nation, and ends with seven days of practice.")

        # 34 RECOMMENDATIONS FOR THE ROAD
        y = self.content_head("6.1 Recommendations for the road")
        y = self.para("Recognition comes first. Honour becomes practical. Then the submitted heart learns to carry authority as a trust from God.", "body", MX, y - 6, CW)
        y = self.item("<i>Tambua</i>: recognise", "Name the authority God has placed over you at home, at church, at school, at work and in the nation. Recognition makes honour specific.", y - 6)
        y = self.item("<i>Heshimu</i>: honour", "Let honour become practical through listening, gratitude, prayer and prompt obedience. Honour is a practice before it is a feeling.", y)
        y = self.item("<i>Kataa kwa heshima</i>: decline with honour", "Decline what God forbids in the manner of Daniel, with clarity and without rebellion. The refusal itself must carry the spirit of heaven.", y)
        y = self.item("<i>Hudumu kwa siri</i>: serve in secret", "Choose hidden service under another vision, and let God train the heart away from applause. Secret faithfulness is a school no platform can replace.", y)
        y = self.item("<i>Beba kwa unyenyekevu</i>: carry with humility", "When responsibility comes, serve people and remember that authority belongs to God. The one who remembers the Giver stays tender.", y)

        # 35 THE DANIEL WAY
        y = self.content_head("6.2 The Daniel way")
        y = self.para("Only God receives unlimited obedience. A sinful instruction must never be carried simply because it came through a human office.", "body", MX, y - 6, CW)
        y = self.para("Daniel shows the posture of heaven. He purposed in his heart, approached the officer with respect and offered another path. The apostles refused to stop preaching, yet they did so without insult and without rebellion. Joseph ran from the wife of Potiphar because the request stood outside the word of God.", "body", MX, y - 8, CW)
        y = self.para("Daniel was a young man in a foreign palace, far from home and surrounded by pressure to eat, to bow and to become Babylonian. He purposed in his heart before the test arrived. Because the decision was settled in private, the refusal could be spoken in public without anger and without fear.", "body", MX, y - 8, CW)
        y = self.para("A believer may decline what God has forbidden. The decline must carry honour, clarity and courage. <i>Kukataa dhambi hakuhitaji dharau, na heshima haimaanishi kukubali kila amri.</i> The spirit of the refusal reveals the kingdom ruling the heart.", "body", MX, y - 8, CW)
        y = self.open_block(y - 14, "FROM THE MESSAGE", "Only God", "God alone receives unlimited obedience. Every other authority is honoured within the boundary of His word.")

        # 36 SEVEN DAYS OF WALKING IT OUT
        y = self.content_head("6.3 Seven days of walking it out")
        y = self.para("Each day carries Scripture and one simple response. <i>Usisome tu ili ujue zaidi. Soma ili ubadilike, na ubadilike ili ubebe moto bila kupoteza msimamo.</i>", "body", MX, y - 6, CW)
        days = [("<i>Siku</i> 1: Romans 13", "Thank God for the authorities He has placed over you."),
                ("<i>Siku</i> 2: Luke 2", "Confess where the heart is still standing inside."),
                ("<i>Siku</i> 3: Matthew 8", "Honour one authority figure with prompt obedience."),
                ("<i>Siku</i> 4: James 4", "Submit to God afresh, then resist the enemy."),
                ("<i>Siku</i> 5: Daniel 1", "Prepare a respectful refusal for any forbidden line."),
                ("<i>Siku</i> 6: Philippians 2", "Serve in secret under the vision of another person."),
                ("<i>Siku</i> 7: Psalm 24", "Speak the declaration aloud at your gate.")]
        for head, body in days:
            y = self.item(head, body, y - 2)

        # 37 FINAL NOTES AND THE DECLARATION
        y = self.content_head("6.4 Final notes")
        y = self.para("Authority is often exercised through words. Speak life. Give clear direction. Correct without crushing. <i>Maneno ya kiongozi aliye chini ya Mungu hujenga, huongoza na huponya.</i>", "body", MX, y - 6, CW)
        y = self.para("Your turn to lead will come in a classroom, a choir, a family, a business, a church or a nation. Carry authority as Jesus carried it. Serve people, protect the vulnerable, teach truth and advance the Kingdom. Delegated authority remains borrowed, and the one who remembers the Giver stays tender. The one who forgets becomes harsh.", "body", MX, y - 8, CW)
        y = self.para('<font color="#2e3bd8"><b>THE DECLARATION</b></font>', "label", MX, y - 14, CW)
        y = self.item("01", "<i>Niko chini ya mamlaka.</i> My heart recognises what God has placed over me, and my submission will be willing.", y - 4)
        y = self.item("02", "<i>Nitakataa dhambi bila kuasi.</i> God alone receives my unlimited obedience, and honour will guard my refusal.", y)
        y = self.item("03", "<i>Nitabeba mamlaka kwa unyenyekevu.</i> Whatever God entrusts to me will serve people and glorify Him.", y)

        # 38 MY AUTHORITY MAP
        y = self.content_head("6.5 My authority map")
        y = self.para("Write slowly and honestly. This page turns the teaching into a personal response before God.", "body", MX, y - 6, CW)
        prompts = ["The authorities God has placed over me, and how I will honour each one",
                   "Where my heart is still standing inside, and my prayer about it",
                   "The authority God is preparing me for, and the submission required of me now"]
        yy = y - 12
        for prompt in prompts:
            yy = self.para(f"<b>{prompt}</b>", "body9", MX, yy, CW)
            c.setStrokeColor(LINEC)
            c.line(MX, yy - 18, MX + CW, yy - 18); c.line(MX, yy - 42, MX + CW, yy - 42); c.line(MX, yy - 66, MX + CW, yy - 66)
            yy -= 128

        # 39 CLOSING
        self.new_page(dark=True); self.ribbons(top=True, bottom=True)
        self.para('<font color="#bfeaff"><b>CHRISCO YOUTH AFLAME</b></font>', "labelw", MX, H - 58, CW)
        y = self.para("A Generation Rescued,<br/>A Generation Sent", "h_big", MX, H - 96, CW)
        y = self.para("Generation being rescued, the gate is not a place of shame. The gate is where watchmen are made. Submit at the gate, and in the time of God He will trust you with the keys of the city.", "white", MX, y - 14, CW)
        y = self.para("<i>Simama langoni kwa moyo ulionyenyekea. Bwana akikuinua, inuka ukiwa bado na moyo wa mtumishi.</i>", "scripture", MX, y - 8, CW)
        y -= 22
        self.rule_gradient(MX, y, 150); y -= 28
        self.para('<font color="white"><b>CHRISCO Youth Aflame</b></font>', "white", MX, y, 220)
        self.para('<font color="#aeb8ff">Under CHRISCO Fellowship of Churches Worldwide</font>', "small", MX, y - 16, 220)
        self.para('<font color="white">Pastor Joel Karanja</font>', "white", MX + 300, y, 180)
        self.para('<font color="#aeb8ff">CHRISCO NYABOKEKI Youth Camp<br/>Litein Senior School, Kericho County</font>', "small", MX + 300, y - 16, 180)
        c.setFillColor(HexColor("#aeb8ff")); c.setFont("Mont", 7.5)
        c.drawCentredString(W / 2, 30, "1 DECEMBER 2026")

        self.c.save()
        print(f"Built {OUT} with {self.page} pages, {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    Book().build()
