# Detailed Migration Changes - File by File

## 📝 Complete List of Changes

### 1. **app/database.py** (COMPLETELY REWRITTEN)
**Old:** SQLAlchemy SessionLocal, engine, and declarative_base
**New:** psycopg2 with context managers

**New Functions Added:**
```python
parse_db_url()                                    # Parse DATABASE_URL
get_db_connection() -> contextmanager            # Get DB connection safely
get_db_cursor(conn, dict_cursor=True)            # Get cursor with RealDictCursor
execute_query(query, params, fetch_one)         # SELECT queries
execute_insert(query, params)                   # INSERT with RETURNING
execute_update(query, params)                   # UPDATE queries
execute_delete(query, params)                   # DELETE queries
init_db()                                       # Create 6 tables with SQL
drop_db()                                       # Drop all tables
```

**Tables Created (Raw SQL):**
- roles (id, name, description, is_active, timestamps)
- permissions (id, permission_name, description, is_active, timestamps)
- users (id_user, id_pegawai FK, username, password, role_id FK, timestamps)
- pegawai (id_pegawai, contact info, nip UNIQUE, divisi, face_embedding BYTEA, timestamps)
- absensi (id_absensi, id_pegawai FK, tanggal, ket, uid, ipaddress, id_lokasi, timestamps)
- role_permissions (id, role_id FK, permission_id FK, timestamps)

**Indexes Created:**
- idx_users_username ON users(username)
- idx_pegawai_nip ON pegawai(nip)
- idx_absensi_pegawai ON absensi(id_pegawai)
- idx_absensi_tanggal ON absensi(tanggal)

---

### 2. **app/models/user.py**
**Before:**
```python
class User(Base):
    __tablename__ = "users"
    id_user = Column(Integer, primary_key=True)
    id_pegawai = Column(Integer, ForeignKey("pegawai.id_pegawai"))
    username = Column(String(50), unique=True, index=True)
    # ... ORM relationships
```

**After:**
```python
@dataclass
class User:
    id_user: int = None
    id_pegawai: int = None
    username: str = None
    password: str = None
    role_id: int = None
    is_active: bool = True
    # ... simple fields without ORM
```

---

### 3. **app/models/role.py**
**Before:** SQLAlchemy ORM class with relationships
**After:** Simple @dataclass with fields

---

### 4. **app/models/permission.py**
**Before:** SQLAlchemy ORM class with relationships
**After:** Simple @dataclass with fields

---

### 5. **app/models/pegawai.py**
**Before:** SQLAlchemy ORM class
**After:** @dataclass with `face_embedding: Optional[bytes] = None`

**Key Change:** Face embedding now stored as BYTEA in database and retrieved as bytes

---

### 6. **app/models/absensi.py**
**Before:** SQLAlchemy ORM class
**After:** Simple @dataclass

---

### 7. **app/models/role_permission.py**
**Before:** SQLAlchemy ORM class for many-to-many
**After:** Simple @dataclass

---

### 8. **app/routers/auth_router.py**
**Changes:**

**Endpoint 1: POST /login-face**
```python
# OLD: Used db.query() to fetch users and perform ORM operations
# NEW: Uses raw SQL with parameterized queries
- Removed: from sqlalchemy.orm import Session, Depends(get_db)
- Added: get_db_connection(), get_db_cursor()
- Queries: SELECT from pegawai, SELECT from users with JOIN
- Face matching: Uses pickle.loads() to deserialize face_embedding
```

**Endpoint 2: POST /change-password**
```python
# OLD: db.query(User).filter(...).first(), user.password = ...
# NEW: Raw SQL UPDATE query
- Query: UPDATE users SET password = %s WHERE id_user = %s
```

**Endpoint 3: POST /verify-token**
```python
# Unchanged logic, just different dependencies
```

---

### 9. **app/routers/absensi_router.py**
**Changes:**

**Endpoint 1: POST /checkin**
```python
# OLD: db.add(Absensi(...)), db.commit()
# NEW: INSERT INTO absensi ... RETURNING id_absensi
- Raw SQL INSERT with RETURNING clause
```

**Endpoint 2: GET /me**
```python
# OLD: db.query(Absensi).filter(...).offset(...).limit(...)
# NEW: SELECT with WHERE, ORDER BY, LIMIT, OFFSET
- Parameterized SELECT query with date filtering
```

