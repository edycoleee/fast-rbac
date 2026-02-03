"""Authentication schemas for request/response validation"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class FaceLoginSchema(BaseModel):
    """Schema for face recognition login"""
    image_base64: str = Field(..., description="Base64 encoded face image")
    
    class Config:
        example = {
            "image_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
        }


class TokenPayload(BaseModel):
    """Token payload schema"""
    user_id: int
    id_pegawai: int
    username: Optional[str] = None
    role: str
    permissions: list = []


class LoginResponse(BaseModel):
    """Schema for login response"""
    access_token: str
    token_type: str = "bearer"
    user: dict
    
    class Config:
        example = {
            "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
            "token_type": "bearer",
            "user": {
                "id_user": 1,
                "username": "john_doe",
                "id_pegawai": 1
            }
        }


class RefreshTokenSchema(BaseModel):
    """Schema for token refresh"""
    refresh_token: str


class ChangePasswordSchema(BaseModel):
    """Schema for password change"""
    old_password: str = Field(..., min_length=6)
    new_password: str = Field(..., min_length=6)
    confirm_password: str = Field(..., min_length=6)

    class Config:
        example = {
            "old_password": "oldpass123",
            "new_password": "newpass456",
            "confirm_password": "newpass456"
        }
