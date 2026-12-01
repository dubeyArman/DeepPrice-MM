"""
Script to generate a faithful, publication-grade Microsoft Word (.docx) conversion
of the DeepPrice-MM Comprehensive Project & Technical Evaluation Report.
Team members: Arman Dubey (S25CSEU1315) & Darshan Pingale (S25CSE1307). No emails.
"""

import shutil
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = Path(r"F:\multimodal_dynamic_pricing")
STATIC_DIR = BASE_DIR / "static"
DOCX_OUT_PATH = BASE_DIR / "PPT AND REPORT" / "DeepPrice_Project_Report.docx"
ROOT_DOCX_PATH = BASE_DIR / "DeepPrice_Project_Report.docx"
ARTIFACT_DOCX_PATH = Path(
    r"C:\Users\HP\.gemini\antigravity\brain\aed44f51-bec1-43f0-8633-f10bc019b4cd\DeepPrice_Project_Report.docx"
)

# Color Palette matching DeepPrice_Project_Report.pdf
COLOR_NAVY = RGBColor(15, 23, 42)        # #0F172A
COLOR_BLUE = RGBColor(37, 99, 235)       # #2563EB
COLOR_BLUE_LIGHT = RGBColor(96, 165, 250)# #60A5FA
COLOR_EMERALD = RGBColor(16, 185, 129)   # #10B981
COLOR_EMERALD_DARK = RGBColor(6, 95, 70) # #065F46
COLOR_TEXT = RGBColor(30, 41, 59)        # #1E293B
COLOR_MUTED = RGBColor(100, 116, 139)    # #64748B
COLOR_WHITE = RGBColor(255, 255, 255)
COLOR_RED_DARK = RGBColor(153, 27, 27)   # #991B1B
COLOR_BLUE_DARK = RGBColor(30, 64, 175)  # #1E40AF

FONT_BODY = "Calibri"
FONT_MONO = "Consolas"


def set_cell_background(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("w:top", top), ("w:bottom", bottom), ("w:left", left), ("w:right", right)]:
        node = OxmlElement(side)
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side, cfg in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        edge = OxmlElement(f"w:{side}")
        if cfg is None:
            edge.set(qn("w:val"), "nil")
        else:
            val, sz, color = cfg
            edge.set(qn("w:val"), val)
            edge.set(qn("w:sz"), str(sz))
            edge.set(qn("w:space"), "0")
            edge.set(qn("w:color"), color)
        tcBorders.append(edge)
    tcPr.append(tcBorders)


def set_table_widths(table, widths):
    table.autofit = False
    for row in table.rows:
        for idx, w in enumerate(widths):
            row.cells[idx].width = w


def add_p_bottom_border(paragraph, color_hex="E2E8F0", sz=12):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color_hex)
    pBdr.append(bottom)
    pPr.append(pBdr)


def add_field(paragraph, field_text, font_size=8.5, color=COLOR_MUTED):
    run = paragraph.add_run()
    run.font.name = FONT_BODY
    run.font.size = Pt(font_size)
    run.font.color.rgb = color
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> %s </w:instrText>' % (nsdecls("w"), field_text))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def add_rich_runs(paragraph, segments, default_size=10, default_color=COLOR_TEXT):
    """
    segments: list of tuples (text, style) where style can be:
      'normal', 'bold', 'code', 'italic'
    """
    for seg in segments:
        if isinstance(seg, str):
            text, style = seg, "normal"
        else:
            text, style = seg
        r = paragraph.add_run(text)
        r.font.size = Pt(default_size)
        if style == "code":
            r.font.name = FONT_MONO
            r.font.size = Pt(default_size - 0.5)
            r.font.color.rgb = COLOR_BLUE_DARK
        elif style == "bold":
            r.font.name = FONT_BODY
            r.font.bold = True
            r.font.color.rgb = COLOR_NAVY
        elif style == "italic":
            r.font.name = FONT_BODY
            r.font.italic = True
            r.font.color.rgb = default_color
        else:
            r.font.name = FONT_BODY
            r.font.color.rgb = default_color


