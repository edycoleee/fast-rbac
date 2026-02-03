"""RolePermission model - struktur data untuk mapping role-permission"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class RolePermission:
    """RolePermission model - maps roles to permissions (many-to-many)"""
    id: int
    role_id: int
    permission_id: int
    created_at: Optional[datetime] = None

    def __repr__(self):
        return f"<RolePermission(role_id={self.role_id}, permission_id={self.permission_id})>"
