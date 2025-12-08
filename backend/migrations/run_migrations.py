#!/usr/bin/env python3
"""
Database Migration Runner for Gym Tracker

This script applies SQL migrations to the Supabase database in order.
It reads migration files from the migrations directory and executes them
using the Supabase service role key for admin access.

Usage:
    python migrations/run_migrations.py

Requirements:
    - .env file with SUPABASE_URL and SUPABASE_SERVICE_KEY
    - Migration files in migrations/ directory (001_*.sql, 002_*.sql, etc.)
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client, Client

# Add parent directory to path to import from app
sys.path.insert(0, str(Path(__file__).parent.parent))

# Load environment variables
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")

if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
    print("Error: SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in .env file")
    sys.exit(1)


def get_migration_files():
    """Get all migration files in order."""
    migrations_dir = Path(__file__).parent
    migration_files = sorted(migrations_dir.glob("*.sql"))
    return migration_files


def read_migration_file(file_path: Path) -> str:
    """Read the contents of a migration file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def apply_migration(client: Client, migration_sql: str, migration_name: str):
    """Apply a single migration to the database."""
    print(f"\nApplying migration: {migration_name}")
    print("-" * 60)
    
    try:
        # Execute the SQL using Supabase's RPC or direct SQL execution
        # Note: Supabase Python client doesn't have direct SQL execution
        # This is a placeholder - in practice, you'd use the Supabase SQL Editor
        # or the Supabase CLI for migrations
        
        print(f"✓ Migration {migration_name} would be applied")
        print(f"  (Use Supabase Dashboard SQL Editor to run this migration)")
        print(f"  File: {migration_name}")
        
        return True
    except Exception as e:
        print(f"✗ Error applying migration {migration_name}: {e}")
        return False


def main():
    """Main migration runner."""
    print("=" * 60)
    print("Gym Tracker Database Migration Runner")
    print("=" * 60)
    
    # Create Supabase client with service role key
    try:
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
        print(f"\n✓ Connected to Supabase: {SUPABASE_URL}")
    except Exception as e:
        print(f"\n✗ Failed to connect to Supabase: {e}")
        sys.exit(1)
    
    # Get migration files
    migration_files = get_migration_files()
    
    if not migration_files:
        print("\n✗ No migration files found in migrations/ directory")
        sys.exit(1)
    
    print(f"\nFound {len(migration_files)} migration file(s):")
    for mf in migration_files:
        print(f"  - {mf.name}")
    
    print("\n" + "=" * 60)
    print("IMPORTANT: Supabase Python Client Limitation")
    print("=" * 60)
    print("""
The Supabase Python client does not support direct SQL execution.
To apply these migrations, please use one of these methods:

1. Supabase Dashboard (Recommended):
   - Go to https://app.supabase.com
   - Navigate to SQL Editor
   - Copy and paste each migration file's contents
   - Run each migration in order

2. Supabase CLI:
   - Install: npm install -g supabase
   - Link project: supabase link --project-ref your-ref
   - Apply: supabase db push

3. Manual PostgreSQL Connection:
   - Use psql or any PostgreSQL client
   - Connect using your database credentials
   - Run each migration file

Migration files are located in: {Path(__file__).parent}
""")
    
    print("\nMigration files to apply in order:")
    for i, mf in enumerate(migration_files, 1):
        print(f"\n{i}. {mf.name}")
        print(f"   Path: {mf}")
        sql_content = read_migration_file(mf)
        lines = sql_content.split('\n')
        print(f"   Lines: {len(lines)}")
        print(f"   Size: {len(sql_content)} bytes")
    
    print("\n" + "=" * 60)
    print("Next Steps:")
    print("=" * 60)
    print("1. Open Supabase Dashboard SQL Editor")
    print("2. Copy contents of 001_initial_schema.sql")
    print("3. Run the migration")
    print("4. Copy contents of 002_row_level_security.sql")
    print("5. Run the migration")
    print("6. Verify tables and RLS policies are created")
    print("\nSee migrations/README.md for detailed instructions.")
    print("=" * 60)


if __name__ == "__main__":
    main()
