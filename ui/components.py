"""
Reusable UI components for the invoice generator.
"""
import streamlit as st
from datetime import datetime
from typing import Dict, List

def render_invoice_form(invoice_data: Dict, on_save, on_generate_pdf, on_reset):
    """Render the main invoice creation form"""
    st.title("Create New Invoice")
    
    # Main form layout
    col1, col2 = st.columns([2, 1])
    
    with col1:
        render_company_section(invoice_data)
        render_invoice_details_section(invoice_data)
        render_billing_section(invoice_data)
        render_items_section(invoice_data)
        render_notes_terms_section(invoice_data)
    
    with col2:
        render_financial_summary(invoice_data, on_save, on_generate_pdf, on_reset)

def render_company_section(invoice_data: Dict):
    """Render company logo and information section"""
    st.subheader("Company Logo")
    uploaded_logo = st.file_uploader("Upload Logo", type=['png', 'jpg', 'jpeg'], key="logo_upload")
    if uploaded_logo:
        import os
        os.makedirs('uploads', exist_ok=True)
        logo_path = f"uploads/logo_{datetime.now().timestamp()}.{uploaded_logo.name.split('.')[-1]}"
        with open(logo_path, "wb") as f:
            f.write(uploaded_logo.getbuffer())
        invoice_data['logo_path'] = logo_path
        st.image(logo_path, width=150)
    
    st.subheader("Company Information")
    invoice_data['company_name'] = st.text_input(
        "Company Name (English)",
        value=invoice_data.get('company_name', '')
    )
    invoice_data['company_name_nepali'] = st.text_input(
        "Company Name (Nepali)",
        value=invoice_data.get('company_name_nepali', '')
    )

def render_invoice_details_section(invoice_data: Dict):
    """Render invoice details section"""
    st.subheader("Invoice Details")
    col_inv1, col_inv2 = st.columns(2)
    with col_inv1:
        invoice_data['invoice_number'] = st.text_input(
            "Invoice Number",
            value=invoice_data.get('invoice_number', '')
        )
        date_value = st.date_input(
            "Date",
            value=datetime.strptime(invoice_data['date'], '%Y-%m-%d').date() if invoice_data.get('date') and len(invoice_data.get('date', '')) == 10 else datetime.now().date()
        )
        invoice_data['date'] = date_value.strftime('%Y-%m-%d')
        invoice_data['payment_terms'] = st.text_input(
            "Payment Terms",
            value=invoice_data.get('payment_terms', '')
        )
    with col_inv2:
        invoice_data['po_number'] = st.text_input(
            "PO Number",
            value=invoice_data.get('po_number', '')
        )
        due_date_value = st.date_input(
            "Due Date",
            value=datetime.strptime(invoice_data['due_date'], '%Y-%m-%d').date() if invoice_data.get('due_date') and len(invoice_data.get('due_date', '')) == 10 else datetime.now().date()
        )
        invoice_data['due_date'] = due_date_value.strftime('%Y-%m-%d')

def render_billing_section(invoice_data: Dict):
    """Render billing information section"""
    st.subheader("Billing Information")
    invoice_data['billed_to'] = st.text_input(
        "Bill To",
        value=invoice_data.get('billed_to', '')
    )
    invoice_data['ship_to'] = st.text_input(
        "Ship To (optional)",
        value=invoice_data.get('ship_to', '')
    )

