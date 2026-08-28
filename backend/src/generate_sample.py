import os
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_sample_statement(output_path: str | Path):
    """
    Generates a realistic mock Trust Fund Statement PDF.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Setup document
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        rightMargin=54,
        leftMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    story = []
    styles = getSampleStyleSheet()

    # Define custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor('#1A365D'),
        spaceAfter=15
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#2C5282'),
        spaceBefore=10,
        spaceAfter=10
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#2D3748')
    )

    bold_body_style = ParagraphStyle(
        'Bold_Body_Custom',
        parent=body_style,
        fontName='Helvetica-Bold'
    )

    # Document Header
    story.append(Paragraph("THE APEX WEALTH TRUST", title_style))
    story.append(Paragraph("<b>Address:</b> 100 Financial Plaza, Suite 500, New York, NY 10005", body_style))
    story.append(Paragraph("<b>Phone:</b> (800) 555-0199 | <b>Email:</b> trust-support@apexwealth.com", body_style))
    story.append(Spacer(1, 15))

    # Statement Info & Metadata Card
    metadata_data = [
        [
            Paragraph("<b>Trust Account Name:</b>", body_style),
            Paragraph("The Apex Wealth Trust", body_style),
            Paragraph("<b>Statement Date:</b>", body_style),
            Paragraph("August 28, 2026", body_style)
        ],
        [
            Paragraph("<b>Account Number:</b>", body_style),
            Paragraph("AWT-882910-X", body_style),
            Paragraph("<b>Statement Period:</b>", body_style),
            Paragraph("August 01, 2026 to August 28, 2026", body_style)
        ],
        [
            Paragraph("<b>Opening Balance:</b>", body_style),
            Paragraph("$10,000.00", bold_body_style),
            Paragraph("<b>Closing Balance:</b>", body_style),
            Paragraph("$12,350.00", bold_body_style)
        ]
    ]

    meta_table = Table(metadata_data, colWidths=[120, 130, 110, 144])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F7FAFC')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#E2E8F0')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#EDF2F7')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    
    story.append(meta_table)
    story.append(Spacer(1, 25))

    # Transactions Section Title
    story.append(Paragraph("TRANSACTION LEDGER DETAILS", h2_style))
    story.append(Spacer(1, 5))

    # Transaction Table Data
    # Columns: Date, Description, Amount, Balance
    tx_headers = [
        Paragraph("<b>Date</b>", bold_body_style),
        Paragraph("<b>Transaction Description</b>", bold_body_style),
        Paragraph("<b>Amount</b>", bold_body_style),
        Paragraph("<b>Running Balance</b>", bold_body_style)
    ]
    
    tx_data = [
        tx_headers,
        [Paragraph("08/01/2026", body_style), Paragraph("Opening Balance", body_style), Paragraph("-", body_style), Paragraph("$10,000.00", body_style)],
        [Paragraph("08/05/2026", body_style), Paragraph("Deposit Interest", body_style), Paragraph("$150.00", body_style), Paragraph("$10,150.00", body_style)],
        [Paragraph("08/12/2026", body_style), Paragraph("Asset Liquidation Distribution", body_style), Paragraph("$3,000.00", body_style), Paragraph("$13,150.00", body_style)],
        [Paragraph("08/18/2026", body_style), Paragraph("Trustee Management Fee", body_style), Paragraph("-$800.00", body_style), Paragraph("$12,350.00", body_style)]
    ]

    tx_table = Table(tx_data, colWidths=[80, 244, 90, 90])
    tx_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2B6CB0')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')]),
    ]))

    # Set white color for header paragraph text explicitly in style overrides
    for cell in tx_headers:
        cell.style.textColor = colors.white

    story.append(tx_table)
    story.append(Spacer(1, 40))

    # Footer note
    story.append(Paragraph("<i>Note: This statement is generated for demonstration and testing purposes. Please verify all entries before processing.</i>", body_style))

    # Build the document
    doc.build(story)
    print(f"Sample PDF successfully generated at: {output_path.resolve()}")

if __name__ == "__main__":
    generate_sample_statement("backend/data/sample_statement.pdf")
