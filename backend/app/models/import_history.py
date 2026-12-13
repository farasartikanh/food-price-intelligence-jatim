"""Model ORM untuk riwayat impor data CSV."""
from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from ..database import Base


class ImportHistory(Base):
    """Riwayat setiap proses impor data CSV."""

    __tablename__ = "import_history"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    jenis_import = Column(String(20), nullable=False)
    nama_file = Column(String(255), nullable=False)
    total_baris = Column(Integer, nullable=False, default=0)
    berhasil = Column(Integer, nullable=False, default=0)
    duplikat = Column(Integer, nullable=False, default=0)
    ditolak = Column(Integer, nullable=False, default=0)
    gagal = Column(Integer, nullable=False, default=0)
    detail_error = Column(Text, nullable=True)
    imported_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    is_dummy = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f"<ImportHistory id={self.id} jenis={self.jenis_import} berhasil={self.berhasil}>"
