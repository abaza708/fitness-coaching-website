# Fitness & Bodybuilding Coaching Website - Deployment Guide

## Overview

This guide will help you deploy the fitness coaching website with dual payment gateways (TRON USDT-TRC20 and PayPal), user authentication, and package management system.

## System Requirements

### Server Requirements
- **Operating System**: Linux (Ubuntu 20.04+ recommended)
- **Web Server**: Apache 2.4+ or Nginx 1.18+
- **PHP**: 7.4+ (8.0+ recommended)
- **Database**: PostgreSQL 12+
- **Python**: 3.8+ (for Flask backend)
- **Memory**: 2GB RAM minimum (4GB+ recommended)
- **Storage**: 10GB minimum

### PHP Extensions Required
- `pdo`
- `pdo_pgsql`
- `curl`
- `json`
- `openssl`
- `mbstring`
- `xml`

### Python Packages Required
- `flask`
- `flask-cors`
- `flask-sqlalchemy`
- `psycopg2-binary`
- `requests`
- `python-dotenv`
- `base58`
- `werkzeug`

## Installation Methods

### Method 1: Automatic Installation (Recommended)

1. **Upload Files**
   ```bash
   # Upload all project files to your web server
   # Ensure the web root points to the project directory
   ```

2. **Set Permissions**
   ```bash
   chmod 755 -R /path/to/fitness-coaching-website
   chmod 777 -R /path/to/fitness-coaching-website/src/static
   chmod 777 -R /path/to/fitness-coaching-website/src/database
   ```

3. **Run Installation Script**
   - Navigate to `http://yourdomain.com/install.php`
   - Follow the installation wizard
   - The script will automatically:
     - Check system requirements
     - Set up the database
     - Create admin account
     - Configure payment settings

### Method 2: Manual Installation

#### Step 1: Database Setup

1. **Create PostgreSQL Database**
   ```sql
   CREATE DATABASE fitness_coaching;
   CREATE USER fitness_user WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE fitness_coaching TO fitness_user;
   ```

2. **Import Database Schema**
   ```bash
   psql -U fitness_user -d fitness_coaching -f database.sql
   ```

#### Step 2: Python Environment Setup

1. **Create Virtual Environment**
   ```bash
   cd /path/to/fitness-coaching-website
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

#### Step 3: Configuration

1. **Environment Variables**
   Create a `.env` file:
   ```env
   DATABASE_URL=postgresql://fitness_user:your_password@localhost/fitness_coaching
   SECRET_KEY=your_secret_key_here
   FLASK_ENV=production
   TRON_WALLET_ADDRESS=TUvSSMkJUuEFKRMSAYAuTeVxJwziXa3LU5
   PAYPAL_EMAIL=ahmedabaza708@gmail.com
   ```

2. **Flask Configuration**
   Update `src/main.py` if needed for production settings.

#### Step 4: Web Server Configuration

##### Apache Configuration
Create a virtual host file:
```apache
<VirtualHost *:80>
    ServerName yourdomain.com
    DocumentRoot /path/to/fitness-coaching-website
    
    # Redirect all requests to Flask app
    ProxyPass /api/ http://localhost:5000/api/
    ProxyPassReverse /api/ http://localhost:5000/api/
    
    # Serve static files directly
    Alias /static /path/to/fitness-coaching-website/src/static
    <Directory "/path/to/fitness-coaching-website/src/static">
        AllowOverride None
        Require all granted
    </Directory>
    
    ErrorLog ${APACHE_LOG_DIR}/fitness_coaching_error.log
    CustomLog ${APACHE_LOG_DIR}/fitness_coaching_access.log combined
