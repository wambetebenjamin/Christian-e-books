#!/usr/bin/env python3
"""Build the print-ready PDF for 'Under Authority, In Authority'.
Run:  ../.venv-pdf/bin/python build-pdf.py   (needs reportlab + pillow)
"""
import os
from reportlab.lib.pagesizes import A5
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, Image, PageBreak, KeepTogether, Table, TableStyle)
from reportlab.pdfgen import canvas as pdfcanvas
from PIL import Image as PILImage

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Under-Authority-In-Authority-CHRISCO-Youth-Aflame.pdf")
A = lambda n: os.path.join(HERE, "assets", n)

FD = "/usr/share/fonts/truetype/dejavu"
pdfmetrics.registerFont(TTFont("Serif", f"{FD}/DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("Serif-Bold", f"{FD}/DejaVuSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sans", f"{FD}/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("Sans-Bold", f"{FD}/DejaVuSans-Bold.ttf"))
try:
    pdfmetrics.registerFont(TTFont("Serif-Italic", f"{FD}/DejaVuSerif-Italic.ttf"))
except Exception:
    pdfmetrics.registerFont(TTFont("Serif-Italic", f"{FD}/DejaVuSerif.ttf"))
pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-Bold", italic="Serif-Italic")

GREEN = HexColor("#0c1f16"); GREEN2 = HexColor("#1a3524"); GOLD = HexColor("#c99b3f")
FLAME = HexColor("#ef5b2a"); CREAM = HexColor("#f7f2e2"); INK = HexColor("#22301f")
MUTED = HexColor("#6d7268"); LINE = HexColor("#d9d2bd")

W, H = A5  # 148 x 210 mm

def st(name, **kw):
    base = dict(fontName="Serif", fontSize=9.8, leading=15.2, textColor=INK, alignment=TA_JUSTIFY, spaceAfter=7)
    base.update(kw); return ParagraphStyle(name, **base)

S = {
    "body": st("body"),
    "bodyFirst": st("bodyFirst", fontSize=10.4, leading=16),
    "h1": st("h1", fontName="Serif-Bold", fontSize=25, leading=27, textColor=GREEN, alignment=TA_LEFT, spaceAfter=4),
    "deck": st("deck", fontName="Serif-Italic", fontSize=11.5, leading=15, textColor=MUTED, alignment=TA_LEFT, spaceAfter=10),
    "h3": st("h3", fontName="Serif-Bold", fontSize=13.5, leading=17, textColor=GREEN, alignment=TA_LEFT, spaceBefore=12, spaceAfter=5),
    "label": st("label", fontName="Sans-Bold", fontSize=7.2, leading=9, textColor=FLAME, alignment=TA_LEFT, spaceAfter=6),
    "quote": st("quote", fontName="Serif-Italic", fontSize=12.5, leading=18, textColor=GREEN, alignment=TA_LEFT),
    "scripture": st("scripture", fontName="Serif-Italic", fontSize=10.8, leading=16, textColor=white, alignment=TA_LEFT),
    "sw": st("sw", fontName="Serif-Italic", fontSize=8.8, leading=12.5, textColor=HexColor("#d8e4cf"), alignment=TA_LEFT),
    "small": st("small", fontSize=8.4, leading=12, textColor=MUTED),
    "toc": st("toc", fontName="Serif", fontSize=10.5, leading=14, textColor=INK, alignment=TA_LEFT, spaceAfter=2),
    "center": st("center", alignment=TA_CENTER),
}

def img(name, width_mm=118):
    p = A(name); im = PILImage.open(p); iw, ih = im.size
    w = width_mm * mm; h = w * ih / iw
    return Image(p, width=w, height=h)

def scripture_card(ref, text, swahili=None):
    rows = [[Paragraph(f'<font color="#f2c063"><b>{ref}</b></font>', S["label"])],
            [Paragraph(text, S["scripture"])]]
    if swahili: rows.append([Paragraph(swahili, S["sw"])])
    t = Table(rows, colWidths=[112 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), GREEN), ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5), ("LINEBELOW", (0, 0), (-1, 0), 0.6, GOLD),
        ("TOPPADDING", (0, 0), (-1, 0), 10), ("BOTTOMPADDING", (0, -1), (-1, -1), 10),
    ]))
    return KeepTogether([Spacer(1, 4), t, Spacer(1, 8)])

