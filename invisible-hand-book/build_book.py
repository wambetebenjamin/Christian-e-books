#!/usr/bin/env python3
"""Typeset THE INVISIBLE HAND (Cynthia Mamas Robert) — 6x9, EB Garamond,
handwritten Part pages + chapter openers with drop caps. Content verbatim
from the docx; only allowed removals: separator glyphs, repeated chapter
blocks (kept at first occurrence only). Two-pass build for verso Part pages.
Post-step: strip ReportLab's unused shared Helvetica resource with pikepdf
(del Fonts['/Helvetica'] entry) so every listed font is embedded."""
import os, re
from docx import Document
from reportlab.lib.pagesizes import inch
from reportlab.lib.colors import HexColor, black, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, PageBreak, NextPageTemplate, KeepTogether, CondPageBreak, Flowable)
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)
PW, PH = 6 * inch, 9 * inch            # 432 x 648
M_TOP, M_BOT = 0.75 * inch, 0.75 * inch
M_IN, M_OUT = 0.85 * inch, 0.65 * inch
TEXTW, TEXTH = PW - M_IN - M_OUT, PH - M_TOP - M_BOT   # 324 x 540
OUT = os.path.join(ROOT, "THE-INVISIBLE-HAND-print.pdf")

# ---------------------------------------------------------------- fonts
def reg(name, path):
    pdfmetrics.registerFont(TTFont(name, path)); print("font", name)
LF = os.path.join(ROOT, "fonts")
reg("EBG", os.path.join(LF, "EBGaramond-Regular.ttf"))
reg("EBG-Italic", os.path.join(LF, "EBGaramond-Italic.ttf"))
reg("EBG-Medium", os.path.join(LF, "EBGaramond-Medium.ttf"))
reg("EBG-Bold", os.path.join(LF, "EBGaramond-Bold.ttf"))
reg("EBG-BoldItalic", os.path.join(LF, "EBGaramond-BoldItalic.ttf"))
pdfmetrics.registerFontFamily('EBG', normal='EBG', bold='EBG-Bold',
                               italic='EBG-Italic', boldItalic='EBG-BoldItalic')
EF = os.path.join(REPO, "ebook-2027", "fonts")
def pick(*needles):
    for f in os.listdir(EF):
        if all(n.lower() in f.lower() for n in needles):
            return os.path.join(EF, f)
    raise FileNotFoundError(needles)
reg("Caveat", pick("Caveat", "Regular"))
reg("Caveat-Bold", pick("Caveat", "Bold"))

# ---------------------------------------------------------------- manuscript
d = Document(os.path.join(REPO, "THE INVISIBLE HAND.docx"))
Ps = d.paragraphs
T = [p.text.strip() for p in Ps]
N = len(T)
def bold_all(p):
    runs = [r for r in p.runs if r.text.strip()]
    return bool(runs) and all(r.bold for r in runs)
BOLD = [bold_all(p) for p in Ps]
def runs_xml(p):
    out = []
    for r in p.runs:
        t = escape(r.text.replace("⸻", ""))
        if not t: continue
        if r.bold and r.italic: t = f"<b><i>{t}</i></b>"
        elif r.bold: t = f"<b>{t}</b>"
        elif r.italic: t = f"<i>{t}</i>"
        out.append(t)
    return "".join(out)
def next_ne(i):
    while i < N and not T[i]: i += 1
    return i if i < N else None
def is_chhead(t): return re.match(r"^CHAPTER ([A-Z]+)$", t) is not None
def is_scriptref(t): return t.startswith("—") and "NKJV" in t
PART_RE = re.compile(r"^Part (One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten)(?:\s+—\s+(.+))?$")
def is_partline(t): return PART_RE.match(t) is not None
WORDNUM = {"One":1,"Two":2,"Three":3,"Four":4,"Five":5,"Six":6,"Seven":7,"Eight":8,"Nine":9,"Ten":10}
LABELS = {"chapter theme","key scripture","opening reflection","life question",
          "scripture","chapter theme","key text"}
APPARATUS = {"chapter theme","key scripture","life question"}
SALUTATIONS = {"heavenly father,"}
SEP = "⸻"

removed_words = 0
removed_sep = 0
removed_blocks = 0

def is_scripture_start(j):
    k = next_ne(j + 1)
    return k is not None and is_scriptref(T[k])

