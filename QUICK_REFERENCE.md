# QUICK REFERENCE GUIDE

## 🚀 5-Minute Quick Start

```bash
# 1. Setup
git clone <repo>
cd fast-rbac
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure (edit .env with your database)
cp .env.example .env

# 3. Initialize
python scripts/init_db.py
python scripts/create_admin.py

# 4. Run
uvicorn app.main:app --reload

# 5. Open browser
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
# Admin: admin / admin123
```

---

## 📋 Common Commands

```bash
# Start server (development)
uvicorn app.main:app --reload

# Start server (production)
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app

# Initialize database
python scripts/init_db.py

# Create admin user
python scripts/create_admin.py

# Format code
black app/

# Lint code
flake8 app/

# Type checking
mypy app/

# Run tests
pytest

# Docker commands
docker-compose up -d
docker-compose down
docker-compose logs -f
```

---

## 🔑 Default Credentials

```
Username: admin
Password: admin123
```
⚠️ Change immediately!

---

## 📊 Role & Permission Quick Reference

### Roles
| Role | Description |
|------|-------------|
| **admin** | Full system access |
| **kepegawaian** | HR staff - manage employees & view attendance |
| **pegawai** | Regular employee - check-in & view own data |

### Default Permissions
```
user:read/write/delete
pegawai:read/write/delete
absensi:read/write/delete
role:read/write/delete
```

---

## 🔌 API Endpoints Quick Reference

### Health & Info
```
GET /health                              # Health check
GET /                                    # Root info
GET /docs                                # Swagger UI
GET /redoc                               # ReDoc
```

### Authentication (No Auth Required)
```
POST /api/v1/auth/login-face            # Login with face
```

### Authentication (Auth Required)
```
POST /api/v1/auth/change-password       # Change password
POST /api/v1/auth/verify-token          # Verify token
```

### Attendance
```
POST /api/v1/absensi/checkin            # Check-in
GET  /api/v1/absensi/me                 # My attendance
GET  /api/v1/absensi/                   # All attendance (admin)
GET  /api/v1/absensi/summary            # Summary
```

### Employees
```
GET  /api/v1/pegawai/                   # List employees
GET  /api/v1/pegawai/{id}               # Get employee
POST /api/v1/pegawai/                   # Create employee
PUT  /api/v1/pegawai/{id}               # Update employee
DELETE /api/v1/pegawai/{id}             # Delete employee
```

---

## 📝 Using Decorators

### Single Permission
```python
@router.post("/protected")
def endpoint(payload = Depends(require_permission("absensi:write"))):
    pass
```

### Any of Multiple Permissions
```python
@router.post("/flexible")
def endpoint(payload = Depends(require_permissions(["absensi:write", "pegawai:write"]))):
    pass
```

### All Permissions Required
```python
@router.post("/strict")
def endpoint(payload = Depends(require_all_permissions(["absensi:read", "absensi:write"]))):
    pass
```

### Specific Role
```python
@router.post("/admin-only")
def endpoint(payload = Depends(require_role("admin"))):
    pass
```

### Any of Multiple Roles
```python
@router.post("/staff")
def endpoint(payload = Depends(require_any_role(["admin", "kepegawaian"]))):
    pass
```

---

## 🗂️ Project Structure Quick Overview

```
app/
├── main.py              ← Start here
├── config.py            ← Settings
├── database.py          ← DB setup
├── models/              ← Data models
├── schemas/             ← Validation
├── routers/             ← API endpoints
├── core/                ← Security & RBAC
└── utils/               ← Helpers
```

---

## 🔍 Common Tasks

### Add New Endpoint
1. Create schema in `schemas/`
2. Create route in `routers/`
3. Add to `main.py`: `app.include_router(...)`

### Add New Permission
1. Add to database
2. Use `@require_permission("new:perm")`

### Add New Role
1. Add to database
2. Use `@require_role("newrole")`

### Change Face Threshold
Edit `.env`:
```env
FACE_THRESHOLD=0.5  # Increase threshold (more strict)
```

