"""Role model - struktur data untuk role"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Role:
    """Role model - represents user roles in the system"""
    id: int
    name: str
    description: Optional[str] = None
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def __repr__(self):
        return f"<Role(id={self.id}, name={self.name})>"
