-- Migration: Add company_registered_number column to invoices table
-- Run this SQL in your Supabase SQL Editor if you already have the invoices table

-- Add company_registered_number column to existing invoices table
ALTER TABLE invoices 
ADD COLUMN IF NOT EXISTS company_registered_number VARCHAR(100);

-- Verify the column was added (optional check)
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'invoices' AND column_name = 'company_registered_number';

