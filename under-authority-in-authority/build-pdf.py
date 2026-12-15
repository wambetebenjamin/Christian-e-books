#!/usr/bin/env python3
"""Build the A4 PDF replica edition of Under Authority, In Authority.

Design language replicated from the supplied file: topic nice.pdf
Royal blue gradient, sweeping cyan to lime ribbons, numbered items,
gradient rules, photo grids, light lavender cards and blue divider pages.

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
from PIL import Image as PILImage, ImageDraw, ImageFilter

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

def style(name, **kw):
    base = dict(fontName="Mont", fontSize=9.2, leading=14.2, textColor=INK, alignment=TA_JUSTIFY)
    base.update(kw)
    return ParagraphStyle(name, **base)

ST = {
    "body": style("body"),
    "body9": style("body9", fontSize=8.8, leading=13.4, alignment=TA_LEFT),
    "small": style("small", fontSize=8.2, leading=12.2, textColor=MUTED, alignment=TA_LEFT),
    "white": style("white", textColor=white, alignment=TA_LEFT),
    "h_sec": style("h_sec", fontName="Mont-Bold", fontSize=19, leading=23, textColor=BLUE),
    "h_big": style("h_big", fontName="Mont-Bold", fontSize=40, leading=42, textColor=white, alignment=TA_LEFT),
    "h_cover": style("h_cover", fontName="Mont-Bold", fontSize=43, leading=45, textColor=white, alignment=TA_LEFT),
    "h_cover2": style("h_cover2", fontName="Mont-Bold", fontSize=55, leading=57, textColor=white, alignment=TA_LEFT),
    "label": style("label", fontName="Mont-Bold", fontSize=7.2, leading=9, textColor=BLUE),
    "labelw": style("labelw", fontName="Mont-Bold", fontSize=7.2, leading=9, textColor=HexColor("#9ee7ff")),
    "quote": style("quote", fontName="Mont-Italic", fontSize=10, leading=15, textColor=INK, alignment=TA_LEFT),
    "scripture": style("scripture", fontName="Mont-Italic", fontSize=11.5, leading=17, textColor=white),
    "num": style("num", fontName="Mont", fontSize=23, leading=26, textColor=BLUE, alignment=TA_LEFT),
}

class Book:
    def __init__(self):
        self.c = canvas.Canvas(OUT, pagesize=A4)
        self.c.setTitle("Under Authority, In Authority. Pastor Joel Karanja. CHRISCO Youth Aflame")
        self.c.setAuthor("Pastor Joel Karanja")
        self.page = 0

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

    def img_cover(self, path, x, y, w, h):
        c = self.c
        im = PILImage.open(path); iw, ih = im.size
        scale = max(w / iw, h / ih); dw, dh = iw * scale, ih * scale
        c.saveState()
        p = c.beginPath(); p.rect(x, y, w, h); c.clipPath(p, stroke=0, fill=0)
        c.drawImage(path, x + (w - dw) / 2, y + (h - dh) / 2, width=dw, height=dh, mask="auto")
        c.restoreState()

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
            base = PILImage.new("RGB", (tw, th), (255, 255, 255))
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

    def header(self):
        c = self.c
        c.setFillColor(BLUE); c.setFont("Mont-Bold", 7)
        c.drawString(MX, H - 36, "CHRISCO YOUTH AFLAME")
        c.setFillColor(MUTED); c.setFont("Mont", 6.4)
        c.drawCentredString(W / 2 + 18, H - 30, "UNDER AUTHORITY, IN AUTHORITY")
        c.setFillColor(NAVY); c.setFont("Mont-Bold", 7)
        c.drawRightString(W - MX, H - 36, "PASTOR Joel KARANJA")
        self.rule_gradient(MX, H - 48, CW)

    def footer(self, dark=False):
        c = self.c
        if not dark: self.rule_gradient(MX, 48, CW)
        col = white if dark else MUTED
        c.setFillColor(col); c.setFont("Mont", 7.5)
        c.drawString(MX, 33, f"{self.page:02d}")
        c.setFont("Mont", 6.4)
        c.drawCentredString(W / 2, 33, "CHRISCO NYABOKEKI Youth Camp, Litein Senior School, Kericho County")
        c.setFont("Mont-Bold", 6.4)
        c.drawRightString(W - MX, 33, "1 DECEMBER 2026")

    def heart_check(self, y_top, title, text, h=88):
        c = self.c
        self._fill_shape(MX, y_top - h, CW, h, "leaf", SOFT, r=22)
        c.setFillColor(CYAN); c.rect(MX + 14, y_top - h + 14, 4, h - 28, stroke=0, fill=1)
        self.para('<font color="#2e3bd8"><b>HEART CHECK</b></font>', "label", MX + 30, y_top - 18, CW - 60)
        yy = self.para(f"<b>{title}</b>", "body9", MX + 30, y_top - 32, CW - 60)
        self.para(text, "body9", MX + 30, yy - 4, CW - 60)
        return y_top - h - 14

    def blue_strip(self, y_top, title, text, h=84):
        c = self.c
        self._fill_shape(MX, y_top - h, CW, h, "leaf", BLUE, r=22)
        self.para(f'<font color="#9ee7ff"><b>{title}</b></font>', "labelw", MX + 22, y_top - 20, CW - 44)
        self.para(f'<font color="white">{text}</font>', "white", MX + 22, y_top - 36, CW - 44)
        return y_top - h - 14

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
            self.c.setFillColor(white); self.c.rect(0, 0, W, H, stroke=0, fill=1)
            self.header(); self.footer()

    def divider(self, number, title_markup, storyline=""):
        self.new_page(dark=True); self.ribbons(top=True, bottom=True)
        c = self.c
        y = H * 0.34
        y = self.para(number, "h_big", MX, y + 45, CW)
        y = self.para(title_markup, "h_big", MX, y - 4, CW)
        if storyline:
            self.para(f'<font color="#dfe6ff">{storyline}</font>', "white", MX, y - 14, CW - 90)

    def heading_block(self, title):
        """Blue header band like 4.2 in template, white page below."""
        c = self.c
        c.setFillColor(white); c.rect(0, 0, W, H, stroke=0, fill=1)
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
        c = self.c
        box_h = 116
        self._fill_shape(MX, y - box_h, CW, box_h, "leaf", BLUE, r=26)
        c.setFillColor(TEAL)
        try: c.setFillAlpha(0.30)
        except Exception: pass
        c.circle(MX + CW - 30, y - 6, 62, stroke=0, fill=1)
        try: c.setFillAlpha(1)
        except Exception: pass
        self.para(ref.upper(), "labelw", MX + 18, y - 16, CW - 36)
        self.para(text, "scripture", MX + 18, y - 34, CW - 36)
        self.para(flow, "white", MX + 18, y - 80, CW - 36)
        return y - box_h - 16

    # ---------- pages ----------
    def build(self):
        c = self.c
        # 1 COVER: a premium bestseller cover. The title and the author dominate.
        self.new_page(dark=True); self.ribbons(top=True)
        self.para('<font color="#bfeaff"><b>CHRISCO YOUTH AFLAME</b></font>', "labelw", MX, H - 64, CW)
        self.rule_gradient(MX, H - 80, 150)
        y = self.para("UNDER<br/>AUTHORITY,<br/>IN AUTHORITY", "h_cover2", MX, H - 118, CW)
        y = self.para('<i>Chini ya mamlaka, ndani ya mamlaka</i>', "scripture", MX, y - 14, CW)
        y = self.para('<font color="#c9d1ff">UNDERSTANDING SPIRITUAL AUTHORITY AND SUBMISSION</font>', "small", MX, y - 14, CW)
        c.setFillColor(TEAL); c.rect(MX, y - 78, 4, 32, stroke=0, fill=1)
        self.para('<i>God is rescuing a generation who in their time will be answers.</i>', "scripture", MX + 18, y - 44, CW - 150)
        c.setFillColor(DEEP); c.rect(0, 0, W, 150, stroke=0, fill=1)
        self.img_fade(IMG("relevant", "worship-congregation.jpg"), 0, 118, W, 268, fade_top=64, fade_bottom=56, bg="pagegrad")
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

        # 2 OPENING SUMMARY
        self.new_page(dark=True)
        c.setFillColor(white); c.rect(0, 0, W, H - 185, stroke=0, fill=1)
        c.setFillColor(MUTED); c.setFont("Mont", 7.5); c.drawString(MX, 33, "02")
        self._fill_shape(0, H - 197, W, 197, "bandwave", BLUE2, amp=10)
        self.ribbons(top=True)
        c.setFillColor(HexColor("#9ee7ff")); c.setFont("Mont-Bold", 7)
        c.drawString(MX, H - 36, "CHRISCO YOUTH AFLAME")
        c.setFillColor(white); c.setFont("Mont-Bold", 7)
        c.drawRightString(W - MX, H - 36, "PASTOR Joel KARANJA")
        self.para("Opening<br/>Summary", "h_big", MX, H - 58, CW)
        self.img_oval(IMG("relevant", "bible-study.jpg"), MX, H - 356, 150, 158)
        colw = (CW - 168 - 24) / 2
        x1 = MX + 174; x2 = x1 + colw + 24
        txt1 = "God is rescuing a generation, and the rescued will become answers in their own time. They will answer in their homes. They will answer in school, in church and in the life of the nation. <i>Kizazi hiki hakitaokolewa ili kibaki kimya. Kitasimama mahali pake na kubeba nuru ya Kristo kwa ujasiri.</i>"
        txt1b = "Such a generation must understand authority. A young person can be gifted and still be out of order. A voice can be strong and still lack permission. Every authority that truly stands has come from God, and every heart that learns to stand under God will know how to carry what God entrusts to it."
        txt2 = "The message follows Scripture from Eden to the early church. It begins with God who rules. It comes to Jesus who submitted. It then calls every believer to recognise rightful authority, to submit from the heart and to carry authority with humility."
        txt2b = "<i>Moyo unaojua kunyenyekea leo ndio moyo unaoweza kuaminiwa kesho.</i> Today the heart learns. Tomorrow the hand may lead. Between learning and leading stands the gate, and at the gate the watchman first submits."
        y = H - 218
        y1 = self.para(txt1, "body9", x1, y, colw); self.para(txt1b, "body9", x1, y1 - 8, colw)
        y2 = self.para(txt2, "body9", x2, y, colw); y2 = self.para(txt2b, "body9", x2, y2 - 8, colw)
        self.rule_gradient(x2, min(y1, y2) - 24, colw)
        # curved photo strip and camp ground panel fill the lower page
        self.img_fade(IMG("relevant", "open-door.jpg"), MX, 292, CW, 128, fade_bottom=48, clip="sweep")
        c.setFillColor(SOFT); c.roundRect(MX, 108, CW, 158, 16, stroke=0, fill=1)
        self.para('<font color="#2e3bd8"><b>FROM THE CAMP GROUND</b></font>', "label", MX + 22, 246, CW - 44)
        camp = [("Occasion", "CHRISCO NYABOKEKI Youth Camp"), ("Venue", "Litein Senior School, Kericho County"), ("Message by", "Pastor Joel Karanja, CHRISCO Youth Aflame")]
        colw3 = (CW - 44 - 24) / 3
        for i, (t, b) in enumerate(camp):
            x = MX + 22 + i * (colw3 + 12)
            self.para(f"<b>{t}</b>", "body9", x, 224, colw3)
            self.para(b, "body9", x, 206, colw3)
        self.para("God is rescuing a generation who in their time will be answers. This book carries that camp word into homes, schools, churches and the nation.", "body9", MX + 22, 168, CW - 44)
        c.setFillColor(MUTED); c.setFont("Mont", 6.4)
        c.drawCentredString(W / 2, 33, "CHRISCO NYABOKEKI Youth Camp, Litein Senior School, Kericho County")
        c.setFillColor(MUTED); c.setFont("Mont-Bold", 6.4)
        c.drawRightString(W - MX, 33, "1 DECEMBER 2026")
        # bottom ribbon sweep
        self.c.setStrokeColor(HexColor("#bcd8fb")); self.c.setLineWidth(20)
        p = self.c.beginPath(); p.moveTo(W * 0.55, -30); p.curveTo(W * 0.70, 60, W * 0.86, 30, W + 40, 130); self.c.drawPath(p, stroke=1, fill=0)

        # 3 KEY OUTCOMES
        self.new_page()
        self.img_fade(IMG("relevant", "worship-youth.jpg"), MX, H - 302, CW, 248, fade_bottom=62, clip="sweep")
        y = H - 330
        y = self.para("WHAT THIS BOOK WILL BUILD", "label", MX, y, CW)
        y = self.para("Key Outcomes", "h_sec", MX, y - 4, CW)
        y = self.numbered_grid([
            ("", "A clear understanding of authority and the difference between authority and power."),
            ("", "A willing heart that submits to God and honours the authority God has placed over it."),
            ("", "Biblical courage to resist the devil from a submitted position, just as James teaches."),
            ("", "Humility to carry future authority as a trust from God and as service to people."),
        ], y - 12)
        left = "The teaching is drawn from Pastor Joel Karanja's sermon notes and from the spoken message at camp. The spoken illustrations have been kept close to the preaching, because the pictures carry the teaching into everyday life. A traffic officer, a thief entering a house and a child answering a parent all open the same door."
        right = "At the end there is a seven day guide for personal devotion. Each day carries Scripture, a heart check and one simple act of obedience. <i>Usisome tu ili ujue zaidi. Soma ili ubadilike, na ubadilike ili ubebe moto bila kupoteza msimamo.</i>"
        colw = (CW - 26) / 2
        yl = self.para(left, "body9", MX, y - 10, colw); yr = self.para(right, "body9", MX + colw + 26, y - 10, colw)
        self.blue_strip(min(yl, yr) - 16, "THE FOUNDATION, ROMANS 13:1", "<i>Hakuna mamlaka ila ile imetoka kwa Mungu.</i> There is no authority except that which has come from God, and the authority that exists has been placed by Him.", 84)

        # 4 CONTENTS
        self.new_page(dark=True); self.ribbons(top=True)
        y = self.para("Table of<br/>Contents", "h_big", MX, H - 190, CW)
        contents = [
            ("A Generation Being Rescued", "05"), ("What Authority Truly Is", "08"),
            ("Submission From the Heart", "12"), ("Under Authority Before In Authority", "15"),
            ("Those Who Submitted and Rose", "19"), ("Recognise, Honour and Carry", "23"),
        ]
        yy = y - 44
        for title, num in contents:
            self.para(f'<font color="white">{title}</font>', "body", MX, yy, CW - 70)
            c.setFillColor(white); c.setFont("Mont-Bold", 9); c.drawRightString(W - MX, yy - 12, num)
            self.rule_gradient(MX, yy - 20, CW); yy -= 39
        self.para('<font color="#aeb8ff">CHRISCO YOUTH AFLAME. UNDER CHRISCO FELLOWSHIP OF CHURCHES WORLDWIDE</font>', "small", MX, 78, CW)
        c.setFillColor(HexColor("#aeb8ff")); c.setFont("Mont", 6.4)
        c.drawCentredString(W / 2, 52, "Pastor Joel Karanja, CHRISCO NYABOKEKI Youth Camp, Litein Senior School, Kericho County")

        # 5 divider 01
        self.divider("01", "A Generation<br/>Being Rescued", "The story begins at camp in Kericho, where God spoke of a rescued generation that would become answers in its time.")
        # 6 section 1
        self.new_page()
        self.img_fade(IMG("relevant", "Kericho-tea.jpg"), MX, H - 250, CW, 190, fade_bottom=52, clip="sweep")
        y = H - 268
        y = self.para("1.1 The gate and the watchman", "h_sec", MX, y, CW)
        y = self.para("There is a gate in this teaching, and there is a watchman standing at the gate. The watchman does not begin by commanding the city. He begins by honouring the authority that placed him there. <i>Kama mlinzi wa lango, kwanza anasimama chini ya utaratibu wa lango. Ndipo anaaminiwa kulinda lango hilo.</i> His strength is not seen in noise. His strength is seen in order.", "body", MX, y - 6, CW)
        y = self.para("God is raising a generation that will be answers, and answers must be aligned. Talent can open a room and character can keep a room, yet submission gives a life its rightful place under God.", "body", MX, y - 6, CW)
        bars = [("God forms", "The hidden season teaches the heart to hear, to wait and to obey."),
                ("God aligns", "Rightful authority gives covering, correction and direction."),
                ("God entrusts", "The submitted heart can serve people without pride.")]
        colw = (CW - 36) / 3
        for i, (t, b) in enumerate(bars):
            x = MX + i * (colw + 18)
            c.setFillColor(CYAN); c.rect(x, y - 62, 2, 52, stroke=0, fill=1)
            self.para(f"<b>{t}</b>", "body9", x + 10, y - 4, colw - 10)
            self.para(b, "body9", x + 10, y - 22, colw - 10)
        y -= 84
        self.rule_gradient(MX, y, CW); y -= 16
        y = self.para("1.2 Why this matters now", "h_sec", MX, y, CW)
        y = self.para("Our generation loves speed. A clip travels fast, a gift announces itself fast and a platform can appear in one night. Scripture moves with another wisdom. God forms a vessel before He fills a vessel in public. Joseph served in a house and then in a prison. Samuel slept near the ark while learning the voice of God. David returned to the sheep after the oil had touched his head.", "body", MX, y - 6, CW)
        y = self.para("<i>Mungu hafanyi haraka ya kumtuma mtu ambaye bado hajafundishwa kukaa chini yake.</i> The seasons of being under are not wasted seasons. They are the workshop of authority.", "body", MX, y - 6, CW)
        self.heart_check(y - 20, "Are you in a hidden season right now?", "Do not despise the place where God is forming you. The sheep field, the classroom and the quiet duty at home are also altars of preparation.", 88)

        # 7 section 1 continued
        self.new_page()
        y = H - 74
        y = self.para("1.3 The foundation Scripture", "h_sec", MX, y, CW)
        y = self.scripture("Romans 13:1", "Let every soul be subject unto the higher powers. For there is no power but of God: the powers that be are ordained of God.", "<i>Roho inayomcha Mungu hujifunza kusimama kwa heshima mahali ambapo Mungu ameisimamisha.</i>", y - 10)
        y = self.para("If every true authority has come from God, then response to authority is never a small matter. Resistance does not stop with the visible person. Honour does not stop there either. Both travel upward to the throne that gave the placement.", "body", MX, y - 4, CW)
        y = self.numbered_grid([
            ("Read slowly", "Let every passage in this book send you back to the Bible."),
            ("Hear the heart", "Listen for the posture God is forming, not only for information."),
            ("Name the gate", "Recognise where God is teaching you to submit in this season."),
            ("Take one step", "Turn each chapter into one act of obedience during the week."),
        ], y - 18)
        y -= 8
        y = self.para("1.4 Who this book is for", "h_sec", MX, y, CW)
        cols = [("The young believer", "Learning to follow Jesus in a loud and hurried world."),
                ("The growing leader", "Preparing to carry responsibility without losing humility."),
                ("The flame carrier", "Burning for God while standing firmly in His order.")]
        colw = (CW - 36) / 3
        for i, (t, b) in enumerate(cols):
            x = MX + i * (colw + 18)
            c.setFillColor(CYAN); c.rect(x, y - 58, 2, 48, stroke=0, fill=1)
            self.para(f"<b>{t}</b>", "body9", x + 10, y - 4, colw - 10)
            self.para(b, "body9", x + 10, y - 22, colw - 10)
        self._fill_shape(MX, 64, CW, 128, "leaf", BLUE, r=24)
        self.para('<font color="#9ee7ff"><b>AT THE GATE</b></font>', "labelw", MX + 22, 172, CW - 44)
        self.para('<font color="white">The watchman first submits at the gate, and then he is trusted to guard it. <i>Mlinzi huanza kwa kunyenyekea, ndipo anaaminiwa kulinda.</i></font>', "white", MX + 22, 156, CW - 44)

        # 8 divider 02
        self.divider("02", "What Authority<br/>Truly Is", "A rescued generation now asks a foundational question. Where does authority come from, and how is it different from power?")
        # 9 details
        self.new_page()
        y = H - 74
        left = [("Title", "Under Authority,<br/>In Authority"), ("Occasion", "CHRISCO NYABOKEKI Youth Camp"), ("Venue", "Litein Senior School, Kericho County"), ("Date", "1 December 2026"), ("Format", "Camp teaching with Scripture, illustration and response"), ("Brand", "CHRISCO Youth Aflame")]
        yy = y
        for label, val in left:
            self.para(f'<font color="#2e3bd8"><b>{label}</b></font>', "body9", MX, yy, 92)
            self.para(val, "body9", MX + 104, yy, 180); yy -= 38
        x2 = MX + 304
        y = self.para("2.1 Details", "h_sec", x2, y, CW - 304)
        y = self.para("The camp message was preached by Pastor Joel Karanja under CHRISCO Youth Aflame, part of CHRISCO Fellowship of Churches Worldwide.", "body9", x2, y - 6, CW - 304)
        y = self.para("The teaching carries the voice of the pulpit and the language of the people. English carries the explanation, and <i>Kiswahili huingia kama pumzi ya nyumbani, kikibeba hisia za moyo na uzito wa funzo.</i>", "body9", x2, y - 6, CW - 304)
        yy = min(yy, y) - 26
        self.rule_gradient(MX, yy, CW); yy -= 24
        yy = self.para("2.2 Four words that carry the teaching", "h_sec", MX, yy, CW)
        rows = [("Authority", "The right to lead, to decide and to act, given by one who is higher."),
                ("Power", "The ability to do something. Ability becomes fruitful under permission."),
                ("Delegation", "A trust placed in another hand. The trust still belongs to the giver."),
                ("Spiritual authority", "Authority received from God to serve, protect, teach and advance His Kingdom.")]
        for t, b in rows:
            self.para(f"<b>{t}</b>", "body9", MX, yy - 6, 130)
            self.para(b, "body9", MX + 148, yy - 6, CW - 148)
            yy -= 44
            c.setStrokeColor(LINEC); c.line(MX, yy + 10, MX + CW, yy + 10)
        yy = self.heart_check(yy - 6, "Who has God placed over you in this season?", "Name each person slowly and honestly, at home, at church, at school, at work and in the nation, then thank God for the covering and correction He gives through them.", 84)
        self.img_fade(IMG("relevant", "Jerusalem-gate.jpg"), MX, 62, CW, 116, fade_bottom=44, clip="sweep")

        # 10 methods and journey
        self.new_page()
        y = H - 74
        y = self.para("2.3 How the teaching speaks", "h_sec", MX, y, CW)
        y = self.para("The message teaches through pictures drawn from ordinary life:", "body", MX, y - 4, CW)
        cards = [("The raised hand", "An officer stops traffic without pushing any vehicle."),
                 ("The open house", "A thief may enter with skill, yet he enters without right."),
                 ("The camp meeting", "Singers make room when the coordinator of the meeting stands."),
                 ("The Damascus road", "Saul meets a higher authority and asks what he must do.")]
        colw = (CW - 14) / 2
        for i, (t, b) in enumerate(cards):
            x = MX + (i % 2) * (colw + 14); top = y - (i // 2) * 104
            self._fill_shape(x, top - 92, colw, 92, "leaf", SOFT, r=20)
            self.para(f"<b>{t}</b>", "body9", x + 16, top - 14, colw - 32)
            self.para(b, "body9", x + 16, top - 34, colw - 32)
        y -= 226
        self.rule_gradient(MX, y, CW); y -= 22
        y = self.para("2.4 The journey of the message", "h_sec", MX, y, CW)
        journey = [("<i>Hatua</i> 1", "God rules", "Authority begins with God and moves downward by His giving."),
                   ("<i>Hatua</i> 2", "Man receives", "Humanity receives a delegated trust and answers for its use."),
                   ("<i>Hatua</i> 3", "The heart submits", "The believer learns willing obedience under rightful covering."),
                   ("<i>Hatua</i> 4", "The servant leads", "The submitted life carries authority with humility and words of life.")]
        for step, t, b in journey:
            self.para(step, "body9", MX, y - 2, 76)
            self.para(f"<b>{t}</b>", "body9", MX + 88, y - 2, 170)
            self.para(b, "body9", MX + 272, y - 2, CW - 272)
            y -= 38; self.rule_gradient(MX, y + 8, CW)
        y = self.heart_check(y - 14, "Where is God teaching you to submit right now?", "Every believer has a gate in this season, a place where the heart is being trained before the hand is trusted with more.", 84)
        self.img_fade(IMG("relevant", "mountain-path.jpg"), MX, 66, CW, 118, fade_bottom=44, clip="sweep")

        # 11 highlights
        self.new_page()
        y = H - 74
        y = self.para("2.5 Pictures that preach", "h_sec", MX, y, CW)
        pics = [(IMG("relevant", "Jerusalem-gate.jpg"), "The gate at Jerusalem", "The watchman first submits at the gate, then he is trusted to guard it."),
                (IMG("relevant", "worship-congregation.jpg"), "A worshipping generation", "A rescued generation lifts its hands because its heart has come under God."),
                (IMG("relevant", "shepherd.jpg"), "The shepherd pattern", "True authority serves, protects and guides like a shepherd."),
                (IMG("relevant", "bible-study.jpg"), "The open Word", "Authority begins where the Word of God is opened and obeyed.")]
        colw = (CW - 12) / 2
        for i, (path, t, b) in enumerate(pics):
            x = MX + (i % 2) * (colw + 12); top = y - (i // 2) * 282
            self.img_sweep(path, x, top - 170, colw, 170, 46)
            self.para(f"<b>{t}</b>", "body9", x + 14, top - 190, colw - 28)
            self.para(b, "body9", x + 14, top - 208, colw - 28)
        self.blue_strip(174, "CARRY THIS", "Authority is mostly exercised through words. Guard the words, and guard the spirit carrying them.", 76)

        # 12 divider 03
        self.divider("03", "Submission<br/>From the Heart", "Authority has been defined. Now the teaching moves from the mind to the heart, where true submission is born.")
        # 13 comparison
        self.new_page()
        y = H - 74
        y = self.para("3.1 Obedience and submission", "h_sec", MX, y, CW)
        y = self.para("Obedience is what you do. Submission is the attitude with which you do it. God does not look only at the action. He looks at the heart with which the action is carried.", "body", MX, y - 6, CW)
        rows = [("The visible act", "The instruction is carried out where people can see it.", "The heart agrees and the spirit stays honouring."),
                ("The measure", "The task is finished and the order is fulfilled.", "<i>Moyo umekubali kabla miguu haijaanza kutembea.</i>"),
                ("The witness", "People confirm what the hands have done.", "God receives what the heart has become.")]
        yy = y - 14
        self._fill_shape(MX, yy - 26, CW, 26, "topround", BLUE, r=12)
        self.para('<font color="white"><b></b></font>', "body9", MX + 10, yy - 8, 110)
        c.setFillColor(white); c.setFont("Mont-Bold", 8)
        c.drawString(MX + 10, yy - 17, ""); c.drawString(MX + 128, yy - 17, "OBEDIENCE"); c.drawString(MX + 302, yy - 17, "SUBMISSION")
        yy -= 26
        for a, b, d in rows:
            c.setFillColor(SOFT if rows.index((a, b, d)) % 2 == 0 else white); c.rect(MX, yy - 48, CW, 48, stroke=0, fill=1)
            self.para(f"<b>{a}</b>", "body9", MX + 10, yy - 10, 108)
            self.para(b, "body9", MX + 128, yy - 10, 160)
            self.para(d, "body9", MX + 302, yy - 10, CW - 312)
            yy -= 48
        y = yy - 18
        y = self.para("3.2 Where submission is learned", "h_sec", MX, y, CW)
        homes = [("<i>Nyumbani</i>", "Parents carry a God given place of instruction, correction and blessing."),
                 ("<i>Kanisani</i>", "Pastors and leaders watch over the flock and feed the people of God."),
                 ("<i>Shuleni na kazini</i>", "Teachers and supervisors form discipline, excellence and character."),
                 ("<i>Taifani</i>", "Lawful authority orders public life and calls for prayer and honour.")]
        colw = (CW - 36) / 4
        for i, (t, b) in enumerate(homes):
            x = MX + i * (colw + 12)
            self.para(t, "body9", x, y - 4, colw)
            self.para(b, "body9", x, y - 22, colw)
        y -= 112
        y = self.para("Rightful authority must be known. Not every loud voice has been assigned to govern your life. When a believer recognises the place of each authority, honour becomes specific, practical and peaceful.", "body", MX, y, CW)
        self.img_fade(IMG("relevant", "worship-youth.jpg"), MX, 92, CW, 168, fade_bottom=54, clip="sweep")
        self.para('<font color="#62677c">A submitted generation still burns, still sings and still rejoices. The fire has simply learned to burn in the order of God.</font>', "small", MX, 76, CW)

        # 14 child story
        self.new_page()
        y = self.heading_block("3.3 Sitting outside, standing inside")
        self.img_fade(IMG("relevant", "kneeling-prayer.jpg"), MX, y - 240, CW, 240, fade_bottom=54, clip="sweep")
        y -= 260
        y = self.para("A small child grew tired of being told to sit. Father said sit, mother said sit, and at last the body came down. Then the child announced that the inside was still standing. The room may have laughed, yet heaven teaches us through the sentence. The body had obeyed, while the heart was still arguing.", "body", MX, y, CW)
        y = self.para("Many believers know that address. The feet stand in the choir, the hands serve at church and the mouth says yes, yet inside there is a long complaint. <i>Mbona mimi, mbona hapa, mbona sasa?</i> God looks deeper than movement. He receives the spirit in which a thing is done. Submission begins when the inner argument bows.", "body", MX, y - 6, CW)
        boxes = [("The body", "Can be present while the heart is far away."),
                 ("The mouth", "Can say yes while carrying a hidden complaint."),
                 ("The heart", "Is the place where true submission is born.")]
        colw = (CW - 24) / 3
        for i, (t, b) in enumerate(boxes):
            x = MX + i * (colw + 12)
            self._fill_shape(x, y - 92, colw, 82, "leaf", SOFT, r=18)
            self.para(f"<b>{t}</b>", "body9", x + 14, y - 14, colw - 28)
            self.para(b, "body9", x + 14, y - 34, colw - 28)
        y -= 112
        y = self.para("Submission is not weakness. It takes strength to bring the heart under God when pride wants a public victory.", "body", MX, y, CW)
        self.blue_strip(196, "CARRY THIS", "<i>Kunyenyekea sio udhaifu.</i> Submission is not weakness. It is the strength of a heart that has been placed under God.", 78)

        # 15 divider 04
        self.divider("04", "Under Authority<br/>Before In Authority", "The heart is willing. Scripture now shows why the submitted life can resist darkness and why Jesus is the pattern.")
        # 16 journey table
        self.new_page()
        y = H - 74
        y = self.para("4.1 The journey this teaching takes", "h_sec", MX, y, CW)
        y = self.para("The Capacity of a life grows where the heart accepts formation. The table below traces the movement of the teaching. It is a journey of posture before it becomes a journey of responsibility.", "body", MX, y - 6, CW)
        rows = [("Authority", "Received as a claim of the self", "Received as a gift from God"),
                ("Power", "Ability seeking expression", "Ability moving under permission"),
                ("Submission", "Seen as weakness or delay", "Seen as strength and preparation"),
                ("Resistance to evil", "Words copied without covering", "Submission first, then resistance"),
                ("Leadership", "A place to be grasped", "A trust to be carried in humility")]
        yy = y - 14
        self._fill_shape(MX, yy - 28, CW, 28, "topround", BLUE, r=13)
        c.setFillColor(white); c.setFont("Mont-Bold", 8)
        c.drawString(MX + 12, yy - 18, "AREA"); c.drawString(MX + 130, yy - 18, "THE OLD POSTURE"); c.drawString(MX + 312, yy - 18, "THE FORMED POSTURE")
        yy -= 28
        for i, (a, b, d) in enumerate(rows):
            c.setFillColor(SOFT if i % 2 == 0 else white); c.rect(MX, yy - 52, CW, 52, stroke=0, fill=1)
            self.para(f"<b>{a}</b>", "body9", MX + 12, yy - 12, 106)
            self.para(b, "body9", MX + 130, yy - 12, 168)
            self.para(d, "body9", MX + 312, yy - 12, CW - 324)
            yy -= 52
        y = yy - 18
        y = self.para("A person can only exercise authority to the measure in which that person is under authority. How a son honours his parents and how a daughter receives correction today will speak loudly when responsibility comes tomorrow.", "body", MX, y, CW)
        self.img_feather(IMG("relevant", "kneeling-prayer.jpg"), MX, 92, CW, 168, 24)
        self.para('<font color="#62677c">The formed posture is learned on the knees before it is ever seen on a platform.</font>', "small", MX, 76, CW)

        # 17 quotes
        self.new_page()
        y = self.heading_block("4.2 Reflections from the message")
        self.img_fade(IMG("relevant", "prayer-hands.jpg"), MX, y - 200, CW, 200, fade_bottom=50, clip="sweep")
        y -= 220
        c.setFillColor(BLUE); c.rect(MX, y - 38, CW, 38, stroke=0, fill=1)
        self.para('<font color="white">These are not decorative lines. They are handles for carrying the teaching through the week.</font>', "white", MX + 16, y - 12, CW - 32)
        y -= 56
        quotes = [("He that can submit to authority can be given authority.", IMG("relevant", "doorway-light.jpg")),
                  ("<i>Mungu huangalia mtazamo wa moyo kabla hajapima ukubwa wa huduma.</i>", IMG("relevant", "open-door.jpg")),
                  ("You can only exercise authority to the extent that you are under authority.", IMG("relevant", "mountain-path.jpg"))]
        for q, path in quotes:
            self.para(q, "quote", MX + 18, y - 16, CW - 190)
            self.para('<font color="#2e3bd8"><b>FROM THE CAMP MESSAGE</b></font>', "label", MX + 18, y - 72, 200)
            self.img_oval(path, MX + CW - 146, y - 100, 132, 92)
            self.rule_gradient(MX, y - 116, CW)
            y -= 124

        # 18 centurion and sceva
        self.new_page()
        y = H - 74
        y = self.para("4.3 The centurion and the sons of Sceva", "h_sec", MX, y, CW)
        y = self.para("A Roman centurion sent word to Jesus concerning his servant. His faith astonished Jesus because the man understood how authority works. He lived under command and soldiers lived under his command. A word sent from his mouth moved because his own life stood in an ordered chain.", "body", MX, y - 6, CW)
        y = self.scripture("Matthew 8:9", "For I am a man under authority, having soldiers under me: and I say to this man, Go, and he goeth; and to another, Come, and he cometh.", "<i>Neno la mtu aliye chini ya mamlaka hubeba mwelekeo, utulivu na nguvu.</i>", y - 8)
        y = self.para("The sons of Sceva tried to use the name of Jesus as a formula. The evil spirit answered with a question that still exposes empty religion. Jesus was known, and Paul was known, yet the men themselves were unknown in that realm. <i>Yesu anajulikana, Paulo anajulikana, lakini wewe umesimama chini ya nani?</i> Words without submission could not carry the weight of that battle.", "body", MX, y - 4, CW)
        y = self.para("Satan also met boundaries around Job. He could touch only what God permitted. Darkness understands limits even when believers ignore them. James therefore gives the order of victory.", "body", MX, y - 6, CW)
        y = self.scripture("James 4:7", "Submit yourselves therefore to God. Resist the devil, and he will flee from you.", "<i>Kunyenyekea hutangulia, upinzani hufuata, na adui hukimbia.</i>", y - 8)
        self.heart_check(y - 2, "Submit first, then resist", "Victory in this Kingdom begins on the knees. The heart that has bowed to God can stand against darkness without fear.", 84)
        self.img_fade(IMG("relevant", "doorway-light.jpg"), MX, 66, CW, 118, fade_top=56, clip="sweep")

        # 19 divider 05
        self.divider("05", "Those Who Submitted<br/>and Rose", "The pattern becomes people. Samuel, Joseph, Ruth and David walked this road, while others fell through rebellion.")
        # 20 comparison table
        self.new_page()
        y = H - 74
        y = self.para("5.1 Two roads, two fruits", "h_sec", MX, y, CW)
        y = self.para("Scripture places the submitted and the rebellious side by side so that a young reader can choose a road with open eyes.", "body", MX, y - 6, CW)
        rows = [("Samuel", "Served under Eli and learned to hear God.", "A prophet was formed."),
                ("Joseph", "Served in a house and in a prison.", "A ruler was prepared."),
                ("Ruth", "Followed Naomi into an unknown land.", "Doors of destiny opened."),
                ("David", "Refused to strike Saul.", "God settled the throne."),
                ("Miriam and Korah", "Spoke and rose against placement.", "Judgment exposed rebellion.")]
        yy = y - 14
        self._fill_shape(MX, yy - 28, CW, 28, "topround", BLUE, r=13)
        c.setFillColor(white); c.setFont("Mont-Bold", 8)
        c.drawString(MX + 12, yy - 18, "LIFE"); c.drawString(MX + 122, yy - 18, "POSTURE"); c.drawString(MX + 328, yy - 18, "FRUIT")
        yy -= 28
        for i, (a, b, d) in enumerate(rows):
            c.setFillColor(SOFT if i % 2 == 0 else white); c.rect(MX, yy - 44, CW, 44, stroke=0, fill=1)
            self.para(f"<b>{a}</b>", "body9", MX + 12, yy - 10, 98)
            self.para(b, "body9", MX + 122, yy - 10, 190)
            self.para(d, "body9", MX + 328, yy - 10, CW - 340)
            yy -= 44
        y = yy - 16
        y = self.para("Rebellion rarely introduces itself honestly. In Eden it came as a suggestion. With Miriam and Aaron it came through facts about the marriage of Moses, yet the issue before God was their handling of His appointed servant. With Korah it sounded spiritual, as if every voice carried the same placement.", "body", MX, y, CW)
        self.blue_strip(y - 14, "CHOOSE YOUR ROAD", "Two roads are open before every young believer, and the fruit of each road is already written in Scripture.", 72)
        self.img_fade(IMG("relevant", "worship-youth.jpg"), MX, 92, CW, 150, fade_bottom=48, clip="sweep")

        # 21 sermon quotes
        self.new_page()
        y = self.heading_block("5.2 Lines to carry home")
        cards = [("<i>Ukweli unaosemwa kwa roho ya uasi bado unaweza kuumiza, kwa sababu mdomo umesema lakini moyo umekataa utaratibu wa Mungu.</i>", IMG("relevant", "mountain-path.jpg")),
                 ("A believer must learn to ask more than whether a sentence is factual. The deeper question concerns the spirit carrying the sentence.", IMG("relevant", "bible-study.jpg")),
                 ("<i>Chagua shule ya ufalme wa nuru, na ukataa kiburi kinachojificha ndani ya sauti ya kawaida.</i>", IMG("relevant", "worship-youth.jpg")),
                 ("<i>Moyo unaokubali kufundishwa leo ndio moyo unaoaminiwa kuongoza kesho.</i>", IMG("relevant", "doorway-light.jpg"))]
        for q, path in cards:
            self.para(q, "quote", MX + 18, y - 16, CW - 190)
            self.para('<font color="#2e3bd8"><b>FROM THE CAMP MESSAGE</b></font>', "label", MX + 18, y - 84, 220)
            self.img_oval(path, MX + CW - 146, y - 108, 132, 102)
            self.rule_gradient(MX, y - 126, CW)
            y -= 134
        self.blue_strip(212, "CARRY THESE LINES HOME", "Read one line aloud each morning this week, and let the line search the heart before the day begins.", 76)

        # 22 Jesus pattern
        self.new_page()
        y = H - 74
        y = self.para("5.3 The pattern of Jesus", "h_sec", MX, y, CW)
        y = self.para("Jesus gives the pattern its face. The Creator became subject to Mary and Joseph at Nazareth. He received baptism from John, though John confessed his own need. He listened to the Father and spoke what the Father taught. Even where He could have asserted His rights, He chose the path that fulfilled righteousness.", "body", MX, y - 6, CW)
        y = self.scripture("Philippians 2", "He humbled Himself and became obedient unto death, even the death of the cross. Wherefore God also hath highly exalted Him.", "<i>Kabla ya kuinuliwa kulikuwa na kuinama, na kabla ya jina kupewa sifa kulikuwa na moyo uliokubali.</i>", y - 8)
        y = self.para("Submission is the pathway to exaltation, and the exaltation remains in the hand of God. <i>Mungu humwinua mtu kwa wakati wake, na kuinuliwa kwake hakuhitaji mikono ya kiburi.</i>", "body", MX, y - 4, CW)
        y = self.para("Watch these places in your own life:", "body", MX, y - 8, CW)
        watch = ["A correction that touches pride and asks for a quiet heart.",
                 "An instruction that seems small yet reveals the inner posture.",
                 "A season where God hides the vessel while forming the vessel.",
                 "A right that can be surrendered without surrendering truth."]
        for item in watch:
            self.para(item, "body9", MX + 16, y - 2, CW - 16)
            c.setFillColor(CYAN); c.rect(MX, y - 13, 6, 6, stroke=0, fill=1); y -= 24
        self.heart_check(y - 18, "The hidden season is not a wasted season", "God hides the vessel while He forms the vessel. Stay faithful where you are planted, and let the forming finish its work.", 88)
        self.img_fade(IMG("relevant", "shepherd.jpg"), MX, 66, CW, 150, fade_bottom=48, clip="sweep")

        # 23 divider 06
        self.divider("06", "Recognise, Honour<br/>and Carry", "The teaching now comes home to parents, church, school, work and nation, and ends with seven days of practice.")
        # 24 recommendations
        self.new_page(dark=True)
        self._fill_shape(0, H - 222, W, 222, "bandwave", BLUE2, amp=12); self.ribbons(top=True)
        c.setFillColor(HexColor("#9ee7ff")); c.setFont("Mont-Bold", 7)
        c.drawString(MX, H - 36, "CHRISCO YOUTH AFLAME")
        c.setFillColor(white); c.setFont("Mont-Bold", 7)
        c.drawRightString(W - MX, H - 36, "PASTOR Joel KARANJA")
        self.para('<font color="white">Now the message must leave the camp ground and enter ordinary life. Recognition comes first. Honour becomes practical. Then the submitted heart learns to carry.</font>', "white", MX, H - 70, CW)
        self.c.setFillColor(white); self.c.rect(0, 0, W, H - 232, stroke=0, fill=1)
        y = H - 246
        y = self.para("6.1 Recommendations for the road", "h_sec", MX, y, CW)
        recs = [("<i>Tambua</i>", "Name the authority God has placed over you at home, at church, at school, at work and in the nation."),
                ("<i>Heshimu</i>", "Let honour become specific through listening, gratitude, prayer and prompt obedience."),
                ("<i>Kataa kwa heshima</i>", "Decline what God forbids in the manner of Daniel, with clarity and without rebellion."),
                ("<i>Hudumu kwa siri</i>", "Choose hidden service under another vision and let God train the heart away from applause."),
                ("<i>Beba kwa unyenyekevu</i>", "When responsibility comes, serve people and remember that authority belongs to God.")]
        for i, (t, b) in enumerate(recs):
            col = i % 2; x = MX + col * ((CW - 26) / 2 + 26); top = y - (i // 2) * 104
            if i == 4: x = MX; top = y - 208
            self.para(f"{i+1:02d}", "num", x, top, 48)
            self.rule_gradient(x + 52, top - 18, (CW - 26) / 2 - 52)
            self.para(f"<b>{t}</b>", "body9", x, top - 28, (CW - 26) / 2)
            self.para(b, "body9", x, top - 46, (CW - 26) / 2)
        self.heart_check(276, "Which of the five is God asking of you first?", "Do not try to carry all five in one day. Begin with the one the Holy Spirit keeps bringing back to your heart, and obey it fully.", 84)
        self.blue_strip(176, "THE DECLARATION", "<i>Niko chini ya mamlaka.</i> My heart recognises what God has placed over me, and my submission will be willing.", 78)
        self.footer()

        # 25 field guide table and final notes
        self.new_page()
        y = H - 74
        y = self.para("6.2 Seven days of walking it out", "h_sec", MX, y, CW)
        days = [("<i>Siku</i> 1", "Romans 13", "Thank God for the authorities He has placed over you."),
                ("<i>Siku</i> 2", "Luke 2", "Confess where the heart is standing inside."),
                ("<i>Siku</i> 3", "Matthew 8", "Honour one authority figure with prompt obedience."),
                ("<i>Siku</i> 4", "James 4", "Submit to God afresh, then resist the enemy."),
                ("<i>Siku</i> 5", "Daniel 1", "Prepare a respectful refusal for any forbidden line."),
                ("<i>Siku</i> 6", "Philippians 2", "Serve in secret under another person vision."),
                ("<i>Siku</i> 7", "Psalm 24", "Speak the declaration aloud at your gate.")]
        yy = y - 12
        self._fill_shape(MX, yy - 26, CW, 26, "topround", BLUE, r=12)
        c.setFillColor(white); c.setFont("Mont-Bold", 8)
        c.drawString(MX + 12, yy - 17, "DAY"); c.drawString(MX + 96, yy - 17, "SCRIPTURE"); c.drawString(MX + 200, yy - 17, "RESPONSE")
        yy -= 26
        for i, (d, s, r) in enumerate(days):
            c.setFillColor(SOFT if i % 2 == 0 else white); c.rect(MX, yy - 32, CW, 32, stroke=0, fill=1)
            self.para(d, "body9", MX + 12, yy - 8, 72); self.para(f"<b>{s}</b>", "body9", MX + 96, yy - 8, 92); self.para(r, "body9", MX + 200, yy - 8, CW - 212)
            yy -= 32
        y = yy - 16
        y = self.para("6.3 Final notes", "h_sec", MX, y, CW)
        y = self.para("Only God receives unlimited obedience. A believer may decline what God has forbidden, yet the decline must carry honour. <i>Kukataa dhambi hakuhitaji dharau, na heshima haimaanishi kukubali kila amri.</i> The spirit of the refusal reveals the kingdom ruling the heart.", "body", MX, y - 6, CW)
        y = self.para("Authority is often exercised through words. Speak life. Give clear direction. Correct without crushing. <i>Maneno ya kiongozi aliye chini ya Mungu hujenga, huongoza na huponya.</i>", "body", MX, y - 6, CW)
        y -= 20
        y = self.para("6.4 My authority map", "h_sec", MX, y, CW)
        prompts = ["The authorities God has placed over me, and how I will honour each one",
                   "Where my heart is still standing inside, and my prayer about it",
                   "The authority God is preparing me for, and the submission required of me now"]
        yy = y - 8
        for prompt in prompts:
            yy = self.para(f"<b>{prompt}</b>", "body9", MX, yy, CW)
            c.setStrokeColor(LINEC)
            c.line(MX, yy - 16, MX + CW, yy - 16); c.line(MX, yy - 38, MX + CW, yy - 38)
            yy -= 58

        # 26 closing
        self.new_page(dark=True); self.ribbons(top=True, bottom=True)
        self.para('<font color="#bfeaff"><b>CHRISCO YOUTH AFLAME</b></font>', "labelw", MX, H - 58, CW)
        y = self.para("A Generation Rescued,<br/>A Generation Sent", "h_big", MX, H - 96, CW)
        y = self.para("Generation being rescued, the gate is not a place of shame. The gate is where watchmen are made. Submit at the gate, and in God's time He will trust you with the keys of the city.", "white", MX, y - 14, CW)
        y = self.para("<i>Simama langoni kwa moyo ulionyenyekea. Bwana akikuinua, inuka ukiwa bado na moyo wa mtumishi.</i>", "scripture", MX, y - 8, CW)
        y -= 22
        self.rule_gradient(MX, y, 150); y -= 28
        self.para('<font color="white"><b>CHRISCO Youth Aflame</b></font>', "white", MX, y, 220)
        self.para('<font color="#aeb8ff">Under CHRISCO Fellowship of Churches Worldwide</font>', "small", MX, y - 16, 220)
        self.para('<font color="white">Pastor Joel Karanja</font>', "white", MX + 300, y, 180)
        self.para('<font color="#aeb8ff">CHRISCO NYABOKEKI Youth Camp<br/>Litein Senior School, Kericho County</font>', "small", MX + 300, y - 16, 180)
        c.setFillColor(white); c.rect(0, 0, W, 54, stroke=0, fill=1)
        self.para('<font color="#62677c">This book was developed from the sermon notes and spoken camp message of Pastor Joel Karanja. Scripture quotations are short quotations for teaching. Pictures and design language replicate the supplied file named topic nice.pdf.</font>', "small", MX, 44, CW - 130)
        c.setFillColor(INK); c.setFont("Mont-Bold", 7.5); c.drawRightString(W - MX, 24, "1 December 2026")

        self.c.save()
        print(f"Built {OUT} with {self.page} pages, {os.path.getsize(OUT)} bytes")

if __name__ == "__main__":
    Book().build()
