# Intentionally Vulnerable Expense Portal

A deliberately vulnerable Flask web application simulating an employee expense reimbursement portal. Built for security education and penetration testing practice.

## ⚠️ WARNING

**This application contains deliberate security vulnerabilities. NEVER deploy to production or expose to the internet.**

## What's Inside

The app demonstrates a realistic attack chain mapped to **8 MITRE ATT&CK techniques**: SQL injection, command injection, directory traversal, credential exposure, insecure file uploads, SSH key leakage, PII exposure, and unrestricted data exfiltration.

Includes three companion guides:
- **ATTACK_GUIDE.md** — Full kill chain walkthrough from recon to exfiltration
- **REMEDIATION_GUIDE.md** — Secure code examples and fixes for every vulnerability
- **exploit.py** — Automated exploit script covering the complete attack chain

## Quick Start

```bash
cd vulnerable-expense-app
docker-compose up --build
```

Open `http://localhost:5000` and log in with `admin / admin123`.

See [`vulnerable-expense-app/README.md`](vulnerable-expense-app/README.md) for full documentation.

## Tech Stack

Python Flask · SQLite · Docker · HTML/CSS

## Acknowledgments

Inspired by DVWA, OWASP WebGoat, and OWASP Juice Shop.
