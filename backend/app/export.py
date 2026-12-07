"""Negotiation pack exports in Word (DOCX) and PDF formats, plus Model Rental Agreement PDF generation."""
import html
import io
from docx import Document
from docx.shared import Pt, RGBColor

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether


def pack_docx(report) -> bytes:
    d = Document()
    d.styles["Normal"].font.name = "Calibri"
    d.styles["Normal"].font.size = Pt(11)
    d.add_heading("Negotiation pack", 0)
    d.add_paragraph(f"{report['name']} ({report['ctype_label']})")
    p = d.add_paragraph()
    r = p.add_run(f"Safe-to-sign score: {report['score']} out of 100. {report['verdict']}.")
    r.bold = True
    d.add_paragraph("This is decision support, not legal advice. Show important contracts to a lawyer.").runs[0].italic = True

    pack = report["pack"]
    if not pack["items"]:
        d.add_paragraph("No high or medium risks were found.")
    for it in pack["items"]:
        d.add_heading(f"{it['title']} ({it['severity']} risk)", level=2)
        if it["quote"]:
            q = d.add_paragraph()
            q.add_run("In the contract: ").bold = True
            run = q.add_run(it["quote"])
            run.italic = True
            run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
        d.add_paragraph().add_run("Why it matters: ").bold = True
        d.paragraphs[-1].add_run(it["why"])
        d.add_paragraph().add_run("What to ask for: ").bold = True
        d.paragraphs[-1].add_run(it["ask"])
        d.add_paragraph().add_run("Suggested wording: ").bold = True
        d.paragraphs[-1].add_run(it["fix"])
        if it.get("law") and it["law"].get("text"):
            d.add_paragraph().add_run("Indian Law Position: ").bold = True
            d.paragraphs[-1].add_run(f"{it['law'].get('section', '')}: {it['law'].get('text', '')}")
    if pack["email"]:
        d.add_heading("Email you can send", level=1)
        for line in pack["email"].split("\n"):
            d.add_paragraph(line)
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


