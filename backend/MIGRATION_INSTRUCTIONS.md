# Password Reset Migration Instructions

The password reset functionality requires a database schema update. Since the Supabase Python client doesn't support direct SQL execution, you need to apply this migration manually.

## Steps to Apply Migration

1. **Open Supabase Dashboard**
   - Go to https://app.supabase.com
   - Select your project
   - Navigate to "SQL Editor" in the left sidebar

2. **Run the Migration SQL**
   Copy and paste the following SQL into the SQL Editor and click "Run":

```sql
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

-- Add comment
COMMENT ON COLUMN email_confirmations.token_type IS 'Type of token: email_confirmation or password_reset';
```

3. **Verify Migration**
   After running the SQL, you should see:
   - ✅ "Success. No rows returned" message
   - The `email_confirmations` table now has a `token_type` column

4. **Test Password Reset**
   Once the migration is applied, the password reset functionality will work correctly.

## Alternative: Temporary Workaround

If you can't apply the migration right now, I can modify the code to work without the `token_type` column temporarily, but this is not recommended for production use.

## Migration File Location

The complete migration is also available in: `backend/migrations/006_password_reset_tokens.sql`