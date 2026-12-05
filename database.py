import sqlite3
import os
import sys
from datetime import datetime, timedelta

def get_db_path():
    """Get the correct path for the database file whether running as script or executable"""
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        db_path = os.path.join(os.path.dirname(sys.executable), 'store.db')
        print(f"Running as executable, database path: {db_path}")
    else:
        # Running as script - use absolute path based on this script's location
        script_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(script_dir, 'store.db')
        print(f"Running as script, database path: {db_path}")
    
    # Ensure the database directory exists
    db_dir = os.path.dirname(db_path)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir)
    
    return db_path

def get_db_connection():
    db_path = get_db_path()
    print(f"Connecting to database: {db_path}")
    
    # Create database file if it doesn't exist
    if not os.path.exists(db_path):
        print(f"Database file does not exist, will create it: {db_path}")
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    # Enable foreign key constraints
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    print("Initializing database...")
    conn = get_db_connection()
    
    # Enable foreign key constraints
    conn.execute("PRAGMA foreign_keys = ON")
    
    # Create categories table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT NOT NULL,
            description TEXT
        )
    ''')
    
    # Create items table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            category_id INTEGER,
            unit TEXT,
            description TEXT,
            min_stock REAL DEFAULT 0,
            max_stock REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories (id) ON DELETE CASCADE
        )
    ''')
    
    # Create vendors table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS vendors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vendor_name TEXT,
            contact_person TEXT,
            phone TEXT,
            email TEXT,
            address TEXT
        )
    ''')
    
    # Create production_lines table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS production_lines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            line_name TEXT NOT NULL,
            description TEXT
        )
    ''')
    
    # Create transactions table with the correct column names
    conn.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_date DATE NOT NULL,
            item_id INTEGER NOT NULL,
            transaction_type TEXT NOT NULL, -- 'IN' or 'OUT'
            quantity REAL NOT NULL,
            unit TEXT,
            party_id INTEGER, -- vendor_id for IN, line_id for OUT
            bill_dc_no TEXT,
            batch_no TEXT,
            expiry DATE,
            remarks TEXT,
            FOREIGN KEY (item_id) REFERENCES items (id) ON DELETE CASCADE
        )
    ''')
    
    # Note: Foreign key constraints for party_id are handled in application logic
    # because party_id can reference either vendors.id or production_lines.id
    # depending on transaction_type ('IN' or 'OUT')
    
    # Create metadata table for application information
    conn.execute('''
        CREATE TABLE IF NOT EXISTS metadata (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            developer_name TEXT,
            developer_contact TEXT,
            app_version TEXT,
            created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create settings table for application settings
    conn.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            theme TEXT DEFAULT 'light',
            font_size TEXT DEFAULT 'normal'
        )
    ''')
    
    # Insert developer information if not exists
    metadata_exists = conn.execute("SELECT COUNT(*) as count FROM metadata WHERE id = 1").fetchone()['count']
    if metadata_exists == 0:
        conn.execute('''
            INSERT INTO metadata (id, developer_name, developer_contact, app_version)
            VALUES (1, 'Alok Kushwaha', '+91 86000 64212', '1.0')
        ''')
    
    # Insert default settings if not exists
    settings_exists = conn.execute("SELECT COUNT(*) as count FROM settings WHERE id = 1").fetchone()['count']
    if settings_exists == 0:
        conn.execute('''
            INSERT INTO settings (id, theme, font_size)
            VALUES (1, 'light', 'normal')
        ''')
    
    # NOTE: We've removed the demo data insertion section to ensure
    # the application starts with a completely empty database
    
    conn.commit()
    conn.close()

def calculate_current_stock(item_id):
    """Calculate current stock for an item"""
    conn = get_db_connection()
    
    # Sum of all IN transactions
    in_result = conn.execute('''
        SELECT COALESCE(SUM(quantity), 0) as total_in
        FROM transactions 
        WHERE item_id = ? AND transaction_type = 'IN'
    ''', (item_id,)).fetchone()
    
    # Sum of all OUT transactions
    out_result = conn.execute('''
        SELECT COALESCE(SUM(quantity), 0) as total_out
        FROM transactions 
        WHERE item_id = ? AND transaction_type = 'OUT'
    ''', (item_id,)).fetchone()
    
    conn.close()
    
    total_in = in_result['total_in'] if in_result else 0
    total_out = out_result['total_out'] if out_result else 0
    
    return total_in - total_out

def get_all_categories():
    conn = get_db_connection()
    categories = conn.execute('SELECT * FROM categories ORDER BY category_name').fetchall()
    conn.close()
    return categories

def get_all_items():
    conn = get_db_connection()
    items = conn.execute('''
        SELECT i.*, c.category_name 
        FROM items i 
        LEFT JOIN categories c ON i.category_id = c.id 
        ORDER BY i.item_name
    ''').fetchall()
    conn.close()
    return items

def get_all_vendors():
    conn = get_db_connection()
    vendors = conn.execute('SELECT * FROM vendors ORDER BY vendor_name').fetchall()
    conn.close()
    return vendors

def get_all_production_lines():
    conn = get_db_connection()
    lines = conn.execute('SELECT * FROM production_lines ORDER BY line_name').fetchall()
    conn.close()
    return lines

def get_developer_info():
    """Get developer information from metadata table"""
    conn = get_db_connection()
    metadata = conn.execute("SELECT * FROM metadata WHERE id = 1").fetchone()
    conn.close()
    return metadata

def get_app_settings():
    """Get application settings"""
    conn = get_db_connection()
    settings = conn.execute("SELECT * FROM settings WHERE id = 1").fetchone()
    conn.close()
    return settings

def update_app_settings(theme=None, font_size=None):
    """Update application settings"""
    conn = get_db_connection()
    if theme is not None:
        conn.execute("UPDATE settings SET theme = ? WHERE id = 1", (theme,))
    if font_size is not None:
        conn.execute("UPDATE settings SET font_size = ? WHERE id = 1", (font_size,))
    conn.commit()
    conn.close()
