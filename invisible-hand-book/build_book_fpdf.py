#!/usr/bin/env python3
"""THE INVISIBLE HAND — phone-compatible single-PDF builder (fpdf2).

Same typesetting as build_book.py (6x9, EB Garamond, handwritten Part
pages, drop-cap openers, running header + footer folio, continuous flowing paragraphs), but produced with fpdf2 (full standard font
embedding) because some phone viewers reject the ReportLab output.
The manuscript parser/events are reused from build_book.py."""
import os, re
from fpdf import FPDF

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)

# ---- reuse the parser from build_book.py (events, T, Ps) ----
_src = open(os.path.join(ROOT, "build_book.py")).read()
_cut = _src.index("# ---------------------------------------------------------------- styles")
_g = {"__file__": os.path.join(ROOT, "build_book.py")}
exec(_src[:_cut], _g)
events, T, Ps = _g["events"], _g["T"], _g["Ps"]
print("events:", len(events), "parts:", sum(1 for e in events if e[0] == "PART"))

def merge_runs(evts, kind):
    """Coalesce consecutive body paragraphs into one flowing run: short
    sentence-paragraphs then read continuously (wrapping within lines)
    instead of one sentence per line. Bullet paragraphs stay separate."""
    out = []; run = []
    def flush():
        nonlocal run
        if run:
            out.append(("FLOW" if kind == "BODY" else "FLOW0", run)); run = []
    for e in evts:
        if e[0] == kind and not T[e[1]].lstrip().startswith("*"):
            run.append(e[1])
        else:
            flush(); out.append(e)
    flush()
    return out

events = merge_runs(events, "BODY")
for _e in events:
    if len(_e) > 1 and isinstance(_e[1], dict) and isinstance(_e[1].get("zone"), list):
        _e[1]["zone"] = merge_runs(_e[1]["zone"], "BODY0")

def absorb_amen(evts, flowkind):
    """Fold a lone 'Amen.' heading into the flowing paragraph above it,
    so it never sits by itself at the top of a page."""
    out = []
    for e in evts:
        if e[0] == "SUBHEAD" and T[e[1]] == "Amen." and out and out[-1][0] == flowkind:
            out[-1][1].append(e[1])
        else:
            out.append(e)
    return out

events = absorb_amen(events, "FLOW")
for _e in events:
    if len(_e) > 1 and isinstance(_e[1], dict) and isinstance(_e[1].get("zone"), list):
        _e[1]["zone"] = absorb_amen(_e[1]["zone"], "FLOW0")

PW, PH = 432.0, 648.0
M_TOP, M_BOT = 54.0, 54.0
M_IN, M_OUT = 54.0, 54.0
TW, TH = PW - M_IN - M_OUT, PH - M_TOP - M_BOT  # 324 x 540
OUT = os.path.join(ROOT, "THE-INVISIBLE-HAND-print.pdf")

pdf = FPDF(unit="pt", format=(PW, PH))
pdf.set_auto_page_break(False)
pdf.set_margins(0, 0, 0)
pdf.set_title("The Invisible Hand")
pdf.set_author("Cynthia Mamas Robert")
LF = os.path.join(ROOT, "fonts")
pdf.add_font("EBG", "", os.path.join(LF, "EBGaramond-Regular.ttf"), uni=True)
pdf.add_font("EBG", "I", os.path.join(LF, "EBGaramond-Italic.ttf"), uni=True)
pdf.add_font("EBG", "B", os.path.join(LF, "EBGaramond-Bold.ttf"), uni=True)
pdf.add_font("EBG", "BI", os.path.join(LF, "EBGaramond-BoldItalic.ttf"), uni=True)
pdf.add_font("EBGM", "", os.path.join(LF, "EBGaramond-Medium.ttf"), uni=True)
EF = os.path.join(REPO, "ebook-2027", "fonts")
def pick(*needles):
    for f in os.listdir(EF):
        if all(n.lower() in f.lower() for n in needles):
            return os.path.join(EF, f)
    raise FileNotFoundError(needles)
pdf.add_font("Caveat", "", pick("Caveat", "Regular"), uni=True)
pdf.add_font("Caveat", "B", pick("Caveat", "Bold"), uni=True)

_wcache = {}
def w_of(word, family, style, size):
    key = (word, family, style, size)
    v = _wcache.get(key)
    if v is None:
        pdf.set_font(family, style, size)
        v = pdf.get_string_width(word)
        _wcache[key] = v
    return v

