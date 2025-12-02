from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
import os
from pathlib import Path

class PDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_fonts()
        self._setup_custom_styles()
    
    def _setup_fonts(self):
        """Setup fonts including Nepali font if available"""
        # Try to register Nepali font (Preeti or similar)
        # For now, we'll use default fonts and note that Nepali support requires font file
        try:
            # You can add a Nepali font file (like Preeti.ttf) to the fonts directory
            font_path = Path("fonts/Preeti.ttf")
            if font_path.exists():
                pdfmetrics.registerFont(TTFont('Nepali', str(font_path)))
                addMapping('Nepali', 0, 0, 'Nepali')
        except Exception as e:
            print(f"Note: Nepali font not available. Using default font. {e}")
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='InvoiceTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1e3a8a'),
            spaceAfter=30,
            alignment=TA_LEFT
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=12,
            textColor=colors.HexColor('#1e3a8a'),
            spaceAfter=10,
            alignment=TA_LEFT
        ))
        
        self.styles.add(ParagraphStyle(
            name='NormalRight',
            parent=self.styles['Normal'],
            alignment=TA_RIGHT
        ))
    
    def _calculate_totals(self, invoice_data):
        """Calculate all financial totals"""
        subtotal = sum(item['amount'] for item in invoice_data.get('items', []))
        
        # Tax on taxable items only
        taxable_amount = sum(
            item['amount'] 
            for idx, item in enumerate(invoice_data.get('items', []))
            if idx in invoice_data.get('taxable_items', [])
        )
        
        tax_rate = invoice_data.get('tax_rate', 0)
        tax_amount = (taxable_amount * tax_rate) / 100
        
        # Discount
        discount = invoice_data.get('discount', 0)
        discount_type = invoice_data.get('discount_type', 'percentage')
        if discount_type == 'percentage':
            discount_amount = (subtotal * discount) / 100
        else:
            discount_amount = discount
        
        # Shipping
        shipping = invoice_data.get('shipping', 0)
        
        # Total
        total = subtotal + tax_amount - discount_amount + shipping
        
        # Amount paid and balance
        amount_paid = invoice_data.get('amount_paid', 0)
        balance_due = total - amount_paid
        
        return {
            'subtotal': subtotal,
            'taxable_amount': taxable_amount,
            'tax_rate': tax_rate,
            'tax_amount': tax_amount,
            'discount': discount_amount,
            'shipping': shipping,
            'total': total,
            'amount_paid': amount_paid,
            'balance_due': balance_due
        }
    
    def _format_currency(self, amount):
        """Format amount as currency"""
        return f"NPR {amount:,.2f}"
    
    def _create_invoice_table(self, invoice_data):
        """Create the line items table"""
        items = invoice_data.get('items', [])
        taxable_items = invoice_data.get('taxable_items', [])
        
        # Table header
        data = [['Item', 'Category', 'Quantity', 'Rate', 'Amount']]
        
        # Table rows
        for idx, item in enumerate(items):
            taxable_mark = " *" if idx in taxable_items else ""
            data.append([
                item.get('name', '') + taxable_mark,
                item.get('category', ''),
                str(item.get('quantity', 0)),
                f"Rs {item.get('rate', 0):,.2f}",
                self._format_currency(item.get('amount', 0))
            ])
        
        # Create table
        table = Table(data, colWidths=[2.5*inch, 1.2*inch, 0.8*inch, 1*inch, 1*inch])
        table.setStyle(TableStyle([
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e3a8a')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            
            # Data rows
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ]))
        
        return table
    
    def generate_pdf(self, invoice_data, language='english', output_dir='generated_pdfs'):
        """Generate PDF invoice"""
        os.makedirs(output_dir, exist_ok=True)
        
        invoice_number = invoice_data.get('invoice_number', 'invoice')
        filename = f"{output_dir}/invoice_{invoice_number}_{language}.pdf"
        
        # Create PDF document
        doc = SimpleDocTemplate(
            filename,
            pagesize=A4,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        story = []
        
        # Logo
        logo_path = invoice_data.get('logo_path')
        if logo_path and os.path.exists(logo_path):
            try:
                # Maintain aspect ratio
                img = Image(logo_path)
                img_width, img_height = img.imageWidth, img.imageHeight
                max_width = 1.5 * inch
                max_height = 1.5 * inch
                
                # Calculate scaling to fit within max dimensions while maintaining aspect ratio
                width_ratio = max_width / img_width
                height_ratio = max_height / img_height
                scale = min(width_ratio, height_ratio)
                
                img = Image(logo_path, width=img_width * scale, height=img_height * scale)
                story.append(img)
            except Exception as e:
                print(f"Error loading logo: {e}")
                # Continue without logo
        
        # Company name
        company_name = invoice_data.get('company_name', '')
        company_name_nepali = invoice_data.get('company_name_nepali', '')
        
        if language == 'nepali' and company_name_nepali:
            story.append(Paragraph(company_name_nepali, self.styles['Normal']))
        elif language == 'both':
            if company_name_nepali:
                story.append(Paragraph(company_name_nepali, self.styles['Normal']))
            if company_name:
                story.append(Paragraph(company_name, self.styles['Normal']))
        else:
            if company_name:
                story.append(Paragraph(company_name, self.styles['Normal']))
        
        story.append(Spacer(1, 0.2*inch))
        
        # Invoice title
        title = "INVOICE"
        if language == 'nepali':
            title = "चलानी"  # Invoice in Nepali (Devanagari)
        elif language == 'both':
            title = "INVOICE / चलानी"
        
        story.append(Paragraph(title, self.styles['InvoiceTitle']))
        story.append(Spacer(1, 0.3*inch))
        
        # Invoice details
        col1_data = []
        col2_data = []
        
        # Left column
        col1_data.append(("Invoice Number:", invoice_data.get('invoice_number', '')))
        col1_data.append(("Date:", invoice_data.get('date', '')))
        col1_data.append(("Payment Terms:", invoice_data.get('payment_terms', '')))
        if invoice_data.get('po_number'):
            col1_data.append(("PO Number:", invoice_data.get('po_number', '')))
        
        # Right column
        col2_data.append(("Bill To:", invoice_data.get('billed_to', '')))
        if invoice_data.get('ship_to'):
            col2_data.append(("Ship To:", invoice_data.get('ship_to', '')))
        if invoice_data.get('due_date'):
            col2_data.append(("Due Date:", invoice_data.get('due_date', '')))
        
        # Create two-column table for invoice details
        details_data = []
        max_rows = max(len(col1_data), len(col2_data))
        for i in range(max_rows):
            row = [
                col1_data[i][0] + " " + col1_data[i][1] if i < len(col1_data) else "",
                col2_data[i][0] + " " + col2_data[i][1] if i < len(col2_data) else ""
            ]
            details_data.append(row)
        
        details_table = Table(details_data, colWidths=[3.5*inch, 3.5*inch])
        details_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        story.append(details_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Line items table
        story.append(self._create_invoice_table(invoice_data))
        
        # Add note about taxable items if any exist
        if invoice_data.get('taxable_items'):
            story.append(Spacer(1, 0.1*inch))
            story.append(Paragraph("<i>* Taxable items</i>", self.styles['Normal']))
        
        story.append(Spacer(1, 0.2*inch))
        
        # Calculate totals
        totals = self._calculate_totals(invoice_data)
        
        # Summary section
        summary_data = [
            ['', ''],
            ['Subtotal:', self._format_currency(totals['subtotal'])],
        ]
        
        if totals['tax_amount'] > 0:
            summary_data.append([
                f"Tax ({totals['tax_rate']}% on taxable items):",
                self._format_currency(totals['tax_amount'])
            ])
        
        if totals['discount'] > 0:
            summary_data.append([
                'Discount:',
                self._format_currency(totals['discount'])
            ])
        
        if totals['shipping'] > 0:
            summary_data.append([
                'Shipping:',
                self._format_currency(totals['shipping'])
            ])
        
        summary_data.append(['', ''])
        summary_data.append([
            '<b>Total:</b>',
            f"<b>{self._format_currency(totals['total'])}</b>"
        ])
        summary_data.append([
            'Amount Paid:',
            self._format_currency(totals['amount_paid'])
        ])
        summary_data.append([
            '<b>Balance Due:</b>',
            f"<b>{self._format_currency(totals['balance_due'])}</b>"
        ])
        
        summary_table = Table(summary_data, colWidths=[4*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('FONTNAME', (0, -2), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -2), (-1, -1), 11),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Notes
        if invoice_data.get('notes'):
            story.append(Paragraph("<b>Notes:</b>", self.styles['SectionHeader']))
            story.append(Paragraph(invoice_data['notes'], self.styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
        
        # Terms
        if invoice_data.get('terms'):
            story.append(Paragraph("<b>Terms:</b>", self.styles['SectionHeader']))
            story.append(Paragraph(invoice_data['terms'], self.styles['Normal']))
        
        # Build PDF
        doc.build(story)
        return filename

