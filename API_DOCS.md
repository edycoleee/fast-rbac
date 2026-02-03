# API Documentation

Dokumentasi lengkap untuk semua endpoints dalam Face Recognition RBAC API.

## Base URL

```
Development: http://localhost:8000/api/v1
Production: https://api.example.com/api/v1
```

## Authentication

Semua endpoint (kecuali login) memerlukan JWT Bearer token di header:

```
Authorization: Bearer <access_token>
```

---

## Authentication Endpoints

### 1. Login with Face Recognition

**Endpoint:** `POST /auth/login-face`

**Request:**
```json
{
  "image_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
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

**Error Response (401 Unauthorized):**
```json
{
  "success": false,
  "message": "Face not recognized",
  "data": {}
}
```

**Notes:**
- Image harus berupa foto wajah yang jelas
- Support format: JPG, PNG, GIF, BMP
- Size maksimal: 10 MB (configurable)

---

### 2. Change Password

**Endpoint:** `POST /auth/change-password`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request:**
```json
{
  "old_password": "old_password_123",
  "new_password": "new_password_456",
  "confirm_password": "new_password_456"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Password changed successfully",
  "data": {}
}
```

**Validation Errors:**
```json
{
  "success": false,
  "message": "Validation error",
  "data": {
    "errors": [
      {
        "field": "new_password",
        "message": "ensure this value has at least 6 characters",
        "type": "value_error.any_str.min_length"
      }
    ]
  }
}
```

---

### 3. Verify Token

**Endpoint:** `POST /auth/verify-token`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Token is valid",
  "data": {
    "user_id": 1,
    "username": "john_doe",
    "role": "pegawai",
    "permissions": [
      "absensi:read",
      "absensi:write"
    ]
  }
}
```

---

## Attendance Endpoints

### 1. Check-in/Check-out

**Endpoint:** `POST /absensi/checkin`

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request:**
```json
{
  "ket": "checkin",
  "uid": "device_001",
  "ipaddress": "192.168.1.10",
  "id_lokasi": 1
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Check-in recorded successfully",
  "data": {
    "id_absensi": 42,
    "tanggal": "2024-01-15T08:30:00",
    "ket": "checkin"
  }
}
```

**Required Permission:** `absensi:write`

**Field Descriptions:**
- `ket`: "checkin" atau "checkout"
- `uid`: Device unique identifier (optional)
- `ipaddress`: IP address of device (optional)
- `id_lokasi`: Location/office ID (optional)

---

### 2. Get My Attendance

**Endpoint:** `GET /absensi/me`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
```
page=1&limit=10&tanggal_mulai=2024-01-01&tanggal_akhir=2024-01-31
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Attendance records retrieved",
  "data": [
    {
      "id_absensi": 42,
      "tanggal": "2024-01-15T08:30:00",
      "ket": "checkin",
      "uid": "device_001",
      "ipaddress": "192.168.1.10",
      "id_lokasi": 1
    },
    {
      "id_absensi": 43,
      "tanggal": "2024-01-15T17:00:00",
      "ket": "checkout",
      "uid": "device_001",
      "ipaddress": "192.168.1.10",
      "id_lokasi": 1
    }
  ],
  "meta": {
    "page": 1,
    "limit": 10,
    "total": 2,
    "total_pages": 1
  }
}
```

**Required Permission:** `absensi:read`

**Query Parameter Details:**
- `page`: Page number (default: 1, min: 1)
- `limit`: Records per page (default: 10, max: 100)
- `tanggal_mulai`: Filter start date (ISO format)
- `tanggal_akhir`: Filter end date (ISO format)

---

### 3. Get All Attendance (Admin/Kepegawaian)

**Endpoint:** `GET /absensi/`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
```
page=1&limit=10&id_pegawai=5&tanggal_mulai=2024-01-01
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "All attendance records retrieved",
  "data": [
    {
      "id_absensi": 42,
      "id_pegawai": 5,
      "nama_lengkap": "John Doe",
      "nip": "2024001",
      "tanggal": "2024-01-15T08:30:00",
      "ket": "checkin",
      "uid": "device_001",
      "ipaddress": "192.168.1.10",
      "id_lokasi": 1
    }
  ],
  "meta": {
    "page": 1,
    "limit": 10,
    "total": 50,
    "total_pages": 5
  }
}
```

**Required Permission:** `absensi:read`

**Access Restrictions:**
- Admin: Full access
- Kepegawaian: Full access
- Pegawai: Blocked (403 Forbidden)

---

### 4. Get Attendance Summary

**Endpoint:** `GET /absensi/summary`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
```
tahun=2024&bulan=1
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Summary retrieved",
  "data": {
    "total_records": 20,
    "checkins": 10,
    "checkouts": 10
  }
}
```

**Required Permission:** `absensi:read`

---

## Employee Endpoints

### 1. Get All Employees

**Endpoint:** `GET /pegawai/`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
```
page=1&limit=10&nama=John&nip=2024&divisi=IT&is_active=true
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Employees retrieved",
  "data": [
    {
      "id_pegawai": 1,
      "nama_lengkap": "John Doe",
      "email": "john@example.com",
      "nip": "2024001",
      "divisi": "IT",
      "jabatan": "Developer",
      "is_active": true
    }
  ],
  "meta": {
    "page": 1,
    "limit": 10,
    "total": 5,
    "total_pages": 1
  }
}
```

**Required Permission:** `pegawai:read`

**Query Parameters:**
- `page`: Page number
- `limit`: Records per page
- `nama`: Filter by name (partial match)
- `nip`: Filter by employee ID (partial match)
- `divisi`: Filter by division (exact match)
- `is_active`: Filter by active status (true/false)

