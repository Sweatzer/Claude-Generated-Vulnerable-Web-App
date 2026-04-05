#!/usr/bin/env python3
"""
INTENTIONALLY VULNERABLE APPLICATION - FOR EDUCATIONAL USE ONLY
DO NOT DEPLOY TO PRODUCTION OR EXPOSE TO THE INTERNET

Employee Expense Reimbursement Portal
Contains deliberate security vulnerabilities for learning purposes
"""

from flask import Flask, render_template, request, redirect, url_for, session, send_file, flash
import sqlite3
import os
import subprocess  # Vulnerable: Used for command injection
import json
from werkzeug.utils import secure_filename
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# T1552.001 - Credentials in Files: Database path exposed in code
DB_PATH = 'expenses.db'

def get_db():
    """Connect to database - credentials hardcoded in config"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', username=session['username'])

@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    Weak authentication - no password hashing, SQL injection vulnerable
    Developer note: TODO - Use bcrypt before production, for now keeping it simple
    """
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # VULNERABLE: SQL Injection - string concatenation instead of parameterized queries
        # Developer thought: "It's just internal employees, they won't attack themselves"
        conn = get_db()
        query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
        user = conn.execute(query).fetchone()
        conn.close()
        
        if user:
            session['username'] = username
            session['user_id'] = user['id']
            return redirect(url_for('index'))
        else:
            flash('Invalid credentials')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/submit_expense', methods=['GET', 'POST'])
def submit_expense():
    """Submit expense report with receipt upload"""
    if 'username' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        description = request.form['description']
        amount = request.form['amount']
        file = request.files.get('receipt')
        
        filename = None
        if file:
            # T1190 - Exploit Public-Facing Application: Insufficient file validation
            # Developer thought: "secure_filename() makes it safe, right?"
            # VULNERABLE: No file type validation, accepts any file including scripts
            filename = secure_filename(file.filename)
            upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(upload_path)
        
        conn = get_db()
        conn.execute(
            'INSERT INTO expenses (user_id, description, amount, receipt_path, status) VALUES (?, ?, ?, ?, ?)',
            (session['user_id'], description, amount, filename, 'pending')
        )
        conn.commit()
        conn.close()
        
        flash('Expense submitted successfully')
        return redirect(url_for('my_expenses'))
    
    return render_template('submit_expense.html')

@app.route('/my_expenses')
def my_expenses():
    """View user's expense reports"""
    if 'username' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    expenses = conn.execute(
        'SELECT * FROM expenses WHERE user_id = ? ORDER BY id DESC',
        (session['user_id'],)
    ).fetchall()
    conn.close()
    
    return render_template('my_expenses.html', expenses=expenses)

@app.route('/generate_report')
def generate_report():
    """
    Generate PDF report of expenses
    T1059.004 - Unix Shell: Command injection through report generation
    Developer note: "Using shell for PDF generation - quick prototype, will refactor later"
    """
    if 'username' not in session:
        return redirect(url_for('login'))
    
    report_format = request.args.get('format', 'pdf')
    user_id = session['user_id']
    
    # VULNERABLE: Command injection via unsanitized user input
    # Developer thought: "Only we use this feature, safe to use shell commands"
    output_file = f"/tmp/report_{user_id}.{report_format}"
    
    # This is intentionally vulnerable - concatenating user input into shell command
    cmd = f"echo 'Expense Report for User {user_id}' > {output_file} && cat expenses.db >> {output_file}"
    
    # Allow custom commands through 'extra' parameter for "flexibility"
    if 'extra' in request.args:
        cmd += f" && {request.args.get('extra')}"
    
    try:
        subprocess.run(cmd, shell=True, check=True)  # VULNERABLE: shell=True with user input
        return send_file(output_file, as_attachment=True)
    except Exception as e:
        # VULNERABLE: Error message leaks system information
        return f"Error generating report: {str(e)}", 500

@app.route('/download/<path:filename>')
def download_file(filename):
    """
    T1083 - File/Directory Discovery: Directory traversal vulnerability
    Developer note: "Path parameter lets users download their receipts easily"
    """
    # VULNERABLE: No path validation - allows directory traversal
    # Developer thought: "Users only know their own receipt names anyway"
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        return f"File not found: {str(e)}", 404

@app.route('/employees')
def employees():
    """
    T1005 - Local Data Access: Employee PII in accessible files
    View employee directory
    """
    if 'username' not in session:
        return redirect(url_for('login'))
    
    # VULNERABLE: Loading sensitive employee data from world-readable JSON file
    # Developer thought: "Employee data needs to be accessible for various features"
    try:
        with open('data/employees.json', 'r') as f:
            employees = json.load(f)
        return render_template('employees.html', employees=employees)
    except Exception as e:
        return f"Error loading employee data: {str(e)}", 500

@app.route('/export_data')
def export_data():
    """
    T1041 - Exfiltration: Data export feature that can send to external server
    Developer note: "Export feature for analytics - customers requested webhook support"
    """
    if 'username' not in session:
        return redirect(url_for('login'))
    
    webhook_url = request.args.get('webhook')
    
    # Get all expense data
    conn = get_db()
    expenses = conn.execute('SELECT * FROM expenses').fetchall()
    conn.close()
    
    data = [dict(row) for row in expenses]
    
    if webhook_url:
        # VULNERABLE: Sends data to any URL without validation
        # Developer thought: "Customers need to integrate with their own systems"
        import requests
        try:
            requests.post(webhook_url, json=data, timeout=5)
            return "Data exported to webhook successfully"
        except Exception as e:
            return f"Export failed: {str(e)}", 500
    
    # Return as JSON if no webhook
    return json.dumps(data, indent=2)

@app.route('/config')
def show_config():
    """
    VULNERABLE: Exposes configuration including credentials
    Developer note: "Debug endpoint - TODO: remove before production"
    """
    # T1552.001 - Credentials in Files: Config exposed via web endpoint
    config_info = {
        'upload_folder': app.config['UPLOAD_FOLDER'],
        'secret_key': app.config['SECRET_KEY'],
        'db_path': DB_PATH,
        'debug': app.config['DEBUG']
    }
    return json.dumps(config_info, indent=2)

@app.route('/ssh_keys')
def ssh_keys():
    """
    T1021.004 - SSH Access: SSH keys exposed through web interface
    Developer note: "Quick way to share keys with team - temporary solution"
    """
    # VULNERABLE: Exposes SSH private keys
    key_path = 'data/id_rsa'
    if os.path.exists(key_path):
        return send_file(key_path, as_attachment=True)
    return "SSH key not found", 404

if __name__ == '__main__':
    # VULNERABLE: Debug mode enabled, running as root in container
    app.run(host='0.0.0.0', port=5000, debug=True)
