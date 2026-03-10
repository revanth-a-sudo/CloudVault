"""
CloudVault Encryption Utilities
Handles file encryption and decryption using AES-256 (Fernet)
"""

from cryptography.fernet import Fernet
import os
import base64

# Master key for encrypting file keys
# In production, this should be stored in environment variable
MASTER_KEY = os.environ.get('CLOUDVAULT_MASTER_KEY')

# Generate master key if not set (for development)
if not MASTER_KEY:
    MASTER_KEY = Fernet.generate_key()
    print(f"⚠️  Generated temporary master key. Set CLOUDVAULT_MASTER_KEY environment variable for production!")
    print(f"   Master Key: {MASTER_KEY.decode()}")
else:
    MASTER_KEY = MASTER_KEY.encode()


def encrypt_file(content):
    """
    Encrypt file content using AES-256 encryption.
    
    Args:
        content (bytes): File content to encrypt
        
    Returns:
        tuple: (encrypted_content, encrypted_key)
            - encrypted_content (bytes): Encrypted file data
            - encrypted_key (str): Encrypted file key (base64 encoded)
    """
    # Generate unique key for this file
    file_key = Fernet.generate_key()
    cipher = Fernet(file_key)
    
    # Encrypt file content
    encrypted_content = cipher.encrypt(content)
    
    # Encrypt the file key with master key
    master_cipher = Fernet(MASTER_KEY)
    encrypted_key = master_cipher.encrypt(file_key)
    
    return encrypted_content, encrypted_key.decode()


def decrypt_file(encrypted_content, encrypted_key):
    """
    Decrypt file content using stored encryption key.
    
    Args:
        encrypted_content (bytes): Encrypted file data
        encrypted_key (str): Encrypted file key (base64 encoded)
        
    Returns:
        bytes: Original decrypted file content
    """
    # Decrypt the file key using master key
    master_cipher = Fernet(MASTER_KEY)
    file_key = master_cipher.decrypt(encrypted_key.encode())
    
    # Decrypt file content
    cipher = Fernet(file_key)
    original_content = cipher.decrypt(encrypted_content)
    
    return original_content


def get_master_key():
    """
    Get the current master key (for backup purposes).
    
    Returns:
        str: Base64 encoded master key
    """
    return MASTER_KEY.decode()


if __name__ == "__main__":
    # Test encryption/decryption
    test_content = b"Hello, CloudVault! This is a test file."
    print("Original content:", test_content.decode())
    
    # Encrypt
    encrypted, key = encrypt_file(test_content)
    print(f"Encrypted content length: {len(encrypted)} bytes")
    print(f"Encryption key length: {len(key)} chars")
    
    # Decrypt
    decrypted = decrypt_file(encrypted, key)
    print("Decrypted content:", decrypted.decode())
    
    # Verify
    assert test_content == decrypted, "Encryption/Decryption failed!"
    print("✅ Encryption test passed!")