def consume_chapter_block(i):
    """i at CHHEAD. Returns (title_idx, subtitle_idx|None, next_idx)."""
    global removed_words
    j = next_ne(i + 1)
    if j is None or is_partline(T[j]):
        return None, None, (j if j is not None else N)
    title = j
    j2 = next_ne(j + 1); sub = None
    if j2 is not None and len(T[j2]) <= 110 and not is_partline(T[j2]) and not is_chhead(T[j2]):
        nxt = next_ne(j2 + 1)
        if BOLD[j2] or (nxt is not None and (is_partline(T[nxt]) or is_scriptref(T[nxt]) or BOLD[nxt])):
            sub = j2; j2 = next_ne(j2 + 1)
    return title, sub, (j2 if j2 is not None else N)

def is_numhead(i):
    t = T[i]
    return bool(t) and len(t) <= 95 and re.match(r"^\d+\.\s+\S", t) is not None

def is_short_quote(i):
    t = T[i]
    if not t: return False
    if len(t.split()) > 14: return False
    if t[:1] in "“\"" and t[-1:] in "”\"":
        k = next_ne(i + 1)
        if k is not None and is_scriptref(T[k]): return False
        return True
    return False

# ---------------------------------------------------------------- parsing -> events
# event kinds: TITLE, OPEN(sections), CHAPTER_OPEN, PART, SUBHEAD, SCRIPTURE, BODY, BODY0, SHORTQUOTE, DROP
events = []
chapter_seen = {}
pending_chapter = None   # (numword, title_idx, sub_idx)
pending_prepart = None   # digit heading (e.g. CHAPTER 3) right before a Part line

def consume_zone(j):
    """Consume opener-zone paras from j. Returns (zone_events, drop_idx)."""
    global removed_words, removed_sep
    zev = []
    first = True
    while j is not None and j < N:
        t = T[j]
        if not t: j += 1; continue
        if t == SEP:
            removed_sep += 1; removed_words += 1; j += 1; continue
        if is_chhead(t) or is_partline(t): break
        if is_scripture_start(j):
            k = next_ne(j + 1)
            zev.append(("SCRIPTURE", j, k)); j = k + 1; first = False; continue
        if is_scriptref(t):
            zev.append(("SCRIPTURE", None, j)); j += 1; first = False; continue
        if BOLD[j]:
            low = t.lower()
            if first and low not in LABELS and low not in SALUTATIONS and len(t) <= 90:
                zev.append(("PART_SUBTITLE", j))
            else:
                zev.append(("SUBHEAD", j))
            j += 1; first = False
            if low in APPARATUS:
                jj = next_ne(j)
                if (jj is not None and not BOLD[jj] and not is_scripture_start(jj)
                        and not is_scriptref(T[jj]) and T[jj] != SEP
                        and not is_partline(T[jj]) and not is_chhead(T[jj])):
                    zev.append(("BODY0", jj)); j = jj + 1
            continue
        if first and len(t) <= 90 and t[:1] not in "“\"":
            nxt = next_ne(j + 1)
            if nxt is not None and (is_partline(T[nxt]) or BOLD[nxt]
                                     or is_scripture_start(nxt) or len(T[nxt]) > 110):
                zev.append(("PART_SUBTITLE", j)); j += 1; first = False; continue
        break
    return zev, j

def add_drop_and_continue(zone_holder, drop_idx):
    zone_holder.append(("DROP", drop_idx))
    return drop_idx + 1

