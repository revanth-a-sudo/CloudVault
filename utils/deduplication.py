"""
CloudVault Deduplication Utilities
Handles file hashing and duplicate detection
"""

import hashlib
import os


def calculate_file_hash(content):
    """
    Calculate SHA-256 hash of file content for deduplication.
    
    Args:
        content (bytes): File content
        
    Returns:
        str: Hexadecimal SHA-256 hash (64 characters)
    """
    return hashlib.sha256(content).hexdigest()


def get_storage_path(file_hash):
    """
    Generate storage path based on file hash.
    Uses first 2 characters as subdirectory for better organization.
    
    Args:
        file_hash (str): SHA-256 hash of file
        
    Returns:
        str: Storage path (e.g., "uploads/storage/ab/ab123...def.enc")
    """
    # Use first 2 chars as subdirectory
    subdir = file_hash[:2]
    return f"uploads/storage/{subdir}/{file_hash}.enc"


def ensure_storage_directory(file_hash):
    """
    Create storage directory if it doesn't exist.
    
    Args:
        file_hash (str): SHA-256 hash of file
        
    Returns:
        str: Full storage path
    """
    storage_path = get_storage_path(file_hash)
    directory = os.path.dirname(storage_path)
    os.makedirs(directory, exist_ok=True)
    return storage_path


def check_duplicate(cursor, file_hash):
    """
    Check if file with same hash already exists in storage.
    
    Args:
        cursor: MySQL cursor
        file_hash (str): SHA-256 hash of file
        
    Returns:
        dict or None: Storage record if exists, None otherwise
    """
    cursor.execute(
        "SELECT id, physical_path, encryption_key FROM file_storage WHERE file_hash = %s",
        (file_hash,)
    )
    return cursor.fetchone()


def increment_reference_count(cursor, storage_id):
    """
    Increment reference count for a storage entry.
    
    Args:
        cursor: MySQL cursor
        storage_id (int): Storage entry ID
    """
    cursor.execute(
        "UPDATE file_storage SET reference_count = reference_count + 1 WHERE id = %s",
        (storage_id,)
    )


def decrement_reference_count(cursor, storage_id):
    """
    Decrement reference count and delete physical file if no more references.
    
    Args:
        cursor: MySQL cursor
        storage_id (int): Storage entry ID
        
    Returns:
        bool: True if file was deleted, False otherwise
    """
    # Decrement count
    cursor.execute(
        "UPDATE file_storage SET reference_count = reference_count - 1 WHERE id = %s",
        (storage_id,)
    )
    
    # Check if we should delete
    cursor.execute(
        "SELECT reference_count, physical_path FROM file_storage WHERE id = %s",
        (storage_id,)
    )
    storage = cursor.fetchone()
    
    if storage and storage['reference_count'] <= 0:
        # Delete physical file
        if os.path.exists(storage['physical_path']):
            os.remove(storage['physical_path'])
        
        # Delete storage entry
        cursor.execute("DELETE FROM file_storage WHERE id = %s", (storage_id,))
        return True
    
    return False


if __name__ == "__main__":
    # Test hashing
    test_content = b"Hello, CloudVault! This is a test file."
    file_hash = calculate_file_hash(test_content)
    
    print(f"Test content: {test_content.decode()}")
    print(f"SHA-256 hash: {file_hash}")
    print(f"Hash length: {len(file_hash)} characters")
    print(f"Storage path: {get_storage_path(file_hash)}")
    
    # Test with same content
    same_hash = calculate_file_hash(test_content)
    assert file_hash == same_hash, "Hash should be consistent!"
    
    # Test with different content
    different_content = b"Different content"
    different_hash = calculate_file_hash(different_content)
    assert file_hash != different_hash, "Different content should have different hash!"
    
    print("✅ Deduplication test passed!")