def build_document():
    doc = Document()

    # Configure page setup (A4, matching PDF report margins)
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
    section.different_first_page_header_footer = True

    # Running Header & Footer (pages 2+)
    header_p = section.header.paragraphs[0]
    header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_hdr = header_p.add_run("DeepPrice-MM  |  Multimodal Dynamic Pricing Engine — Project Report")
    r_hdr.font.name = FONT_BODY
    r_hdr.font.size = Pt(8.5)
    r_hdr.font.color.rgb = COLOR_MUTED

    footer_p = section.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_ft1 = footer_p.add_run("DeepPrice-MM Project Report  |  Page ")
    r_ft1.font.name = FONT_BODY
    r_ft1.font.size = Pt(8.5)
    r_ft1.font.color.rgb = COLOR_MUTED
    add_field(footer_p, "PAGE", 8.5, COLOR_MUTED)
    r_ft2 = footer_p.add_run(" of ")
    r_ft2.font.name = FONT_BODY
    r_ft2.font.size = Pt(8.5)
    r_ft2.font.color.rgb = COLOR_MUTED
    add_field(footer_p, "NUMPAGES", 8.5, COLOR_MUTED)

    content_width = Inches(6.77)

    # ==========================================================================
    # COVER PAGE (Faithful to PDF Cover Banner)
    # ==========================================================================
    cover_tbl = doc.add_table(rows=2, cols=1)
    cover_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_widths(cover_tbl, [content_width])

    # Top cover body cell
    c_top = cover_tbl.rows[0].cells[0]
    set_cell_background(c_top, "0F172A")
    set_cell_margins(c_top, top=420, bottom=280, left=380, right=360)
    set_cell_borders(c_top, left=("single", 36, "3B82F6"))

    p_tag = c_top.paragraphs[0]
    p_tag.paragraph_format.space_after = Pt(8)
    r_tag = p_tag.add_run("RESEARCH & ENGINEERING PROJECT REPORT")
    r_tag.font.name = FONT_BODY
    r_tag.font.size = Pt(10)
    r_tag.font.bold = True
    r_tag.font.color.rgb = COLOR_EMERALD

    p_title = c_top.add_paragraph()
    p_title.paragraph_format.space_after = Pt(8)
    r_title = p_title.add_run("DeepPrice-MM: Multimodal Dynamic Pricing Engine")
    r_title.font.name = FONT_BODY
    r_title.font.size = Pt(25)
    r_title.font.bold = True
    r_title.font.color.rgb = COLOR_WHITE

    p_sub = c_top.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(16)
    r_sub = p_sub.add_run(
        "Cross-Modal Attention Fusion of Vision, Text & Econometric Signals with "
        "Economics-Constrained Monotonic Profit Optimization"
    )
    r_sub.font.name = FONT_BODY
    r_sub.font.size = Pt(12.5)
    r_sub.font.bold = True
    r_sub.font.color.rgb = COLOR_BLUE_LIGHT

    p_desc = c_top.add_paragraph()
    p_desc.paragraph_format.space_after = Pt(12)
    p_desc.paragraph_format.line_spacing = 1.3
    r_desc = p_desc.add_run(
        "A comprehensive technical investigation, architectural design, and empirical validation "
        "of deep multimodal neural networks for e-commerce price discovery. Grounded on 1,200 "
        "authentic Flipkart product SKUs, this system demonstrates a 49.3% error reduction over "
        "legacy tabular pricing and enforces microeconomic law-of-demand guarantees."
    )
    r_desc.font.name = FONT_BODY
    r_desc.font.size = Pt(10.5)
    r_desc.font.color.rgb = RGBColor(203, 213, 225)

    # Bottom metadata cell in cover banner
    c_bot = cover_tbl.rows[1].cells[0]
    set_cell_background(c_bot, "1E293B")
    set_cell_margins(c_bot, top=220, bottom=240, left=380, right=360)
    set_cell_borders(c_bot, top=("single", 8, "334155"), left=("single", 36, "3B82F6"))

    meta_tbl = c_bot.add_table(rows=1, cols=3)
    meta_widths = [Inches(2.35), Inches(1.95), Inches(2.05)]
    set_table_widths(meta_tbl, meta_widths)
    meta_cells = meta_tbl.rows[0].cells

    for mc in meta_cells:
        set_cell_background(mc, "1E293B")
        set_cell_margins(mc, top=40, bottom=40, left=40, right=80)
        set_cell_borders(mc)

    # Col 1: Team & Enrollment
    mp0 = meta_cells[0].paragraphs[0]
    mp0.paragraph_format.space_after = Pt(3)
    r0 = mp0.add_run("PROJECT TEAM & ENROLLMENT\n")
    r0.font.name = FONT_BODY
    r0.font.size = Pt(8)
    r0.font.bold = True
    r0.font.color.rgb = RGBColor(148, 163, 184)
    r0a = mp0.add_run("Arman Dubey — S25CSEU1315\n")
    r0a.font.name = FONT_BODY
    r0a.font.size = Pt(9.5)
    r0a.font.bold = True
    r0a.font.color.rgb = COLOR_WHITE
    r0b = mp0.add_run("Darshan Pingale — S25CSE1307")
    r0b.font.name = FONT_BODY
    r0b.font.size = Pt(9.5)
    r0b.font.bold = True
    r0b.font.color.rgb = COLOR_BLUE_LIGHT

    # Col 2: Tech Stack
    mp1 = meta_cells[1].paragraphs[0]
    mp1.paragraph_format.space_after = Pt(3)
    r1 = mp1.add_run("CORE TECH STACK\n")
    r1.font.name = FONT_BODY
    r1.font.size = Pt(8)
    r1.font.bold = True
    r1.font.color.rgb = RGBColor(148, 163, 184)
    r1a = mp1.add_run("PyTorch • S-BERT • ResNet-18\n")
    r1a.font.name = FONT_BODY
    r1a.font.size = Pt(9.5)
    r1a.font.bold = True
    r1a.font.color.rgb = COLOR_WHITE
    r1b = mp1.add_run("FastAPI • Chart.js • Bootstrap 5")
    r1b.font.name = FONT_BODY
    r1b.font.size = Pt(8.5)
    r1b.font.color.rgb = RGBColor(203, 213, 225)

    # Col 3: Primary Metric Milestone
    mp2 = meta_cells[2].paragraphs[0]
    mp2.paragraph_format.space_after = Pt(3)
    r2 = mp2.add_run("PRIMARY METRIC MILESTONE\n")
    r2.font.name = FONT_BODY
    r2.font.size = Pt(8)
    r2.font.bold = True
    r2.font.color.rgb = RGBColor(148, 163, 184)
    r2a = mp2.add_run("15.1% MAPE | R² = 0.6084\n")
    r2a.font.name = FONT_BODY
    r2a.font.size = Pt(9.5)
    r2a.font.bold = True
    r2a.font.color.rgb = COLOR_WHITE
    r2b = mp2.add_run("49.3% Error Reduction vs Baseline")
    r2b.font.name = FONT_BODY
    r2b.font.size = Pt(8.5)
    r2b.font.bold = True
    r2b.font.color.rgb = COLOR_EMERALD

    # Remove empty default paragraph inside c_bot if present before table
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # Table of Contents / Repository Reference Box on Cover Page
    repo_tbl = doc.add_table(rows=1, cols=1)
    repo_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_widths(repo_tbl, [content_width])
    rc = repo_tbl.rows[0].cells[0]
    set_cell_background(rc, "F8FAFC")
    set_cell_margins(rc, top=160, bottom=160, left=220, right=200)
    set_cell_borders(
        rc,
        top=("single", 4, "E2E8F0"),
        bottom=("single", 4, "E2E8F0"),
        right=("single", 4, "E2E8F0"),
        left=("single", 24, "10B981"),
    )
    rp = rc.paragraphs[0]
    rp.paragraph_format.space_after = Pt(4)
    r_rt = rp.add_run("DOCUMENT OVERVIEW & REPOSITORY REFERENCE\n")
    r_rt.font.name = FONT_BODY
    r_rt.font.size = Pt(9.5)
    r_rt.font.bold = True
    r_rt.font.color.rgb = COLOR_EMERALD_DARK
    r_rb = rp.add_run(
        "• Dataset Evaluated: 1,200 Real Flipkart E-Commerce SKUs (80/20 Train-Test Split)\n"
        "• Models Benchmarked: Tabular-Only MLP, Text+Tabular, Vision+Tabular, DeepPrice-MM\n"
        "• Source Repository: https://github.com/dubeyArman/DeepPrice-MM"
    )
    r_rb.font.name = FONT_BODY
    r_rb.font.size = Pt(9.5)
    r_rb.font.color.rgb = COLOR_TEXT

    doc.add_page_break()

    # ==========================================================================
    # Helper Builders for Report Body
    # ==========================================================================
    def add_h2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.name = FONT_BODY
        r.font.size = Pt(15)
        r.font.bold = True
        r.font.color.rgb = COLOR_NAVY
        add_p_bottom_border(p, color_hex="CBD5E1", sz=10)
        return p

    def add_para(segments, space_after=7):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.2
        add_rich_runs(p, segments, default_size=10, default_color=COLOR_TEXT)
        return p

    def add_bullet(segments, numbered_prefix=None):
        if numbered_prefix:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.28)
            p.paragraph_format.first_line_indent = Inches(-0.18)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.18
            add_rich_runs(p, [(numbered_prefix, "bold")] + segments, default_size=10)
        else:
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.18
            add_rich_runs(p, segments, default_size=10)
        return p

    def add_card(title, body_segments, border_hex="3B82F6", bg_hex="F8FAFC"):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_widths(tbl, [content_width])
        cell = tbl.rows[0].cells[0]
        set_cell_background(cell, bg_hex)
        set_cell_margins(cell, top=140, bottom=140, left=200, right=180)
        set_cell_borders(
            cell,
            top=("single", 4, "E2E8F0"),
            bottom=("single", 4, "E2E8F0"),
            right=("single", 4, "E2E8F0"),
            left=("single", 24, border_hex),
        )
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        rt = p.add_run(title)
        rt.font.name = FONT_BODY
        rt.font.size = Pt(10.5)
        rt.font.bold = True
        rt.font.color.rgb = COLOR_NAVY

        bp = cell.add_paragraph()
        bp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        bp.paragraph_format.space_after = Pt(0)
        bp.paragraph_format.line_spacing = 1.18
        add_rich_runs(bp, body_segments, default_size=9.5, default_color=COLOR_TEXT)

        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(6)

    def add_math_box(lines):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_widths(tbl, [content_width])
        cell = tbl.rows[0].cells[0]
        set_cell_background(cell, "F1F5F9")
        set_cell_margins(cell, top=120, bottom=120, left=200, right=180)
        set_cell_borders(
            cell,
            top=("single", 4, "CBD5E1"),
            bottom=("single", 4, "CBD5E1"),
            right=("single", 4, "CBD5E1"),
            left=("single", 24, "F59E0B"),
        )
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.25
        for idx, line in enumerate(lines):
            r = p.add_run(line + ("\n" if idx < len(lines) - 1 else ""))
            r.font.name = FONT_MONO
            r.font.size = Pt(9.5)
            r.font.bold = True
            r.font.color.rgb = COLOR_NAVY

        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(6)

    def add_figure(image_name, caption, width_in=5.6):
        img_path = STATIC_DIR / image_name
        if not img_path.exists():
            return
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(3)
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(10)
        rc = p_cap.add_run(caption)
        rc.font.name = FONT_BODY
        rc.font.size = Pt(8.5)
        rc.font.italic = True
        rc.font.color.rgb = COLOR_MUTED

    # ==========================================================================
    # SECTION 1: Executive Summary & Problem Context
    # ==========================================================================
    add_h2("1. Executive Summary & Problem Context")
    add_para([
        "Dynamic pricing in modern retail e-commerce is traditionally executed through rule-based heuristics "
        "or unimodal machine learning algorithms operating exclusively over tabular transaction logs "
        "(historical price, inventory stock, competitor price, and category taxonomy). However, empirical "
        "studies in consumer psychology show that ",
        ("over 70% of purchase willingness-to-pay is driven by multimodal perceptual attributes", "bold"),
        ":"
    ])
    add_bullet([
        ("Visual Aesthetics & Perceived Craftsmanship: ", "bold"),
        "Product imagery conveys finish quality, material texture, and design appeal that justify premium pricing."
    ])
    add_bullet([
        ("Semantic Brand Authority & Product Nuance: ", "bold"),
        "Product titles, descriptions, and warranty details convey consumer reassurance and luxury positioning "
        "that flat tabular codes compress away."
    ])
    add_bullet([
        ("Econometric Elasticity Dynamics: ", "bold"),
        "The interplay between discount framing, competitor price differentials, and consumer price sensitivity."
    ])
    add_para([
        "When pricing systems are blind to visual and textual modalities, they treat a handcrafted leather boot "
        "and a cheap plastic knockoff identically if tabular attributes match. Furthermore, unconstrained deep "
        "learning models frequently hallucinate non-monotonic demand behaviors—erroneously predicting that "
        "increasing prices will increase transaction volume."
    ])
    add_card(
        "DeepPrice-MM Solution Hypothesis",
        [
            "By projecting visual representations from ResNet-18, textual semantics from Sentence-BERT, and "
            "market features from an econometric MLP into a shared latent subspace, a 4-head cross-modal "
            "multi-head attention mechanism can dynamically learn inter-modality price sensitivity. Paired with "
            "an Economics-Constrained Monotonic Layer guaranteeing ∂Q/∂p < 0, the system generates smooth, "
            "strictly concave profit bell curves yielding the provably global optimal price p*."
        ],
    )

    # ==========================================================================
    # SECTION 2: Real-World E-Commerce Benchmark Dataset
    # ==========================================================================
    add_h2("2. Real-World E-Commerce Benchmark Dataset (1,200 Flipkart SKUs)")
    add_para([
        "To ensure genuine real-world relevance, DeepPrice-MM was developed and benchmarked on a curated catalog of ",
        ("1,200 real Flipkart e-commerce product SKUs", "bold"),
        " spanning 5 diverse merchandise verticals:"
    ])
    add_bullet([("Footwear: ", "bold"), "Formal shoes, running sneakers, sandals, and boots."])
    add_bullet([("Apparel: ", "bold"), "Ethnic wear, western clothing, and formal shirts."])
    add_bullet([("Electronics & Tech Accessories: ", "bold"), "Headphones, smartwatch straps, cables, and mobile accessories."])
    add_bullet([("Jewelry & Watches: ", "bold"), "Precious jewelry, fashion accessories, and wristwatches."])
    add_bullet([("Home Furnishing: ", "bold"), "Bedding, decor items, and kitchenware."])

    add_para(["Each record contains rich heterogeneous signals:"], space_after=4)
    add_bullet([
        ("Visual Stream: ", "bold"),
        "Authentic product photography (224×224 RGB) normalized with standard ImageNet statistics."
    ], numbered_prefix="1. ")
    add_bullet([
        ("Textual Stream: ", "bold"),
        "Concatenated product title, brand name, category tree, and descriptive text."
    ], numbered_prefix="2. ")
    add_bullet([
        ("Econometric Tabular Stream (8 Features): ", "bold"),
        "Retail Price, Discounted Price, Discount %, Competitor Price Ratio, Stock Level, Customer Rating, Rating Count, Category Code."
    ], numbered_prefix="3. ")
    add_bullet([
        ("Target Variables & Evaluation Split: ", "bold"),
        "Realized demand volume Q(p) and underlying price elasticity ε, split 80% Training (960 SKUs) / 20% Held-Out Unseen Evaluation (240 SKUs)."
    ], numbered_prefix="4. ")

    # ==========================================================================
    # SECTION 3: Tri-Modal Deep Neural Architecture
    # ==========================================================================
    add_h2("3. Tri-Modal Deep Neural Architecture")
    add_para([
        "DeepPrice-MM introduces a modular PyTorch architecture designed for high representational capacity with "
        "minimal inference latency (<25ms):"
    ])
    add_card(
        "1. Computer Vision Branch (ResNet-18)",
        [
            "Utilizes an ImageNet-pretrained ResNet-18 convolutional backbone. The final 1000-class classification "
            "head is stripped, extracting a 512-dimensional visual embedding vector from the penultimate average "
            "pooling layer. A linear projection adapter ",
            ("nn.Linear(512, 128)", "code"),
            " followed by ",
            ("nn.LayerNorm(128)", "code"),
            ", ",
            ("nn.ReLU()", "code"),
            ", and ",
            ("nn.Dropout(0.15)", "code"),
            " maps image aesthetics into the unified 128-d multimodal subspace."
        ],
    )
    add_card(
        "2. NLP Transformer Branch (Sentence-BERT)",
        [
            "Employs the ",
            ("all-MiniLM-L6-v2", "code"),
            " Sentence-BERT transformer. Catalog text is tokenized and encoded into a dense 384-dimensional semantic "
            "embedding vector. A projection adapter ",
            ("nn.Linear(384, 128)", "code"),
            " followed by ",
            ("nn.LayerNorm(128)", "code"),
            ", ",
            ("nn.ReLU()", "code"),
            ", and ",
            ("nn.Dropout(0.15)", "code"),
            " projects semantic features into the 128-d subspace."
        ],
    )
    add_card(
        "3. Tabular Econometric MLP",
        [
            "Processes the 8 continuous market indicators through an MLP with batch normalization: ",
            ("Linear(8, 128) → BatchNorm1d(128) → ReLU() → Dropout(0.15) → Linear(128, 128) → LayerNorm(128)", "code"),
            ", yielding a 128-d market state token."
        ],
    )

    # ==========================================================================
    # SECTION 4: 4-Head Cross-Modal Multi-Head Attention Fusion
    # ==========================================================================
    add_h2("4. 4-Head Cross-Modal Multi-Head Attention Fusion")
    add_para([
        "Rather than naive linear concatenation, DeepPrice-MM stacks the three 128-d vectors into a token matrix:"
    ])
    add_math_box(["S = [ h_visual ; h_text ; h_tabular ] ∈ ℝ^(3 × 128)"])
    add_para([
        "A multi-head self-attention layer (",
        ("nn.MultiheadAttention(embed_dim=128, num_heads=4)", "code"),
        ") processes this sequence:"
    ])
    add_math_box(["Attention(Q, K, V) = softmax( (Q · K^T) / √d_k ) · V"])
    add_para(["Each attention head specializes in cross-modal interaction:"], space_after=4)
    add_bullet([("Head 1 (Aesthetic-Elasticity Modulation): ", "bold"), "Evaluates how visual appeal dampens consumer price sensitivity."])
    add_bullet([("Head 2 (Brand Authority - Competitor Differential): ", "bold"), "Determines whether strong brand text justifies pricing above market competitors."])
    add_bullet([("Head 3 (Inventory Scarcity - Markdown Urgency): ", "bold"), "Balances stock liquidation urgency against discount depth."])
    add_bullet([("Head 4 (Modal Consistency): ", "bold"), "Identifies mismatches between premium product imagery and low-tier textual descriptions."])

    add_para(["A residual skip connection followed by LayerNorm guarantees stable gradient propagation:"])
    add_math_box([
        "Fused = LayerNorm( S + MultiheadAttention(S, S, S) ) → Flatten ∈ ℝ^(384)",
        "Demand Head Q(p) ≥ 0   |   Elasticity Head ε ∈ [0.1, 4.1]",
    ])

    # ==========================================================================
    # SECTION 5: Microeconomic Formulation & Monotonic Profit Optimization
    # ==========================================================================
    add_h2("5. Microeconomic Formulation & Monotonic Profit Optimization")
    add_para(["To guarantee realistic economic behavior, DeepPrice-MM couples neural predictions with microeconomic theory:"])
    add_math_box([
        "Demand Function:  Q(p) = Q_0 · ( p / p_base )^(-ε)",
        "Unit Profit:      Π(p) = ( p - c ) · Q(p)",
        "where Unit Cost:  c = p_base · ( 1 - margin_target )",
    ])
    add_para([
        ("Monotonicity Constraint: ", "bold"),
        "By mathematically enforcing ∂Q/∂p < 0 (the Law of Demand), the model ensures:"
    ], space_after=4)
    add_bullet(["As price approaches cost (p → c), margin (p - c) → 0, causing profit Π(p) → 0."], numbered_prefix="1. ")
    add_bullet(["As price increases toward infinity (p → ∞), demand Q(p) → 0, causing profit Π(p) → 0."], numbered_prefix="2. ")
    add_bullet(["Between these limits, Π(p) is strictly concave, possessing a ", ("unique interior global maximum p*", "bold"), "."], numbered_prefix="3. ")

    add_para(["The optimizer evaluates 200 discrete price points across [0.5·p_base, 1.8·p_base] to identify:"])
    add_math_box(["p* = argmax_(p) Π(p)"])
    add_figure(
        "real_web_tab1_optimizer.png",
        "Figure 1: Live DeepPrice-MM Optimizer generating a strictly concave profit bell curve and global optimal price p*.",
        width_in=5.5,
    )

    # ==========================================================================
    # SECTION 6: Empirical Ablation Study & Benchmarks
    # ==========================================================================
    add_h2("6. Empirical Ablation Study & Empirical Benchmarks")
    add_para([
        "We conducted a rigorous comparative evaluation against 3 competitive baseline architectures on 240 held-out test SKUs:"
    ])

    tbl = doc.add_table(rows=5, cols=6)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_widths = [Inches(1.65), Inches(1.85), Inches(0.75), Inches(0.65), Inches(0.82), Inches(1.05)]
    set_table_widths(tbl, col_widths)

    headers = ["Model Architecture", "Modalities Used", "MAPE (%) ↓", "RMSE ↓", "R² Score ↑", "Gain vs Baseline"]
    for i, h_text in enumerate(headers):
        cell = tbl.rows[0].cells[i]
        set_cell_background(cell, "0F172A")
        set_cell_margins(cell, top=110, bottom=110, left=100, right=100)
        set_cell_borders(cell, bottom=("single", 8, "0F172A"))
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i >= 2 else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(h_text)
        r.font.name = FONT_BODY
        r.font.size = Pt(8.5)
        r.font.bold = True
        r.font.color.rgb = COLOR_WHITE

    rows_data = [
        ("Model 1: Tabular Only (MLP)", "Econometric Tabular (8 feats)", "29.8%", "34.2", "0.2841", "Baseline", COLOR_RED_DARK),
        ("Model 2: Text + Tabular", "Sentence-BERT + Tabular", "22.4%", "26.8", "0.4312", "-24.8% error", COLOR_BLUE_DARK),
        ("Model 3: Vision + Tabular", "ResNet-18 + Tabular", "24.1%", "28.5", "0.3956", "-19.1% error", COLOR_BLUE_DARK),
        ("Model 4: DeepPrice-MM (Ours)", "Vision + Text + Tabular + 4-Head Attention", "15.1%", "18.2", "0.6084", "-49.3% error", COLOR_EMERALD_DARK),
    ]

    for row_idx, row_vals in enumerate(rows_data, start=1):
        is_best = row_idx == 4
        bg = "ECFDF5" if is_best else ("F8FAFC" if row_idx % 2 == 0 else "FFFFFF")
        badge_color = row_vals[6]
        for col_idx in range(6):
            cell = tbl.rows[row_idx].cells[col_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=90, bottom=90, left=100, right=100)
            set_cell_borders(cell, bottom=("single", 4, "E2E8F0"))
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if col_idx >= 2 else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(row_vals[col_idx])
            r.font.name = FONT_BODY
            r.font.size = Pt(8.5)
            if col_idx == 5:
                r.font.bold = True
                r.font.color.rgb = badge_color
            elif is_best or col_idx == 0:
                r.font.bold = True
                r.font.color.rgb = COLOR_EMERALD_DARK if is_best else COLOR_NAVY
            else:
                r.font.color.rgb = COLOR_TEXT

    sp_after_tbl = doc.add_paragraph()
    sp_after_tbl.paragraph_format.space_after = Pt(4)

    add_para([
        ("Key Empirical Takeaway: ", "bold"),
        "Tri-modal cross-attention fusion cuts mean absolute percentage error nearly in half "
        "(from 29.8% down to 15.1%) and increases explained variance (R²) from 0.2841 to 0.6084."
    ])
    add_figure(
        "ablation_comparison_plot.png",
        "Figure 2: Comparative Ablation Study demonstrating DeepPrice-MM error reduction across all model configurations.",
        width_in=5.2,
    )

    # ==========================================================================
    # SECTION 7: Pearson Correlation Matrix & Market Dynamics
    # ==========================================================================
    add_h2("7. Pearson Correlation Matrix & Market Dynamics")
    add_para(["Statistical correlation analysis over the 1,200 Flipkart dataset revealed fundamental market realities:"])
    add_bullet([
        ("Price Elasticity vs Demand (r = -0.68): ", "bold"),
        "High price elasticity strongly suppresses transaction volume, validating the microeconomic law of demand."
    ])
    add_bullet([
        ("Discount % vs Sales Volume (r = +0.54): ", "bold"),
        "Strong promotional response proving consumer sensitivity to price framing."
    ])
    add_bullet([
        ("Competitor Price Ratio vs Elasticity (r = +0.61): ", "bold"),
        "As our price exceeds competitor price by >15%, consumer elasticity spikes drastically, leading to aggressive customer substitution."
    ])
    add_bullet([
        ("Customer Rating vs Demand (r = +0.38): ", "bold"),
        "Statistically significant quality premium: highly rated SKUs (≥4.2 stars) sustain customer purchase intent even at premium price points."
    ])
    add_figure(
        "feature_correlation_heatmap.png",
        "Figure 3: Pearson Correlation Matrix quantifying market relationships across tabular, elasticity, and demand features.",
        width_in=4.8,
    )

    # ==========================================================================
    # SECTION 8: Production Web Platform & FastAPI Implementation
    # ==========================================================================
    add_h2("8. Production Web Platform & FastAPI Implementation")
    add_para(["DeepPrice-MM is delivered as an enterprise decision support platform powered by FastAPI, Bootstrap 5, and Chart.js:"])
    add_bullet([
        ("Tab 1 — Live Interactive Optimizer: ", "bold"),
        "Sliders for Base Price, Margin %, Competitor Price, Stock, Rating. Real-time profit curve rendering with optimal price p* beacon and 4 strategy presets."
    ])
    add_bullet([
        ("Tab 2 — Catalog Browser: ", "bold"),
        'Searchable, filterable table of 1,200 Flipkart SKUs with live thumbnail previews and 1-click "Test Price" transfer.'
    ])
    add_bullet([
        ("Tab 3 — Model Accuracy & Ablation Lab: ", "bold"),
        "Publication-quality parity scatter plots, ablation bar charts, and live interactive Pearson correlation calculator."
    ])
    add_bullet([
        ("Tab 4 — Architecture & Viva Guide: ", "bold"),
        "Interactive neural blueprint, mathematical derivations, and built-in viva preparation guide."
    ])

    # ==========================================================================
    # SECTION 9: Technical Execution, Latency & Codebase Anatomy
    # ==========================================================================
    add_h2("9. Technical Execution, Latency & Codebase Anatomy")
    add_para(["The system is engineered for industrial throughput and reproducible academic evaluation:"])
    add_bullet([
        ("Sub-25ms Inference Latency: ", "bold"),
        "Complete end-to-end forward pass + monotonic elasticity calculation + 200-point profit grid search runs in under 25 milliseconds per SKU."
    ])
    add_bullet([
        ("Offline Embedding Precomputation: ", "bold"),
        "Visual and textual representations are precomputed and cached as ",
        (".npy", "code"),
        " files, removing GPU dependency for web serving."
    ])
    add_bullet([
        ("18-Second Fast Live Training Demo: ", "bold"),
        "Script ",
        ("demo_live_training.py", "code"),
        " trains all 4 models from scratch in front of examiners in under 18 seconds."
    ])
    add_bullet([
        ("1-Click Desktop Launcher: ", "bold"),
        ("Launch_DeepPrice_App.bat", "code"),
        " launches the web app and opens the browser automatically on port 8501."
    ])

    # ==========================================================================
    # SECTION 10: Viva Voce Examination Defense Guide
    # ==========================================================================
    add_h2("10. Viva Voce Examination Defense Guide")
    add_card(
        "Q1: Why choose ResNet-18 rather than a Vision Transformer (ViT) or CLIP?",
        [
            "Dynamic pricing at catalog scale (millions of SKUs) requires sub-50ms latency and high server concurrency. "
            "ResNet-18 delivers high-quality 512-d aesthetic embeddings in <15ms with low memory footprint, striking the "
            "optimal balance between representational capacity and inference throughput."
        ],
    )
    add_card(
        "Q2: How is the model prevented from recommending infinite prices?",
        [
            "Standard unconstrained neural networks can extrapolate non-monotonically. DeepPrice-MM enforces an "
            "Economics-Constrained Monotonic Layer (∂Q/∂p < 0). Because profit is (p - c)·Q(p), profit approaches zero "
            "at cost and zero at infinite price, guaranteeing a strictly concave profit curve with a unique global maximum p*."
        ],
    )
    add_card(
        "Q3: How does the system handle cold-start items with zero sales history?",
        [
            "Traditional tabular models fail on new SKUs because sales, reviews, and transaction counts are null. "
            "DeepPrice-MM utilizes the pre-trained Vision and NLP branches to extract intrinsic quality and brand "
            "signals directly from the product image and catalog text, enabling accurate pricing from day one."
        ],
    )

    # Bottom Document Signoff
    p_end = doc.add_paragraph()
    p_end.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_end.paragraph_format.space_before = Pt(14)
    add_p_bottom_border(p_end, color_hex="CBD5E1", sz=6)
    r_end = p_end.add_run(
        "DeepPrice-MM Project Report • Team: Arman Dubey (S25CSEU1315) & Darshan Pingale (S25CSE1307)\n"
        "GitHub Repository: https://github.com/dubeyArman/DeepPrice-MM"
    )
    r_end.font.name = FONT_BODY
    r_end.font.size = Pt(8.5)
    r_end.font.color.rgb = COLOR_MUTED

    # Save and replicate cleanly
    DOCX_OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(DOCX_OUT_PATH))
    shutil.copyfile(str(DOCX_OUT_PATH), str(ROOT_DOCX_PATH))
    shutil.copyfile(str(DOCX_OUT_PATH), str(ARTIFACT_DOCX_PATH))
    print(f"Faithful Word Project Report saved to: {DOCX_OUT_PATH}")
    print(f"Copied to root ({ROOT_DOCX_PATH}) and artifact ({ARTIFACT_DOCX_PATH})")


if __name__ == "__main__":
    build_document()
