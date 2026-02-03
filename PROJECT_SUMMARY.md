# PROJECT SUMMARY - Face Recognition RBAC API

## 📋 Overview

**Face Recognition RBAC API** adalah aplikasi FastAPI modern untuk sistem **Face Recognition Login** dengan **Role-Based Access Control (RBAC)** yang digunakan untuk manajemen attendance dan data pegawai.

**Status:** ✅ Complete - Ready for Development

---

## 📁 Project Structure

```
fast-rbac/
│
├── 📄 README.md              # Main documentation
├── 📄 SETUP.md               # Detailed setup guide
├── 📄 API_DOCS.md            # Complete API documentation
├── 📄 requirements.txt        # Python dependencies
├── 📄 .env.example           # Environment template
├── 📄 .gitignore             # Git ignore rules
├── 🐳 Dockerfile             # Docker configuration
├── 🐳 docker-compose.yml     # Docker compose services
│
├── app/                      # Main application
│   ├── 📄 __init__.py
│   ├── 📄 main.py            # FastAPI app entry point
│   ├── 📄 config.py          # Configuration settings
│   ├── 📄 database.py        # Database setup & sessions
│   │
│   ├── models/               # SQLAlchemy ORM models
│   │   ├── 📄 __init__.py
│   │   ├── 📄 user.py        # User model
│   │   ├── 📄 role.py        # Role model
│   │   ├── 📄 permission.py  # Permission model
│   │   ├── 📄 pegawai.py     # Employee model
│   │   ├── 📄 absensi.py     # Attendance model
│   │   └── 📄 role_permission.py  # Role-Permission mapping
│   │
│   ├── schemas/              # Pydantic validation schemas
│   │   ├── 📄 __init__.py
│   │   ├── 📄 auth_schema.py      # Auth request/response schemas
│   │   ├── 📄 user_schema.py      # User schemas
│   │   └── 📄 absensi_schema.py   # Attendance schemas
│   │
│   ├── routers/              # API route handlers
│   │   ├── 📄 __init__.py
│   │   ├── 📄 auth_router.py      # Authentication routes
│   │   ├── 📄 absensi_router.py   # Attendance routes
│   │   └── 📄 pegawai_router.py   # Employee routes
│   │
│   ├── core/                 # Core functionality
│   │   ├── 📄 __init__.py
│   │   ├── 📄 security.py         # Password hashing/verification
│   │   ├── 📄 jwt_handler.py      # JWT token operations
│   │   ├── 📄 rbac.py             # RBAC decorators & middleware
│   │   └── 📄 exception_handler.py # Exception handlers
│   │
│   └── utils/                # Utility functions
│       ├── 📄 __init__.py
│       ├── 📄 logger.py           # Logging configuration
│       ├── 📄 response.py         # Response formatting helpers
│       └── 📄 face_recognition.py # Face recognition functions
│
└── scripts/                  # Setup scripts
    ├── 📄 init_db.py        # Database initialization
    └── 📄 create_admin.py   # Create admin user
```

---

## 🎯 Key Features

### 1. Authentication & Security ✅
- **Face Recognition Login** - Menggunakan DeepFace untuk face recognition
- **JWT Tokens** - Secure token-based authentication
- **Password Hashing** - Bcrypt untuk password hashing
- **Token Refresh** - Access & refresh token mechanism

### 2. RBAC (Role-Based Access Control) ✅
- **3 Built-in Roles:** Admin, Kepegawaian (HR), Pegawai (Employee)
- **Flexible Permissions** - Define custom permissions
- **Permission Decorators** - Easy permission checks
  - `@require_permission()` - Single permission
  - `@require_permissions()` - Any of multiple permissions
  - `@require_all_permissions()` - All permissions required
  - `@require_role()` - Specific role required
  - `@require_any_role()` - Any of multiple roles

### 3. Attendance Management ✅
- **Check-in/Check-out** - Record attendance
- **Attendance History** - View personal attendance
- **Attendance Reports** - Summary and filtering
- **Admin View** - See all attendance data

### 4. Employee Management ✅
- **CRUD Operations** - Create, read, update, delete
- **Face Enrollment** - Store face embeddings
- **Employee Directory** - Search & filter employees
- **Soft Delete** - Deactivate instead of hard delete

