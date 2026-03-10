# CloudVault - Complete Setup & Run Instructions

## 🚀 Quick Start Guide

### Option 1: Automated Setup (Recommended)

```bash
# Navigate to project directory
cd /home/rev/CloudVault

# Make setup script executable
chmod +x setup.sh

# Run setup (will prompt for MySQL password)
./setup.sh

# Start the application
python3 app.py
```

### Option 2: Manual Setup

#### Step 1: Start MySQL Server

**If using XAMPP:**
```bash
sudo /opt/lampp/lampp start
# Or just MySQL
sudo /opt/lampp/lampp startmysql
```

**If using system MySQL:**
```bash
sudo systemctl start mysql
# Enable on boot (optional)
sudo systemctl enable mysql
```

**Verify MySQL is running:**
```bash
sudo systemctl status mysql
# or
ps aux | grep mysql
```

#### Step 2: Install Python Dependencies

```bash
cd /home/rev/CloudVault

# Using pip
pip install -r requirements.txt

# Or using pip3
pip3 install -r requirements.txt

# Or with virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Dependencies:**
- Flask
- mysql-connector-python

#### Step 3: Setup Database

```bash
# Login to MySQL
mysql -u root -p

# Or without password
mysql -u root

# Run the setup script
mysql -u root -p < setup_database.sql

