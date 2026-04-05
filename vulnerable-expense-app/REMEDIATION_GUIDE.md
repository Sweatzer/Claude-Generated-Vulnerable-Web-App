# 🛡️ REMEDIATION GUIDE - Security Fixes

## Overview

This guide provides secure code examples and best practices to remediate all vulnerabilities in the Expense Portal application.

---

## 🔒 1. SQL Injection Prevention (T1190)

### Vulnerable Code
```python
# VULNERABLE
query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
user = conn.execute(query).fetchone()
```

### Secure Code
```python
# SECURE: Use parameterized queries
query = "SELECT * FROM users WHERE username=? AND password=?"
user = conn.execute(query, (username, password_hash)).fetchone()
```

### Additional Security Measures

**1.1 Password Hashing**
```python
import bcrypt

# Storing password (registration)
def hash_password(password):
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt)

# Verifying password (login)
def verify_password(password, hashed):
    return bcrypt.checkpw(password.encode('utf-8'), hashed)

# Usage in login
hashed_password = hash_password(password)
# Store hashed_password in database

# Verification
if verify_password(input_password, stored_hash):
    # Login successful
```

**1.2 Input Validation**
```python
import re

def validate_username(username):
    # Only allow alphanumeric and underscore
    if not re.match(r'^[a-zA-Z0-9_]{3,20}$', username):
        raise ValueError("Invalid username format")
    return username

def sanitize_input(user_input):
    # Remove potentially dangerous characters
    dangerous_chars = ["'", '"', ";", "--", "/*", "*/", "xp_", "sp_"]
    for char in dangerous_chars:
        if char in user_input:
            raise ValueError("Invalid characters detected")
    return user_input
```

**1.3 Use ORM**
```python
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)

# Secure query using ORM
user = User.query.filter_by(username=username).first()
```

---

## ⚡ 2. Command Injection Prevention (T1059.004)

### Vulnerable Code
```python
# VULNERABLE
cmd = f"echo 'Report' > {output_file} && cat expenses.db >> {output_file}"
if 'extra' in request.args:
    cmd += f" && {request.args.get('extra')}"
subprocess.run(cmd, shell=True, check=True)
```

### Secure Code

**2.1 Avoid Shell Execution**
```python
# SECURE: Use subprocess without shell
import subprocess
import shutil

def generate_report_secure(user_id, output_format):
    # Validate output format
    allowed_formats = ['pdf', 'txt', 'csv']
    if output_format not in allowed_formats:
        raise ValueError("Invalid format")
    
    # Use safe file operations instead of shell commands
    output_file = f"/tmp/report_{user_id}.{output_format}"
    
    # Use Python libraries instead of shell commands
    with open(output_file, 'w') as f:
        f.write(f'Expense Report for User {user_id}\n')
        # Use proper libraries for data processing
    
    return output_file
```

**2.2 Input Sanitization (If Shell Required)**
```python
import shlex

def sanitize_shell_input(user_input):
    # Use shlex.quote to safely escape shell arguments
    return shlex.quote(user_input)

# Usage
safe_input = sanitize_shell_input(user_input)
cmd = ["command", safe_input]  # Use list instead of string
subprocess.run(cmd, check=True)  # shell=False by default
```

**2.3 Use Libraries Instead of Commands**
```python
# Instead of: subprocess.run("cat file.txt", shell=True)
# Use:
with open('file.txt', 'r') as f:
    content = f.read()

# Instead of: subprocess.run(f"convert image.jpg image.pdf", shell=True)
# Use: PIL/Pillow library
from PIL import Image
img = Image.open('image.jpg')
img.save('image.pdf', 'PDF')
```

---

## 📁 3. File Upload Security (T1190)

### Vulnerable Code
```python
# VULNERABLE
filename = secure_filename(file.filename)
upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
file.save(upload_path)
```

### Secure Code

