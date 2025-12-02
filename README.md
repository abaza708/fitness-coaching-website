# Fitness & Bodybuilding Coaching Website

A full-stack web application for online fitness coaching with dual payment gateways, instant access control, and comprehensive package management.

## 🚀 Features

### Core Features
- **Dual Payment Gateways**: TRON (USDT-TRC20) and PayPal integration
- **Instant Access Control**: Automatic content unlocking after payment verification
- **User Authentication**: Secure registration, login, and session management
- **Package Management**: Video training, meal plans, and 1-on-1 coaching sessions
- **Role-based Access**: Basic, Pro, and VIP membership tiers
- **Responsive Design**: Mobile-friendly interface with modern UI/UX

### Payment System
- **TRON USDT-TRC20**: Direct blockchain payments with automatic verification
- **PayPal**: Traditional payment processing with instant confirmation
- **Secure Transactions**: Encrypted payment data and transaction logging
- **Real-time Verification**: Automatic access granting upon payment confirmation

### Content Management
- **Training Videos**: HD workout videos with exercise demonstrations
- **Meal Plans**: Custom nutrition plans and recipe collections
- **1-on-1 Coaching**: Video call sessions with certified trainers
- **Combo Packages**: Complete fitness solutions with all features included

## 🛠 Technology Stack

### Backend
- **Framework**: Flask (Python)
- **Database**: PostgreSQL
- **Authentication**: Session-based with secure tokens
- **Payment Processing**: Custom TRON integration + PayPal API
- **API**: RESTful endpoints with CORS support

### Frontend
- **Languages**: HTML5, CSS3, JavaScript (ES6+)
- **Styling**: Modern CSS with CSS Grid and Flexbox
- **Icons**: Font Awesome
- **Fonts**: Inter (Google Fonts)
- **Responsive**: Mobile-first design approach

### Infrastructure
- **Web Server**: Apache/Nginx compatible
- **SSL/TLS**: HTTPS support with Let's Encrypt
- **Process Management**: Systemd service configuration
- **Monitoring**: Application and system logging

## 📦 Installation

### Quick Start (Recommended)

1. **Upload Project Files**
   ```bash
   # Upload all files to your web server
   # Ensure web root points to project directory
   ```

2. **Run Installation Wizard**
   - Navigate to `http://yourdomain.com/install.php`
   - Follow the step-by-step installation process
   - The wizard will automatically:
     - Check system requirements
     - Configure database
     - Create admin account
     - Set up payment gateways

### Manual Installation

1. **Clone Repository**
   ```bash
   git clone <repository-url>
   cd fitness-coaching-website
   ```

2. **Set Up Python Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure Database**
   ```bash
   # Create PostgreSQL database
   createdb fitness_coaching
   
   # Import schema
   psql -d fitness_coaching -f database.sql
   ```

4. **Environment Configuration**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Start Application**
   ```bash
   python src/main.py
   ```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# Database Configuration
DATABASE_URL=postgresql://username:password@localhost/fitness_coaching

# Application Settings
SECRET_KEY=your-secret-key-here
FLASK_ENV=production

# Payment Gateway Settings
TRON_WALLET_ADDRESS=TUvSSMkJUuEFKRMSAYAuTeVxJwziXa3LU5
PAYPAL_EMAIL=ahmedabaza708@gmail.com

