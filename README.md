# Face Recognition RBAC API

FastAPI application dengan Face Recognition dan Role-Based Access Control (RBAC) untuk sistem attendance dan manajemen pegawai.

## Fitur

- **Face Recognition**: Login dan attendance menggunakan face recognition dengan DeepFace
- **RBAC (Role-Based Access Control)**: Sistem permission berbasis role
- **JWT Authentication**: Token-based authentication dengan JWT
- **Attendance Management**: Sistem check-in/check-out attendance
- **Employee Management**: CRUD untuk data pegawai
- **Comprehensive Logging**: Logging untuk debugging dan monitoring
- **Exception Handling**: Error handling yang konsisten

## Struktur Project

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # Main FastAPI application
│   ├── config.py               # Configuration settings
│   ├── database.py             # Database setup
│   │
│   ├── models/                 # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── user.py             # User model
│   │   ├── role.py             # Role model
│   │   ├── permission.py       # Permission model
│   │   ├── pegawai.py          # Employee model
│   │   ├── absensi.py          # Attendance model
│   │   └── role_permission.py  # Role-Permission mapping
│   │
│   ├── schemas/                # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── auth_schema.py      # Auth schemas
│   │   ├── user_schema.py      # User schemas
│   │   └── absensi_schema.py   # Attendance schemas
│   │
│   ├── routers/                # API routes
│   │   ├── __init__.py
│   │   ├── auth_router.py      # Authentication routes
│   │   ├── absensi_router.py   # Attendance routes
│   │   └── pegawai_router.py   # Employee routes
│   │
│   ├── core/                   # Core functionality
│   │   ├── __init__.py
│   │   ├── security.py         # Password hashing & verification
│   │   ├── jwt_handler.py      # JWT token creation/validation
│   │   ├── rbac.py             # RBAC decorators & middleware
│   │   └── exception_handler.py # Exception handlers
│   │
│   └── utils/                  # Utility functions
│       ├── __init__.py
│       ├── logger.py           # Logging setup
│       ├── response.py         # Response formatting
│       └── face_recognition.py # Face recognition utilities
│
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables example
└── README.md                  # This file
```

## Setup & Installation

### 1. Prerequisites

- Python 3.9+
- PostgreSQL 12+
- Git

### 2. Clone Project

```bash
git clone <repository-url>
cd fast-rbac
```

### 3. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

```bash
# Copy .env.example ke .env
cp .env.example .env

# Edit .env dengan konfigurasi database Anda
```

Contoh `.env`:
```
DATABASE_URL=postgresql://user:password@localhost:5432/attendance_db
SECRET_KEY=your-secret-key-here
FACE_THRESHOLD=0.3
```

### 6. Initialize Database

```bash
# Membuat tables
python -c "from app.database import init_db; init_db()"

# Atau jalankan script ini untuk setup awal
python scripts/init_db.py
```

### 7. Run Application

```bash
# Development
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Aplikasi akan tersedia di: http://localhost:8000

## API Documentation

### 1. Authentication Endpoints

#### Login dengan Face Recognition
```
POST /api/v1/auth/login-face
Content-Type: application/json

{
  "image_base64": "iVBORw0KGgoAAAANSUhEUgAA..."
}

Response:
{
  "success": true,
  "message": "Login successful",
  "data": {
    "access_token": "eyJhbGc...",
    "token_type": "bearer",
    "user": {
      "id_user": 1,
      "username": "john_doe",
      "id_pegawai": 1,
      "nama_lengkap": "John Doe",
      "role": "pegawai"
    }
  }
}
```

#### Change Password
```
POST /api/v1/auth/change-password
Authorization: Bearer <token>
Content-Type: application/json

{
  "old_password": "old123",
  "new_password": "new456",
  "confirm_password": "new456"
}
```

#### Verify Token
```
POST /api/v1/auth/verify-token
Authorization: Bearer <token>

Response:
{
  "success": true,
  "message": "Token is valid",
  "data": {
    "user_id": 1,
    "username": "john_doe",
    "role": "pegawai",
    "permissions": ["absensi:read", "absensi:write"]
  }
}
```

