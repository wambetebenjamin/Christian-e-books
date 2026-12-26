#!/usr/bin/env python3
"""
Christian Habits to Start in 2027 — CHRISCO Youth Aflame
Print-ready A4 PDF builder (ReportLab). Editable source for the ebook.
Run:  ../.venv/bin/python build_ebook.py
Output: Christian-Habits-to-Start-in-2027-CHRISCO-Youth-Aflame.pdf (40 pages, A4)
Also extracts a sample (cover + Audit opener/teaching + Habit 1) for approval.
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.pdfgen import canvas as pdfcanvas
from PIL import Image as PILImage

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, "images")
FONTS = os.path.join(BASE, "fonts")
OUT = os.path.join(BASE, "Christian-Habits-to-Start-in-2027-CHRISCO-Youth-Aflame.pdf")
W, H = A4  # 595.28 x 841.89

# ---------- fonts ----------
pdfmetrics.registerFont(TTFont("Playfair", os.path.join(FONTS, "PlayfairDisplay-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Playfair-Bold", os.path.join(FONTS, "PlayfairDisplay-Bold.ttf")))
pdfmetrics.registerFont(TTFont("Playfair-Semi", os.path.join(FONTS, "PlayfairDisplay-SemiBold.ttf")))
pdfmetrics.registerFont(TTFont("Playfair-Italic", os.path.join(FONTS, "PlayfairDisplay-Italic.ttf")))
pdfmetrics.registerFont(TTFont("Poppins", os.path.join(FONTS, "Poppins-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Poppins-Bold", os.path.join(FONTS, "Poppins-Bold.ttf")))
pdfmetrics.registerFont(TTFont("Poppins-Semi", os.path.join(FONTS, "Poppins-SemiBold.ttf")))
pdfmetrics.registerFont(TTFont("Poppins-Italic", os.path.join(FONTS, "Poppins-Italic.ttf")))
pdfmetrics.registerFont(TTFont("Caveat", os.path.join(FONTS, "Caveat-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Caveat-Bold", os.path.join(FONTS, "Caveat-Bold.ttf")))
pdfmetrics.registerFontFamily("Poppins", normal="Poppins", bold="Poppins-Bold", italic="Poppins-Italic", boldItalic="Poppins-Bold")
pdfmetrics.registerFontFamily("Playfair", normal="Playfair", bold="Playfair-Bold", italic="Playfair-Italic", boldItalic="Playfair-Bold")
pdfmetrics.registerFontFamily("Caveat", normal="Caveat", bold="Caveat-Bold", italic="Caveat", boldItalic="Caveat-Bold")

# ---------- palette ----------
CREAM   = HexColor("#FDF6EC")
CREAM2  = HexColor("#FFFDF8")
BLUSH   = HexColor("#F9E3DE")
BLUSH_D = HexColor("#EFB9C3")
PINK    = HexColor("#C2677F")
PINK_LT = HexColor("#F3C6CF")
SAGE    = HexColor("#8FAE8B")
SAGE_D  = HexColor("#5F7D5A")
SAGE_LT = HexColor("#E4EFE0")
SKY     = HexColor("#D6EAF3")
BEIGE   = HexColor("#EAD9C2")
BROWN   = HexColor("#3B2314")
BROWN2  = HexColor("#54341F")
INK     = HexColor("#3D312A")
MUTED   = HexColor("#8A7768")
LINE    = HexColor("#D9C4AE")
GOLD    = HexColor("#C9A227")

def S(name, **kw):
    base = dict(fontName="Poppins", fontSize=10, leading=15, textColor=INK, alignment=TA_LEFT, spaceAfter=0)
    base.update(kw)
    return ParagraphStyle(name, **base)

ST = {
 "body":      S("body", fontSize=10.7, leading=17.2),
 "body_sm":   S("body_sm", fontSize=9.8, leading=15.2),
 "lead":      S("lead", fontSize=11.3, leading=17.5),
 "h1":        S("h1", fontName="Playfair-Bold", fontSize=25, leading=29, textColor=BROWN),
 "h2":        S("h2", fontName="Playfair-Bold", fontSize=17, leading=21, textColor=BROWN2),
 "h3":        S("h3", fontName="Poppins-Semi", fontSize=10.5, leading=14, textColor=PINK),
 "kicker":    S("kicker", fontName="Poppins-Bold", fontSize=8, leading=11, textColor=SAGE_D),
 "verse":     S("verse", fontName="Playfair-Italic", fontSize=11.5, leading=17.5, textColor=BROWN2),
 "verse_ref": S("verse_ref", fontName="Poppins-Bold", fontSize=8.5, leading=11, textColor=PINK),
 "script":    S("script", fontName="Caveat", fontSize=17.5, leading=24, textColor=BROWN2),
 "script_sm": S("script_sm", fontName="Caveat", fontSize=15.5, leading=22, textColor=BROWN2),
 "caption":   S("caption", fontSize=8.2, leading=11.5, textColor=MUTED),
 "cell":      S("cell", fontSize=8.2, leading=10.5),
 "cell_c":    S("cell_c", fontSize=8.2, leading=10.5, alignment=TA_CENTER),
 "cell_h":    S("cell_h", fontName="Poppins-Bold", fontSize=8.2, leading=10.5, textColor=white),
 "white_h":   S("white_h", fontName="Playfair-Bold", fontSize=44, leading=50, textColor=white, alignment=TA_CENTER),
}

M = 48           # side margin
CW = W - 2*M     # content width

class Book:
    def __init__(self, path):
        self.c = pdfcanvas.Canvas(path, pagesize=A4)
        self.c.setTitle("Christian Habits to Start in 2027 — CHRISCO Youth Aflame")
        self.c.setAuthor("CHRISCO Youth Aflame")
        self.c.setSubject("Audit Your Heart, Prepare for the New Year, and Grow Closer to God")
        self.page = 0

    # ----- page scaffolding -----
    def new_page(self, bg=CREAM, footer=True):
        if self.page > 0:
            self.c.showPage()
        self.page += 1
        self.c.setFillColor(bg); self.c.rect(0, 0, W, H, stroke=0, fill=1)
        # soft deco blobs
        self.c.saveState(); self.c.setFillColor(BLUSH); self.c.setFillAlpha(0.35)
        self.c.circle(W+30, H-10, 110, stroke=0, fill=1); self.c.restoreState()
        self.c.saveState(); self.c.setFillColor(SAGE_LT); self.c.setFillAlpha(0.30)
        self.c.circle(-40, 70, 90, stroke=0, fill=1); self.c.restoreState()
        if footer:
            self.footer()
        return H - 44

    def footer(self):
        self.c.saveState()
        self.c.setStrokeColor(BEIGE); self.c.setLineWidth(0.8)
        self.c.line(M, 40, W-M, 40)
        self.c.setFillColor(PINK); self.c.circle(M, 40, 2.4, stroke=0, fill=1)
        self.c.circle(W-M, 40, 2.4, stroke=0, fill=1)
        self.c.setFont("Poppins", 7.2); self.c.setFillColor(MUTED)
        self.c.drawCentredString(W/2, 27, "CHRISCO Youth Aflame   |   Christian Habits to Start in 2027   |   %d" % self.page)
        self.c.restoreState()

    def raw_page(self):
        """bare page, no bg/footer (cover / back handled manually)"""
        if self.page > 0:
            self.c.showPage()
        self.page += 1

    # ----- text helpers -----
    def para(self, html, style, x, y_top, w):
        p = Paragraph(html, ST[style] if isinstance(style, str) else style)
        pw, ph = p.wrap(w, 2000)
        p.drawOn(self.c, x, y_top - ph)
        return y_top - ph

    def title_block(self, kicker, title, y, size=25):
        if kicker:
            y = self.para(kicker.upper(), "kicker", M, y, CW) - 4
        st = ParagraphStyle("t", parent=ST["h1"], fontSize=size, leading=size+4)
        y = self.para(title, st, M, y, CW)
        # flourish line + dots
        self.c.saveState()
        self.c.setStrokeColor(PINK_LT); self.c.setLineWidth(2)
        self.c.line(M, y-8, M+120, y-8)
        self.c.setFillColor(SAGE)
        for i, dx in enumerate((132, 146, 160)):
            self.c.circle(M+dx, y-8, 3-(i*0.4), stroke=0, fill=1)
        self.c.restoreState()
        return y - 22

    def img_cover(self, path, x, y_bottom, w, h, radius=14):
        im = PILImage.open(path); iw, ih = im.size
        scale = max(w/iw, h/ih)
        dw, dh = iw*scale, ih*scale
        dx = x + (w-dw)/2; dy = y_bottom + (h-dh)/2
        self.c.saveState()
        p = self.c.beginPath(); p.roundRect(x, y_bottom, w, h, radius); self.c.clipPath(p, stroke=0, fill=0)
        self.c.drawImage(path, dx, dy, dw, dh, preserveAspectRatio=False)
        self.c.restoreState()
        # thin border
        self.c.saveState(); self.c.setStrokeColor(BEIGE); self.c.setLineWidth(1)
        p = self.c.beginPath(); p.roundRect(x, y_bottom, w, h, radius); self.c.drawPath(p, stroke=1, fill=0)
        self.c.restoreState()

    def collage_label(self, cx, cy, kicker, title):
        w, h = 330, 66
        x, yb = cx-w/2, cy-h/2
        self.c.saveState()
        self.c.setFillColor(BROWN); self.c.setStrokeColor(BLUSH_D); self.c.setLineWidth(1.2)
        p = self.c.beginPath(); p.roundRect(x, yb, w, h, 16); self.c.drawPath(p, stroke=1, fill=1)
        self.c.setFillColor(PINK_LT); self.c.setFont("Poppins-Bold", 7.5)
        self.c.drawCentredString(cx, cy+14, kicker.upper())
        self.c.setFont("Playfair-Bold", 17)
        self.c.drawCentredString(cx, cy-10, title)
        self.c.restoreState()

    def collage_opener(self, img, kicker, title, intro_html, verse_html=None):
        y = self.new_page()
        iw, ih = CW, 348
        self.img_cover(os.path.join(IMG, img), M, y-ih, iw, ih, radius=18)
        self.collage_label(W/2, y-ih/2, kicker, title)
        y = y - ih - 20
        if verse_html:
            y = self.verse_box(verse_html[0], verse_html[1], y, CW, fill=SAGE_LT, accent=SAGE_D)
            y -= 12
        y = self.para(intro_html, "body", M, y, CW)
        return y

    def verse_box(self, text_html, ref, y_top, w, fill=BLUSH, accent=PINK, x=None):
        x = M if x is None else x
        inner = w - 36
        p1 = Paragraph(text_html, ST["verse"]); _, h1 = p1.wrap(inner, 1000)
        p2 = Paragraph(ref, ST["verse_ref"]); _, h2 = p2.wrap(inner, 1000)
        h = h1 + h2 + 30
        self.c.saveState()
        self.c.setFillColor(fill)
        p = self.c.beginPath(); p.roundRect(x, y_top-h, w, h, 12); self.c.drawPath(p, stroke=0, fill=1)
        self.c.setFillColor(accent); self.c.rect(x, y_top-h, 7, h, stroke=0, fill=1)
        self.c.restoreState()
        p1.drawOn(self.c, x+18, y_top-14-h1)
        p2.drawOn(self.c, x+18, y_top-14-h1-3-h2)
        return y_top - h

    def prayer_card(self, title, body_html, y_top, w=None, script=True):
        w = w or CW
        st = ST["script"] if script else ST["body_sm"]
        p = Paragraph(body_html, st); _, ph = p.wrap(w-40, 2000)
        th = 22
        h = ph + th + 30
        x = M
        self.c.saveState()
        self.c.setFillColor(CREAM2); self.c.setStrokeColor(BLUSH_D); self.c.setLineWidth(1)
        pth = self.c.beginPath(); pth.roundRect(x, y_top-h, w, h, 14); self.c.drawPath(pth, stroke=1, fill=1)
        # washi tape
        self.c.saveState(); self.c.translate(x+w/2, y_top-2); self.c.rotate(-2)
        self.c.setFillAlpha(0.75); self.c.setFillColor(PINK_LT); self.c.rect(-52, -8, 104, 17, stroke=0, fill=1)
        self.c.setFillAlpha(0.9); self.c.setFillColor(SAGE_LT); self.c.rect(-52, -8, 34, 17, stroke=0, fill=1)
        self.c.restoreState()
        self.c.setFillAlpha(1)
        self.c.setFont("Poppins-Bold", 8); self.c.setFillColor(PINK)
        self.c.drawString(x+20, y_top-26, title.upper())
        self.c.restoreState()
        p.drawOn(self.c, x+20, y_top-th-14-ph)
        return y_top - h

    def tip_box(self, title, body_html, y_top, w=None):
        w = w or CW
        p = Paragraph(body_html, ST["body_sm"]); _, ph = p.wrap(w-36, 2000)
        h = ph + 34
        self.c.saveState()
        self.c.setFillColor(SKY)
        pth = self.c.beginPath(); pth.roundRect(M, y_top-h, w, h, 12); self.c.drawPath(pth, stroke=0, fill=1)
        self.c.setFillColor(SAGE_D); self.c.setFont("Poppins-Bold", 8.5)
        self.c.drawString(M+18, y_top-20, title.upper())
        self.c.restoreState()
        p.drawOn(self.c, M+18, y_top-28-ph)
        return y_top - h

    def pause_and_write(self, prompt, y_top, lines=3):
        y = self.section("Pause \u2014 write &amp; pray (2 minutes)", y_top)
        y = self.para(prompt, "body_sm", M, y, CW) - 4
        y = self.ruled(y-4, lines, gap=27)
        return y - 6

    def checklist(self, items, y, x=M, w=None, gap=8, style="body_sm", box=10):
        w = w or CW
        for it in items:
            p = Paragraph(it, ST[style]); _, ph = p.wrap(w-26, 1000)
            self.c.saveState()
            self.c.setStrokeColor(PINK); self.c.setLineWidth(1.1)
            self.c.roundRect(x, y-14, box, box, 2.5, stroke=1, fill=0)
            self.c.restoreState()
            p.drawOn(self.c, x+22, y-ph)
            y -= ph + gap
        return y

    def steps(self, items, y, w=None):
        w = w or CW
        for i, it in enumerate(items, 1):
            p = Paragraph(it, ST["body_sm"]); _, ph = p.wrap(w-40, 1000)
            self.c.saveState()
            self.c.setFillColor(PINK); self.c.circle(M+13, y-10, 12, stroke=0, fill=1)
            self.c.setFillColor(white); self.c.setFont("Poppins-Bold", 10)
            self.c.drawCentredString(M+13, y-13.5, str(i))
            self.c.restoreState()
            p.drawOn(self.c, M+38, y-ph)
            y -= ph + 11
        return y

    def ruled(self, y, count, gap=27, x=M, w=None, number=False):
        w = w or CW
        self.c.saveState()
        for i in range(count):
            ly = y - i*gap
            self.c.setStrokeColor(LINE); self.c.setLineWidth(0.8)
            self.c.line(x + (26 if number else 0), ly, x+w, ly)
            if number:
                self.c.setFont("Poppins", 8); self.c.setFillColor(MUTED)
                self.c.drawString(x, ly-3, "%d." % (i+1))
        self.c.restoreState()
        return y - (count-1)*gap - 14

    def table(self, y_top, colws, rows, row_h=20, header_h=None, zebra=True, header_fill=PINK):
        x = M; y = y_top
        total_w = sum(colws)
        for ri, row in enumerate(rows):
            is_head = (ri == 0)
            rh = header_h if (is_head and header_h) else row_h
            self.c.saveState()
            self.c.setFillColor(header_fill if is_head else (BLUSH if (zebra and ri % 2 == 0) else white))
            self.c.rect(x, y-rh, total_w, rh, stroke=0, fill=1)
            self.c.setStrokeColor(LINE); self.c.setLineWidth(0.6)
            self.c.rect(x, y-rh, total_w, rh, stroke=1, fill=0)
            cx = x
            for ci, cell in enumerate(row):
                if ci > 0:
                    self.c.line(cx, y, cx, y-rh)
                if cell == "__BOX__":
                    self.c.setStrokeColor(MUTED); self.c.setLineWidth(0.9)
                    self.c.roundRect(cx+colws[ci]/2-6, y-rh/2-6, 12, 12, 3, stroke=1, fill=0)
                elif cell:
                    st = ST["cell_h"] if is_head else ST["cell"]
                    p = Paragraph(cell, st); _, ph = p.wrap(colws[ci]-12, 1000)
                    p.drawOn(self.c, cx+6, y - (rh-ph)/2 - ph)
                cx += colws[ci]
            self.c.restoreState()
            y -= rh
        return y

    def section(self, title, y):
        return self.para(title, "h3", M, y, CW) - 6

    def save(self):
        self.c.save()

# ======================================================================
def build(path=OUT):
    b = Book(path)

    # ---------- p1 COVER ----------
    b.raw_page()
    b.img_cover(os.path.join(IMG, "cover.jpg"), 0, 0, W, H, radius=0)
    b.c.saveState(); b.c.setFillColor(white)
    b.c.setFont("Poppins-Bold", 10)
    b.c.drawCentredString(W/2, H-128, "C H R I S C O   Y O U T H   A F L A M E")
    b.c.restoreState()
    # title centre (in the open sky)
    y = H - 168
    for line in ["Christian", "Habits to", "Start in 2027"]:
        st = ParagraphStyle("cov", parent=ST["white_h"], fontSize=52, leading=56)
        y = b.para(line, st, 40, y+14, W-80) - 2
    # align centre: drawCentred via Paragraph alignment already centre
    y -= 10
    b.c.saveState(); b.c.setFillColor(PINK_LT)
    b.c.line(W/2-70, y, W/2+70, y); b.c.setLineWidth(2)
    b.c.restoreState(); y -= 26
    b.c.saveState(); b.c.setFillColor(BROWN); b.c.setFillAlpha(0.32)
    _pp = b.c.beginPath(); _pp.roundRect(85, y-52, W-170, 62, 14); b.c.drawPath(_pp, stroke=0, fill=1)
    b.c.restoreState()
    y = b.para("Audit Your Heart, Prepare for the New Year,<br/>and Grow Closer to God", S("covsub", fontName="Poppins-Semi", fontSize=14, leading=20, textColor=white, alignment=TA_CENTER), 60, y, W-120)
    # bottom author pill
    b.c.saveState()
    b.c.setFillAlpha(0.88); b.c.setFillColor(BROWN)
    p = b.c.beginPath(); p.roundRect(W/2-175, 52, 350, 44, 22); b.c.drawPath(p, stroke=0, fill=1)
    b.c.setFillAlpha(1); b.c.setFillColor(BLUSH)
    b.c.setFont("Poppins-Bold", 11); b.c.drawCentredString(W/2, 80, "CHRISCO Youth Aflame")
    b.c.setFont("Poppins", 8); b.c.setFillColor(PINK_LT)
    b.c.drawCentredString(W/2, 65, "A 40-page journey for the youth of Kenya  •  2027")
    b.c.restoreState()

    # ---------- p2 INSIDE COVER / DEDICATION ----------
    y = b.new_page()
    y = b.title_block("Welcome, rafiki", "God bless you,<br/>dear reader", y)
    y = b.para("Karibu! (Welcome!) This little book was made for <b>you</b> — a young person who loves Jesus and wants 2027 to be different: not just a new calendar, but a <b>new heart</b>, new habits, and a closer walk with God.", "lead", M, y, CW) - 10
    y = b.img_cover(os.path.join(IMG, "collage_gratitude.jpg"), M, y-170, CW, 170, radius=16) if False else y
    # decorative image strip using audit collage bottom crop via cover-fit into wide strip
    b.img_cover(os.path.join(IMG, "cover.jpg"), M, y-158, CW, 158, radius=16)
    y -= 158 + 16
    y = b.verse_box("&ldquo;Because of the Lord&rsquo;s great love we are not consumed, for his compassions never fail. They are new every morning; great is your faithfulness.&rdquo;", "LAMENTATIONS 3:22&ndash;23 (NIV)", y, CW)
    y -= 14
    y = b.section("This book is lovingly dedicated to", y)
    y = b.para("Every young person in Kenya who is tired of starting the year with big words and ending it with the same habits — and who is ready to begin again, slowly and honestly, with God at the centre. To the youth group sweating in a church hall, the student in a hostel, the young worker on a matatu at 5 a.m.: <b>this is for you. God sees you, and He is not finished with you.</b>", "body", M, y, CW) - 12
    y = b.section("About CHRISCO Youth Aflame", y)
    y = b.para("CHRISCO Youth Aflame is a youth movement raising a generation that knows God, loves His Word, and lives aflame with the Holy Spirit — in church, at school and work, at home, and online. Our prayer for 2027 is simple: <b>more of Jesus in our hearts, and less of us.</b>", "body", M, y, CW) - 12
    y = b.prayer_card("A prayer for you as you open this book",
        "Dear Lord, thank You for this young heart reading these words. Search me, keep me, and teach me a new way to live in 2027. Let this book draw me closer to You. Amen.", y)

    # ---------- p3 CONTENTS ----------
    y = b.new_page()
    y = b.title_block("", "Contents", y)
    y = b.para("Keep this book near your Bible. Work through Part 1 in the last week of December, then take one habit at a time — <i>pole pole</i> (slowly, step by step).", "body", M, y, CW) - 8
    toc = [
        ("Introduction — A New Heart, Not Just Resolutions", 4),
        ("How to Use This Book in 7 Days + Prayer for 2027", 5),
        ("PART 1 · AUDIT YOURSELF BEFORE YOU PLAN", None),
        ("Let God Search You", 7), ("Worksheet: Where Did I Drift? Where Did I Grow?", 8),
        ("Audit Your Time", 9), ("Worksheet: My Time Audit", 10),
        ("Thank God for Where He Carried You", 11), ("Worksheet: 10 Things God Did for Me", 12),
        ("Confess, Don't Conceal", 13), ("Worksheet: Private Confession &amp; Surrender", 14),
        ("Prepare and Set Godly Goals", 15), ("Worksheet: My 2027 Goals, Surrendered to God", 16),
        ("PART 2 · SIX CHRISTIAN HABITS TO START IN 2027", None),
        ("Habit 1 · Create a Prayer Jar", 17), ("Habit 2 · Start a Gratitude Journal", 20),
        ("Habit 3 · Memorise One Verse Every Week (+ 52 Verses)", 23),
        ("Habit 4 · Have a Weekly Date With God", 27),
        ("Habit 5 · Listen to Worship Music Intentionally", 30),
        ("Habit 6 · Write a Letter to God", 33),
        ("2027 Vision Board", 36), ("21 Days of Prayer &amp; Fasting Tracker", 37),
        ("Answered Prayers Log", 38), ("Closing Blessing &amp; Recommitment Prayer", 39),
        ("Join CHRISCO Youth Aflame", 40),
    ]
    for title, pg in toc:
        if pg is None:
            y -= 6
            y = b.para("<b>%s</b>" % title, "h3", M, y, CW) - 4
            continue
        st_l = ParagraphStyle("tocl", parent=ST["body_sm"], fontSize=10.5, leading=15)
        p = Paragraph(title, st_l); _, ph = p.wrap(CW-46, 1000)
        p.drawOn(b.c, M, y-ph)
        b.c.saveState(); b.c.setFont("Poppins-Bold", 10.5); b.c.setFillColor(PINK)
        b.c.drawRightString(W-M, y-11, str(pg))
        # dotted leader
        b.c.setStrokeColor(BEIGE); b.c.setLineWidth(0.8)
        tw = pdfmetrics.stringWidth(title.replace("&amp;","&"), "Poppins", 10)  # approx
        b.c.setDash(1, 3); b.c.line(M+14+tw, y-11, W-M-30, y-11); b.c.setDash()
        b.c.restoreState()
        y -= ph + 5
    y -= 4
    b.tip_box("How to print this book", "Print at <b>100% scale, A4, double-sided, flip on the long edge</b>. Keep a pen ready — this book is meant to be written in, prayed over, and lived.", y)

    # ---------- p4 INTRODUCTION ----------
    y = b.new_page()
    y = b.title_block("Introduction", "A new year needs<br/>a new heart", y)
    y = b.para("Every December, something happens in our hearts. We look at the calendar and make promises: <i>this year I will pray more, read my Bible more, waste less time, spend less on data, be kinder at home.</i> By February, many of those promises are forgotten — not because we are bad people, but because <b>resolutions written in excitement rarely survive without a changed heart.</b>", "body", M, y, CW) - 8
    y = b.para("God is not asking you to perform harder in 2027. He is inviting you to <b>begin closer</b>. Before we plan the year, we let the Lord search the heart that will live the year. That is why this book starts with an <b>audit</b> — honest, gentle, and full of grace — before it gives you any habits at all.", "body", M, y, CW) - 10
    y = b.verse_box("&ldquo;See, I am doing a new thing! Now it springs up; do you not perceive it?&rdquo;", "ISAIAH 43:19 (NIV)", y, CW)
    y -= 10
    y = b.section("What this book will do for you", y)
    y = b.checklist([
        "Help you <b>thank God properly</b> for 2026 instead of rushing past it.",
        "Show you — with kindness, not shame — <b>where you drifted and where you grew</b>.",
        "Teach you to <b>number your days</b> and commit your time to God before the year fills up for you.",
        "Give you <b>six simple, affordable habits</b> you can actually keep in Kenya — at school, at work, and at home.",
        "Leave you with a <b>vision board, a fasting tracker, and an answered-prayers log</b> to carry through all of 2027.",
    ], y) - 4
    y = b.para("You do not need a new phone, a new wardrobe, or a trip abroad to start a new year well. You need a <b>present heart</b> — and you already have one. Bring it to God, exactly as it is. <i>Karibu mwaka mpya</i> — welcome to the new year. Let us begin at His feet.", "body", M, y, CW) - 8
    y = b.pause_and_write("Finish this sentence honestly: <i>\u201cLord, in 2027 I most need You to \u2026\u201d</i>", y)

    # ---------- p5 HOW TO USE + PRAYER ----------
    y = b.new_page()
    y = b.title_block("", "How to use this book<br/>in 7 days", y)
    y = b.para("If you start in the last week of December, you can finish Part 1 before New Year&rsquo;s Day. Here is a gentle plan — one short session a day, about 20 minutes. <b>Asante Yesu</b> (thank You, Jesus) for a year survived; now let us prepare for a year led.", "body", M, y, CW) - 10
    days = [
        ("<b>Day 1 — Search me.</b> Read Psalm 139:23&ndash;24 and the opener on page 7. Pray it out loud, slowly. Complete the worksheet on page 8.",),
        ("<b>Day 2 — Number my days.</b> Do the Time Audit (pages 9&ndash;10). Be honest about phone and social media time — God already knows, and He is kind.",),
        ("<b>Day 3 — Thank You, Lord.</b> List 10 things God did for you in 2026 (pages 11&ndash;12). Read them aloud like a testimony.",),
        ("<b>Day 4 — Confess, don't conceal.</b> Read page 13, then use the private page on page 14. You may tear it out and burn it afterwards.",),
        ("<b>Day 5 — Surrender my goals.</b> Read page 15 and fill in your 2027 goals on page 16 — spiritual, family, school/work, health, finances, ministry.",),
        ("<b>Day 6 — Choose your first habit.</b> Skim Part 2 (pages 17&ndash;35). Pick Habit 1 to start in January. Set up your prayer jar today.",),
        ("<b>Day 7 — Commit the year.</b> Make a simple vision board (page 36), begin the answered-prayers log (page 38), and pray the prayer below over your 2027.",),
    ]
    for (d,) in days:
        y = b.para(d, "body_sm", M+16, y, CW-16) - 5
        b.c.saveState(); b.c.setFillColor(SAGE); b.c.circle(M+6, y+22, 3, stroke=0, fill=1); b.c.restoreState()
    y -= 6
    y = b.prayer_card("Prayer for 2027 — pray this slowly",
        "Lord Jesus, I bring You my heart before I bring You my plans. Search me and know me. Thank You for carrying me through 2026 — even the days I did not see Your hand, You were there. Forgive me for the ways I drifted, wasted time, and hid from You. Create in me a pure heart, O God. In 2027, teach me to number my days, to pray continually, and to trust You with all my heart. I commit my way to You — my school, my work, my family, my health and my future. Make me fruitful, Lord, for Your glory. Amen.", y)

    # ---------- p6 PART 1 OPENER ----------
    y = b.collage_opener("collage_audit.jpg", "Part 1", "Audit Yourself",
        "Even companies sit down at the end of the year to calculate how much they have <b>deviated from the given budget</b> — where the money went, what worked, and what must change. <b>Us Christians, we should also audit ourselves</b> — not to beat ourselves up, but <b>to know Him better and be fruitful</b>.",
        ("&ldquo;Let us examine our ways and test them, and let us return to the Lord.&rdquo;", "LAMENTATIONS 3:40 (NIV)"))
    y -= 12
    y = b.section("In this part you will", y)
    y = b.checklist([
        "Invite God to <b>search your heart</b> and cultivate it (pages 7&ndash;8).",
        "<b>Audit your time</b> — prayer, Word, family, school/work, phone, rest (pages 9&ndash;10).",
        "<b>Thank God</b> for where He carried you in 2026 (pages 11&ndash;12).",
        "<b>Confess, don't conceal</b> — and receive His mercy (pages 13&ndash;14).",
        "<b>Prepare and set godly goals</b>, surrendered to God (pages 15&ndash;16).",
    ], y)

    # ---------- p7 LET GOD SEARCH YOU ----------
    y = b.new_page()
    y = b.title_block("Part 1 · Audit Yourself", "Let God search you", y)
    y = b.para("Imagine a company that never audits. Money disappears, mistakes repeat, and nobody learns. Now imagine a young Christian who never pauses to examine his or her life. We drift — slowly, politely, and often without noticing — until prayer feels dry, the Bible feels far, and the year has slipped away.", "body", M, y, CW) - 8
    y = b.para("An audit is not punishment. It is love with a torch. When you bring your heart to God and ask Him to search it, you are not inviting shame — you are inviting <b>cultivation</b>, like a farmer tending a garden. He pulls out what chokes growth (hidden sin, distraction, fear) so that what is planted in you can bear fruit. <b>Bring your heart to God that He may be able to cultivate it.</b>", "body", M, y, CW) - 10
    y = b.verse_box("&ldquo;Search me, O God, and know my heart; test me and know my anxious thoughts. See if there is any offensive way in me, and lead me in the way everlasting.&rdquo;", "PSALM 139:23&ndash;24 (NIV)", y, CW, fill=SAGE_LT, accent=SAGE_D)
    y -= 10
    y = b.section("How to pray this verse", y)
    y = b.steps([
        "<b>Be still.</b> Sit quietly for two minutes. Breathe. This is not a performance — God already sees, and He already loves you.",
        "<b>Name what He shows you.</b> A habit you hide? A friendship pulling you away? Words you regret? Write it down plainly on page 8.",
        "<b>Also name the growth.</b> An audit records what went <i>well</i> too. Where did you obey? Where did you pray when it was hard? Thank Him for that grace.",
        "<b>Return.</b> Lamentations 3:40 ends with hope: <i>&ldquo;let us return to the Lord.&rdquo;</i> Examination always leads home — never away from His heart.",
    ], y) - 4
    y = b.tip_box("A youth leader's encouragement", "Do not audit yourself alone in your head at midnight — that is where the enemy loves to whisper lies. Audit <b>with God</b>, with His Word open, and (if you trust them) share your honest answers with a mentor. Light always brings freedom.", y)
    y = b.pause_and_write("Write what God showed you above \u2014 one honest line is enough.", y)

    # ---------- p8 WORKSHEET DRIFT/GROW ----------
    y = b.new_page()
    y = b.title_block("Part 1 · Worksheet", "Where did I drift?<br/>Where did I grow?", y)
    y = b.para("Pray Psalm 139:23&ndash;24 first, then answer honestly. There are no marks here — only truth, and grace. <i>Jichunguze kwa upendo</i> — examine yourself with love.", "body", M, y, CW) - 10
    y = b.section("Where did I drift in 2026? (be specific — habits, places, people, time)", y)
    y = b.ruled(y-4, 5, gap=25) - 6
    y = b.section("Where did I grow in 2026? (prayer, faith, character, courage, serving)", y)
    y = b.ruled(y-4, 5, gap=25) - 6
    y = b.section("One word God keeps bringing to my mind", y)
    b.c.saveState(); b.c.setStrokeColor(PINK); b.c.setLineWidth(1.2)
    b.c.line(M, y-16, M+230, y-16); b.c.restoreState()
    y -= 40
    y = b.section("What I want to return to the Lord about (Lamentations 3:40)", y)
    y = b.ruled(y-4, 4, gap=25) - 8
    y = b.prayer_card("Pray it now",
        "Search me, O God, and know my heart. Show me where I drifted, and thank You for where I grew. Lead me in the way everlasting. Amen.", y)

    # ---------- p9 AUDIT YOUR TIME ----------
    y = b.new_page()
    y = b.title_block("Part 1 · Audit Yourself", "Audit your time", y)
    y = b.para("Time is the one budget every one of us received in equal amount: <b>168 hours every week</b>. The question is never <i>whether</i> we spend it — it is where it went. Most of us are surprised by our own audit. A phone that steals three hours a day has quietly taken <b>21 hours a week</b> — more than a day every week, gone to scrolling.", "body", M, y, CW) - 8
    y = b.para("Moses prayed for wisdom, and here is the mystery: wisdom begins with <b>numbering our days</b>. When we see our days clearly, we stop living as if time were endless. And committing our time to God is not adding Him as one more appointment in a crowded week — it is letting Him <b>order</b> the week.", "body", M, y, CW) - 10
    y = b.verse_box("&ldquo;Teach us to number our days, that we may gain a heart of wisdom.&rdquo;", "PSALM 90:12 (NIV)", y, CW, fill=SAGE_LT, accent=SAGE_D)
    y -= 8
    y = b.verse_box("&ldquo;Be very careful, then, how you live — not as unwise but as wise, making the most of every opportunity, because the days are evil.&rdquo;", "EPHESIANS 5:15&ndash;16 (NIV)", y, CW)
    y -= 10
    y = b.section("Three honest questions", y)
    y = b.checklist([
        "If my <b>phone screen-time report</b> were read aloud in church, would I be proud — or surprised?",
        "Where does my <b>best, freshest energy</b> go — to God and people, or to leftovers?",
        "What would change if my <b>first 15 minutes</b> and my <b>planned week</b> belonged to God first?",
    ], y) - 4
    y = b.tip_box("Try this today", "Open your phone&rsquo;s screen-time settings right now and write the number on page 10. No judgment — just data. <b>You cannot commit what you have not counted.</b>", y)
    y = b.pause_and_write("One trade I will make with my phone this week is \u2026 (and when I will do it instead)", y)

    # ---------- p10 WORKSHEET TIME AUDIT ----------
    y = b.new_page()
    y = b.title_block("Part 1 · Worksheet", "My time audit", y)
    y = b.para("Estimate last week honestly (hours). Use your phone&rsquo;s screen-time report. Total should be near <b>168 hours</b>.", "body_sm", M, y, CW) - 8
    rows = [
        ["Activity", "Hours / week", "What I noticed"],
        ["Prayer (alone)", "", ""],
        ["Bible reading / memorising", "", ""],
        ["Church &amp; youth group", "", ""],
        ["Family time (present, not phone)", "", ""],
        ["School / work / business", "", ""],
        ["Phone &amp; social media", "", ""],
        ["TV / videos / gaming", "", ""],
        ["Sleep &amp; rest", "", ""],
        ["Friends &amp; fun", "", ""],
        ["Serving others / ministry", "", ""],
        ["Other: ....................", "", ""],
        ["<b>TOTAL (aim: 168)</b>", "<b>....... hrs</b>", ""],
    ]
    y = b.table(y, [218, 96, 185], rows, row_h=27, header_h=26)
    y -= 14
    y = b.section("Where did my time go? — my honest reflection", y)
    y = b.ruled(y-4, 3, gap=27) - 6
    y = b.section("One trade I will make in 2027 (give ___ to God / family / rest)", y)
    y = b.ruled(y-4, 2, gap=27) - 6
    y = b.para("<b>My screen time this week:</b> .......... hours &nbsp;&nbsp;|&nbsp;&nbsp; <b>One app I will limit:</b> .................................... &nbsp;&nbsp;|&nbsp;&nbsp; <b>Phone-off time I choose:</b> ....................", "body_sm", M, y, CW)

    # ---------- p11 THANK GOD ----------
    y = b.new_page()
    y = b.title_block("Part 1 · Audit Yourself", "Thank God for where<br/>He carried you", y)
    y = b.para("Before we confess anything, we give thanks. There are areas where we have done well — and behind every one of them stands grace. God has looked after us: fees paid somehow, a parent&rsquo;s health preserved, a door opened, a danger escaped on the road, strength found for exams. <b>It is a time to thank God</b> — out loud, on paper, and in testimony to others.", "body", M, y, CW) - 8
    y = b.para("Gratitude is also spiritual protection. A heart that remembers what God has done is much harder for discouragement to drown. When December <i>2027</i> feels heavy, you will open page 12 and preach to yourself.", "body", M, y, CW) - 10
    y = b.verse_box("&ldquo;But by the grace of God I am what I am, and his grace to me was not without effect.&rdquo;", "1 CORINTHIANS 15:10 (NIV)", y, CW)
    y -= 10
    y = b.section("Remembering helps you trust", y)
    y = b.checklist([
        "Think month by month: January … December. What happened? Who prayed? What provision came?",
        "Include the <b>quiet mercies</b>: daily bread, safe matatu rides, a friend who called, sleep after a hard day.",
        "Include the <b>hard mercies</b>: a closed door that protected you, a correction that grew you.",
        "End by telling someone this week. <b>Testimony turns private thanks into public worship.</b>",
    ], y) - 4
    y = b.tip_box("Asante Yesu — say it like you mean it", "Take two minutes right now. Say it out loud, place by place: <i>&ldquo;Asante Yesu — for school, for family, for protection, for grace.&rdquo;</i> Thankfulness is a habit of the heart before it is a line in a journal.", y)
    y = b.pause_and_write("Say thank You for one specific thing from 2026 \u2014 write it here, then say it aloud:", y)

    # ---------- p12 WORKSHEET 10 THINGS ----------
    y = b.new_page()
    y = b.title_block("Part 1 · Worksheet", "10 things God did<br/>for me in 2026", y)
    y = b.para("Write one thing per line. Add a short &ldquo;how I know it was God&rdquo; note. Read this list aloud before you pray about 2027.", "body", M, y, CW) - 10
    prompts = [
        "God provided for me…", "God protected me…", "God answered a prayer…", "God strengthened me when…",
        "God opened a door…", "God forgave / restored…", "God taught me…", "God used someone to bless me…",
        "God carried me through a hard season…", "God showed me His love when…",
    ]
    for i, pr in enumerate(prompts, 1):
        b.c.saveState()
        b.c.setFillColor(PINK); b.c.setFont("Poppins-Bold", 10); b.c.drawString(M, y-11, "%d." % i)
        b.c.setFillColor(MUTED); b.c.setFont("Poppins-Italic", 8.5); b.c.drawString(M+30, y-11, pr)
        b.c.setStrokeColor(LINE); b.c.setLineWidth(0.8); b.c.line(M+30, y-22, W-M, y-22)
        b.c.restoreState()
        y -= 33
    y -= 4
    y = b.prayer_card("Thanksgiving prayer",
        "Thank You, Lord, for every item on this page. By Your grace I am what I am. Teach me never to forget Your faithfulness — and to keep counting it in 2027. Amen.", y)

    # ---------- p13 CONFESS ----------
    y = b.new_page()
    y = b.title_block("Part 1 · Audit Yourself", "Confess, don't conceal", y)
    y = b.para("Involve God in your life for self-examination — do not hide from Him what He already sees. Concealing sin does not make you prosper; it only makes the heart heavy and the walk with God feel distant. <b>If you need prosperity in your spirit, you need to confess your sins.</b> True prosperity begins inside: a clear conscience, a clean heart, and freedom to come close.", "body", M, y, CW) - 8
    y = b.para("Confession is not dragging yourself before an angry God. It is running to a faithful Father who <i>promises</i> to forgive and purify. David knew this — after his great fall, his cry was not for advice but for a new heart.", "body", M, y, CW) - 10
    y = b.verse_box("&ldquo;If we confess our sins, he is faithful and just and will forgive us our sins and purify us from all unrighteousness.&rdquo;", "1 JOHN 1:9 (NIV)", y, CW)
    y -= 8
    y = b.verse_box("&ldquo;Whoever conceals their sins does not prosper, but the one who confesses and renounces them finds mercy.&rdquo;", "PROVERBS 28:13 (NIV)", y, CW, fill=SAGE_LT, accent=SAGE_D)
    y -= 8
    y = b.verse_box("&ldquo;Create in me a pure heart, O God, and renew a steadfast spirit within me.&rdquo;", "PSALM 51:10 (NIV)", y, CW)
    y -= 10
    y = b.section("Confess and renounce — two steps", y)
    y = b.steps([
        "<b>Confess:</b> name it honestly to God (and, where needed, confess to the person you wronged and make it right).",
        "<b>Renounce:</b> turn away from it. If a habit, place, app, or friendship keeps pulling you back, change your routine — do not just make promises.",
        "<b>Receive mercy:</b> thank God for forgiveness <i>before</i> you feel better. Feelings follow faith.",
    ], y) - 2
    y = b.pause_and_write("Lord, I bring You \u2026 and I receive Your mercy. (Write it plainly, then pray Psalm 51:10 aloud.)", y, lines=2)

    # ---------- p14 WORKSHEET CONFESSION ----------
    y = b.new_page()
    y = b.title_block("Part 1 · Worksheet", "Private confession<br/>&amp; surrender", y)
    y = b.para("This page is between you and God. Write honestly, pray, then <b>tear this page out</b> and destroy it (burn it safely) as a picture of sin confessed and gone. If you wronged someone, go and make it right this week.", "body_sm", M, y, CW) - 10
    y = b.section("Lord, I confess… (name it plainly)", y)
    y = b.ruled(y-4, 5, gap=25) - 6
    y = b.section("I renounce… (what I am turning away from, and what I will change)", y)
    y = b.ruled(y-4, 4, gap=25) - 6
    y = b.section("I surrender to You… (a person, habit, fear, or future I give back to God)", y)
    y = b.ruled(y-4, 3, gap=25) - 8
    y = b.prayer_card("Prayer of repentance",
        "Lord Jesus, I confess my sin to You — You see it all, and I hide nothing now. Forgive me and purify me, as You promised. Create in me a pure heart, O God, and renew a steadfast spirit within me. Help me to renounce what weighs me down, and to walk in Your light. Thank You for mercy. Amen.", y)

    # ---------- p15 GOALS TEACHING ----------
    y = b.new_page()
    y = b.title_block("Part 1 · Audit Yourself", "Prepare and set<br/>godly goals", y)
    y = b.para("You should <b>continuously examine yourself and prepare to set goals</b> in your life — not once in December, but as a rhythm. A goal surrendered to God is different from a wish shouted at the stars: it is prayerful, specific, and held with open hands. We plan, He directs; we commit, He establishes.", "body", M, y, CW) - 8
    y = b.para("Notice the company these verses keep: pray continually, be watchful <i>and thankful</i>, trust with all your heart, commit your way. Godly goal-setting is <b>prayer first</b>, planning second — and gratitude all the way through.", "body", M, y, CW) - 10
    y = b.verse_box("&ldquo;Pray continually&rdquo; (1 Thessalonians 5:17, NIV) &nbsp;·&nbsp; &ldquo;Devote yourselves to prayer, being watchful and thankful.&rdquo; (Colossians 4:2, NIV)", "PRAY WITHOUT STOPPING", y, CW)
    y -= 8
    y = b.verse_box("&ldquo;Trust in the Lord with all your heart and lean not on your own understanding; in all your ways submit to him, and he will make your paths straight.&rdquo;", "PROVERBS 3:5&ndash;6 (NIV)", y, CW, fill=SAGE_LT, accent=SAGE_D)
    y -= 8
    y = b.verse_box("&ldquo;Commit your way to the Lord; trust in Him and He will do this.&rdquo;", "PSALM 37:5 (NIV)", y, CW)
    y -= 10
    y = b.section("Write goals God can actually bless", y)
    y = b.checklist([
        "Make each goal <b>specific and prayable</b> — &ldquo;pray 15 minutes every morning before school&rdquo; beats &ldquo;be more spiritual.&rdquo;",
        "Keep it <b>kind and possible</b>. God is not grading you; He is growing you. Small steps daily beat heroic plans monthly.",
        "Write the <b>why</b> under each goal. &ldquo;Why?&rdquo; keeps you going when feelings change.",
        "Hold every goal with <b>open hands</b>: &ldquo;Lord, if You redirect me, I will follow You gladly.&rdquo;",
    ], y) - 2
    y = b.pause_and_write("The goal I most want to surrender to God right now is \u2026", y, lines=2)

    # ---------- p16 WORKSHEET GOALS ----------
    y = b.new_page()
    y = b.title_block("Part 1 · Worksheet", "My 2027 goals,<br/>surrendered to God", y)
    y = b.para("<b>Proverbs 3:5&ndash;6</b> · <b>Psalm 37:5</b> — write each goal, its first small step, and its &ldquo;why&rdquo;. Pray over this page regularly.", "body_sm", M, y, CW) - 8
    cats = [
        ("Spiritual", "e.g. pray __ mins daily; one verse a week (Habit 3)"),
        ("Family", "e.g. Sunday lunch with no phone; pray for Mum/Dad daily"),
        ("School / Work", "e.g. revision timetable; apply for ___ by March"),
        ("Health &amp; Rest", "e.g. sleep by 10:30; walk 20 mins; eat breakfast"),
        ("Finances", "e.g. save KES ______ monthly; give first, then spend"),
        ("Ministry / Serving", "e.g. join praise team; visit ___ once a month"),
    ]
    for title, hint in cats:
        y = b.para("<b>%s</b> &nbsp;<font color=\"#8A7768\"><i>%s</i></font>" % (title, hint), "body_sm", M, y, CW) - 2
        y = b.ruled(y-2, 2, gap=30) - 6
    y -= 2
    y = b.prayer_card("Commit your way",
        "Lord, I commit my way to You — every goal on this page. Direct my steps, correct me gently, and make my paths straight. I trust in You with all my heart. Amen.", y)

    # ---------- habit opener helper content pages ----------
    def habit_steps_page(title_kicker, title, intro, steps_list, challenge_title, challenge_items, tip_title=None, tip=None, verse=None):
        y = b.new_page()
        y = b.title_block(title_kicker, title, y, size=23)
        if intro:
            y = b.para(intro, "body", M, y, CW) - 10
        y = b.section("How to start — the affordable Kenyan way", y)
        y = b.steps(steps_list, y) - 2
        if verse:
            y = b.verse_box(verse[0], verse[1], y, CW)
            y -= 10
        y = b.section(challenge_title, y)
        y = b.checklist(challenge_items, y) - 4
        if tip:
            y = b.tip_box(tip_title or "Remember", tip, y)
        return y

    # ---------- p17 H1 OPENER ----------
    y = b.collage_opener("collage_prayer_jar.jpg", "Habit 1 of 6", "Create a Prayer Jar",
        "A prayer jar is simply a jar where you place your written prayers — and, beside it, a second jar for <b>answered prayers</b>. Every folded note is a seed planted in faith. Months later, when you move a prayer from the first jar to the second, you hold proof in your hands: <b>God heard. God answered.</b> You do not need to buy anything fancy — a clean jam jar, a ribbon, and scraps of paper are enough.",
        ("&ldquo;You are the light of the world. A town built on a hill cannot be hidden.&rdquo; &nbsp;·&nbsp; &ldquo;We love because he first loved us.&rdquo;", "MATTHEW 5:14 · 1 JOHN 4:19 (NIV)"))
    y -= 12
    y = b.section("Why it matters", y)
    y = b.para("Prayers we never write down are prayers we forget — and forgotten prayers make us think God is silent. A jar slows you down, helps you pray <b>specifically</b>, and builds a testimony you can return to in hard seasons. It also becomes a gentle witness: friends and family see a young person who takes prayer seriously, and their own faith is stirred. That is light on a hill.", "body", M, y, CW) - 10
    y = b.section("Start this week", y)
    y = b.checklist([
        "Yesterday&rsquo;s jam jar + ribbon + pen = today&rsquo;s prayer jar. <b>Make it today.</b>",
        "Write your first <b>3 prayers</b> \u2014 family, school/work, your walk with God.",
        "Tell one friend: <i>\u201cI&rsquo;m starting a prayer jar \u2014 pray with me.&rdquo;</i>",
    ], y)

    # ---------- p18 H1 STEPS ----------
    habit_steps_page("Habit 1 · Prayer Jar", "Start your<br/>prayer jar today",
        "You need: <b>2 clean glass jars</b> (or one jar with two sections), paper scraps (use old exercise-book pages or lovely washi-tape notes), a pen, and a ribbon or string. Cost: almost nothing — <i>hakuna haja ya kutumia pesa mingi</i> (no need to spend a lot).",
        [
            "<b>Prepare the jars.</b> Wash and dry them. Ribbon + label one <b>PRAYERS</b>, the second <b>ANSWERED PRAYERS</b> (it starts empty \u2014 that is fine).",
            "<b>Write one prayer per slip.</b> Be specific: name, need, date. Example: <i>&ldquo;Lord, please provide school fees for Term 1. — Amina, 28 Dec.&rdquo;</i> Fold it and drop it in.",
            "<b>Pray over the jar.</b> Place your hand on it and pray, &ldquo;Lord, I plant these prayers in faith. I trust You with every one.&rdquo;",
            "<b>Add often, judge never.</b> Add a note whenever a burden comes — before exams, for a sick relative, for your future. Aim for 2&ndash;3 new prayers a week.",
            "<b>Review monthly.</b> On the last Sunday, re-read the slips and pray again. When God answers, move it to ANSWERED PRAYERS with the date + how He answered.",
        ],
        "7-day challenge — your first week",
        [
            "<b>Day 1:</b> Make both jars and decorate them. Pray aloud over them.",
            "<b>Day 2:</b> Write 3 prayers: family, school/work, and your walk with God.",
            "<b>Day 3:</b> Write a prayer for a friend who needs encouragement. Tell them you prayed.",
            "<b>Day 4:</b> Pull out one slip and pray over it for 5 focused minutes.",
            "<b>Day 5:</b> Add a &ldquo;thank You&rdquo; prayer \u2014 put it straight in ANSWERED PRAYERS.",
            "<b>Day 6:</b> Invite a friend or sibling to add one prayer slip of their own.",
            "<b>Day 7:</b> Review the jar with God. Thank Him for every slip. Add one bold prayer for 2027.",
        ],
        "Trouble-shooting",
        "Jar feeling empty? Pray the Lord&rsquo;s Prayer slowly, then write down one line for each phrase. Jar feeling full of unanswered prayers? Keep praying, keep trusting — and re-read page 12 when doubt whispers.",
        verse=("&ldquo;And the prayer offered in faith will make the sick person well.&rdquo;", "JAMES 5:15 (NIV) — faith-filled prayer changes things"))

    # ---------- p19 H1 WORKSHEET ----------
    y = b.new_page()
    y = b.title_block("Habit 1 · Worksheet", "My prayer jar tracker", y)
    y = b.para("Log each prayer you drop in. When God answers, move the slip to <b>ANSWERED PRAYERS</b>, fill the last column, and praise Him out loud.", "body_sm", M, y, CW) - 8
    rows = [["#", "Date prayed", "My prayer (short)", "Answered? Date &amp; how God answered"]]
    for i in range(1, 11):
        rows.append([str(i), "", "", ""])
    y = b.table(y, [26, 86, 178, 209], rows, row_h=34, header_h=28)
    y -= 10
    y = b.section("A prayer I keep coming back to this month", y)
    y = b.ruled(y-4, 2, gap=26) - 6
    y = b.prayer_card("Pray over your jar",
        "Lord, every slip in this jar is a seed of trust. Hear my prayers, answer in Your perfect way, and teach me to wait with hope. When You answer, let me never forget to say thank You. Amen.", y)

    # ---------- p20 H2 OPENER ----------
    y = b.collage_opener("collage_gratitude.jpg", "Habit 2 of 6", "Start a Gratitude Journal",
        "A gratitude journal is a notebook where, each day, you write: <b>&ldquo;Today I am thankful for…&rdquo;</b> — and finish the sentence. It can be one line or one page. On hard days it will do what feelings cannot: <b>remind you of God&rsquo;s faithfulness with evidence.</b> One exercise book, five minutes, zero cost.",
        ("&ldquo;Give thanks in all circumstances; for this is God&rsquo;s will for you in Christ Jesus.&rdquo;", "1 THESSALONIANS 5:18 (NIV)"))
    y -= 12
    y = b.section("Why it matters", y)
    y = b.para("Thanksgiving rewires a complaining heart. The Bible links gratitude with peace: when we present our requests <i>with thanksgiving</i>, God&rsquo;s peace guards our hearts (Philippians 4:6). A daily gratitude habit also makes you a more joyful, generous friend — people love being near someone who notices goodness.", "body", M, y, CW) - 10
    y = b.section("Start this week", y)
    y = b.checklist([
        "Find <b>one exercise book</b> \u2014 this is your gratitude journal. Date page one today.",
        "Write tonight&rsquo;s line: <i>\u201cToday I am thankful for \u2026\u201d</i> \u2014 be specific!",
        "Put the pen <b>on top of the closed book</b> by your bed, ready for tomorrow.",
    ], y)

    # ---------- p21 H2 STEPS + 30 PROMPTS ----------
    y = b.new_page()
    y = b.title_block("Habit 2 · Gratitude Journal", "How to start —<br/>and 30 day prompts", y, size=23)
    y = b.steps([
        "<b>Get one notebook</b> and keep it by your bed or Bible. Write the date, then: <i>&ldquo;Today I am thankful for…&rdquo;</i>",
        "<b>Be specific.</b> Not just &ldquo;family&rdquo; — &ldquo;Mum&rsquo;s chapati and her laugh at breakfast.&rdquo; Specific thanks grows specific trust.",
        "<b>Close with a verse or a line of praise.</b> One sentence is plenty: <i>&ldquo;Asante Yesu — thank You, Jesus.&rdquo;</i>",
        "<b>Review weekly.</b> On Sunday, re-read the week&rsquo;s entries and thank God again, out loud.",
    ], y) - 4
    y = b.section("Your first 30 prompts (one per day — pick, pray, write)", y)
    prompts30 = [
        "A meal I enjoyed", "A person who encouraged me", "My health today", "A safe journey",
        "School / work provision", "A answered prayer (small counts!)", "My family", "A friend&rsquo;s kindness",
        "God&rsquo;s protection I didn&rsquo;t see", "Something in nature today", "A lesson from a hard day", "Music that lifted me",
        "Money that came just in time", "Rest / sleep", "A Scripture that spoke", "Church / youth group",
        "A door that opened", "A &ldquo;no&rdquo; that protected me", "Laughter today", "My home / shelter",
        "A teacher or mentor", "Strength for an exam/task", "Forgiveness I received", "Forgiveness I gave",
        "A phone call / message from someone", "Food on the table", "A new opportunity", "God&rsquo;s patience with me",
        "A answered prayer from my jar", "Jesus Himself — His love this year",
    ]
    # two columns of numbered prompts
    half = 15
    left = prompts30[:half]; right = prompts30[half:]
    colw = (CW-18)/2
    y1 = y
    for i, t in enumerate(left, 1):
        y1 = b.para("<b>%d.</b> %s" % (i, t), "body_sm", M, y1, colw) - 3
    y2 = y
    for i, t in enumerate(right, half+1):
        y2 = b.para("<b>%d.</b> %s" % (i, t), "body_sm", M+colw+18, y2, colw) - 3
    y = min(y1, y2) - 8
    y = b.tip_box("On hard days", "Write the smallest true thing: <i>&ldquo;Today I am thankful that God sustained me through today.&rdquo;</i> Gratitude in <b>all</b> circumstances is not pretending — it is trusting.", y)
    y = b.pause_and_write("Today I am thankful for \u2026 (write today\u2019s line here, then keep going in your notebook)", y, lines=2)

    # ---------- p22 H2 WORKSHEET ----------
    y = b.new_page()
    y = b.title_block("Habit 2 · Worksheet", "Today I am<br/>thankful for…", y)
    y = b.para("Printed journal lines for your first week \u2014 then keep going in your own notebook. Date each entry. Keep going afterwards — <i>hakuna siku bila asante</i> (no day without thanksgiving).", "body_sm", M, y, CW) - 8
    for d in range(1, 8):
        y = b.para("<b>Day %d</b> &nbsp; Date: .................... &nbsp; Today I am thankful for…" % d, "body_sm", M, y, CW) - 2
        y = b.ruled(y-2, 2, gap=24) - 6
    y -= 2
    y = b.prayer_card("A gratitude prayer",
        "Thank You, Lord, for this day and everything in it — seen and unseen. Open my eyes to Your goodness again tomorrow. Asante Yesu, always. Amen.", y)

    # ---------- p23 H3 OPENER ----------
    y = b.collage_opener("collage_verse.jpg", "Habit 3 of 6", "Memorise a Verse Weekly",
        "One verse a week. That is it — <b>52 verses in a year</b>, hidden in your heart like treasure in a drawer you open all year long. Memorising Scripture is not a school exercise; it is <b>carrying God&rsquo;s voice with you</b> into matatus, exams, hospital wards, and 2 a.m. worries.",
        ("&ldquo;I have hidden your word in my heart that I might not sin against you.&rdquo;", "PSALM 119:11 (NIV)"))
    y -= 12
    y = b.section("Why it matters", y)
    y = b.para("&ldquo;Let the message of Christ dwell among you richly&rdquo; (Colossians 3:16) — a memorised verse dwells in you richly even when your Bible is at home. And Joshua was told to <b>speak</b> the Book out loud and <b>meditate day and night</b> (Joshua 1:8). A verse you can say is a verse you can live by.", "body", M, y, CW) - 10
    y = b.section("Start this week", y)
    y = b.checklist([
        "Choose <b>Week 1: Philippians 4:13</b> from page 25 \u2014 and say it aloud 5 times today.",
        "Write it by hand in a small notebook you can carry in your bag.",
        "Challenge a friend: <i>\u201cWe memorise the same verse this week \u2014 Sunday we recite!&rdquo;</i>",
    ], y)

    # ---------- p24 H3 STEPS ----------
    habit_steps_page("Habit 3 · Memorise Scripture", "Hide one verse<br/>in your heart",
        "You need: your Bible, a small notebook or phone note, and five honest minutes a day. Read the verse <b>aloud</b> — Joshua 1:8 says <i>speak it out</i>. Hearing your own voice say it is how it sinks from the page to the heart.",
        [
            "<b>Choose</b> this week&rsquo;s verse from the 52-verse table (page 25). Start with <b>Philippians 4:13</b>, then <b>Psalm 23:5</b>, then <b>Proverbs 31:25&ndash;26</b>.",
            "<b>Read it 5 times aloud</b> — slowly, like you mean it. Then read it once more with your name in it: <i>&ldquo;I can do all things through Christ who strengthens <b>me</b>.&rdquo;</i>",
            "<b>Break it into chunks.</b> Learn phrase by phrase. Cover a word, say the verse, uncover, check. Struggling is part of learning — keep going.",
            "<b>Write it by hand</b> once a day. Handwriting engraves memory far better than scrolling.",
            "<b>Say it in real life.</b> Use the verse in prayer that day. &ldquo;Lord, You strengthen me — here I am, in this exam / this job / this fear.&rdquo;",
            "<b>Sunday review:</b> say all your verses so far to a friend, mentor, or youth leader. Tick the tracker (page 26). Celebrate — <i>hongera!</i> (well done!).",
        ],
        "7-day verse rhythm (repeat weekly)",
        [
            "<b>Mon:</b> Read aloud 10×. Write it once. <b>Tue:</b> Chunk it; learn half. <b>Wed:</b> Learn the second half.",
            "<b>Thu:</b> Say it from memory ×5; pray it. <b>Fri:</b> Say it while walking / on the matatu.",
            "<b>Sat:</b> Teach it to someone (even a sibling!). <b>Sun:</b> Recite + tick tracker. Choose next week&rsquo;s verse.",
        ],
        "If you forget…",
        "Forgetting is not failing — even David had to make effort to &ldquo;hide&rdquo; the word. Re-open the verse, re-read it aloud, and start again. <b>One verse imperfectly memorised beats zero verses perfectly planned.</b> Grace, not guilt.",
        verse=("&ldquo;Keep this Book of the Law always on your lips; meditate on it day and night…&rdquo;", "JOSHUA 1:8 (NIV) — speak it out, day and night"))

    # ---------- p25 52 VERSES ----------
    y = b.new_page()
    y = b.title_block("Habit 3 · Your Yearly Plan", "52 verses for 2027", y, size=23)
    y = b.para("One per week. <b>Weeks 1&ndash;3 are your launch pad.</b> Tick the box when you can say it from memory — then keep saying it. (Refs are NIV unless noted.)", "body_sm", M, y, CW) - 8
    verses = [
        (1,"Philippians 4:13","Strength for all things"), (2,"Psalm 23:5","My cup overflows"),
        (3,"Proverbs 31:25&ndash;26","Strength &amp; dignity; speaks with wisdom"), (4,"Psalm 139:23&ndash;24","Search me, O God"),
        (5,"Lamentations 3:22&ndash;23","Great is Thy faithfulness"), (6,"Psalm 90:12","Number our days"),
        (7,"Joshua 1:8","Meditate day &amp; night"), (8,"Psalm 119:11","Hidden in my heart"),
        (9,"Proverbs 3:5&ndash;6","Trust in the Lord"), (10,"Psalm 37:5","Commit your way"),
        (11,"1 John 1:9","Confess &amp; be forgiven"), (12,"Jeremiah 29:11","Hope and a future"),
        (13,"Isaiah 41:10","Do not fear; I am with you"), (14,"Deuteronomy 31:8","The Lord goes before you"),
        (15,"Psalm 46:1","God is our refuge"), (16,"Psalm 56:3","When I am afraid, I trust"),
        (17,"Isaiah 40:31","Renew strength; wait on the Lord"), (18,"Galatians 6:9","Do not grow weary"),
        (19,"Romans 12:12","Joyful in hope, patient, faithful"), (20,"Colossians 4:2","Devoted to prayer"),
        (21,"1 Thessalonians 5:17","Pray continually"), (22,"Psalm 95:1&ndash;2","Sing for joy; come with thanks"),
        (23,"Colossians 3:16","Let Christ&rsquo;s message dwell richly"), (24,"Psalm 42:1&ndash;2","As the deer pants…"),
        (25,"Matthew 5:14","Light of the world"), (26,"1 John 4:19","He loved us first"),
        (27,"1 Thessalonians 5:18","Give thanks in all circumstances"), (28,"Psalm 51:10","A pure heart, O God"),
        (29,"Proverbs 28:13","Confess &amp; renounce; find mercy"), (30,"Ephesians 5:15&ndash;16","Make the most of every opportunity"),
        (31,"Psalm 19:14","Words pleasing to God"), (32,"Psalm 103:1&ndash;2","Forget not His benefits"),
        (33,"Hebrews 11:1","Faith is confidence…"), (34,"Romans 8:28","All things work for good"),
        (35,"Psalm 34:8","Taste and see the Lord is good"), (36,"John 15:5","Remain in Me; bear fruit"),
        (37,"Psalm 1:2&ndash;3","Like a tree planted by streams"), (38,"2 Timothy 3:16&ndash;17","All Scripture is God-breathed"),
        (39,"James 1:5","Ask God for wisdom"), (40,"Mark 1:35","Jesus withdrew to pray"),
        (41,"Psalm 16:11","Fullness of joy in His presence"), (42,"Micah 6:8","Walk humbly with your God"),
        (43,"Galatians 5:22&ndash;23","Fruit of the Spirit"), (44,"Ephesians 2:10","Created for good works"),
        (45,"Romans 15:13","Overflow with hope"), (46,"Psalm 27:1","The Lord is my light"),
        (47,"Psalm 118:24","This is the day the Lord has made"), (48,"Lamentations 3:40","Examine our ways; return"),
        (49,"1 Corinthians 15:10","By the grace of God I am…"), (50,"Proverbs 16:3","Commit your work to the Lord"),
        (51,"Habakkuk 2:2","Write the vision"), (52,"Isaiah 43:18&ndash;19","Behold, a new thing"),
    ]
    def verse_rows(data, xcol, ytop):
        yy = ytop; colw = (CW-16)/2
        for wk, ref, theme in data:
            b.c.saveState()
            b.c.setStrokeColor(MUTED); b.c.setLineWidth(0.9)
            b.c.roundRect(xcol+colw-14, yy-13, 11, 11, 2.5, stroke=1, fill=0)
            b.c.restoreState()
            yy = b.para("<b>Wk %d</b> · %s — <i>%s</i>" % (wk, ref, theme), "cell", xcol, yy, colw-20, ) - 4
        return yy
    ytop = y
    y1 = verse_rows(verses[:26], M, ytop)
    y2 = verse_rows(verses[26:], M+(CW+16)/2, ytop)
    y = min(y1, y2) - 6
    y = b.tip_box("Make it yours", "Missed a week? Just continue — the table waits for you, it does not chase you. Write your start date here: <b>Week 1 begins: ____ / ____ / 2027</b>.", y)

    # fix accidental non-ascii in kicker above by overpainting? (kept simple: redraw kicker area not needed)

    # ---------- p26 H3 WORKSHEET TRACKER ----------
    y = b.new_page()
    y = b.title_block("Habit 3 · Worksheet", "Hide it in your heart", y)
    y = b.para("For each week: <b>Read it · Write it · Say it · Live it.</b> Use these four boxes for Week 1, then keep going in your notebook.", "body_sm", M, y, CW) - 10
    boxes = [
        ("1 · READ IT ALOUD (5×)", "Write the verse here in your own handwriting:"),
        ("2 · WRITE IT BY HAND", "Write it again — slower. Underline the words God stresses:"),
        ("3 · SAY IT OUT LOUD", "Who will you say it to this week? Friend / mentor / family (name):"),
        ("4 · LIVE IT TODAY", "One real situation where this verse applies today:"),
    ]
    for t, hint in boxes:
        y = b.section(t, y)
        y = b.para("<i>%s</i>" % hint, "caption", M, y, CW) - 2
        y = b.ruled(y-2, 2, gap=23) - 4
    y -= 2
    rows = [["Month", "Verses memorised (refs)", "My favourite this month &amp; why"]]
    for mname in ["January","February","March","April","May","June","July","August","September","October","November","December"]:
        rows.append([mname, "", ""])
    y = b.table(y, [110, 190, 199], rows, row_h=15, header_h=22)
    y -= 10
    y = b.prayer_card("Prayer",
        "Lord, hide Your word in my heart. Let it dwell in me richly, guide my lips, and bear fruit in my daily life. Amen.", y)

    # ---------- p27 H4 OPENER ----------
    y = b.collage_opener("collage_date_god.jpg", "Habit 4 of 6", "A Weekly Date With God",
        "Block one unhurried hour each week for God alone — a <b>date</b>, not a duty. Blanket, Bible, snacks, phone on silent. A park bench, your bedroom floor, or the church garden all work. Kenya in December is warm; a shady tree and a breeze are gift enough.",
        ("&ldquo;As the deer pants for streams of water, so my soul pants for you, my God. My soul thirsts for God, for the living God.&rdquo;", "PSALM 42:1&ndash;2 (NIV)"))
    y -= 12
    y = b.section("Why it matters", y)
    y = b.para("Jesus Himself withdrew to lonely places to pray (Mark 1:35; Luke 5:16). A weekly date protects your relationship with God from becoming only &ldquo;meeting + ministry + quick morning&rdquo;. In that quiet hour He speaks, heals, redirects, and reminds you: <b>you are loved before you are useful.</b>", "body", M, y, CW) - 10
    y = b.section("Start this week", y)
    y = b.checklist([
        "Pick your <b>weekly slot</b> now (day + time) and write it in your planner / phone.",
        "Pack the simple kit: <b>Bible, notebook, pen, blanket, snack, water</b>.",
        "Tell your phone: <b>silent + face-down</b> for that hour. God has your full attention.",
    ], y)

    # ---------- p28 H4 STEPS ----------
    habit_steps_page("Habit 4 · Date With God", "Plan your weekly<br/>date with God",
        "<b>Cheap Kenyan way:</b> no café budget needed. Use a leso/blanket on the grass, carry a bottle of water and roasted maize or fruit, and bring your Bible and notebook. At home: cushion corner, candle or lamp, phone in another room.",
        [
            "<b>Choose the slot.</b> Pick ONE weekly time you can keep (e.g. Saturday 10 a.m., or Wednesday 6 p.m.) and write it in your planner like an appointment with a person — because it is.",
            "<b>Prepare simply.</b> Bible, notebook + pen, a snack/drink, blanket or shawl. Phone on <b>silent and face-down</b> — this hour is not for scrolling.",
            "<b>Begin with worship (10 mins).</b> Sing or listen intentionally (Habit 5), read Psalm 42 aloud slowly.",
            "<b>Read &amp; reflect (20 mins).</b> One passage, slowly. Write: <i>What did You say, Lord? What do You want me to do?</i>",
            "<b>Pray specifically (15 mins).</b> Bring your prayer jar list; pray over people by name; sit in silence a few minutes and listen.",
            "<b>Close &amp; carry it.</b> Write one action for the week and one sentence of thanks. Greet the week as a person who has met with God.",
        ],
        "Your first 4 dates (variety helps)",
        [
            "<b>Date 1 — Park picnic:</b> blanket + Bible + fruit. Read Psalm 42. Listen to birds; thank God aloud.",
            "<b>Date 2 — Bedroom corner:</b> cushions + candle + tea. Journal a &ldquo;state of my heart&rdquo; page.",
            "<b>Date 3 — Church garden:</b> take a prayer walk, praying for each building/friend by name.",
            "<b>Date 4 — Sunset sit:</b> no agenda except worship + silence. Write what God impresses on you.",
        ],
        "If the week explodes…",
        "Life happens — exams, night shifts, family needs. Keep the date, shrink it: <b>even 20 faithful minutes count</b>. Move it to another day rather than cancelling it. God is never disappointed by a shorter date; He is honoured by a kept one.",
        verse=("&ldquo;Very early in the morning… Jesus got up, left the house and went off to a solitary place, where he prayed.&rdquo;", "MARK 1:35 (NIV) — follow His rhythm"))

    # ---------- p29 H4 WORKSHEET ----------
    y = b.new_page()
    y = b.title_block("Habit 4 · Worksheet", "My weekly date<br/>with God", y)
    y = b.para("My chosen weekly slot: Day .................... Time .................... Place .................... &nbsp;|&nbsp; Phone plan: <b>silent / another room</b> (circle one).", "body_sm", M, y, CW) - 10
    y = b.section("Date planner \u2014 plan 7 weeks ahead", y)
    rows = [["Date", "Place", "Passage / focus", "One thing God said / highlighted"]]
    for _ in range(7):
        rows.append(["", "", "", ""])
    y = b.table(y, [92, 120, 130, 157], rows, row_h=30, header_h=28)
    y -= 12
    y = b.section("My journal — after my date with God", y)
    y = b.ruled(y-4, 6, gap=27, number=False) - 6
    y = b.prayer_card("Pray this as you sit down",
        "Lord, here I am — just me and You. Quiet my heart like a deer by still waters. Speak, Lord; Your servant is listening. Amen.", y)

    # ---------- p30 H5 OPENER ----------
    y = b.collage_opener("collage_worship.jpg", "Habit 5 of 6", "Worship Intentionally",
        "Worship music is powerful — but only when it is <b>worship</b>, not background noise for washing dishes. Intentional worship means you <b>sing, pray, and journal the lyrics</b> as your own prayer. The song stops being &ldquo;theirs&rdquo; and becomes <b>yours and His</b>.",
        ("&ldquo;Come, let us sing for joy to the Lord&rdquo; · &ldquo;Sing… with gratitude in your hearts to God.&rdquo;", "PSALM 95:1&ndash;2 · COLOSSIANS 3:16 (NIV)"))
    y -= 12
    y = b.section("Why it matters", y)
    y = b.para("What fills your ears fills your heart. Songs you rehearse daily become the voice in your head during trials. Choose lyrics that are <b>true</b> (Scripture-shaped), then sing them as prayers until they are yours.", "body", M, y, CW) - 10
    y = b.section("Start this week", y)
    y = b.checklist([
        "Pick <b>Song #1</b> \u2014 a song whose words you could pray sincerely today.",
        "Listen once with a notebook open. Star the line that pierces you.",
        "Sing it aloud in prayer \u2014 even quietly in your room counts as worship.",
    ], y)

    # ---------- p31 H5 STEPS ----------
    y = b.new_page()
    y = b.title_block("Habit 5 · Worship Music", "Make listening<br/>into worship", y, size=23)
    y = b.steps([
        "<b>Choose one song.</b> Bible-based lyrics first: praise, thanksgiving, surrender songs you can pray word-for-word.",
        "<b>Listen once, notebook open.</b> Write the line that pierces you. Why that line? What is God saying?",
        "<b>Sing it as YOUR prayer.</b> Change &ldquo;You are good&rdquo; into &ldquo;Lord, You are good <i>to me</i> — here is where…&rdquo; Sing aloud if you can; a whisper in a hostel bunk still counts.",
        "<b>Journal one verse the song echoes.</b> Find it (search memory or your Bible app&rsquo;s search), write the reference, meditate on it (Habit 3!).",
        "<b>Repeat for a week.</b> One song, daily, deeply — beats fifty songs shallowly. Add a new song each week to build your 2027 playlist (page 32).",
    ], y) - 4
    y = b.section("7-day worship challenge", y)
    y = b.checklist([
        "<b>Day 1:</b> Pick Song #1. Listen + journal the piercing line.",
        "<b>Day 2:</b> Sing it in prayer. Name the situation it speaks into.",
        "<b>Day 3:</b> Find + write its Scripture verse. Pray the verse.",
        "<b>Day 4:</b> Share it with a friend; sing/pray it together (even by voice note!).",
        "<b>Day 5:</b> Sing it during chores/commute — as worship, not background.",
        "<b>Day 6:</b> Write your own short verse/paraphrase inspired by the song.",
        "<b>Day 7:</b> Worship date (Habit 4): sing Song #1 aloud, thank God, choose Song #2.",
    ], y) - 4
    y = b.verse_box("&ldquo;Let the message of Christ dwell among you richly… singing to God with gratitude in your hearts.&rdquo;", "COLOSSIANS 3:16 (NIV)", y, CW)
    y -= 8
    y = b.tip_box("Build a godly ear", "Quick test for any song: <i>Could I pray these words sincerely? Do they honour Jesus? Would I sing them in church?</i> If yes — keep. If not — love the artist, guard your heart. <b>Guard your playlist like you guard your prayer life — because it feeds it.</b>", y)

    # ---------- p32 H5 WORKSHEET PLAYLIST ----------
    y = b.new_page()
    y = b.title_block("Habit 5 · Worksheet", "My 2027 worship<br/>playlist", y)
    y = b.para("Add one intentional song each week. Note the Scripture it echoes and the moment it became <i>your</i> prayer.", "body_sm", M, y, CW) - 8
    rows = [["#", "Song &amp; artist", "Scripture it echoes", "Why it moves me / when I use it"]]
    for i in range(1, 11):
        rows.append([str(i), "", "", ""])
    y = b.table(y, [26, 168, 118, 187], rows, row_h=33, header_h=28)
    y -= 10
    y = b.section("Lyrics journal — a line I am praying this week", y)
    y = b.ruled(y-4, 3, gap=26) - 8
    y = b.prayer_card("A worship prayer",
        "Lord, let my whole heart sing to You — not just my lips. Put a new song in my mouth, and let gratitude fill my heart all year. Amen.", y)

    # ---------- p33 H6 OPENER ----------
    y = b.collage_opener("collage_letter.jpg", "Habit 6 of 6", "Write a Letter to God",
        "At the beginning of the year, sit with God and write Him a letter: <b>&ldquo;Dear Lord…&rdquo;</b> Seal it. Put it away. <b>Open it on 31 December 2027</b> and read, with tears or laughter, how faithfully He led you. Few pages you will ever write will preach to you like this one.",
        ("&ldquo;&lsquo;For I know the plans I have for you,&rsquo; declares the Lord, &lsquo;plans to prosper you and not to harm you, plans to give you hope and a future.&rsquo;&rdquo;", "JEREMIAH 29:11 (NIV)"))
    y -= 12
    y = b.section("Why it matters", y)
    y = b.para("A letter slows your heart into honesty. It captures your faith <i>before</i> the answers — your fears, your hopes, your God-shaped dreams for 2027. On 31 December, it becomes a mirror of God&rsquo;s faithfulness and a launchpad for 2028.", "body", M, y, CW) - 10
    y = b.section("Start this week", y)
    y = b.checklist([
        "Book a <b>quiet hour</b> before the year begins \u2014 candle, Bible, blank pages.",
        "Write <b>\u201cDear Lord \u2026\u201d</b> using the prompts on page 34.",
        "Seal it, write <b>\u201cOpen 31 Dec 2027\u201d</b>, and set your phone reminder for that date.",
    ], y)

    # ---------- p34 H6 TEMPLATE ----------
    y = b.new_page()
    y = b.title_block("Habit 6 · Letter to God", "Your &ldquo;Dear Lord&rdquo; letter", y, size=23)
    y = b.para("Write yours on the lined pages that follow (page 35) — or copy this template onto a clean sheet. Use your own words; God loves <i>your</i> voice, not a perfect one.", "body_sm", M, y, CW) - 8
    # letter prompts follow
    y = b.para("<b>Dear Lord,</b> &nbsp; Date: __ Christmas / New Year season, 2026&ndash;27", "script_sm", M+10, y, CW-10) - 8
    prompts = [
        "Thank You, Lord, for 2026 — especially for… (name 3 specific mercies):",
        "Lord, I am sorry for… (confess honestly; see page 14):",
        "Here is where I saw You this year… (a moment I will never forget):",
        "Here is what frightens me about 2027… (name it — He can carry it):",
        "Here is what I am hoping and praying for in 2027… (family, school/work, health, ministry):",
        "Lord, this year I want to grow in… (one character trait, one habit):",
        "My word for 2027 is __________ because…",
        "Scripture I am standing on this year is __________ (write the verse):",
        "One bold prayer I am planting in faith is…",
    ]
    for pr in prompts:
        y = b.para(pr, "body_sm", M+10, y, CW-10) - 3
        y = b.ruled(y-2, 1, gap=25, x=M+10, w=CW-10) - 6
    y = b.para("<b>With all my heart, I commit 2027 to You.</b> &nbsp; Your child, ____________________", "script_sm", M+10, y, CW-10) - 10
    y = b.tip_box("Seal it, store it, set the date", "Fold, seal in an envelope, write on it: <b>&ldquo;Open 31 Dec 2027&rdquo;</b>. Store it in your Bible or drawer. Put a phone reminder for <b>31 December 2027</b>: &ldquo;Open my letter to God!&rdquo; Then — wait and watch what the Lord does. <i>Subira</i> (patience) is part of the miracle.", y)

    # ---------- p35 LETTER LINED PAGES ----------
    y = b.new_page()
    y = b.title_block("Habit 6 · Lined Pages", "Dear Lord…", y)
    y = b.para("Date: ______________________ &nbsp;&nbsp; <i>Write slowly. Write truthfully. Write from the heart.</i>", "script_sm", M, y, CW) - 14
    y = b.ruled(y-6, 19, gap=27) - 10
    y = b.para("With all my heart, &nbsp; Your child, ______________________", "script_sm", M, y, CW) - 10
    y = b.section("On the envelope write", y)
    y = b.para("&ldquo;OPEN ON 31 DECEMBER 2027 — MY LETTER TO GOD&rdquo; &nbsp;·&nbsp; Store it safely. Tell one trusted friend where it is, so they can remind you.", "body_sm", M, y, CW)

    # ---------- p36 VISION BOARD ----------
    y = b.new_page()
    y = b.title_block("Final Pages", "2027 vision board", y)
    y = b.para("Cut, draw, or write your way into 2027. Paste printed pictures or photos, write Scriptures, and pin this where you will see it daily (bedroom wall, study corner, inside your locker door). <b>&ldquo;So he answered me: &lsquo;Write the vision; make it plain on tablets…&rsquo;&rdquo; — Habakkuk 2:2 (NIV)</b>", "body_sm", M, y, CW) - 10
    boxes = [
        ("MY WALK WITH GOD", "A verse / picture / habit"),
        ("FAMILY & HOME", "People & moments I treasure"),
        ("SCHOOL / WORK DREAM", "The goal that stretches me"),
        ("HEALTH & REST", "How I will care for this body"),
        ("GIVING & MINISTRY", "How I will serve & bless others"),
        ("A PLACE / PERSON I'M PRAYING FOR", "Draw or paste here"),
    ]
    bw, bh = (CW-14)/2, 150
    bx = [M, M+bw+14]
    by_top = [y, y, y-bh-14, y-bh-14, y-2*bh-28, y-2*bh-28]
    for idx, (t, hint) in enumerate(boxes):
        col = idx % 2; rowi = idx // 2
        x0 = bx[col]; ytop = y - rowi*(bh+14)
        yb = ytop - bh
        b.c.saveState()
        b.c.setStrokeColor(BLUSH_D); b.c.setLineWidth(1.2); b.c.setDash(6, 4)
        p = b.c.beginPath(); p.roundRect(x0, yb, bw, bh, 14); b.c.drawPath(p, stroke=1, fill=0)
        b.c.setDash()
        b.c.setFillColor(PINK); b.c.setFont("Poppins-Bold", 8.5)
        b.c.drawString(x0+14, ytop-20, t)
        b.c.setFillColor(MUTED); b.c.setFont("Poppins-Italic", 8)
        b.c.drawString(x0+14, ytop-33, hint)
        b.c.restoreState()
    y = y - 3*bh - 40
    y = b.para("<b>My 2027 theme verse:</b> ______________________________________________________", "body_sm", M, y, CW) - 6
    y = b.para("<b>My word for the year:</b> ____________ &nbsp;&nbsp; <b>God, I trust You with:</b> ____________", "body_sm", M, y, CW)

    # ---------- p37 21 DAYS TRACKER ----------
    y = b.new_page()
    y = b.title_block("Final Pages", "21 days of prayer<br/>&amp; fasting", y)
    y = b.para("Choose your 21 days (e.g. 1&ndash;21 January, or a season God highlights). Each day: a focus, a Scripture, and prayer. Fast as your health and church guidance allow — young people should be wise and safe; consult a parent/pastor about food fasts. <b>Water fasts and juice fasts need care — when in doubt, fast screens or meals with guidance.</b>", "body_sm", M, y, CW) - 10
    # grid 3 cols x 7 rows boxes
    bw3 = (CW-24)/3; bh3 = 56
    for i in range(21):
        col = i % 3; rowi = i // 3
        x0 = M + col*(bw3+12); ytop = y - rowi*(bh3+9); yb = ytop-bh3
        b.c.saveState()
        b.c.setFillColor(white if i % 2 == 0 else BLUSH); b.c.setStrokeColor(BLUSH_D); b.c.setLineWidth(1)
        p = b.c.beginPath(); p.roundRect(x0, yb, bw3, bh3, 10); b.c.drawPath(p, stroke=1, fill=1)
        b.c.setFillColor(BROWN2); b.c.setFont("Poppins-Bold", 10); b.c.drawString(x0+10, ytop-18, "Day %d" % (i+1))
        b.c.setStrokeColor(MUTED); b.c.setLineWidth(0.9)
        b.c.roundRect(x0+bw3-26, ytop-22, 13, 13, 3, stroke=1, fill=0)
        b.c.setFillColor(MUTED); b.c.setFont("Poppins-Italic", 7.5)
        b.c.drawString(x0+10, ytop-34, "Focus:")
        b.c.setStrokeColor(LINE); b.c.line(x0+10, yb+14, x0+bw3-10, yb+14)
        b.c.restoreState()
    y = y - 7*bh3 - 54 - 6
    y = b.para("<b>I begin on:</b> ____ / ____ / 2027 &nbsp;&nbsp; <b>My fasting pattern:</b> ______________________________ &nbsp;&nbsp; <b>I am praying mainly for:</b> ______________________________", "body_sm", M, y, CW) - 8
    y = b.tip_box("Finish strong", "On Day 21, add your answers to the Answered Prayers Log (next page) and move slips in your prayer jar (Habit 1). <i>Hongera</i> — you finished what you started with God.", y)

    # ---------- p38 ANSWERED PRAYERS LOG ----------
    y = b.new_page()
    y = b.title_block("Final Pages", "Answered prayers log", y)
    y = b.para("Your 2027 testimony bank. Every answered prayer — big or small — gets written here with its date. In December, read this whole page aloud and weep with gratitude.", "body_sm", M, y, CW) - 8
    rows = [["Date prayed", "My prayer", "Date answered", "How God answered (testimony)"]]
    for _ in range(9):
        rows.append(["", "", "", ""])
    y = b.table(y, [86, 150, 90, 173], rows, row_h=50, header_h=30)
    y -= 10
    y = b.para("My favourite answered prayer of 2027 (rewrite when God answers):", "h3", M, y, CW) - 4
    y = b.ruled(y-4, 3, gap=26)

    # ---------- p39 CLOSING ----------
    y = b.new_page()
    y = b.title_block("", "A closing blessing", y)
    y = b.para("Friend, if you have worked through even part of this book honestly — searching, thanking, confessing, planning, and planting small habits — you have already begun 2027 differently. God does not measure your year by perfection. He measures it by <b>closeness</b>. Keep returning to Him. Keep numbering your days. Keep hiding His Word in your heart.", "body", M, y, CW) - 10
    y = b.prayer_card("Recommitment prayer — pray this aloud",
        "Lord Jesus, I recommit my life and my 2027 to You. Search me, forgive me, and fill me afresh with Your Holy Spirit. Teach me to pray continually, to trust You with all my heart, and to commit my way to You. Make me fruitful — in prayer, in Your Word, in love for people, and in every good work You prepared for me. I will not lean on my own understanding; I will follow You. In Jesus&rsquo; name, Amen!", y)
    y -= 14
    y = b.verse_box("&ldquo;May the God of hope fill you with all joy and peace as you trust in him, so that you may overflow with hope by the power of the Holy Spirit.&rdquo;", "ROMANS 15:13 (NIV)", y, CW, fill=SAGE_LT, accent=SAGE_D)
    y -= 12
    y = b.para("<b>Mwaka wa 2027 ni mwaka wa ukuaji</b> — 2027 is a year of growth. <i>Hatua kwa hatua, na Yesu kwanza</i> — step by step, and Jesus first. We will see you in the prayers, youth services, and answered-prayer testimonies of the year. <b>God bless you, abundantly.</b>", "lead", M, y, CW) - 10
    y = b.para("— With love, <b>CHRISCO Youth Aflame</b>", "script", M, y, CW) - 12
    y = b.section("Take this with you into 2027", y)
    y = b.checklist([
        "My <b>prayer jar</b> is ready (Habit 1, page 17) \u2014 prayers in, answered prayers out, all year.",
        "My <b>gratitude journal</b> opens tonight (Habit 2, page 20): <i>\u201cToday I am thankful for \u2026\u201d</i>",
        "My <b>verse for this week</b> is __________ (Habit 3, page 25) \u2014 I will say it aloud daily.",
        "My <b>date with God</b> is every __________ at __________ (Habit 4, page 27).",
        "<b>Song #1</b> I am worshipping with is ____________________ (Habit 5, page 30).",
        "My <b>letter to God</b> is sealed \u2014 <i>\u201cOpen 31 Dec 2027&rdquo;</i> (Habit 6, page 33).",
    ], y) - 4
    y = b.pause_and_write("One promise I am carrying into 2027 is \u2026 (write it, then pray it aloud)", y, lines=1)

    # ---------- p40 BACK COVER ----------
    b.raw_page()
    b.c.setFillColor(BROWN); b.c.rect(0, 0, W, H, stroke=0, fill=1)
    b.c.saveState(); b.c.setFillColor(PINK_LT); b.c.setFillAlpha(0.20)
    b.c.circle(W-6, H-6, 92, stroke=0, fill=1); b.c.circle(6, 70, 78, stroke=0, fill=1)
    b.c.restoreState()
    y = H - 70
    y = b.para("CHRISCO YOUTH AFLAME", S("bc1", fontName="Poppins-Bold", fontSize=11, leading=14, textColor=PINK_LT, alignment=TA_CENTER), 40, y, W-80) - 6
    y = b.para("Christian Habits<br/>to Start in 2027", S("bc2", fontName="Playfair-Bold", fontSize=36, leading=42, textColor=white, alignment=TA_CENTER), 40, y, W-80) - 12
    y = b.para("Audit your heart. Prepare for the new year.<br/>Grow closer to God — one habit at a time.", S("bc3", fontName="Poppins", fontSize=11.5, leading=17, textColor=BLUSH, alignment=TA_CENTER), 40, y, W-80) - 26
    # social icons row
    labels = ["Facebook", "YouTube", "TikTok", "Instagram"]
    icon_w = 104; start_x = W/2 - (icon_w*4 - 12)/2
    iy_top = y
    for i, lab in enumerate(labels):
        cx = start_x + i*icon_w + icon_w/2 - 6
        cy = iy_top - 30
        b.c.saveState()
        b.c.setFillColor(BLUSH); b.c.circle(cx, cy, 27, stroke=0, fill=1)
        b.c.setFillColor(BROWN)
        if lab == "Facebook":
            b.c.setFont("Poppins-Bold", 22); b.c.drawCentredString(cx, cy-8, "f")
        elif lab == "YouTube":
            p = b.c.beginPath(); p.roundRect(cx-15, cy-10, 30, 21, 6); b.c.setFillColor(PINK); b.c.drawPath(p, stroke=0, fill=1)
            b.c.setFillColor(white); p2 = b.c.beginPath(); p2.moveTo(cx-4, cy-5); p2.lineTo(cx-4, cy+6); p2.lineTo(cx+7, cy+0.5); p2.close(); b.c.drawPath(p2, stroke=0, fill=1)
        elif lab == "TikTok":
            b.c.setFillColor(BROWN); b.c.ellipse(cx-11, cy-14, cx+2, cy-1, stroke=0, fill=1)
            b.c.setStrokeColor(BROWN); b.c.setLineWidth(3.2); b.c.line(cx+9, cy-8, cx+9, cy+14)
            p = b.c.beginPath(); p.moveTo(cx+9, cy+14); p.curveTo(cx+16, cy+12, cx+18, cy+8, cx+18, cy+4); p.curveTo(cx+14, cy+7, cx+11, cy+7, cx+9, cy+5)
            b.c.drawPath(p, stroke=1, fill=0)
        else:  # Instagram
            b.c.setStrokeColor(BROWN); b.c.setLineWidth(2.6)
            p = b.c.beginPath(); p.roundRect(cx-14, cy-14, 28, 28, 8); b.c.drawPath(p, stroke=1, fill=0)
            b.c.circle(cx, cy, 7.5, stroke=1, fill=0)
            b.c.setFillColor(BROWN); b.c.circle(cx+10, cy+10, 2.2, stroke=0, fill=1)
        b.c.restoreState()
        b.c.saveState(); b.c.setFillColor(white); b.c.setFont("Poppins-Bold", 8.5)
        b.c.drawCentredString(cx, cy-44, lab)
        b.c.setFillColor(PINK_LT); b.c.setFont("Poppins", 7.6)
        b.c.drawCentredString(cx, cy-56, "@CHRISCOYouthAflame")
        b.c.restoreState()
    y = iy_top - 120
    # QR placeholders
    b.c.saveState(); b.c.setFillColor(white); b.c.setFont("Poppins-Bold", 9)
    b.c.drawCentredString(W/2, y, "SCAN TO CONNECT WITH US")
    b.c.restoreState(); y -= 14
    qr_labels = ["Facebook Page", "YouTube Channel", "TikTok"]
    qw = 104
    sx = W/2 - (qw*3 + 28)/2
    import random as _r
    _r.seed(2027)
    for i, ql in enumerate(qr_labels):
        x0 = sx + i*(qw+14); yb = y - qw
        b.c.saveState()
        b.c.setFillColor(white); p = b.c.beginPath(); p.roundRect(x0, yb-6, qw, qw+6, 10); b.c.drawPath(p, stroke=0, fill=1)
        b.c.setFillColor(BROWN)
        cell = qw/12
        for r in range(12):
            for cc in range(12):
                if _r.random() > 0.52:
                    b.c.rect(x0+4+cc*cell, yb+2+(11-r)*cell, cell-1.6, cell-1.6, stroke=0, fill=1)
        # finder squares
        for fx, fy in [(x0+8, yb+qw-26), (x0+qw-26, yb+qw-26), (x0+8, yb+8)]:
            b.c.setFillColor(BROWN); b.c.rect(fx, fy, 18, 18, stroke=0, fill=1)
            b.c.setFillColor(white); b.c.rect(fx+4, fy+4, 10, 10, stroke=0, fill=1)
            b.c.setFillColor(BROWN); b.c.rect(fx+7, fy+7, 4, 4, stroke=0, fill=1)
        b.c.setFillColor(PINK_LT); b.c.setFont("Poppins-Bold", 7.5)
        b.c.drawCentredString(x0+qw/2, yb-17, "QR CODE")
        b.c.restoreState()
    y = y - qw - 34
    y = b.para("&ldquo;Commit your way to the Lord; trust in Him and He will do this.&rdquo; \u2014 Psalm 37:5 (NIV)", S("bc4", fontName="Playfair-Italic", fontSize=11, leading=15, textColor=BLUSH, alignment=TA_CENTER), 60, y, W-120) - 18
    b.img_cover(os.path.join(IMG, "collage_worship.jpg"), W/2-185, y-138, 370, 138, radius=16)
    y = y - 138 - 14
    y = b.para("New to CHRISCO Youth Aflame? You are welcome here \u2014 bring a friend, open a Bible,<br/>and let&rsquo;s grow together in 2027. <b>God bless you!</b>", S("bc5", fontName="Poppins", fontSize=10.5, leading=15, textColor=BLUSH, alignment=TA_CENTER), 50, y, W-100)
    b.c.saveState(); b.c.setFillColor(PINK_LT); b.c.setFont("Poppins", 7.2)
    b.c.drawCentredString(W/2, 30, "CHRISCO Youth Aflame   |   Christian Habits to Start in 2027   |   40")
    b.c.restoreState()

    b.save()
    print("Wrote", path, "pages:", b.page)

if __name__ == "__main__":
    build()
    # sample extract for approval: cover(1) + Part1 opener(6) + teaching(7) + Habit1 opener(17) + steps(18) + worksheet(19)
    try:
        from pypdf import PdfReader, PdfWriter
        r = PdfReader(OUT); wtr = PdfWriter()
        wtr.add_metadata({"/Title": "Christian Habits to Start in 2027 \u2014 SAMPLE (Cover, Audit, Habit 1) \u2014 CHRISCO Youth Aflame", "/Author": "CHRISCO Youth Aflame"})
        for pno in [1, 6, 7, 17, 18, 19]:
            wtr.add_page(r.pages[pno-1])
        sample = os.path.join(BASE, "SAMPLE-Cover-Audit-Habit1.pdf")
        with open(sample, "wb") as f:
            wtr.write(f)
        print("Sample:", sample)
    except Exception as e:
        print("sample extract skipped:", e)