def new_page(kind):
    pdf.add_page()
    pno = pdf.page_no()
    pdf.x0 = M_IN if pno % 2 == 1 else M_OUT
    if kind in ("opener", "body") and pno > 1:
        pdf.set_font("EBG", "", 9)
        if kind == "body":
            _ht = "THE INVISIBLE HAND"
            pdf.text((PW - w_of(_ht, "EBG", "", 9)) / 2, 44, _ht)
        pdf.text(pdf.x0, PH - 34, "Cynthia Mamas Robert")
        fol = str(pno - 1)
        pdf.text(pdf.x0 + TW - w_of(fol, "EBG", "", 9), PH - 34, fol)
    pdf.set_xy(pdf.x0, M_TOP)
    pdf.cur_kind = kind

def ensure(h):
    if pdf.get_y() + h > M_TOP + TH:
        new_page("body")

def tokens_of(idx):
    out = []
    for r in Ps[idx].runs:
        txt = r.text.replace("⸻", "")
        if not txt.strip():
            continue
        st = "BI" if (r.bold and r.italic) else ("B" if r.bold else ("I" if r.italic else ""))
        for w in txt.split():
            out.append((w, st))
    if out and out[0][0] in ("*", "•", "-", "—", "–"):
        out = out[1:]
    return out

def tokens_plain(text, style=""):
    return [(w, style) for w in text.split()]

def wrap(toks, family, size, width_fn):
    lines = []; cur = []; cur_w = 0.0; li = 0
    for word, st in toks:
        ww = w_of(word, family, st, size)
        sw = w_of(" ", family, st, size) if cur else 0.0
        if cur and cur_w + sw + ww > width_fn(li):
            lines.append(cur); cur = [(word, st)]; cur_w = ww; li += 1
        else:
            cur.append((word, st)); cur_w += sw + ww
    if cur:
        lines.append(cur)
    return lines

def line_width(line, family, size):
    tw = sum(w_of(w, family, st, size) for w, st in line)
    if len(line) > 1:
        tw += (len(line) - 1) * w_of(" ", family, line[0][1], size)
    return tw

def draw_lines(lines, family, size, leading, align="L", indent=0, sb=0, sa=0, cap=None):
    """cap = (char, cap_width) for drop caps: first 3 lines narrowed."""
    y = pdf.get_y() + sb
    n = max(len(lines), 3 if cap else 0)
    if cap:
        pdf.set_font(family, "", 60)
        pdf.text(pdf.x0, y + 41, cap[0])
    for i, line in enumerate(lines):
        lw = line_width(line, family, size)
        if align == "C":
            x = pdf.x0 + (TW - lw) / 2
        else:
            x = pdf.x0 + (indent if i == 0 else 0) + ((cap[1] + 10) if (cap and i < 3) else 0)
        baseline = y + size * 0.78 + i * leading
        for word, st in line:
            pdf.set_font(family, st, size)
            pdf.text(x, baseline, word)
            x += w_of(word, family, st, size) + w_of(" ", family, st, size)
    pdf.set_xy(pdf.x0, y + n * leading + sa)

def para_height(toks, family, size, leading, indent=0, sb=0, sa=0, cap=False):
    capw = 0
    if cap and toks:
        capw = w_of(toks[0][0][0], family, "", 60)
    def wf(li):
        base = TW - indent if li == 0 else TW
        if cap and li < 3:
            base -= capw + 10
        return base
    lines = wrap(toks, family, size, wf)
    return sb + sa + max(len(lines), 3 if cap else 0) * leading, lines, capw

def render_para(idx, family="EBG", size=11, leading=16.5, align="L", indent=0,
                sb=0, sa=0, dropcap=False, force=None):
    toks = tokens_of(idx)
    if force is not None:
        toks = [(w, force) for w, _st in toks]
    cap = None
    if dropcap and toks:
        w0, st0 = toks[0]
        cap = (w0[0], w_of(w0[0], family, "", 60))
        toks = [(w0[1:], st0)] + toks[1:] if len(w0) > 1 else toks[1:]
    h, lines, _ = para_height(toks, family, size, leading, indent, sb, sa, cap=bool(dropcap))
    if h <= TH:
        ensure(h)
    draw_lines(lines, family, size, leading, align, indent, sb, sa, cap)