def pullquote(text, swahili=None):
    items = [Paragraph(f'<font color="#ef5b2a">“</font> {text}', S["quote"])]
    if swahili: items.append(Paragraph(swahili, st("pqsw", fontName="Serif-Italic", fontSize=9, leading=12.5, textColor=MUTED)))
    t = Table([[items[0]]], colWidths=[112 * mm])
    t.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, -1), 0.7, GOLD), ("LINEBELOW", (0, 0), (-1, -1), 0.7, GOLD),
                           ("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                           ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]))
    out = [Spacer(1, 4), t]
    if len(items) > 1: out.append(Paragraph(swahili, st("pqsw2", fontName="Serif-Italic", fontSize=9, leading=12.5, textColor=MUTED, alignment=TA_CENTER)))
    out.append(Spacer(1, 8)); return out

def chapter(num, title_en, title_sw_deck):
    return [PageBreak(),
            Paragraph(f"CHAPTER &nbsp;·&nbsp; {num}", S["label"]),
            Paragraph(title_en, S["h1"]),
            Paragraph(title_sw_deck, S["deck"]),
            Spacer(1, 2)]

def P(text, style="body"): return Paragraph(text, S[style])
def IMG(name, w=118): return KeepTogether([img(name, w), Spacer(1, 8)])

story = []

# ---------- inside front matter (page 2, drawn on cream via flowables) ----------
story += [
    Spacer(1, 14 * mm),
    P("CHRISCO YOUTH AFLAME", "label"),
    Paragraph("Under Authority,<br/>In Authority", st("t1", fontName="Serif-Bold", fontSize=27, leading=30, textColor=GREEN)),
    Spacer(1, 3 * mm),
    Paragraph("Chini ya Mamlaka, Ndani ya Mamlaka", st("t2", fontName="Serif-Italic", fontSize=13.5, leading=17, textColor=FLAME)),
    Spacer(1, 4 * mm),
    P("Understanding Spiritual Authority &amp; Submission<br/>Kuelewa Mamlaka ya Kiroho na Kunyenyekea", "deck"),
    Spacer(1, 8 * mm),
    P("Pastor <b>Joel Karanja</b>", "body"),
    Spacer(1, 10 * mm),
    P("Preached at <b>CHRISCO NYABOKEKI Youth Camp</b><br/>Litein Senior School, Kericho County, Kenya · 1 December 2026", "body"),
    Spacer(1, 6 * mm),
    P("<b>CHRISCO Youth Aflame</b><br/>under CHRISCO Fellowship of Churches Worldwide", "small"),
    Spacer(1, 14 * mm),
    Paragraph("“God is rescuing a generation who, in their time, will be answers.”<br/><i>Mungu anaokoa kizazi ambacho, kwa wakati wake, kitakuwa majibu.</i>",
              st("motto", fontName="Serif-Italic", fontSize=10.5, leading=15.5, textColor=GREEN)),
    PageBreak(),
]

# ---------- TOC ----------
story += [P("NDANI YA KITABU · INSIDE THIS BOOK", "label"),
          Paragraph("Contents", S["h1"]), Spacer(1, 4 * mm)]
toc_items = [
    ("00", "A Generation Being Rescued", "Kizazi kinachookolewa"),
    ("01", "What Is Authority?", "Mamlaka ni nini?"),
    ("02", "The Genesis of Authority", "Mwanzo wa mamlaka"),
    ("03", "Submission From the Heart", "Kunyenyekea kutoka moyoni"),
    ("04", "Under Authority Before In Authority", "Kabla hujapewa, jifunze kunyenyekea"),
    ("05", "Jesus, the Submitted Son", "Yesu, Mwana aliyenyenyekea"),
    ("06", "Those Who Submitted — and Rose", "Walionyenyekea, wakainuliwa"),
    ("07", "When Rebellion Spoke", "Wakati uasi uliposema"),
    ("08", "Recognise, Honour, Carry", "Tambua · Heshimu · Beba kwa unyenyekevu"),
    ("09", "The Youth Aflame Field Guide", "Siku saba za kutembea ndani yake"),
]
toc_data = [[Paragraph(f'<font color="#ef5b2a"><i>{n}</i></font>', S["toc"]),
             Paragraph(f"<b>{t}</b><br/><font color=\"#6d7268\" size=\"8.5\">{s}</font>", S["toc"])] for n, t, s in toc_items]
tt = Table(toc_data, colWidths=[14 * mm, 98 * mm])
tt.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE), ("TOPPADDING", (0, 0), (-1, -1), 6),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 6), ("LEFTPADDING", (0, 0), (-1, -1), 2)]))
story += [tt, Spacer(1, 8 * mm), IMG("Kericho-tea.jpg"),
          P("The green tea hills of Kericho, Kenya — where this message was preached. <i>Milima mit’ chai ya Kericho, mahali ujumbe huu ulihubiriwa.</i>", "small")]

# ---------- Introduction ----------
story += chapter("00 · INTRODUCTION", "A Generation Being Rescued", "Kizazi kinachookolewa — rescued to become answers.")
story += [
    P("There is a generation God is rescuing — <i>kizazi ambacho Mungu anaokoa</i> — not merely to survive its time, but in its time to <b>be answers</b>: answers in their homes, in their schools, in the Church, and in the nation. But answers are not produced by volume. They are produced by alignment. And alignment begins at the gate of authority."),
    P("One foundation was laid again and again at NYABOKEKI Youth Camp: <b>hakuna mamlaka ila ile imetoka kwa Mungu</b> — there is no authority except that which comes from God. If that is true, then how we respond to authority is never a small matter. When you resist rightful authority, you are not only resisting a person; you are resisting the God who placed them there."),
]
story += [scripture_card("ROMANS 13:1 · WARUMI 13:1",
    "“Let every soul be subject unto the higher powers. For there is no power but of God: the powers that be are ordained of God.”",
    "“Kila mtu na atii mamlaka iliyo juu yake; kwa maana hakuna mamlaka isiyotoka kwa Mungu.”")]
