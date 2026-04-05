#!/bin/bash
# T1053.003 - Cron/Scheduled Tasks
# Backup script with insecure permissions
# 
# Developer notes:
# - "Made world-writable so all team members can update it"
# - "Runs every hour via cron to backup database"
# - "TODO: Add proper access controls before production"

BACKUP_DIR="/backups"
DB_FILE="/app/expenses.db"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Create backup directory if it doesn't exist
mkdir -p $BACKUP_DIR

# VULNERABLE: Script runs as root via cron
# VULNERABLE: No input validation on paths
# VULNERABLE: World-writable permissions (chmod 777)

echo "[$(date)] Starting backup..." >> /var/log/backup.log

# Backup database
cp $DB_FILE "$BACKUP_DIR/expenses_$TIMESTAMP.db"

# Backup employee data
cp /app/data/employees.json "$BACKUP_DIR/employees_$TIMESTAMP.json"

# VULNERABLE: Exposing SSH keys in backup
cp /app/data/id_rsa "$BACKUP_DIR/ssh_key_backup.pem"

# Cleanup old backups (older than 7 days)
find $BACKUP_DIR -name "*.db" -mtime +7 -delete

# VULNERABLE: Command allows arbitrary code execution if modified
# Since this script is world-writable, an attacker can add malicious commands
eval "echo 'Backup completed successfully'" >> /var/log/backup.log

echo "[$(date)] Backup completed" >> /var/log/backup.log