def render_text_para(text, family, style, size, leading, align="L", indent=0, sb=0, sa=0):
    toks = tokens_plain(text, style)
    lines = wrap(toks, family, size, lambda li: TW - (indent if li == 0 else 0))
    h = sb + sa + len(lines) * leading
    if h <= TH:
        ensure(h)
    draw_lines(lines, family, size, leading, align, indent, sb, sa)

def centred_text(text, family, style, size, leading, sb=0, sa=0):
    render_text_para(text, family, style, size, leading, "C", 0, sb, sa)

def body_render(idx, indent=0):
    # All content starts at the same left margin (no first-line indent).
    render_para(idx, "EBG", 11, 16.5, "L", 0, 0, 0)

def flow_tokens(idxs):
    toks = []
    for ix in idxs:
        toks += tokens_of(ix)
    return toks

def flow_height(idxs, dropcap=False):
    toks = flow_tokens(idxs); capw = 0
    if dropcap and toks:
        capw = w_of(toks[0][0][0], "EBG", "", 60)
    def wf(li):
        return TW - (capw + 10 if (dropcap and li < 3) else 0)
    return len(wrap(toks, "EBG", 11, wf)) * 16.5

def flow_render(idxs, dropcap=False):
    """Render merged paragraphs as ONE continuous flowing paragraph,
    justified (both margins straight, as in the reference spreads),
    breaking across pages at line level."""
    toks = flow_tokens(idxs); cap = None; capw = 0
    if dropcap and toks:
        w0, st0 = toks[0]
        capw = w_of(w0[0], "EBG", "", 60); cap = w0[0]
        toks = [(w0[1:], st0)] + toks[1:] if len(w0) > 1 else toks[1:]
    def wf(li):
        return TW - (capw + 10 if (cap and li < 3) else 0)
    lines = wrap(toks, "EBG", 11, wf)
    y = pdf.get_y()
    if cap:
        pdf.set_font("EBG", "", 60); pdf.text(pdf.x0, y + 41, cap)
    for li, line in enumerate(lines):
        if y + 16.5 > M_TOP + TH + 0.5:
            new_page("body"); y = pdf.get_y()
        xoff = (capw + 10) if (cap and li < 3) else 0
        lw = line_width(line, "EBG", 11)
        extra = 0
        if li < len(lines) - 1 and len(line) > 1:
            extra = (TW - xoff - lw) / (len(line) - 1)
        x = pdf.x0 + xoff
        baseline = y + 11 * 0.78
        for word, st in line:
            pdf.set_font("EBG", st, 11); pdf.text(x, baseline, word)
            x += w_of(word, "EBG", st, 11) + w_of(" ", "EBG", st, 11) + extra
        y += 16.5
    pdf.set_xy(pdf.x0, y)

def subhead_render(text):
    render_text_para(text, "EBG", "B", 13, 16, "L", 0, 14, 6)

def scripture_render(qidx, ridx):
    qh, _, _ = para_height(tokens_of(qidx), "EBG", 11.5, 16.5, 0, 10, 2) if qidx is not None else (0, [], 0)
    rh = 14 + 14 if ridx is not None else 0
    ensure(qh + rh)
    if qidx is not None:
        render_para(qidx, "EBG", 11.5, 16.5, "C", 0, 10, 2, force="I")
    if ridx is not None:
        render_text_para(re.sub(r"^\s*[—–-]\s*", "", T[ridx]), "EBG", "", 10.5, 14, "C", 0, 0, 14)

def bh_of(idx):
    return para_height(tokens_of(idx), "EBG", 11, 16.5)[0]

def walk_guard(evts, start):
    """Height needed after a heading so it is never stranded: following
    body/flow content, counting a flowing block as its first two lines
    (the block itself may break across pages)."""
    need = 0; j = start; cnt = 0
    while j < len(evts) and evts[j][0] in ("BODY", "NUMHEAD", "BODY0", "FLOW", "FLOW0") and cnt < 5:
        if evts[j][0] in ("FLOW", "FLOW0"):
            h = flow_height(evts[j][1]); need += min(h, 33); cnt += 1; j += 1
            if h > 33: break
            continue
        h = bh_of(evts[j][1]); need += h; cnt += 1; j += 1
        if h > 33: break
    return need, j - 1

