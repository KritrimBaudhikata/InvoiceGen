# Invoice Generator Application

A comprehensive invoice generator application built with Streamlit that supports English and Nepali language, item categorization, tax management, and PDF export.

## Features

### Core Features
- ✅ Logo upload
- ✅ Company information (English and Nepali)
- ✅ Invoice details (number, date, payment terms, due date, PO number)
- ✅ Billing information (Bill To, Ship To)
- ✅ Line items with quantity, rate, and amount
- ✅ Add/remove line items
- ✅ Notes and terms sections
- ✅ Tax calculation (on selected items only)
- ✅ Discounts (percentage or fixed)
- ✅ Shipping costs
- ✅ Financial summary (subtotal, tax, discount, shipping, total, amount paid, balance due)
- ✅ PDF export

### Additional Features
- ✅ Item categories
- ✅ Invoice history grouped by month
- ✅ Edit past invoices
- ✅ Tax on selected items only (not on subtotal)
- ✅ PDF generation in English, Nepali, or both languages
- ✅ User authentication/login system
- ✅ Responsive design for mobile devices

## Installation

### Quick Setup

1. **Clone or download this repository**

2. **Set up virtual environment and install dependencies:**

   **Windows:**
   ```powershell
   .\setup_venv.ps1
   ```

   **Linux/Mac:**
   ```bash
   chmod +x setup_venv.sh
   ./setup_venv.sh
   ```

   **Manual setup:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   .\venv\Scripts\Activate.ps1  # Windows
   pip install -r requirements.txt
   ```

3. **(Optional) Configure Supabase for cloud database:**
   - See `SETUP.md` for detailed instructions
   - Or use local JSON storage (default, no setup needed)

3. (Optional) For full Nepali language support, download a Nepali font (like Preeti.ttf) and place it in a `fonts/` directory:
```
fonts/
  Preeti.ttf
```

## Usage

1. Run the application:
```bash
streamlit run app.py
```

2. Login with default credentials:
   - Username: `admin`
   - Password: `admin123`
   
   **Important:** Change the default password after first login for security!

3. Create an invoice:
   - Fill in company information
   - Add invoice details
   - Add line items (you can create categories first)
   - Mark items as taxable if needed
   - Set tax rate (applies only to taxable items)
   - Add discounts, shipping, and payment information
   - Generate PDF in your preferred language

4. View and edit past invoices:
   - Navigate to "Invoice History" in the sidebar
   - Invoices are grouped by month
   - Click "Edit" to modify an existing invoice
   - Click "Delete" to remove an invoice

## File Structure

```
InvoiceGen/
├── app.py                      # Main Streamlit application
├── invoice_manager.py          # Legacy wrapper (backward compatibility)
├── pdf_generator.py            # PDF generation with multi-language support
├── auth.py                     # User authentication
├── requirements.txt            # Python dependencies
├── README.md                   # User documentation (this file)
├── Technical.md                # Technical documentation
├── SETUP.md                    # Setup guide
├── .env.example                # Environment variables template
│
├── config/                     # Configuration modules
│   └── database.py             # Database configuration
│
├── database/                   # Database layer
│   ├── invoice_db.py          # Main database operations
│   ├── json_fallback.py       # JSON storage (fallback)
│   └── schema.sql             # Supabase database schema
│
├── utils/                      # Utility functions
│   ├── calculations.py        # Financial calculations
│   └── constants.py          # Application constants
│
├── ui/                         # UI components
│   └── components.py          # Reusable UI components
│
├── invoices/                   # Local JSON storage (if not using Supabase)
├── uploads/                    # Uploaded logos
└── generated_pdfs/             # Generated PDF files
```

## Database Options

### Option 1: Local JSON Storage (Default)
- No setup required
- Data stored in `invoices/` directory
- Good for development and single-user scenarios
- **Note**: Not persistent on Streamlit Cloud (ephemeral storage)

### Option 2: Supabase (Recommended for Production)
- Free tier available
- Persistent cloud storage
- Works with Streamlit Cloud
- Better for multi-user scenarios
- See `SETUP.md` for configuration instructions

## Security Notes

- Default credentials are `admin`/`admin123` - **change these immediately** after first login
- Credentials are stored in `.auth.json` (excluded from git)
- For production deployment:
  - Use Supabase for better security
  - Change default password immediately
  - Consider implementing Supabase Auth (future enhancement)

## Customization

### Adding Nepali Font Support

1. Download a Nepali font file (e.g., Preeti.ttf)
2. Create a `fonts/` directory
3. Place the font file in `fonts/Preeti.ttf`
4. The application will automatically detect and use it

### Modifying Invoice Template

Edit `pdf_generator.py` to customize:
- Colors and styling
- Layout and formatting
- Additional fields or sections

## Dependencies

### Core Dependencies
- `streamlit>=1.31.1` - Web framework
- `reportlab>=4.0.7` - PDF generation
- `Pillow>=10.2.0` - Image processing

### Optional Dependencies (for Supabase)
- `supabase>=2.3.0` - Supabase client (for cloud database)
- `python-dotenv>=1.0.0` - Environment variable management

**Note**: The application works without Supabase using local JSON storage. Supabase is optional but recommended for production deployments.

## Mobile Responsiveness

The application includes responsive CSS that adapts to mobile devices:
- Full-width buttons on small screens
- Adjusted padding and spacing
- Touch-friendly interface elements

## Troubleshooting

### PDF Generation Issues
- Ensure all required fields are filled
- Check that invoice number is provided
- Verify logo file format (PNG, JPG, JPEG)

### Authentication Issues
- Default credentials: `admin`/`admin123`
- If login fails, check `.auth.json` file
- You can reset by deleting `.auth.json` (will recreate with defaults)

### Nepali Text Not Displaying
- Ensure Nepali font file is in `fonts/Preeti.ttf`
- Font file must be a valid TTF file
- Application will fall back to default font if Nepali font is unavailable

## License

This project is open source and available for personal and commercial use.

## Support

For issues or questions, please check the code comments or create an issue in the repository.