**3.1 Comprehensive File Validation**
```python
import magic
import os
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'gif'}
ALLOWED_MIME_TYPES = {
    'application/pdf',
    'image/png',
    'image/jpeg',
    'image/gif'
}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def validate_file_upload(file):
    # 1. Check if file exists
    if not file or file.filename == '':
        raise ValueError("No file provided")
    
    # 2. Validate extension
    if not allowed_file(file.filename):
        raise ValueError("File type not allowed")
    
    # 3. Validate file size
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)
    if size > MAX_FILE_SIZE:
        raise ValueError("File too large")
    
    # 4. Validate MIME type using python-magic
    mime = magic.from_buffer(file.read(1024), mime=True)
    file.seek(0)
    if mime not in ALLOWED_MIME_TYPES:
        raise ValueError("Invalid file content")
    
    return True

# Usage
if file and validate_file_upload(file):
    filename = secure_filename(file.filename)
    # Generate random filename to prevent overwriting
    import uuid
    unique_filename = f"{uuid.uuid4()}_{filename}"
    upload_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
    file.save(upload_path)
```

**3.2 Secure Upload Directory**
```python
import os

# Store uploads outside web root
UPLOAD_FOLDER = '/var/uploads'  # Outside /var/www

# Set proper permissions
os.makedirs(UPLOAD_FOLDER, mode=0o750, exist_ok=True)

# Disable script execution in upload directory
# Add .htaccess (Apache) or nginx config:
# location /uploads {
#     types { }
#     default_type application/octet-stream;
# }
```

**3.3 Virus Scanning**
```python
import clamd

def scan_file_for_malware(file_path):
    cd = clamd.ClamdUnixSocket()
    scan_result = cd.scan(file_path)
    
    if scan_result[file_path][0] == 'FOUND':
        os.remove(file_path)  # Delete infected file
        raise ValueError("Malware detected")
    
    return True
```

---

## 🔍 4. Directory Traversal Prevention (T1083)

### Vulnerable Code
```python
# VULNERABLE
file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
return send_file(file_path, as_attachment=True)
```

### Secure Code

**4.1 Path Validation**
```python
import os
from pathlib import Path

def safe_join(directory, filename):
    """Safely join directory and filename, preventing traversal"""
    # Remove any directory separators from filename
    filename = os.path.basename(filename)
    
    # Build the full path
    filepath = os.path.join(directory, filename)
    
    # Resolve to absolute path
    filepath = os.path.abspath(filepath)
    directory = os.path.abspath(directory)
    
    # Ensure the file is within the allowed directory
    if not filepath.startswith(directory):
        raise ValueError("Path traversal detected")
    
    return filepath

# Usage
@app.route('/download/<filename>')
def download_file(filename):
    try:
        file_path = safe_join(app.config['UPLOAD_FOLDER'], filename)
        
        # Additional check: file must exist
        if not os.path.exists(file_path):
            abort(404)
        
        return send_file(file_path, as_attachment=True)
    except ValueError:
        abort(403)
```

**4.2 Whitelist Approach**
```python
# Store mapping of safe IDs to files
FILE_REGISTRY = {}

def register_file(filepath):
    """Register a file and return a safe ID"""
    import uuid
    file_id = str(uuid.uuid4())
    FILE_REGISTRY[file_id] = filepath
    return file_id

@app.route('/download/<file_id>')
def download_file(file_id):
    filepath = FILE_REGISTRY.get(file_id)
    if not filepath or not os.path.exists(filepath):
        abort(404)
    return send_file(filepath, as_attachment=True)
```

**4.3 Database-Backed File Access**
```python
class UploadedFile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255))
    filepath = db.Column(db.String(512))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

@app.route('/download/<int:file_id>')
def download_file(file_id):
    file_record = UploadedFile.query.get_or_404(file_id)
    
    # Check authorization
    if file_record.user_id != session.get('user_id'):
        abort(403)
    
    return send_file(file_record.filepath, as_attachment=True)
```

---