def _pdf_styles():
    ss = getSampleStyleSheet()
    styles = {
        "title": ParagraphStyle("CgTitle", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=22, leading=26, textColor=colors.HexColor("#10282F"), alignment=0),
        "subtitle": ParagraphStyle("CgSub", parent=ss["Normal"], fontName="Helvetica", fontSize=10, leading=14, textColor=colors.HexColor("#4A6168")),
        "h1": ParagraphStyle("CgH1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=14, leading=18, textColor=colors.HexColor("#10282F"), spaceBefore=12, spaceAfter=6),
        "h2": ParagraphStyle("CgH2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=15, textColor=colors.HexColor("#0E5A66"), spaceBefore=8, spaceAfter=4),
        "body": ParagraphStyle("CgBody", parent=ss["Normal"], fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=colors.HexColor("#222222")),
        "body_bold": ParagraphStyle("CgBodyB", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=9.5, leading=13.5, textColor=colors.HexColor("#10282F")),
        "quote": ParagraphStyle("CgQuote", parent=ss["Italic"], fontName="Helvetica-Oblique", fontSize=9, leading=13, textColor=colors.HexColor("#444444")),
        "fix": ParagraphStyle("CgFix", parent=ss["Normal"], fontName="Helvetica", fontSize=9, leading=13, textColor=colors.HexColor("#0E5A66")),
        "law": ParagraphStyle("CgLaw", parent=ss["Normal"], fontName="Helvetica", fontSize=8.5, leading=12, textColor=colors.HexColor("#1B4931")),
        "disclaimer": ParagraphStyle("CgDisc", parent=ss["Italic"], fontName="Helvetica-Oblique", fontSize=8, leading=11, textColor=colors.HexColor("#666666")),
    }
    return styles


def pack_pdf(report) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    st = _pdf_styles()
    story = []

    # Header banner
    story.append(Paragraph("<b>ClauseGuard</b> &mdash; Negotiation Pack & Risk Report", st["title"]))
    story.append(Paragraph(f"Contract: <b>{html.escape(report['name'])}</b> | Type: <b>{html.escape(report['ctype_label'])}</b>", st["subtitle"]))
    story.append(Spacer(1, 8))

    # Score Card Table
    score = report["score"]
    score_color = colors.HexColor("#1B7F52") if score >= 75 else colors.HexColor("#8A5A00") if score >= 50 else colors.HexColor("#8A4300") if score >= 30 else colors.HexColor("#B3202C")
    card_bg = colors.HexColor("#F3F7F5")

    score_data = [
        [
            Paragraph(f"<font size=28 color='{score_color.hexval()}'><b>{score}</b></font><font size=12 color='#666666'> / 100</font><br/><b>Safe-to-Sign Score</b>", st["body"]),
            Paragraph(f"<b>Verdict:</b> {html.escape(report['verdict'])}<br/>"
                      f"<b>Risks detected:</b> {len(report['findings'])} total "
                      f"({sum(1 for f in report['findings'] if f['severity'] == 'high')} high, "
                      f"{sum(1 for f in report['findings'] if f['severity'] == 'medium')} medium)<br/>"
                      f"<font size=8 color='#555555'>Total risk deduction points: {report.get('deducted', 0)}</font>", st["body"])
        ]
    ]
    t_score = Table(score_data, colWidths=[150, 370])
    t_score.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), card_bg),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#C5D3D0")),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(t_score)
    story.append(Spacer(1, 14))

    # Findings section
    story.append(Paragraph("Key Issues & Counter-Proposals", st["h1"]))
    story.append(Paragraph("Review these clauses before signing. Use the suggested wording to request fairer terms.", st["subtitle"]))
    story.append(Spacer(1, 6))

    pack = report["pack"]
    items = pack.get("items", [])
    if not items:
        story.append(Paragraph("No high or medium risks were identified in this contract.", st["body"]))
    else:
        for i, it in enumerate(items, 1):
            sev_badge = "[HIGH RISK]" if it["severity"] == "high" else "[MEDIUM RISK]"
            sev_color = "#B3202C" if it["severity"] == "high" else "#8A5A00"
            elem = []
            elem.append(Paragraph(f"<b>{i}. {html.escape(it['title'])}</b> <font color='{sev_color}'><b>{sev_badge}</b></font>", st["h2"]))

            if it.get("quote"):
                elem.append(Paragraph(f"<b>In the contract:</b> <i>&ldquo;{html.escape(it['quote'].strip())}&rdquo;</i>", st["quote"]))
                elem.append(Spacer(1, 3))

            elem.append(Paragraph(f"<b>Why it matters:</b> {html.escape(it['why'])}", st["body"]))
            elem.append(Spacer(1, 3))
            elem.append(Paragraph(f"<b>What to ask for:</b> {html.escape(it['ask'])}", st["body"]))
            elem.append(Spacer(1, 4))

            # Suggested wording box
            wording_data = [[Paragraph(f"<b>Suggested Replacement Clause:</b><br/>{html.escape(it['fix'])}", st["fix"])]]
            t_wording = Table(wording_data, colWidths=[520])
            t_wording.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#EBF3F4")),
                ('BOX', (0, 0), (-1, -1), 0.75, colors.HexColor("#9AC3CB")),
                ('PADDING', (0, 0), (-1, -1), 6),
            ]))
            elem.append(t_wording)
            elem.append(Spacer(1, 4))

            # Indian Law Position Box
            law = it.get("law", {})
            if law and law.get("section"):
                law_data = [[
                    Paragraph(f"<b>Indian Law Position:</b> {html.escape(law.get('status', ''))} &mdash; <b>{html.escape(law.get('section', ''))}</b><br/>"
                              f"<font color='#333333'>{html.escape(law.get('text', ''))}</font>", st["law"])
                ]]
                t_law = Table(law_data, colWidths=[520])
                t_law.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#EBF7F0")),
                    ('BOX', (0, 0), (-1, -1), 0.75, colors.HexColor("#A8DBBF")),
                    ('PADDING', (0, 0), (-1, -1), 6),
                ]))
                elem.append(t_law)

            elem.append(Spacer(1, 8))
            story.append(KeepTogether(elem))

    # Email Draft Section
    if pack.get("email"):
        story.append(Spacer(1, 10))
        story.append(Paragraph("Ready-to-Send Negotiation Email Draft", st["h1"]))
        email_clean = html.escape(pack["email"]).replace("\n", "<br/>")
        email_data = [[Paragraph(email_clean, st["body"])]]
        t_email = Table(email_data, colWidths=[520])
        t_email.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#FCFDFC")),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#C5D3D0")),
            ('PADDING', (0, 0), (-1, -1), 10),
        ]))
        story.append(t_email)

    story.append(Spacer(1, 16))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#C5D3D0"), spaceAfter=6))
    story.append(Paragraph("<b>Disclaimer:</b> ClauseGuard provides automated analytical decision-support and does not provide formal legal advice. For substantial contracts, consult an advocate qualified in your jurisdiction.", st["disclaimer"]))

    doc.build(story)
    return buf.getvalue()