def render_walked(evts, idxs):
    prev_was_head = True
    for ix in idxs:
        ek, eidx = evts[ix][0], evts[ix][1]
        if ek == "NUMHEAD":
            render_para(eidx, "EBG", 11, 16.5, "L", 0, 0, 0)
            prev_was_head = True
        elif ek in ("FLOW", "FLOW0"):
            flow_render(eidx); prev_was_head = False
        else:
            body_render(eidx, 0)
            prev_was_head = False

def split_intro(zev):
    intro = []; rest = []
    i = 0
    while i < len(zev):
        e = zev[i]
        if e[0] == "SUBHEAD" and T[e[1]] == "Opening Reflection":
            rest.extend(zev[i:]); break
        if e[0] == "SCRIPTURE":
            intro.append(e)
        elif e[0] == "SUBHEAD" and T[e[1]] == "Key Scripture" \
                and i + 1 < len(zev) and zev[i + 1][0] == "SCRIPTURE":
            intro.append(e); intro.append(zev[i + 1]); i += 1
        else:
            rest.append(e)
        i += 1
    return intro, rest

def intro_height(intro):
    h = 0
    for e in intro:
        if e[0] == "SCRIPTURE":
            if e[1] is not None:
                toks = [(w, "I") for w, _st in tokens_of(e[1])]
                h += 10 + len(wrap(toks, "EBG", 11.5, lambda li: TW)) * 16.5 + 2
            if e[2] is not None:
                h += 28
        elif e[0] == "SUBHEAD":
            h += 36
    return h

def header_height(head=None, title=None, sub=None):
    h = 0
    if head:
        h += len(wrap(tokens_plain(head, ""), "EBG", 13, lambda li: TW)) * 16 + 10
    if title:
        h += len(wrap(tokens_plain(title, ""), "EBGM", 30, lambda li: TW)) * 34 + 12
    if sub:
        h += len(wrap(tokens_plain(sub, "I"), "EBG", 13, lambda li: TW)) * 17 + 16
    return h

def centre_block(total_h):
    """Start an opener intro block in the middle of the page (vertically),
    compensating for trailing space-after so the visible text is centred."""
    y0 = M_TOP + max(0.0, (TH - total_h) / 2) + 8
    if total_h <= TH:
        y0 = min(y0, M_TOP + TH - total_h)
    pdf.set_xy(pdf.x0, y0)

def render_opener_intro(zev, force_break=False):
    """Intro page holds ONLY the headline block (already drawn by the
    caller, vertically centred) and its scripture — plain SCRIPTURE
    events plus a 'Key Scripture' heading with its quotation. Everything
    else in the zone (Chapter Theme, Life Question, Opening Reflection,
    body text) starts on the next page."""
    intro, rest = split_intro(zev)
    if intro:
        zone_render(intro)
    if rest or force_break:
        new_page("body")
        if rest:
            zone_render(rest)

def zone_render(zev):
    zi = 0
    while zi < len(zev):
        ev = zev[zi]; k = ev[0]
        if k == "SCRIPTURE":
            scripture_render(ev[1], ev[2]); zi += 1
        elif k == "SUBHEAD":
            if T[ev[1]] == "Amen.":
                subhead_render(T[ev[1]]); zi += 1; continue
            heads = [ev[1]]; j = zi + 1
            while j < len(zev) and zev[j][0] == "SUBHEAD":
                heads.append(zev[j][1]); j += 1
            nxt = zev[j] if j < len(zev) else None
            head_h = 36 * len(heads)
            if nxt is not None and nxt[0] in ("BODY0", "FLOW0"):
                need, last = walk_guard(zev, j)
                ensure(head_h + need + 10)
                for h in heads: subhead_render(T[h])
                render_walked(zev, list(range(j, last + 1)))
                zi = last + 1
            elif nxt is not None and nxt[0] == "SCRIPTURE":
                qh = para_height(tokens_of(nxt[1]), "EBG", 11.5, 16.5, 0, 10, 2)[0] if nxt[1] is not None else 0
                ensure(head_h + qh + (28 if nxt[2] is not None else 0) + 10)
                for h in heads: subhead_render(T[h])
                scripture_render(nxt[1], nxt[2]); zi = j + 1
            else:
                ensure(head_h + 40)
                for h in heads: subhead_render(T[h])
                zi = j
        elif k == "DROP":
            idxs = [ev[1]]; adv = 1
            if zi + 1 < len(zev) and zev[zi + 1][0] == "FLOW0":
                idxs += zev[zi + 1][1]; adv = 2
            elif zi + 1 < len(zev) and zev[zi + 1][0] == "BODY0":
                idxs.append(zev[zi + 1][1]); adv = 2
            if len(idxs) == 1:
                render_para(ev[1], "EBG", 11, 16.5, "L", 0, 0, 0, dropcap=True)
            else:
                flow_render(idxs, dropcap=True)
            zi += adv
        elif k == "FLOW0":
            flow_render(ev[1]); zi += 1
        elif k == "BODY0":
            body_render(ev[1], 0); zi += 1
        elif k == "PART_SUBTITLE":
            centred_text(T[ev[1]], "EBG", "I", 13, 17, 0, 16); zi += 1
        else:
            zi += 1

