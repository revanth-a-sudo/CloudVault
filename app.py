import mysql.connector
import os

# CRITICAL: Set master key BEFORE importing encryption module
if not os.environ.get('CLOUDVAULT_MASTER_KEY'):
    os.environ['CLOUDVAULT_MASTER_KEY'] = '021mw6CcZeQb7SQC83XA8ge46hbYOHHYo_P8_2aoDCg='
    print(f"⚠️  Using fixed Master Key for development.")

from flask import Flask, render_template, request, redirect, session, send_from_directory, send_file
from io import BytesIO
import mimetypes

# Import CloudVault utilities
from utils.encryption import encrypt_file, decrypt_file
from utils.deduplication import (
    calculate_file_hash, 
    get_storage_path, 
    ensure_storage_directory,
    check_duplicate,
    increment_reference_count,
    decrement_reference_count
)
from utils.converter import convert_file, FileConverter

app = Flask(__name__, 
            template_folder='templates',
            static_folder='static')
app.secret_key = "cloudvault_secret_key"

BASE_UPLOAD = "uploads"
os.makedirs(BASE_UPLOAD, exist_ok=True)

# MySQL Database Connection with error handling
try:
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="cloudvault_db",
        unix_socket="/opt/lampp/var/mysql/mysql.sock",
        autocommit=True
    )
    cursor = db.cursor(dictionary=True)
    print("✅ MySQL Database connected successfully!")
except mysql.connector.Error as err:
    print(f"❌ MySQL Connection Error: {err}")
    print("⚠️  Make sure XAMPP MySQL is running and database 'cloudvault_db' exists!")
    exit(1)

# Template filter for file size formatting
@app.template_filter('format_file_size')
def format_file_size(bytes):
    """Format bytes to human readable file size"""
    if bytes == 0:
        return '0 Bytes'
    k = 1024
    sizes = ['Bytes', 'KB', 'MB', 'GB']
    i = 0
    while bytes >= k and i < len(sizes) - 1:
        bytes /= k
        i += 1
    return f"{bytes:.2f} {sizes[i]}"


@app.route("/")
def landing():
    """Landing page"""
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        try:
            cursor.execute(
                "SELECT * FROM users WHERE username=%s AND password=%s",
                (username, password)
            )
            user = cursor.fetchone()

            if user:
                session["user"] = user["username"]
                session["user_id"] = user["id"]
                os.makedirs(os.path.join(BASE_UPLOAD, user["username"]), exist_ok=True)
                return redirect("/dashboard")

            return render_template("login.html", error="Invalid credentials")
        except mysql.connector.Error as err:
            print(f"Database error: {err}")
            return render_template("login.html", error="Database error occurred")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        try:
            cursor.execute(
                "SELECT * FROM users WHERE username=%s",
                (username,)
            )
            user = cursor.fetchone()

            if not user:
                cursor.execute(
                    "INSERT INTO users (username, password) VALUES (%s, %s)",
                    (username, password)
                )
                return redirect("/login")

            return render_template("register.html", error="User already exists")
        except mysql.connector.Error as err:
            print(f"Database error: {err}")
            return render_template("register.html", error="Database error occurred")

    return render_template("register.html")


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")

    username = session["user"]
    user_id = session["user_id"]

    try:
        # Get all files for stats
        cursor.execute(
            "SELECT id, filename, file_size, uploaded_at FROM files WHERE user_id=%s ORDER BY uploaded_at DESC",
            (user_id,)
        )
        all_files_data = cursor.fetchall()

        total_files = len(all_files_data)
        total_size = sum(file['file_size'] for file in all_files_data)
        
        # Get recent 5 files
        recent_files_data = all_files_data[:5]
        
        recent_files = []
        for file_data in recent_files_data:
            recent_files.append({
                "id": file_data["id"],
                "filename": file_data["filename"],
                "file_size": file_data["file_size"],
                "uploaded_at": file_data["uploaded_at"]
            })

        return render_template(
            "dashboard.html",
            user=username,
            total_files=total_files,
            total_size=total_size,
            recent_files=recent_files
        )

    except mysql.connector.Error as err:
        print(f"Database error: {err}")
        return render_template(
            "dashboard.html",
            user=username,
            total_files=0,
            total_size=0,
            recent_files=[]
        )


