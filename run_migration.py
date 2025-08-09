#!/usr/bin/env python3
"""
Simple Migration Runner
Run this script to migrate your data from MySQL to PostgreSQL
"""

import subprocess
import sys
import os

def check_dependencies():
    """Check if required packages are installed"""
    try:
        import mysql.connector
        import psycopg2
        print("✅ Required packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        print("Please install: pip install mysql-connector-python psycopg2-binary")
        return False

def run_migration():
    """Run the migration script"""
    if not check_dependencies():
        return False
    
    print("🚀 Starting data migration...")
    print("This will migrate data from MySQL to PostgreSQL")
    print("\n⚠️  Make sure you have:")
    print("1. PostgreSQL installed and running")
    print("2. Updated the database passwords in migrate_data.py")
    print("3. Backed up your MySQL data (optional but recommended)")
    
    proceed = input("\nProceed with migration? (y/N): ")
    if proceed.lower() != 'y':
        print("Migration cancelled.")
        return False
    
    try:
        # Run the migration script
        result = subprocess.run([sys.executable, 'migrate_data.py'], 
                              capture_output=True, text=True)
        
        print("Migration output:")
        print(result.stdout)
        
        if result.stderr:
            print("Errors:")
            print(result.stderr)
        
        if result.returncode == 0:
            print("✅ Migration completed successfully!")
            return True
        else:
            print("❌ Migration failed!")
            return False
            
    except Exception as e:
        print(f"❌ Error running migration: {e}")
        return False

if __name__ == "__main__":
    if not os.path.exists('migrate_data.py'):
        print("❌ migrate_data.py not found in current directory")
        sys.exit(1)
    
    success = run_migration()
    sys.exit(0 if success else 1) 