## 🔐 5. Secrets Management (T1552.001)

### Vulnerable Code
```python
# VULNERABLE
SECRET_KEY = 'expense_portal_secret_key_2024'
DATABASE_PASSWORD = 'ExpensePortal123!'
```

### Secure Code

**5.1 Environment Variables**
```python
import os
from dotenv import load_dotenv

# Load from .env file
load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or os.urandom(32)
    DATABASE_URL = os.environ.get('DATABASE_URL')
    
    # Ensure critical secrets are set
    @staticmethod
    def validate():
        required = ['SECRET_KEY', 'DATABASE_URL']
        missing = [k for k in required if not os.environ.get(k)]
        if missing:
            raise ValueError(f"Missing required environment variables: {missing}")
```

**5.2 .env File (Not Committed)**
```bash
# .env (add to .gitignore!)
SECRET_KEY=randomly-generated-secret-key-here
DATABASE_URL=postgresql://user:pass@localhost/db
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
```

**5.3 Secrets Manager (Production)**
```python
# AWS Secrets Manager
import boto3
import json

def get_secret(secret_name):
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId=secret_name)
    return json.loads(response['SecretString'])

# Usage
secrets = get_secret('prod/expense-portal')
app.config['DATABASE_URL'] = secrets['database_url']
```

**5.4 Remove Debug Endpoints**
```python
# REMOVE in production
@app.route('/config')
def show_config():
    # This endpoint should not exist in production
    if app.config['DEBUG']:
        abort(404)  # Even in debug, don't expose
```

---

## ⏰ 6. Cron Security (T1053.003)

### Vulnerable Code
```bash
# VULNERABLE: World-writable script
chmod 777 scripts/backup.sh
```

### Secure Code

**6.1 Proper Permissions**
```bash
# Only root can modify
chmod 700 /opt/scripts/backup.sh
chown root:root /opt/scripts/backup.sh

# Verify permissions
ls -la /opt/scripts/backup.sh
# Should show: -rwx------ root root
```

**6.2 Secure Cron Script**
```bash
#!/bin/bash
# Secure backup script

# Set secure path
PATH=/usr/local/sbin:/usr/local/bin:/sbin:/bin:/usr/sbin:/usr/bin

# Set strict error handling
set -euo pipefail

# Define variables (no user input)
BACKUP_DIR="/secure/backups"
DB_FILE="/app/expenses.db"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOG_FILE="/var/log/backup.log"

# Validate paths exist
if [[ ! -f "$DB_FILE" ]]; then
    echo "Error: Database file not found" >> "$LOG_FILE"
    exit 1
fi

# Create backup with proper permissions
cp "$DB_FILE" "$BACKUP_DIR/expenses_$TIMESTAMP.db"
chmod 600 "$BACKUP_DIR/expenses_$TIMESTAMP.db"

# No eval or user input execution
echo "Backup completed: $TIMESTAMP" >> "$LOG_FILE"
```

**6.3 Crontab Security**
```bash
# Don't allow users to modify cron
# Use /etc/cron.d/ with proper permissions

# /etc/cron.d/expense-backup
0 2 * * * root /opt/scripts/backup.sh 2>&1 | logger -t backup

# Set permissions
chmod 644 /etc/cron.d/expense-backup
```

---

## 🔑 7. SSH Key Security (T1021.004)

### Vulnerable Code
```python
# VULNERABLE: Exposing private keys
@app.route('/ssh_keys')
def ssh_keys():
    return send_file('data/id_rsa', as_attachment=True)
```

### Secure Code

**7.1 Never Expose Private Keys**
```python
# REMOVE this endpoint entirely
# Delete or move private keys outside web directory

# If keys needed, use proper secrets management
# Store in: /root/.ssh/ or secrets manager
# Never in web-accessible directories
```

