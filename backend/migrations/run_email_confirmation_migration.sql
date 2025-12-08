-- Run this in Supabase SQL Editor to add email confirmation system

-- Create email_confirmations table
CREATE TABLE IF NOT EXISTS email_confirmations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    email TEXT NOT NULL,
    token TEXT NOT NULL UNIQUE,
    confirmed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    confirmed_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ NOT NULL
);

-- Create indexes for faster lookups
CREATE INDEX IF NOT EXISTS idx_email_confirmations_token ON email_confirmations(token);
CREATE INDEX IF NOT EXISTS idx_email_confirmations_user_id ON email_confirmations(user_id);
CREATE INDEX IF NOT EXISTS idx_email_confirmations_expires_at ON email_confirmations(expires_at);

-- Enable RLS
ALTER TABLE email_confirmations ENABLE ROW LEVEL SECURITY;

-- Drop existing policies if they exist
DROP POLICY IF EXISTS "Users can view own confirmations" ON email_confirmations;
DROP POLICY IF EXISTS "Service role can manage confirmations" ON email_confirmations;

-- RLS Policies
-- Users can only view their own confirmation records
CREATE POLICY "Users can view own confirmations"
    ON email_confirmations
    FOR SELECT
    USING (auth.uid() = user_id);

-- Service role can manage all confirmations (for backend operations)
CREATE POLICY "Service role can manage confirmations"
    ON email_confirmations
    FOR ALL
    USING (auth.role() = 'service_role');

-- Function to clean up expired tokens (optional, can be run periodically)
CREATE OR REPLACE FUNCTION cleanup_expired_confirmations()
RETURNS void AS $$
BEGIN
    DELETE FROM email_confirmations
    WHERE expires_at < NOW() AND confirmed = FALSE;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

COMMENT ON TABLE email_confirmations IS 'Stores email confirmation tokens for user registration';
COMMENT ON FUNCTION cleanup_expired_confirmations IS 'Removes expired unconfirmed email tokens';
