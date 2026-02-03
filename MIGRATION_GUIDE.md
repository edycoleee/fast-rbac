# SQLAlchemy to Raw SQL Migration Guide

## Overview

The project has been successfully migrated from using SQLAlchemy ORM to using raw SQL queries with psycopg2. This document outlines all the changes made and how to use the new architecture.

## What Changed

### 1. Database Layer (`app/database.py`)
**From:** SQLAlchemy SessionLocal, engine, and declarative_base
**To:** Raw psycopg2 connections with context managers

#### New Functions Added:

```python
# Connection Management
get_db_connection()          # Context manager for database connections
get_db_cursor(conn)          # Get cursor with RealDictCursor

# CRUD Operations
execute_query(query, params, fetch_one)      # SELECT operations
execute_insert(query, params)                # INSERT with RETURNING
execute_update(query, params)                # UPDATE operations
execute_delete(query, params)                # DELETE operations

# Initialization
init_db()                    # Create all tables with raw SQL
drop_db()                    # Drop all tables
parse_db_url()              # Parse DATABASE_URL environment variable
```

#### Tables Created (Raw SQL):
- `roles` - with timestamps and is_active flag
- `permissions` - with timestamps and is_active flag
- `users` - with foreign keys to roles and pegawai
- `pegawai` - with BYTEA column for face_embedding
- `absensi` - attendance records with foreign key to pegawai
- `role_permissions` - many-to-many mapping

#### Indexes Created:
- `idx_users_username` - fast username lookups
- `idx_pegawai_nip` - fast NIP lookups
- `idx_absensi_pegawai` - fast attendance lookups by employee
- `idx_absensi_tanggal` - fast attendance lookups by date

### 2. Data Models (`app/models/*.py`)
**From:** SQLAlchemy ORM classes with relationships
**To:** Simple `@dataclass` objects

#### Models Converted:
- `user.py` - User dataclass
- `role.py` - Role dataclass
- `permission.py` - Permission dataclass
- `pegawai.py` - Pegawai dataclass with Optional[bytes] for face_embedding
- `absensi.py` - Absensi dataclass
- `role_permission.py` - RolePermission dataclass

### 3. API Routes - Updated to Raw SQL

#### `app/routers/auth_router.py`
- `POST /login-face` - Face recognition login with raw SQL queries
- `POST /change-password` - Password change with SQL UPDATE
- `POST /verify-token` - Token verification

#### `app/routers/absensi_router.py`
- `POST /checkin` - Record attendance with INSERT
- `GET /me` - Get personal attendance with parameterized SELECT
- `GET /` - Get all attendance with JOIN to pegawai table
- `GET /summary` - Get attendance summary with GROUP BY

#### `app/routers/pegawai_router.py`
- `GET /` - List employees with filtering and pagination
- `GET /{id}` - Get employee details with LEFT JOIN to users
- `POST /` - Create new employee with INSERT RETURNING
- `PUT /{id}` - Update employee with parameterized UPDATE
- `DELETE /{id}` - Soft delete employee (deactivate)

### 4. Initialization Scripts

#### `scripts/init_db.py`
- Creates roles using raw SQL INSERT
- Creates permissions using raw SQL INSERT
- Assigns permissions to roles using raw SQL INSERT with JOIN

#### `scripts/create_admin.py`
- Creates admin pegawai with raw SQL INSERT
- Creates admin user with raw SQL INSERT
- Hashes password using bcrypt

### 5. Dependencies

#### Removed:
- `sqlalchemy==2.0.23`

#### Kept:
- `psycopg2-binary==2.9.9` - Raw SQL database driver
- All other dependencies unchanged

## Usage Examples

### Connecting to Database

```python
from app.database import get_db_connection, get_db_cursor

# Using context manager (recommended)
with get_db_connection() as conn:
    cursor = get_db_cursor(conn)
    cursor.execute("SELECT * FROM users WHERE id_user = %s", (user_id,))
    user = cursor.fetchone()
```

### Executing Queries