### 2. Attendance Endpoints

#### Check-in
```
POST /api/v1/absensi/checkin
Authorization: Bearer <token>
Content-Type: application/json

{
  "ket": "checkin",
  "uid": "device_001",
  "ipaddress": "192.168.1.10",
  "id_lokasi": 1
}
```

#### Get My Attendance
```
GET /api/v1/absensi/me?page=1&limit=10
Authorization: Bearer <token>

Query parameters:
- page: Page number (default: 1)
- limit: Records per page (default: 10)
- tanggal_mulai: Start date (ISO format)
- tanggal_akhir: End date (ISO format)
```

#### Get All Attendance (Admin/Kepegawaian)
```
GET /api/v1/absensi/?page=1&limit=10
Authorization: Bearer <token>

Query parameters:
- page: Page number (default: 1)
- limit: Records per page (default: 10)
- id_pegawai: Filter by employee
- tanggal_mulai: Start date
- tanggal_akhir: End date
```

#### Get Attendance Summary
```
GET /api/v1/absensi/summary?tahun=2024&bulan=1
Authorization: Bearer <token>
```

### 3. Employee Endpoints

#### Get All Employees
```
GET /api/v1/pegawai/?page=1&limit=10
Authorization: Bearer <token>

Query parameters:
- page: Page number (default: 1)
- limit: Records per page (default: 10)
- nama: Filter by name
- nip: Filter by employee ID
- divisi: Filter by division
- is_active: Filter by active status
```

#### Get Employee Detail
```
GET /api/v1/pegawai/{id_pegawai}
Authorization: Bearer <token>
```

#### Create Employee
```
POST /api/v1/pegawai/
Authorization: Bearer <token>
Content-Type: application/json

{
  "nama_lengkap": "John Doe",
  "email": "john@example.com",
  "phone": "08123456789",
  "nip": "2024001",
  "divisi": "IT",
  "jabatan": "Developer"
}
```

#### Update Employee
```
PUT /api/v1/pegawai/{id_pegawai}
Authorization: Bearer <token>
Content-Type: application/json

{
  "nama_lengkap": "John Updated",
  "divisi": "IT Management"
}
```

#### Delete Employee (Soft Delete)
```
DELETE /api/v1/pegawai/{id_pegawai}
Authorization: Bearer <token>
```

## RBAC (Role-Based Access Control)

### Roles & Permissions

#### Admin
- Semua akses
- Permissions: `*:*`

#### Kepegawaian (HR)
- Kelola data pegawai
- Lihat semua attendance
- Permissions: `pegawai:read`, `pegawai:write`, `absensi:read`

#### Pegawai (Employee)
- Check-in/Check-out
- Lihat attendance pribadi
- Permissions: `absensi:read`, `absensi:write`

### Decorator Usage

```python
from app.core.rbac import require_permission, require_role, is_admin

# Require specific permission
@app.post("/api/endpoint")
def endpoint(payload = Depends(require_permission("absensi:write"))):
    pass

# Require specific role
@app.get("/api/admin-only")
def admin_endpoint(payload = Depends(require_role("admin"))):
    pass

# Require any of roles
@app.get("/api/managers")
def manager_endpoint(payload = Depends(require_any_role(["admin", "kepegawaian"]))):
    pass

# Check role in function
@app.get("/api/flexible")
def flexible_endpoint(payload = Depends(require_permission("report:read"))):
    if is_admin(payload):
        # Show all data
    else:
        # Show limited data
```

## Face Recognition Setup

### Extract Face Embedding

```python
from app.utils.face_recognition import extract_embedding, match_face_embedding, store_face_embedding

# Extract embedding dari image base64
embedding = extract_embedding(image_base64)

# Match dengan database
pegawai = match_face_embedding(embedding, db)

# Store embedding untuk pegawai
store_face_embedding(image_base64, pegawai_id, db)
```

### Supported Models

- `Facenet512` (recommended, default)
- `Facenet`
- `VGGFace`
- `OpenFace`
- `DeepFace`
- `ArcFace`

