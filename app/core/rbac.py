"""RBAC (Role-Based Access Control) middleware and decorators"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthCredentials
from typing import Optional, List, Callable
from functools import wraps
from .jwt_handler import decode_token
from app.utils.logger import logger

security = HTTPBearer()


def get_token_from_header(credentials: HTTPAuthCredentials = Depends(security)) -> str:
    """
    Extract and return token from HTTP Authorization header
    
    Args:
        credentials: HTTP Bearer credentials
        
    Returns:
        JWT token string
    """
    return credentials.credentials


def require_permission(permission: str):
    """
    Decorator to require specific permission(s)
    
    Args:
        permission: Permission name to check (e.g., "absensi:write")
        
    Returns:
        Wrapper function that validates permission
        
    Example:
        @router.post("/checkin")
        def checkin(payload = Depends(require_permission("absensi:write"))):
            ...
    """
    def wrapper(credentials: HTTPAuthCredentials = Depends(security)):
        try:
            token = credentials.credentials
            payload = decode_token(token)
            
            permissions = payload.get("permissions", [])
            
            if permission not in permissions:
                logger.warning(
                    f"Permission denied for user {payload.get('user_id')}: "
                    f"required {permission}, has {permissions}"
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Permission denied: {permission} required"
                )
            
            payload["token"] = token  # Store token in payload for later use
            return payload
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Token validation error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token"
            )
    
    return wrapper


def require_permissions(permissions: List[str]):
    """
    Decorator to require any of multiple permissions
    
    Args:
        permissions: List of permission names (OR logic)
        
    Returns:
        Wrapper function that validates permissions
    """
    def wrapper(credentials: HTTPAuthCredentials = Depends(security)):
        try:
            token = credentials.credentials
            payload = decode_token(token)
            
            user_permissions = payload.get("permissions", [])
            has_permission = any(p in user_permissions for p in permissions)
            
            if not has_permission:
                logger.warning(
                    f"Permission denied for user {payload.get('user_id')}: "
                    f"required any of {permissions}, has {user_permissions}"
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Permission denied: one of {permissions} required"
                )
            
            payload["token"] = token
            return payload
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Token validation error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token"
            )
    
    return wrapper


def require_all_permissions(permissions: List[str]):
    """
    Decorator to require all of multiple permissions (AND logic)
    
    Args:
        permissions: List of permission names
        
    Returns:
        Wrapper function that validates permissions
    """
    def wrapper(credentials: HTTPAuthCredentials = Depends(security)):
        try:
            token = credentials.credentials
            payload = decode_token(token)
            
            user_permissions = payload.get("permissions", [])
            has_all = all(p in user_permissions for p in permissions)
            
            if not has_all:
                logger.warning(
                    f"Permission denied for user {payload.get('user_id')}: "
                    f"required all of {permissions}, has {user_permissions}"
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Permission denied: all of {permissions} required"
                )
            
            payload["token"] = token
            return payload
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Token validation error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token"
            )
    
    return wrapper


# Role checking helpers
def is_admin(payload: dict) -> bool:
    """Check if user has admin role"""
    return payload.get("role") == "admin"


def is_kepegawaian(payload: dict) -> bool:
    """Check if user has kepegawaian role"""
    return payload.get("role") == "kepegawaian"


def is_pegawai(payload: dict) -> bool:
    """Check if user has pegawai role"""
    return payload.get("role") == "pegawai"


def require_role(role: str):
    """
    Decorator to require specific role
    
    Args:
        role: Role name to check
        
    Returns:
        Wrapper function that validates role
    """
    def wrapper(credentials: HTTPAuthCredentials = Depends(security)):
        try:
            token = credentials.credentials
            payload = decode_token(token)
            
            if payload.get("role") != role:
                logger.warning(
                    f"Role denied for user {payload.get('user_id')}: "
                    f"required {role}, has {payload.get('role')}"
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Role denied: {role} required"
                )
            
            payload["token"] = token
            return payload
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Token validation error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token"
            )
    
    return wrapper


def require_any_role(roles: List[str]):
    """
    Decorator to require any of multiple roles
    
    Args:
        roles: List of role names
        
    Returns:
        Wrapper function that validates roles
    """
    def wrapper(credentials: HTTPAuthCredentials = Depends(security)):
        try:
            token = credentials.credentials
            payload = decode_token(token)
            
            user_role = payload.get("role")
            if user_role not in roles:
                logger.warning(
                    f"Role denied for user {payload.get('user_id')}: "
                    f"required any of {roles}, has {user_role}"
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Role denied: one of {roles} required"
                )
            
            payload["token"] = token
            return payload
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Token validation error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token"
            )
    
    return wrapper