story += [
    P("Like a watchman at the gate", "h3"),
    P("<i>Kama mlinzi wa lango</i> — like a watchman at the gate, you submit to the authority at the gate. The watchman is not weak because he submits. His submission is precisely what qualifies him to stand at the gate with authority of his own. Remove submission, and the same man is no longer a watchman — he is a stranger outside the wall."),
    P("Young person, hear this with both ears: <b>submission is not the enemy of your future; it is the doorway into it.</b> <i>Kunyenyekea sio udhaifu.</i> Submission is not weakness. It is the pathway — <i>njia</i> — to exaltation."),
]
story += pullquote("He that can submit to authority can be given authority.", "Anayeweza kunyenyekea chini ya mamlaka, anaweza kupewa mamlaka.")
story += [IMG("worship-youth.jpg")]

# ---------- Ch 1 ----------
story += chapter("01", "What Is Authority?", "Mamlaka ni nini? First, separate authority from power.")
story += [
    P("Authority is <b>the right to lead, to decide, or to act — given by someone higher</b>. Say it until it settles: <i>mamlaka ni haki ya kuongoza, kuamua, au kutenda, iliyopewa na aliye juu yako.</i> Authority is given. <b>Mamlaka imepewa.</b> It is never seized, never assumed, and never self-declared."),
    P("Power is different. <b>Power is the ability to do something</b> — <i>uwezo wa kufanya jambo</i>. You can have power without authority, and that difference explains half the confusion in our generation."),
    P("The officer at the road · Askari wa barabarani", "h3"),
    P("Why does a bus driver stop when a traffic officer simply raises a hand? <i>Mbona dereva husimamisha gari askari anapoinua mkono?</i> The officer has never pushed a bus to make it stop. He is a man like you and me — but he was trained, and then he was <b>given</b> authority to work that road. Behind his raised hand stands a whole government. You do not stop because the officer is bigger than you; you stop because of the authority behind him. Even when the traffic light is red, if that officer waves you on, you go — because authority is speaking."),
    P("So it is in the Kingdom. A preacher may have the <i>power</i> to speak — a voice, words, a message. But he stands to preach because he has been <b>given the authority</b> to preach in that place. <i>Uwezo wa kuongea sio ruhusa ya kuhubiri.</i> The ability to speak is not the permission to preach."),
    P("A thief may have the ability — even the skill — to enter your house. <i>Mwizi anaweza kuwa na uwezo wa kuingia nyumbani kwako.</i> But he has no authority to enter. Ability without authorisation is trespass, in a house and in the Kingdom."),
]
story += [scripture_card("THE DEFINITION TO CARRY HOME",
    "Spiritual authority is authority <b>given by God</b> to serve, to protect, to teach, and to advance His Kingdom.",
    "Mamlaka ya kiroho ni mamlaka iliyopewa na Mungu — kuhudumia, kulinda, kufundisha, na kuendeleza Ufalme Wake.")]
story += [
    P("You respond to authority", "h3"),
    P("Notice also: <b>authority is mostly exercised through words.</b> The officer raises a hand and speaks. A parent speaks. A teacher speaks. And heaven and hell both listen for one thing — <i>kwa mamlaka ya nani?</i> By whose authority are you doing what you are doing? Hold that question. We will meet it again in Acts 19, where even demons asked it."),
]

# ---------- Ch 2 ----------
story += chapter("02", "The Genesis of Authority", "Mwanzo wa mamlaka — God rules, then He delegates.")
story += [
    P("Authority did not begin with governments, churches, or parents. It began with God. <i>Mwanzo wa mamlaka ni Mungu Mwenyewe.</i> “The earth is the LORD’s, and everything in it” (Psalm 24:1). God rules — over creation, over nations, over Kenya. In Daniel we learn that the Most High rules the kingdoms of men and gives them to anyone He wills. He exalts, and He humbles."),
]
story += [scripture_card("GENESIS 1:26–28 · MWANZO 1:26–28",
    "God delegated the authority of creation to man: “Have dominion… fill the earth and subdue it.”",
    "Mungu alikabidhi mwanadamu mamlaka juu ya uumbaji — “mtawale… mkaijaze nchi na kuitiisha.”")]
