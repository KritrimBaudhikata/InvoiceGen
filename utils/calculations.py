"""
Financial calculations for invoices.
"""
from typing import Dict, List

def calculate_totals(invoice_data: Dict) -> Dict[str, float]:
    """
    Calculate all financial totals for an invoice.
    
    Args:
        invoice_data: Dictionary containing invoice data
        
    Returns:
        Dictionary with calculated totals
    """
    items = invoice_data.get('items', [])
    taxable_items = invoice_data.get('taxable_items', [])
    
    # Calculate subtotal
    subtotal = sum(item.get('amount', 0) for item in items)
    
    # Calculate taxable amount (only on selected items)
    taxable_amount = sum(
        item.get('amount', 0)
        for idx, item in enumerate(items)
        if idx in taxable_items
    )
    
    # Calculate tax
    tax_rate = float(invoice_data.get('tax_rate', 0))
    tax_amount = (taxable_amount * tax_rate) / 100
    
    # Calculate discount
    discount = float(invoice_data.get('discount', 0))
    discount_type = invoice_data.get('discount_type', 'percentage')
    
    if discount_type == 'percentage':
        discount_amount = (subtotal * discount) / 100
    else:
        discount_amount = discount
    
    # Shipping
    shipping = float(invoice_data.get('shipping', 0))
    
    # Total
    total = subtotal + tax_amount - discount_amount + shipping
    
    # Amount paid and balance
    amount_paid = float(invoice_data.get('amount_paid', 0))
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

def format_currency(amount: float) -> str:
    """Format amount as currency string"""
    return f"NPR {amount:,.2f}"