**7.2 SSH Key Management**
```bash
# Proper key permissions
chmod 600 ~/.ssh/id_rsa
chmod 644 ~/.ssh/id_rsa.pub
chmod 700 ~/.ssh

# Use SSH agent instead of storing keys
eval $(ssh-agent)
ssh-add ~/.ssh/id_rsa

# Use key passphrases
ssh-keygen -t ed25519 -C "your_email@example.com"
# Enter a strong passphrase
```

**7.3 Rotate Keys Regularly**
```bash
# Generate new key pair
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_$(date +%Y%m)

# Update authorized_keys on servers
# Remove old keys after transition period
```

---

## 📊 8. Data Protection (T1005)

### Vulnerable Code
```python
# VULNERABLE: Plain text PII
with open('data/employees.json', 'r') as f:
    employees = json.load(f)
```

### Secure Code

**8.1 Encrypt Sensitive Data**
```python
from cryptography.fernet import Fernet
import json

# Generate and store key securely
def get_encryption_key():
    key = os.environ.get('ENCRYPTION_KEY')
    if not key:
        raise ValueError("Encryption key not set")
    return key.encode()

def encrypt_data(data):
    f = Fernet(get_encryption_key())
    json_data = json.dumps(data)
    encrypted = f.encrypt(json_data.encode())
    return encrypted

def decrypt_data(encrypted_data):
    f = Fernet(get_encryption_key())
    decrypted = f.decrypt(encrypted_data)
    return json.loads(decrypted.decode())

# Usage
sensitive_data = {"ssn": "123-45-6789", "salary": 95000}
encrypted = encrypt_data(sensitive_data)
# Store encrypted version
```

**8.2 Database Encryption**
```python
from sqlalchemy_utils import EncryptedType
from sqlalchemy_utils.types.encrypted.encrypted_type import AesEngine

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    # Encrypt sensitive fields
    ssn = db.Column(EncryptedType(db.String, 
                                   os.environ['DB_ENCRYPTION_KEY'],
                                   AesEngine,
                                   'pkcs5'))
    salary = db.Column(EncryptedType(db.Integer,
                                      os.environ['DB_ENCRYPTION_KEY'],
                                      AesEngine,
                                      'pkcs5'))
```

**8.3 Access Controls**
```python
from functools import wraps

def requires_admin(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

@app.route('/employees')
@requires_admin
def employees():
    # Only admins can view
    pass
```

**8.4 Data Masking**
```python
def mask_ssn(ssn):
    """Mask SSN: XXX-XX-6789"""
    return f"XXX-XX-{ssn[-4:]}"

def mask_credit_card(cc):
    """Mask credit card: ************9010"""
    return f"{'*' * 12}{cc[-4:]}"

# Display masked data to regular users
employee_data = {
    "name": employee.name,
    "ssn": mask_ssn(employee.ssn),
    "cc": mask_credit_card(employee.credit_card)
}
```

---

## 📤 9. Exfiltration Prevention (T1041)

### Vulnerable Code
```python
# VULNERABLE: Unrestricted webhook
webhook_url = request.args.get('webhook')
requests.post(webhook_url, json=data, timeout=5)
```

### Secure Code

**9.1 URL Validation**
```python
from urllib.parse import urlparse
import ipaddress

ALLOWED_WEBHOOKS = [
    'https://hooks.example.com',
    'https://api.company.com'
]

def validate_webhook_url(url):
    """Validate webhook URL is safe"""
    parsed = urlparse(url)
    
    # 1. Must use HTTPS
    if parsed.scheme != 'https':
        raise ValueError("Only HTTPS webhooks allowed")
    
    # 2. Check against whitelist
    base_url = f"{parsed.scheme}://{parsed.netloc}"
    if base_url not in ALLOWED_WEBHOOKS:
        raise ValueError("Webhook not in allowlist")
    
    # 3. Prevent SSRF - no internal IPs
    try:
        ip = ipaddress.ip_address(parsed.hostname)
        if ip.is_private or ip.is_loopback:
            raise ValueError("Internal IPs not allowed")
    except ValueError:
        pass  # Hostname, not IP - OK
    
    return True

# Usage
if webhook_url:
    validate_webhook_url(webhook_url)
    requests.post(webhook_url, json=data, timeout=5)
```

