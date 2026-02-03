"""
Script to create initial admin user using raw SQL
"""
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import get_db_connection, get_db_cursor
from app.core.security import hash_password
from app.utils.logger import logger


def create_admin_user():
    """Create initial admin user using raw SQL"""
    
    with get_db_connection() as conn:
        cursor = get_db_cursor(conn)
        
        try:
            # Check if admin user already exists
            cursor.execute("SELECT id_user FROM users WHERE username = %s", ("admin",))
            existing = cursor.fetchone()
            
            if existing:
                logger.warning("Admin user already exists")
                return
            
            # Create admin pegawai if not exists
            cursor.execute("SELECT id_pegawai FROM pegawai WHERE nip = %s", ("ADMIN001",))
            admin_pegawai = cursor.fetchone()
            
            if not admin_pegawai:
                cursor.execute("""
                    INSERT INTO pegawai 
                    (nama_lengkap, email, nip, divisi, jabatan, is_active, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id_pegawai
                """, (
                    "Administrator",
                    "admin@example.com",
                    "ADMIN001",
                    "IT",
                    "System Administrator",
                    True,
                    datetime.utcnow(),
                    datetime.utcnow()
                ))
                result = cursor.fetchone()
                admin_pegawai_id = result['id_pegawai']
                logger.info("Created admin pegawai")
            else:
                admin_pegawai_id = admin_pegawai['id_pegawai']
            
            # Get admin role
            cursor.execute("SELECT id FROM roles WHERE name = %s", ("admin",))
            admin_role = cursor.fetchone()
            
            if not admin_role:
                logger.error("Admin role not found. Run init_db.py first")
                return
            
            # Create admin user
            cursor.execute("""
                INSERT INTO users 
                (id_pegawai, username, password, role_id, is_active, is_verified, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                admin_pegawai_id,
                "admin",
                hash_password("admin123"),  # CHANGE THIS IN PRODUCTION
                admin_role['id'],
                True,
                True,
                datetime.utcnow(),
                datetime.utcnow()
            ))
            
            logger.info("Admin user created successfully")
            logger.warning("Default credentials - Username: admin, Password: admin123")
            logger.warning("CHANGE PASSWORD IMMEDIATELY IN PRODUCTION")
            
        except Exception as e:
            logger.error(f"Failed to create admin user: {str(e)}", exc_info=True)
            raise


if __name__ == "__main__":
    create_admin_user()
