"""
Legacy invoice manager - now wraps the new database system.
This file is kept for backward compatibility.
"""
from database.invoice_db import InvoiceDB

class InvoiceManager:
    """Legacy wrapper for InvoiceDB"""
    
    def __init__(self, data_dir="invoices"):
        self.db = InvoiceDB()
    
    def save_invoice(self, invoice_data):
        """Save or update an invoice"""
        return self.db.save_invoice(invoice_data)
    
    def get_invoice(self, invoice_id):
        """Get a specific invoice by ID"""
        return self.db.get_invoice(invoice_id)
    
    def delete_invoice(self, invoice_id):
        """Delete an invoice by ID"""
        return self.db.delete_invoice(invoice_id)
    
    def get_invoices_by_month(self):
        """Get all invoices grouped by month"""
        return self.db.get_invoices_by_month()