i = 2  # para 0 empty, para 1 = title text (rendered on TITLEPAGE)
events.append(("TITLEPAGE",))
preface_done = False
while i < N:
    t = T[i]
    if not t: i += 1; continue
    if t == SEP:
        removed_sep += 1; removed_words += 1; i += 1; continue
    # ----- book sections: Preface (first) -----
    if t == "Preface" and not preface_done:
        preface_done = True
        ti = next_ne(i + 1)                    # title para
        bi = next_ne(ti + 1)                   # first body para (drop cap)
        qidx = None
        for k in range(bi, min(bi + 16, N)):   # find the lifted quote
            if T[k] == "“Has God forgotten me?”": qidx = k; break
        events.append(("SECTION_OPEN", {"head":"Preface","title":ti,"quote":qidx,"zone":[]}))
        events.append(("DROP", bi))
        i = bi + 1
        if qidx is not None:
            skip = qidx
        else:
            skip = -1
        # body until Introduction / first chapter, skipping lifted quote
        while i < N:
            tt = T[i]
            if not tt: i += 1; continue
            if tt == "Introduction" and not BOLD[i]: break
            if is_chhead(tt): break
            if i == skip: i += 1; continue
            if tt == SEP: removed_sep += 1; removed_words += 1; i += 1; continue
            if is_scripture_start(i):
                k = next_ne(i + 1); events.append(("SCRIPTURE", i, k)); i = k + 1; continue
            if BOLD[i]: events.append(("SUBHEAD", i)); i += 1; continue
            if is_short_quote(i): events.append(("SHORTQUOTE", i)); i += 1; continue
            if is_numhead(i): events.append(("NUMHEAD", i)); i += 1; continue
            events.append(("BODY", i)); i += 1
        continue
    # ----- Introduction (plain, first time) -----
    if t == "Introduction" and not BOLD[i]:
        ti = next_ne(i + 1)
        zev, dj = consume_zone(ti + 1)
        events.append(("SECTION_OPEN", {"head":"Introduction","title":ti,"quote":None,"zone":zev}))
        events.append(("DROP", dj)); i = dj + 1; continue
    # ----- final book sections (caps heads) -----
    if t in ("CONCLUSION","FINAL REFLECTION","FINAL PRAYER","THE FINAL WORD") and i > 15000:
        head = {"CONCLUSION":"Conclusion","FINAL REFLECTION":"Final Reflection",
                "FINAL PRAYER":"Final Prayer","THE FINAL WORD":"The Final Word"}[t]
        ti = next_ne(i + 1); title = None
        if ti is not None and BOLD[ti] and len(T[ti]) <= 70 and T[ti].lower() not in SALUTATIONS:
            title = ti; zi = ti + 1
        else:
            zi = i + 1
        zev, dj = consume_zone(zi)
        events.append(("SECTION_OPEN", {"head":head,"title":title,"quote":None,"zone":zev}))
        events.append(("DROP", dj)); i = dj + 1; continue
    # ----- chapter heads -----
    if is_chhead(t):
        numword = re.match(r"^CHAPTER ([A-Z]+)$", t).group(1).title()
        title_i, sub_i, nxt = consume_chapter_block(i)
        if numword in chapter_seen:
            removed_blocks += 1
            removed_words += len(t.split())
            if title_i is not None: removed_words += len(T[title_i].split())
            if sub_i is not None: removed_words += len(T[sub_i].split())
            i = nxt; continue
        # Chapter Six special case: block reads CONCLUSION / When God Turns...
        if title_i is not None and T[title_i].strip().upper() == "CONCLUSION" and sub_i is not None:
            title_i, sub_i = sub_i, title_i
        chapter_seen[numword] = (title_i, sub_i)
        n2 = next_ne(nxt)
        if n2 is not None and is_partline(T[n2]):
            pending_chapter = (numword, title_i, sub_i)
            i = nxt; continue
        zev, dj = consume_zone(nxt)
        events.append(("CHAPTER_OPEN", {"numword":numword,"title":title_i,"sub":sub_i,"zone":zev}))  # title may be None (rare)
        events.append(("DROP", dj)); i = dj + 1; continue
    # ----- digit divider heading right before a Part line (e.g. CHAPTER 3) -----
    if re.match(r"^CHAPTER \d+$", t):
        nj = next_ne(i + 1)
        if nj is not None and is_partline(T[nj]):
            pending_prepart = i; i += 1; continue
    # ----- part lines -----
    if is_partline(t):
        m = PART_RE.match(t)
        num = WORDNUM[m.group(1)]
        if m.group(2):
            ptitle = m.group(2).strip(); after = i + 1
        else:
            ptitle_i = next_ne(i + 1); ptitle = T[ptitle_i]; after = ptitle_i + 1
        zev, dj = consume_zone(after)
        ev = {"num":num,"title":ptitle,"zone":zev,"chapter":pending_chapter,"idx":i,"pre":pending_prepart}
        pending_prepart = None
        pending_chapter = None
        events.append(("PART", ev))
        events.append(("DROP", dj)); i = dj + 1; continue
    # ----- scripture pair -----
    if is_scripture_start(i):
        k = next_ne(i + 1); events.append(("SCRIPTURE", i, k)); i = k + 1; continue
    if is_scriptref(t):
        events.append(("SCRIPTURE", None, i)); i += 1; continue
    # ----- bold subheadings -----
    if BOLD[i]:
        events.append(("SUBHEAD", i)); i += 1; continue
    # ----- short quoted lines -----
    if is_short_quote(i):
        events.append(("SHORTQUOTE", i)); i += 1; continue
    if is_numhead(i):
        events.append(("NUMHEAD", i)); i += 1; continue
    events.append(("BODY", i)); i += 1