### 5. Logging & Error Handling ✅
- **Comprehensive Logging** - File & console logs with rotation
- **Exception Handlers** - Consistent error responses
- **Request Validation** - Pydantic validation
- **Error Tracking** - Detailed error messages

### 6. Database ✅
- **PostgreSQL** - Reliable relational database
- **SQLAlchemy ORM** - Type-safe database operations
- **Migrations** - Version control ready
- **Relationships** - Foreign keys & cascading

### 7. API Documentation ✅
- **Swagger UI** - Interactive API docs (`/docs`)
- **ReDoc** - Alternative documentation (`/redoc`)
- **OpenAPI** - Standard API specification

---

## 🔒 RBAC Structure

### Roles & Permissions Matrix

| Role | Users | Pegawai | Absensi |
|------|-------|---------|---------|
| **admin** | ✅ CRUD | ✅ CRUD | ✅ CRUD |
| **kepegawaian** | ✅ Read | ✅ CRUD | ✅ Read |
| **pegawai** | ✅ Read own | - | ✅ Read own, Write |

### Default Permissions

```
user:read          - Read user data
user:write         - Create/update user
user:delete        - Delete user
pegawai:read       - Read employee data
pegawai:write      - Create/update employee
pegawai:delete     - Delete employee
absensi:read       - Read attendance
absensi:write      - Create attendance
absensi:delete     - Delete attendance
role:read          - Read role data
role:write         - Create/update role
role:delete        - Delete role
```

---

## 🗄️ Database Schema

### Tables

1. **users** - User accounts for login
2. **pegawai** - Employee data including face embeddings
3. **roles** - Role definitions
4. **permissions** - Permission definitions
5. **role_permissions** - Role-permission mappings
6. **absensi** - Attendance records

### Key Fields

**Pegawai:**
- `face_embedding` - Binary stored face embedding
- `face_encoding_version` - Encoding algorithm version
- `nip` - Unique employee ID

**Users:**
- `id_pegawai` - Foreign key to employee
- `password` - Hashed password (bcrypt)
- `role_id` - Foreign key to role
- `is_verified` - Email/face verification status

**Absensi:**
- `id_pegawai` - Employee reference
- `tanggal` - Timestamp
- `ket` - Type (checkin/checkout)
- `ipaddress` - Device IP
- `uid` - Device unique ID

---

## 🚀 Quick Start

### 1. Setup Environment
```bash
git clone <repo>
cd fast-rbac
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/macOS
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Database
```bash
# Copy template
cp .env.example .env

# Edit .env with your database config
# DATABASE_URL=postgresql://user:pass@localhost:5432/db
```

### 4. Initialize Database
```bash
python scripts/init_db.py
python scripts/create_admin.py
```

### 5. Run Application
```bash
uvicorn app.main:app --reload
```

API running at: **http://localhost:8000**
- Docs: http://localhost:8000/docs
- Admin: admin / admin123

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| **README.md** | Main project overview & features |
| **SETUP.md** | Detailed installation & configuration guide |
| **API_DOCS.md** | Complete API endpoint documentation |
| **.env.example** | Environment variables template |

---

## 🛠️ Technology Stack

### Backend
- **FastAPI** (0.104.1) - Modern async web framework
- **Uvicorn** (0.24.0) - ASGI server
- **SQLAlchemy** (2.0.23) - ORM
- **Pydantic** (2.5.0) - Data validation

### Database
- **PostgreSQL** (12+) - Relational database
- **psycopg2** (2.9.9) - PostgreSQL adapter

### Security
- **python-jose** (3.3.0) - JWT handling
- **passlib** (1.7.4) - Password hashing
- **bcrypt** - Password hashing backend

### Face Recognition
- **DeepFace** (0.0.75) - Face recognition library
- **Pillow** (10.1.0) - Image processing
- **NumPy** (1.26.2) - Numerical computing
- **TensorFlow** - Deep learning (required by DeepFace)

### Utilities
- **python-multipart** - Form data handling
- **python-dotenv** - Environment variables
- **CORS** - Cross-origin requests

---

## 🐳 Docker Support

### Run with Docker

```bash
# Build image
docker build -t face-rbac-api .

# Run with compose
docker-compose up -d