story += [
    P("Delegated authority · Mamlaka iliyokabidhiwa", "h3"),
    P("Delegation means <b>you are using power that belongs to someone else</b>. <i>Unatumia mamlaka ya mwingine.</i> It is not yours. And because it is not yours, if you misuse it, you are answerable to the Higher Authority who gave it. Every leader on earth — president, parent, pastor, prefect — is a delegated authority. <b>Hakuna anayeweza kuwa na mamlaka isipokuwa amepewa na Mungu.</b> No one can hold authority unless it has been given by God."),
    P("This is why a leader’s authority does not begin at the ballot box. Votes may position a person; heaven permits and appoints. Understanding this will spare you a thousand street arguments: as one who knows God, the Source of all authority, you will not waste your life fighting as though men were ultimate."),
]
story += pullquote("The principles of God are Kingdom principles. In a Kingdom, the word of the King is final.", "Neno la Mfalme ni la mwisho.")
story += [
    P("Why this matters to you", "h3"),
    P("Your parent may be difficult. Your teacher may be imperfect. Your leader may not be your favourite. But when you submit to the authority God has placed over you, <b>it is God you are ultimately honouring</b> — the One who gave that authority. And when you refuse submission, the resistance does not stop at the person. It climbs upward to the throne that authorised them."),
    IMG("shepherd.jpg"),
    P("True authority leads like a shepherd — to serve, protect and guide. <i>Mamlaka ya kweli huongoza kama mchungaji.</i>", "small"),
]

# ---------- Ch 3 ----------
story += chapter("03", "Submission From the Heart", "Kunyenyekea kutoka moyoni — willingly, not by force.")
story += [
    P("Submission is <b>willingly placing yourself under rightful authority</b>. <i>Kunyenyekea ni kujitia mwenyewe, kwa hiari, chini ya mamlaka inayofaa.</i> Haujalazimishwa — you have not been forced. It is by your own willing heart. And here is the sober side: every authority also carries the power to enforce. If you will not submit willingly, enforcement will come — and it is always more costly. <i>Usiponyenyekea kwa hiari, itakugharimu.</i>"),
    P("That is why you must know <b>rightful</b> authority. Not every loud voice is an authority over you; not every title is your covering. Learn who God has actually placed over you — in your home, in school, in church, at work — and submit there, from the heart."),
    P("<b>Obedience is what you do; submission is the attitude with which you do it.</b> <i>Utii ni kile unachofanya; kunyenyekea ni mtazamo wa moyo unaofanya nacho.</i> God does not look mainly at the action — He looks at the heart with which it is done. Obedience is the outward act — visible to everyone. Submission is the inward posture — seen first by God."),
    P("“Ndani nimeketi, ndani nimesimama”", "h3"),
    P("A father and mother kept telling their small child, “Keti! Sit down!” Again and again: <i>Keti! Keti!</i> At last the child sat — and announced, “I may be sitting outside, but <b>inside, I am standing up!</b>” <i>Nimeketi nje, lakini ndani nimesimama!</i> The body obeyed. The heart rebelled. That is obedience without submission — and heaven records the standing heart, not the sitting body."),
    P("You can stand where you were told to stand, serve where you were told to serve, and still murmur inside: <i>“Mbona mimi? Why me? Why here?”</i> Friend, move the battle inward. God is after your heart. <b>Kunyenyekea sio udhaifu</b> — submission is not weakness. It takes more strength to bow a willing heart than to win an argument."),
]
story += pullquote("Obedience is what you do. Submission is your attitude in doing it. God looks at the attitude.")

# ---------- Ch 4 ----------
story += chapter("04", "Under Authority Before In Authority", "Lazima uwe chini ya mamlaka kabla hujapewa mamlaka.")
story += [
    P("A Roman centurion came to Jesus about his sick servant, and in a few sentences he revealed that he understood authority better than many in Israel. “For I myself am a man <b>under authority</b>,” he said, “with soldiers under me. I tell one, ‘Go,’ and he goes; and another, ‘Come,’ and he comes” (Matthew 8:9). Jesus marvelled. The man’s authority flowed from his submission: because he was under authority, his word carried authority."),
]
story += [scripture_card("MATTHEW 8:5–13 · MATHAYO 8:5–13",
    "“For I myself am a man under authority… I say to one, ‘Go,’ and he goes; to another, ‘Come,’ and he comes.”",
    "“Maana mimi pia ni mtu aliye chini ya mamlaka… namwambia huyu, ‘Nenda,’ nae huenda.”")]
story += [
    P("<b>You can only exercise authority to the extent that you are under authority.</b> <i>Unaweza kutumia mamlaka kwa kiwango kile kile ulichonyenyekea chini ya mamlaka.</i> You do not assume it. You do not grab it. How you behave under your parents will determine how much authority you can carry in life. The ladder up is climbed on your knees."),
    P("Even the devil knows authority · Hata shetani anajua mamlaka", "h3"),
    P("In Acts 19, the sons of Sceva tried to copy Paul: “In the name of the Jesus whom Paul preaches, I command you to come out!” The evil spirit answered with the question of this book: “Jesus I know, and Paul I know about, <b>but who are you?</b>” <i>“Yesu namjua, na Paulo namjua, lakini ninyi ni nani?”</i> They had the right words and the religious formula — but no authority, because they were not under the authority they were invoking. They fled, wounded and naked."),
    P("Even Satan knows his limits. With Job, he could touch only what he was permitted to touch. The kingdom of darkness respects boundaries set by authority. That is why James 4:7 begins where it begins:"),
]
story += [scripture_card("JAMES 4:7 · YAKOBO 4:7",
    "“Submit yourselves, then, to God. Resist the devil, and he will flee from you.”",
    "“Basi mtiini Mungu. Mpingeni Shetani, nae atawakimbia.” — Kunyenyekea kwanza, kisha pinga.")]
