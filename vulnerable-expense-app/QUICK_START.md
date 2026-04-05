# 🚀 QUICK START GUIDE

## ⚠️ SAFETY FIRST ⚠️
This is an INTENTIONALLY VULNERABLE application for educational purposes ONLY.
**NEVER deploy to production or expose to the internet!**

## Prerequisites
- Docker and Docker Compose installed on your system
- Basic understanding of web security concepts

## Getting Started in 3 Steps

### Step 1: Navigate to the Application Directory
```bash
cd vulnerable-expense-app
```

### Step 2: Start the Application
```bash
docker-compose up --build
```

Wait for the message: "Running on http://0.0.0.0:5000"

### Step 3: Access the Application
Open your browser and go to: **http://localhost:5000**

## Demo Credentials

| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | Administrator |
| jsmith | password | Employee |
| mjones | Welcome1 | Employee |
| bwilliams | qwerty | Manager |

## Testing the Vulnerabilities

### Manual Testing
Follow the detailed instructions in `ATTACK_GUIDE.md`

### Automated Testing
Run the exploit script:
```bash
python3 exploit.py --target http://localhost:5000
```

This will automatically:
- Test all vulnerabilities
- Exfiltrate data
- Generate a detailed report

## What You'll Learn

1. **SQL Injection** - How to bypass authentication
2. **Command Injection** - Executing system commands through web interface
3. **Directory Traversal** - Accessing files outside allowed directories
4. **Credential Exposure** - Finding hardcoded secrets
5. **File Upload Vulnerabilities** - Uploading malicious files
6. **Insecure Permissions** - Exploiting world-writable scripts
7. **Data Exfiltration** - Stealing sensitive information
8. **SSH Key Theft** - Gaining persistent access

## Application Features

### Legitimate Features
- Employee login system
- Submit expense reports
- Upload receipts
- View expense history
- Generate reports
- Employee directory

### "Debug" Features (Intentionally Exposed)
- `/config` - View configuration and secrets
- `/ssh_keys` - Download SSH private keys
- `/export_data` - Export data with webhook support

## File Structure

```
vulnerable-expense-app/
├── README.md               ← Project overview and safety warnings
├── QUICK_START.md         ← This file
├── ATTACK_GUIDE.md        ← Step-by-step exploitation guide
├── REMEDIATION_GUIDE.md   ← How to fix each vulnerability
├── exploit.py             ← Automated exploit script
├── app.py                 ← Main application (with vulnerabilities)
├── config.py              ← Configuration (hardcoded secrets)
├── init_db.py             ← Database setup
├── requirements.txt       ← Python dependencies
├── Dockerfile             ← Container configuration
├── docker-compose.yml     ← Docker setup
├── templates/             ← HTML templates
├── static/                ← CSS files
├── data/                  ← Sensitive data files
│   ├── employees.json     ← Employee PII
│   └── id_rsa            ← SSH private key
└── scripts/
    └── backup.sh          ← Vulnerable cron script
```

## Common Commands

### Stop the Application
```bash
docker-compose down
```

### Stop and Remove All Data
```bash
docker-compose down -v
rm -rf uploads/* backups/*
```

### View Logs
```bash
docker-compose logs -f
```

### Rebuild After Changes
```bash
docker-compose up --build
```

## Troubleshooting

**Problem:** Port 5000 already in use
```bash
# Check what's using port 5000
lsof -i :5000

# Kill the process or change the port in docker-compose.yml
```

**Problem:** Permission denied on scripts
```bash
chmod +x exploit.py init_db.py scripts/backup.sh
```

**Problem:** Docker container won't start
```bash
# Check Docker is running
docker ps

# View detailed errors
docker-compose logs
```

## Next Steps

1. ✅ Start the application
2. ✅ Log in with demo credentials
3. ✅ Explore the features
4. ✅ Read `ATTACK_GUIDE.md`
5. ✅ Try manual exploitation
6. ✅ Run automated exploit
7. ✅ Study `REMEDIATION_GUIDE.md`
8. ✅ Practice secure coding

## Learning Path

### Beginner
1. Use the demo credentials to log in
2. Explore the application features
3. Try basic SQL injection: `admin' OR '1'='1`
4. Access `/config` endpoint
5. Read through vulnerabilities in code comments

### Intermediate
1. Follow the ATTACK_GUIDE step by step
2. Manually exploit each vulnerability
3. Practice with different payloads
4. Document your findings

### Advanced
1. Run the automated exploit
2. Modify the exploit script
3. Chain vulnerabilities together
4. Study the REMEDIATION_GUIDE
5. Write secure versions of vulnerable code

## Important Reminders

- 🔴 This is INTENTIONALLY vulnerable - never use in production
- 🔴 Only test on systems you own
- 🔴 Use for education only
- 🟢 Learn from mistakes
- 🟢 Practice secure coding
- 🟢 Share knowledge responsibly

## Resources

- Full Documentation: `README.md`
- Attack Techniques: `ATTACK_GUIDE.md`
- Security Fixes: `REMEDIATION_GUIDE.md`
- OWASP Top 10: https://owasp.org/www-project-top-ten/
- MITRE ATT&CK: https://attack.mitre.org/

## Support

This is an educational project. For questions:
1. Review the documentation files
2. Check code comments
3. Study OWASP resources
4. Practice in safe environments

---

**Remember: With great power comes great responsibility!**
Use your security knowledge ethically and legally.
