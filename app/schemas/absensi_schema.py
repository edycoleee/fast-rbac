"""Absensi (Attendance) schemas for request/response validation"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class AbsensiIn(BaseModel):
    """Schema for attendance check-in/check-out"""
    ket: str = Field(..., description="Check-in type: checkin or checkout", regex="^(checkin|checkout)$")
    uid: Optional[str] = Field(None, description="Device UID")
    ipaddress: Optional[str] = Field(None, description="IP address of device")
    id_lokasi: Optional[int] = Field(None, description="Location ID")

    class Config:
        example = {
            "ket": "checkin",
            "uid": "device_001",
            "ipaddress": "192.168.1.10",
            "id_lokasi": 1
        }


class AbsensiResponse(BaseModel):
    """Schema for attendance response"""
    id_absensi: int
    id_pegawai: int
    tanggal: datetime
    ket: str
    uid: Optional[str] = None
    ipaddress: Optional[str] = None
    id_lokasi: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AbsensiDetailResponse(AbsensiResponse):
    """Detailed attendance response with pegawai info"""
    pegawai: Optional[dict] = None

    class Config:
        from_attributes = True


class AbsensiListQuery(BaseModel):
    """Query parameters for attendance list"""
    page: int = Field(1, ge=1)
    limit: int = Field(10, ge=1, le=100)
    id_pegawai: Optional[int] = None
    tanggal_mulai: Optional[datetime] = None
    tanggal_akhir: Optional[datetime] = None
    ket: Optional[str] = None
