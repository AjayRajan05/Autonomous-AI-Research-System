import markdown
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY

def markdown_to_pdf(md_text, output_file):
    """Convert markdown text to PDF using ReportLab (Windows-compatible)."""
    html_text = markdown.markdown(md_text)
    
    # Create PDF document
    doc = SimpleDocTemplate(output_file, pagesize=letter)
    story = []
    
    # Get default styles
    styles = getSampleStyleSheet()
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontSize=11,
        leading=14,
        alignment=TA_JUSTIFY,
    )
    
    # Simple HTML to text conversion (ReportLab's HTML support is limited)
    # Strip basic HTML tags and convert to paragraphs
    import re
    text = re.sub(r'<[^>]+>', '', html_text)
    
    # Split by common paragraph breaks
    paragraphs = text.split('\n\n')
    
    for para_text in paragraphs:
        para_text = para_text.strip()
        if para_text:
            story.append(Paragraph(para_text, body_style))
            story.append(Spacer(1, 0.2 * inch))
    
    # Build PDF
    doc.build(story)