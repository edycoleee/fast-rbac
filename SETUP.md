# Setup Guide - Face Recognition RBAC API

Panduan lengkap untuk setup dan menjalankan Face Recognition RBAC API.

## Quick Start (5 Menit)

### 1. Persiapan Awal

```bash
# Clone repository
git clone <repo-url>
cd fast-rbac

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Setup Database (PostgreSQL)

**Option A: Gunakan Docker**

```bash
docker-compose up -d postgres pgadmin
```

Akses PgAdmin di: http://localhost:5050
- Email: admin@example.com
- Password: admin

**Option B: Install PostgreSQL Manually**

```bash
# Ubuntu
sudo apt-get install postgresql postgresql-contrib

# macOS
brew install postgresql

# Windows
# Download dari https://www.postgresql.org/download/windows/
```

### 4. Configure Environment Variables

```bash
# Copy template
cp .env.example .env

# Edit .env
nano .env
```

Minimal configuration:
```env
DATABASE_URL=postgresql://sultan:password@localhost:5432/attendance_db
SECRET_KEY=your-super-secret-key-here-change-in-production
DEBUG=False
```

### 5. Initialize Database

```bash
# Create tables dan default roles/permissions
python scripts/init_db.py

# Create admin user
python scripts/create_admin.py
```

Default admin credentials:
- Username: `admin`
- Password: `admin123`

⚠️ **Change password immediately in production!**

### 6. Run Application

```bash
# Development (with auto-reload)
uvicorn app.main:app --reload

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Aplikasi running di: http://localhost:8000

**API Documentation:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## Detailed Setup Guide

### Database Setup

#### PostgreSQL Connection

1. **Create Database**
```sql
CREATE DATABASE attendance_db;
CREATE USER sultan WITH PASSWORD 'your_password';
ALTER ROLE sultan SET client_encoding TO 'utf8';
ALTER ROLE sultan SET default_transaction_isolation TO 'read committed';
ALTER ROLE sultan SET default_transaction_deferrable TO on;
ALTER ROLE sultan SET default_time_zone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE attendance_db TO sultan;
```

2. **Verify Connection**
```bash
psql -U sultan -d attendance_db -h localhost
```

#### Initialize with Docker

```bash
# Start PostgreSQL container
docker-compose up -d postgres

# Wait for container to be healthy
docker ps

# Initialize database
python scripts/init_db.py
```

### Virtual Environment Setup

```bash
# Create venv
python -m venv venv

# Activate
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Check Python
python --version
pip --version

# Deactivate (when done)
deactivate
```

### Dependencies Installation

```bash
# Install from requirements
pip install -r requirements.txt

# Or individual packages
pip install fastapi==0.104.1
pip install uvicorn[standard]==0.24.0
pip install sqlalchemy==2.0.23
pip install psycopg2-binary==2.9.9
```

### Face Recognition Setup

DeepFace library required untuk face recognition:

```bash
# Install
pip install deepface

# First run akan download pretrained models (~1-2 GB)
# Models saved di ~/.deepface/ directory
```

**Models yang tersedia:**
- `Facenet512` (recommended, 128 dimensions)
- `Facenet` (128 dimensions)
- `VGGFace` (4096 dimensions)
- `ArcFace` (512 dimensions)
- `OpenFace` (128 dimensions)
- `DeepFace` (4096 dimensions)

### Environment Variables Reference

```env
# API Configuration
DEBUG=False                          # Enable debug mode
HOST=0.0.0.0                        # Server host
PORT=8000                           # Server port

# Database
DATABASE_URL=postgresql://user:pass@host:5432/db

# JWT
SECRET_KEY=your-secret-key          # Change in production!
ALGORITHM=HS256                     # JWT algorithm
ACCESS_TOKEN_EXPIRE_MINUTES=60      # Token expiration
REFRESH_TOKEN_EXPIRE_DAYS=7         # Refresh token expiration

# Face Recognition
FACE_MODEL=Facenet512               # Model to use
FACE_THRESHOLD=0.3                  # Matching threshold (0-1)
MAX_IMAGE_SIZE_MB=10                # Max image size

# Logging
LOG_LEVEL=INFO                      # Log level (DEBUG, INFO, WARNING, ERROR)
```

---

## Development Setup

### Install Dev Dependencies

```bash
pip install pytest pytest-cov  # Testing
pip install black flake8       # Code formatting & linting
pip install mypy               # Type checking
```

### Code Formatting

```bash
# Format code
black app/

# Check style
flake8 app/

# Type checking
mypy app/
```

