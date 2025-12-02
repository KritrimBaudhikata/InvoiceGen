"""
Application constants and default values.
"""

# Default invoice data structure
DEFAULT_INVOICE_DATA = {
    'invoice_number': '',
    'company_name': '',
    'company_name_nepali': '',
    'company_registered_number': '',  # Company registration number
    'billed_to': '',
    'ship_to': '',
    'date': '',
    'payment_terms': '',
    'due_date': '',
    'po_number': '',
    'items': [],
    'notes': '',
    'terms': '',
    'tax_rate': 0.0,  # Ensure float type
    'taxable_items': [],
    'discount': 0.0,  # Ensure float type
    'discount_type': 'percentage',  # 'percentage' or 'fixed'
    'shipping': 0.0,  # Ensure float type
    'amount_paid': 0.0,  # Ensure float type
    'logo_path': None,
    'categories': [],
    'bank_account_details': ''  # Bank account information
}

# Supported image formats for logo upload
SUPPORTED_IMAGE_FORMATS = ['png', 'jpg', 'jpeg']

# PDF generation settings
PDF_OUTPUT_DIR = 'generated_pdfs'
UPLOADS_DIR = 'uploads'

# Date format
DATE_FORMAT = '%Y-%m-%d'

