"""Database configuration using raw SQL with psycopg2"""
import psycopg2
import psycopg2.extras
from contextlib import contextmanager
from typing import Generator, Dict, List, Any, Optional
from app.config import settings
from app.utils.logger import logger
import os

# Parse PostgreSQL URL untuk mendapatkan koneksi parameters
def parse_db_url():
    """Parse DATABASE_URL untuk mendapatkan connection parameters"""
    url = settings.DATABASE_URL
    # Format: postgresql://user:password@host:port/database
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "")
    elif url.startswith("postgres://"):
        url = url.replace("postgres://", "")
    
    # Split credentials dan host
    if "@" in url:
        credentials, host_db = url.split("@")
        user, password = credentials.split(":")
    else:
        host_db = url
        user = os.getenv("POSTGRES_USER", "postgres")
        password = os.getenv("POSTGRES_PASSWORD", "")
    
    # Split host dan database
    if "/" in host_db:
        host_port, database = host_db.split("/")
    else:
        host_port = host_db
        database = os.getenv("POSTGRES_DB", "attendance_db")
    
    # Split host dan port
    if ":" in host_port:
        host, port = host_port.split(":")
        port = int(port)
    else:
        host = host_port
        port = 5432
    
    return {
        "host": host,
        "database": database,
        "user": user,
        "password": password,
        "port": port
    }

# Get connection parameters
DB_PARAMS = parse_db_url()


@contextmanager
def get_db_connection():
    """
    Context manager untuk mendapatkan database connection
    
    Yields:
        psycopg2 connection
    """
    conn = None
    try:
        conn = psycopg2.connect(**DB_PARAMS)
        yield conn
        conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        logger.error(f"Database error: {str(e)}", exc_info=True)
        raise
    finally:
        if conn:
            conn.close()


def get_db_cursor(conn, dict_cursor=True):
    """
    Mendapatkan cursor dari connection
    
    Args:
        conn: psycopg2 connection
        dict_cursor: Jika True, return hasil sebagai dictionary
        
    Returns:
        psycopg2 cursor
    """
    if dict_cursor:
        return conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    return conn.cursor()


def execute_query(query: str, params: tuple = None, fetch_one: bool = False) -> Any:
    """
    Execute SELECT query
    
    Args:
        query: SQL query string
        params: Query parameters
        fetch_one: Jika True, return satu row saja
        
    Returns:
        Query result(s)
    """
    try:
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute(query, params)
            if fetch_one:
                return cursor.fetchone()
            return cursor.fetchall()
    except Exception as e:
        logger.error(f"Query execution error: {str(e)}", exc_info=True)
        raise


def execute_insert(query: str, params: tuple = None) -> Optional[int]:
    """
    Execute INSERT query
    
    Args:
        query: SQL INSERT query
        params: Query parameters
        
    Returns:
        ID dari inserted row (jika ada RETURNING)
    """
    try:
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute(query, params)
            if "RETURNING" in query.upper():
                result = cursor.fetchone()
                return result[0] if result else None
            return cursor.rowcount
    except Exception as e:
        logger.error(f"Insert error: {str(e)}", exc_info=True)
        raise


def execute_update(query: str, params: tuple = None) -> int:
    """
    Execute UPDATE query
    
    Args:
        query: SQL UPDATE query
        params: Query parameters
        
    Returns:
        Number of rows updated
    """
    try:
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute(query, params)
            return cursor.rowcount
    except Exception as e:
        logger.error(f"Update error: {str(e)}", exc_info=True)
        raise


def execute_delete(query: str, params: tuple = None) -> int:
    """
    Execute DELETE query
    
    Args:
        query: SQL DELETE query
        params: Query parameters
        
    Returns:
        Number of rows deleted
    """
    try:
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute(query, params)
            return cursor.rowcount
    except Exception as e:
        logger.error(f"Delete error: {str(e)}", exc_info=True)
        raise


def init_db():
    """Initialize database tables dengan raw SQL"""
    try:
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            
            # Create roles table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS roles (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(50) UNIQUE NOT NULL,
                    description VARCHAR(255),
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create permissions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS permissions (
                    id SERIAL PRIMARY KEY,
                    permission_name VARCHAR(100) UNIQUE NOT NULL,
                    description VARCHAR(255),
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create pegawai table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS pegawai (
                    id_pegawai SERIAL PRIMARY KEY,
                    nama_lengkap VARCHAR(150) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    phone VARCHAR(20),
                    nip VARCHAR(50) UNIQUE NOT NULL,
                    divisi VARCHAR(100),
                    jabatan VARCHAR(100),
                    face_embedding BYTEA,
                    face_encoding_version VARCHAR(50) DEFAULT 'deepface_v1',
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id_user SERIAL PRIMARY KEY,
                    id_pegawai INTEGER UNIQUE NOT NULL REFERENCES pegawai(id_pegawai),
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    role_id INTEGER NOT NULL REFERENCES roles(id),
                    is_active BOOLEAN DEFAULT TRUE,
                    is_verified BOOLEAN DEFAULT FALSE,
                    last_login TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create role_permissions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS role_permissions (
                    id SERIAL PRIMARY KEY,
                    role_id INTEGER NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
                    permission_id INTEGER NOT NULL REFERENCES permissions(id) ON DELETE CASCADE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create absensi table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS absensi (
                    id_absensi SERIAL PRIMARY KEY,
                    id_pegawai INTEGER NOT NULL REFERENCES pegawai(id_pegawai),
                    tanggal TIMESTAMP NOT NULL,
                    ket VARCHAR(50) NOT NULL,
                    uid VARCHAR(100),
                    ipaddress VARCHAR(45),
                    id_lokasi INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create indexes
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_pegawai_nip ON pegawai(nip)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_absensi_pegawai ON absensi(id_pegawai)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_absensi_tanggal ON absensi(tanggal)")
            
            logger.info("Database tables initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization error: {str(e)}", exc_info=True)
        raise


def drop_db():
    """Drop all database tables (gunakan dengan hati-hati!)"""
    try:
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            
            cursor.execute("DROP TABLE IF EXISTS absensi CASCADE")
            cursor.execute("DROP TABLE IF EXISTS role_permissions CASCADE")
            cursor.execute("DROP TABLE IF EXISTS users CASCADE")
            cursor.execute("DROP TABLE IF EXISTS pegawai CASCADE")
            cursor.execute("DROP TABLE IF EXISTS permissions CASCADE")
            cursor.execute("DROP TABLE IF EXISTS roles CASCADE")
            
            logger.warning("All database tables dropped")
    except Exception as e:
        logger.error(f"Drop database error: {str(e)}", exc_info=True)
        raise
