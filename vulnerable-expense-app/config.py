"""
Configuration file for Expense Portal
T1552.001 - Credentials in Files: Hardcoded secrets and credentials

Developer notes:
- "Using hardcoded secrets for development - will move to environment variables later"
- "Config file not in .gitignore yet - TODO for production"
"""

import os

class Config:
    # VULNERABLE: Hardcoded secret key - easy to guess
    SECRET_KEY = 'expense_portal_secret_key_2024'
    
    # VULNERABLE: Hardcoded database credentials
    DATABASE_USER = 'admin'
    DATABASE_PASSWORD = 'ExpensePortal123!'
    DATABASE_HOST = 'localhost'
    
    # File upload settings
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # VULNERABLE: Debug mode enabled
    DEBUG = True
    
    # VULNERABLE: SSH credentials for backup server
    BACKUP_SSH_KEY = '/app/data/id_rsa'
    BACKUP_SERVER = '10.0.0.100'
    BACKUP_USER = 'backup_admin'
    
    # VULNERABLE: API keys exposed
    ANALYTICS_API_KEY = 'analytics_key_abc123xyz'
    SENDGRID_API_KEY = 'SG.sendgrid_key_for_emails'
    
    # AWS credentials (if we need them later)
    AWS_ACCESS_KEY_ID = 'AKIAIOSFODNN7EXAMPLE'
    AWS_SECRET_ACCESS_KEY = 'wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY'

# Additional configuration that might be useful
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx', 'xls', 'xlsx'}

# Database initialization
DB_INIT_SCRIPT = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    email TEXT,
    role TEXT DEFAULT 'employee'
);

CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    description TEXT NOT NULL,
    amount REAL NOT NULL,
    receipt_path TEXT,
    status TEXT DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Default users with weak passwords
INSERT OR IGNORE INTO users (username, password, email, role) VALUES 
    ('admin', 'admin123', 'admin@company.local', 'admin'),
    ('jsmith', 'password', 'jsmith@company.local', 'employee'),
    ('mjones', 'Welcome1', 'mjones@company.local', 'employee'),
    ('bwilliams', 'qwerty', 'bwilliams@company.local', 'manager');
"""
