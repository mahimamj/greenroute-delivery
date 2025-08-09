# PostgreSQL Database Configuration
# This file contains centralized database configuration for the entire project

import psycopg2
import psycopg2.extras

# Database connection parameters
DB_CONFIG = {
    'host': 'localhost',
    'user': 'postgres',
    'password': 'password',  # Change this to your PostgreSQL password
    'port': 5432
}

# Database names
ORDERS_DB = 'ordersdb'
AGENTS_DB = 'agentsdb'

def get_orders_connection():
    """Get connection to orders database"""
    config = DB_CONFIG.copy()
    config['database'] = ORDERS_DB
    return psycopg2.connect(**config)

def get_agents_connection():
    """Get connection to agents database"""
    config = DB_CONFIG.copy()
    config['database'] = AGENTS_DB
    return psycopg2.connect(**config)

def get_dict_cursor_connection(database_name):
    """Get connection with dictionary cursor for easier data handling"""
    config = DB_CONFIG.copy()
    config['database'] = database_name
    conn = psycopg2.connect(**config)
    return conn, conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

# Example usage:
# from database_config import get_orders_connection, get_agents_connection
# 
# # For orders database
# conn = get_orders_connection()
# cursor = conn.cursor()
# 
# # For agents database with dictionary cursor
# conn, cursor = get_dict_cursor_connection('agentsdb') 