def render_items_section(invoice_data: Dict):
    """Render line items section"""
    st.subheader("Line Items")
    
    # Categories management
    with st.expander("Manage Categories"):
        new_category = st.text_input("Add New Category")
        if st.button("Add Category"):
            if new_category and new_category not in invoice_data.get('categories', []):
                if 'categories' not in invoice_data:
                    invoice_data['categories'] = []
                invoice_data['categories'].append(new_category)
                st.rerun()
        
        if invoice_data.get('categories'):
            st.write("Existing Categories:")
            for cat in invoice_data['categories']:
                col_cat1, col_cat2 = st.columns([3, 1])
                with col_cat1:
                    st.write(f"- {cat}")
                with col_cat2:
                    if st.button("Delete", key=f"del_cat_{cat}"):
                        invoice_data['categories'].remove(cat)
                        st.rerun()
    
    # Display items
    if invoice_data.get('items'):
        st.write("**Current Items:** (Items marked with * are taxable)")
        for idx, item in enumerate(invoice_data['items']):
            is_taxable = idx in invoice_data.get('taxable_items', [])
            item_display_name = f"{item['name']} {'*' if is_taxable else ''}"
            with st.container():
                col_item1, col_item2, col_item3, col_item4, col_item5, col_item6 = st.columns([3, 1, 1, 1, 1, 1])
                with col_item1:
                    st.text_input("Item", value=item_display_name, key=f"item_name_{idx}", disabled=True)
                with col_item2:
                    st.text_input("Category", value=item.get('category', ''), key=f"item_cat_{idx}", disabled=True)
                with col_item3:
                    st.text_input("Qty", value=str(item['quantity']), key=f"item_qty_{idx}", disabled=True)
                with col_item4:
                    st.text_input("Rate", value=f"Rs {item['rate']:,.2f}", key=f"item_rate_{idx}", disabled=True)
                with col_item5:
                    st.text_input("Amount", value=f"NPR {item['amount']:,.2f}", key=f"item_amt_{idx}", disabled=True)
                with col_item6:
                    if st.button("🗑️", key=f"del_item_{idx}", help="Delete item"):
                        invoice_data['items'].pop(idx)
                        taxable_items = invoice_data.get('taxable_items', [])
                        invoice_data['taxable_items'] = [
                            i if i < idx else i - 1 
                            for i in taxable_items if i != idx
                        ]
                        st.rerun()
    
    # Add new item
    with st.expander("Add New Line Item", expanded=True):
        new_item_name = st.text_input("Item Name", key="new_item_name")
        new_item_category = st.selectbox(
            "Category",
            [""] + invoice_data.get('categories', []),
            key="new_item_category"
        )
        col_new1, col_new2 = st.columns(2)
        with col_new1:
            new_item_qty = st.number_input("Quantity", min_value=0.0, value=1.0, step=0.1, key="new_item_qty")
            new_item_rate = st.number_input("Rate (Rs)", min_value=0.0, value=0.0, step=0.01, key="new_item_rate")
        with col_new2:
            new_item_taxable = st.checkbox("Taxable", key="new_item_taxable")
        
        if st.button("Add Item"):
            if new_item_name:
                amount = new_item_qty * new_item_rate
                item_idx = len(invoice_data.get('items', []))
                if 'items' not in invoice_data:
                    invoice_data['items'] = []
                invoice_data['items'].append({
                    'name': new_item_name,
                    'category': new_item_category,
                    'quantity': new_item_qty,
                    'rate': new_item_rate,
                    'amount': amount
                })
                if new_item_taxable:
                    if 'taxable_items' not in invoice_data:
                        invoice_data['taxable_items'] = []
                    invoice_data['taxable_items'].append(item_idx)
                st.rerun()

def render_notes_terms_section(invoice_data: Dict):
    """Render notes and terms section"""
    st.subheader("Notes & Terms")
    invoice_data['notes'] = st.text_area(
        "Notes",
        value=invoice_data.get('notes', ''),
        height=100
    )
    invoice_data['terms'] = st.text_area(
        "Terms",
        value=invoice_data.get('terms', ''),
        height=100
    )

def render_financial_summary(invoice_data: Dict, on_save, on_generate_pdf, on_reset):
    """Render financial summary and action buttons"""
    from utils.calculations import calculate_totals, format_currency
    
    st.subheader("Financial Summary")
    
    totals = calculate_totals(invoice_data)
    
    invoice_data['tax_rate'] = st.number_input(
        "Tax Rate (%)",
        min_value=0.0,
        max_value=100.0,
        value=invoice_data.get('tax_rate', 0.0),
        step=0.1
    )
    
    st.write(f"**Subtotal:** {format_currency(totals['subtotal'])}")
    st.write(f"**Taxable Amount:** {format_currency(totals['taxable_amount'])}")
    st.write(f"**Tax ({invoice_data.get('tax_rate', 0)}%):** {format_currency(totals['tax_amount'])}")
    
    # Discount
    col_disc1, col_disc2 = st.columns(2)
    with col_disc1:
        invoice_data['discount'] = st.number_input(
            "Discount",
            min_value=0.0,
            value=invoice_data.get('discount', 0.0),
            step=0.01
        )
    with col_disc2:
        invoice_data['discount_type'] = st.selectbox(
            "Type",
            ['percentage', 'fixed'],
            index=0 if invoice_data.get('discount_type') == 'percentage' else 1
        )
    
    st.write(f"**Discount:** {format_currency(totals['discount'])}")
    
    # Shipping
    invoice_data['shipping'] = st.number_input(
        "Shipping Cost",
        min_value=0.0,
        value=invoice_data.get('shipping', 0.0),
        step=0.01
    )
    
    # Recalculate with updated values
    totals = calculate_totals(invoice_data)
    
    st.write(f"**Total:** {format_currency(totals['total'])}")
    
    # Amount paid and balance
    invoice_data['amount_paid'] = st.number_input(
        "Amount Paid",
        min_value=0.0,
        value=invoice_data.get('amount_paid', 0.0),
        step=0.01
    )
    
    totals = calculate_totals(invoice_data)
    st.write(f"**Balance Due:** {format_currency(totals['balance_due'])}")
    
    # PDF language selection
    st.subheader("PDF Export Options")
    pdf_language = st.selectbox(
        "Language",
        ["English", "Nepali", "Both"],
        key="pdf_language"
    )
    
    # Action buttons
    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("💾 Save Invoice", use_container_width=True):
            on_save(invoice_data)
    with col_btn2:
        if st.button("📄 Generate PDF", use_container_width=True):
            on_generate_pdf(invoice_data, pdf_language.lower())
    
    if st.button("🔄 Reset Form", use_container_width=True):
        on_reset()

