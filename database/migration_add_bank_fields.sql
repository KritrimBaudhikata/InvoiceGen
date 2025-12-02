-- Migration: Add separate bank account fields to invoices table
-- Run this SQL in your Supabase SQL Editor if you already have the invoices table

-- Add separate bank account fields
ALTER TABLE invoices 
ADD COLUMN IF NOT EXISTS bank_name TEXT,
ADD COLUMN IF NOT EXISTS account_name TEXT,
ADD COLUMN IF NOT EXISTS account_number VARCHAR(50);

-- Verify the columns were added (optional check)
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'invoices' 
AND column_name IN ('bank_name', 'account_name', 'account_number');

