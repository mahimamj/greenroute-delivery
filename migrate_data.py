#!/usr/bin/env python3
"""
Data Migration Script: MySQL to PostgreSQL
This script migrates data from MySQL databases to PostgreSQL databases.
"""

import mysql.connector
import psycopg2
import psycopg2.extras
from datetime import datetime
import sys

# MySQL Configuration (source)
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Update with your MySQL password
}

# PostgreSQL Configuration (destination)
POSTGRESQL_CONFIG = {
    'host': 'localhost',
    'user': 'postgres',
    'password': 'password',  # Update with your PostgreSQL password
    'port': 5432
}

def log_message(message):
    """Log messages with timestamp"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}")

def test_mysql_connection():
    """Test MySQL connection"""
    try:
        log_message("Testing MySQL connection...")
        conn = mysql.connector.connect(**MYSQL_CONFIG)
        cursor = conn.cursor()
        cursor.execute("SHOW DATABASES")
        databases = [db[0] for db in cursor.fetchall()]
        log_message(f"✅ MySQL connection successful. Available databases: {databases}")
        cursor.close()
        conn.close()
        return databases
    except Exception as e:
        log_message(f"❌ MySQL connection failed: {e}")
        return None

def test_postgresql_connection():
    """Test PostgreSQL connection"""
    try:
        log_message("Testing PostgreSQL connection...")
        # Connect to default postgres database first
        temp_config = POSTGRESQL_CONFIG.copy()
        temp_config['database'] = 'postgres'
        conn = psycopg2.connect(**temp_config)
        cursor = conn.cursor()
        cursor.execute("SELECT datname FROM pg_database WHERE datistemplate = false")
        databases = [db[0] for db in cursor.fetchall()]
        log_message(f"✅ PostgreSQL connection successful. Available databases: {databases}")
        cursor.close()
        conn.close()
        return databases
    except Exception as e:
        log_message(f"❌ PostgreSQL connection failed: {e}")
        return None

def create_postgresql_databases():
    """Create PostgreSQL databases if they don't exist"""
    try:
        log_message("Creating PostgreSQL databases...")
        # Connect to default postgres database
        temp_config = POSTGRESQL_CONFIG.copy()
        temp_config['database'] = 'postgres'
        conn = psycopg2.connect(**temp_config)
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Create agentsdb
        cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'agentsdb'")
        if not cursor.fetchone():
            cursor.execute("CREATE DATABASE agentsdb")
            log_message("✅ Created agentsdb database")
        else:
            log_message("ℹ️ agentsdb already exists")
            
        # Create ordersdb
        cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'ordersdb'")
        if not cursor.fetchone():
            cursor.execute("CREATE DATABASE ordersdb")
            log_message("✅ Created ordersdb database")
        else:
            log_message("ℹ️ ordersdb already exists")
            
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        log_message(f"❌ Failed to create PostgreSQL databases: {e}")
        return False