### Enable Debug Mode
Edit `.env`:
```env
DEBUG=True
```

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Database connection failed | Check DATABASE_URL in .env |
| Port 8000 in use | Change PORT in .env or use `--port 8001` |
| Face recognition slow | First run downloads models (~2GB) |
| Permission denied error | Check role & permissions in database |
| Token invalid | Token expired, re-login |
| DeepFace not found | `pip install deepface` |

---

## 📚 Key Files to Know

| File | Purpose |
|------|---------|
| `app/main.py` | App entry point |
| `app/config.py` | Configuration |
| `app/database.py` | Database setup |
| `app/core/rbac.py` | RBAC decorators |
| `app/core/jwt_handler.py` | JWT tokens |
| `app/routers/` | API endpoints |
| `app/utils/` | Helper functions |
| `.env` | Environment variables |

---

## 💾 Database Connection String Examples

### PostgreSQL (Local)
```
postgresql://user:password@localhost:5432/attendance_db
```

### PostgreSQL (Docker)
```
postgresql://sultan:password@postgres:5432/attendance_db
```

### PostgreSQL (Remote)
```
postgresql://user:password@example.com:5432/db
```

---

## 🧪 Quick Test Examples

### Test Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login-face \
  -H "Content-Type: application/json" \
  -d '{"image_base64":"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="}'
```

### Test Check-in
```bash
curl -X POST http://localhost:8000/api/v1/absensi/checkin \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"ket":"checkin"}'
```

### Test Permission
```bash
curl http://localhost:8000/api/v1/absensi/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 📖 Documentation Files

| File | Content |
|------|---------|
| README.md | Overview & features |
| SETUP.md | Installation guide |
| API_DOCS.md | Complete API docs |
| PROJECT_SUMMARY.md | Project overview |
| IMPLEMENTATION_CHECKLIST.md | Implementation status |

---

## 🔐 Security Checklist

- [ ] Change `SECRET_KEY`
- [ ] Change admin password
- [ ] Set `DEBUG=False`
- [ ] Use strong database password
- [ ] Setup HTTPS/TLS
- [ ] Configure CORS origins
- [ ] Setup backups
- [ ] Monitor logs

---

## 📞 When You Get Stuck

1. **Check documentation:**
   - README.md (general)
   - SETUP.md (setup issues)
   - API_DOCS.md (API issues)

2. **Check logs:**
   ```bash
   tail -f logs/2024-01-15.log
   ```

3. **Check database:**
   ```bash
   psql -U user -d database -c "SELECT * FROM users;"
   ```

4. **Check running processes:**
   ```bash
   ps aux | grep uvicorn
   ```

---

## ⚡ Performance Tips

1. **Use pagination** - Always use page/limit
2. **Index frequently searched columns** - Add database indexes
3. **Cache face embeddings** - Store in memory
4. **Use connection pooling** - Already configured
5. **Monitor query performance** - Enable query logging

---

## 🚀 Deployment Tips

### Local Development
```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Production (Minimal)
```bash
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
```

### Production (With Nginx)
See SETUP.md for Nginx configuration

### Production (With Docker)
```bash
docker build -t api .
docker run -p 8000:8000 -e DATABASE_URL=... api
```

---

## 💡 Pro Tips

1. **Use Swagger UI** - Go to /docs for interactive testing
2. **Copy TOKEN** - Save token for testing multiple endpoints
3. **Check logs** - Always check logs for detailed errors
4. **Use .env** - Never commit secrets to git
5. **Test locally** - Always test locally before deployment
6. **Use git** - Commit early and often
7. **Document changes** - Keep CHANGELOG.md updated
8. **Monitor performance** - Use database query logs

---

## 📞 Support Resources

- **FastAPI**: https://fastapi.tiangolo.com/
- **PostgreSQL**: https://www.postgresql.org/docs/
- **SQLAlchemy**: https://docs.sqlalchemy.org/
- **DeepFace**: https://github.com/serengp/deepface
- **JWT**: https://jwt.io/

---

**Last Updated:** 2024
**Version:** 1.0.0
**Status:** Ready ✅

