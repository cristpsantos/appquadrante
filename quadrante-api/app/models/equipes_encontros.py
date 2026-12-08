from datetime import datetime
from sqlalchemy import BigInteger, DateTime, ForeignKey, Identity, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base

class EquipeEncontro(Base):
    __tablename__ = "equipes_encontro"
    __table_args__ = (UniqueConstraint("encontro_id", "equipe_id", name="uq_encontro_equipe"),)
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    encontro_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("encontros.id", name="fk_equipe_encontro"), nullable=False)
    equipe_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("equipes.id", name="fk_encontro_equipe"), nullable=False)
    nome_no_encontro: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, server_default=func.current_timestamp())
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, server_default=func.current_timestamp(), onupdate=func.current_timestamp())
