-- Migration: Add password reset token support
-- Description: Adds token_type field to email_confirmations table to support password reset tokens

-- Add token_type column to email_confirmations table
ALTER TABLE email_confirmations 
ADD COLUMN IF NOT EXISTS token_type VARCHAR(50) DEFAULT 'email_confirmation';

-- Update existing records to have the correct token_type
UPDATE email_confirmations 
SET token_type = 'email_confirmation' 
WHERE token_type IS NULL;

-- Create index for faster token type lookups
CREATE INDEX IF NOT EXISTS idx_email_confirmations_token_type ON email_confirmations(token_type);

-- Create composite index for token and type lookups
CREATE INDEX IF NOT EXISTS idx_email_confirmations_token_type_composite ON email_confirmations(token, token_type);

-- Update the unique constraint to allow multiple pending confirmations of different types
ALTER TABLE email_confirmations 
DROP CONSTRAINT IF EXISTS unique_user_pending_confirmation;

-- Add new constraint that allows one pending confirmation per user per type
ALTER TABLE email_confirmations 
ADD CONSTRAINT unique_user_pending_confirmation_by_type 
UNIQUE (user_id, token_type, confirmed) 
DEFERRABLE INITIALLY DEFERRED;

-- Update cleanup function to handle different token types
CREATE OR REPLACE FUNCTION cleanup_expired_confirmations()
RETURNS void AS $$
BEGIN
    DELETE FROM email_confirmations
    WHERE expires_at < NOW() AND confirmed = FALSE;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

COMMENT ON COLUMN email_confirmations.token_type IS 'Type of token: email_confirmation or password_reset';