story += [
    P("The order is the secret: <b>submit to God first — then resist the devil</b>, and the fleeing is promised. You cannot exert authority over demons unless you yourself are under authority. The throne of God rests on authority; if you resist authority, you are resisting the arrangement of God Himself. Lucifer became the devil by rebelling against that throne (Isaiah 14:12–15). Every time we rebel against rightful authority, we are taking lessons in his school — and graduating in the wrong kingdom."),
    P("And when God’s authority truly meets a man, it is costly to resist — and beautiful to yield. Saul, breathing threats against the Church, met a Higher Authority on the Damascus road and cried, “Lord, what will You have me to do?” (Acts 9:6). That question — spoken from the ground — is the sound of a heart coming under authority. It was Ananias, not even an apostle, who was sent to pray for him: God teaches His giants through delegated authority."),
    IMG("gate-door.jpg", 84),
]

# ---------- Ch 5 ----------
story += chapter("05", "Jesus, the Submitted Son", "Yesu, Mwana aliyenyenyekea — the Creator under authority.")
story += [
    P("If submission were weakness, Jesus would never have submitted. Yet the classic picture of submission is Jesus Himself — God the Creator, subject to His own creation. After being found in the temple, the boy Jesus “went down to Nazareth with them and was <b>subject unto them</b>” (Luke 2:51) — subject to Mary and Joseph, a carpenter and his wife, though all heaven was His."),
    P("At the Jordan, John tried to prevent Him: “I need to be baptized by You!” But Jesus answered, “Let it be so now, to fulfil all righteousness.” The Greater submitted to the lesser’s office — because John held a delegated, God-given assignment in that hour. Later, at Cana, He would say to His mother, “My hour has not yet come” — moving not by pressure, but by the Father’s timing and the pattern of the Kingdom."),
]
story += [scripture_card("JOHN 5:19 · 8:28–29 · YOHANA",
    "“The Son can do nothing by Himself; He can do only what He sees His Father doing… I do nothing on My own but speak just what the Father has taught Me.”",
    "“Mwana hawezi kufanya neno kwa nafsi yake, ila lile analoona Baba analofanya.”")]
story += [
    P("Though He had power to do many things, He subjected Himself to do only what the Father wanted. Even on the matter of the temple tax, He said, “Lest we offend them…” and paid (Matthew 17:27) — submission honouring authority where no sin was involved. Then Philippians 2 completes the pattern:"),
]
story += [scripture_card("PHILIPPIANS 2:5–11 · WAFILIPI 2:5–11",
    "He humbled Himself, becoming obedient unto death — even death on a cross. <b>Therefore</b> God highly exalted Him and gave Him the name above every name.",
    "Alijinyenyekeza, akawa mtii hata kufa — ndio maana Mungu alimwadhimisha sana, akampa jina lipitalo kila jina.")]
story += [
    P("Mark that word <b>therefore</b> — <i>ndio maana</i>. Exaltation was not separate from submission; it was because of it. <b>Submission is the pathway to exaltation.</b> <i>Kunyenyekea ni njia ya kuinuliwa.</i> Humble yourself under the mighty hand of God, and in His time — <i>kwa wakati Wake</i> — He will lift you up."),
    IMG("prayer-hands.jpg"),
]

# ---------- Ch 6 ----------
story += chapter("06", "Those Who Submitted — and Rose", "Walionyenyekea, wakainuliwa — the pattern in living lives.")
story += [
    P("Scripture is a gallery of the submitted who rose. Walk slowly past each portrait."),
    P("Samuel under Eli", "h3"),
    P("Eli was, by then, a compromised and backslidden priest. Yet God had placed him there — and it was that same Eli who taught the boy Samuel how to answer when God called: “Speak, LORD, for Your servant is listening.” God still teaches His Samuels through imperfect Elis. <i>Hata mamlaka iliyodhoofika, Mungu anaweza kuitumia kukufundisha.</i>"),
    P("Joseph, submitted everywhere", "h3"),
    P("Joseph submitted to his father, then served faithfully under Potiphar, then endured prison under authority he had not chosen. Every floor he served on became a step. In the end he was exalted above them all — second only to Pharaoh. <i>Alinyenyekea kila mahali, akainuliwa juu ya wote.</i>"),
    P("Ruth under Naomi", "h3"),
    P("Naomi was not a priest — only a mother-in-law, bitter and empty. Ruth submitted to her anyway: “Where you go, I will go.” That submission opened doors no strategy could: a field, a redeemer, a marriage, and a place in the lineage of Jesus. <i>Ikamfungulia milango</i> — it opened doors for her."),
    P("David under Saul", "h3"),
    P("Saul was tormented by an evil spirit and hunted David’s life. David had both the power and the opportunity to kill him — twice. He refused: he would not touch the LORD’s anointed. He submitted to the anointing on Saul even while Saul raged, and God Himself sorted the throne. <i>Aliheshimu upako, Mungu akashughulikia kiti.</i>"),
    P("Four lives, one pattern: <b>the submitted are the exalted</b>. Not always quickly. Not always comfortably. But the hand of God lifts the bowed head. <i>Mkono wa Mungu huinua kichwa kilichoinama.</i>"),
    IMG("path-up.jpg", 84),
]

