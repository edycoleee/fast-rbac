"""User model - struktur data untuk user"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class User:
    """User model - represents system users"""
    id_user: int
    id_pegawai: int
    username: str
    password: str  # hashed password
    role_id: int
    is_active: bool = True
    is_verified: bool = False
    last_login: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __repr__(self):
        return f"<User(id={self.id_user}, username={self.username})>"