</VirtualHost>
```

##### Nginx Configuration
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    
    root /path/to/fitness-coaching-website/src/static;
    index index.html;
    
    # Serve static files
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # Proxy API requests to Flask
    location /api/ {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

#### Step 5: Start Services

1. **Start Flask Application**
   ```bash
   cd /path/to/fitness-coaching-website
   source venv/bin/activate
   python src/main.py
   ```

2. **Set up Process Manager (Production)**
   Create a systemd service file `/etc/systemd/system/fitness-coaching.service`:
   ```ini
   [Unit]
   Description=Fitness Coaching Website
   After=network.target
   
   [Service]
   Type=simple
   User=www-data
   WorkingDirectory=/path/to/fitness-coaching-website
   Environment=PATH=/path/to/fitness-coaching-website/venv/bin
   ExecStart=/path/to/fitness-coaching-website/venv/bin/python src/main.py
   Restart=always
   
   [Install]
   WantedBy=multi-user.target
   ```
   
   Enable and start the service:
   ```bash
   sudo systemctl enable fitness-coaching
   sudo systemctl start fitness-coaching
   ```

## SSL/HTTPS Setup

### Using Let's Encrypt (Recommended)

1. **Install Certbot**
   ```bash
   sudo apt update
   sudo apt install certbot python3-certbot-apache
   ```

2. **Obtain SSL Certificate**
   ```bash
   sudo certbot --apache -d yourdomain.com
   ```

3. **Auto-renewal**
   ```bash
   sudo crontab -e
   # Add this line:
   0 12 * * * /usr/bin/certbot renew --quiet
   ```

## Payment Gateway Configuration

### TRON USDT-TRC20 Setup

1. **Wallet Configuration**
   - Default wallet: `TUvSSMkJUuEFKRMSAYAuTeVxJwziXa3LU5`
   - Update in admin panel after installation
   - Ensure wallet supports TRC20 USDT

2. **API Configuration**
   - Uses TronGrid API for transaction verification
   - No additional API keys required for basic functionality
   - For production, consider using dedicated TRON node

### PayPal Setup

1. **PayPal Account**
   - Default email: `ahmedabaza708@gmail.com`
   - Update in admin panel after installation

2. **PayPal API (Optional)**
   - For production, integrate PayPal REST API
   - Obtain Client ID and Secret from PayPal Developer
   - Update payment processing code with actual API calls

## Security Considerations

### Essential Security Steps

1. **Change Default Credentials**
   - Admin username: `admin`
   - Default password: `admin123`
   - Change immediately after installation

2. **File Permissions**
   ```bash
   # Set proper permissions
   find /path/to/fitness-coaching-website -type f -exec chmod 644 {} \;
   find /path/to/fitness-coaching-website -type d -exec chmod 755 {} \;
   chmod 600 .env
   ```

3. **Database Security**
   - Use strong database passwords
   - Restrict database access to localhost
   - Regular backups

4. **Web Server Security**
   - Hide server version information
   - Disable directory browsing
   - Set up fail2ban for brute force protection

### Firewall Configuration

```bash
# UFW (Ubuntu)
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable

# Block direct access to Flask port
sudo ufw deny 5000/tcp
```

## Monitoring and Maintenance

### Log Files

- **Flask Application**: Check application logs for errors
- **Web Server**: Monitor access and error logs
- **Database**: Monitor PostgreSQL logs
- **System**: Check system logs for issues

### Backup Strategy

1. **Database Backup**
   ```bash
   # Daily backup script
   #!/bin/bash
   DATE=$(date +%Y%m%d_%H%M%S)
   pg_dump -U fitness_user fitness_coaching > backup_$DATE.sql
   ```

2. **File Backup**
   ```bash
   # Backup uploaded files and configuration
   tar -czf backup_files_$DATE.tar.gz src/static/uploads .env
   ```

### Updates and Maintenance

1. **Regular Updates**
   - Keep system packages updated
   - Update Python dependencies
   - Monitor security advisories

2. **Performance Monitoring**
   - Monitor server resources
   - Database performance
   - Application response times

## Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Check PostgreSQL service status
   - Verify connection credentials
   - Check firewall settings

2. **Permission Errors**
   - Verify file permissions
   - Check web server user permissions
   - Ensure database user has proper privileges

3. **Payment Issues**
   - Verify TRON wallet address
   - Check PayPal email configuration
   - Monitor API rate limits

4. **Flask Application Errors**
   - Check application logs
   - Verify Python dependencies
   - Check environment variables

### Support

For technical support and issues:
- Check application logs first
- Verify configuration settings
- Test individual components
- Contact system administrator if needed

## Production Checklist

Before going live:

- [ ] SSL certificate installed and working
- [ ] Default admin password changed
- [ ] Payment gateway settings configured
- [ ] Database backups configured
- [ ] Monitoring set up
- [ ] Security measures implemented
- [ ] Performance testing completed
- [ ] Error handling tested
- [ ] Documentation updated

## Performance Optimization

### Database Optimization

1. **Indexing**
   - Ensure proper indexes are created (included in schema)
   - Monitor query performance
   - Add custom indexes if needed

2. **Connection Pooling**
   - Configure PostgreSQL connection pooling
   - Use pgBouncer for high-traffic sites

### Application Optimization

1. **Caching**
   - Implement Redis for session storage
   - Cache frequently accessed data
   - Use CDN for static assets

2. **Load Balancing**
   - Use multiple Flask instances
   - Configure load balancer (nginx/HAProxy)
   - Implement health checks

This deployment guide provides comprehensive instructions for setting up the fitness coaching website in a production environment. Follow the security recommendations and monitoring practices for a stable and secure deployment.