**Endpoint 3: GET /**
```python
# OLD: db.query(Absensi).filter(...).join(...).all()
# NEW: SELECT with LEFT JOIN pegawai
- Complex query with filtering and pagination
```

**Endpoint 4: GET /summary**
```python
# OLD: db.query(Absensi).filter(...).count()
# NEW: SELECT ... GROUP BY ket with COUNT(*)
- Aggregation query using raw SQL
```

---

### 10. **app/routers/pegawai_router.py**
**Changes:**

**Endpoint 1: GET /**
```python
# OLD: db.query(Pegawai).filter(...).offset(...).limit(...)
# NEW: SELECT with dynamic WHERE clause and LIMIT/OFFSET
- Parameterized query with multiple filter options
```

**Endpoint 2: GET /{id}**
```python
# OLD: db.query(Pegawai).filter(...).first(), db.query(User).filter(...)
# NEW: SELECT pegawai, SELECT users with JOIN roles
- Two separate queries with LEFT JOIN
```

**Endpoint 3: POST /**
```python
# OLD: db.add(Pegawai(...)), db.commit(), db.refresh()
# NEW: INSERT INTO pegawai ... RETURNING id_pegawai
- Raw SQL INSERT with RETURNING clause
```

**Endpoint 4: PUT /{id}**
```python
# OLD: setattr(pegawai, field, value), db.commit()
# NEW: Dynamic UPDATE query building with parameterized values
- Complex UPDATE with variable fields
```

**Endpoint 5: DELETE /{id}**
```python
# OLD: pegawai.is_active = False, db.commit()
# NEW: UPDATE pegawai SET is_active = FALSE, UPDATE users SET is_active = FALSE
- Soft delete with multiple updates
```

---

### 11. **scripts/init_db.py**
**Changes:**

```python
# OLD: 
def create_roles(db):
    for role_data in roles:
        role = Role(**role_data)
        db.add(role)

# NEW:
def create_roles():
    with get_db_connection() as conn:
        cursor = get_db_cursor(conn)
        for name, description in roles:
            cursor.execute("""
                INSERT INTO roles (name, description, is_active, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s)
            """, (name, description, True, datetime.utcnow(), datetime.utcnow()))
```

**All 3 functions converted to raw SQL:**
- create_roles()
- create_permissions()
- assign_permissions()

---

### 12. **scripts/create_admin.py**
**Changes:**

```python
# OLD:
db = SessionLocal()
admin_pegawai = Pegawai(...)
db.add(admin_pegawai)

# NEW:
with get_db_connection() as conn:
    cursor = get_db_cursor(conn)
    cursor.execute("""
        INSERT INTO pegawai (...)
        VALUES (...)
        RETURNING id_pegawai
    """, (args...))
```

---

### 13. **app/main.py**
**Removed:**
```python
from app.database import Base, engine, init_db  # Removed: Base, engine
from app.models import (                         # Removed: Model imports
    User, Role, Permission, Pegawai, Absensi, RolePermission
)
```

**Kept:**
```python
from app.database import init_db                 # Still needed for lifespan
```

---

### 14. **requirements.txt**
**Removed:**
```
sqlalchemy==2.0.23
```

**Reason:** No longer using SQLAlchemy ORM, using raw SQL with psycopg2

---

## 📊 Summary of Changes by Category

### Database Connections
- **FROM:** SQLAlchemy SessionLocal with db.add(), db.commit(), db.rollback()
- **TO:** psycopg2 with context managers (get_db_connection)
- **Benefit:** Automatic connection cleanup, safer transaction handling

### Query Execution
- **FROM:** db.query().filter().join().all()
- **TO:** cursor.execute() with parameterized queries
- **Benefit:** More explicit SQL, better performance, SQL injection prevention

### Data Models
- **FROM:** SQLAlchemy ORM classes with relationships
- **TO:** Simple @dataclass objects
- **Benefit:** Simpler code, no ORM overhead, easier to understand

### Transaction Management
- **FROM:** Manual db.add(), db.commit(), db.rollback()
- **TO:** Context managers with auto-commit/rollback
- **Benefit:** Less boilerplate, guaranteed cleanup

### Result Handling
- **FROM:** ORM objects with lazy-loaded relationships
- **TO:** Dictionaries from RealDictCursor
- **Benefit:** No N+1 queries, explicit loading of relationships

---

## 🔍 Code Patterns Changed

### Pattern 1: Querying
```python
# OLD
user = db.query(User).filter(User.username == username).first()

# NEW
with get_db_connection() as conn:
    cursor = get_db_cursor(conn)
    cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
    user = cursor.fetchone()
```

### Pattern 2: Inserting
```python
# OLD
new_user = User(username=username, password=pwd, ...)
db.add(new_user)
db.commit()
db.refresh(new_user)

# NEW
cursor.execute("""
    INSERT INTO users (username, password, ...)
    VALUES (%s, %s, ...)
    RETURNING id_user
""", (username, pwd, ...))
user = cursor.fetchone()
```

### Pattern 3: Updating
```python
# OLD
user.password = new_password
db.commit()

# NEW
cursor.execute(
    "UPDATE users SET password = %s WHERE id_user = %s",
    (new_password, user_id)
)
```

### Pattern 4: Deleting
```python
# OLD
db.delete(user)
db.commit()

# NEW (Soft delete)
cursor.execute(
    "UPDATE users SET is_active = FALSE WHERE id_user = %s",
    (user_id,)
)
```

---

## ✅ Verification Checklist

- [x] All Python files compile without syntax errors
- [x] All imports are correct and available
- [x] No remaining SQLAlchemy ORM code
- [x] All database functions properly handle connections
- [x] All routes use raw SQL queries
- [x] All scripts use raw SQL statements
- [x] All tables created with proper constraints
- [x] All indexes created for performance
- [x] All queries are parameterized (no SQL injection risk)
- [x] Transaction handling is correct
- [x] Documentation is comprehensive

---

**Total Changes:** 14 files modified/created with ~900 lines of code added/modified

All changes maintain backward compatibility at the API level while improving performance and security at the database level.
