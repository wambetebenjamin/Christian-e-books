# CHRISCO Youth Aflame — Christian E-Books

Browser-based, print-ready Christian youth ebooks for **CHRISCO Youth Aflame**, under **CHRISCO Fellowship of Churches Worldwide**.

## Books in this library

1. **The Balanced Berean** — [`index.html`](index.html) · PDF: [`The-Balanced-Berean-CHRISCO-Youth-Aflame.pdf`](The-Balanced-Berean-CHRISCO-Youth-Aflame.pdf)
   *How to test the preaching without quenching the fire.*
2. **Under Authority, In Authority — Chini ya Mamlaka, Ndani ya Mamlaka** by **Pastor Joel Karanja** — [`under-authority-in-authority/index.html`](under-authority-in-authority/index.html) · PDF: [`under-authority-in-authority/Under-Authority-In-Authority-CHRISCO-Youth-Aflame.pdf`](under-authority-in-authority/Under-Authority-In-Authority-CHRISCO-Youth-Aflame.pdf)
   *Understanding Spiritual Authority and Submission — Kuelewa Mamlaka ya Kiroho na Kunyenyekea.* Preached at CHRISCO NYABOKEKI Youth Camp, Litein Senior School, Kericho County (1 December 2026). English flowing with italic Kiswahili, redesigned to replicate the supplied `topic nice.pdf` (royal blue ribbons, numbered outcomes, contents and divider pages, tables and photo grids, using pictures extracted from that file). Rebuild its PDF with `under-authority-in-authority/build-pdf.py` (requires `reportlab` + `pillow`).

## View locally

```bash
python3 -m http.server 8080 --bind 0.0.0.0
```

Open `http://localhost:8080` and select **Download PDF** in either book.

## Features

- Responsive editorial reading experience
- Print/PDF optimized layout
- Reading progress indicator
- Light/dark reading themes
- Original cover artwork and custom visual illustrations
- Full five-part ebook and practical message review worksheet