print("events:", len(events), "removed_sep:", removed_sep, "removed_blocks:", removed_blocks, "removed_words:", removed_words)
print("chapters:", {k: (T[v[0]][:40], T[v[1]][:40] if v[1] else None) for k, v in chapter_seen.items()})
print("parts:", sum(1 for e in events if e[0]=="PART"))

# ---------------------------------------------------------------- styles
S = {
 "body": ParagraphStyle("body", fontName="EBG", fontSize=11, leading=16.5, alignment=TA_LEFT, firstLineIndent=18, allowWidows=0, allowOrphans=0),
 "body0": ParagraphStyle("body0", fontName="EBG", fontSize=11, leading=16.5, alignment=TA_LEFT, firstLineIndent=0, allowWidows=0, allowOrphans=0),
 "subhead": ParagraphStyle("subhead", fontName="EBG-Bold", fontSize=13, leading=16, alignment=TA_LEFT, spaceBefore=14, spaceAfter=6, keepWithNext=1),
 "shortquote": ParagraphStyle("shortquote", fontName="EBG-Italic", fontSize=11.5, leading=16, alignment=TA_CENTER, spaceBefore=8, spaceAfter=8, allowWidows=0, allowOrphans=0),
 "scripture": ParagraphStyle("scripture", fontName="EBG-Italic", fontSize=11.5, leading=16.5, alignment=TA_CENTER, spaceBefore=10, spaceAfter=2, allowWidows=0, allowOrphans=0),
 "scriptref": ParagraphStyle("scriptref", fontName="EBG", fontSize=10.5, leading=14, alignment=TA_CENTER, spaceBefore=0, spaceAfter=14, allowWidows=0, allowOrphans=0),
 "openerHead": ParagraphStyle("openerHead", fontName="EBG", fontSize=13, leading=16, alignment=TA_CENTER, spaceAfter=10, keepWithNext=1),
 "openerTitle": ParagraphStyle("openerTitle", fontName="EBG-Medium", fontSize=30, leading=34, alignment=TA_CENTER, spaceAfter=12, keepWithNext=1),
 "openerSub": ParagraphStyle("openerSub", fontName="EBG-Italic", fontSize=13, leading=17, alignment=TA_CENTER, spaceAfter=16, keepWithNext=1),
 "partLabel": ParagraphStyle("partLabel", fontName="Caveat", fontSize=20, leading=24, alignment=TA_CENTER),
 "partTitle": ParagraphStyle("partTitle", fontName="Caveat-Bold", fontSize=40, leading=44, alignment=TA_CENTER),
 "tTHE": ParagraphStyle("tTHE", fontName="EBG", fontSize=20, leading=24, alignment=TA_CENTER, spaceAfter=10),
 "tMain": ParagraphStyle("tMain", fontName="EBG-Medium", fontSize=44, leading=50, alignment=TA_CENTER),
 "tAuthor": ParagraphStyle("tAuthor", fontName="EBG", fontSize=14, leading=18, alignment=TA_CENTER),
}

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

class DropCapPara(Flowable):
    def __init__(self, text, cap_size=60, cap_lines=3):
        super().__init__()
        self.text = text.replace("⸻", ""); self.cap_size = cap_size; self.cap_lines = cap_lines
    def wrap(self, aW, aH):
        cap = self.text[0]; body = self.text[1:]
        self.cap = cap
        capw = pdfmetrics.stringWidth(cap, "EBG", self.cap_size)
        self.indent = capw + 10
        self.lines = wrap_manual(body, "EBG", 11, aW - self.indent, aW, self.cap_lines)
        self.height = max(len(self.lines), self.cap_lines) * 16.5
        return (aW, self.height)
    def draw(self):
        c = self.canv
        c.saveState(); c.setFillColor(black); c.setFont("EBG", self.cap_size)
        c.drawString(0, self.height - self.cap_size * 0.70, self.cap)
        c.setFont("EBG", 11)
        for i, ln in enumerate(self.lines):
            yb = self.height - (i + 1) * 16.5 + (16.5 - 11) / 2 + 11 * 0.22
            c.drawString(self.indent if i < self.cap_lines else 0, yb, ln)
        c.restoreState()

