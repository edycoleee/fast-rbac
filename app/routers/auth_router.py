"""Authentication routes dengan raw SQL"""
from fastapi import APIRouter, Depends, HTTPException, status
from datetime import datetime
from app.schemas.auth_schema import FaceLoginSchema, LoginResponse, ChangePasswordSchema
from app.core.jwt_handler import create_access_token, decode_token
from app.core.security import verify_password, hash_password
from app.core.rbac import get_token_from_header
from app.database import execute_query, execute_update, get_db_connection, get_db_cursor
from app.utils.face_recognition import extract_embedding, match_face_embedding
from app.utils.logger import logger
from app.utils.response import success_response, error_response

router = APIRouter(tags=["Authentication"])


@router.post("/login-face", response_model=dict)
def login_face(data: FaceLoginSchema):
    """
    Login menggunakan face recognition
    
    Args:
        data: Face image dalam format base64
        
    Returns:
        Access token dan user info
    """
    try:
        # 1. Extract face embedding dari image
        logger.info("Extracting face embedding from image")
        embedding = extract_embedding(data.image_base64)
        
        if embedding is None:
            logger.warning("No face detected in image")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="No face detected in image"
            )
        
        # 2. Match face dengan database
        logger.info("Matching face with database")
        from app.database import get_db_connection, get_db_cursor
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            
            # Query pegawai dengan face embedding
            cursor.execute("""
                SELECT id_pegawai, nama_lengkap, face_embedding 
                FROM pegawai 
                WHERE face_embedding IS NOT NULL AND is_active = TRUE
            """)
            pegawai_list = cursor.fetchall()
            
            pegawai = None
            if pegawai_list:
                import pickle
                import numpy as np
                best_distance = float('inf')
                
                for row in pegawai_list:
                    try:
                        stored_embedding = pickle.loads(row['face_embedding'])
                        dist = np.linalg.norm(embedding - stored_embedding)
                        
                        if dist < best_distance:
                            best_distance = dist
                            pegawai = row
                    except Exception as e:
                        logger.warning(f"Error matching face: {str(e)}")
                        continue
        
        if not pegawai:
            logger.warning("Face not recognized")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Face not recognized"
            )
        
        # 3. Get user associated dengan pegawai
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            
            cursor.execute("""
                SELECT u.id_user, u.username, u.id_pegawai, u.role_id, u.is_active,
                       r.name as role_name
                FROM users u
                JOIN roles r ON u.role_id = r.id
                WHERE u.id_pegawai = %s
            """, (pegawai['id_pegawai'],))
            user = cursor.fetchone()
        
        if not user:
            logger.warning(f"No user found for pegawai {pegawai['id_pegawai']}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User account not found"
            )
        
        if not user['is_active']:
            logger.warning(f"User {user['id_user']} is inactive")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )
        
        # 4. Get permissions untuk role
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            
            cursor.execute("""
                SELECT p.permission_name
                FROM role_permissions rp
                JOIN permissions p ON rp.permission_id = p.id
                WHERE rp.role_id = %s
            """, (user['role_id'],))
            perm_rows = cursor.fetchall()
            permissions = [row['permission_name'] for row in perm_rows]
        
        # 5. Create access token
        token_data = {
            "user_id": user['id_user'],
            "id_pegawai": user['id_pegawai'],
            "username": user['username'],
            "role": user['role_name'],
            "permissions": permissions
        }
        
        access_token = create_access_token(token_data)
        
        logger.info(f"User {user['id_user']} logged in via face recognition")
        
        return {
            "success": True,
            "message": "Login successful",
            "data": {
                "access_token": access_token,
                "token_type": "bearer",
                "user": {
                    "id_user": user['id_user'],
                    "username": user['username'],
                    "id_pegawai": user['id_pegawai'],
                    "nama_lengkap": pegawai['nama_lengkap'],
                    "role": user['role_name']
                }
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login face error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )


@router.post("/change-password", response_model=dict)
def change_password(
    data: ChangePasswordSchema,
    payload: dict = Depends(get_token_from_header)
):
    """
    Change user password
    
    Args:
        data: Old and new password
        payload: Token payload
        
    Returns:
        Success message
    """
    try:
        user_id = payload.get("user_id")
        
        # Validate password match
        if data.new_password != data.confirm_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="New passwords do not match"
            )
        
        # Get user
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute("SELECT id_user, password FROM users WHERE id_user = %s", (user_id,))
            user = cursor.fetchone()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Verify old password
        if not verify_password(data.old_password, user['password']):
            logger.warning(f"Invalid old password for user {user_id}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid old password"
            )
        
        # Update password
        hashed_password = hash_password(data.new_password)
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            cursor.execute(
                "UPDATE users SET password = %s, updated_at = %s WHERE id_user = %s",
                (hashed_password, datetime.utcnow(), user_id)
            )
        
        logger.info(f"Password changed for user {user_id}")
        
        return success_response(message="Password changed successfully")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Change password error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to change password"
        )


@router.post("/verify-token", response_model=dict)
def verify_token(payload: dict = Depends(get_token_from_header)):
    """
    Verify current token validity
    
    Returns:
        Token payload if valid
    """
    return {
        "success": True,
        "message": "Token is valid",
        "data": {
            "user_id": payload.get("user_id"),
            "username": payload.get("username"),
            "role": payload.get("role"),
            "permissions": payload.get("permissions", [])
        }
    }
