from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import logging
import sys
import os

# Set up logging with more detailed format
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:3000", "http://localhost:3001"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization", "Accept"],
        "expose_headers": ["Content-Type", "Authorization"],
        "supports_credentials": True,
        "max_age": 3600
    }
})

# Database configuration
DB_PATH = 'agentsdb.sqlite'

# Create database connection
def get_db_connection():
    try:
        logger.info(f"Attempting to connect to SQLite database: {DB_PATH}")
        connection = sqlite3.connect(DB_PATH)
        connection.row_factory = sqlite3.Row  # Enable dict-like access
        logger.info("Database connection successful")
        return connection
    except sqlite3.Error as err:
        logger.error(f"Database connection failed: {err}")
        raise

# Initialize database
def init_db():
    try:
        logger.info("Initializing SQLite database...")
        conn = get_db_connection()
        cursor = conn.cursor()

        # Create personal table if it doesn't exist
        logger.info("Creating personal table if not exists...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS personal (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                phone_number TEXT NOT NULL,
                is_available INTEGER DEFAULT 0,
                vehicle_type TEXT DEFAULT NULL,
                latitude REAL DEFAULT NULL,
                longitude REAL DEFAULT NULL
            )
        ''')

        # Create orders table if it doesn't exist
        logger.info("Creating orders table if not exists...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                customer_phone TEXT NOT NULL,
                delivery_address TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'assigned', 'delivered')),
                agent_id INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (agent_id) REFERENCES personal(id) ON DELETE SET NULL
            )
        ''')

        # Create agent_assignments table if it doesn't exist
        logger.info("Creating agent_assignments table if not exists...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS agent_assignments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id INTEGER NOT NULL,
                location TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (agent_id) REFERENCES personal(id) ON DELETE CASCADE
            )
        ''')

        logger.info("Database initialization completed successfully")
        conn.commit()

    except sqlite3.Error as err:
        logger.error(f"Database initialization failed: {err}")
        raise
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

# Register route
@app.route('/api/agent/register', methods=['POST', 'OPTIONS'])
def register():
    if request.method == 'OPTIONS':
        return '', 200
        
    data = request.json
    logger.info(f"Received registration request with data: {data}")
    
    name = data.get('name')
    email = data.get('email', '').lower()
    password = data.get('password')
    phone = data.get('phone')
    is_available = data.get('is_available', 0)
    vehicle_type = data.get('vehicle_type', None)

    logger.info(f"Processing registration for email: {email}")

    if not all([name, email, password, phone]):
        logger.warning("Missing required fields in registration request")
        return jsonify({'success': False, 'error': 'Name, email, password and phone are required'}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Check if email already exists
        logger.info(f"Checking if email {email} already exists")
        cursor.execute('SELECT email FROM personal WHERE LOWER(email) = ?', (email,))
        if cursor.fetchone():
            logger.warning(f"Email {email} already registered")
            return jsonify({'success': False, 'error': 'Email already registered'}), 409

        # Insert new agent
        logger.info(f"Inserting new agent with email: {email}")
        cursor.execute('''
            INSERT INTO personal (name, email, password_hash, phone_number, is_available, vehicle_type) 
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, email, password, phone, is_available, vehicle_type))
        conn.commit()

        # Get the newly created agent's ID
        cursor.execute('SELECT id FROM personal WHERE email = ?', (email,))
        agent_id = cursor.fetchone()[0]

        logger.info(f"Registration successful for email: {email}")
        return jsonify({
            'success': True,
            'message': 'Registration successful',
            'agent': {
                'id': str(agent_id),
                'name': name,
                'email': email
            }
        })

    except sqlite3.IntegrityError as e:
        logger.error(f"Database integrity error: {str(e)}")
        return jsonify({'success': False, 'error': 'Email already registered'}), 409
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

