from datetime import datetime
from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Identity, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base

class Inscricao(Base):
    __tablename__ = "inscricoes"
    __table_args__ = (
        CheckConstraint("(tipo_participacao = 'Individual' AND pessoa_id IS NOT NULL AND vinculo_conjugal_id IS NULL) OR (tipo_participacao = 'Casal' AND vinculo_conjugal_id IS NOT NULL AND pessoa_id IS NULL)", name="chk_tipo_participacao"),
        UniqueConstraint("encontro_id", "pessoa_id", name="uq_inscricao_pessoa"),
        UniqueConstraint("encontro_id", "vinculo_conjugal_id", name="uq_inscricao_vinculo"),
    )
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    encontro_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("encontros.id", name="fk_inscricao_encontro"), nullable=False)
    equipe_encontro_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("equipes_encontro.id", name="fk_inscricao_equipe"), nullable=False)
    tipo_participacao: Mapped[str] = mapped_column(String(20), nullable=False)
    pessoa_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("pessoas.id", name="fk_inscricao_pessoa"), nullable=True)
    vinculo_conjugal_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("vinculos_conjugais.id", name="fk_inscricao_vinculo"), nullable=True)
    created_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, server_default=func.current_timestamp())
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, server_default=func.current_timestamp(), onupdate=func.current_timestamp())