# Or manually create database
mysql -u root -p
```

**Manual Database Setup:**
```sql
CREATE DATABASE IF NOT EXISTS cloudvault_db;
USE cloudvault_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS files (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    filename VARCHAR(255) NOT NULL,
    file_size BIGINT NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

exit;
```

#### Step 4: Create Uploads Directory

```bash
mkdir -p uploads
chmod 755 uploads
```

#### Step 5: Run the Application

```bash
# If using virtual environment
source venv/bin/activate

# Run the app
python3 app.py
```

## 🌐 Accessing the Application

Once the server is running, you'll see:
```
✅ MySQL Database connected successfully!
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://0.0.0.0:5001
```

**Open in browser:**
- Local: `http://localhost:5001`
- Network: `http://YOUR_IP:5001`

## 🔧 Troubleshooting

### Issue 1: MySQL Connection Error

**Error:** `Can't connect to MySQL server on 'localhost:3306'`

**Solutions:**
```bash
# Check if MySQL is running
sudo systemctl status mysql

# Start MySQL
sudo systemctl start mysql

# Check MySQL port
sudo netstat -tlnp | grep 3306

# If using XAMPP
sudo /opt/lampp/lampp startmysql
```

### Issue 2: ModuleNotFoundError: No module named 'flask'

**Solution:**
```bash
# Install Flask
pip install flask mysql-connector-python

# Or use requirements.txt
pip install -r requirements.txt
```

### Issue 3: Database 'cloudvault_db' doesn't exist

**Solution:**
```bash
# Run database setup
mysql -u root -p < setup_database.sql

# Or create manually (see Step 3 above)
```

### Issue 4: Permission denied for uploads directory

**Solution:**
```bash
# Create and set permissions
mkdir -p uploads
chmod 755 uploads
```

### Issue 5: Port 5001 already in use

**Solution:**
```bash
# Find process using port 5001
sudo lsof -i :5001

# Kill the process
sudo kill -9 <PID>

# Or change port in app.py (line 267)
app.run(host="0.0.0.0", port=5002, debug=True)
```

## 📝 Configuration

### Database Configuration (app.py)

```python
db = mysql.connector.connect(
    host="localhost",      # Change if MySQL is on different host
    user="root",           # Change to your MySQL user
    password="",           # Add your MySQL password
    database="cloudvault_db",
    autocommit=False
)
```

### Application Configuration

```python
app.secret_key = "cloudvault_secret_key"  # Change in production!
BASE_UPLOAD = "uploads"                    # Upload directory
app.run(host="0.0.0.0", port=5001, debug=True)
```

## 🎯 First Time Usage

1. **Start the application** (see above)
2. **Open browser**: `http://localhost:5001`
3. **Click "Get Started"** or "Sign In"
4. **Create an account**:
   - Click "Create Account"
   - Enter username and password
   - Click "Create Account"
5. **Login** with your credentials
6. **Upload files**:
   - Click "Upload" in navigation
   - Drag & drop or browse for file
   - Click "Backup to Cloud"
7. **View history**:
   - Click "History" in navigation
   - Download, view, or delete files

## 🔒 Security Notes

### For Development:
- ✅ Current setup is fine for testing
- ✅ No password on MySQL root (local only)
- ✅ Simple session management

### For Production:
- ⚠️ **MUST** change `app.secret_key`
- ⚠️ **MUST** hash passwords (use bcrypt)
- ⚠️ **MUST** use HTTPS
- ⚠️ **MUST** set MySQL password
- ⚠️ **MUST** disable debug mode
- ⚠️ **MUST** add CSRF protection
- ⚠️ **MUST** validate file types
- ⚠️ **MUST** limit file sizes
- ⚠️ **MUST** use environment variables

## 📦 Project Files Overview

```
CloudVault/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── setup.sh              # Automated setup script
├── setup_database.sql    # Database schema
├── README.md             # Project documentation
├── RUN_INSTRUCTIONS.md   # This file
├── templates/            # HTML templates
│   ├── index.html       # Landing page
│   ├── login.html       # Login page
│   ├── register.html    # Registration page
│   ├── dashboard.html   # Dashboard
│   ├── upload.html      # Upload page
│   ├── history.html     # File history
│   └── success.html     # Success page
├── static/              # Static assets
│   ├── css/
│   │   └── styles.css   # Main stylesheet (enhanced)
│   └── js/
│       └── main.js      # JavaScript functionality
└── uploads/             # User uploaded files (created automatically)
```

## 🎨 Features

### Implemented:
- ✅ User registration and login
- ✅ Session management
- ✅ File upload with drag & drop
- ✅ File download
- ✅ File deletion
- ✅ File history/listing
- ✅ User-specific storage
- ✅ File size display
- ✅ Success animations
- ✅ Responsive design
- ✅ Premium UI with glassmorphism
- ✅ Animated gradients
- ✅ MySQL database integration

### Coming Soon:
- 🔜 Password hashing
- 🔜 File type validation
- 🔜 File size limits
- 🔜 Search functionality
- 🔜 Folder organization
- 🔜 File sharing
- 🔜 Dark mode

## 🛠️ Development Commands

```bash
# Run in development mode
python3 app.py

# Run with virtual environment
source venv/bin/activate
python3 app.py

# Check MySQL connection
mysql -u root -p cloudvault_db

# View database tables
mysql -u root -p cloudvault_db -e "SHOW TABLES;"

# View users
mysql -u root -p cloudvault_db -e "SELECT * FROM users;"

# View files
mysql -u root -p cloudvault_db -e "SELECT * FROM files;"

# Clear database (CAREFUL!)
mysql -u root -p cloudvault_db -e "DELETE FROM files; DELETE FROM users;"
```

## 📊 Testing

### Test User Flow:
1. Register new user
2. Login
3. Upload a file
4. View in history
5. Download file
6. Delete file
7. Logout

### Test Different Files:
- Text files (.txt)
- Images (.jpg, .png)
- Documents (.pdf, .docx)
- Archives (.zip)

## 🌟 Tips

1. **Use Chrome/Firefox** for best experience
2. **Clear browser cache** if CSS doesn't update
3. **Check browser console** for JavaScript errors
4. **Check terminal** for Flask errors
5. **Use incognito mode** to test fresh sessions

## 📞 Support

If you encounter issues:
1. Check this guide
2. Review error messages in terminal
3. Check browser console (F12)
4. Verify MySQL is running
5. Verify all dependencies are installed

## 🎉 Success!

If everything is working, you should see:
- Beautiful animated gradient background
- Smooth glassmorphism effects
- Working file upload/download
- Persistent user sessions
- Clean, modern UI

Enjoy CloudVault! ☁️✨

---

**Last Updated:** 2026-02-02
**Version:** 1.0.0
