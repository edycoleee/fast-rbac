"""Employee (Pegawai) management routes with raw SQL"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from datetime import datetime
from app.schemas.user_schema import UserCreate, UserUpdate, UserResponse, UserDetailResponse
from app.core.rbac import get_token_from_header
from app.core.security import hash_password
from app.database import execute_query, execute_insert, execute_update, get_db_connection, get_db_cursor
from app.utils.logger import logger
from app.utils.response import success_response, error_response, paginated_response

router = APIRouter(tags=["Employees"])


@router.get("/", response_model=dict)
def get_all_pegawai(
    payload: dict = Depends(get_token_from_header),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    nama: str = Query(None),
    nip: str = Query(None),
    divisi: str = Query(None),
    is_active: bool = Query(None)
):
    """
    Get all employees with filtering and pagination
    
    Args:
        payload: Token payload
        page: Page number
        limit: Records per page
        nama: Filter by name
        nip: Filter by employee ID
        divisi: Filter by division
        is_active: Filter by active status
        
    Returns:
        Paginated employee list
    """
    try:
        offset = (page - 1) * limit
        
        # Build query conditions
        where_clauses = []
        params = []
        
        if nama:
            where_clauses.append("nama_lengkap ILIKE %s")
            params.append(f"%{nama}%")
        if nip:
            where_clauses.append("nip ILIKE %s")
            params.append(f"%{nip}%")
        if divisi:
            where_clauses.append("divisi ILIKE %s")
            params.append(f"%{divisi}%")
        if is_active is not None:
            where_clauses.append("is_active = %s")
            params.append(is_active)
        
        where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"
        
        # Get total count
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute(f"SELECT COUNT(*) as count FROM pegawai WHERE {where_sql}", params)
            total = cursor.fetchone()['count']
        
        # Get paginated data
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute(f"""
                SELECT id_pegawai, nama_lengkap, email, nip, divisi, jabatan, is_active
                FROM pegawai 
                WHERE {where_sql}
                ORDER BY nama_lengkap
                LIMIT %s OFFSET %s
            """, params + [limit, offset])
            data = cursor.fetchall()
        
        result = [
            {
                "id_pegawai": p['id_pegawai'],
                "nama_lengkap": p['nama_lengkap'],
                "email": p['email'],
                "nip": p['nip'],
                "divisi": p['divisi'],
                "jabatan": p['jabatan'],
                "is_active": p['is_active']
            }
            for p in data
        ]
        
        return paginated_response(
            message="Employees retrieved",
            data=result,
            page=page,
            limit=limit,
            total=total
        )
        
    except Exception as e:
        logger.error(f"Get employees error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve employees"
        )


@router.get("/{id_pegawai}", response_model=dict)
def get_pegawai_detail(
    id_pegawai: int,
    payload: dict = Depends(get_token_from_header)
):
    """
    Get single employee detail
    
    Args:
        id_pegawai: Employee ID
        payload: Token payload
        
    Returns:
        Employee detail with user info
    """
    try:
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            
            # Get pegawai
            cursor.execute("""
                SELECT id_pegawai, nama_lengkap, email, phone, nip, divisi, jabatan, is_active, created_at
                FROM pegawai 
                WHERE id_pegawai = %s
            """, (id_pegawai,))
            pegawai = cursor.fetchone()
        
        if not pegawai:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Employee not found"
            )
        
        # Get associated user
        user_data = None
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute("""
                SELECT u.id_user, u.username, u.is_active, r.name as role_name
                FROM users u
                LEFT JOIN roles r ON u.role_id = r.id
                WHERE u.id_pegawai = %s
            """, (id_pegawai,))
            user = cursor.fetchone()
            if user:
                user_data = {
                    "id_user": user['id_user'],
                    "username": user['username'],
                    "is_active": user['is_active'],
                    "role": user['role_name']
                }
        
        return {
            "success": True,
            "message": "Employee detail retrieved",
            "data": {
                "id_pegawai": pegawai['id_pegawai'],
                "nama_lengkap": pegawai['nama_lengkap'],
                "email": pegawai['email'],
                "phone": pegawai['phone'],
                "nip": pegawai['nip'],
                "divisi": pegawai['divisi'],
                "jabatan": pegawai['jabatan'],
                "is_active": pegawai['is_active'],
                "created_at": pegawai['created_at'].isoformat(),
                "user": user_data
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get pegawai detail error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve employee"
        )


@router.post("/", response_model=dict)
def create_pegawai(
    pegawai_data: dict,
    payload: dict = Depends(get_token_from_header)
):
    """
    Create new employee
    
    Args:
        pegawai_data: Employee data
        payload: Token payload
        
    Returns:
        Created employee
    """
    try:
        # Check if NIP already exists
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute("SELECT id_pegawai FROM pegawai WHERE nip = %s", (pegawai_data.get("nip"),))
            existing = cursor.fetchone()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Employee with this NIP already exists"
            )
        
        # Create new pegawai
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute("""
                INSERT INTO pegawai 
                (nama_lengkap, email, phone, nip, divisi, jabatan, is_active, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id_pegawai
            """, (
                pegawai_data.get("nama_lengkap"),
                pegawai_data.get("email"),
                pegawai_data.get("phone"),
                pegawai_data.get("nip"),
                pegawai_data.get("divisi"),
                pegawai_data.get("jabatan"),
                True,
                datetime.utcnow(),
                datetime.utcnow()
            ))
            result = cursor.fetchone()
            new_id = result['id_pegawai']
        
        logger.info(f"New employee created: {new_id}")
        
        return {
            "success": True,
            "message": "Employee created successfully",
            "data": {
                "id_pegawai": new_id,
                "nama_lengkap": pegawai_data.get("nama_lengkap"),
                "nip": pegawai_data.get("nip")
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Create pegawai error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create employee"
        )


@router.put("/{id_pegawai}", response_model=dict)
def update_pegawai(
    id_pegawai: int,
    pegawai_data: dict,
    payload: dict = Depends(get_token_from_header)
):
    """
    Update employee data
    
    Args:
        id_pegawai: Employee ID
        pegawai_data: Updated data
        payload: Token payload
        
    Returns:
        Updated employee
    """
    try:
        # Check if employee exists
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute("SELECT id_pegawai FROM pegawai WHERE id_pegawai = %s", (id_pegawai,))
            existing = cursor.fetchone()
        
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Employee not found"
            )
        
        # Build update query
        update_fields = []
        update_params = []
        
        for field, value in pegawai_data.items():
            if value is not None and field not in ['id_pegawai']:
                update_fields.append(f"{field} = %s")
                update_params.append(value)
        
        if not update_fields:
            return error_response("No fields to update")
        
        update_fields.append("updated_at = %s")
        update_params.append(datetime.utcnow())
        update_params.append(id_pegawai)
        
        # Update employee
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute(f"""
                UPDATE pegawai 
                SET {', '.join(update_fields)}
                WHERE id_pegawai = %s
            """, update_params)
        
        logger.info(f"Employee {id_pegawai} updated")
        
        return success_response(
            message="Employee updated successfully",
            data={"id_pegawai": id_pegawai}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update pegawai error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update employee"
        )


@router.delete("/{id_pegawai}", response_model=dict)
def delete_pegawai(
    id_pegawai: int,
    payload: dict = Depends(get_token_from_header)
):
    """
    Soft delete employee (deactivate)
    
    Args:
        id_pegawai: Employee ID
        payload: Token payload (admin only)
        
    Returns:
        Success message
    """
    try:
        # Check if employee exists
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute("SELECT id_pegawai FROM pegawai WHERE id_pegawai = %s", (id_pegawai,))
            existing = cursor.fetchone()
        
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Employee not found"
            )
        
        # Soft delete pegawai
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute("""
                UPDATE pegawai 
                SET is_active = FALSE, updated_at = %s
                WHERE id_pegawai = %s
            """, (datetime.utcnow(), id_pegawai))
            
            # Also deactivate associated user
            cursor.execute("""
                UPDATE users 
                SET is_active = FALSE, updated_at = %s
                WHERE id_pegawai = %s
            """, (datetime.utcnow(), id_pegawai))
        
        logger.info(f"Employee {id_pegawai} deactivated")
        
        return success_response(message="Employee deactivated successfully")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete pegawai error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to deactivate employee"
        )