# ---------- Ch 7 ----------
story += chapter("07", "When Rebellion Spoke", "Wakati uasi uliposema — true words can still be rebellious.")
story += [
    P("Rebellion rarely announces itself as rebellion. It comes dressed as a “fact”, a “concern”, even a “right”. <i>Uasi huja umevaa kama “ukweli”.</i> Watch its voice in Scripture."),
    P("<b>In Eden</b>, Adam and Eve stepped outside the one boundary God had set — the first classroom of rebellion, and humanity is still repeating the course."),
    P("<b>Miriam and Aaron</b> spoke against their younger brother Moses: “Has the LORD spoken only through Moses?” Much of what they said contained facts — Moses had married a Cushite woman. But they were not merely stating facts; they were <b>touching an authority</b> God had placed. God Himself came down to defend His arrangement. <i>Kilichosemwa kilikuwa na ukweli, lakini walikuwa wanashughulika na mamlaka.</i>"),
    P("<b>Korah’s company</b> went further: “God also speaks through us!” And the only time in Scripture where the earth opened, swallowed rebels alive, and closed over them, was when Israel rose against the authority of Moses (Numbers 16). Heaven takes rebellion seriously — because rebellion is the operating system of Satan’s kingdom. <i>Ufalme wa Shetani unaendeshwa na jambo moja: uasi.</i> When you rebel against God-given authority, you are enrolling in that school — and it graduates devils."),
    P("Watch for this voice: <b>“But what I said is true!”</b> — truth spoken against God’s arrangement can still be rebellion. <b>“God also told me…”</b> — private “revelation” used to escape rightful authority is an old Korah road. <b>“Haki yetu! Our rights!”</b> — rights-talk that refuses every yoke will soon refuse God’s yoke too. And the quietest form: sitting outside, standing inside — the child on the chair, standing within."),
]

# ---------- Ch 8 ----------
story += chapter("08", "Recognise, Honour, Carry", "Tambua · Heshimu · Beba kwa unyenyekevu — putting it into practice.")
story += [
    P("Now bring the teaching home. Three movements: recognise the authorities God has placed over you, submit to them from the heart, and — when your turn comes — use authority with humility."),
    P("1 · Tambua — Recognise rightful authority", "h3"),
    P("<b>Nyumbani · Home:</b> parents — given a God-backed charge over you. <b>Kanisani · Church:</b> pastors and leaders who watch over your soul. <b>Shuleni / Kazini · School &amp; Work:</b> teachers, prefects, employers — offices God uses to form discipline and character. <b>Taifani · Nation:</b> governing authorities — honour the office, pray for the person."),
    P("In the camp itself we saw it live: singers stepped back when the coordinator of the meeting stood — because the one who had permitted their ministry had arrived. The praise leader held delegated authority; the meeting’s coordinator stood above that delegation; and he, in turn, stood under another. <i>Ni mamlaka juu ya mamlaka, mpaka kwa Mungu.</i> Authority upon authority, all the way up to God. That chain is not bondage — it is covering."),
    P("2 · Heshimu — Submit from the heart, even when it is hard", "h3"),
    P("Your authority figure may be flawed. Samuel’s Eli was. David’s Saul was worse. Submission is not approval of everything a leader is; it is honour for the placement of God. When you submit to them, you are submitting to the God who gave them that authority."),
]
story += pullquote("Only God receives unlimited obedience.")
story += [
    P("Here is the one boundary, and it matters. <b>Only God receives unlimited obedience.</b> If you are given a sinful order — an order outside the authority of God’s Word — you may decline. But decline like Daniel, not like Korah. Daniel “purposed in his heart” not to defile himself, then went to the authority, explained himself respectfully, and offered an alternative (Daniel 1). The apostles declined to stop preaching — “We must obey God rather than men” — yet without rebellion, without insult, accepting the cost. Joseph faced the same line with Potiphar’s wife: what she asked lay outside God’s authority, so he refused — and ran."),
    P("<b>You are allowed to decline, but not to rebel.</b> <i>Unaruhusiwa kukataa, lakini huruhusiwi kuasi.</i> You can still decline while honouring the authority. The spirit you decline in reveals whose kingdom you belong to."),
    P("3 · Beba — Use authority with humility", "h3"),
    P("One day authority will be placed in your hands — over a class, a choir, a family, a ministry, a nation. Carry it as it was carried over you by Jesus: to serve, protect, teach and advance the Kingdom — never to feed the flesh. Remember it is delegated: it belongs to Another, and you will answer for it. The authority that remembers it is borrowed stays humble; the authority that forgets becomes a tyrant."),
    P("And exercise it as heaven does — largely <b>through words</b>. Speak life. Give clear direction. Then, like the centurion’s soldiers, watch a generation move — not because you shouted, but because you were under authority when you spoke."),
    IMG("bible-study.jpg", 84),
]

