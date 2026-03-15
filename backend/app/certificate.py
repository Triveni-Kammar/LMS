from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
from datetime import datetime
from .config import settings

class CertificateGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_styles()
    
    def setup_styles(self):
        """Setup custom styles for certificate"""
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=36,
            textColor=colors.HexColor('#4361ee'),
            alignment=1,  # Center
            spaceAfter=30
        )
        
        self.name_style = ParagraphStyle(
            'NameStyle',
            parent=self.styles['Normal'],
            fontSize=48,
            textColor=colors.HexColor('#1e1e2f'),
            alignment=1,
            spaceAfter=20,
            fontName='Helvetica-Bold'
        )
        
        self.body_style = ParagraphStyle(
            'BodyStyle',
            parent=self.styles['Normal'],
            fontSize=16,
            textColor=colors.HexColor('#6c757d'),
            alignment=1,
            spaceAfter=10,
            leading=24
        )
    
    def generate_certificate(self, user_name, course_title, completion_date, certificate_number):
        """
        Generate a certificate PDF
        """
        # Create filename
        filename = f"certificates/{certificate_number}.pdf"
        os.makedirs("certificates", exist_ok=True)
        
        # Create PDF document
        doc = SimpleDocTemplate(
            filename,
            pagesize=landscape(A4),
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        # Build story
        story = []
        
        # Add border design
        story.append(Spacer(1, 20))
        
        # Title
        story.append(Paragraph("CERTIFICATE OF COMPLETION", self.title_style))
        
        # Awarded to
        story.append(Paragraph("This certificate is awarded to", self.body_style))
        story.append(Spacer(1, 10))
        
        # Name
        story.append(Paragraph(user_name, self.name_style))
        story.append(Spacer(1, 20))
        
        # Course completion text
        story.append(Paragraph(
            f"for successfully completing the course",
            self.body_style
        ))
        story.append(Spacer(1, 10))
        
        # Course title
        story.append(Paragraph(
            f"<b>{course_title}</b>",
            ParagraphStyle(
                'CourseTitle',
                parent=self.styles['Normal'],
                fontSize=24,
                textColor=colors.HexColor('#4361ee'),
                alignment=1
            )
        ))
        story.append(Spacer(1, 30))
        
        # Date
        story.append(Paragraph(
            f"Completed on {completion_date}",
            self.body_style
        ))
        story.append(Spacer(1, 40))
        
        # Certificate number
        story.append(Paragraph(
            f"Certificate Number: {certificate_number}",
            ParagraphStyle(
                'Footer',
                parent=self.styles['Normal'],
                fontSize=10,
                textColor=colors.gray,
                alignment=1
            )
        ))
        
        # Build PDF
        doc.build(story)
        
        return filename
    
    def generate_certificate_with_signatures(self, user_name, course_title, completion_date, 
                                            certificate_number, instructor_name, institution_name="TechLMS"):
        """
        Generate certificate with signatures
        """
        filename = f"certificates/{certificate_number}_signed.pdf"
        os.makedirs("certificates", exist_ok=True)
        
        doc = SimpleDocTemplate(
            filename,
            pagesize=landscape(A4),
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        story = []
        
        # Add decorative border
        border_data = [
            ['', '', ''],
            ['', '', ''],
            ['', '', '']
        ]
        border_table = Table(border_data, colWidths=[2*inch, 4*inch, 2*inch])
        border_table.setStyle(TableStyle([
            ('LINEABOVE', (0,0), (-1,0), 2, colors.HexColor('#4361ee')),
            ('LINEBELOW', (0,-1), (-1,-1), 2, colors.HexColor('#4361ee')),
            ('LINELEFT', (0,0), (0,-1), 2, colors.HexColor('#4361ee')),
            ('LINERIGHT', (-1,0), (-1,-1), 2, colors.HexColor('#4361ee')),
        ]))
        story.append(border_table)
        story.append(Spacer(1, 20))
        
        # Institution name
        story.append(Paragraph(
            institution_name,
            ParagraphStyle(
                'Institution',
                parent=self.styles['Normal'],
                fontSize=20,
                textColor=colors.HexColor('#7209b7'),
                alignment=1
            )
        ))
        story.append(Spacer(1, 10))
        
        # Title
        story.append(Paragraph("CERTIFICATE OF ACHIEVEMENT", self.title_style))
        story.append(Spacer(1, 20))
        
        # Award text
        story.append(Paragraph("This certificate is proudly presented to", self.body_style))
        story.append(Spacer(1, 10))
        
        # Name
        story.append(Paragraph(user_name, self.name_style))
        story.append(Spacer(1, 20))
        
        # For completing
        story.append(Paragraph(
            f"for completing the course",
            self.body_style
        ))
        story.append(Spacer(1, 10))
        
        # Course title
        story.append(Paragraph(
            f"<b>{course_title}</b>",
            ParagraphStyle(
                'CourseTitle',
                parent=self.styles['Normal'],
                fontSize=28,
                textColor=colors.HexColor('#4361ee'),
                alignment=1
            )
        ))
        story.append(Spacer(1, 30))
        
        # Date
        story.append(Paragraph(
            f"Completed on {completion_date}",
            self.body_style
        ))
        story.append(Spacer(1, 40))
        
        # Signatures
        signature_data = [
            ['', ''],
            ['Instructor', 'Director'],
            [instructor_name, institution_name]
        ]
        signature_table = Table(signature_data, colWidths=[3*inch, 3*inch])
        signature_table.setStyle(TableStyle([
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTSIZE', (0,0), (-1,-1), 12),
            ('LINEABOVE', (0,1), (0,1), 1, colors.black),
            ('LINEABOVE', (1,1), (1,1), 1, colors.black),
        ]))
        story.append(signature_table)
        story.append(Spacer(1, 30))
        
        # Certificate number
        story.append(Paragraph(
            f"Certificate ID: {certificate_number}",
            ParagraphStyle(
                'Footer',
                parent=self.styles['Normal'],
                fontSize=8,
                textColor=colors.gray,
                alignment=1
            )
        ))
        
        doc.build(story)
        return filename

# Create certificate generator instance
certificate_gen = CertificateGenerator()