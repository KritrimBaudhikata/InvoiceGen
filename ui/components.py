"""
Reusable UI components for the invoice generator.
"""
import streamlit as st
from datetime import datetime
from typing import Dict, List

# Default terms text
DEFAULT_TERMS = """Payment Terms:
- Payment is due within 30 days of invoice date
- Late payments may incur a 2% monthly interest charge
- Payment can be made via bank transfer or check
- All prices are in Nepalese Rupees (NPR)
- Goods/services are delivered as per agreement

Delivery Terms:
- Delivery will be made as per agreed schedule
- Any delays will be communicated in advance

General Terms:
- This invoice is subject to the terms and conditions agreed upon
- Any disputes will be resolved through mutual discussion
- All applicable taxes are included as specified"""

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
        value=invoice_data.get('company_name', ''),
        key="company_name_input"
    )
    invoice_data['company_name_nepali'] = st.text_input(
        "Company Name (Nepali)",
        value=invoice_data.get('company_name_nepali', ''),
        key="company_name_nepali_input",
        help="Nepali company name will be displayed in the invoice"
    )
    invoice_data['company_registered_number'] = st.text_input(
        "Company Registered Number",
        value=invoice_data.get('company_registered_number', ''),
        key="company_registered_number_input",
        help="Company registration/incorporation number"
    )
    
    # Bank account details - separate fields
    st.subheader("Bank Account Details")
    col_bank1, col_bank2 = st.columns(2)
    with col_bank1:
        bank_name = st.text_input(
            "Bank Name",
            value=invoice_data.get('bank_name', ''),
            key="bank_name_input",
            placeholder="e.g., NABIL BANK LTD"
        )
    with col_bank2:
        account_name = st.text_input(
            "Account Name",
            value=invoice_data.get('account_name', ''),
            key="account_name_input",
            placeholder="e.g., Company Name"
        )
    
    account_number = st.text_input(
        "Account Number",
        value=invoice_data.get('account_number', ''),
        key="account_number_input",
        placeholder="e.g., 17301017502577"
    )
    
    # Store as structured data (will be formatted in PDF)
    invoice_data['bank_name'] = bank_name
    invoice_data['account_name'] = account_name
    invoice_data['account_number'] = account_number

def render_invoice_details_section(invoice_data: Dict):
    """Render invoice details section"""
    st.subheader("Invoice Details")
    col_inv1, col_inv2 = st.columns(2)
    with col_inv1:
        invoice_data['invoice_number'] = st.text_input(
            "Invoice Number",
            value=invoice_data.get('invoice_number', ''),
            key="invoice_number_input"
        )
        date_value = st.date_input(
            "Date",
            value=datetime.strptime(invoice_data['date'], '%Y-%m-%d').date() if invoice_data.get('date') and len(invoice_data.get('date', '')) == 10 else datetime.now().date(),
            key="date_input"
        )
        invoice_data['date'] = date_value.strftime('%Y-%m-%d')
        invoice_data['payment_terms'] = st.text_input(
            "Payment Terms",
            value=invoice_data.get('payment_terms', ''),
            key="payment_terms_input"
        )
    with col_inv2:
        invoice_data['po_number'] = st.text_input(
            "PO Number",
            value=invoice_data.get('po_number', ''),
            key="po_number_input"
        )
        due_date_value = st.date_input(
            "Due Date",
            value=datetime.strptime(invoice_data['due_date'], '%Y-%m-%d').date() if invoice_data.get('due_date') and len(invoice_data.get('due_date', '')) == 10 else datetime.now().date(),
            key="due_date_input"
        )
        invoice_data['due_date'] = due_date_value.strftime('%Y-%m-%d')

def render_billing_section(invoice_data: Dict):
    """Render billing information section"""
    st.subheader("Billing Information")
    invoice_data['billed_to'] = st.text_input(
        "Bill To",
        value=invoice_data.get('billed_to', ''),
        key="billed_to_input"
    )
    invoice_data['ship_to'] = st.text_input(
        "Ship To (optional)",
        value=invoice_data.get('ship_to', ''),
        key="ship_to_input"
    )