# ---------- Field guide ----------
story += chapter("09", "The Youth Aflame Field Guide", "Siku saba za kutembea ndani yake — seven days of walking it out.")
days = [
    ("Siku 1 — Map the chain · Tambua mnyororo", "Read Romans 13:1–7. Write down every rightful authority over you — home, church, school/work, nation. Thank God for the covering, by name."),
    ("Siku 2 — Check the inside stance · Angalia ndani", "Read Luke 2:41–52. Where are you sitting outside but standing inside? Confess the standing heart; ask God for a willing one."),
    ("Siku 3 — Honour one authority · Heshimu mmoja", "Read Matthew 8:5–13. Deliberately honour one authority figure today — a word of thanks, prompt obedience, no murmuring."),
    ("Siku 4 — Submit before you resist · Nyenyekea kwanza", "Meditate on James 4:7 in its order. Submit yourself afresh to God in prayer — then resist every temptation that has been resisting you."),
    ("Siku 5 — The Daniel way · Njia ya Danieli", "Read Daniel 1. Is there a line you must decline? Plan how to decline respectfully, with an alternative — decline without rebelling."),
    ("Siku 6 — Serve under someone · Hudumu chini ya mtu", "Read Philippians 2:5–11. Volunteer for one unseen task under someone else’s leadership. Let somebody else’s vision go first."),
    ("Siku 7 — Speak the declaration · Sema tamko", "Read Psalm 24 and Numbers 16 as warning and worship. Then speak the declaration on the next page — out loud, like a watchman taking his post."),
]
story += [P("Do not let this message end at Litein. Carry it for seven days. Each day: one Scripture, one heart-check, one act of submission.")]
for t, d in days:
    story += [P(t, "h3"), P(d)]

story += [PageBreak(), P("TAMKO · THE DECLARATION", "label"), Paragraph("A Watchman Takes His Post", S["h1"]), Spacer(1, 4 * mm),
          P("<b>01 — “I am under authority.”</b> <i>Niko chini ya mamlaka.</i> I recognise what God has placed over me, and I submit from the heart — not by force."),
          P("<b>02 — “I will decline sin, not rebel against authority.”</b> <i>Nitakataa dhambi, sitaasi mamlaka.</i> Only God receives my unlimited obedience."),
          P("<b>03 — “I will carry authority with humility.”</b> <i>Nitabeba mamlaka kwa unyenyekevu.</i> What is given to me belongs to God; I will answer for it with joy."),
          Spacer(1, 6 * mm),
          IMG("open-door.jpg", 84),
          P("My authority map · Ramani yangu ya mamlaka", "h3"),
          P("Authorities God has placed over me — and how I will honour each one:", "body"),
          Spacer(1, 12 * mm), P("Where my heart is “standing inside” — and my prayer about it:", "body"),
          Spacer(1, 12 * mm), P("Authority God is preparing me for — and the submission it requires now:", "body"),
          ]

# ---------- Closing ----------
story += chapter("MWISHO · CLOSING", "Take Your Post at the Gate", "Chukua nafasi yako langoni.")
story += [
    P("Generation being rescued: the gate is not a place of shame. It is where watchmen are made. Submit at the gate — and in God’s time, He will trust you with the keys of the city. <i>Nyenyekea langoni — na kwa wakati wa Mungu, atakukabidhi funguo za mji.</i>"),
    P("A prayer of submission · Maombi ya kunyenyekea", "h3"),
    P("“Lord, I come under Your authority. <i>Bwana, naja chini ya mamlaka Yako.</i> Teach my heart to submit willingly — sitting outside and sitting inside. Where I have rebelled, forgive me. Where You have placed authority over me, give me grace to honour it. And in Your time, lift me — that I may carry authority with humility, and be an answer in my generation. <i>Niinue kwa wakati Wako, niwe jibu kwa kizazi changu.</i> In Jesus’ name, Amen.”"),
    Spacer(1, 6 * mm),
    P("Maneno muhimu · Key words to carry", "h3"),
    P("<b>Mamlaka</b> — authority: the God-given right to lead, decide or act. <b>Uwezo</b> — power: the ability to do something (not the same as permission!). <b>Mamlaka iliyokabidhiwa</b> — delegated authority: power belonging to Another. <b>Kunyenyekea</b> — submission: willingly placing yourself under rightful authority. <b>Utii</b> — obedience: the outward act; submission is its inward attitude. <b>Mlinzi wa lango</b> — the watchman at the gate. <b>Uasi</b> — rebellion: Satan’s operating system — refuse enrolment. <b>Kuinuliwa</b> — to be exalted/lifted: God’s response to the submitted."),
    Spacer(1, 8 * mm),
    P("About this book · Kuhusu kitabu hiki", "h3"),
    P("This book was prayerfully developed from Pastor Joel Karanja’s sermon notes and the YouTube transcript of the message “Understanding Spiritual Authority and Submission”, preached at CHRISCO NYABOKEKI Youth Camp, Litein Senior School, Kericho County, on 1 December 2026. It has been edited into book form for the youth who heard it — and for every flame carrier who will read it. Scripture quotations are short quotations/paraphrases for teaching; please read each passage in full in your own Bible (English and Biblia Takatifu).", "small"),
    P("Photo credits · Shukrani za picha (free images from the internet)", "h3"),
    P("Cover and worship congregation, praying hands on an open Bible, open Bible and coffee, arched doorway of light, doorway to sunlight, mountain traveller, worship with raised hand — Pexels (free to use, pexels.com). Kericho tea farming — Wikimedia Commons, “Tea farming in Kericho 10.JPG” (free licence). Shepherd and flock — StockCake (free image library). All photographs are used as free images with appreciation to their creators; no photograph in this book is claimed as original photography of the camp.", "small"),
    Spacer(1, 10 * mm),
    P("<b>CHRISCO Youth Aflame</b> · under CHRISCO Fellowship of Churches Worldwide<br/>Under Authority, In Authority — Pastor Joel Karanja<br/>Share freely for ministry · <i>Sambaza bure kwa huduma</i>", "small"),
]

