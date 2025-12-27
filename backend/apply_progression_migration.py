#!/usr/bin/env python3
"""
Apply the progression flags migration manually
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import psycopg2

# Load environment variables
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")

if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
    print("Error: SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in .env file")
    sys.exit(1)

# Extract database connection info from Supabase URL
# Format: https://project-ref.supabase.co
project_ref = SUPABASE_URL.replace("https://", "").replace(".supabase.co", "")

# Supabase connection details
DB_HOST = f"db.{project_ref}.supabase.co"
DB_PORT = "5432"
DB_NAME = "postgres"
DB_USER = "postgres"
DB_PASSWORD = SUPABASE_SERVICE_KEY  # Service key can be used as password for direct DB connection

def read_migration_file():
    """Read the migration file."""
    migration_path = Path("migrations/007_progression_flags.sql")
    if not migration_path.exists():
        print(f"Migration file not found: {migration_path}")
        sys.exit(1)
    
    with open(migration_path, 'r', encoding='utf-8') as f:
        return f.read()

def apply_migration():
    """Apply the migration to the database."""
    migration_sql = read_migration_file()
    
    print("Applying progression flags migration...")
    print("=" * 60)
    
    try:
        # Connect to PostgreSQL database
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        
        cursor = conn.cursor()
        
        # Execute the migration
        cursor.execute(migration_sql)
        conn.commit()
        
        print("✓ Migration applied successfully!")
        
        # Verify the columns were added
        cursor.execute("""
            SELECT column_name, data_type, column_default 
            FROM information_schema.columns 
            WHERE table_name = 'session_exercises' 
            AND column_name IN ('suggested_weight', 'progression_reason')
            ORDER BY column_name
        """)
        
        results = cursor.fetchall()
        if results:
            print("✓ Verified columns exist:")
            for result in results:
                print(f"  - {result[0]}: {result[1]} (default: {result[2]})")
        else:
            print("⚠ Warning: Could not verify new columns")
        
        # Check if index was created
        cursor.execute("""
            SELECT indexname 
            FROM pg_indexes 
            WHERE tablename = 'session_exercises' 
            AND indexname = 'idx_session_exercises_needs_progression'
        """)
        
        index_result = cursor.fetchone()
        if index_result:
            print(f"✓ Verified index exists: {index_result[0]}")
        else:
            print("⚠ Warning: Could not verify progression index")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"✗ Error applying migration: {e}")
        sys.exit(1)

if __name__ == "__main__":
    print("Progression Flags Migration Tool")
    print("=" * 60)
    apply_migration()
    print("=" * 60)
    print("Migration complete! You can now use progression flag functionality.")