@app.route("/upload", methods=["GET", "POST"])
def upload():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        user_id = session["user_id"]
        username = session["user"]
        file = request.files.get("file")
        
        if not file or file.filename == "":
            return render_template("upload.html", error="No file selected")

        try:
            # Read file content
            file_content = file.read()
            filename = file.filename
            file_size = len(file_content)
            
            print(f"📤 Uploading: {filename} ({file_size} bytes) for user {username}")
            
            # Step 1: Calculate file hash for deduplication
            file_hash = calculate_file_hash(file_content)
            print(f"🔢 File hash: {file_hash[:16]}...")
            
            # Step 2: Check if file already exists in storage (deduplication)
            existing_storage = check_duplicate(cursor, file_hash)
            
            if existing_storage:
                # File already exists - just reference it
                storage_id = existing_storage['id']
                print(f"♻️  Duplicate detected! Reusing storage ID: {storage_id}")
                
                # Increment reference count
                increment_reference_count(cursor, storage_id)
            else:
                # New file - encrypt and store
                print(f"🔐 Encrypting file...")
                encrypted_content, encrypted_key = encrypt_file(file_content)
                
                # Get storage path
                physical_path = ensure_storage_directory(file_hash)
                print(f"💾 Saving to: {physical_path}")
                
                # Save encrypted file
                with open(physical_path, 'wb') as f:
                    f.write(encrypted_content)
                
                # Create storage entry
                cursor.execute(
                    """INSERT INTO file_storage 
                       (file_hash, physical_path, file_size, encryption_key) 
                       VALUES (%s, %s, %s, %s)""",
                    (file_hash, physical_path, file_size, encrypted_key)
                )
                storage_id = cursor.lastrowid
                print(f"✅ Created storage entry: {storage_id}")
            
            # Step 3: Create file reference for user (no versioning)
            cursor.execute(
                """INSERT INTO files 
                   (user_id, filename, file_size, file_hash, storage_id) 
                   VALUES (%s, %s, %s, %s, %s)""",
                (user_id, filename, file_size, file_hash, storage_id)
            )
            
            print(f"✅ Upload complete! File ID: {cursor.lastrowid}")
            
            # Determine if it was a duplicate upload (existing_storage wasn't None)
            is_duplicate = True if existing_storage else False
            
            return redirect(f"/success?is_duplicate={is_duplicate}")

        except Exception as e:
            print(f"❌ Upload error: {e}")
            import traceback
            traceback.print_exc()
            return render_template("upload.html", error=f"Upload failed: {str(e)}")

    return render_template("upload.html")


@app.route("/success")
def success():
    if "user" not in session:
        return redirect("/login")
    
    # Get is_duplicate from query parameters, default to False
    is_duplicate = request.args.get('is_duplicate', 'false').lower() == 'true'
    
    return render_template("success.html", is_duplicate=is_duplicate)


@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/login")
    
    user_id = session["user_id"]
    
    try:
        # Get all files for user
        cursor.execute(
            """SELECT id, filename, file_size, uploaded_at
               FROM files 
               WHERE user_id=%s 
               ORDER BY uploaded_at DESC""",
            (user_id,)
        )
        files_data = cursor.fetchall()
        
        files = []
        
        for file_data in files_data:
            files.append({
                'id': file_data['id'],
                'filename': file_data['filename'],
                'file_size': file_data['file_size'],
                'uploaded_at': file_data['uploaded_at']
            })
        
        return render_template("history.html", 
                             files=files)
    except mysql.connector.Error as err:
        print(f"Database error: {err}")
        return render_template("history.html", files=[])