class Rec(Flowable):
    def __init__(self, label):
        super().__init__(); self.label = label
    def wrap(self, aW, aH): return (0, 0)
    def draw(self):
        RECORD.append((self.label, self.canv.getPageNumber()))

RECORD = []
OPENER_PAGES = set()  # filled from pass 1; running header skipped on these pages

def para_flow(idx, style):
    p = Paragraph(runs_xml(Ps[idx]), style)
    # Premium pagination: a short paragraph stays whole on one page, so a
    # sentence never spills a lone line (often just a comma tail) onto the
    # next page. Longer paragraphs split only under widow/orphan control.
    try:
        h = p.wrap(TEXTW, 10000)[1]
    except Exception:
        return p
    if h < TEXTH * 0.98:
        return KeepTogether([p])
    return p
def raw_para(idx, style):
    return Paragraph(runs_xml(Ps[idx]), style)
def plain_para(text, style):
    return Paragraph(escape(text), style)

def zone_flowables(zev):
    out = []; zi = 0
    while zi < len(zev):
        ev = zev[zi]; k = ev[0]
        if k == "SCRIPTURE":
            pair = []
            if ev[1] is not None: pair.append(raw_para(ev[1], S["scripture"]))
            if ev[2] is not None: pair.append(plain_para(T[ev[2]], S["scriptref"]))
            if len(pair) == 2: out.append(KeepTogether(pair))
            elif pair: out += pair
        elif k == "SUBHEAD":
            if T[ev[1]] == "Amen.":
                out.append(plain_para(T[ev[1]], S["subhead"]))
            else:
                heads = [plain_para(T[ev[1]], S["subhead"])]
                j = zi + 1
                while j < len(zev) and zev[j][0] == "SUBHEAD":
                    heads.append(plain_para(T[zev[j][1]], S["subhead"])); j += 1
                nxt = zev[j] if j < len(zev) else None
                if nxt is not None and nxt[0] == "BODY0":
                    bp = raw_para(nxt[1], S["body0"]); bh = measure(bp)
                    out.append(cond_heads(heads, bh)); out += heads
                    out.append(KeepTogether([bp])); zi = j
                elif nxt is not None and nxt[0] == "SCRIPTURE":
                    q = raw_para(nxt[1], S["scripture"]) if nxt[1] is not None else None
                    r = plain_para(T[nxt[2]], S["scriptref"]) if nxt[2] is not None else None
                    need = (measure(q) if q is not None else 0) + (measure(r) if r is not None else 0)
                    out.append(cond_heads(heads, need)); out += heads
                    pair = [x for x in (q, r) if x is not None]
                    out.append(KeepTogether(pair) if len(pair) == 2 else pair[0]); zi = j
                else:
                    out.append(cond_heads(heads, 33)); out += heads; zi = j - 1
        elif k == "BODY0":
            out.append(para_flow(ev[1], S["body0"]))
        elif k == "PART_SUBTITLE":
            out.append(plain_para(T[ev[1]], S["openerSub"]))
        zi += 1
    return out

def centred_block(flowables_with_heights, frame_h=TEXTH):
    total = sum(h for _, h in flowables_with_heights)
    sp = max(0, (frame_h - total) / 2)
    return [Spacer(1, sp)] + [f for f, _ in flowables_with_heights]

def measure(p, width=TEXTW):
    w, h = p.wrap(width, 10000); return h

def cond_heads(heads, need_after):
    """Page-break guard so a heading is never stranded at a page foot:
    if fewer than heads + following lines fit, start a fresh page first."""
    return CondPageBreak(sum(measure(h) for h in heads) + need_after + 28)