### Running Tests

```bash
pytest
pytest --cov=app  # With coverage
pytest -v         # Verbose
```

### Pre-commit Hooks

```bash
pip install pre-commit

# Create .pre-commit-config.yaml
pre-commit install

# Run manually
pre-commit run --all-files
```

---

## Docker Setup

### Build & Run with Docker

```bash
# Build image
docker build -t face-rbac-api .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://user:pass@postgres:5432/db \
  -e SECRET_KEY=your-secret \
  --name face-rbac \
  face-rbac-api

# Stop container
docker stop face-rbac
docker rm face-rbac
```

### Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

### Services in docker-compose:
- **api**: FastAPI application
- **postgres**: PostgreSQL database
- **pgadmin**: pgAdmin (database UI)

### Environment File for Docker

Create `.env` file:
```env
POSTGRES_DB=attendance_db
POSTGRES_USER=sultan
POSTGRES_PASSWORD=securepassword
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
PGADMIN_EMAIL=admin@example.com
PGADMIN_PASSWORD=admin
```

---

## Production Deployment

### Using Gunicorn + Uvicorn

```bash
pip install gunicorn

# Run
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app \
  --bind 0.0.0.0:8000 \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker
```

### Nginx Configuration

```nginx
upstream api {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name api.example.com;

    location / {
        proxy_pass http://api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Systemd Service

Create `/etc/systemd/system/face-rbac.service`:

```ini
[Unit]
Description=Face Recognition RBAC API
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/app
Environment="PATH=/app/venv/bin"
ExecStart=/app/venv/bin/gunicorn app.main:app

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl daemon-reload
sudo systemctl start face-rbac
sudo systemctl enable face-rbac
```

---

## Troubleshooting

### Database Connection Error

```
Error: could not translate host name "localhost" to address
```

**Solution:**
```bash
# Check PostgreSQL running
psql -U sultan -d attendance_db -h localhost

# Update DATABASE_URL in .env
DATABASE_URL=postgresql://sultan:password@localhost:5432/attendance_db
```

### DeepFace Import Error

```
ModuleNotFoundError: No module named 'deepface'
```

**Solution:**
```bash
pip install deepface
# May need additional dependencies
pip install tensorflow
```

### Face Recognition Timeout

```
RequestException: Connection timeout
```

**Solution:**
- Increase timeout in face_recognition.py
- Check internet connection (first run downloads models)
- Use smaller image size

### Port Already in Use

```
Address already in use: ('0.0.0.0', 8000)
```

**Solution:**
```bash
# Change port in .env or CLI
uvicorn app.main:app --port 8001

# Or kill process using port 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/macOS:
lsof -i :8000
kill -9 <PID>
```

### Models Download Failed

DeepFace downloads models on first use (~1-2 GB):

```bash
# Manual download (if auto fails)
python -c "from deepface import DeepFace; DeepFace.build_model('Facenet512')"

# Models location
# Linux/macOS: ~/.deepface/weights/
# Windows: C:\Users\<username>\.deepface\weights\
```

---

## Verification Checklist

- [ ] Python 3.9+ installed
- [ ] Virtual environment activated
- [ ] Dependencies installed (`pip list`)
- [ ] PostgreSQL running and accessible
- [ ] `.env` file configured
- [ ] Database initialized (`python scripts/init_db.py`)
- [ ] Admin user created (`python scripts/create_admin.py`)
- [ ] API running (`http://localhost:8000/health`)
- [ ] Swagger UI accessible (`http://localhost:8000/docs`)
- [ ] Can login with admin/admin123
- [ ] DeepFace models downloaded

---

## Next Steps

1. **Update Admin Password**
   - Login with admin/admin123
   - Call `/api/v1/auth/change-password`

2. **Create Employees**
   - Create pegawai records via API
   - Store face embeddings for each employee

3. **Setup Attendance Device**
   - Configure device to POST to `/api/v1/absensi/checkin`
   - Include face image in base64

4. **Configure Frontend**
   - Update API URL in client application
   - Implement JWT token storage
   - Create login interface

5. **Monitor Logs**
   - Check `logs/` directory for application logs
   - Monitor database performance
   - Setup log aggregation (ELK, Splunk, etc)

---

## Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [DeepFace Documentation](https://github.com/serengp/deepface)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [JWT Introduction](https://jwt.io/introduction)

---

**Need Help?**
- Check logs in `logs/` directory
- Review error messages in console
- Check `.env` configuration
- Verify database connectivity
- Contact support team

