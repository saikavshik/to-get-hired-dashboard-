"""
Dexian Market Research & Profile Match Report - PDF Generator
For: V. Sai Kavshik | June 2026
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm, cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.platypus.flowables import HRFlowable
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ─── Output path ───────────────────────────────────────────────────────────────
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(OUT_DIR, "Dexian_Market_Research_VSaiKavshik.pdf")

# ─── Colours ───────────────────────────────────────────────────────────────────
DARK_NAVY   = colors.HexColor("#0D1B2A")
BRAND_BLUE  = colors.HexColor("#1A56DB")
ACCENT_GOLD = colors.HexColor("#F5A623")
MID_GREY    = colors.HexColor("#4A5568")
LIGHT_GREY  = colors.HexColor("#F7FAFC")
TABLE_HEAD  = colors.HexColor("#1A56DB")
TABLE_ALT   = colors.HexColor("#EBF4FF")
GREEN       = colors.HexColor("#276749")
RED_LIGHT   = colors.HexColor("#C53030")
AMBER       = colors.HexColor("#B7791F")
DIVIDER     = colors.HexColor("#CBD5E0")
WHITE       = colors.white
BLACK       = colors.black

W, H = A4  # 595.27, 841.89 pts
MARGIN = 22 * mm

# ─── Styles ────────────────────────────────────────────────────────────────────
base = getSampleStyleSheet()

def S(name, **kwargs):
    return ParagraphStyle(name, **kwargs)

cover_title = S("cover_title",
    fontName="Helvetica-Bold", fontSize=28, textColor=WHITE,
    leading=34, spaceAfter=6, alignment=TA_LEFT)

cover_sub = S("cover_sub",
    fontName="Helvetica", fontSize=13, textColor=colors.HexColor("#BEE3F8"),
    leading=18, spaceAfter=4, alignment=TA_LEFT)

cover_meta = S("cover_meta",
    fontName="Helvetica", fontSize=10, textColor=colors.HexColor("#90CDF4"),
    leading=14, alignment=TA_LEFT)

h1 = S("H1",
    fontName="Helvetica-Bold", fontSize=16, textColor=BRAND_BLUE,
    spaceBefore=14, spaceAfter=4, leading=20,
    borderPad=0)

h2 = S("H2",
    fontName="Helvetica-Bold", fontSize=12, textColor=DARK_NAVY,
    spaceBefore=10, spaceAfter=3, leading=16)

h3 = S("H3",
    fontName="Helvetica-BoldOblique", fontSize=10, textColor=MID_GREY,
    spaceBefore=6, spaceAfter=2, leading=13)

body = S("Body",
    fontName="Helvetica", fontSize=9, textColor=colors.HexColor("#2D3748"),
    leading=14, spaceAfter=4, alignment=TA_JUSTIFY)

body_sm = S("BodySm",
    fontName="Helvetica", fontSize=8, textColor=MID_GREY,
    leading=12, spaceAfter=2)

bullet = S("Bullet",
    fontName="Helvetica", fontSize=9, textColor=colors.HexColor("#2D3748"),
    leading=13, spaceAfter=2, leftIndent=12,
    bulletIndent=4, bulletText="-")

bold_body = S("BoldBody",
    fontName="Helvetica-Bold", fontSize=9, textColor=DARK_NAVY,
    leading=14, spaceAfter=4)

caption = S("Caption",
    fontName="Helvetica-Oblique", fontSize=8, textColor=MID_GREY,
    leading=11, spaceAfter=2, alignment=TA_CENTER)

label_green  = S("LG", fontName="Helvetica-Bold", fontSize=8, textColor=GREEN,  leading=11)
label_amber  = S("LA", fontName="Helvetica-Bold", fontSize=8, textColor=AMBER,  leading=11)
label_red    = S("LR", fontName="Helvetica-Bold", fontSize=8, textColor=RED_LIGHT, leading=11)
cell_body    = S("CB", fontName="Helvetica", fontSize=8, textColor=colors.HexColor("#2D3748"), leading=11)
cell_bold    = S("CBB", fontName="Helvetica-Bold", fontSize=8, textColor=DARK_NAVY, leading=11)
th_style     = S("TH", fontName="Helvetica-Bold", fontSize=8, textColor=WHITE, leading=11, alignment=TA_CENTER)
th_left      = S("THL", fontName="Helvetica-Bold", fontSize=8, textColor=WHITE, leading=11)

footer_s = S("Footer",
    fontName="Helvetica", fontSize=7, textColor=MID_GREY, leading=10, alignment=TA_CENTER)

# ─── Table helpers ─────────────────────────────────────────────────────────────
def base_table_style(col_count):
    return TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0),   TABLE_HEAD),
        ("TEXTCOLOR",     (0, 0), (-1, 0),   WHITE),
        ("FONTNAME",      (0, 0), (-1, 0),   "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1),  8),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1),  [WHITE, TABLE_ALT]),
        ("GRID",          (0, 0), (-1, -1),  0.3, colors.HexColor("#CBD5E0")),
        ("VALIGN",        (0, 0), (-1, -1),  "TOP"),
        ("TOPPADDING",    (0, 0), (-1, -1),  4),
        ("BOTTOMPADDING", (0, 0), (-1, -1),  4),
        ("LEFTPADDING",   (0, 0), (-1, -1),  5),
        ("RIGHTPADDING",  (0, 0), (-1, -1),  5),
    ])

def hr():
    return HRFlowable(width="100%", thickness=0.5, color=DIVIDER, spaceAfter=6, spaceBefore=4)

def section_divider(label=""):
    items = []
    items.append(Spacer(1, 8))
    items.append(HRFlowable(width="100%", thickness=1.5, color=BRAND_BLUE,
                             spaceAfter=0, spaceBefore=0))
    items.append(Spacer(1, 2))
    return items

def p(text, style=None):
    if style is None:
        style = body
    return Paragraph(text, style)

def pb():
    return Spacer(1, 8)

# ─── Page template ─────────────────────────────────────────────────────────────
def on_page(canvas, doc):
    canvas.saveState()
    # Footer bar
    canvas.setFillColor(colors.HexColor("#EBF4FF"))
    canvas.rect(0, 0, W, 18, fill=1, stroke=0)
    canvas.setFillColor(MID_GREY)
    canvas.setFont("Helvetica", 7)
    canvas.drawString(MARGIN, 6, "Dexian Market Research & Profile Match Report | V. Sai Kavshik | June 2026 | Confidential")
    canvas.drawRightString(W - MARGIN, 6, f"Page {doc.page}")
    # Top accent line
    canvas.setFillColor(BRAND_BLUE)
    canvas.rect(0, H - 4, W, 4, fill=1, stroke=0)
    canvas.restoreState()

# ─── Build document ────────────────────────────────────────────────────────────
doc = SimpleDocTemplate(
    OUT_PATH,
    pagesize=A4,
    leftMargin=MARGIN, rightMargin=MARGIN,
    topMargin=MARGIN + 4, bottomMargin=MARGIN,
    title="Dexian Market Research & Profile Match - V. Sai Kavshik",
    author="V. Sai Kavshik",
)

story = []

# ══════════════════════════════════════════════════════════════════════════════
# COVER PAGE
# ══════════════════════════════════════════════════════════════════════════════
from reportlab.platypus import Frame
from reportlab.platypus.flowables import Flowable

class CoverBlock(Flowable):
    def __init__(self, w, h):
        Flowable.__init__(self)
        self.width  = w
        self.height = h

    def draw(self):
        c = self.canv
        # Background gradient simulation via layered rects
        c.setFillColor(DARK_NAVY)
        c.rect(0, 0, self.width, self.height, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#112240"))
        c.rect(0, self.height * 0.5, self.width, self.height * 0.5, fill=1, stroke=0)
        # Gold accent bar left
        c.setFillColor(ACCENT_GOLD)
        c.rect(0, 0, 5, self.height, fill=1, stroke=0)
        # Blue accent top strip
        c.setFillColor(BRAND_BLUE)
        c.rect(0, self.height - 6, self.width, 6, fill=1, stroke=0)
        # Brand watermark (large faint text)
        c.saveState()
        c.setFillColor(colors.HexColor("#1A2E4A"))
        c.setFont("Helvetica-Bold", 90)
        c.rotate(0)
        c.drawString(20, 30, "DEXIAN")
        c.restoreState()
        # Report title
        c.setFillColor(WHITE)
        c.setFont("Helvetica-Bold", 26)
        c.drawString(20, self.height - 80, "DEXIAN")
        c.setFillColor(ACCENT_GOLD)
        c.setFont("Helvetica-Bold", 26)
        c.drawString(115, self.height - 80, "DECODED")
        # Subtitle
        c.setFillColor(colors.HexColor("#BEE3F8"))
        c.setFont("Helvetica", 12)
        c.drawString(20, self.height - 104, "Complete Market Research & Profile Match Report")
        # Divider line
        c.setStrokeColor(ACCENT_GOLD)
        c.setLineWidth(1.5)
        c.line(20, self.height - 116, self.width - 20, self.height - 116)
        # Metadata block
        meta = [
            ("Prepared For:", "V. Sai Kavshik"),
            ("Company:",      "QD & Co"),
            ("Target:",       "Dexian India Technologies Private Limited"),
            ("Date:",         "June 10, 2026"),
            ("Classification:", "Confidential - Career Intelligence"),
        ]
        y = self.height - 140
        for label, value in meta:
            c.setFillColor(colors.HexColor("#90CDF4"))
            c.setFont("Helvetica", 9)
            c.drawString(20, y, label)
            c.setFillColor(WHITE)
            c.setFont("Helvetica-Bold", 9)
            c.drawString(130, y, value)
            y -= 16
        # Stats strip at bottom
        stats = [
            ("$1.3B", "Annual Revenue"),
            ("12,000+", "Global Employees"),
            ("70+", "Locations"),
            ("250+", "Fortune 500 Clients"),
            ("30 yrs", "Company Age"),
        ]
        strip_y = 80
        c.setFillColor(colors.HexColor("#1A2E4A"))
        c.rect(0, strip_y - 20, self.width, 70, fill=1, stroke=0)
        col_w = self.width / len(stats)
        for i, (val, lbl) in enumerate(stats):
            x = i * col_w + col_w / 2
            c.setFillColor(ACCENT_GOLD)
            c.setFont("Helvetica-Bold", 16)
            c.drawCentredString(x, strip_y + 28, val)
            c.setFillColor(colors.HexColor("#90CDF4"))
            c.setFont("Helvetica", 7)
            c.drawCentredString(x, strip_y + 14, lbl)
        # Footer note
        c.setFillColor(colors.HexColor("#4A6FA5"))
        c.setFont("Helvetica-Oblique", 7)
        c.drawString(20, 16, "Sources: dexian.com | india.dexian.com | Tofler (MCA) | AmbitionBox | Glassdoor | Naukri | Indeed | Scribd | Firecrawl live crawl - June 2026")

cover = CoverBlock(W - 2 * MARGIN, H - 2 * MARGIN - 20)
story.append(cover)
story.append(PageBreak())


# ══════════════════════════════════════════════════════════════════════════════
# PART 1: COMPANY OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
story += section_divider()
story.append(p("PART 1 — COMPANY OVERVIEW", h1))
story.append(p(
    "Dexian is a <b>$1.3 billion IT staffing and workforce solutions company</b> headquartered in "
    "<b>McLean, Virginia, USA</b>. It is the 8th largest IT staffing firm in the United States and "
    "the <b>2nd largest minority-owned staffing company</b> in the country. Dexian was formed in "
    "<b>2023</b> through the merger of <b>DISYS (Digital Intelligence Systems LLC)</b> and "
    "<b>Signature Consultants</b>, bringing together two legacy IT staffing brands under a unified "
    "identity. The brand name 'Dexian' represents the philosophy of <i>dexterity at scale.</i>", body))
story.append(pb())

overview_data = [
    [p("Parameter", th_left), p("Detail", th_left)],
    [p("Legal Name (US)", cell_bold), p("Dexian, LLC", cell_body)],
    [p("Headquarters", cell_bold), p("McLean, Virginia, USA", cell_body)],
    [p("Revenue", cell_bold), p("$1.3 Billion USD", cell_body)],
    [p("Employees", cell_bold), p("12,000+ globally", cell_body)],
    [p("Locations", cell_bold), p("70+ worldwide", cell_body)],
    [p("Fortune 500 Clients", cell_bold), p("250+ (India count)", cell_body)],
    [p("US Staffing Rank", cell_bold), p("8th largest IT staffing firm", cell_body)],
    [p("Minority Status", cell_bold), p("2nd largest minority-owned staffing company in the US", cell_body)],
    [p("Parent Brand Launch", cell_bold), p("2023 (from DISYS + Signature Consultants merger)", cell_body)],
    [p("India Entity", cell_bold), p("Dexian India Technologies Private Limited", cell_body)],
    [p("India Offices", cell_bold), p("Chennai (HQ), Noida, Bangalore, Pune, Mumbai", cell_body)],
    [p("India Founded", cell_bold), p("August 10, 2011", cell_body)],
    [p("India Revenue (FY2025)", cell_bold), p("Rs. 150-200 Crores (est.)", cell_body)],
    [p("Website", cell_bold), p("dexian.com | india.dexian.com", cell_body)],
]

t = Table(overview_data, colWidths=[50*mm, 105*mm])
t.setStyle(base_table_style(2))
story.append(t)
story.append(pb())

story.append(p("What Dexian Does", h2))
story.append(p("Dexian operates across three primary service lines:", body))
for item in [
    "<b>Talent/Staffing Solutions:</b> Placing IT and professional consultants into Fortune 500 and government client environments on contract or permanent basis. This is the core revenue engine.",
    "<b>Technology Solutions / IT Consulting:</b> Application Development, Cloud Transformation, Cognitive Computing (AI/ML), Cybersecurity, Data & Analytics, COTS, Governance Risk & Compliance (GRC).",
    "<b>Global Capability Centers (GCCs):</b> Setting up India-based offshore capability centers for international corporations. One of the fastest-growing service lines in India.",
]:
    story.append(p(item, bullet))
story.append(pb())
story.append(p(
    "<b>India-Specific Differentiator:</b> Dexian India has uniquely carved out an <b>AgriTech vertical</b> — "
    "publishing the 'Dexian AgriTech Pulse' newsletter, building AgriFinance CRM solutions, and positioning "
    "itself as a technology partner for India's agricultural finance sector. This is unusual for a global IT "
    "staffing firm and signals entrepreneurial thinking in the India leadership.", body))


# ══════════════════════════════════════════════════════════════════════════════
# PART 2: JANMA KUNDALI — FULL BIRTH & GROWTH TIMELINE
# ══════════════════════════════════════════════════════════════════════════════
story.append(PageBreak())
story += section_divider()
story.append(p("PART 2 — JANMA KUNDALI (COMPLETE COMPANY BIRTH CHART)", h1))
story.append(p(
    "Dexian did not start as a corporation. It started as a <b>side hustle</b> by a Bangladeshi-American "
    "engineer who was simultaneously consulting for Northrop Grumman and managing technology at Mobil Oil. "
    "That side hustle became a $1.3 billion company in 30 years.", body))
story.append(pb())

timeline_data = [
    [p("Year", th_style), p("Event", th_left)],
    [p("1994", cell_bold), p("Mahfuz Ahmed founds DISYS (Digital Intelligence Systems LLC) as a side venture while at Northrop Grumman and Mobil Oil Corporation, McLean, Virginia.", cell_body)],
    [p("1999", cell_bold), p("Maruf Ahmed (Mahfuz's brother) co-founds SIS Inc. SIS merges with DISYS the same year. Maruf joins DISYS as a core leader.", cell_body)],
    [p("2000s", cell_bold), p("DISYS grows 38% annually for 10+ consecutive years. Becomes a recognized IT staffing powerhouse in the Washington DC corridor and beyond.", cell_body)],
    [p("Aug 2011", cell_bold), p("DISYS India Technologies Private Limited incorporated in Chennai, Tamil Nadu (CIN: U72900TN2011FTC134401). Kumar Rajagopalan builds India ops from zero.", cell_body)],
    [p("2019", cell_bold), p("Lydia Wilson joins as first female executive from Signature Consultants. Cross-pollination begins between the two companies ahead of the merger.", cell_body)],
    [p("2021", cell_bold), p("DISYS acquires Signature Consultants (founded by Dr. Jay Cohen, Florida-based). Combined entity: ~12,000 employees, 70+ locations. One of the top 10 IT staffing firms in the US. Carlyle Group backs the transaction.", cell_body)],
    [p("2021", cell_bold), p("Dexian India Services Private Limited incorporated (CIN: U74999TN2021FTC174520) as second India entity.", cell_body)],
    [p("2023", cell_bold), p("The DEXIAN brand is officially launched. DISYS + Signature Consultants + other acquired companies unified under 'Dexian' identity. Revenue: $1.3B. Rank: 8th largest US IT staffing firm.", cell_body)],
    [p("2024", cell_bold), p("Mahfuz Ahmed transitions from CEO to non-executive Chairman of the Board. Maruf Ahmed elevated to CEO. Leadership generation shift.", cell_body)],
    [p("2025-26", cell_bold), p("India entity revenue grows 32% YoY. Dexian India launches AgriTech vertical, GCC practice, and AI-transformation consulting. Active hiring across Bangalore, Hyderabad, Mumbai, Chennai.", cell_body)],
]

t2 = Table(timeline_data, colWidths=[22*mm, 133*mm])
t2.setStyle(base_table_style(2))
story.append(t2)


# ══════════════════════════════════════════════════════════════════════════════
# PART 3: COMPANY REGISTRATION — LEGAL DETAILS
# ══════════════════════════════════════════════════════════════════════════════
story.append(PageBreak())
story += section_divider()
story.append(p("PART 3 — COMPANY REGISTRATION (INDIA LEGAL KUNDALI)", h1))
story.append(p(
    "Dexian operates two registered entities in India under the Ministry of Corporate Affairs (MCA). "
    "The primary operating entity is Dexian India Technologies Private Limited.", body))
story.append(pb())

reg_data = [
    [p("Field", th_left), p("Detail", th_left)],
    [p("Legal Name", cell_bold), p("Dexian India Technologies Private Limited", cell_body)],
    [p("CIN", cell_bold), p("U72900TN2011FTC134401", cell_body)],
    [p("Registration Number", cell_bold), p("134401", cell_body)],
    [p("ROC", cell_bold), p("Registrar of Companies, Chennai", cell_body)],
    [p("Date of Incorporation", cell_bold), p("10 August 2011", cell_body)],
    [p("Company Type", cell_bold), p("Private Company — Subsidiary of Foreign Company", cell_body)],
    [p("Status", cell_bold), p("ACTIVE", cell_body)],
    [p("Registered Address", cell_bold), p("Ground Floor, Neville Towers, Module 3 & 5, Ramanujan IT City, Rajiv Gandhi Salai, Chennai, Tamil Nadu - 600113", cell_body)],
    [p("Authorized Share Capital", cell_bold), p("Rs. 10.00 Lacs", cell_body)],
    [p("Paid-Up Capital", cell_bold), p("Rs. 8.46 Lacs", cell_body)],
    [p("Revenue (FY2024)", cell_bold), p("Rs. 100-500 Crores (operating range)", cell_body)],
    [p("Revenue (FY2025 est.)", cell_bold), p("Rs. 150-200 Crores", cell_body)],
    [p("Revenue Growth YoY", cell_bold), p("+32.09% (FY2025)", cell_body)],
    [p("EBITDA Growth YoY", cell_bold), p("+23.6% / +13.81% (FY2024/25)", cell_body)],
    [p("Last AGM", cell_bold), p("09 September 2025", cell_body)],
    [p("Industry Classification", cell_bold), p("Computer Related Services - IT Consulting, Contract Staffing, Other IT Support", cell_body)],
    [p("Listed Directors (MCA)", cell_bold), p("Kumar Rajagopalan, Mahfuz Ahmed (+ others, gated)", cell_body)],
    [p("ISO Certifications", cell_bold), p("9001:2015 | 27001:2022 | 27701:2019 | 22301:2019 | 20000-1:2018 | 27017:2015 | 27018:2019", cell_body)],
    [p("CMMI Level", cell_bold), p("Maturity Level 5 (Svc 2.0) - Highest Possible", cell_body)],
    [p("Second India Entity", cell_bold), p("Dexian India Services Pvt Ltd | CIN: U74999TN2021FTC174520", cell_body)],
]

t3 = Table(reg_data, colWidths=[50*mm, 105*mm])
t3.setStyle(base_table_style(2))
story.append(t3)


# ══════════════════════════════════════════════════════════════════════════════
# PART 4: DIRECTORS & LEADERSHIP
# ══════════════════════════════════════════════════════════════════════════════
story.append(PageBreak())
story += section_divider()
story.append(p("PART 4 — DIRECTORS & LEADERSHIP PROFILES", h1))

story.append(p("Global Leadership — Dexian LLC (US)", h2))

global_lead = [
    [p("Name", th_left), p("Role", th_left), p("Background", th_left)],
    [p("Mahfuz Ahmed", cell_bold),
     p("Chairman of the Board", cell_body),
     p("Founded DISYS 1994 at Northrop Grumman/Mobil Oil. EY Entrepreneur of the Year (DC Region). YPO member. GMU Distinguished Alumni. WBJ 40 Under 40. Staffing Industry Top 100.", cell_body)],
    [p("Maruf Ahmed", cell_bold),
     p("CEO", cell_body),
     p("Co-founded SIS Inc. (merged DISYS 1999). BS Eng + MS EE, George Mason Univ. Started at IBM then Mobil Oil. Smart CXO Awards. Staffing 100 Most Influential. GMU Distinguished Alumni.", cell_body)],
    [p("Firas Al-Hindi", cell_bold),
     p("Chief Administrative Officer", cell_body),
     p("Joined 2012. 25+ years tech leadership. Former: Intelsat, DDC Advocacy, ANHAM, Verdi Consulting. MS Electrical Engineering.", cell_body)],
    [p("Alex Baldwin", cell_bold),
     p("Chief Legal Officer", cell_body),
     p("Former EVP/General Counsel at HealthCentral Network. Former Junior Partner at WilmerHale (M&A, VC, IPOs).", cell_body)],
    [p("Christopher Conover", cell_bold),
     p("CFO", cell_body),
     p("Chief Financial Officer for Dexian global operations.", cell_body)],
    [p("Lydia Wilson", cell_bold),
     p("Chief People Officer", cell_body),
     p("Joined 2019 from Signature Consultants. 30+ years experience. Sociology & Psychology (Whitman College). Executive studies, INSEAD. SIA Top 100 Women in Staffing.", cell_body)],
    [p("Tara Winn", cell_bold),
     p("COO", cell_body),
     p("With Dexian since 2009. SIA Global 150 list (twice). Strategic advisor to CEO. Leads policy, performance, and change management.", cell_body)],
    [p("Kumar Rajagopalan", cell_bold),
     p("VP Strategic Initiatives & Country Head India", cell_body),
     p("Chartered Accountant + tech certifications. 30+ years IT & Finance. Built Dexian India from zero. Architected Dexian Financial Model, ERP implementations, M&As.", cell_body)],
]

t4 = Table(global_lead, colWidths=[35*mm, 35*mm, 85*mm])
t4.setStyle(base_table_style(3))
story.append(t4)
story.append(pb())

story.append(p("India Leadership — Dexian India Technologies (Based in India)", h2))

india_lead = [
    [p("Name", th_left), p("Role", th_left), p("Base", th_left)],
    [p("Kumar Rajagopalan", cell_bold), p("VP, Country Head India", cell_body), p("Chennai", cell_body)],
    [p("Sumeet Pankajakshan", cell_bold), p("VP, Head Global Centralized Recruiting", cell_body), p("Mumbai", cell_body)],
    [p("Abhijeet Maitra", cell_bold), p("VP, Delivery - Offshore Recruiting (US/APAC/Europe)", cell_body), p("India", cell_body)],
    [p("Paramjeet Ajmani", cell_bold), p("VP, Operations - Centralized Recruiting", cell_body), p("India", cell_body)],
    [p("Venkat Lakshminarasimha", cell_bold), p("Exec Director, Solutions & Sales - India & Middle East", cell_body), p("India", cell_body)],
    [p("Vishal Chaudhary", cell_bold), p("Exec Director, Consulting & Sales - India & Middle East", cell_body), p("India", cell_body)],
]

t5 = Table(india_lead, colWidths=[50*mm, 75*mm, 30*mm])
t5.setStyle(base_table_style(3))
story.append(t5)


# ══════════════════════════════════════════════════════════════════════════════
# PART 5: MARKET POSITION & CULTURE
# ══════════════════════════════════════════════════════════════════════════════
story.append(PageBreak())
story += section_divider()
story.append(p("PART 5 — MARKET POSITION & WORK CULTURE", h1))

story.append(p("Competitive Position", h2))
mkt_data = [
    [p("Metric", th_left), p("Data", th_left)],
    [p("US IT Staffing Rank", cell_bold), p("8th largest", cell_body)],
    [p("Minority-Owned Staffing Rank", cell_bold), p("2nd largest in the US", cell_body)],
    [p("Revenue Growth (DISYS historical)", cell_bold), p("38% annually over 10+ years", cell_body)],
    [p("India Revenue Growth (YoY)", cell_bold), p("+32.09%", cell_body)],
    [p("CMMI Level", cell_bold), p("Level 5 (top <1% of IT companies in India)", cell_body)],
    [p("Fortune 500 Client Relationships", cell_bold), p("250+ (India)", cell_body)],
    [p("Glassdoor Overall Rating", cell_bold), p("3.9 / 5 (702 reviews globally)", cell_body)],
    [p("Glassdoor India Rating", cell_bold), p("3.8 / 5", cell_body)],
    [p("Employee Recommendation Rate", cell_bold), p("78% would recommend to a friend", cell_body)],
    [p("Work-Life Balance Rating", cell_bold), p("3.9 / 5", cell_body)],
]

t6 = Table(mkt_data, colWidths=[75*mm, 80*mm])
t6.setStyle(base_table_style(2))
story.append(t6)
story.append(pb())

story.append(p("Employee Culture Summary (from Glassdoor & AmbitionBox)", h2))
for pro in [
    "<b>Pro:</b> Excellent for freshers and early-career professionals - strong learning culture",
    "<b>Pro:</b> Supportive and approachable management in India offices",
    "<b>Pro:</b> Good exposure to Fortune 500 clients and US IT market",
    "<b>Pro:</b> Strong diversity commitments (67% ethnic diversity, 47% female workforce)",
    "<b>Pro:</b> Comprehensive benefits (medical, GPA, GTLI, D-Connect wellness)",
    "<b>Con:</b> Salary increments for experienced employees reportedly lag contributions",
    "<b>Con:</b> New hires sometimes earn more than existing employees (compression issue)",
    "<b>Con:</b> Unlimited PTO policy is considered misleading and hard to use",
    "<b>Con:</b> Most meaningful India-side work runs on US time zones (night shift culture)",
]:
    story.append(p(pro, bullet))


# ══════════════════════════════════════════════════════════════════════════════
# PART 6: JOB OPENINGS & CTC
# ══════════════════════════════════════════════════════════════════════════════
story.append(PageBreak())
story += section_divider()
story.append(p("PART 6 — CURRENT JOB OPENINGS & CTC DATA", h1))

story.append(p("Live Openings on india.dexian.com (Scraped June 10, 2026)", h2))

jobs_live = [
    [p("Job Title", th_left), p("Type", th_style), p("Location", th_style), p("Posted", th_style)],
    [p("IT Business Development Executive - Lead Generation", cell_bold),
     p("Remote / WFH\n(US Shift)", cell_body),
     p("India (Remote)", cell_body),
     p("1 day ago", cell_body)],
    [p("Data Engineer", cell_bold),
     p("On-site", cell_body),
     p("Chennai, TN", cell_body),
     p("1 day ago", cell_body)],
    [p("Senior Java Developer", cell_bold),
     p("Work from Office", cell_body),
     p("Chennai, TN", cell_body),
     p("4 months ago", cell_body)],
    [p("Oracle EPM Techno-Functional Consultant", cell_bold),
     p("Work from Office", cell_body),
     p("Chennai, TN", cell_body),
     p("4 months ago", cell_body)],
    [p("Oracle EPM EPBCS Consultant", cell_bold),
     p("Work from Office", cell_body),
     p("Chennai, TN", cell_body),
     p("7 months ago", cell_body)],
]

t7 = Table(jobs_live, colWidths=[65*mm, 30*mm, 30*mm, 30*mm])
t7.setStyle(base_table_style(4))
story.append(t7)
story.append(pb())

story.append(p("Additional Active Openings (Naukri + Instagram + Scribd, June 2026)", h2))

jobs_other = [
    [p("Role", th_left), p("Locations", th_left), p("Source / Notes", th_left)],
    [p("Business Development Executive", cell_bold),
     p("Kolkata, Mumbai, Delhi, Hyderabad, Pune, Chennai, Bengaluru", cell_body),
     p("Naukri - multi-city, active", cell_body)],
    [p("Service Desk L1/L2", cell_bold),
     p("Hyderabad, Bangalore", cell_body),
     p("Naukri - technical support", cell_body)],
    [p("Associate Sales (MBA Freshers 2025/2026)", cell_bold),
     p("India", cell_body),
     p("Scribd JD - sales, client interaction, lead gen for MBA batch", cell_body)],
    [p("Data Analyst (Freshers - ~10 openings)", cell_bold),
     p("India", cell_body),
     p("Instagram post - salary range 6.4-23 LPA mentioned", cell_body)],
    [p("Content Writer", cell_bold),
     p("Chennai (possibly filled)", cell_body),
     p("Previously listed on site - now 404", cell_body)],
]

t8 = Table(jobs_other, colWidths=[55*mm, 55*mm, 45*mm])
t8.setStyle(base_table_style(3))
story.append(t8)
story.append(pb())

story.append(p("IT Business Development Executive — Role Details (Live Opening)", h2))
story.append(p("This is the most recently posted role (June 9, 2026) and the most relevant to a B2B sales profile:", body))
bde_details = [
    [p("Field", th_left), p("Detail", th_left)],
    [p("Full Title", cell_bold), p("IT Business Development Executive - Lead Generation", cell_body)],
    [p("Location", cell_bold), p("Remote / WFH | India-based, US Shift timing", cell_body)],
    [p("Shift", cell_bold), p("US Shift (approximately 6:30 PM - 3:30 AM IST)", cell_body)],
    [p("Requirement 1", cell_bold), p("3+ years in B2B Lead Generation", cell_body)],
    [p("Requirement 2", cell_bold), p("Experience engaging US-based IT decision-makers", cell_body)],
    [p("Requirement 3", cell_bold), p("Strong cold calling, email outreach & appointment setting", cell_body)],
    [p("Requirement 4", cell_bold), p("IT Services background required", cell_body)],
    [p("Estimated CTC", cell_bold), p("Rs. 4.5 - 7 LPA fixed + variable commission (uncapped)", cell_body)],
]
t9 = Table(bde_details, colWidths=[45*mm, 110*mm])
t9.setStyle(base_table_style(2))
story.append(t9)


# ══════════════════════════════════════════════════════════════════════════════
# PART 7: SALARY DATA
# ══════════════════════════════════════════════════════════════════════════════
story.append(PageBreak())
story += section_divider()
story.append(p("PART 7 — COMPLETE SALARY DATA (DEXIAN INDIA)", h1))
story.append(p("Data compiled from AmbitionBox (735 salary reports), Indeed India, Instagram hiring posts, and Glassdoor as of June 2026.", body_sm))
story.append(pb())

salary_data = [
    [p("Role", th_left), p("Experience Band", th_style), p("Salary Range (India)", th_style)],
    [p("Talent Specialist (Fresher)", cell_bold), p("0-1 yr", cell_body), p("Rs. 4.0 - 4.4 LPA", cell_body)],
    [p("Talent Acquisition Specialist (Fresher)", cell_bold), p("0-2 yrs", cell_body), p("Rs. 3.7 - 5.0 LPA", cell_body)],
    [p("Process Associate", cell_bold), p("2-4 yrs", cell_body), p("Rs. 5.3 - 6.4 LPA", cell_body)],
    [p("Associate Software Engineer", cell_bold), p("0-2 yrs", cell_body), p("Rs. 5.3 - 6.1 LPA", cell_body)],
    [p("Technical Recruiter", cell_bold), p("1-3 yrs", cell_body), p("Rs. 5.5 - 6.6 LPA", cell_body)],
    [p("Business Development Executive", cell_bold), p("Fresher-2 yrs", cell_body), p("~Rs. 3.6 LPA fixed (+variable)", cell_body)],
    [p("Software Engineer", cell_bold), p("1-5 yrs", cell_body), p("Rs. 7.1 - 10.0 LPA", cell_body)],
    [p("Senior Software Engineer", cell_bold), p("3-6 yrs", cell_body), p("Rs. 11.8 - 14.4 LPA", cell_body)],
    [p("Associate Software Engineering Lead", cell_bold), p("Senior track", cell_body), p("Rs. 11.6 - 15.4 LPA", cell_body)],
    [p("Technical Lead", cell_bold), p("4-10 yrs", cell_body), p("Rs. 15.4 - 20.1 LPA", cell_body)],
    [p("IT BDE (Lead Gen, US Shift)", cell_bold), p("3+ yrs B2B", cell_body), p("Rs. 4.5 - 7 LPA fixed + uncapped commission", cell_body)],
    [p("Associate Sales (MBA Freshers)", cell_bold), p("0 yrs (2025/26 batch)", cell_body), p("Rs. 3.5 - 5 LPA + variable (est. OTE: 5-8 LPA)", cell_body)],
    [p("Consultant Positions (active, May 2026)", cell_bold), p("Varies", cell_body), p("Rs. 6.4 - 23 LPA (from Instagram post)", cell_body)],
    [p("Mid-Senior/Experienced (6figr.com)", cell_bold), p("5+ yrs", cell_body), p("Rs. 20.5 - 32.6 LPA (average Rs. 24.8 LPA)", cell_body)],
]

t10 = Table(salary_data, colWidths=[65*mm, 35*mm, 55*mm])
t10.setStyle(base_table_style(3))
story.append(t10)
story.append(pb())

story.append(p(
    "<b>Key Insight on Pay Structure:</b> Dexian India's base salaries at entry/junior levels are "
    "market-standard or slightly below. The earning opportunity is in the variable component — "
    "sales/BDE roles have uncapped commission structures. For experienced technical hires, compensation "
    "is competitive. The widely reported complaint is that <b>increment rates for existing employees "
    "lag behind new hire packages</b> — a common issue in Indian staffing companies.", body))


# ══════════════════════════════════════════════════════════════════════════════
# PART 8: PROFILE MATCH — V. SAI KAVSHIK vs DEXIAN
# ══════════════════════════════════════════════════════════════════════════════
story.append(PageBreak())
story += section_divider()
story.append(p("PART 8 — PROFILE MATCH ANALYSIS: V. SAI KAVSHIK vs. DEXIAN", h1))

story.append(p("Your Profile Snapshot", h2))
profile_data = [
    [p("Dimension", th_left), p("What You Have", th_left)],
    [p("Education", cell_bold), p("B.Tech CS AI/ML, Presidency University, Bangalore (2026)", cell_body)],
    [p("Core Identity", cell_bold), p("Performance Marketer + Entrepreneur + B2B Sales operator", cell_body)],
    [p("Active Ventures", cell_bold), p("QD Prints LLP (corporate merch) | QD & Co (perf. marketing agency)", cell_body)],
    [p("Ad Spend Under Management", cell_bold), p("Rs. 6 Lakh+/month across 5 active retainers", cell_body)],
    [p("Best Marketing Result", cell_bold), p("Rs. 2.75 Cr+ pipeline on Rs. 40K test spend on Rs. 40K spend | Rs. 2.75 Cr revenue pipeline | 54% lower CPL than previous agency", cell_body)],
    [p("B2B Sales Track Record", cell_bold), p("27 franchise deals in 6 months (Kun Rolls) | 100+ solo SaaS onboardings (Nearline, Rs. 2.5L revenue)", cell_body)],
    [p("Business Development", cell_bold), p("PageWorks (B2B stationery) | Nearline (app-based SaaS) | Kun Rolls (F&B franchise distribution)", cell_body)],
    [p("Notable Clients", cell_bold), p("Paytm, Zepto, JEM, Google DSC, IIT Madras clubs, 500+ clients total", cell_body)],
    [p("AI/ML Engineering", cell_bold), p("LangChain, RAG, vector DBs, multi-agent systems, Jarvis (16 milestones), Iris desktop AI", cell_body)],
    [p("Tech Stack", cell_bold), p("Python, Node.js, TypeScript, Meta Pixel, GTM, GA4, HubSpot, Zoho, n8n, Zapier", cell_body)],
    [p("Market Research", cell_bold), p("12-step McKinsey-level market analysis | TAM/SAM/SOM | GTM strategy | Financial modeling", cell_body)],
    [p("Industries Served", cell_bold), p("Real Estate, SaaS, EdTech, F&B, Design Education, CleanTech (solar)", cell_body)],
]

t11 = Table(profile_data, colWidths=[45*mm, 110*mm])
t11.setStyle(base_table_style(2))
story.append(t11)
story.append(pb())

story.append(p("Role-by-Role Match Scores", h2))

match_data = [
    [p("Role", th_left), p("Status", th_style), p("Est. CTC", th_style), p("Match %", th_style), p("Verdict", th_style)],
    [p("Business Development Executive (multi-city)", cell_bold),
     p("Active (Naukri)", cell_body),
     p("3.5-5 LPA\n+commission", cell_body),
     p("70%", label_green),
     p("Best fit. Your B2B outcomes (27 franchises, 100+ SaaS deals) are perfect proof.", cell_body)],
    [p("IT BDE - Lead Generation (Remote, US Shift)", cell_bold),
     p("Active (posted\nyesterday)", cell_body),
     p("4.5-7 LPA\n+uncapped variable", cell_body),
     p("45%", label_amber),
     p("Risky. Requires US IT decision-maker experience you don't have yet.", cell_body)],
    [p("Associate Sales (MBA Freshers 2025/26 batch)", cell_bold),
     p("Active (Scribd JD)", cell_body),
     p("3.5-5 LPA\n+variable", cell_body),
     p("55%", label_amber),
     p("Degree mismatch (MBA required). Outcomes match perfectly - pitch outcomes over credentials.", cell_body)],
    [p("Data Analyst - Freshers (~10 openings)", cell_bold),
     p("Active (Instagram)", cell_body),
     p("4-6 LPA", cell_body),
     p("65%", label_green),
     p("Technically solid. Underutilizes your marketing and sales experience.", cell_body)],
    [p("Content Writer", cell_bold),
     p("Likely filled (404)", cell_body),
     p("4-6 LPA", cell_body),
     p("60%", label_amber),
     p("Strong writing/content skills. Role appears filled.", cell_body)],
    [p("Data Engineer", cell_bold),
     p("Active (posted\nyesterday)", cell_body),
     p("8-12 LPA", cell_body),
     p("20%", label_red),
     p("Technical role requiring data engineering expertise. Not your domain.", cell_body)],
    [p("Senior Java Developer / Oracle EPM", cell_bold),
     p("Old listings\n(4-7 months)", cell_body),
     p("10-20 LPA", cell_body),
     p("10%", label_red),
     p("Not your domain. Skip.", cell_body)],
    [p("Internal Digital/Performance Marketing\n(not listed but structurally needed)", cell_bold),
     p("NOT LISTED", cell_body),
     p("6-10 LPA (est.)", cell_body),
     p("95%", label_green),
     p("This is the exact role that would make you a perfect fit - but it's not open.", cell_body)],
]

t12 = Table(match_data, colWidths=[50*mm, 22*mm, 22*mm, 14*mm, 47*mm])
t12.setStyle(base_table_style(5))
story.append(t12)


# ══════════════════════════════════════════════════════════════════════════════
# PART 9: KEY INTELLIGENCE FLAGS
# ══════════════════════════════════════════════════════════════════════════════
story.append(PageBreak())
story += section_divider()
story.append(p("PART 9 — KEY INTELLIGENCE FLAGS", h1))

flags = [
    ("Revenue Growth Is Real",
     "Dexian India grew 32% YoY (FY2025). EBITDA grew 23.6%. This is not a stagnant "
     "company - they are on an active expansion trajectory in India."),
    ("AgriTech Is Their India Bet",
     "Unusual for a global IT staffing firm, Dexian India is publishing an AgriTech Pulse "
     "newsletter, building AgriFinance CRM solutions, and positioning for India's "
     "agricultural finance digitization. This signals entrepreneurial India leadership."),
    ("GCC Practice Is High-Growth",
     "India is the world's #1 Global Capability Center destination. Dexian India has a "
     "published GCC Playbook and is actively pitching GCC setup services. This is a "
     "high-margin, strategic growth engine for them."),
    ("CMMI Level 5 Means Process Discipline",
     "Less than 1% of Indian IT companies hold CMMI Level 5. This signals an operations "
     "culture that is heavily process-driven, documentation-heavy, and quality-obsessed. "
     "Expect structured workflows, not startup-style hustle."),
    ("Family-Controlled Company",
     "Mahfuz Ahmed (Chairman) and Maruf Ahmed (CEO) are brothers who both attended "
     "George Mason University and both worked at Mobil Oil. This is a founder-controlled, "
     "family-influence company. Culture will be tight, values-driven, and somewhat "
     "hierarchical at senior levels."),
    ("US Shift Culture Dominates",
     "Most of the meaningful work on the India side operates to support US staffing "
     "operations. This means night shift (6:30 PM - 3:30 AM IST) for most client-facing "
     "roles. If you join as BDE, budget for permanent US time zone work."),
    ("Minority-Owned Enterprise Advantages",
     "Dexian's minority-owned designation gives them preferential access to US government "
     "and defense sector contracts. A significant portion of India-side work ultimately "
     "serves US government clients. This has compliance implications."),
    ("Digital Marketing Presence is Weak",
     "Their India Instagram and LinkedIn accounts are active but clearly not performance-"
     "optimized. Their hiring posts are informational, not conversion-engineered. "
     "This is an unmet internal need that you could serve as a vendor, not an employee."),
]

for title, content in flags:
    story.append(KeepTogether([
        p(f">> {title}", bold_body),
        p(content, body),
        Spacer(1, 4),
    ]))


# ══════════════════════════════════════════════════════════════════════════════
# PART 10: FINAL VERDICT & STRATEGIC RECOMMENDATIONS
# ══════════════════════════════════════════════════════════════════════════════
story += section_divider()
story.append(p("PART 10 — FINAL VERDICT & STRATEGIC RECOMMENDATIONS", h1))

verdict_data = [
    [p("Question", th_left), p("Answer", th_left)],
    [p("Is Dexian a good company?", cell_bold),
     p("Yes. $1.3B, 30-year track record, strong India growth (+32% YoY), CMMI L5, 3.8/5 Glassdoor India rating. Financially stable and expanding.", cell_body)],
    [p("Is there a direct role for Kavshik right now?", cell_bold),
     p("The Business Development Executive (multi-city) is the closest match at 70%. Everything else is either mismatched (Java/Oracle) or MBA-gated.", cell_body)],
    [p("Is the CTC worth it?", cell_bold),
     p("At Rs. 3.5-5 LPA fixed for BDE, it is below what your agency work generates. Makes sense only as a strategic career pivot or if you want IT sales credentials.", cell_body)],
    [p("Biggest opportunity here?", cell_bold),
     p("Pitch Dexian India as a marketing CLIENT for QD & Co. They spend on Naukri/LinkedIn/Indeed job ads. You know exactly what performance marketing can do for talent acquisition.", cell_body)],
    [p("Best role if you must join", cell_bold),
     p("Business Development Executive (multi-city, active Naukri listing). Use your B2B outcomes - 27 franchise deals, 100+ SaaS onboardings - as your proof of work.", cell_body)],
    [p("Best long-term play if you join", cell_bold),
     p("Apply to their Internship Program (stipend + FTE conversion). Learn US IT staffing from inside. Exit to a GCC/IT services firm in 12-18 months with a stronger salary band.", cell_body)],
]

t13 = Table(verdict_data, colWidths=[60*mm, 95*mm])
t13.setStyle(base_table_style(2))
story.append(t13)
story.append(pb())

story.append(p("The Three Moves — Prioritized", h2))

moves = [
    ("MOVE 1 (Smart Money): Pitch Dexian India as a Client",
     "Dexian India runs hiring ads across LinkedIn, Indeed, and Naukri. "
     "Their social media presence is active but not performance-optimized. "
     "Request a meeting with their India HR or Marketing head. "
     "Propose QD & Co to handle their employer branding and talent acquisition marketing. "
     "You would generate more value — and earn more — as their vendor than as their entry-level employee."),
    ("MOVE 2 (Career Pivot): Apply as Business Development Executive",
     "If you are targeting a structured role, apply for the BDE position across Hyderabad/Bengaluru/Mumbai. "
     "Lead your application with the Rs. 70 Lakh Kun Rolls franchise capital, "
     "the 100+ Nearline onboardings, and the Rs. 2.5 Lakh solo revenue. "
     "Do not lead with 'performance marketer.' Lead with 'B2B revenue generator.' "
     "Expected CTC: Rs. 3.5-5 LPA fixed + commission. "
     "Negotiate a commission structure upfront - the fixed is low, the variable is where the money is."),
    ("MOVE 3 (Degree + Experience Play): Internship Program",
     "Dexian India has a formal internship program with stipend and FTE conversion. "
     "Apply while finishing your B.Tech. "
     "This gives you the Dexian brand name, US IT staffing exposure, and a conversion offer — "
     "all without burning your entrepreneurial ventures, which you can continue on the side."),
]

for title, content in moves:
    story.append(KeepTogether([
        p(title, bold_body),
        p(content, body),
        Spacer(1, 6),
    ]))

story.append(pb())
story.append(hr())
story.append(p(
    "Research Methodology: Live web crawl via Firecrawl CLI on June 10, 2026. "
    "Sources: dexian.com, india.dexian.com, apac.dexian.com, Tofler (MCA registration data), "
    "AmbitionBox (735 salary reports), Glassdoor, Indeed India, Naukri, Scribd (Sales JD), "
    "Virginia Business, Carlyle Group press release, Rhythm Systems case study, "
    "Instagram hiring posts, LinkedIn company pages. "
    "CTC ranges are estimates based on publicly available data and may vary by negotiation.", body_sm))

# ─── Build ─────────────────────────────────────────────────────────────────────
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print(f"PDF saved to: {OUT_PATH}")