def build_story(blanks=frozenset()):
    story = []
    prev_kind = None
    def opener_header(head=None, title=None, sub=None):
        fl = []
        if head: fl.append(plain_para(head, S["openerHead"]))
        if title is not None: fl.append(plain_para(title, S["openerTitle"]))
        if sub: fl.append(plain_para(sub, S["openerSub"]))
        return fl
    consumed = set()
    for ei, ev in enumerate(events):
        if ei in consumed: continue
        k = ev[0]
        if k == "TITLEPAGE":
            a = plain_para("THE", S["tTHE"]); b = plain_para("INVISIBLE", S["tMain"])
            cc = plain_para("HAND", S["tMain"]); au = plain_para("Cynthia Mamas Robert", S["tAuthor"])
            hs = [measure(a), measure(b), measure(cc), measure(au) + 30]
            block = [a, b, cc, Spacer(1, 30), au]
            total = sum(hs) + 10
            story.append(Spacer(1, max(0, (TEXTH - total) / 2)))
            story += block
            story.append(NextPageTemplate("C")); story.append(PageBreak())
            prev_kind = "TITLE"; continue
        if k == "SECTION_OPEN":
            d = ev[1]
            story.append(PageBreak()); story.append(Rec("opener"))
            story += opener_header(d["head"], T[d["title"]] if d["title"] is not None else None,
                                    T[d["quote"]] if d["quote"] else None)
            story += zone_flowables(d["zone"])
            prev_kind = "OPENER"; continue
        if k == "CHAPTER_OPEN":
            d = ev[1]
            story.append(PageBreak()); story.append(Rec("opener"))
            if d["title"] is not None:
                story += opener_header(f"Chapter {d['numword']}", T[d["title"]],
                                        T[d["sub"]] if d["sub"] is not None else None)
            elif d["sub"] is not None:
                story += opener_header(f"Chapter {d['numword']}", None, T[d["sub"]])
            story += zone_flowables(d["zone"])
            prev_kind = "OPENER"; continue
        if k == "PART":
            d = ev[1]; label = f"part@{d['idx']}"
            if label in blanks:
                story.append(NextPageTemplate("C")); story.append(PageBreak())
            story.append(NextPageTemplate("C")); story.append(PageBreak())
            lab = plain_para(f"Part {d['num']}", S["partLabel"])
            tit = plain_para(d["title"], S["partTitle"])
            hh = measure(lab) + 8 + measure(tit)
            inner = [Rec(label), Spacer(1, max(0, (TEXTH - hh) / 2) + 18), lab, Spacer(1, 8), tit]
            story.append(KeepTogether(inner))
            story.append(PageBreak()); story.append(Rec("opener"))
            # opener page: chapter header if first part of chapter
            if d["chapter"]:
                numword, ti_, si_ = d["chapter"]
                if ti_ is not None:
                    story += opener_header(f"Chapter {numword}", T[ti_], T[si_] if si_ is not None else None)
            if d.get("pre") is not None:
                story.append(plain_para(T[d["pre"]], S["subhead"]))
            story += zone_flowables(d["zone"])
            prev_kind = "OPENER"; continue
        if k == "DROP":
            story.append(DropCapPara(T[ev[1]]))
            prev_kind = "DROP"; continue
        if k == "SUBHEAD":
            if T[ev[1]] == "Amen.":
                story.append(plain_para(T[ev[1]], S["subhead"])); prev_kind = "SUBHEAD"; continue
            heads = [plain_para(T[ev[1]], S["subhead"])]
            j = ei + 1
            while j < len(events) and events[j][0] == "SUBHEAD":
                heads.append(plain_para(T[events[j][1]], S["subhead"])); j += 1
            nxt = events[j] if j < len(events) else None
            grouped = False
            if nxt is not None and nxt[0] == "BODY":
                bp = raw_para(nxt[1], S["body0"]); bh = measure(bp)
                story.append(cond_heads(heads, bh)); story += heads
                story.append(KeepTogether([bp]))
                consumed.update(range(ei + 1, j + 1)); prev_kind = "BODY"; grouped = True
            elif nxt is not None and nxt[0] == "SHORTQUOTE":
                bp = raw_para(nxt[1], S["shortquote"])
                story.append(cond_heads(heads, measure(bp))); story += heads
                story.append(KeepTogether([bp]))
                consumed.update(range(ei + 1, j + 1)); prev_kind = "SHORTQUOTE"; grouped = True
            elif nxt is not None and nxt[0] == "SCRIPTURE":
                q = raw_para(nxt[1], S["scripture"]) if nxt[1] is not None else None
                r = plain_para(T[nxt[2]], S["scriptref"]) if nxt[2] is not None else None
                need = (measure(q) if q is not None else 0) + (measure(r) if r is not None else 0)
                story.append(cond_heads(heads, need)); story += heads
                pair = [x for x in (q, r) if x is not None]
                story.append(KeepTogether(pair) if len(pair) == 2 else pair[0])
                consumed.update(range(ei + 1, j + 1)); prev_kind = "SCRIPTURE"; grouped = True
            if not grouped:
                story.append(cond_heads(heads, 33)); story += heads; prev_kind = "SUBHEAD"
            continue
        if k == "SCRIPTURE":
            pair = []
            if ev[1] is not None: pair.append(raw_para(ev[1], S["scripture"]))
            if ev[2] is not None: pair.append(plain_para(T[ev[2]], S["scriptref"]))
            if len(pair) == 2: story.append(KeepTogether(pair))
            elif pair: story += pair
            prev_kind = "SCRIPTURE"; continue
        if k == "SHORTQUOTE":
            story.append(para_flow(ev[1], S["shortquote"])); prev_kind = "SHORTQUOTE"; continue
        if k == "NUMHEAD":
            st = S["body0"] if prev_kind in ("SUBHEAD", "SCRIPTURE", "SHORTQUOTE") else S["body"]
            raw = raw_para(ev[1], st); bh = measure(raw)
            nxt = events[ei + 1] if ei + 1 < len(events) else None
            if nxt is not None and nxt[0] == "BODY":
                bp = raw_para(nxt[1], S["body0"])
                story.append(CondPageBreak(bh + measure(bp) + 20))
                story.append(KeepTogether([raw])); story.append(KeepTogether([bp]))
                consumed.add(ei + 1); prev_kind = "BODY"; continue
            story.append(CondPageBreak(bh + 40)); story.append(KeepTogether([raw])); prev_kind = "BODY"; continue
        if k == "BODY":
            st = S["body0"] if prev_kind in ("SUBHEAD","SCRIPTURE","SHORTQUOTE") else S["body"]
            story.append(para_flow(ev[1], st)); prev_kind = "BODY"; continue
    return story

