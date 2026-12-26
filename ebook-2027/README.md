# Christian Habits to Start in 2027 — CHRISCO Youth Aflame

**Audit Your Heart, Prepare for the New Year, and Grow Closer to God**
A complete, print-ready 40-page A4 PDF ebook for Christian youth and young adults (Kenya, 16–35).

## Files

| File | What it is |
|---|---|
| `Christian-Habits-to-Start-in-2027-CHRISCO-Youth-Aflame.pdf` | **The full book** — 40 pages, A4 portrait, print-ready |
| `SAMPLE-Cover-Audit-Habit1.pdf` | 6-page approval sample: Cover (p.1) + Part 1 Audit opener & teaching (pp.6–7) + Habit 1 Prayer Jar opener, steps & worksheet (pp.17–19) |
| `build_ebook.py` | Editable source — rebuilds both PDFs |
| `images/` | AI-generated artwork (cover + 7 chapter collages), text-free; all titles/labels are typeset crisply in the PDF |
| `fonts/` | Playfair Display, Poppins & Caveat (SIL Open Font License 1.1, via Fontsource) |

## Print settings

Print at **100% scale, A4, double-sided, flip on the long edge**. Printers without colour
can still use it (worksheets are line/box based), but colour is recommended.

## Rebuild

```bash
python3 -m venv .venv
.venv/bin/pip install reportlab pillow pypdf
.venv/bin/python ebook-2027/build_ebook.py
```

## Page map (40 pages)

1. Cover — wooden cross on a green hill at sunrise, dove with olive branch
2. Inside cover / dedication / God bless you
3. Contents
4. Introduction: A new year needs a new heart (Isaiah 43:19; Lamentations 3:22–23)
5. How to use this book in 7 days + Prayer for 2027
6. **Part 1 opener: Audit Yourself** (companies audit their budgets → we audit ourselves)
7. Let God Search You (Psalm 139:23–24; Lamentations 3:40)
8. Worksheet: Where did I drift / grow in 2026?
9. Audit Your Time (Psalm 90:12; Ephesians 5:15–16)
10. Worksheet: Time audit table (168 hours)
11. Thank God for Where He Carried You (1 Corinthians 15:10)
12. Worksheet: 10 things God did for me in 2026
13. Confess, Don't Conceal (1 John 1:9; Proverbs 28:13; Psalm 51:10)
14. Worksheet: Private confession & surrender (tear-out page)
15. Prepare and Set Godly Goals (1 Thessalonians 5:17; Colossians 4:2; Proverbs 3:5–7; Psalm 37:5)
16. Worksheet: My 2027 goals surrendered to God
17. Habit 1: Create a Prayer Jar (PRAYERS / ANSWERED PRAYERS) — Matthew 5:14; 1 John 4:19
18. Habit 1 steps (cheap Kenyan way) + 7-day challenge
19. Habit 1 worksheet: prayer jar tracker
20. Habit 2: Start a Gratitude Journal — 1 Thessalonians 5:18
21. Habit 2 steps + 30-day prompts
22. Habit 2 worksheet: "Today I am thankful for…" × 7 days
23. Habit 3: Memorise One Verse Every Week — Psalm 119:11; Colossians 3:16; Joshua 1:8
24. Habit 3 steps ("speak it out") + weekly rhythm
25. **52 verses for 2027 table** (starts Philippians 4:13, Psalm 23:5, Proverbs 31:25–26)
26. Habit 3 worksheet: Read it · Write it · Say it · Live it + monthly tracker
27. Habit 4: Weekly Date With God — Psalm 42:1–2
28. Habit 4 steps + first 4 dates
29. Habit 4 worksheet: date planner + journal
30. Habit 5: Listen to Worship Music Intentionally — Psalm 95:1–2; Colossians 3:16
31. Habit 5 steps + 7-day worship challenge
32. Habit 5 worksheet: My 2027 worship playlist
33. Habit 6: Write a Letter to God — Jeremiah 29:11 (open 31 Dec 2027)
34. Habit 6 "Dear Lord" template prompts
35. Habit 6 lined letter pages
36. 2027 Vision Board
37. 21 Days of Prayer & Fasting tracker
38. Answered Prayers Log
39. Closing blessing & recommitment prayer
40. Back cover: CHRISCO Youth Aflame, Facebook / YouTube / TikTok / Instagram
    (@CHRISCOYouthAflame under each) + QR-code placeholders*

\* The QR squares on page 40 are **placeholders** (patterned tiles marked "QR CODE").
Replace them with real QR codes linking to the ministry's pages before public distribution
— e.g. by regenerating those three tiles in `build_ebook.py` (search `QR placeholders`).

## Design

Soft Pinterest palette (cream, blush pink, sage green, sky blue, warm beige);
Playfair Display serif headings, Poppins body, Caveat handwritten script for prayers.
Every chapter opener is a 2×2 photo collage with a dark-brown rounded label in light-pink text.
Footer on every inside page: *CHRISCO Youth Aflame | Christian Habits to Start in 2027 | page number*.
Scripture quotations are from the NIV unless noted.