@app.route("/download/<int:file_id>")
def download(file_id):
    if "user" not in session:
        return redirect("/login")

    user_id = session["user_id"]
    
    # Get requested format for conversion (optional)
    convert_to = request.args.get('format', None)

    try:
        # Get file info with storage details
        cursor.execute(
            """SELECT f.filename, fs.physical_path, fs.encryption_key 
               FROM files f 
               JOIN file_storage fs ON f.storage_id = fs.id 
               WHERE f.id = %s AND f.user_id = %s""",
            (file_id, user_id)
        )
        file_info = cursor.fetchone()

        if not file_info:
            return "File not found", 404

        # Read encrypted file
        with open(file_info['physical_path'], 'rb') as f:
            encrypted_content = f.read()

        # Decrypt file
        decrypted_content = decrypt_file(encrypted_content, file_info['encryption_key'])
        
        original_filename = file_info['filename']
        
        # Convert file format if requested
        if convert_to:
            try:
                print(f"🔄 Converting {original_filename} to {convert_to}")
                converted_content, new_filename = convert_file(
                    decrypted_content, 
                    original_filename, 
                    convert_to
                )
                
                # Send converted file
                return send_file(
                    BytesIO(converted_content),
                    download_name=new_filename,
                    as_attachment=True
                )
            except Exception as conv_err:
                print(f"⚠️  Conversion failed: {conv_err}, sending original file")
                # Fallback to original if conversion fails
                pass

        # Send original decrypted file
        mimetype, _ = mimetypes.guess_type(original_filename)
        
        return send_file(
            BytesIO(decrypted_content),
            download_name=original_filename,
            as_attachment=True,
            mimetype=mimetype
        )

    except Exception as e:
        print(f"❌ Download error: {e}")
        import traceback
        traceback.print_exc()
        return "Download failed", 500


@app.route("/view/<int:file_id>")
def view_file(file_id):
    if "user" not in session:
        return redirect("/login")

    user_id = session["user_id"]

    try:
        # Get file info with folder_type
        cursor.execute(
            """SELECT f.filename, fs.physical_path, fs.encryption_key 
               FROM files f 
               JOIN file_storage fs ON f.storage_id = fs.id 
               WHERE f.id = %s AND f.user_id = %s""",
            (file_id, user_id)
        )
        file_info = cursor.fetchone()

        if not file_info:
            return "File not found", 404
        
        with open(file_info['physical_path'], 'rb') as f:
            encrypted_content = f.read()

        decrypted_content = decrypt_file(encrypted_content, file_info['encryption_key'])

        mimetype, _ = mimetypes.guess_type(file_info['filename'])

        return send_file(
            BytesIO(decrypted_content),
            download_name=file_info['filename'],
            as_attachment=False,
            mimetype=mimetype
        )

    except Exception as e:
        print(f"❌ View error: {e}")
        return "View failed", 500


@app.route("/delete/<int:file_id>")
def delete(file_id):
    if "user" not in session:
        return redirect("/login")

    user_id = session["user_id"]

    try:
        # Get storage_id before deleting
        cursor.execute(
            "SELECT storage_id FROM files WHERE id = %s AND user_id = %s",
            (file_id, user_id)
        )
        result = cursor.fetchone()

        if not result:
            return redirect("/history")

        storage_id = result['storage_id']

        # Delete user's file reference
        cursor.execute("DELETE FROM files WHERE id = %s", (file_id,))

        # Decrement reference count and delete physical file if needed
        decrement_reference_count(cursor, storage_id)

        print(f"✅ File deleted successfully")
    except mysql.connector.Error as err:
        print(f"Database error: {err}")
    except Exception as e:
        print(f"File deletion error: {e}")

    return redirect("/history")


@app.route("/logout")
def logout():
    session.pop("user", None)
    session.pop("user_id", None)
    return redirect("/")




if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
