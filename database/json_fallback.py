"""
JSON-based fallback storage for invoices when Supabase is not available.
This is used for local development or when Supabase is not configured.
"""
import json
import os
from datetime import datetime
from pathlib import Path
import hashlib
from typing import Dict, List, Optional

class JSONInvoiceManager:
    """JSON-based invoice storage manager"""
    
    def __init__(self, data_dir="invoices"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.invoices_file = self.data_dir / "invoices.json"
        self._ensure_invoices_file()
    
    def _ensure_invoices_file(self):
        """Create invoices.json if it doesn't exist"""
        if not self.invoices_file.exists():
            with open(self.invoices_file, 'w') as f:
                json.dump([], f)
    
    def _load_invoices(self) -> List[Dict]:
        """Load all invoices from JSON file"""
        try:
            with open(self.invoices_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_invoices(self, invoices: List[Dict]):
        """Save invoices to JSON file"""
        with open(self.invoices_file, 'w') as f:
            json.dump(invoices, f, indent=2)
    
    def _generate_id(self, invoice_data: Dict) -> str:
        """Generate a unique ID for an invoice"""
        timestamp = datetime.now().isoformat()
        invoice_str = f"{invoice_data.get('invoice_number', '')}_{timestamp}"
        return hashlib.md5(invoice_str.encode()).hexdigest()
    
    def save_invoice(self, invoice_data: Dict) -> str:
        """Save or update an invoice"""
        invoices = self._load_invoices()
        
        invoice_id = invoice_data.get('id')
        if invoice_id:
            # Update existing invoice
            for idx, inv in enumerate(invoices):
                if inv.get('id') == invoice_id:
                    invoice_data['updated_at'] = datetime.now().isoformat()
                    invoices[idx] = invoice_data
                    self._save_invoices(invoices)
                    return invoice_id
        
        # Create new invoice
        invoice_id = self._generate_id(invoice_data)
        invoice_data['id'] = invoice_id
        invoice_data['created_at'] = datetime.now().isoformat()
        invoice_data['updated_at'] = datetime.now().isoformat()
        
        invoices.append(invoice_data)
        self._save_invoices(invoices)
        return invoice_id
    
    def get_invoice(self, invoice_id: str) -> Optional[Dict]:
        """Get a specific invoice by ID"""
        invoices = self._load_invoices()
        for invoice in invoices:
            if invoice.get('id') == invoice_id:
                return invoice
        return None
    
    def delete_invoice(self, invoice_id: str) -> bool:
        """Delete an invoice by ID"""
        invoices = self._load_invoices()
        invoices = [inv for inv in invoices if inv.get('id') != invoice_id]
        self._save_invoices(invoices)
        return True
    
    def get_invoices_by_month(self) -> Dict[str, List[Dict]]:
        """Group invoices by month"""
        invoices = self._load_invoices()
        invoices_by_month = {}
        
        for invoice in invoices:
            date_str = invoice.get('date', '')
            if date_str:
                try:
                    date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                    month_key = date_obj.strftime('%B %Y')
                    
                    if month_key not in invoices_by_month:
                        invoices_by_month[month_key] = []
                    invoices_by_month[month_key].append(invoice)
                except ValueError:
                    if "Unknown" not in invoices_by_month:
                        invoices_by_month["Unknown"] = []
                    invoices_by_month["Unknown"].append(invoice)
        
        # Sort invoices within each month by date (newest first)
        for month in invoices_by_month:
            invoices_by_month[month].sort(
                key=lambda x: x.get('date', ''),
                reverse=True
            )
        
        return invoices_by_month

