"""
CloudVault Versioning Utilities
Handles file version tracking and management
"""


def get_next_version(cursor, user_id, filename):
    """
    Get the next version number for a file.
    
    Args:
        cursor: MySQL cursor
        user_id (int): User ID
        filename (str): Filename
        
    Returns:
        int: Next version number (1 if first upload)
    """
    cursor.execute(
        "SELECT MAX(version) as max_version FROM files WHERE user_id = %s AND filename = %s",
        (user_id, filename)
    )
    result = cursor.fetchone()
    
    if result and result['max_version']:
        return result['max_version'] + 1
    return 1


def mark_old_versions_not_current(cursor, user_id, filename):
    """
    Mark all existing versions of a file as not current.
    
    Args:
        cursor: MySQL cursor
        user_id (int): User ID
        filename (str): Filename
    """
    cursor.execute(
        "UPDATE files SET is_current = FALSE WHERE user_id = %s AND filename = %s",
        (user_id, filename)
    )


def get_file_versions(cursor, user_id, filename):
    """
    Get all versions of a file for a user.
    
    Args:
        cursor: MySQL cursor
        user_id (int): User ID
        filename (str): Filename
        
    Returns:
        list: List of version records
    """
    cursor.execute(
        """SELECT id, version, file_size, uploaded_at, is_current 
           FROM files 
           WHERE user_id = %s AND filename = %s 
           ORDER BY version DESC""",
        (user_id, filename)
    )
    return cursor.fetchall()


def restore_version(cursor, file_id, user_id):
    """
    Restore a specific version as the current version.
    
    Args:
        cursor: MySQL cursor
        file_id (int): File ID to restore
        user_id (int): User ID (for security check)
        
    Returns:
        bool: True if successful, False otherwise
    """
    # Verify file belongs to user
    cursor.execute(
        "SELECT user_id, filename FROM files WHERE id = %s",
        (file_id,)
    )
    file_info = cursor.fetchone()
    
    if not file_info or file_info['user_id'] != user_id:
        return False
    
    # Mark all versions as not current
    mark_old_versions_not_current(cursor, user_id, file_info['filename'])
    
    # Mark selected version as current
    cursor.execute(
        "UPDATE files SET is_current = TRUE WHERE id = %s",
        (file_id,)
    )
    
    return True


def get_current_version(cursor, user_id, filename):
    """
    Get the current version of a file.
    
    Args:
        cursor: MySQL cursor
        user_id (int): User ID
        filename (str): Filename
        
    Returns:
        dict or None: Current version record
    """
    cursor.execute(
        """SELECT id, version, file_size, storage_id, uploaded_at 
           FROM files 
           WHERE user_id = %s AND filename = %s AND is_current = TRUE
           LIMIT 1""",
        (user_id, filename)
    )
    return cursor.fetchone()


def delete_all_versions(cursor, user_id, filename):
    """
    Delete all versions of a file for a user.
    Returns list of storage_ids that need reference count decremented.
    
    Args:
        cursor: MySQL cursor
        user_id (int): User ID
        filename (str): Filename
        
    Returns:
        list: List of storage_ids to decrement
    """
    # Get all storage_ids first
    cursor.execute(
        "SELECT DISTINCT storage_id FROM files WHERE user_id = %s AND filename = %s",
        (user_id, filename)
    )
    storage_ids = [row['storage_id'] for row in cursor.fetchall()]
    
    # Delete all versions
    cursor.execute(
        "DELETE FROM files WHERE user_id = %s AND filename = %s",
        (user_id, filename)
    )
    
    return storage_ids


if __name__ == "__main__":
    print("CloudVault Versioning Utilities")
    print("================================")
    print("Functions available:")
    print("- get_next_version()")
    print("- mark_old_versions_not_current()")
    print("- get_file_versions()")
    print("- restore_version()")
    print("- get_current_version()")
    print("- delete_all_versions()")
    print("\n✅ Module loaded successfully!")
