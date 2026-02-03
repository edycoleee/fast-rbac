"""Standard response utilities for API responses"""
from typing import Any, Optional, Dict


def success_response(
    message: str = "Success",
    data: Any = None,
    status_code: int = 200
) -> Dict[str, Any]:
    """
    Create standard success response
    
    Args:
        message: Response message
        data: Response data
        status_code: HTTP status code
        
    Returns:
        Dictionary with response format
    """
    return {
        "success": True,
        "message": message,
        "data": data if data is not None else {}
    }


def error_response(
    message: str = "Error",
    data: Any = None,
    status_code: int = 400
) -> Dict[str, Any]:
    """
    Create standard error response
    
    Args:
        message: Error message
        data: Additional error data
        status_code: HTTP status code
        
    Returns:
        Dictionary with error response format
    """
    return {
        "success": False,
        "message": message,
        "data": data if data is not None else {}
    }


def paginated_response(
    message: str = "Success",
    data: list = None,
    page: int = 1,
    limit: int = 10,
    total: int = 0
) -> Dict[str, Any]:
    """
    Create paginated response with metadata
    
    Args:
        message: Response message
        data: List of items
        page: Current page number
        limit: Items per page
        total: Total number of items
        
    Returns:
        Dictionary with paginated response format
    """
    total_pages = (total + limit - 1) // limit if limit > 0 else 0
    
    return {
        "success": True,
        "message": message,
        "data": data if data is not None else [],
        "meta": {
            "page": page,
            "limit": limit,
            "total": total,
            "total_pages": total_pages
        }
    }
