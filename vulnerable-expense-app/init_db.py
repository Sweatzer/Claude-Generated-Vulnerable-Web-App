#!/usr/bin/env python3
"""
Database initialization script
Creates database and populates with sample data
"""

import sqlite3
from config import DB_INIT_SCRIPT

def init_database():
    """Initialize the database with tables and sample data"""
    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()
    
    # Create tables
    cursor.executescript(DB_INIT_SCRIPT)
    
    # Add some sample expenses for testing
    sample_expenses = [
        (1, 'Client lunch meeting', 45.50, 'receipt1.pdf', 'approved'),
        (1, 'Office supplies', 23.99, 'receipt2.jpg', 'pending'),
        (2, 'Conference travel', 450.00, 'receipt3.pdf', 'approved'),
        (2, 'Software license', 99.00, None, 'pending'),
        (3, 'Team building event', 200.00, 'receipt4.jpg', 'approved'),
    ]
    
    for expense in sample_expenses:
        try:
            cursor.execute(
                'INSERT INTO expenses (user_id, description, amount, receipt_path, status) VALUES (?, ?, ?, ?, ?)',
                expense
            )
        except sqlite3.IntegrityError:
            pass  # Skip if already exists
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

if __name__ == '__main__':
    init_database()