**9.2 Rate Limiting**
```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/export_data')
@limiter.limit("5 per hour")
def export_data():
    # Limited to 5 exports per hour
    pass
```

**9.3 Audit Logging**
```python
import logging

# Configure audit log
audit_logger = logging.getLogger('audit')
handler = logging.FileHandler('/var/log/audit.log')
audit_logger.addHandler(handler)

def log_data_export(user_id, destination, size):
    """Log all data exports"""
    audit_logger.warning(
        f"Data export: user={user_id}, dest={destination}, size={size} bytes"
    )

# Usage
@app.route('/export_data')
def export_data():
    webhook_url = request.args.get('webhook')
    data = get_export_data()
    log_data_export(session['user_id'], webhook_url, len(str(data)))
    # ... send data
```

---

## 🔧 General Security Best Practices

### 10.1 Session Security
```python
from flask_session import Session

app.config.update(
    SESSION_COOKIE_SECURE=True,  # Only send over HTTPS
    SESSION_COOKIE_HTTPONLY=True,  # Prevent JavaScript access
    SESSION_COOKIE_SAMESITE='Lax',  # CSRF protection
    PERMANENT_SESSION_LIFETIME=timedelta(hours=1)  # Session timeout
)
```

### 10.2 CSRF Protection
```python
from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect(app)

# In forms:
<form method="POST">
    {{ csrf_token() }}
    <!-- form fields -->
</form>
```

### 10.3 Security Headers
```python
@app.after_request
def set_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    response.headers['Content-Security-Policy'] = "default-src 'self'"
    return response
```

### 10.4 Input Validation Library
```python
from marshmallow import Schema, fields, validate, ValidationError

class ExpenseSchema(Schema):
    description = fields.Str(required=True, validate=validate.Length(max=200))
    amount = fields.Decimal(required=True, validate=validate.Range(min=0, max=10000))

# Usage
schema = ExpenseSchema()
try:
    result = schema.load(request.form)
except ValidationError as err:
    return jsonify(err.messages), 400
```

### 10.5 Logging and Monitoring
```python
import logging

# Configure logging
logging.basicConfig(
    filename='/var/log/app.log',
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Log security events
@app.before_request
def log_request():
    logging.info(f"Request: {request.method} {request.path} from {request.remote_addr}")

# Log failed login attempts
failed_login_count = {}

def check_brute_force(username):
    count = failed_login_count.get(username, 0)
    if count >= 5:
        logging.warning(f"Brute force detected for user: {username}")
        abort(429)  # Too Many Requests
```

---

## ✅ Security Checklist

- [ ] All SQL queries use parameterized statements
- [ ] Passwords are hashed with bcrypt/argon2
- [ ] No shell command execution with user input
- [ ] File uploads are validated (type, size, content)
- [ ] Upload directory has no script execution
- [ ] All file paths are validated against traversal
- [ ] No secrets in code - using environment variables
- [ ] Session cookies are Secure, HttpOnly, SameSite
- [ ] CSRF protection enabled
- [ ] Security headers configured
- [ ] Rate limiting implemented
- [ ] Audit logging for sensitive operations
- [ ] Input validation on all user data
- [ ] Output encoding to prevent XSS
- [ ] HTTPS enforced (in production)
- [ ] Regular security updates applied
- [ ] Principle of least privilege followed
- [ ] Error messages don't leak sensitive info

---

## 📚 Additional Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/)
- [Flask Security Best Practices](https://flask.palletsprojects.com/en/2.3.x/security/)
- [CWE Top 25](https://cwe.mitre.org/top25/)
- [NIST Guidelines](https://www.nist.gov/cybersecurity)

---

**Remember: Security is a continuous process, not a one-time fix!**
