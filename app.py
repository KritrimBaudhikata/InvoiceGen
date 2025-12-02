"""
Main Streamlit application for Invoice Generator.
Refactored into modular structure for better maintainability.
"""
import streamlit as st
from datetime import datetime
from utils.constants import DEFAULT_INVOICE_DATA
from database.invoice_db import InvoiceDB
from pdf_generator import PDFGenerator
from auth import authenticate_user
from ui.components import render_invoice_form

# Page configuration
st.set_page_config(
    page_title="Invoice Generator",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for responsive design
st.markdown("""
<style>
    @media (max-width: 768px) {
        .main .block-container {
            padding: 0.5rem;
        }
        .stButton>button {
            width: 100%;
            margin-bottom: 0.5rem;
        }
        [data-testid="column"] {
            width: 100% !important;
            flex: 1 1 100% !important;
        }
        .stTextInput>div>div>input,
        .stTextArea>div>div>textarea,
        .stNumberInput>div>div>input {
            font-size: 16px; /* Prevents zoom on iOS */
        }
    }
    .invoice-header {
        background-color: #1e3a8a;
        color: white;
        padding: 1rem;
        border-radius: 5px;
        margin-bottom: 1rem;
    }
    .invoice-section {
        border: 1px solid #e0e0e0;
        padding: 1rem;
        border-radius: 5px;
        margin-bottom: 1rem;
    }
    /* Improve touch targets on mobile */
    @media (max-width: 768px) {
        button, [role="button"] {
            min-height: 44px;
            min-width: 44px;
        }
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'invoice_data' not in st.session_state:
    st.session_state.invoice_data = DEFAULT_INVOICE_DATA.copy()
    st.session_state.invoice_data['date'] = datetime.now().strftime('%Y-%m-%d')
if 'editing_invoice_id' not in st.session_state:
    st.session_state.editing_invoice_id = None

# Cache form data in session state for persistence across reloads
# This ensures form values are retained when the app reloads
if 'form_cache' not in st.session_state:
    st.session_state.form_cache = {}

# Authentication
if not st.session_state.authenticated:
    authenticate_user()
else:
    invoice_db = InvoiceDB()
    pdf_generator = PDFGenerator()
    
    # Sidebar navigation
    st.sidebar.title("📄 Invoice Generator")
    page = st.sidebar.radio(
        "Navigation",
        ["Create Invoice", "Invoice History", "Settings"]
    )
    
    def save_invoice(invoice_data):
        """Callback for saving invoice"""
        invoice_id = invoice_db.save_invoice(invoice_data)
        st.success(f"Invoice saved! ID: {invoice_id}")
        if st.session_state.editing_invoice_id:
            st.session_state.editing_invoice_id = None
            st.rerun()
    
    def generate_pdf(invoice_data, language):
        """Callback for generating PDF"""
        if not invoice_data.get('invoice_number'):
            st.error("Please enter an invoice number")
            return
        
        try:
            pdf_path = pdf_generator.generate_pdf(invoice_data, language=language)
            if pdf_path:
                with open(pdf_path, "rb") as pdf_file:
                    st.download_button(
                        label="📥 Download PDF",
                        data=pdf_file,
                        file_name=f"invoice_{invoice_data['invoice_number']}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
        except Exception as e:
            st.error(f"Error generating PDF: {e}")
    
    def reset_form():
        """Callback for resetting form"""
        st.session_state.invoice_data = DEFAULT_INVOICE_DATA.copy()
        st.session_state.invoice_data['date'] = datetime.now().strftime('%Y-%m-%d')
        st.session_state.editing_invoice_id = None
        st.session_state.form_cache = {}  # Clear cache on reset
        st.rerun()
    
    if page == "Create Invoice":
        # Load invoice if editing
        if st.session_state.editing_invoice_id:
            invoice = invoice_db.get_invoice(st.session_state.editing_invoice_id)
            if invoice:
                st.session_state.invoice_data = invoice
                st.info(f"Editing Invoice #{invoice['invoice_number']}")
        
        # Render invoice form using UI components
        render_invoice_form(
            st.session_state.invoice_data,
            save_invoice,
            generate_pdf,
            reset_form
        )
    
    elif page == "Invoice History":
        st.title("Invoice History")
        
        # Get all invoices grouped by month
        invoices_by_month = invoice_db.get_invoices_by_month()
        
        if not invoices_by_month:
            st.info("No invoices found. Create your first invoice!")
        else:
            for month, invoices in sorted(invoices_by_month.items(), reverse=True):
                with st.expander(f"📅 {month} ({len(invoices)} invoices)", expanded=False):
                    for invoice in invoices:
                        col_hist1, col_hist2, col_hist3, col_hist4 = st.columns([2, 1, 1, 1])
                        with col_hist1:
                            st.write(f"**Invoice #{invoice['invoice_number']}** - {invoice.get('billed_to', 'N/A')}")
                        with col_hist2:
                            st.write(f"Date: {invoice.get('date', 'N/A')}")
                        with col_hist3:
                            if st.button("Edit", key=f"edit_{invoice['id']}"):
                                st.session_state.editing_invoice_id = invoice['id']
                                st.session_state.invoice_data = invoice.copy()
                                st.rerun()
                        with col_hist4:
                            if st.button("Delete", key=f"delete_{invoice['id']}"):
                                invoice_db.delete_invoice(invoice['id'])
                                st.success("Invoice deleted!")
                                st.rerun()
    
    elif page == "Settings":
        st.title("Settings")
        st.subheader("Change Password")
        
        from auth import AuthManager
        auth_manager = AuthManager()
        
        with st.form("change_password_form"):
            old_password = st.text_input("Current Password", type="password")
            new_password = st.text_input("New Password", type="password")
            confirm_password = st.text_input("Confirm New Password", type="password")
            change_submit = st.form_submit_button("Change Password")
            
            if change_submit:
                if not old_password or not new_password or not confirm_password:
                    st.error("Please fill in all fields")
                elif new_password != confirm_password:
                    st.error("New passwords do not match")
                elif len(new_password) < 6:
                    st.error("Password must be at least 6 characters long")
                else:
                    success, message = auth_manager.change_password(old_password, new_password)
                    if success:
                        st.success(message)
                    else:
                        st.error(message)
        
        st.divider()
        
        # Database status
        st.subheader("Database Status")
        from config.database import db_config
        if db_config.is_supabase_enabled():
            st.success("✅ Connected to Supabase")
            st.info("Using cloud database for invoice storage")
        else:
            st.warning("⚠️ Using local JSON storage")
            st.info("Configure Supabase in .env file to use cloud database")
        
        if st.button("Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.rerun()
