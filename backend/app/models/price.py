"""Model ORM untuk tabel harga pangan."""
from datetime import datetime
from sqlalchemy import (
    Boolean, Column, Date, DateTime, Integer,
    Numeric, String, UniqueConstraint, Index
)
from ..database import Base


class Price(Base):
    """Tabel data harga pangan harian."""

    __tablename__ = "prices"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    tanggal = Column(Date, nullable=False)
    wilayah = Column(String(100), nullable=False)
    komoditas = Column(String(100), nullable=False)
    harga = Column(Numeric(15, 2), nullable=False)
    satuan = Column(String(20), nullable=False, default="kg")
    sumber_data = Column(String(50), nullable=False, default="PIHPS")
    jenis_pasar = Column(String(50), nullable=False, default="Pasar Tradisional")
    is_dummy = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    __table_args__ = (
        UniqueConstraint(
            "tanggal", "wilayah", "komoditas", "sumber_data",
            name="uq_price_tanggal_wilayah_komoditas_sumber"
        ),
        Index("ix_price_tanggal_wilayah_komoditas", "tanggal", "wilayah", "komoditas"),
        Index("ix_price_wilayah", "wilayah"),
        Index("ix_price_komoditas", "komoditas"),
        Index("ix_price_tanggal", "tanggal"),
    )

    def __repr__(self):
        return f"<Price {self.tanggal} | {self.wilayah} | {self.komoditas} | Rp{self.harga}>"
