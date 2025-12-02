# Technical Documentation

## Architecture Overview

The Invoice Generator application is built with a modular architecture to ensure maintainability, scalability, and performance. The application is split into several modules, each with a specific responsibility.

## Project Structure

```
InvoiceGen/
├── app.py                      # Main Streamlit application entry point
├── invoice_manager.py          # Legacy wrapper (backward compatibility)
├── pdf_generator.py           # PDF generation with multi-language support
├── auth.py                     # User authentication system
├── requirements.txt            # Python dependencies
├── README.md                   # User documentation
├── Technical.md               # This file - technical documentation
├── .env.example               # Environment variables template
├── .gitignore                 # Git ignore rules
│
├── config/                    # Configuration modules
│   ├── __init__.py
│   └── database.py            # Database configuration and connection
│
├── database/                  # Database layer
│   ├── __init__.py
│   ├── invoice_db.py         # Main database operations (Supabase/JSON)
│   ├── json_fallback.py      # JSON-based fallback storage
│   ├── schema.sql            # Supabase database schema
│   ├── migration_add_bank_account.sql  # Migration for bank_account_details
│   ├── migration_add_company_registered_number.sql  # Migration for company reg number
│   └── migration_add_bank_fields.sql  # Migration for separate bank fields
│
├── utils/                     # Utility functions
│   ├── __init__.py
│   ├── calculations.py       # Financial calculations
│   └── constants.py          # Application constants
│
├── ui/                        # UI components
│   ├── __init__.py
│   └── components.py         # Reusable Streamlit UI components
│
├── fonts/                     # Nepali font files (optional)
├── invoices/                  # Local JSON storage (if not using Supabase)
├── uploads/                   # Uploaded logo files
└── generated_pdfs/            # Generated PDF files
```

## Module Descriptions

### 1. Main Application (`app.py`)

**Purpose**: Entry point for the Streamlit application. Handles routing, session state management, and orchestrates other modules.

**Key Responsibilities**:
- Page configuration and styling
- Session state initialization with form caching
- Navigation routing
- Callback function definitions
- Integration of all modules

**Dependencies**:
- `database.invoice_db.InvoiceDB`
- `pdf_generator.PDFGenerator`
- `auth.authenticate_user`
- `ui.components.render_invoice_form`

**Session State Management**:
- `authenticated`: User authentication status
- `invoice_data`: Current invoice form data (persists across reloads)
- `editing_invoice_id`: ID of invoice being edited
- `form_cache`: Cache for form values

### 2. Database Layer (`database/`)

#### `database/invoice_db.py`
**Purpose**: Main database interface that supports both Supabase (cloud) and JSON (local) storage.

**Key Features**:
- Automatic fallback to JSON if Supabase is not configured
- Unified API for both storage backends
- Handles invoice and item relationships
- Month-based invoice grouping
- Supports all invoice fields including company registered number and bank details

**Methods**:
- `save_invoice(invoice_data)`: Save or update invoice
- `get_invoice(invoice_id)`: Retrieve single invoice
- `delete_invoice(invoice_id)`: Delete invoice
- `get_invoices_by_month()`: Get invoices grouped by month

**Data Fields Handled**:
- Company information (name, Nepali name, registered number)
- Bank account details (bank_name, account_name, account_number)
- Invoice metadata (number, dates, payment terms)
- Line items with categories
- Financial calculations (tax, discount, shipping)

#### `database/json_fallback.py`
**Purpose**: JSON-based storage for local development or when Supabase is unavailable.

**Storage Format**: Single JSON file (`invoices/invoices.json`) containing array of invoice objects.

**Advantages**:
- No external dependencies
- Easy to backup/restore
- Good for development

**Limitations**:
- Not suitable for concurrent access
- Limited scalability
- No relational integrity

#### `database/schema.sql`
**Purpose**: Supabase PostgreSQL schema definition.

**Tables**:
1. **invoices**: Main invoice data
   - UUID primary key
   - Invoice details (number, dates, company info)
   - Company information (name, Nepali name, registered number)
   - Bank account details (bank_name, account_name, account_number, bank_account_details)
   - Financial fields (tax, discount, shipping)
   - JSONB for categories
   - Timestamps (created_at, updated_at)