# ---------- doc template with cover ----------
def cover_page(cv, doc):
    cv.saveState()
    cv.drawImage(A("cover-worship.jpg"), 0, 0, width=W, height=H, preserveAspectRatio=True, anchor='c', mask='auto')
    cv.setFillColor(HexColor("#07130c")); cv.setFillColor(HexColor("#07130c"))
    # dark overlay gradient-ish: solid translucent
    cv.setFillColor(HexColor("#0a2013"))
    # use transparency via alpha
    try: cv.setFillAlpha(0.72)
    except Exception: pass
    cv.rect(0, 0, W, H, stroke=0, fill=1)
    try: cv.setFillAlpha(1)
    except Exception: pass
    cv.setFillColor(GOLD); cv.setFont("Sans-Bold", 7); cv.drawString(14 * mm, H - 18 * mm, "CHRISCO  YOUTH  AFLAME")
    cv.setFillColor(FLAME); cv.rect(14 * mm, H - 19.6 * mm, 12 * mm, 0.5 * mm, stroke=0, fill=1)
    cv.setFillColor(white); cv.setFont("Serif-Bold", 27)
    cv.drawString(14 * mm, H - 42 * mm, "Under Authority,")
    cv.setFillColor(HexColor("#ffb27a")); cv.setFont("Serif-Italic", 27)
    cv.drawString(14 * mm, H - 52 * mm, "In Authority")
    cv.setFillColor(HexColor("#ffe1ae")); cv.setFont("Serif-Italic", 11.5)
    cv.drawString(14 * mm, H - 60 * mm, "Chini ya Mamlaka, Ndani ya Mamlaka")
    cv.setFillColor(HexColor("#cfd8cf")); cv.setFont("Sans", 7.2)
    cv.drawString(14 * mm, H - 68 * mm, "UNDERSTANDING SPIRITUAL AUTHORITY & SUBMISSION")
    cv.drawString(14 * mm, H - 72 * mm, "KUELEWA MAMLAKA YA KIROHO NA KUNYENYEKEA")
    cv.setFillColor(white); cv.setFont("Sans", 9)
    cv.drawString(14 * mm, 34 * mm, "Pastor Joel Karanja")
    cv.setFillColor(HexColor("#cfd8cf")); cv.setFont("Sans", 7.4)
    cv.drawString(14 * mm, 29 * mm, "CHRISCO NYABOKEKI Youth Camp · Litein Senior School, Kericho")
    cv.drawString(14 * mm, 25 * mm, "CHRISCO Fellowship of Churches Worldwide")
    cv.restoreState()

def inner_page(cv, doc):
    cv.saveState()
    cv.setFillColor(CREAM); cv.rect(0, 0, W, H, stroke=0, fill=1)
    cv.setStrokeColor(LINE); cv.setLineWidth(0.5); cv.line(12 * mm, 12 * mm, W - 12 * mm, 12 * mm)
    cv.setFillColor(MUTED); cv.setFont("Sans", 6.4)
    cv.drawString(12 * mm, 8.4 * mm, "UNDER AUTHORITY, IN AUTHORITY · CHRISCO YOUTH AFLAME")
    cv.drawRightString(W - 12 * mm, 8.4 * mm, str(doc.page))
    cv.setFillColor(GOLD); cv.rect(12 * mm, H - 11 * mm, 10 * mm, 0.6 * mm, stroke=0, fill=1)
    cv.restoreState()

doc = BaseDocTemplate(OUT, pagesize=A5, leftMargin=14 * mm, rightMargin=14 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                      title="Under Authority, In Authority — CHRISCO Youth Aflame", author="Pastor Joel Karanja")
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
doc.addPageTemplates([PageTemplate(id="Cover", frames=[frame], onPage=cover_page),
                      PageTemplate(id="Inner", frames=[frame], onPage=inner_page)])

# Build with cover as first page: insert a page break trick — first flowables after cover page
# We achieve cover by making story start with a Spacer then switching templates.
from reportlab.platypus import NextPageTemplate
full = [NextPageTemplate("Inner"), Spacer(1, 150 * mm), PageBreak()] + story
doc.build(full)
print("Built:", OUT, os.path.getsize(OUT), "bytes")