# ---------------------------------------------------------------- doc with parity templates
def decor(canv, doc):
    page = canv.getPageNumber()
    if page <= 1: return
    canv.saveState(); canv.setFont("EBG", 9); canv.setFillColor(black)
    canv.drawCentredString(PW / 2, 34, str(page - 1))  # footer folio
    if page not in OPENER_PAGES:  # running header (suppressed on chapter openers)
        y = PH - 36
        if doc.pageTemplate is not None and doc.pageTemplate.id == "L":
            canv.drawString(M_OUT, y, "THE INVISIBLE HAND")
        else:
            canv.drawRightString(PW - M_OUT, y, "CYNTHIA MAMAS ROBERT")
    canv.restoreState()

class ParityDoc(BaseDocTemplate):
    def _setPageTemplate(self):
        if hasattr(self, '_nextPageTemplateIndex'):
            self.pageTemplate = self.pageTemplates[self._nextPageTemplateIndex]
            del self._nextPageTemplateIndex
        else:
            if hasattr(self, '_nextPageTemplateCycle'):
                del self._nextPageTemplateCycle
            want = 'R' if (self.page + 1) % 2 == 1 else 'L'
            for t in self.pageTemplates:
                if t.id == want:
                    self.pageTemplate = t; break

def make_doc(path):
    doc = ParityDoc(path, pagesize=(PW, PH), leftMargin=0, rightMargin=0, topMargin=0, bottomMargin=0,
                    title="The Invisible Hand", author="Cynthia Mamas Robert")
    frR = Frame(M_IN, M_BOT, TEXTW, TEXTH, id="R", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    frL = Frame(M_OUT, M_BOT, TEXTW, TEXTH, id="L", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    frC = Frame((PW - TEXTW) / 2, M_BOT, TEXTW, TEXTH, id="C", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([
        PageTemplate(id="C", frames=[frC]),
        PageTemplate(id="R", frames=[frR], onPage=decor),
        PageTemplate(id="L", frames=[frL], onPage=decor),
    ])
    return doc

# pass 1
RECORD.clear()
make_doc("/tmp/pass1.pdf").build(build_story())
print("pass1 part pages:", RECORD)
OPENER_PAGES.update(pg for lab, pg in RECORD if lab == "opener")
print("opener pages (no running header):", len(OPENER_PAGES))
offset = 0; blanks = set()
for label, page in RECORD:
    if not label.startswith("part@"): continue
    adj = page + offset
    if adj % 2 == 1:
        blanks.add(label); offset += 1
print("blanks needed before:", blanks)
# pass 2
RECORD.clear()
make_doc(OUT).build(build_story(blanks))
print("wrote", OUT)
print("part pages final:", RECORD)
