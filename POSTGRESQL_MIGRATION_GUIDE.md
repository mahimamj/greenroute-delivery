# PostgreSQL Migration Guide

This document outlines the complete migration from MySQL to PostgreSQL for the Zomato project.

## Changes Made

### 1. Dependencies Updated
- **requirements.txt**: Replaced `mysql-connector-python==8.0.26` with `psycopg2-binary==2.9.9`

### 2. Server Configuration (server.py)
- Updated imports: `mysql.connector` → `psycopg2` and `psycopg2.extras`
- Changed database configuration from MySQL to PostgreSQL format
- Updated connection parameters and error handling

### 3. SQL Schema Changes
- `INT AUTO_INCREMENT PRIMARY KEY` → `SERIAL PRIMARY KEY`
- `TINYINT(1)` → `SMALLINT`
- `INT` → `INTEGER`
- Added proper enum type handling for PostgreSQL

### 4. Notebook Files Updated
- **pickupnew.ipynb**: All MySQL connections converted to PostgreSQL
- **Clustering-checkpoint.ipynb**: Needs manual update

## Setup Instructions

### 1. Install PostgreSQL
1. Download and install PostgreSQL
2. Set password for `postgres` user
3. Note the port (default: 5432)

### 2. Install Dependencies
```bash
pip install psycopg2-binary
```

### 3. Update Configuration
Update passwords in configuration files to match your PostgreSQL setup.

### 4. Create Databases
```sql
CREATE DATABASE agentsdb;
CREATE DATABASE ordersdb;
```

### 5. Run Application
```bash
python server.py
npm start
```

## Files Modified
- ✅ requirements.txt
- ✅ server.py  
- ✅ pickupnew.ipynb
- ➕ database_config.py (new)
- ❗ Clustering-checkpoint.ipynb (needs update) 