# Login route
@app.route('/api/agent/login', methods=['POST', 'OPTIONS'])
def login():
    if request.method == 'OPTIONS':
        return '', 200
        
    data = request.json
    logger.info(f"Received login request for email: {data.get('email')}")
    
    email = data.get('email', '').lower()
    password = data.get('password')

    if not email or not password:
        logger.warning("Missing email or password in login request")
        return jsonify({'error': 'Email and password are required'}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        logger.info(f"Checking credentials for email: {email}")
        cursor.execute('''
            SELECT id, name, email, phone_number, is_available, vehicle_type, password_hash 
            FROM personal 
            WHERE LOWER(email) = ?
        ''', (email,))
        agent = cursor.fetchone()

        if agent and agent['password_hash'] == password:
            # Update is_available and vehicle_type if provided
            is_available = data.get('is_available')
            vehicle_type = data.get('vehicle_type')
            if is_available is not None or vehicle_type is not None:
                update_fields = []
                update_values = []
                if is_available is not None:
                    update_fields.append("is_available = ?")
                    update_values.append(is_available)
                if vehicle_type is not None:
                    update_fields.append("vehicle_type = ?")
                    update_values.append(vehicle_type)
                update_values.append(agent['id'])
                cursor.execute(f"UPDATE personal SET {', '.join(update_fields)} WHERE id = ?", tuple(update_values))
                conn.commit()
            return jsonify({
                'success': True,
                'message': 'Login successful',
                'agent': {
                    'id': str(agent['id']),
                    'email': agent['email'],
                    'name': agent['name'],
                    'phone_number': agent['phone_number'],
                    'is_available': bool(is_available) if is_available is not None else bool(agent['is_available']),
                    'vehicle_type': vehicle_type if vehicle_type is not None else agent['vehicle_type']
                }
            })
        elif agent:
            logger.warning(f"Invalid password for email: {email}")
            return jsonify({'success': False, 'error': 'Invalid password'}), 401
        else:
            logger.warning(f"Email not found: {email}")
            return jsonify({'success': False, 'error': 'Email not registered'}), 401

    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/api/agent/locations/<int:agent_id>', methods=['GET'])
def get_agent_locations(agent_id):
    logger.info(f"Received request for agent locations. Agent ID: {agent_id}")
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # First verify if the agent exists
        cursor.execute('SELECT id FROM personal WHERE id = ?', (agent_id,))
        if not cursor.fetchone():
            logger.warning(f"Agent not found with ID: {agent_id}")
            return jsonify({'error': 'Agent not found'}), 404
        
        # Get all locations assigned to this agent from agent_assignments table
        logger.info(f"Fetching locations for agent ID: {agent_id}")
        cursor.execute('''
            SELECT id, location as address, latitude, longitude, created_at
            FROM agent_assignments 
            WHERE agent_id = ?
            ORDER BY created_at ASC
        ''', (agent_id,))
        
        locations = cursor.fetchall()
        logger.info(f"Found {len(locations)} locations for agent ID: {agent_id}")
        
        # Format the response to match the expected structure
        formatted_locations = []
        for loc in locations:
            try:
                formatted_locations.append({
                    'id': loc['id'],
                    'address': loc['address'],
                    'latitude': float(loc['latitude']),
                    'longitude': float(loc['longitude']),
                    'customer_name': 'Delivery Location',  # Default name since we don't have customer info
                    'phone': 'N/A'  # Default phone since we don't have customer info
                })
            except (ValueError, TypeError) as e:
                logger.error(f"Error formatting location data: {str(e)}")
                continue
        
        return jsonify(formatted_locations)
        
    except sqlite3.Error as e:
        logger.error(f"Database error while fetching agent locations: {str(e)}")
        return jsonify({'error': 'Database error occurred'}), 500
    except Exception as e:
        logger.error(f"Unexpected error while fetching agent locations: {str(e)}")
        return jsonify({'error': 'An unexpected error occurred'}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/api/assign-agent', methods=['POST'])
def assign_agent():
    data = request.json
    location = data.get('location')
    latitude = data.get('latitude')
    longitude = data.get('longitude')

    if not all([location, latitude, longitude]):
        return jsonify({'success': False, 'error': 'Missing required fields'}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Select available agent with the fewest assignments
        cursor.execute('''
            SELECT p.id
            FROM personal p
            LEFT JOIN agent_assignments a ON p.id = a.agent_id
            WHERE p.is_available = 1
            GROUP BY p.id
            ORDER BY COUNT(a.id) ASC
            LIMIT 1
        ''')
        result = cursor.fetchone()
        if not result:
            return jsonify({'success': False, 'error': 'No available agent found'}), 400
        agent_id = result[0]

        # Insert assignment
        cursor.execute('''
            INSERT INTO agent_assignments (agent_id, location, latitude, longitude)
            VALUES (?, ?, ?, ?)
        ''', (agent_id, location, latitude, longitude))

        # Set agent as unavailable
        cursor.execute('''
            UPDATE personal SET is_available = 0 WHERE id = ?
        ''', (agent_id,))

        conn.commit()
        return jsonify({'success': True, 'message': 'Agent assigned and set to unavailable.', 'agent_id': agent_id})
    except Exception as e:
        if 'conn' in locals():
            conn.rollback()
        logger.error(f"Error assigning agent: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

# Run server
if __name__ == '__main__':
    try:
        init_db()
        logger.info("Starting Flask server on port 5000...")
        app.run(port=5000, debug=True)
    except Exception as e:
        logger.error(f"Server startup failed: {str(e)}") 