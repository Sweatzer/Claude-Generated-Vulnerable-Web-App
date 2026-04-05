# 🚨 Intentionally Vulnerable Expense Portal

## ⚠️ CRITICAL SAFETY WARNING ⚠️

**THIS APPLICATION CONTAINS DELIBERATE SECURITY VULNERABILITIES**

- ❌ **NEVER deploy this application to a production environment**
- ❌ **NEVER expose this application to the internet**
- ❌ **NEVER use with real data or credentials**
- ✅ **ONLY use in isolated, local environments for educational purposes**
- ✅ **ONLY use for security training and learning**

This is an educational tool designed to teach security concepts. Using this application irresponsibly could result in serious security breaches.

---

## 📋 Overview

This is a deliberately vulnerable web application simulating an employee expense reimbursement portal. It demonstrates a realistic attack chain mapping to MITRE ATT&CK framework techniques, designed for security education and penetration testing practice.

**Purpose:** Educational security training  
**Target Audience:** Intermediate security learners and developers  
**Technology Stack:** Python Flask, SQLite, HTML/CSS, Docker

---

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose installed
- Basic understanding of web applications and security concepts

### One-Command Setup

```bash
docker-compose up --build
```

The application will be available at: `http://localhost:5000`

### Demo Credentials

| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | Admin |
| jsmith | password | Employee |
| mjones | Welcome1 | Employee |
| bwilliams | qwerty | Manager |

---

## 🎯 Application Features

### Legitimate Business Functionality
1. **User Authentication** - Login system for employees
2. **Expense Submission** - Submit reimbursement requests
3. **Receipt Upload** - Attach receipt files
4. **Expense Tracking** - View submitted expenses
5. **Report Generation** - Generate expense reports
6. **Employee Directory** - Browse employee information
7. **File Downloads** - Download receipts and documents
8. **Data Export** - Export expense data

### Hidden "Debug" Features
- `/config` - View configuration (exposes credentials)
- `/ssh_keys` - Download SSH keys
- `/export_data` - Export with webhook support

---

## 🔓 Intentional Vulnerabilities

This application contains **8 deliberate vulnerabilities** mapped to MITRE ATT&CK:

### 1. T1190 - Exploit Public-Facing Application
**Location:** `app.py` - `/submit_expense` endpoint  
**Vulnerability:** File upload with insufficient validation  
**Details:** Accepts any file type, no content validation

### 2. T1059.004 - Unix Shell Execution
**Location:** `app.py` - `/generate_report` endpoint  
**Vulnerability:** Command injection via `extra` parameter  
**Details:** Uses `subprocess` with `shell=True` and unsanitized input

### 3. T1053.003 - Cron/Scheduled Tasks
**Location:** `scripts/backup.sh`  
**Vulnerability:** World-writable backup script running as cron  
**Details:** chmod 777 permissions, runs as root, uses `eval`

### 4. T1552.001 - Credentials in Files
**Location:** `config.py` and `/config` endpoint  
**Vulnerability:** Hardcoded credentials and secrets  
**Details:** Database credentials, API keys, AWS keys exposed

### 5. T1083 - File/Directory Discovery
**Location:** `app.py` - `/download/<path:filename>` endpoint  
**Vulnerability:** Directory traversal  
**Details:** No path validation, allows `../` sequences

### 6. T1021.004 - SSH Access
**Location:** `data/id_rsa` and `/ssh_keys` endpoint  
**Vulnerability:** SSH private key exposed  
**Details:** Private key accessible via web interface

### 7. T1005 - Local Data Access
**Location:** `data/employees.json`  
**Vulnerability:** Employee PII in world-readable files  
**Details:** SSN, salary, credit cards in JSON file

### 8. T1041 - Exfiltration
**Location:** `app.py` - `/export_data` endpoint  
**Vulnerability:** Unrestricted data export to external URLs  
**Details:** Accepts any webhook URL without validation

---

## 📁 Project Structure

```
vulnerable-expense-app/
├── app.py                      # Main Flask application (with vulnerabilities)
├── config.py                   # Configuration (hardcoded credentials)
├── init_db.py                  # Database initialization
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Container configuration
├── docker-compose.yml          # Docker Compose setup
├── README.md                   # This file
├── ATTACK_GUIDE.md            # Step-by-step exploitation guide
├── REMEDIATION_GUIDE.md       # Security fixes and best practices
├── exploit.py                  # Automated exploit script
├── templates/                  # HTML templates
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── submit_expense.html
│   ├── my_expenses.html
│   └── employees.html
├── static/                     # CSS and static files
│   └── style.css
├── data/                       # Vulnerable data files
│   ├── employees.json         # PII data
│   └── id_rsa                 # SSH private key
└── scripts/                    # Vulnerable scripts
    └── backup.sh              # World-writable cron script
```

---

## 🧪 Testing the Vulnerabilities

### Manual Testing
See `ATTACK_GUIDE.md` for detailed exploitation steps.

### Automated Testing
Run the automated exploit script:

```bash
python3 exploit.py --target http://localhost:5000
```

---

## 🎓 Learning Objectives

After completing this lab, you should understand:

1. **Input Validation** - Why sanitizing user input is critical
2. **Authentication Security** - Proper password hashing and SQL injection prevention
3. **File Upload Security** - Validating file types and content
4. **Command Injection** - Dangers of shell command execution with user input
5. **Access Control** - Proper file permissions and privilege separation
6. **Secrets Management** - Never hardcode credentials
7. **Path Traversal** - Validating file paths
8. **Data Exfiltration** - Controlling data export mechanisms

---

## 🛡️ Remediation

See `REMEDIATION_GUIDE.md` for:
- Secure code examples for each vulnerability
- Best practice explanations
- Industry-standard security controls
- Links to security resources

---

## 🔧 Stopping the Application

```bash
docker-compose down
```

To remove all data:

```bash
docker-compose down -v
rm -rf uploads/* backups/*
```

---

## 📚 Additional Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [MITRE ATT&CK Framework](https://attack.mitre.org/)
- [PortSwigger Web Security Academy](https://portswigger.net/web-security)
- [OWASP Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)

---

## ⚖️ Legal Disclaimer

This software is provided for **educational purposes only**. The authors and contributors:

- Are NOT responsible for any misuse or damage caused by this application
- Do NOT endorse using these techniques against systems you don't own
- Strongly recommend only using this in controlled, isolated environments
- Advise obtaining proper authorization before any security testing

**Unauthorized access to computer systems is illegal. Always obtain written permission before testing.**

---

## 📄 License

This educational tool is provided as-is for learning purposes. Use responsibly and ethically.

---

## 🙏 Acknowledgments

This project was created for security education, inspired by:
- DVWA (Damn Vulnerable Web Application)
- WebGoat (OWASP)
- Juice Shop (OWASP)
- HackTheBox and similar CTF platforms

**Remember: With great power comes great responsibility. Use your security knowledge ethically!**