def model_rental_agreement_pdf() -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=40, rightMargin=40, topMargin=36, bottomMargin=36)
    st = _pdf_styles()
    story = []

    # Title & Legal Head
    story.append(Paragraph("MODEL RESIDENTIAL RENTAL AGREEMENT", st["title"]))
    story.append(Paragraph("A Fair, Balanced 11-Month Residential Tenancy Template (Governed by Indian Law)", st["subtitle"]))
    story.append(Spacer(1, 10))

    # State Stamp Duty notice box
    notice_text = (
        "<b>LEGAL NOTICE ON STAMP DUTY & REGISTRATION:</b> This agreement is drafted for standard eleven (11) month "
        "residential leases. Under Section 17 of the Registration Act, 1908, leases exceeding 11 months must be mandatorily "
        "registered with the Sub-Registrar. This document must be printed on Non-Judicial E-Stamp Paper of appropriate value "
        "prescribed by your State Government (e.g. Karnataka, Maharashtra, Delhi, Punjab, Tamil Nadu, etc.) and signed by two witnesses."
    )
    t_notice = Table([[Paragraph(notice_text, st["law"])]], colWidths=[515])
    t_notice.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#FFF8E7")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#E2C376")),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_notice)
    story.append(Spacer(1, 12))

    # Preamble
    preamble = (
        "This RESIDENTIAL RENTAL AGREEMENT is entered into on this _______ day of ______________, 20____, at _______________________, India, "
        "by and between:<br/><br/>"
        "<b>1. LESSOR (LANDLORD):</b> ______________________________________________________, S/o or D/o __________________________________, "
        "Aadhaar No. / PAN ______________________________, residing permanently at _____________________________________________________________________, "
        "(hereinafter called the <b>'Lessor'</b>, which expression shall include their legal heirs, executors, and assigns) of the ONE PART;<br/><br/>"
        "<b>AND</b><br/><br/>"
        "<b>2. LESSEE (TENANT):</b> ______________________________________________________, S/o or D/o __________________________________, "
        "Aadhaar No. / PAN ______________________________, residing permanently at _____________________________________________________________________, "
        "(hereinafter called the <b>'Lessee'</b>, which expression shall include their successors and permitted assigns) of the OTHER PART."
    )
    story.append(Paragraph(preamble, st["body"]))
    story.append(Spacer(1, 10))

    clauses = [
        ("1. PREMISES",
         "The Lessor agrees to let out, and the Lessee agrees to take on rent, the residential property situated at: Flat/House No. ___________, Floor _____, Building/Society _____________________________________, Street ________________________________, City ______________________, State ___________________ - PIN ____________, together with all electrical fixtures, fittings, and amenities listed in Schedule A."),

        ("2. TERM & TENURE",
         "This Agreement shall be valid for a fixed tenure of eleven (11) months commencing on _____________________ and expiring on _____________________. It may be extended or renewed for a further term strictly upon mutual written consent of both parties, executed prior to expiry."),

        ("3. MONTHLY RENT & PAYMENT METHOD",
         "The Lessee shall pay a monthly rent of Rs. _________________/- (Rupees _________________________________________________ only) per month, payable in advance on or before the 5th day of each English calendar month. Payment shall be made directly into the Lessor's designated bank account (Bank: ______________________, A/C: _______________________, IFSC: ____________________) or via UPI (ID: ______________________). A grace period of five (5) days shall apply before any delayed payment interest is levied."),

        ("4. REFUNDABLE SECURITY DEPOSIT & TIMELINE",
         "The Lessee has deposited an interest-free refundable security deposit of Rs. _________________/- (Rupees _________________________________________________ only) with the Lessor. The Lessor shall refund the ENTIRE security deposit via bank transfer within seven (7) to fourteen (14) days of the Lessee vacating the premises and handing over keys. The deposit shall be subject to deductions ONLY for documented unpaid rent, utility bills, or physical damages beyond normal wear and tear."),

        ("5. MUTUAL NOTICE PERIOD",
         "Either party may terminate this agreement prior to the expiry of the term by serving thirty (30) days' prior written notice (via registered email or letter) to the other party, without assigning any reason and without penalty or forfeiture of security deposit, subject to settlement of pro-rata rent dues."),

        ("6. MAINTENANCE, UTILITIES & REPAIRS",
         "(a) The Lessee shall bear charges for electricity, cooking gas, and water consumption as per individual meter readings.<br/>"
         "(b) The Lessee shall bear minor day-to-day repairs arising from ordinary daily use (e.g., tap washers, fuses, light bulbs).<br/>"
         "(c) The Lessor shall be solely responsible for all major structural repairs, roof leakage, wall seepage, plumbing pipelines, main electrical wiring defects, and regular Society/RWA maintenance charges."),

        ("7. RIGHT OF ENTRY & PRIVACY",
         "The Lessor or their authorized representative may enter and inspect the premises only after providing at least twenty-four (24) hours' prior written notice to the Lessee. Such inspection shall take place exclusively during reasonable daylight hours (between 9:00 AM and 7:00 PM) and in the Lessee's presence. Unannounced entry is strictly prohibited."),

        ("8. PEACEFUL ENJOYMENT & LEGAL USE",
         "The Lessee shall use the premises exclusively for peaceful residential purposes, conforming to municipal laws and housing society bylaws. The Lessor covenants that the Lessee shall have quiet and uninterrupted possession of the premises throughout the tenure."),

        ("9. ANNUAL RENT ESCALATION",
         "Upon mutual agreement to renew this agreement after completion of eleven (11) months, the escalation in monthly rent shall not exceed five percent (5%) to seven percent (7%) of the then-current monthly rent."),

        ("10. DISPUTE RESOLUTION & JURISDICTION",
         "Any dispute arising under this Agreement shall first be resolved through good-faith mediation. Failing amicable settlement, the courts situated in ________________________ shall have exclusive jurisdiction."),
    ]

    for title, text in clauses:
        c_flow = [
            Paragraph(f"<b>{title}</b>", st["h2"]),
            Paragraph(text, st["body"]),
            Spacer(1, 4)
        ]
        story.append(KeepTogether(c_flow))

    # Signature Block
    sig_text = (
        "<br/><br/>IN WITNESS WHEREOF, the Lessor and Lessee have signed and executed this Agreement on the date and year first written above.<br/><br/>"
    )
    story.append(Paragraph(sig_text, st["body"]))

    sig_data = [
        [
            Paragraph("<b>LESSOR (LANDLORD):</b><br/><br/><br/>________________________________<br/>Signature<br/>Name: __________________________<br/>Phone: _________________________", st["body"]),
            Paragraph("<b>LESSEE (TENANT):</b><br/><br/><br/>________________________________<br/>Signature<br/>Name: __________________________<br/>Phone: _________________________", st["body"])
        ],
        [
            Paragraph("<br/><b>WITNESS 1:</b><br/><br/>Signature: ______________________<br/>Name: __________________________<br/>Address: ________________________", st["body"]),
            Paragraph("<br/><b>WITNESS 2:</b><br/><br/>Signature: ______________________<br/>Name: __________________________<br/>Address: ________________________", st["body"])
        ]
    ]
    t_sig = Table(sig_data, colWidths=[255, 255])
    t_sig.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(KeepTogether([t_sig]))

    doc.build(story)
    return buf.getvalue()

