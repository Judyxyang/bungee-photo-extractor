"""
album_generator.py — Beautiful PDF memory album using ReportLab.

Layout:
  Page 1  : Cover — title, customer name, base name, date
  Pages 2+ : Photos, 2 per page, labelled Portrait/Action
  Last page: Congratulations + personalised encouraging quote
"""
import os
import random
from src.config import AlbumConfig


def generate_album(photo_paths: list,
                   out_dir: str,
                   cfg: AlbumConfig) -> str:
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib import colors
    from reportlab.lib.units import cm, mm
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                    Image, PageBreak, Table, TableStyle,
                                    HRFlowable)
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_CENTER
    from PIL import Image as PILImage

    os.makedirs(out_dir, exist_ok=True)
    fname = f"album_{cfg.customer_name.replace(' ','_')}.pdf"
    album_path = os.path.join(out_dir, fname)

    PAGE = landscape(A4)
    W, H = PAGE

    # Palette
    NAVY  = colors.HexColor("#0B1F3A")
    STEEL = colors.HexColor("#1A3A5C")
    GOLD  = colors.HexColor("#F5C842")
    WHITE = colors.white
    GREY  = colors.HexColor("#C8D4E4")
    ORNG  = colors.HexColor("#E85D04")

    def draw_cover(c, doc):
        c.saveState()
        c.setFillColor(NAVY);  c.rect(0, 0, W, H, fill=1, stroke=0)
        c.setFillColor(STEEL); c.rect(0, H * 0.45, W, H * 0.55, fill=1, stroke=0)
        c.setStrokeColor(GOLD); c.setLineWidth(2)
        c.line(2.5*cm, H-2*cm, W-2.5*cm, H-2*cm)
        c.line(2.5*cm, 2*cm,   W-2.5*cm, 2*cm)
        c.restoreState()

    def draw_inner(c, doc):
        c.saveState()
        c.setFillColor(NAVY); c.rect(0, 0, W, H, fill=1, stroke=0)
        c.setStrokeColor(GOLD); c.setLineWidth(1)
        c.line(2*cm, H-1.5*cm, W-2*cm, H-1.5*cm)
        c.setFont("Helvetica", 9); c.setFillColor(GREY)
        c.drawCentredString(W/2, 1.0*cm,
                            f"{cfg.base_name}  ·  {cfg.jump_date}")
        c.restoreState()

    def S(name, **kw):
        d = dict(fontName="Helvetica", fontSize=12, textColor=WHITE,
                 alignment=TA_CENTER, leading=16)
        d.update(kw)
        return ParagraphStyle(name, **d)

    sTitle  = S("Ti", fontName="Helvetica-Bold", fontSize=48, textColor=GOLD, leading=54)
    sSub    = S("Su", fontSize=18, textColor=GREY, leading=24)
    sName   = S("Nm", fontName="Helvetica-Bold", fontSize=32, leading=38)
    sDate   = S("Dt", fontSize=15, textColor=GREY)
    sCapt   = S("Cp", fontSize=11, textColor=GREY)
    sQuote  = S("Qu", fontName="Helvetica-BoldOblique", fontSize=20,
                textColor=GOLD, leading=28)
    sFooter = S("Ft", fontSize=13, textColor=GREY)
    sCongr  = S("CG", fontName="Helvetica-Bold", fontSize=28,
                textColor=GOLD, leading=34)
    sAlbum  = S("AL", fontName="Helvetica-Bold", fontSize=24,
                textColor=ORNG, leading=30)

    story = []

    # Cover
    story += [
        Spacer(1, 3.0*cm),
        Paragraph("BUNGEE JUMP", sTitle),
        Spacer(1, 0.3*cm),
        Paragraph("MEMORY ALBUM", sAlbum),
        Spacer(1, 1.2*cm),
        HRFlowable(width="60%", thickness=1.5, color=GOLD, hAlign="CENTER"),
        Spacer(1, 1.0*cm),
        Paragraph(cfg.customer_name.upper(), sName),
        Spacer(1, 0.4*cm),
        Paragraph(cfg.base_name, sSub),
        Spacer(1, 0.3*cm),
        Paragraph(cfg.jump_date, sDate),
        PageBreak(),
    ]

    # Photo pages
    valid = [p for p in photo_paths if os.path.exists(p)]
    for i in range(0, len(valid), cfg.photos_per_page):
        pair  = valid[i:i+cfg.photos_per_page]
        cells = []
        for p in pair:
            pil = PILImage.open(p)
            iw, ih = pil.size
            scale = min(13.5*cm / iw, 9.0*cm / ih)
            img   = Image(p, width=iw*scale, height=ih*scale)
            ltype = ("Portrait Shot" if "portrait" in os.path.basename(p)
                     else "Action Shot")
            cells.append([img, Spacer(1, 3*mm), Paragraph(ltype, sCapt)])
        while len(cells) < cfg.photos_per_page:
            cells.append([Spacer(1, 0)])

        tbl = Table([cells],
                    colWidths=[W / cfg.photos_per_page - 1.5*cm] * cfg.photos_per_page)
        tbl.setStyle(TableStyle([
            ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN",        (0, 0), (-1, -1), "CENTER"),
            ("LEFTPADDING",  (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING",   (0, 0), (-1, -1), 8),
        ]))
        story += [Spacer(1, 1.5*cm), tbl, PageBreak()]

    # Closing page
    quote = random.choice(cfg.encourage_quotes)
    story += [
        Spacer(1, 2.0*cm),
        Paragraph("CONGRATULATIONS", sCongr),
        Spacer(1, 0.5*cm),
        Paragraph(cfg.customer_name.upper(), sName),
        Spacer(1, 1.0*cm),
        HRFlowable(width="55%", thickness=1, color=GOLD, hAlign="CENTER"),
        Spacer(1, 1.0*cm),
        Paragraph(f'"{quote}"', sQuote),
        Spacer(1, 1.5*cm),
        Paragraph(
            f"Jump completed at  <b>{cfg.base_name}</b>  ·  {cfg.jump_date}",
            sFooter),
        Spacer(1, 0.5*cm),
        Paragraph("You are now part of the brave ones.", sFooter),
    ]

    page_num = [0]
    def on_page(c, doc):
        page_num[0] += 1
        (draw_cover if page_num[0] == 1 else draw_inner)(c, doc)

    doc = SimpleDocTemplate(album_path, pagesize=PAGE,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm,  bottomMargin=2*cm)
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print(f"[Album] Saved: {album_path}")
    return album_path