def opener_header(head=None, title=None, sub=None):
    if head:
        centred_text(head, "EBG", "", 13, 16, 0, 10)
    if title:
        centred_text(title, "EBGM", "", 30, 34, 0, 12)
    if sub:
        centred_text(sub, "EBG", "I", 13, 17, 0, 16)

# ---------------- main flow ----------------
prev_kind = None
consumed = set()
for ei, ev in enumerate(events):
    if ei in consumed:
        continue
    k = ev[0]
    if k == "TITLEPAGE":
        new_page("title")
        total = 24 + 10 + 50 + 50 + 30 + 18
        pdf.set_xy(pdf.x0, (PH - total) / 2)
        draw_lines(wrap(tokens_plain("THE"), "EBG", 20, lambda li: TW), "EBG", 20, 24, "C", 0, 0, 10)
        draw_lines(wrap(tokens_plain("INVISIBLE"), "EBGM", 44, lambda li: TW), "EBGM", 44, 50, "C")
        draw_lines(wrap(tokens_plain("HAND"), "EBGM", 44, lambda li: TW), "EBGM", 44, 50, "C")
        pdf.set_y(pdf.get_y() + 30)
        centred_text("Cynthia Mamas Robert", "EBG", "", 14, 18)
        prev_kind = "TITLE"; continue
    if k == "SECTION_OPEN":
        d = ev[1]
        new_page("opener")
        _intro, _rest = split_intro(d["zone"])
        centre_block(header_height(d["head"], T[d["title"]] if d["title"] is not None else None,
                                    T[d["quote"]] if d["quote"] else None) + intro_height(_intro))
        opener_header(d["head"], T[d["title"]] if d["title"] is not None else None,
                      T[d["quote"]] if d["quote"] else None)
        render_opener_intro(d["zone"], force_break=True)
        prev_kind = "OPENER"; continue
    if k == "CHAPTER_OPEN":
        d = ev[1]
        new_page("opener")
        _ch_h = 0
        if d["title"] is not None:
            _ch_h = header_height(f"Chapter {d['numword']}", T[d["title"]],
                                  T[d["sub"]] if d["sub"] is not None else None)
        elif d["sub"] is not None:
            _ch_h = header_height(f"Chapter {d['numword']}", None, T[d["sub"]])
        _intro, _rest = split_intro(d["zone"])
        centre_block(_ch_h + intro_height(_intro))
        if d["title"] is not None:
            opener_header(f"Chapter {d['numword']}", T[d["title"]],
                          T[d["sub"]] if d["sub"] is not None else None)
        elif d["sub"] is not None:
            opener_header(f"Chapter {d['numword']}", None, T[d["sub"]])
        render_opener_intro(d["zone"], force_break=True)
        prev_kind = "OPENER"; continue
    if k == "PART":
        d = ev[1]
        new_page("opener")
        lab_lines = wrap(tokens_plain(f"Part {d['num']}"), "Caveat", 20, lambda li: TW)
        tit_lines = wrap(tokens_plain(d["title"]), "Caveat", 40, lambda li: TW)
        _ch_h = 0
        if d["chapter"] and d["chapter"][1] is not None:
            _nw, _ti, _si = d["chapter"]
            _ch_h = header_height(f"Chapter {_nw}", T[_ti], T[_si] if _si is not None else None)
        _intro, _rest = split_intro(d["zone"])
        centre_block(len(lab_lines) * 24 + 8 + len(tit_lines) * 44 + 18 + _ch_h
                     + (36 if d.get("pre") is not None else 0) + intro_height(_intro))
        draw_lines(lab_lines, "Caveat", 20, 24, "C", 0, 0, 8)
        draw_lines(tit_lines, "Caveat", 40, 44, "C")
        pdf.set_y(pdf.get_y() + 18)
        if d["chapter"]:
            numword, ti_, si_ = d["chapter"]
            if ti_ is not None:
                opener_header(f"Chapter {numword}", T[ti_], T[si_] if si_ is not None else None)
        if d.get("pre") is not None:
            subhead_render(T[d["pre"]])
        render_opener_intro(d["zone"], force_break=True)
        prev_kind = "OPENER"; continue
    if k == "DROP":
        idxs = [ev[1]]
        if ei + 1 < len(events) and events[ei + 1][0] == "FLOW" and (ei + 1) not in consumed:
            idxs += events[ei + 1][1]; consumed.add(ei + 1)
        if len(idxs) == 1:
            render_para(ev[1], "EBG", 11, 16.5, "L", 0, 0, 0, dropcap=True)
        else:
            flow_render(idxs, dropcap=True)
        prev_kind = "BODY"; continue
    if k == "SUBHEAD":
        if T[ev[1]] == "Amen.":
            subhead_render(T[ev[1]]); prev_kind = "SUBHEAD"; continue
        heads = [ev[1]]; j = ei + 1
        while j < len(events) and events[j][0] == "SUBHEAD":
            heads.append(events[j][1]); j += 1
        nxt = events[j] if j < len(events) else None
        head_h = 36 * len(heads)
        if nxt is not None and nxt[0] in ("BODY", "NUMHEAD", "FLOW"):
            need, last = walk_guard(events, j)
            ensure(head_h + need + 10)
            for h in heads: subhead_render(T[h])
            render_walked(events, list(range(j, last + 1)))
            consumed.update(range(ei + 1, last + 1)); prev_kind = "BODY"
        elif nxt is not None and nxt[0] == "SHORTQUOTE":
            sh = para_height(tokens_of(nxt[1]), "EBG", 11.5, 16, 0, 8, 8)[0]
            ensure(head_h + sh + 10)
            for h in heads: subhead_render(T[h])
            render_para(nxt[1], "EBG", 11.5, 16, "C", 0, 8, 8, force="I")
            consumed.update(range(ei + 1, j + 1)); prev_kind = "SHORTQUOTE"
        elif nxt is not None and nxt[0] == "SCRIPTURE":
            qh = para_height(tokens_of(nxt[1]), "EBG", 11.5, 16.5, 0, 10, 2)[0] if nxt[1] is not None else 0
            ensure(head_h + qh + (28 if nxt[2] is not None else 0) + 10)
            for h in heads: subhead_render(T[h])
            scripture_render(nxt[1], nxt[2])
            consumed.update(range(ei + 1, j + 1)); prev_kind = "SCRIPTURE"
        else:
            ensure(head_h + 40)
            for h in heads: subhead_render(T[h])
            prev_kind = "SUBHEAD"
        continue
    if k == "NUMHEAD":
        st_indent = 0
        hh = bh_of(ev[1])
        nxt = events[ei + 1] if ei + 1 < len(events) else None
        if nxt is not None and nxt[0] in ("BODY", "NUMHEAD", "FLOW"):
            need, last = walk_guard(events, ei + 1)
            ensure(hh + need + 28)
            render_para(ev[1], "EBG", 11, 16.5, "L", st_indent, 0, 0)
            render_walked(events, list(range(ei + 1, last + 1)))
            consumed.update(range(ei + 1, last + 1)); prev_kind = "BODY"; continue
        ensure(hh + 40)
        render_para(ev[1], "EBG", 11, 16.5, "L", st_indent, 0, 0)
        prev_kind = "BODY"; continue
    if k == "SCRIPTURE":
        scripture_render(ev[1], ev[2]); prev_kind = "SCRIPTURE"; continue
    if k == "SHORTQUOTE":
        render_para(ev[1], "EBG", 11.5, 16, "C", 0, 8, 8, force="I"); prev_kind = "SHORTQUOTE"; continue
    if k == "FLOW":
        flow_render(ev[1]); prev_kind = "BODY"; continue
    if k == "BODY":
        body_render(ev[1], 0); prev_kind = "BODY"; continue

pdf.output(OUT)
print("wrote", OUT, "pages:", pdf.page_no())
