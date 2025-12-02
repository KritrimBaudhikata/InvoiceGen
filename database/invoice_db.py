"""
Database operations for invoices using Supabase.
Falls back to JSON storage if Supabase is not configured.
"""
from typing import List, Dict, Optional
from datetime import datetime
import json
from pathlib import Path
from config.database import db_config
from database.json_fallback import JSONInvoiceManager

class InvoiceDB:
    """Database manager for invoices with Supabase support"""
    
    def __init__(self):
        self.use_supabase = db_config.is_supabase_enabled()
        if self.use_supabase:
            self.client = db_config.get_client()
        else:
            # Fallback to JSON storage
            self.json_manager = JSONInvoiceManager()
    
    def save_invoice(self, invoice_data: Dict) -> str:
        """Save or update an invoice"""
        if self.use_supabase:
            return self._save_to_supabase(invoice_data)
        else:
            return self.json_manager.save_invoice(invoice_data)
    
    def _save_to_supabase(self, invoice_data: Dict) -> str:
        """Save invoice to Supabase"""
        invoice_id = invoice_data.get('id')
        items = invoice_data.pop('items', [])
        taxable_items = invoice_data.pop('taxable_items', [])
        
        # Prepare invoice data
        invoice_record = {
            'invoice_number': invoice_data.get('invoice_number', ''),
            'company_name': invoice_data.get('company_name', ''),
            'company_name_nepali': invoice_data.get('company_name_nepali', ''),
            'company_registered_number': invoice_data.get('company_registered_number', ''),
            'billed_to': invoice_data.get('billed_to', ''),
            'ship_to': invoice_data.get('ship_to', ''),
            'date': invoice_data.get('date', ''),
            'payment_terms': invoice_data.get('payment_terms', ''),
            'due_date': invoice_data.get('due_date') or None,
            'po_number': invoice_data.get('po_number', ''),
            'notes': invoice_data.get('notes', ''),
            'terms': invoice_data.get('terms', ''),
            'tax_rate': float(invoice_data.get('tax_rate', 0)),
            'discount': float(invoice_data.get('discount', 0)),
            'discount_type': invoice_data.get('discount_type', 'percentage'),
            'shipping': float(invoice_data.get('shipping', 0)),
            'amount_paid': float(invoice_data.get('amount_paid', 0)),
            'logo_path': invoice_data.get('logo_path', ''),
            'categories': json.dumps(invoice_data.get('categories', [])),
            'bank_account_details': invoice_data.get('bank_account_details', ''),
            'bank_name': invoice_data.get('bank_name', ''),
            'account_name': invoice_data.get('account_name', ''),
            'account_number': invoice_data.get('account_number', '')
        }
        
        try:
            if invoice_id:
                # Update existing invoice
                self.client.table('invoices').update(invoice_record).eq('id', invoice_id).execute()
                # Delete old items
                self.client.table('invoice_items').delete().eq('invoice_id', invoice_id).execute()
                invoice_uuid = invoice_id
            else:
                # Create new invoice
                result = self.client.table('invoices').insert(invoice_record).execute()
                invoice_uuid = result.data[0]['id']
            
            # Insert items
            if items:
                items_data = []
                for idx, item in enumerate(items):
                    items_data.append({
                        'invoice_id': invoice_uuid,
                        'name': item.get('name', ''),
                        'category': item.get('category', ''),
                        'quantity': float(item.get('quantity', 0)),
                        'rate': float(item.get('rate', 0)),
                        'amount': float(item.get('amount', 0)),
                        'is_taxable': idx in taxable_items,
                        'item_order': idx
                    })
                
                if items_data:
                    self.client.table('invoice_items').insert(items_data).execute()
            
            return str(invoice_uuid)
        except Exception as e:
            print(f"Error saving to Supabase: {e}")
            raise
    
    def get_invoice(self, invoice_id: str) -> Optional[Dict]:
        """Get a specific invoice by ID"""
        if self.use_supabase:
            return self._get_from_supabase(invoice_id)
        else:
            return self.json_manager.get_invoice(invoice_id)
    
    def _get_from_supabase(self, invoice_id: str) -> Optional[Dict]:
        """Get invoice from Supabase"""
        try:
            # Get invoice
            invoice_result = self.client.table('invoices').select('*').eq('id', invoice_id).execute()
            if not invoice_result.data:
                return None
            
            invoice = invoice_result.data[0]
            
            # Get items
            items_result = self.client.table('invoice_items').select('*').eq('invoice_id', invoice_id).order('item_order').execute()
            items = []
            taxable_items = []
            
            for idx, item in enumerate(items_result.data):
                items.append({
                    'name': item['name'],
                    'category': item.get('category', ''),
                    'quantity': float(item['quantity']),
                    'rate': float(item['rate']),
                    'amount': float(item['amount'])
                })
                if item.get('is_taxable', False):
                    taxable_items.append(idx)
            
            # Reconstruct invoice data
            invoice_data = {
                'id': str(invoice['id']),
                'invoice_number': invoice['invoice_number'],
                'company_name': invoice.get('company_name', ''),
                'company_name_nepali': invoice.get('company_name_nepali', ''),
                'company_registered_number': invoice.get('company_registered_number', ''),
                'billed_to': invoice.get('billed_to', ''),
                'ship_to': invoice.get('ship_to', ''),
                'date': invoice['date'],
                'payment_terms': invoice.get('payment_terms', ''),
                'due_date': invoice.get('due_date', '') or '',
                'po_number': invoice.get('po_number', ''),
                'notes': invoice.get('notes', ''),
                'terms': invoice.get('terms', ''),
                'tax_rate': float(invoice.get('tax_rate', 0)),
                'taxable_items': taxable_items,
                'discount': float(invoice.get('discount', 0)),
                'discount_type': invoice.get('discount_type', 'percentage'),
                'shipping': float(invoice.get('shipping', 0)),
                'amount_paid': float(invoice.get('amount_paid', 0)),
                'logo_path': invoice.get('logo_path', ''),
                'categories': json.loads(invoice.get('categories', '[]')),
                'bank_account_details': invoice.get('bank_account_details', ''),
                'bank_name': invoice.get('bank_name', ''),
                'account_name': invoice.get('account_name', ''),
                'account_number': invoice.get('account_number', ''),
                'items': items
            }
            
            return invoice_data
        except Exception as e:
            print(f"Error getting invoice from Supabase: {e}")
            return None
    
    def delete_invoice(self, invoice_id: str) -> bool:
        """Delete an invoice"""
        if self.use_supabase:
            try:
                self.client.table('invoices').delete().eq('id', invoice_id).execute()
                return True
            except Exception as e:
                print(f"Error deleting invoice: {e}")
                return False
        else:
            return self.json_manager.delete_invoice(invoice_id)
    
    def get_invoices_by_month(self) -> Dict[str, List[Dict]]:
        """Get all invoices grouped by month"""
        if self.use_supabase:
            return self._get_invoices_by_month_supabase()
        else:
            return self.json_manager.get_invoices_by_month()
    
    def _get_invoices_by_month_supabase(self) -> Dict[str, List[Dict]]:
        """Get invoices grouped by month from Supabase"""
        try:
            result = self.client.table('invoices').select('id, invoice_number, date, billed_to').order('date', desc=True).execute()
            invoices_by_month = {}
            
            for invoice in result.data:
                date_str = invoice.get('date', '')
                if date_str:
                    try:
                        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                        month_key = date_obj.strftime('%B %Y')
                        
                        if month_key not in invoices_by_month:
                            invoices_by_month[month_key] = []
                        
                        # Get full invoice data
                        full_invoice = self.get_invoice(str(invoice['id']))
                        if full_invoice:
                            invoices_by_month[month_key].append(full_invoice)
                    except ValueError:
                        if "Unknown" not in invoices_by_month:
                            invoices_by_month["Unknown"] = []
                        full_invoice = self.get_invoice(str(invoice['id']))
                        if full_invoice:
                            invoices_by_month["Unknown"].append(full_invoice)
            
            return invoices_by_month
        except Exception as e:
            print(f"Error getting invoices by month: {e}")
            return {}

