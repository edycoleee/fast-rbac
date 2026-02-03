"""Permission model - struktur data untuk permission"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Permission:
    """Permission model - represents specific permissions/actions"""
    id: int
    permission_name: str
    description: Optional[str] = None
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def __repr__(self):
        return f"<Permission(id={self.id}, name={self.permission_name})>"