def migrate_agentsdb():
    """Migrate agentsdb from MySQL to PostgreSQL"""
    try:
        log_message("Starting agentsdb migration...")
        
        # Connect to MySQL
        mysql_config = MYSQL_CONFIG.copy()
        mysql_config['database'] = 'agentsdb'
        mysql_conn = mysql.connector.connect(**mysql_config)
        mysql_cursor = mysql_conn.cursor(dictionary=True)
        
        # Connect to PostgreSQL
        pg_config = POSTGRESQL_CONFIG.copy()
        pg_config['database'] = 'agentsdb'
        pg_conn = psycopg2.connect(**pg_config)
        pg_cursor = pg_conn.cursor()
        
        # Create tables in PostgreSQL (using the schema from server.py)
        log_message("Creating PostgreSQL tables...")
        
        # Create enum type for orders
        pg_cursor.execute("""
            DO $$ BEGIN
                CREATE TYPE order_status AS ENUM ('pending', 'assigned', 'delivered');
            EXCEPTION
                WHEN duplicate_object THEN null;
            END $$;
        """)
        
        # Create personal table
        pg_cursor.execute("""
            CREATE TABLE IF NOT EXISTS personal (
                id SERIAL PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                phone_number VARCHAR(20) NOT NULL,
                is_available SMALLINT DEFAULT 0,
                vehicle_type VARCHAR(20) DEFAULT NULL,
                latitude DECIMAL(10, 8) DEFAULT NULL,
                longitude DECIMAL(11, 8) DEFAULT NULL
            )
        """)
        
        # Create orders table
        pg_cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id SERIAL PRIMARY KEY,
                customer_name VARCHAR(255) NOT NULL,
                customer_phone VARCHAR(20) NOT NULL,
                delivery_address VARCHAR(255) NOT NULL,
                latitude DECIMAL(10, 8) NOT NULL,
                longitude DECIMAL(11, 8) NOT NULL,
                status order_status DEFAULT 'pending',
                agent_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (agent_id) REFERENCES personal(id) ON DELETE SET NULL
            )
        """)
        
        # Create agent_assignments table
        pg_cursor.execute("""
            CREATE TABLE IF NOT EXISTS agent_assignments (
                id SERIAL PRIMARY KEY,
                agent_id INTEGER NOT NULL,
                location VARCHAR(255) NOT NULL,
                latitude DECIMAL(10, 8) NOT NULL,
                longitude DECIMAL(11, 8) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (agent_id) REFERENCES personal(id) ON DELETE CASCADE
            )
        """)
        
        pg_conn.commit()
        log_message("✅ PostgreSQL tables created")
        
        # Migrate personal table
        log_message("Migrating personal table...")
        mysql_cursor.execute("SELECT * FROM personal")
        personal_data = mysql_cursor.fetchall()
        
        if personal_data:
            # Clear existing data
            pg_cursor.execute("TRUNCATE TABLE agent_assignments, orders, personal RESTART IDENTITY CASCADE")
            
            for row in personal_data:
                pg_cursor.execute("""
                    INSERT INTO personal (name, email, password_hash, phone_number, is_available, vehicle_type, latitude, longitude)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    row['name'], row['email'], row['password_hash'], row['phone_number'],
                    row['is_available'], row['vehicle_type'], row['latitude'], row['longitude']
                ))
            log_message(f"✅ Migrated {len(personal_data)} records from personal table")
        else:
            log_message("ℹ️ No data in personal table")
        
        # Migrate orders table (if exists)
        try:
            mysql_cursor.execute("SELECT * FROM orders")
            orders_data = mysql_cursor.fetchall()
            if orders_data:
                for row in orders_data:
                    pg_cursor.execute("""
                        INSERT INTO orders (customer_name, customer_phone, delivery_address, latitude, longitude, status, agent_id, created_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        row['customer_name'], row['customer_phone'], row['delivery_address'],
                        row['latitude'], row['longitude'], row['status'], row['agent_id'], row['created_at']
                    ))
                log_message(f"✅ Migrated {len(orders_data)} records from orders table")
            else:
                log_message("ℹ️ No data in orders table")
        except mysql.connector.Error:
            log_message("ℹ️ orders table doesn't exist in MySQL")
        
        # Migrate agent_assignments table (if exists)
        try:
            mysql_cursor.execute("SELECT * FROM agent_assignments")
            assignments_data = mysql_cursor.fetchall()
            if assignments_data:
                for row in assignments_data:
                    pg_cursor.execute("""
                        INSERT INTO agent_assignments (agent_id, location, latitude, longitude, created_at)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (
                        row['agent_id'], row['location'], row['latitude'], row['longitude'], row['created_at']
                    ))
                log_message(f"✅ Migrated {len(assignments_data)} records from agent_assignments table")
            else:
                log_message("ℹ️ No data in agent_assignments table")
        except mysql.connector.Error:
            log_message("ℹ️ agent_assignments table doesn't exist in MySQL")
        
        pg_conn.commit()
        
        # Close connections
        mysql_cursor.close()
        mysql_conn.close()
        pg_cursor.close()
        pg_conn.close()
        
        log_message("✅ agentsdb migration completed successfully")
        return True
        
    except Exception as e:
        log_message(f"❌ agentsdb migration failed: {e}")
        return False

def migrate_ordersdb():
    """Migrate ordersdb from MySQL to PostgreSQL"""
    try:
        log_message("Starting ordersdb migration...")
        
        # Check if MySQL ordersdb exists
        mysql_config = MYSQL_CONFIG.copy()
        try:
            mysql_config['database'] = 'ordersdb'
            mysql_conn = mysql.connector.connect(**mysql_config)
            mysql_cursor = mysql_conn.cursor(dictionary=True)
        except mysql.connector.Error as e:
            log_message(f"ℹ️ MySQL ordersdb doesn't exist or can't connect: {e}")
            return True
        
        # Connect to PostgreSQL
        pg_config = POSTGRESQL_CONFIG.copy()
        pg_config['database'] = 'ordersdb'
        pg_conn = psycopg2.connect(**pg_config)
        pg_cursor = pg_conn.cursor()
        
        # Get list of tables in MySQL ordersdb
        mysql_cursor.execute("SHOW TABLES")
        tables = [table[f'Tables_in_ordersdb'] for table in mysql_cursor.fetchall()]
        log_message(f"Found tables in MySQL ordersdb: {tables}")
        
        # Migrate each table
        for table_name in tables:
            log_message(f"Migrating table: {table_name}")
            
            # Get table structure
            mysql_cursor.execute(f"DESCRIBE {table_name}")
            columns = mysql_cursor.fetchall()
            
            # Get table data
            mysql_cursor.execute(f"SELECT * FROM {table_name}")
            table_data = mysql_cursor.fetchall()
            
            if table_data:
                # Create a simple table structure in PostgreSQL
                # Note: This is a basic migration - you might need to adjust data types
                column_names = [col['Field'] for col in columns]
                
                # For neworder table (common in your project)
                if table_name == 'neworder':
                    pg_cursor.execute("""
                        CREATE TABLE IF NOT EXISTS neworder (
                            id SERIAL PRIMARY KEY,
                            pickup_address TEXT,
                            pickup_lat DECIMAL(10, 8),
                            pickup_lon DECIMAL(11, 8),
                            delivery_address TEXT,
                            delivery_lat DECIMAL(10, 8),
                            delivery_lon DECIMAL(11, 8),
                            customer_name VARCHAR(255),
                            customer_phone VARCHAR(20),
                            status VARCHAR(50) DEFAULT 'pending',
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        )
                    """)
                    
                    # Clear existing data
                    pg_cursor.execute(f"TRUNCATE TABLE {table_name} RESTART IDENTITY CASCADE")
                    
                    # Insert data
                    for row in table_data:
                        # Adjust this based on your actual table structure
                        values = tuple(row.values())
                        placeholders = ', '.join(['%s'] * len(values))
                        pg_cursor.execute(f"INSERT INTO {table_name} ({', '.join(column_names)}) VALUES ({placeholders})", values)
                    
                    log_message(f"✅ Migrated {len(table_data)} records from {table_name}")
                else:
                    log_message(f"⚠️ Skipping {table_name} - manual migration may be needed")
            else:
                log_message(f"ℹ️ No data in {table_name}")
        
        pg_conn.commit()
        
        # Close connections
        mysql_cursor.close()
        mysql_conn.close()
        pg_cursor.close()
        pg_conn.close()
        
        log_message("✅ ordersdb migration completed successfully")
        return True
        
    except Exception as e:
        log_message(f"❌ ordersdb migration failed: {e}")
        return False