2. **invoice_items**: Line items for each invoice
   - UUID primary key
   - Foreign key to invoices
   - Item details (name, category, quantity, rate, amount)
   - Taxable flag
   - Order index for sorting

3. **users**: User authentication (optional)
   - UUID primary key
   - Username and password hash
   - Timestamps

**Indexes**: Optimized for common queries (date, invoice_number, invoice_id)

**Triggers**: Auto-update `updated_at` timestamp

**Migration Files**:
- `migration_add_bank_account.sql`: Adds `bank_account_details` column
- `migration_add_company_registered_number.sql`: Adds `company_registered_number` column
- `migration_add_bank_fields.sql`: Adds separate bank fields (`bank_name`, `account_name`, `account_number`)

### 3. Configuration (`config/`)

#### `config/database.py`
**Purpose**: Database configuration and connection management.

**Features**:
- Environment variable-based configuration
- Automatic connection testing
- Graceful fallback to JSON storage
- Singleton pattern for database client

**Environment Variables**:
- `USE_SUPABASE`: Enable/disable Supabase (true/false)
- `SUPABASE_URL`: Supabase project URL
- `SUPABASE_KEY`: Supabase anon/public key

### 4. PDF Generation (`pdf_generator.py`)

**Purpose**: Generate PDF invoices with multi-language support and advanced formatting.

**Key Features**:
- English, Nepali, or bilingual PDFs
- Professional invoice layout with centered company name
- Logo support with aspect ratio preservation and centering
- Category-based item grouping (items displayed by category)
- Taxable item indicators
- Financial summary with "Grand Total" (not "Total")
- Bank account details on separate lines
- Terms formatted as bulleted lists
- Company registered number display
- Improved Nepali font support

**Font Support**:
- Supports multiple Nepali fonts: Preeti, NotoSansDevanagari, Mangal, Kalimati
- Automatic font detection from `fonts/` directory
- Falls back to Unicode support if no Nepali font available
- Uses `NepaliText` style for Nepali content

**Table Structure**:
- Items grouped by category with category headers
- Each category has its own table section
- Uncategorized items displayed separately
- Removed category column from item rows (shown as section headers instead)

**Dependencies**:
- `reportlab`: PDF generation
- `Pillow`: Image processing

**Output**: PDF files in `generated_pdfs/` directory

**Key Methods**:
- `_create_invoice_table()`: Creates category-grouped item tables
- `_format_terms_as_list()`: Formats terms text as bulleted list
- `_setup_fonts()`: Registers Nepali fonts if available
- `generate_pdf()`: Main PDF generation method

### 5. Authentication (`auth.py`)

**Purpose**: User authentication and password management.

**Current Implementation**:
- File-based credential storage (`.auth.json`)
- SHA256 password hashing
- Default credentials: admin/admin123

**Security Notes**:
- Passwords are hashed, not stored in plain text
- Default credentials should be changed immediately
- For production, consider more robust authentication

### 6. UI Components (`ui/components.py`)

**Purpose**: Reusable Streamlit UI components for better code organization.

**Components**:
- `render_invoice_form()`: Main invoice creation form
- `render_company_section()`: Company logo, name (English/Nepali), registered number, and bank details
- `render_invoice_details_section()`: Invoice metadata
- `render_billing_section()`: Billing information
- `render_items_section()`: Line items management with category grouping
- `render_notes_terms_section()`: Notes and terms (with default terms)
- `render_financial_summary()`: Financial calculations and actions

**Key Features**:
- Horizontal table layout for categories
- Category-based item display (matches PDF layout)
- Separate bank account fields (Bank Name, Account Name, Account Number)
- Form data persistence via session state
- All numeric inputs use consistent float types

**Benefits**:
- Code reusability
- Easier maintenance
- Better separation of concerns
- Consistent UI/PDF layout

### 7. Utilities (`utils/`)

#### `utils/calculations.py`
**Purpose**: Financial calculation functions.

