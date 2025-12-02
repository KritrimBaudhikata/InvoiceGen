-- Migration: Add bank_account_details column to invoices table
-- Run this SQL in your Supabase SQL Editor if you already have the invoices table

-- Add bank_account_details column to existing invoices table
ALTER TABLE invoices 
ADD COLUMN IF NOT EXISTS bank_account_details TEXT;

-- Verify the column was added (optional check)
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'invoices' AND column_name = 'bank_account_details';

