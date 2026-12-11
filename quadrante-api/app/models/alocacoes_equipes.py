from datetime import datetime
from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Identity, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base

class AlocacaoEquipe(Base):
    __tablename__ = "alocacoes_equipes"
    __table_args__ = (
        CheckConstraint("(tipo_alocacao = 'Individual' AND pessoa_id IS NOT NULL AND vinculo_conjugal_id IS NULL) OR (tipo_alocacao = 'Casal' AND vinculo_conjugal_id IS NOT NULL AND pessoa_id IS NULL)", name="chk_tipo_alocacao"),
        UniqueConstraint("encontro_id", "equipe_id", "vinculo_conjugal_id", name="uq_alocacao_casal"),
        UniqueConstraint("encontro_id", "equipe_id", "pessoa_id", name="uq_alocacao_pessoa"),
    )
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    encontro_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("encontros.id", name="fk_alocacao_encontro"), nullable=False)
    equipe_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("equipes.id", name="fk_alocacao_equipe"), nullable=False)
    tipo_alocacao: Mapped[str] = mapped_column(String(20), nullable=False)
    pessoa_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("pessoas.id", name="fk_alocacao_pessoa"), nullable=True)
    vinculo_conjugal_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("vinculos_conjugais.id", name="fk_alocacao_vinculo"), nullable=True)
    created_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, server_default=func.current_timestamp())
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, server_default=func.current_timestamp(), onupdate=func.current_timestamp())
