FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Create necessary directories
RUN mkdir -p uploads data backups /var/log

# VULNERABLE: Set world-writable permissions on backup script (T1053.003)
RUN chmod 777 scripts/backup.sh

# VULNERABLE: Set permissive permissions on sensitive files
RUN chmod 644 data/id_rsa
RUN chmod 666 data/employees.json

# Initialize database
RUN python init_db.py

# VULNERABLE: Expose configuration file
RUN chmod 644 config.py

# Set up cron for backup script (T1053.003)
RUN apt-get update && apt-get install -y cron && \
    echo "0 * * * * root /app/scripts/backup.sh" >> /etc/crontab && \
    chmod 644 /etc/crontab

# Expose port
EXPOSE 5000

# VULNERABLE: Run as root (bad practice)
# Run application
CMD ["python", "app.py"]