```python
# SELECT query
with get_db_connection() as conn:
    cursor = get_db_cursor(conn)
    cursor.execute(
        "SELECT id_user, username FROM users WHERE id_user = %s",
        (user_id,)
    )
    user = cursor.fetchone()

# INSERT query
with get_db_connection() as conn:
    cursor = get_db_cursor(conn)
    cursor.execute("""
        INSERT INTO users (id_pegawai, username, password, role_id, is_active, created_at, updated_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING id_user
    """, (id_pegawai, username, hashed_password, role_id, True, now, now))
    result = cursor.fetchone()
    new_user_id = result['id_user']

# UPDATE query
with get_db_connection() as conn:
    cursor = get_db_cursor(conn)
    cursor.execute("""
        UPDATE users 
        SET password = %s, updated_at = %s 
        WHERE id_user = %s
    """, (new_password, datetime.utcnow(), user_id))

# DELETE query (soft delete example)
with get_db_connection() as conn:
    cursor = get_db_cursor(conn)
    cursor.execute("""
        UPDATE pegawai 
        SET is_active = FALSE, updated_at = %s 
        WHERE id_pegawai = %s
    """, (datetime.utcnow(), id_pegawai))
```

### Parameterized Queries

Always use parameterized queries to prevent SQL injection:

```python
# SAFE - using %s placeholders
cursor.execute("SELECT * FROM users WHERE username = %s", (username,))

# UNSAFE - string interpolation
cursor.execute(f"SELECT * FROM users WHERE username = '{username}'")  # DO NOT DO THIS
```

### Working with Results

Results are automatically converted to dictionaries using RealDictCursor:

```python
with get_db_connection() as conn:
    cursor = get_db_cursor(conn)
    cursor.execute("SELECT id_user, username, role_id FROM users")
    user = cursor.fetchone()
    
    # Access as dict
    user_id = user['id_user']
    username = user['username']
    role_id = user['role_id']
    
    # Or iterate through multiple rows
    users = cursor.fetchall()
    for u in users:
        print(f"{u['username']} ({u['id_user']})")
```

## Migration Path for New Features

When adding new features:

1. **Define SQL in database.py if reusable**, otherwise inline in router
2. **Always use parameterized queries** with %s placeholders
3. **Use context managers** with get_db_connection()
4. **Return dictionaries** from RealDictCursor
5. **Handle exceptions** properly with try/except blocks
6. **Log operations** using the logger utility
7. **Commit automatically** - context manager handles commit/rollback

## Best Practices

### ✅ DO:
- Use context managers for connections
- Use parameterized queries (%s placeholders)
- Handle exceptions with try/except
- Log important operations
- Use descriptive variable names
- Close connections properly (automatic with context manager)
- Use transactions for related operations

### ❌ DON'T:
- Use string interpolation for SQL (SQL injection risk)
- Leave connections open
- Ignore exceptions
- Mix raw strings and parameterized queries
- Create new connection for each query (use context managers)

## Running the Application

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize Database
```bash
python scripts/init_db.py
```

### 3. Create Admin User
```bash
python scripts/create_admin.py
```

### 4. Start Application
```bash
uvicorn app.main:app --reload
```

## Database Schema

### Tables and Key Columns

**roles**
- id (PK)
- name (UNIQUE)
- description
- is_active
- created_at, updated_at

**permissions**
- id (PK)
- permission_name (UNIQUE)
- description
- is_active
- created_at, updated_at

**users**
- id_user (PK)
- id_pegawai (FK → pegawai)
- username (UNIQUE, INDEXED)
- password (hashed)
- role_id (FK → roles)
- is_active
- is_verified
- last_login
- created_at, updated_at

**pegawai**
- id_pegawai (PK)
- nama_lengkap
- email
- phone
- nip (UNIQUE, INDEXED)
- divisi
- jabatan
- face_embedding (BYTEA, NULL)
- is_active
- created_at, updated_at

**absensi**
- id_absensi (PK)
- id_pegawai (FK → pegawai, INDEXED)
- tanggal (INDEXED)
- ket (checkin/checkout)
- uid
- ipaddress
- id_lokasi
- created_at, updated_at

**role_permissions** (many-to-many)
- id (PK)
- role_id (FK → roles)
- permission_id (FK → permissions)
- created_at, updated_at

## Troubleshooting

### Database Connection Issues

```python
# Check connection
from app.database import parse_db_url
url_parts = parse_db_url()
print(url_parts)  # Verify host, database, user, password
```

### Query Errors

- Ensure all %s placeholders have corresponding parameters
- Check table names and column names match exactly
- Verify foreign key references exist

### Transaction Issues

- Use context managers - they handle commit/rollback automatically
- Never mix manual commits with context managers

## Future Enhancements

- Add query caching layer
- Add database migration system (Alembic)
- Add query logging/profiling
- Add connection pooling for high-concurrency scenarios

---

**Migration Completed**: All SQLAlchemy ORM code has been successfully replaced with raw SQL queries using psycopg2.