**Functions**:
- `calculate_totals(invoice_data)`: Calculate all financial totals
  - Subtotal (sum of all items)
  - Taxable amount (only on selected items)
  - Tax amount (based on taxable items only)
  - Discount (percentage or fixed)
  - Shipping
  - Total (Grand Total)
  - Amount paid
  - Balance due
- `format_currency(amount)`: Format numbers as currency strings (NPR format)

#### `utils/constants.py`
**Purpose**: Application-wide constants and default values.

**Constants**:
- `DEFAULT_INVOICE_DATA`: Default invoice structure with all fields
- `SUPPORTED_IMAGE_FORMATS`: Allowed image types (PNG, JPG, JPEG)
- `PDF_OUTPUT_DIR`: PDF output directory
- `DATE_FORMAT`: Date format string
- `DEFAULT_TERMS`: Pre-filled terms text

## Database Architecture

### Supabase Integration

**Why Supabase?**
- Free tier available
- PostgreSQL-based (robust and scalable)
- Works seamlessly with Streamlit Cloud
- Real-time capabilities (future enhancement)
- Built-in authentication (future enhancement)

**Setup Process**:
1. Create Supabase project at https://supabase.com
2. Run `database/schema.sql` in SQL Editor
3. Run migration files if table already exists:
   - `migration_add_bank_account.sql`
   - `migration_add_company_registered_number.sql`
   - `migration_add_bank_fields.sql`
4. Get project URL and anon key from Settings > API
5. Configure `.env` file with credentials
6. Set `USE_SUPABASE=true`

**Connection Flow**:
```
app.py → config/database.py → Supabase Client
                              ↓ (if unavailable)
                              → database/json_fallback.py
```

### Data Flow

**Invoice Creation**:
```
User Input → app.py → ui/components.py
                      ↓
              database/invoice_db.py
                      ↓
         [Supabase] OR [JSON Fallback]
```

**Invoice Retrieval**:
```
User Request → app.py → database/invoice_db.py
                          ↓
              [Supabase Query] OR [JSON Load]
                          ↓
              Format & Return to UI
```

## Recent Updates and Features

### Category-Based Item Grouping
- Items are now grouped by category in both UI and PDF
- Category headers displayed above each group
- Removed category column from item rows
- Better organization and readability
- Uncategorized items shown separately

### Bank Account Details
- Separate fields for Bank Name, Account Name, and Account Number
- Displayed on separate lines in PDF
- Backward compatible with legacy `bank_account_details` field
- Stored in separate database columns for better structure

### Company Registered Number
- New field for company registration/incorporation number
- Displayed in PDF below company name
- Stored in database for persistence

### Improved Nepali Font Support
- Supports multiple Nepali fonts (Preeti, NotoSansDevanagari, Mangal, Kalimati)
- Automatic font detection
- Proper Unicode handling
- Falls back gracefully if no font available

### Terms Formatting
- Terms displayed as bulleted lists in PDF
- Section headers (ending with ":") are bold
- Bullet points properly indented
- Default terms provided for convenience

### Form Data Persistence
- Form values retained across page reloads
- Session state caching
- Better user experience

## Performance Considerations

### Optimization Strategies

1. **Lazy Loading**: Database connections are created only when needed
2. **Caching**: Session state caches invoice data and form values
3. **Efficient Queries**: Database indexes on frequently queried fields
4. **Component Modularity**: UI components load only when needed
5. **Category Grouping**: Reduces table complexity and improves readability

### Scalability

**Current Limits**:
- JSON storage: ~1000 invoices (file size ~10MB)
- Supabase free tier: 500MB database, 2GB bandwidth

**Scaling Path**:
1. Start with JSON (development)
2. Migrate to Supabase (production)
3. Add pagination for large datasets
4. Implement caching layer if needed

## Security

### Current Security Measures

1. **Password Hashing**: SHA256 (consider bcrypt for production)
2. **Environment Variables**: Sensitive data in `.env` (not in git)
3. **Input Validation**: Streamlit handles basic validation
4. **SQL Injection Protection**: Supabase client handles parameterization

### Security Recommendations

1. **Production Authentication**:
   - Use Supabase Auth instead of file-based
   - Implement session tokens
   - Add rate limiting

