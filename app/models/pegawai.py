"""Pegawai (Employee) model - struktur data untuk karyawan"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Pegawai:
    """Pegawai model - represents employee data"""
    id_pegawai: int
    nama_lengkap: str
    email: str
    nip: str
    phone: Optional[str] = None
    divisi: Optional[str] = None
    jabatan: Optional[str] = None
    face_embedding: Optional[bytes] = None
    face_encoding_version: str = "deepface_v1"
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def __repr__(self):
        return f"<Pegawai(id={self.id_pegawai}, nama={self.nama_lengkap})>"