---

### 2. Get Employee Detail

**Endpoint:** `GET /pegawai/{id_pegawai}`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Path Parameters:**
- `id_pegawai`: Employee ID (required)

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Employee detail retrieved",
  "data": {
    "id_pegawai": 1,
    "nama_lengkap": "John Doe",
    "email": "john@example.com",
    "phone": "08123456789",
    "nip": "2024001",
    "divisi": "IT",
    "jabatan": "Developer",
    "is_active": true,
    "created_at": "2024-01-01T10:00:00",
    "user": {
      "id_user": 1,
      "username": "john_doe",
      "is_active": true,
      "role": "pegawai"
    }
  }
}
```

**Required Permission:** `pegawai:read`

---

### 3. Create Employee

**Endpoint:** `POST /pegawai/`

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request:**
```json
{
  "nama_lengkap": "Jane Smith",
  "email": "jane@example.com",
  "phone": "08987654321",
  "nip": "2024002",
  "divisi": "HR",
  "jabatan": "HR Manager"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Employee created successfully",
  "data": {
    "id_pegawai": 2,
    "nama_lengkap": "Jane Smith",
    "nip": "2024002"
  }
}
```

**Required Permission:** `pegawai:write`

**Validation Rules:**
- `nama_lengkap`: Required, string
- `email`: Required, valid email, unique
- `phone`: Optional, string
- `nip`: Required, unique
- `divisi`: Optional, string
- `jabatan`: Optional, string

---

### 4. Update Employee

**Endpoint:** `PUT /pegawai/{id_pegawai}`

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request:**
```json
{
  "nama_lengkap": "Jane Smith Updated",
  "divisi": "HR Management"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Employee updated successfully",
  "data": {
    "id_pegawai": 2
  }
}
```

**Required Permission:** `pegawai:write`

**Notes:**
- Hanya field yang dikirim yang akan diupdate
- Field lain tetap tidak berubah

---

### 5. Delete Employee (Soft Delete)

**Endpoint:** `DELETE /pegawai/{id_pegawai}`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Employee deactivated successfully",
  "data": {}
}
```

**Required Permission:** Admin role only

**Notes:**
- Ini adalah soft delete (tidak menghapus dari database)
- Employee dan user-nya akan diset is_active=False
- Data tetap tersimpan untuk audit trail

---

## Error Responses

### 400 Bad Request
```json
{
  "success": false,
  "message": "Validation error",
  "data": {
    "errors": [
      {
        "field": "email",
        "message": "invalid email format",
        "type": "value_error.email"
      }
    ]
  }
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid or expired token"
}
```

### 403 Forbidden
```json
{
  "detail": "Permission denied: absensi:read required"
}
```

### 404 Not Found
```json
{
  "detail": "Employee not found"
}
```

### 500 Internal Server Error
```json
{
  "success": false,
  "message": "Internal server error",
  "data": {
    "error": "Database connection failed"
  }
}
```

---

## Rate Limiting

Currently no rate limiting implemented. For production, consider implementing:

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/api/v1/endpoint")
@limiter.limit("5/minute")
def endpoint(request: Request):
    pass
```

---

## Pagination

Responses yang mengembalikan list menggunakan pagination:

```json
{
  "success": true,
  "message": "Data retrieved",
  "data": [...],
  "meta": {
    "page": 1,
    "limit": 10,
    "total": 100,
    "total_pages": 10
  }
}
```

**Calculation:**
- `total_pages = ceil(total / limit)`
- `offset = (page - 1) * limit`

---

## Date/Time Format

Semua dates dan times menggunakan ISO 8601 format:

```
2024-01-15T08:30:00        # Without timezone
2024-01-15T08:30:00Z       # UTC timezone
2024-01-15T08:30:00+07:00  # With timezone offset
```

---

## Common Use Cases

### Use Case 1: Employee Login & Check-in

```bash
# 1. Login dengan face
curl -X POST http://localhost:8000/api/v1/auth/login-face \
  -H "Content-Type: application/json" \
  -d '{"image_base64":"..."}'

# Response: access_token

# 2. Check-in menggunakan token
curl -X POST http://localhost:8000/api/v1/absensi/checkin \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "ket": "checkin",
    "uid": "device_001",
    "ipaddress": "192.168.1.10"
  }'
```

### Use Case 2: HR View All Attendance

```bash
# Get all attendance for specific month
curl -X GET "http://localhost:8000/api/v1/absensi/?page=1&limit=20&tanggal_mulai=2024-01-01&tanggal_akhir=2024-01-31" \
  -H "Authorization: Bearer <hr_token>"
```

### Use Case 3: Admin Create New Employee

```bash
# 1. Create pegawai
curl -X POST http://localhost:8000/api/v1/pegawai/ \
  -H "Authorization: Bearer <admin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "nama_lengkap": "New Employee",
    "email": "new@example.com",
    "nip": "2024099",
    "divisi": "IT"
  }'

# Response: id_pegawai

# 2. Store face embedding
# Use /auth/store-face endpoint (to be created)
```

---

## Webhooks (Future)

Planned webhook support for:
- Attendance events
- Employee lifecycle
- Permission changes

---

## Versioning

Current API version: **v1**

Future versions will be available at:
- `/api/v2/`
- `/api/v3/`

---

## Support

For API support:
- Email: api-support@example.com
- Documentation: https://api.example.com/docs
- GitHub Issues: https://github.com/yourusername/fast-rbac/issues

