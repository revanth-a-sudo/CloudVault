# CloudVault ☁️

**Smart Cloud File Backup & Recovery System**

A secure, Flask-based web application for cloud file backup with encryption, deduplication, and file format conversion.

![Python](https://img.shields.io/badge/Python-3.7+-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0.0-black?logo=flask)
![MySQL](https://img.shields.io/badge/MySQL-8.0+-orange?logo=mysql)
![License](https://img.shields.io/badge/License-Educational-green)

---

## ✨ Features

- 🔐 **AES Encryption** — Every file is encrypted at rest using a master key
- ♻️ **Deduplication** — Identical files share a single physical copy (reference counting)
- 🔄 **File Conversion** — Download files in alternate formats (e.g. CSV → JSON)
- 👤 **User Authentication** — Session-based registration and login
- 📊 **Dashboard** — Storage stats and recent upload activity
- 🗂️ **File Management** — Upload, view, download, and delete files
- 🎨 **Modern UI** — Glassmorphism, animated gradients, drag-and-drop upload

---

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- XAMPP (or any MySQL server)

### Setup

```bash
# 1. Start MySQL (XAMPP)
sudo /opt/lampp/lampp start

# 2. Run the setup script
chmod +x setup.sh && ./setup.sh

# 3. Start the app
python3 app.py
```

Open `http://localhost:8000` in your browser.

> For detailed instructions, see [RUN_INSTRUCTIONS.md](RUN_INSTRUCTIONS.md)

---

## 📁 Project Structure

```
CloudVault/
├── app.py                  # Flask application & routes
├── requirements.txt        # Python dependencies
├── setup.sh                # Automated setup script
├── setup_database.sql      # MySQL schema
├── deploy_cloudflare.sh    # Cloudflare tunnel deployment
├── utils/
│   ├── encryption.py       # AES file encryption/decryption
│   ├── deduplication.py    # File hashing & reference counting
│   └── converter.py        # File format conversion
├── templates/              # Jinja2 HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── upload.html
│   ├── history.html
│   └── success.html
├── static/
│   ├── css/styles.css
│   └── js/main.js
└── uploads/                # Encrypted file storage (git-ignored)
```

---

## 🛠️ Tech Stack

| Layer      | Technology                        |
|------------|-----------------------------------|
| Backend    | Python, Flask 3.0                 |
| Database   | MySQL 8.0 via mysql-connector     |
| Encryption | `cryptography` (Fernet/AES)       |
| Frontend   | HTML5, CSS3, Vanilla JS           |
| Typography | Inter (Google Fonts)              |

---

## 📊 Database Schema

```sql
users         (id, username, password, created_at)
files         (id, user_id, filename, file_size, file_hash, storage_id, uploaded_at)
file_storage  (id, file_hash, physical_path, file_size, encryption_key, reference_count)
```

---

## 🌐 API Endpoints

| Method   | Endpoint              | Description         |
|----------|-----------------------|---------------------|
| GET      | `/`                   | Landing page        |
| GET/POST | `/login`              | User login          |
| GET/POST | `/register`           | User registration   |
| GET      | `/dashboard`          | Dashboard           |
| GET/POST | `/upload`             | File upload         |
| GET      | `/history`            | File history        |
| GET      | `/download/<id>`      | Download file       |
| GET      | `/view/<id>`          | View file inline    |
| GET      | `/delete/<id>`        | Delete file         |
| GET      | `/logout`             | Logout              |

---

## 🔒 Security Notes

This project is for **educational/development use**.

- ⚠️ Passwords are stored in plaintext — use bcrypt in production
- ⚠️ The master encryption key is hardcoded — use environment variables in production
- ⚠️ Add HTTPS, CSRF protection, and rate limiting before deploying publicly

---

## 📄 License

Educational project. All rights reserved.
