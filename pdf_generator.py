from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
import os
from pathlib import Path
import re

class PDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.nepali_font_available = False
        self._setup_fonts()
        self._setup_custom_styles()
    
    def _setup_fonts(self):
        """Setup fonts including Nepali font if available"""
        try:
            # Try Preeti font first
            font_path = Path("fonts/Preeti.ttf")
            if font_path.exists():
                pdfmetrics.registerFont(TTFont('Nepali', str(font_path)))
                addMapping('Nepali', 0, 0, 'Nepali')
                self.nepali_font_available = True
            else:
                # Try other common Nepali fonts
                for font_file in ['NotoSansDevanagari-Regular.ttf', 'Mangal.ttf', 'Kalimati.ttf']:
                    font_path = Path(f"fonts/{font_file}")
                    if font_path.exists():
                        pdfmetrics.registerFont(TTFont('Nepali', str(font_path)))
                        addMapping('Nepali', 0, 0, 'Nepali')
                        self.nepali_font_available = True
                        break
        except Exception as e:
            print(f"Note: Nepali font not available. Using default font. {e}")
            self.nepali_font_available = False
    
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
            name='CompanyName',
            parent=self.styles['Normal'],
            fontSize=11,
            alignment=TA_CENTER,
            spaceAfter=5
        ))
        
        # Nepali text style
        nepali_style = ParagraphStyle(
            name='NepaliText',
            parent=self.styles['Normal'],
            fontSize=11,
            alignment=TA_CENTER,
            spaceAfter=5
        )
        if self.nepali_font_available:
            nepali_style.fontName = 'Nepali'
        self.styles.add(nepali_style)
        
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
        
        self.styles.add(ParagraphStyle(
            name='Bold',
            parent=self.styles['Normal'],
            fontName='Helvetica-Bold'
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
        """Create the line items table grouped by category"""
        items = invoice_data.get('items', [])
        taxable_items = invoice_data.get('taxable_items', [])
        
        # Group items by category
        items_by_category = {}
        uncategorized_items = []
        
        for idx, item in enumerate(items):
            category = item.get('category', '').strip()
            if category:
                if category not in items_by_category:
                    items_by_category[category] = []
                items_by_category[category].append((idx, item))
            else:
                uncategorized_items.append((idx, item))
        
        # Build table data
        all_tables = []
        
        # Process categorized items
        for category, category_items in items_by_category.items():
            # Category header row
            category_header = Table(
                [[f"Category: {category}"]],
                colWidths=[6.5*inch]
            )
            category_header.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e0e0e0')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('ALIGN', (0, 0), (-1, 0), 'LEFT'),
                ('LEFTPADDING', (0, 0), (-1, 0), 8),
                ('RIGHTPADDING', (0, 0), (-1, 0), 8),
                ('TOPPADDING', (0, 0), (-1, 0), 6),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ]))
            all_tables.append(category_header)
            
            # Items table for this category
            data = [['Item', 'Quantity', 'Rate', 'Amount']]
            
            for idx, item in category_items:
                taxable_mark = " *" if idx in taxable_items else ""
                data.append([
                    item.get('name', '') + taxable_mark,
                    str(item.get('quantity', 0)),
                    f"Rs {item.get('rate', 0):,.2f}",
                    self._format_currency(item.get('amount', 0))
                ])
            
            table = Table(data, colWidths=[3.5*inch, 0.8*inch, 1*inch, 1.2*inch])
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
            all_tables.append(table)
            all_tables.append(Spacer(1, 0.1*inch))
        
        # Process uncategorized items
        if uncategorized_items:
            data = [['Item', 'Quantity', 'Rate', 'Amount']]
            
            for idx, item in uncategorized_items:
                taxable_mark = " *" if idx in taxable_items else ""
                data.append([
                    item.get('name', '') + taxable_mark,
                    str(item.get('quantity', 0)),
                    f"Rs {item.get('rate', 0):,.2f}",
                    self._format_currency(item.get('amount', 0))
                ])
            
            table = Table(data, colWidths=[3.5*inch, 0.8*inch, 1*inch, 1.2*inch])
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
            all_tables.append(table)
        
        return all_tables
    
    def _format_terms_as_list(self, terms_text):
        """Format terms text as a bulleted list"""
        if not terms_text:
            return []
        
        lines = []
        current_section = None
        
        for line in terms_text.split('\n'):
            line = line.strip()
            if not line:
                continue
            
            # Check if it's a section header (ends with colon)
            if line.endswith(':'):
                if current_section:
                    lines.append(Spacer(1, 0.1*inch))
                current_section = line
                lines.append(Paragraph(f"<b>{current_section}</b>", self.styles['Normal']))
            elif line.startswith('-'):
                # Bullet point
                lines.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;{line}", self.styles['Normal']))
            else:
                # Regular text, add bullet
                lines.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;- {line}", self.styles['Normal']))
        
        return lines
    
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
        
        # Logo - centered
        logo_path = invoice_data.get('logo_path')
        if logo_path and os.path.exists(logo_path):
            try:
                img = Image(logo_path)
                img_width, img_height = img.imageWidth, img.imageHeight
                max_width = 1.5 * inch
                max_height = 1.5 * inch
                
                width_ratio = max_width / img_width
                height_ratio = max_height / img_height
                scale = min(width_ratio, height_ratio)
                
                img = Image(logo_path, width=img_width * scale, height=img_height * scale)
                # Center the logo
                from reportlab.platypus import PageBreak
                story.append(Spacer(1, 0.1*inch))
                # We'll center it by using a table
                logo_table = Table([[img]], colWidths=[6.5*inch])
                logo_table.setStyle(TableStyle([
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ]))
                story.append(logo_table)
            except Exception as e:
                print(f"Error loading logo: {e}")
        
        # Company name - centered
        company_name = invoice_data.get('company_name', '')
        company_name_nepali = invoice_data.get('company_name_nepali', '')
        company_registered_number = invoice_data.get('company_registered_number', '')
        
        # Always show both names if available, centered
        if company_name_nepali:
            # Use Nepali font style if available, otherwise use regular
            if self.nepali_font_available:
                story.append(Paragraph(company_name_nepali, self.styles['NepaliText']))
            else:
                # Try to display with Unicode support
                story.append(Paragraph(company_name_nepali, self.styles['CompanyName']))
        if company_name:
            story.append(Paragraph(company_name, self.styles['CompanyName']))
        if company_registered_number:
            story.append(Paragraph(f"Reg. No.: {company_registered_number}", self.styles['CompanyName']))
        
        story.append(Spacer(1, 0.2*inch))
        
        # Invoice title
        title = "INVOICE"
        if language == 'nepali':
            title = "चलानी"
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
        
        # Line items tables (grouped by category)
        item_tables = self._create_invoice_table(invoice_data)
        for table in item_tables:
            story.append(table)
        
        # Add note about taxable items if any exist
        if invoice_data.get('taxable_items'):
            story.append(Spacer(1, 0.1*inch))
            story.append(Paragraph("* Taxable items", self.styles['Normal']))
        
        story.append(Spacer(1, 0.2*inch))
        
        # Calculate totals
        totals = self._calculate_totals(invoice_data)
        
        # Summary section - using proper bold styling instead of <b> tags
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
        # Use "Grand Total" instead of "Total"
        summary_data.append([
            'Grand Total:',
            self._format_currency(totals['total'])
        ])
        summary_data.append([
            'Amount Paid:',
            self._format_currency(totals['amount_paid'])
        ])
        summary_data.append([
            'Balance Due:',
            self._format_currency(totals['balance_due'])
        ])
        
        summary_table = Table(summary_data, colWidths=[4*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            # Bold styling for Grand Total and Balance Due rows
            ('FONTNAME', (0, -3), (-1, -3), 'Helvetica-Bold'),  # Grand Total
            ('FONTSIZE', (0, -3), (-1, -3), 11),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),  # Balance Due
            ('FONTSIZE', (0, -1), (-1, -1), 11),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Bank account details - formatted on separate lines
        bank_name = invoice_data.get('bank_name', '')
        account_name = invoice_data.get('account_name', '')
        account_number = invoice_data.get('account_number', '')
        
        # Also check legacy bank_account_details field for backward compatibility
        if not bank_name and invoice_data.get('bank_account_details'):
            # Try to parse from legacy format
            details = invoice_data['bank_account_details']
            # Simple parsing - look for common patterns
            if 'Bank Name:' in details:
                parts = details.split('Bank Name:')
                if len(parts) > 1:
                    bank_part = parts[1].split('Account')[0].strip()
                    bank_name = bank_part
            if 'Account Number:' in details:
                parts = details.split('Account Number:')
                if len(parts) > 1:
                    account_number = parts[1].strip()
            if 'Account Name:' in details:
                parts = details.split('Account Name:')
                if len(parts) > 1:
                    account_name = parts[1].split('Account Number')[0].strip()
        
        if bank_name or account_name or account_number:
            story.append(Paragraph("Bank Account Details:", self.styles['SectionHeader']))
            if bank_name:
                story.append(Paragraph(f"Bank Name: {bank_name}", self.styles['Normal']))
            if account_name:
                story.append(Paragraph(f"Account Name: {account_name}", self.styles['Normal']))
            if account_number:
                story.append(Paragraph(f"Account Number: {account_number}", self.styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
        
        # Notes
        if invoice_data.get('notes'):
            story.append(Paragraph("Notes:", self.styles['SectionHeader']))
            story.append(Paragraph(invoice_data['notes'], self.styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
        
        # Terms - formatted as list
        if invoice_data.get('terms'):
            story.append(Paragraph("Terms:", self.styles['SectionHeader']))
            terms_list = self._format_terms_as_list(invoice_data['terms'])
            for term_item in terms_list:
                story.append(term_item)
        
        # Build PDF
        doc.build(story)
        return filename
