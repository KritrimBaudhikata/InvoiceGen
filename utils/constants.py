"""
Application constants and default values.
"""

# Default invoice data structure
DEFAULT_INVOICE_DATA = {
    'invoice_number': '',
    'company_name': '',
    'company_name_nepali': '',
    'billed_to': '',
    'ship_to': '',
    'date': '',
    'payment_terms': '',
    'due_date': '',
    'po_number': '',
    'items': [],
    'notes': '',
    'terms': '',
    'tax_rate': 0,
    'taxable_items': [],
    'discount': 0,
    'discount_type': 'percentage',  # 'percentage' or 'fixed'
    'shipping': 0,
    'amount_paid': 0,
    'logo_path': None,
    'categories': []
}

# Supported image formats for logo upload
SUPPORTED_IMAGE_FORMATS = ['png', 'jpg', 'jpeg']

# PDF generation settings
PDF_OUTPUT_DIR = 'generated_pdfs'
UPLOADS_DIR = 'uploads'

# Date format
DATE_FORMAT = '%Y-%m-%d'

