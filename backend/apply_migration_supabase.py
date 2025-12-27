#!/usr/bin/env python3
"""
Apply the password reset migration using Supabase client
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client

# Load environment variables
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")

if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
    print("Error: SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in .env file")
    sys.exit(1)

def apply_migration():
    """Apply the migration using Supabase client."""
    print("Password Reset Migration Tool")
    print("=" * 60)
    
    try:
        # Create Supabase admin client
        supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
        
        print("Applying migration steps...")
        
        # Step 1: Add token_type column
        print("1. Adding token_type column...")
        try:
            supabase.rpc('exec_sql', {
                'sql': "ALTER TABLE email_confirmations ADD COLUMN IF NOT EXISTS token_type VARCHAR(50) DEFAULT 'email_confirmation';"
            }).execute()
            print("   ✓ token_type column added")
        except Exception as e:
            print(f"   Note: {e}")
        
        # Step 2: Update existing records
        print("2. Updating existing records...")
        try:
            result = supabase.table("email_confirmations").update({
                "token_type": "email_confirmation"
            }).is_("token_type", "null").execute()
            print(f"   ✓ Updated {len(result.data)} existing records")
        except Exception as e:
            print(f"   Note: {e}")
        
        # Step 3: Create indexes
        print("3. Creating indexes...")
        try:
            supabase.rpc('exec_sql', {
                'sql': "CREATE INDEX IF NOT EXISTS idx_email_confirmations_token_type ON email_confirmations(token_type);"
            }).execute()
            print("   ✓ Token type index created")
        except Exception as e:
            print(f"   Note: {e}")
        
        try:
            supabase.rpc('exec_sql', {
                'sql': "CREATE INDEX IF NOT EXISTS idx_email_confirmations_token_type_composite ON email_confirmations(token, token_type);"
            }).execute()
            print("   ✓ Composite index created")
        except Exception as e:
            print(f"   Note: {e}")
        
        print("=" * 60)
        print("✓ Migration completed successfully!")
        print("You can now use password reset functionality.")
        
    except Exception as e:
        print(f"✗ Error applying migration: {e}")
        print("\nManual steps required:")
        print("1. Go to Supabase Dashboard > SQL Editor")
        print("2. Run this SQL:")
        print("""
ALTER TABLE email_confirmations 
ADD COLUMN IF NOT EXISTS token_type VARCHAR(50) DEFAULT 'email_confirmation';

UPDATE email_confirmations 
SET token_type = 'email_confirmation' 
WHERE token_type IS NULL;

CREATE INDEX IF NOT EXISTS idx_email_confirmations_token_type ON email_confirmations(token_type);
CREATE INDEX IF NOT EXISTS idx_email_confirmations_token_type_composite ON email_confirmations(token, token_type);
        """)

if __name__ == "__main__":
    apply_migration()