# Access
# API: http://localhost:8000
# PgAdmin: http://localhost:5050
```

### Services in docker-compose
- **api** - FastAPI application
- **postgres** - PostgreSQL database
- **pgadmin** - Database UI

---

## 📊 API Endpoints Summary

### Authentication
- `POST /api/v1/auth/login-face` - Face recognition login
- `POST /api/v1/auth/change-password` - Change password
- `POST /api/v1/auth/verify-token` - Verify token

### Attendance
- `POST /api/v1/absensi/checkin` - Record check-in/out
- `GET /api/v1/absensi/me` - Get my attendance
- `GET /api/v1/absensi/` - Get all attendance (admin)
- `GET /api/v1/absensi/summary` - Get attendance summary

### Employees
- `GET /api/v1/pegawai/` - List employees
- `GET /api/v1/pegawai/{id}` - Get employee detail
- `POST /api/v1/pegawai/` - Create employee
- `PUT /api/v1/pegawai/{id}` - Update employee
- `DELETE /api/v1/pegawai/{id}` - Deactivate employee

---

## ⚙️ Configuration

### .env Variables

**Essential:**
```env
DATABASE_URL=postgresql://user:pass@localhost:5432/db
SECRET_KEY=your-secret-key
```

**Optional:**
```env
DEBUG=False
HOST=0.0.0.0
PORT=8000
FACE_MODEL=Facenet512
FACE_THRESHOLD=0.3
LOG_LEVEL=INFO
```

---

## 🧪 Testing Endpoints

### With curl
```bash
# Health check
curl http://localhost:8000/health

# Login
curl -X POST http://localhost:8000/api/v1/auth/login-face \
  -H "Content-Type: application/json" \
  -d '{"image_base64":"..."}'

# Check-in
curl -X POST http://localhost:8000/api/v1/absensi/checkin \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"ket":"checkin"}'
```

### With Swagger UI
1. Go to http://localhost:8000/docs
2. Click "Authorize" and enter token
3. Try out endpoints directly

---

## 📝 Default Credentials

After running `scripts/create_admin.py`:

```
Username: admin
Password: admin123
```

⚠️ **Change immediately in production!**

---

## 🔄 Development Workflow

### 1. Add New Endpoint
1. Create schema in `schemas/`
2. Create route in `routers/`
3. Add route to `main.py`
4. Test with Swagger UI

### 2. Add New Permission
1. Add to database via `init_db.py`
2. Use `@require_permission("new:permission")`
3. Assign to roles in database

### 3. Add New Model
1. Create in `models/`
2. Update `models/__init__.py`
3. Run `init_db()` to create table
4. Create CRUD routes

---

## 🚨 Production Checklist

- [ ] Change `SECRET_KEY` in .env
- [ ] Set `DEBUG=False`
- [ ] Use strong database password
- [ ] Enable HTTPS/TLS
- [ ] Setup proper CORS origins
- [ ] Configure logging to persistent storage
- [ ] Setup database backups
- [ ] Use Gunicorn + Nginx
- [ ] Implement rate limiting
- [ ] Monitor application health
- [ ] Setup error tracking (Sentry)
- [ ] Security audit

---

## 📖 Additional Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [SQLAlchemy Docs](https://docs.sqlalchemy.org/)
- [DeepFace Repository](https://github.com/serengp/deepface)
- [JWT Introduction](https://jwt.io/)
- [PostgreSQL Docs](https://www.postgresql.org/docs/)

---

## 🆘 Troubleshooting

### Database Connection Error
```bash
# Verify PostgreSQL running
psql -U user -d database_name

# Check connection string in .env
DATABASE_URL=postgresql://user:pass@host:5432/db
```

### Face Recognition Not Working
```bash
# Install DeepFace
pip install deepface

# Verify models downloaded
python -c "from deepface import DeepFace; DeepFace.build_model('Facenet512')"
```

### Port 8000 Already in Use
```bash
# Change port or kill process
uvicorn app.main:app --port 8001
```

---

## 📞 Support

- **Documentation:** See README.md, SETUP.md, API_DOCS.md
- **Issues:** Check GitHub issues
- **Email:** support@example.com

---

## 📄 License

MIT License - See LICENSE file

---

## 👨‍💻 Author

Created with ❤️ using **FastAPI**

---

## ✨ Summary

✅ Complete clean code architecture
✅ Full RBAC implementation
✅ Face recognition authentication
✅ Comprehensive logging
✅ Exception handling
✅ API documentation
✅ Docker support
✅ Production ready

**Status:** Ready for Development & Deployment 🚀