2. **Data Protection**:
   - Encrypt sensitive invoice data
   - Implement backup strategy
   - Add audit logging

3. **Access Control**:
   - Multi-user support
   - Role-based permissions
   - Invoice access restrictions

## Deployment

### Streamlit Cloud Deployment

**Requirements**:
1. GitHub repository with code
2. `.env` file configured in Streamlit Cloud secrets
3. Supabase project (recommended)

**Steps**:
1. Push code to GitHub
2. Connect repository to Streamlit Cloud
3. Add environment variables in Streamlit Cloud settings:
   - `USE_SUPABASE=true`
   - `SUPABASE_URL=...`
   - `SUPABASE_KEY=...`
4. Deploy

**Note**: File-based storage (JSON) works but is ephemeral on Streamlit Cloud. Use Supabase for persistent storage.

### Local Deployment

1. Install dependencies: `pip install -r requirements.txt`
2. Configure `.env` file (optional for Supabase)
3. Run: `streamlit run app.py`
4. Access at `http://localhost:8501`

## Error Handling

### Current Error Handling

- Database connection failures → Fallback to JSON
- PDF generation errors → User-friendly error messages
- Invalid input → Streamlit validation
- Missing files → Graceful degradation
- Nepali font not available → Falls back to Unicode support

### Error Logging

Currently, errors are printed to console. For production:
- Implement proper logging (Python `logging` module)
- Log to file or external service
- Add error tracking (e.g., Sentry)

## Future Enhancements

### Planned Features

1. **Multi-user Support**:
   - User registration
   - User-specific invoices
   - Team collaboration

2. **Advanced Features**:
   - Invoice templates
   - Recurring invoices
   - Payment tracking
   - Email integration

3. **Performance**:
   - Invoice search and filtering
   - Export to Excel/CSV
   - Bulk operations

4. **Integration**:
   - Accounting software APIs
   - Payment gateway integration
   - Cloud storage for PDFs

## Testing

### Current Testing Status

- Manual testing only
- No automated test suite

### Recommended Testing Strategy

1. **Unit Tests**: Test calculation functions, data transformations
2. **Integration Tests**: Test database operations
3. **UI Tests**: Test Streamlit components (using streamlit-testing)
4. **End-to-End Tests**: Test complete user workflows

## Dependencies

### Core Dependencies

- `streamlit>=1.31.1`: Web framework
- `reportlab>=4.0.7`: PDF generation
- `Pillow>=10.2.0`: Image processing

### Database Dependencies

- `supabase>=2.3.0`: Supabase client (optional)
- `python-dotenv>=1.0.0`: Environment variable management

### Version Management

- Use `>=` for minor versions (allows security patches)
- Pin major versions for stability
- Regular dependency updates recommended

## Troubleshooting

### Common Issues

1. **Database Connection Failed**:
   - Check `.env` file configuration
   - Verify Supabase credentials
   - Check network connectivity
   - Application will fallback to JSON

2. **PDF Generation Errors**:
   - Check file permissions
   - Verify logo file format
   - Ensure sufficient disk space

3. **Import Errors**:
   - Verify all dependencies installed
   - Check Python path
   - Ensure `__init__.py` files exist

4. **Performance Issues**:
   - Check database query performance
   - Monitor file sizes (JSON storage)
   - Consider pagination for large datasets

5. **Nepali Text Not Displaying**:
   - Ensure Nepali font file is in `fonts/` directory
   - Supported fonts: Preeti.ttf, NotoSansDevanagari-Regular.ttf, Mangal.ttf, Kalimati.ttf
   - Font file must be a valid TTF file
   - Application will fall back to Unicode support if no font available

6. **Database Migration Issues**:
   - Run migration SQL files in order
   - Check if columns already exist before running migrations
   - Verify database permissions

## Maintenance

### Regular Maintenance Tasks

1. **Database**:
   - Monitor database size
   - Regular backups
   - Index optimization
   - Run migrations as needed

2. **Dependencies**:
   - Update packages regularly
   - Check for security vulnerabilities
   - Test updates before deployment

3. **Code**:
   - Code reviews
   - Refactoring for maintainability
   - Documentation updates

## License

This project is open source and available for personal and commercial use.