def render_items_section(invoice_data: Dict):
    """Render line items section"""
    st.subheader("Line Items")
    
    # Categories management - Horizontal table layout
    with st.expander("Manage Categories", expanded=False):
        # Add category form - horizontal
        col_cat_add1, col_cat_add2 = st.columns([4, 1])
        with col_cat_add1:
            new_category = st.text_input("Add New Category", key="new_category_input", placeholder="Enter category name")
        with col_cat_add2:
            st.write("")  # Spacing
            st.write("")  # Spacing
            if st.button("➕ Add", key="add_category_btn", use_container_width=True):
                if new_category and new_category.strip() and new_category.strip() not in invoice_data.get('categories', []):
                    if 'categories' not in invoice_data:
                        invoice_data['categories'] = []
                    invoice_data['categories'].append(new_category.strip())
                    st.rerun()
        
        # Display categories in horizontal table
        if invoice_data.get('categories'):
            st.write("**Existing Categories:**")
            # Create table-like display
            num_cols = 4
            categories = invoice_data['categories']
            for i in range(0, len(categories), num_cols):
                cols = st.columns(num_cols)
                for j, col in enumerate(cols):
                    idx = i + j
                    if idx < len(categories):
                        with col:
                            cat = categories[idx]
                            col_cat1, col_cat2 = st.columns([3, 1])
                            with col_cat1:
                                st.write(f"• {cat}")
                            with col_cat2:
                                if st.button("🗑️", key=f"del_cat_{idx}_{cat}", help="Delete"):
                                    invoice_data['categories'].remove(cat)
                                    st.rerun()
    
    # Display items grouped by category
    if invoice_data.get('items'):
        st.write("**Current Items:** (Items marked with * are taxable)")
        
        # Group items by category
        items_by_category = {}
        uncategorized_items = []
        
        for idx, item in enumerate(invoice_data['items']):
            category = item.get('category', '').strip()
            if category:
                if category not in items_by_category:
                    items_by_category[category] = []
                items_by_category[category].append((idx, item))
            else:
                uncategorized_items.append((idx, item))
        
        # Display categorized items
        for category, category_items in items_by_category.items():
            st.markdown(f"**Category: {category}**")
            
            # Table header
            header_cols = st.columns([3, 1, 1, 1, 0.8])
            with header_cols[0]:
                st.markdown("**Item**")
            with header_cols[1]:
                st.markdown("**Qty**")
            with header_cols[2]:
                st.markdown("**Rate**")
            with header_cols[3]:
                st.markdown("**Amount**")
            with header_cols[4]:
                st.markdown("**Action**")
            
            # Table rows for this category
            for idx, item in category_items:
                is_taxable = idx in invoice_data.get('taxable_items', [])
                item_display_name = f"{item['name']} {'*' if is_taxable else ''}"
                row_cols = st.columns([3, 1, 1, 1, 0.8])
                with row_cols[0]:
                    st.text_input("", value=item_display_name, key=f"item_name_display_{idx}", disabled=True, label_visibility="collapsed")
                with row_cols[1]:
                    st.text_input("", value=str(item['quantity']), key=f"item_qty_display_{idx}", disabled=True, label_visibility="collapsed")
                with row_cols[2]:
                    st.text_input("", value=f"Rs {item['rate']:,.2f}", key=f"item_rate_display_{idx}", disabled=True, label_visibility="collapsed")
                with row_cols[3]:
                    st.text_input("", value=f"NPR {item['amount']:,.2f}", key=f"item_amt_display_{idx}", disabled=True, label_visibility="collapsed")
                with row_cols[4]:
                    if st.button("🗑️", key=f"del_item_{idx}", help="Delete item"):
                        invoice_data['items'].pop(idx)
                        taxable_items = invoice_data.get('taxable_items', [])
                        invoice_data['taxable_items'] = [
                            i if i < idx else i - 1 
                            for i in taxable_items if i != idx
                        ]
                        st.rerun()
            st.divider()
        
        # Display uncategorized items
        if uncategorized_items:
            st.markdown("**Uncategorized Items**")
            
            # Table header
            header_cols = st.columns([3, 1, 1, 1, 0.8])
            with header_cols[0]:
                st.markdown("**Item**")
            with header_cols[1]:
                st.markdown("**Qty**")
            with header_cols[2]:
                st.markdown("**Rate**")
            with header_cols[3]:
                st.markdown("**Amount**")
            with header_cols[4]:
                st.markdown("**Action**")
            
            # Table rows for uncategorized items
            for idx, item in uncategorized_items:
                is_taxable = idx in invoice_data.get('taxable_items', [])
                item_display_name = f"{item['name']} {'*' if is_taxable else ''}"
                row_cols = st.columns([3, 1, 1, 1, 0.8])
                with row_cols[0]:
                    st.text_input("", value=item_display_name, key=f"item_name_display_{idx}", disabled=True, label_visibility="collapsed")
                with row_cols[1]:
                    st.text_input("", value=str(item['quantity']), key=f"item_qty_display_{idx}", disabled=True, label_visibility="collapsed")
                with row_cols[2]:
                    st.text_input("", value=f"Rs {item['rate']:,.2f}", key=f"item_rate_display_{idx}", disabled=True, label_visibility="collapsed")
                with row_cols[3]:
                    st.text_input("", value=f"NPR {item['amount']:,.2f}", key=f"item_amt_display_{idx}", disabled=True, label_visibility="collapsed")
                with row_cols[4]:
                    if st.button("🗑️", key=f"del_item_{idx}", help="Delete item"):
                        invoice_data['items'].pop(idx)
                        taxable_items = invoice_data.get('taxable_items', [])
                        invoice_data['taxable_items'] = [
                            i if i < idx else i - 1 
                            for i in taxable_items if i != idx
                        ]
                        st.rerun()
    
    # Add new item - Horizontal form
    with st.expander("➕ Add New Line Item", expanded=True):
        # Horizontal form layout
        col_item_name, col_item_cat, col_item_qty, col_item_rate, col_item_tax, col_item_btn = st.columns([2.5, 1.5, 1, 1, 0.8, 1])
        
        with col_item_name:
            new_item_name = st.text_input("Item Name", key="new_item_name", placeholder="Enter item name")
        with col_item_cat:
            new_item_category = st.selectbox(
                "Category",
                [""] + invoice_data.get('categories', []),
                key="new_item_category",
                label_visibility="visible"
            )
        with col_item_qty:
            new_item_qty = st.number_input("Qty", min_value=0.0, value=1.0, step=0.1, key="new_item_qty", label_visibility="visible")
        with col_item_rate:
            new_item_rate = st.number_input("Rate (Rs)", min_value=0.0, value=0.0, step=0.01, key="new_item_rate", label_visibility="visible")
        with col_item_tax:
            st.write("")  # Spacing
            st.write("")  # Spacing
            new_item_taxable = st.checkbox("Tax", key="new_item_taxable", help="Taxable item")
        with col_item_btn:
            st.write("")  # Spacing
            st.write("")  # Spacing
            if st.button("Add", key="add_item_btn", use_container_width=True):
                if new_item_name and new_item_name.strip():
                    amount = float(new_item_qty) * float(new_item_rate)
                    item_idx = len(invoice_data.get('items', []))
                    if 'items' not in invoice_data:
                        invoice_data['items'] = []
                    invoice_data['items'].append({
                        'name': new_item_name.strip(),
                        'category': new_item_category,
                        'quantity': float(new_item_qty),
                        'rate': float(new_item_rate),
                        'amount': float(amount)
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
        height=100,
        key="notes_input"
    )
    
    # Default terms with edit capability
    default_terms = invoice_data.get('terms', '') or DEFAULT_TERMS
    invoice_data['terms'] = st.text_area(
        "Terms",
        value=default_terms,
        height=150,
        key="terms_input",
        help="Default terms are provided. You can edit them as needed."
    )

def render_financial_summary(invoice_data: Dict, on_save, on_generate_pdf, on_reset):
    """Render financial summary and action buttons"""
    from utils.calculations import calculate_totals, format_currency
    
    st.subheader("Financial Summary")
    
    totals = calculate_totals(invoice_data)
    
    # Fix: Ensure all numeric values are float type
    tax_rate_value = float(invoice_data.get('tax_rate', 0.0))
    invoice_data['tax_rate'] = st.number_input(
        "Tax Rate (%)",
        min_value=0.0,
        max_value=100.0,
        value=tax_rate_value,
        step=0.1,
        key="tax_rate_input"
    )
    
    st.write(f"**Subtotal:** {format_currency(totals['subtotal'])}")
    st.write(f"**Taxable Amount:** {format_currency(totals['taxable_amount'])}")
    st.write(f"**Tax ({invoice_data.get('tax_rate', 0)}%):** {format_currency(totals['tax_amount'])}")
    
    # Discount
    col_disc1, col_disc2 = st.columns(2)
    with col_disc1:
        discount_value = float(invoice_data.get('discount', 0.0))
        invoice_data['discount'] = st.number_input(
            "Discount",
            min_value=0.0,
            value=discount_value,
            step=0.01,
            key="discount_input"
        )
    with col_disc2:
        invoice_data['discount_type'] = st.selectbox(
            "Type",
            ['percentage', 'fixed'],
            index=0 if invoice_data.get('discount_type') == 'percentage' else 1,
            key="discount_type_input"
        )
    
    st.write(f"**Discount:** {format_currency(totals['discount'])}")
    
    # Shipping
    shipping_value = float(invoice_data.get('shipping', 0.0))
    invoice_data['shipping'] = st.number_input(
        "Shipping Cost",
        min_value=0.0,
        value=shipping_value,
        step=0.01,
        key="shipping_input"
    )
    
    # Recalculate with updated values
    totals = calculate_totals(invoice_data)
    
    st.write(f"**Total:** {format_currency(totals['total'])}")
    
    # Amount paid and balance
    amount_paid_value = float(invoice_data.get('amount_paid', 0.0))
    invoice_data['amount_paid'] = st.number_input(
        "Amount Paid",
        min_value=0.0,
        value=amount_paid_value,
        step=0.01,
        key="amount_paid_input"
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