## Database Schema

### Users Table
- `id_user`: Primary key
- `id_pegawai`: Foreign key (Pegawai)
- `username`: Unique username
- `password`: Hashed password
- `role_id`: Foreign key (Role)
- `is_active`: Account status
- `is_verified`: Email verification status
- `last_login`: Last login timestamp
- `created_at`, `updated_at`: Timestamps

### Pegawai Table
- `id_pegawai`: Primary key
- `nama_lengkap`: Full name
- `email`: Email address
- `phone`: Phone number
- `nip`: Employee ID (unique)
- `divisi`: Division
- `jabatan`: Position
- `face_embedding`: Stored face embedding (binary)
- `face_encoding_version`: Encoding version
- `is_active`: Active status
- `created_at`, `updated_at`: Timestamps

### Roles Table
- `id`: Primary key
- `name`: Role name (unique)
- `description`: Role description
- `is_active`: Active status
- `created_at`, `updated_at`: Timestamps

### Permissions Table
- `id`: Primary key
- `permission_name`: Permission name (unique)
- `description`: Permission description
- `is_active`: Active status
- `created_at`, `updated_at`: Timestamps

### RolePermissions Table
- `id`: Primary key
- `role_id`: Foreign key (Role)
- `permission_id`: Foreign key (Permission)
- `created_at`: Timestamp

### Absensi Table
- `id_absensi`: Primary key
- `id_pegawai`: Foreign key (Pegawai)
- `tanggal`: Attendance date/time
- `ket`: Check-in/Check-out type
- `uid`: Device UID
- `ipaddress`: Device IP address
- `id_lokasi`: Location ID
- `created_at`: Timestamp

## Logging

Logs tersimpan di folder `logs/` dengan format:
- Console: INFO level
- File: DEBUG level
- Daily rotation: max 10 backup files per file

Log files:
```
logs/
├── 2024-01-15.log
├── 2024-01-16.log
└── 2024-01-17.log
```

## Testing

### Test API dengan curl

```bash
# Get API health
curl http://localhost:8000/health

# Login face recognition
curl -X POST http://localhost:8000/api/v1/auth/login-face \
  -H "Content-Type: application/json" \
  -d '{"image_base64":"..."}'

# Get attendance (with token)
curl -X GET "http://localhost:8000/api/v1/absensi/me" \
  -H "Authorization: Bearer <token>"
```

### Test dengan Postman

1. Buka Postman
2. Import koleksi dari `postman_collection.json`
3. Set environment variables (token, host, etc)
4. Run requests

## Troubleshooting

### "Face not recognized"
- Pastikan image jelas dan wajah terlihat
- Cek threshold di `.env` (default: 0.3)
- Pastikan face embedding sudah disimpan untuk pegawai

### "Permission denied"
- Cek role dan permissions di database
- Verify token validity
- Cek scope yang diperlukan

### "Database connection error"
- Verify PostgreSQL running
- Check DATABASE_URL di .env
- Verify credentials

### "DeepFace not installed"
- Run: `pip install deepface`
- Atau install ulang requirements: `pip install -r requirements.txt`

## Performance Optimization

### Untuk Production:

1. **Use WSGI Server**
   ```bash
   gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
   ```

2. **Database Connection Pool**
   - Sudah dikonfigurasi di `database.py`
   - Adjust `pool_size` sesuai kebutuhan

3. **Caching**
   - Implement Redis untuk caching permissions
   - Cache face embeddings

4. **Load Balancing**
   - Gunakan Nginx/HAProxy

## Security Best Practices

- [ ] Change SECRET_KEY di production
- [ ] Use HTTPS/TLS
- [ ] Set DEBUG=False di production
- [ ] Implement rate limiting
- [ ] Use environment variables untuk semua secrets
- [ ] Regular security updates
- [ ] Implement request validation
- [ ] Use CORS dengan origin yang specific

## Contributing

1. Fork repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support, email support@example.com or open an issue in the repository.

---

**Dibuat dengan ❤️ menggunakan FastAPI**