def verify_migration():
    """Verify the migration by checking data counts"""
    try:
        log_message("Verifying migration...")
        
        # Check PostgreSQL data
        pg_config = POSTGRESQL_CONFIG.copy()
        
        # Check agentsdb
        pg_config['database'] = 'agentsdb'
        pg_conn = psycopg2.connect(**pg_config)
        pg_cursor = pg_conn.cursor()
        
        pg_cursor.execute("SELECT COUNT(*) FROM personal")
        personal_count = pg_cursor.fetchone()[0]
        log_message(f"PostgreSQL agentsdb.personal: {personal_count} records")
        
        try:
            pg_cursor.execute("SELECT COUNT(*) FROM agent_assignments")
            assignments_count = pg_cursor.fetchone()[0]
            log_message(f"PostgreSQL agentsdb.agent_assignments: {assignments_count} records")
        except:
            log_message("PostgreSQL agentsdb.agent_assignments: table doesn't exist")
        
        pg_cursor.close()
        pg_conn.close()
        
        # Check ordersdb
        try:
            pg_config['database'] = 'ordersdb'
            pg_conn = psycopg2.connect(**pg_config)
            pg_cursor = pg_conn.cursor()
            
            pg_cursor.execute("SELECT COUNT(*) FROM neworder")
            orders_count = pg_cursor.fetchone()[0]
            log_message(f"PostgreSQL ordersdb.neworder: {orders_count} records")
            
            pg_cursor.close()
            pg_conn.close()
        except:
            log_message("PostgreSQL ordersdb: no tables or connection failed")
        
        log_message("✅ Migration verification completed")
        return True
        
    except Exception as e:
        log_message(f"❌ Migration verification failed: {e}")
        return False

def main():
    """Main migration function"""
    log_message("🚀 Starting MySQL to PostgreSQL data migration")
    
    # Test connections
    mysql_dbs = test_mysql_connection()
    if not mysql_dbs:
        log_message("❌ Cannot proceed without MySQL connection")
        return False
        
    pg_dbs = test_postgresql_connection()
    if not pg_dbs:
        log_message("❌ Cannot proceed without PostgreSQL connection")
        return False
    
    # Create PostgreSQL databases
    if not create_postgresql_databases():
        log_message("❌ Failed to create PostgreSQL databases")
        return False
    
    # Migrate data
    success = True
    
    if 'agentsdb' in mysql_dbs:
        success &= migrate_agentsdb()
    else:
        log_message("ℹ️ MySQL agentsdb not found, skipping")
    
    if 'ordersdb' in mysql_dbs:
        success &= migrate_ordersdb()
    else:
        log_message("ℹ️ MySQL ordersdb not found, skipping")
    
    # Verify migration
    verify_migration()
    
    if success:
        log_message("🎉 Migration completed successfully!")
        log_message("Next steps:")
        log_message("1. Update your application configuration")
        log_message("2. Test your application with PostgreSQL")
        log_message("3. Once verified, you can stop using MySQL")
    else:
        log_message("❌ Migration completed with errors. Please check the logs above.")
    
    return success

if __name__ == "__main__":
    # Update these configurations before running
    print("⚠️  IMPORTANT: Update MySQL and PostgreSQL configurations in this script before running!")
    print(f"Current MySQL config: {MYSQL_CONFIG}")
    print(f"Current PostgreSQL config: {POSTGRESQL_CONFIG}")
    
    response = input("\nHave you updated the database configurations? (y/N): ")
    if response.lower() == 'y':
        main()
    else:
        print("Please update the database configurations and run the script again.") 