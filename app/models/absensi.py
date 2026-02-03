"""Absensi (Attendance) model - struktur data untuk absensi"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Absensi:
    """Absensi model - represents attendance records"""
    id_absensi: int
    id_pegawai: int
    tanggal: datetime
    ket: str  # checkin, checkout
    uid: Optional[str] = None
    ipaddress: Optional[str] = None
    id_lokasi: Optional[int] = None
    created_at: Optional[datetime] = None

    def __repr__(self):
        return f"<Absensi(id={self.id_absensi}, pegawai={self.id_pegawai}, tanggal={self.tanggal})>"
