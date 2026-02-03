"""
Script to initialize database with initial data using raw SQL
"""
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import init_db, get_db_connection, get_db_cursor
from app.utils.logger import logger


def create_roles():
    """Create default roles using raw SQL"""
    roles = [
        ("admin", "Administrator with full access"),
        ("kepegawaian", "HR/Kepegawaian staff"),
        ("pegawai", "Regular employee")
    ]
    
    with get_db_connection() as conn:
        cursor = get_db_cursor(conn)
        
        for name, description in roles:
            # Check if role exists
            cursor.execute("SELECT id FROM roles WHERE name = %s", (name,))
            existing = cursor.fetchone()
            
            if not existing:
                cursor.execute("""
                    INSERT INTO roles (name, description, is_active, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s)
                """, (name, description, True, datetime.utcnow(), datetime.utcnow()))
                logger.info(f"Created role: {name}")
            else:
                logger.info(f"Role already exists: {name}")


def create_permissions():
    """Create default permissions using raw SQL"""
    permissions = [
        # User permissions
        ("user:read", "Read user data"),
        ("user:write", "Create/update user"),
        ("user:delete", "Delete user"),
        
        # Pegawai permissions
        ("pegawai:read", "Read employee data"),
        ("pegawai:write", "Create/update employee"),
        ("pegawai:delete", "Delete employee"),
        
        # Absensi permissions
        ("absensi:read", "Read attendance data"),
        ("absensi:write", "Create/update attendance"),
        ("absensi:delete", "Delete attendance"),
        
        # Role permissions
        ("role:read", "Read role data"),
        ("role:write", "Create/update role"),
        ("role:delete", "Delete role"),
    ]
    
    with get_db_connection() as conn:
        cursor = get_db_cursor(conn)
        
        for perm_name, description in permissions:
            # Check if permission exists
            cursor.execute("SELECT id FROM permissions WHERE permission_name = %s", (perm_name,))
            existing = cursor.fetchone()
            
            if not existing:
                cursor.execute("""
                    INSERT INTO permissions (permission_name, description, is_active, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s)
                """, (perm_name, description, True, datetime.utcnow(), datetime.utcnow()))
                logger.info(f"Created permission: {perm_name}")
            else:
                logger.info(f"Permission already exists: {perm_name}")


def assign_permissions():
    """Assign permissions to roles using raw SQL"""
    
    with get_db_connection() as conn:
        cursor = get_db_cursor(conn)
        
        # Get role IDs
        cursor.execute("SELECT id, name FROM roles")
        roles = {row['name']: row['id'] for row in cursor.fetchall()}
        
        # Get permission IDs
        cursor.execute("SELECT id, permission_name FROM permissions")
        permissions = {row['permission_name']: row['id'] for row in cursor.fetchall()}
        
        # Admin gets all permissions
        if 'admin' in roles:
            admin_role_id = roles['admin']
            for perm_name, perm_id in permissions.items():
                # Check if assignment exists
                cursor.execute("""
                    SELECT id FROM role_permissions 
                    WHERE role_id = %s AND permission_id = %s
                """, (admin_role_id, perm_id))
                existing = cursor.fetchone()
                
                if not existing:
                    cursor.execute("""
                        INSERT INTO role_permissions (role_id, permission_id, created_at, updated_at)
                        VALUES (%s, %s, %s, %s)
                    """, (admin_role_id, perm_id, datetime.utcnow(), datetime.utcnow()))
            
            logger.info("Assigned all permissions to admin role")
        
        # Kepegawaian gets specific permissions
        if 'kepegawaian' in roles:
            kepegawaian_role_id = roles['kepegawaian']
            kepegawaian_perms = ["pegawai:read", "pegawai:write", "absensi:read", "user:read"]
            
            for perm_name in kepegawaian_perms:
                if perm_name in permissions:
                    perm_id = permissions[perm_name]
                    cursor.execute("""
                        SELECT id FROM role_permissions 
                        WHERE role_id = %s AND permission_id = %s
                    """, (kepegawaian_role_id, perm_id))
                    existing = cursor.fetchone()
                    
                    if not existing:
                        cursor.execute("""
                            INSERT INTO role_permissions (role_id, permission_id, created_at, updated_at)
                            VALUES (%s, %s, %s, %s)
                        """, (kepegawaian_role_id, perm_id, datetime.utcnow(), datetime.utcnow()))
            
            logger.info("Assigned permissions to kepegawaian role")
        
        # Pegawai gets limited permissions
        if 'pegawai' in roles:
            pegawai_role_id = roles['pegawai']
            pegawai_perms = ["absensi:read", "absensi:write", "user:read"]
            
            for perm_name in pegawai_perms:
                if perm_name in permissions:
                    perm_id = permissions[perm_name]
                    cursor.execute("""
                        SELECT id FROM role_permissions 
                        WHERE role_id = %s AND permission_id = %s
                    """, (pegawai_role_id, perm_id))
                    existing = cursor.fetchone()
                    
                    if not existing:
                        cursor.execute("""
                            INSERT INTO role_permissions (role_id, permission_id, created_at, updated_at)
                            VALUES (%s, %s, %s, %s)
                        """, (pegawai_role_id, perm_id, datetime.utcnow(), datetime.utcnow()))
            
            logger.info("Assigned permissions to pegawai role")


def init_database():
    """Initialize database with tables and initial data"""
    logger.info("Initializing database...")
    
    try:
        # Create tables
        logger.info("Creating database tables...")
        init_db()
        
        logger.info("Creating default roles...")
        create_roles()
        
        logger.info("Creating default permissions...")
        create_permissions()
        
        logger.info("Assigning permissions to roles...")
        assign_permissions()
        
        logger.info("Database initialization completed successfully!")
        
    except Exception as e:
        logger.error(f"Database initialization failed: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    init_database()
