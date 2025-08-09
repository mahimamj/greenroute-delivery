#!/usr/bin/env python3
"""
MySQL Backup Script
Creates a backup of your MySQL databases before migration
"""

import mysql.connector
import json
import csv
import os
from datetime import datetime

# MySQL Configuration
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Update with your MySQL password
}

def create_backup_directory():
    """Create backup directory with timestamp"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = f"mysql_backup_{timestamp}"
    os.makedirs(backup_dir, exist_ok=True)
    return backup_dir

def backup_table_to_json(cursor, table_name, backup_dir):
    """Backup a table to JSON format"""
    try:
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()
        
        if rows:
            # Get column names
            cursor.execute(f"DESCRIBE {table_name}")
            columns = [col[0] for col in cursor.fetchall()]
            
            # Convert rows to dictionaries
            data = []
            for row in rows:
                row_dict = {}
                for i, value in enumerate(row):
                    # Handle datetime objects
                    if hasattr(value, 'isoformat'):
                        row_dict[columns[i]] = value.isoformat()
                    else:
                        row_dict[columns[i]] = value
                data.append(row_dict)
            
            # Save to JSON file
            filename = os.path.join(backup_dir, f"{table_name}.json")
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str)
            
            print(f"✅ Backed up {len(data)} records from {table_name}")
            return True
        else:
            print(f"ℹ️ No data in table {table_name}")
            return True
            
    except Exception as e:
        print(f"❌ Error backing up {table_name}: {e}")
        return False

def backup_database(database_name, backup_dir):
    """Backup entire database"""
    try:
        print(f"\n📦 Backing up database: {database_name}")
        
        # Connect to specific database
        config = MYSQL_CONFIG.copy()
        config['database'] = database_name
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        # Get list of tables
        cursor.execute("SHOW TABLES")
        tables = [table[0] for table in cursor.fetchall()]
        print(f"Found tables: {tables}")
        
        # Create database-specific directory
        db_backup_dir = os.path.join(backup_dir, database_name)
        os.makedirs(db_backup_dir, exist_ok=True)
        
        # Backup each table
        success = True
        for table_name in tables:
            success &= backup_table_to_json(cursor, table_name, db_backup_dir)
        
        # Save database schema
        cursor.execute("SHOW CREATE DATABASE " + database_name)
        create_db_sql = cursor.fetchone()[1]
        
        # Save table schemas
        schema_file = os.path.join(db_backup_dir, "schema.sql")
        with open(schema_file, 'w') as f:
            f.write(f"-- Database: {database_name}\n")
            f.write(f"{create_db_sql};\n\n")
            f.write(f"USE {database_name};\n\n")
            
            for table_name in tables:
                cursor.execute(f"SHOW CREATE TABLE {table_name}")
                create_table_sql = cursor.fetchone()[1]
                f.write(f"-- Table: {table_name}\n")
                f.write(f"{create_table_sql};\n\n")
        
        cursor.close()
        conn.close()
        
        print(f"✅ Database {database_name} backup completed")
        return success
        
    except mysql.connector.Error as e:
        print(f"❌ Failed to backup {database_name}: {e}")
        return False

def main():
    """Main backup function"""
    print("🗄️ MySQL Database Backup Tool")
    print("This will create JSON backups of your MySQL databases")
    
    # Test MySQL connection
    try:
        conn = mysql.connector.connect(**MYSQL_CONFIG)
        cursor = conn.cursor()
        cursor.execute("SHOW DATABASES")
        databases = [db[0] for db in cursor.fetchall()]
        cursor.close()
        conn.close()
        
        print(f"✅ Connected to MySQL. Found databases: {databases}")
        
        # Filter relevant databases
        target_dbs = ['agentsdb', 'ordersdb']
        available_dbs = [db for db in target_dbs if db in databases]
        
        if not available_dbs:
            print("ℹ️ No target databases (agentsdb, ordersdb) found")
            return True
        
        print(f"Will backup: {available_dbs}")
        
        # Create backup directory
        backup_dir = create_backup_directory()
        print(f"📁 Backup directory: {backup_dir}")
        
        # Backup each database
        overall_success = True
        for db_name in available_dbs:
            success = backup_database(db_name, backup_dir)
            overall_success &= success
        
        if overall_success:
            print(f"\n🎉 Backup completed successfully!")
            print(f"📁 Backup saved in: {backup_dir}")
            print("You can now proceed with the migration.")
        else:
            print(f"\n⚠️ Backup completed with some errors.")
            print(f"📁 Partial backup saved in: {backup_dir}")
        
        return overall_success
        
    except mysql.connector.Error as e:
        print(f"❌ MySQL connection failed: {e}")
        print("Please check your MySQL configuration and ensure MySQL is running.")
        return False

if __name__ == "__main__":
    print("⚠️ IMPORTANT: Update MYSQL_CONFIG in this script before running!")
    print(f"Current config: {MYSQL_CONFIG}")
    
    response = input("\nHave you updated the MySQL configuration? (y/N): ")
    if response.lower() == 'y':
        main()
    else:
        print("Please update the MySQL configuration and run the script again.") 