# Security Settings
SESSION_TIMEOUT=2592000  # 30 days in seconds
```

### Database Configuration

The application uses PostgreSQL with the following tables:
- `users` - User accounts and authentication
- `packages` - Training packages and content
- `payments` - Transaction records and payment data
- `user_package_access` - Access control and permissions
- `user_sessions` - Session management
- `admin_settings` - Application configuration

### Payment Gateway Setup

#### TRON USDT-TRC20
- **Wallet Address**: `TUvSSMkJUuEFKRMSAYAuTeVxJwziXa3LU5`
- **Network**: TRC20 (TRON)
- **Verification**: Automatic blockchain verification
- **API**: TronGrid API for transaction checking

#### PayPal
- **Email**: `ahmedabaza708@gmail.com`
- **Integration**: PayPal REST API (configurable)
- **Verification**: Webhook confirmation
- **Sandbox**: Supported for testing

## 🔧 API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout
- `GET /api/auth/profile` - Get user profile
- `PUT /api/auth/profile` - Update user profile

### Packages
- `GET /api/packages/` - List all packages
- `GET /api/packages/<id>` - Get package details
- `GET /api/packages/my-packages` - Get user's packages
- `GET /api/packages/content/<id>` - Access package content

### Payments
- `POST /api/payment/initiate` - Initiate payment
- `POST /api/payment/verify-tron/<id>` - Verify TRON payment
- `POST /api/payment/verify-paypal/<id>` - Verify PayPal payment
- `GET /api/payment/status/<id>` - Get payment status
- `GET /api/payment/history` - Get payment history

### Admin (Admin Only)
- `POST /api/packages/admin/create` - Create package
- `PUT /api/packages/admin/<id>` - Update package
- `DELETE /api/packages/admin/<id>` - Delete package
- `GET /api/packages/admin/all` - Get all packages

## 🔐 Security Features

### Authentication & Authorization
- Secure password hashing (bcrypt)
- Session-based authentication with tokens
- Role-based access control (Basic, Pro, VIP)
- CSRF protection
- Input validation and sanitization

### Payment Security
- Encrypted payment data storage
- Secure transaction verification
- Blockchain-based payment validation
- PCI DSS compliance considerations

### Data Protection
- HTTPS/SSL encryption
- Database connection encryption
- Secure session management
- Regular security updates

## 📱 User Interface

### Public Pages
- **Landing Page**: Hero section with package overview
- **Package Listing**: Detailed package information and pricing
- **About Section**: Features and benefits
- **Contact Form**: Customer support contact

### User Dashboard
- **My Packages**: Access to purchased content
- **Profile Management**: Account settings and information
- **Payment History**: Transaction records and receipts
- **Content Access**: Direct links to training materials

### Admin Panel
- **Package Management**: Create, edit, and manage packages
- **User Management**: View and manage user accounts
- **Payment Monitoring**: Track transactions and payments
- **System Settings**: Configure application settings

## 🚀 Deployment

### Production Deployment

1. **Server Requirements**
   - Ubuntu 20.04+ or similar Linux distribution
   - Python 3.8+, PostgreSQL 12+, Apache/Nginx
   - 2GB+ RAM, 10GB+ storage
   - SSL certificate (Let's Encrypt recommended)

2. **Deployment Steps**
   - Follow the detailed [DEPLOYMENT.md](DEPLOYMENT.md) guide
   - Configure web server (Apache/Nginx)
   - Set up SSL/HTTPS
   - Configure process management (systemd)
   - Set up monitoring and backups

3. **Security Checklist**
   - Change default admin credentials
   - Configure firewall rules
   - Set proper file permissions
   - Enable security headers
   - Set up regular backups

## 📊 Package Types

### Basic Training Videos ($29.99)
- HD workout videos
- Exercise demonstrations
- 30-day access
- Mobile-friendly streaming

### Pro Training Package ($79.99)
- Advanced training videos
- Custom meal plans
- Workout schedules
- 60-day access
- Priority support

### VIP Complete Package ($199.99)
- All training content
- Personalized meal plans
- 1-on-1 coaching sessions
- 90-day access
- Premium support

### Custom Meal Plan ($49.99)
- Personalized nutrition planning
- Recipe collections
- Dietary preference customization
- 30-day access

### 1-on-1 Coaching Session ($99.99)
- Personal trainer sessions
- Video call consultations
- Custom workout plans
- 7-day access per session

## 🔧 Development

### Local Development Setup

1. **Prerequisites**
   ```bash
   # Install Python 3.8+
   # Install PostgreSQL
   # Install Git
   ```

2. **Development Environment**
   ```bash
   git clone <repository>
   cd fitness-coaching-website
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Database Setup**
   ```bash
   createdb fitness_coaching_dev
   psql -d fitness_coaching_dev -f database.sql
   ```

4. **Run Development Server**
   ```bash
   export FLASK_ENV=development
   python src/main.py
   ```

### Testing

- **Manual Testing**: Use the web interface to test all features
- **Payment Testing**: Use TRON testnet and PayPal sandbox
- **API Testing**: Use tools like Postman or curl
- **Browser Testing**: Test on multiple browsers and devices

## 📝 License

This project is proprietary software. All rights reserved.

## 🤝 Support

For technical support and questions:
- Check the [DEPLOYMENT.md](DEPLOYMENT.md) guide
- Review application logs for errors
- Verify configuration settings
- Contact the development team

## 📈 Future Enhancements

### Planned Features
- Mobile app development (iOS/Android)
- Advanced analytics and reporting
- Multi-language support
- Social media integration
- Advanced workout tracking
- Nutrition tracking tools
- Community features and forums

### Payment Enhancements
- Additional cryptocurrency support
- Subscription-based payments
- Discount codes and promotions
- Affiliate program integration

### Content Management
- Video streaming optimization
- Content delivery network (CDN)
- Advanced content categorization
- User-generated content features

---

**Version**: 1.0.0  
**Last Updated**: 2024  
**Developed by**: Fitness Coaching Development Team

