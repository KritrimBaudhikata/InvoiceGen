# Setup Guide

## Quick Start

### 1. Install Dependencies

**Windows (PowerShell):**
```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

**Or use the setup script:**
```powershell
.\setup_venv.ps1
```

**Linux/Mac:**
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

**Or use the setup script:**
```bash
chmod +x setup_venv.sh
./setup_venv.sh
```

### 2. Configure Database (Optional)

#### Option A: Use Local JSON Storage (Default)
No configuration needed! The application will automatically use local JSON files for storage.

#### Option B: Use Supabase (Recommended for Production)

1. **Create Supabase Account**:
   - Go to https://supabase.com
   - Sign up for free account
   - Create a new project

2. **Set Up Database**:
   - In Supabase dashboard, go to SQL Editor
   - Copy contents of `database/schema.sql`
   - Paste and run the SQL script

3. **Get Credentials**:
   - Go to Settings > API
   - Copy your Project URL
   - Copy your `anon` public key

4. **Configure Environment**:
   - Create `.env` file in project root
   - Add the following:
   ```env
   USE_SUPABASE=true
   SUPABASE_URL=your_project_url_here
   SUPABASE_KEY=your_anon_key_here
   ```

### 3. Run the Application

```bash
streamlit run app.py
```

The application will be available at `http://localhost:8501`

## Troubleshooting

### Issue: "Fatal error in launcher: Unable to create process"

**Solution**: This happens when pip is trying to use a virtual environment from a different project.

1. **Option 1**: Use the setup scripts provided (`setup_venv.ps1` or `setup_venv.sh`)
2. **Option 2**: Create a fresh virtual environment:
   ```powershell
   # Remove old venv if exists
   Remove-Item -Recurse -Force venv
   
   # Create new venv
   python -m venv venv
   
   # Activate
   .\venv\Scripts\Activate.ps1
   
   # Install
   pip install -r requirements.txt
   ```
3. **Option 3**: Use system Python (not recommended):
   ```bash
   pip install -r requirements.txt
   ```

### Issue: "Module not found" errors

**Solution**: Make sure you're in the virtual environment and all dependencies are installed:
```bash
# Activate venv
.\venv\Scripts\Activate.ps1  # Windows
source venv/bin/activate      # Linux/Mac

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: Supabase connection fails

**Solution**: 
1. Check your `.env` file exists and has correct values
2. Verify Supabase project is active
3. Check that you ran the schema.sql script
4. Application will automatically fallback to JSON storage

### Issue: PDF generation fails

**Solution**:
1. Check that `generated_pdfs/` directory exists (created automatically)
2. Verify logo file format (PNG, JPG, JPEG)
3. Ensure sufficient disk space

## Development vs Production

### Development (Local)
- Use JSON storage (default)
- No database setup required
- Fast iteration
- Data stored in `invoices/` directory

### Production (Streamlit Cloud)
- Use Supabase (recommended)
- Persistent storage
- Multi-user support ready
- Better performance

## Next Steps

1. **Change Default Password**: 
   - Login with `admin`/`admin123`
   - Go to Settings
   - Change password immediately

2. **Configure Supabase** (if using):
   - Follow steps in Option B above
   - Test connection in Settings page

3. **Create Your First Invoice**:
   - Fill in company information
   - Add line items
   - Generate PDF

## Additional Resources

- See `README.md` for user documentation
- See `Technical.md` for technical details
- Check Supabase docs: https://supabase.com/docs

