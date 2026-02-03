"""Attendance (Absensi) routes with raw SQL"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from datetime import datetime
from app.schemas.absensi_schema import AbsensiIn, AbsensiResponse, AbsensiListQuery
from app.core.rbac import get_token_from_header
from app.database import execute_query, execute_insert, get_db_connection, get_db_cursor
from app.utils.logger import logger
from app.utils.response import success_response, paginated_response

router = APIRouter(tags=["Attendance"])


@router.post("/checkin", response_model=dict)
def checkin(
    data: AbsensiIn,
    payload: dict = Depends(get_token_from_header)
):
    """
    Employee check-in attendance
    
    Args:
        data: Attendance data (checkin/checkout)
        payload: Token payload with permissions
        
    Returns:
        Check-in confirmation
    """
    try:
        id_pegawai = payload.get("id_pegawai")
        
        # Create new attendance record
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute("""
                INSERT INTO absensi 
                (id_pegawai, tanggal, ket, uid, ipaddress, id_lokasi, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id_absensi, tanggal, ket
            """, (id_pegawai, datetime.utcnow(), data.ket, data.uid, data.ipaddress, data.id_lokasi, datetime.utcnow(), datetime.utcnow()))
            result = cursor.fetchone()
        
        logger.info(f"Attendance {data.ket} recorded for pegawai {id_pegawai}")
        
        return {
            "success": True,
            "message": f"Check-{data.ket.split('in')[0 if 'in' in data.ket else 0]} recorded successfully",
            "data": {
                "id_absensi": result['id_absensi'],
                "tanggal": result['tanggal'].isoformat(),
                "ket": result['ket']
            }
        }
        
    except Exception as e:
        logger.error(f"Check-in error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to record attendance"
        )


@router.get("/me", response_model=dict)
def get_my_attendance(
    payload: dict = Depends(get_token_from_header),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    tanggal_mulai: str = Query(None),
    tanggal_akhir: str = Query(None)
):
    """
    Get current user's attendance records
    
    Args:
        payload: Token payload
        page: Page number
        limit: Records per page
        tanggal_mulai: Start date filter
        tanggal_akhir: End date filter
        
    Returns:
        Paginated attendance records
    """
    try:
        id_pegawai = payload.get("id_pegawai")
        offset = (page - 1) * limit
        
        # Build query conditions
        where_clauses = ["id_pegawai = %s"]
        params = [id_pegawai]
        
        if tanggal_mulai:
            where_clauses.append("tanggal >= %s")
            params.append(datetime.fromisoformat(tanggal_mulai))
        
        if tanggal_akhir:
            where_clauses.append("tanggal <= %s")
            params.append(datetime.fromisoformat(tanggal_akhir))
        
        where_sql = " AND ".join(where_clauses)
        
        # Get total count
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute(f"SELECT COUNT(*) as count FROM absensi WHERE {where_sql}", params)
            total = cursor.fetchone()['count']
        
        # Get paginated data
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute(f"""
                SELECT id_absensi, tanggal, ket, uid, ipaddress, id_lokasi
                FROM absensi 
                WHERE {where_sql}
                ORDER BY tanggal DESC
                LIMIT %s OFFSET %s
            """, params + [limit, offset])
            data = cursor.fetchall()
        
        records = [
            {
                "id_absensi": a['id_absensi'],
                "tanggal": a['tanggal'].isoformat(),
                "ket": a['ket'],
                "uid": a['uid'],
                "ipaddress": a['ipaddress'],
                "id_lokasi": a['id_lokasi']
            }
            for a in data
        ]
        
        return paginated_response(
            message="Attendance records retrieved",
            data=records,
            page=page,
            limit=limit,
            total=total
        )
        
    except Exception as e:
        logger.error(f"Get attendance error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve attendance"
        )


@router.get("/", response_model=dict)
def get_all_attendance(
    payload: dict = Depends(get_token_from_header),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    id_pegawai: int = Query(None),
    tanggal_mulai: str = Query(None),
    tanggal_akhir: str = Query(None)
):
    """
    Get all attendance records (Admin/Kepegawaian only)
    
    Args:
        payload: Token payload
        page: Page number
        limit: Records per page
        id_pegawai: Filter by pegawai
        tanggal_mulai: Start date filter
        tanggal_akhir: End date filter
        
    Returns:
        Paginated attendance records
    """
    try:
        # Only admin and kepegawaian can view all attendance
        user_role = payload.get("role")
        if user_role == "pegawai":
            logger.warning(f"Pegawai {payload.get('user_id')} attempted to view all attendance")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Pegawai cannot view all attendance records"
            )
        
        offset = (page - 1) * limit
        
        # Build query conditions
        where_clauses = []
        params = []
        
        if id_pegawai:
            where_clauses.append("a.id_pegawai = %s")
            params.append(id_pegawai)
        
        if tanggal_mulai:
            where_clauses.append("a.tanggal >= %s")
            params.append(datetime.fromisoformat(tanggal_mulai))
        
        if tanggal_akhir:
            where_clauses.append("a.tanggal <= %s")
            params.append(datetime.fromisoformat(tanggal_akhir))
        
        where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"
        
        # Get total count
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute(f"""
                SELECT COUNT(*) as count FROM absensi a
                WHERE {where_sql}
            """, params)
            total = cursor.fetchone()['count']
        
        # Get paginated data
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute(f"""
                SELECT a.id_absensi, a.id_pegawai, a.tanggal, a.ket, a.uid, a.ipaddress, a.id_lokasi,
                       p.nama_lengkap, p.nip
                FROM absensi a
                LEFT JOIN pegawai p ON a.id_pegawai = p.id_pegawai
                WHERE {where_sql}
                ORDER BY a.tanggal DESC
                LIMIT %s OFFSET %s
            """, params + [limit, offset])
            data = cursor.fetchall()
        
        result = [
            {
                "id_absensi": a['id_absensi'],
                "id_pegawai": a['id_pegawai'],
                "nama_lengkap": a['nama_lengkap'],
                "nip": a['nip'],
                "tanggal": a['tanggal'].isoformat(),
                "ket": a['ket'],
                "uid": a['uid'],
                "ipaddress": a['ipaddress'],
                "id_lokasi": a['id_lokasi']
            }
            for a in data
        ]
        
        return paginated_response(
            message="All attendance records retrieved",
            data=result,
            page=page,
            limit=limit,
            total=total
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get all attendance error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve attendance"
        )


@router.get("/summary", response_model=dict)
def get_attendance_summary(
    payload: dict = Depends(get_token_from_header),
    tahun: int = Query(None),
    bulan: int = Query(None)
):
    """
    Get attendance summary for user
    
    Args:
        payload: Token payload
        tahun: Year filter
        bulan: Month filter
        
    Returns:
        Attendance summary
    """
    try:
        id_pegawai = payload.get("id_pegawai")
        
        # Build query conditions
        where_clauses = ["id_pegawai = %s"]
        params = [id_pegawai]
        
        if tahun and bulan:
            from datetime import date
            first_day = datetime(tahun, bulan, 1)
            if bulan == 12:
                last_day = datetime(tahun + 1, 1, 1)
            else:
                last_day = datetime(tahun, bulan + 1, 1)
            
            where_clauses.append("tanggal >= %s AND tanggal < %s")
            params.extend([first_day, last_day])
        
        where_sql = " AND ".join(where_clauses)
        
        # Get attendance records
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute(f"""
                SELECT ket, COUNT(*) as count
                FROM absensi 
                WHERE {where_sql}
                GROUP BY ket
            """, params)
            records = cursor.fetchall()
        
        # Calculate summary
        total_records = sum(r['count'] for r in records)
        checkins = next((r['count'] for r in records if r['ket'] == 'checkin'), 0)
        checkouts = next((r['count'] for r in records if r['ket'] == 'checkout'), 0)
        
        return success_response(
            message="Summary retrieved",
            data={
                "total_records": total_records,
                "checkins": checkins,
                "checkouts": checkouts
            }
        )
        
    except Exception as e:
        logger.error(f"Get summary error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve summary"
        )
