from datetime import datetime
from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Identity, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base

class CoordenacaoEquipe(Base):
    __tablename__ = "coordenacoes_equipes"
    __table_args__ = (
        CheckConstraint("(pessoa_id IS NOT NULL AND vinculo_conjugal_id IS NULL) OR (pessoa_id IS NULL AND vinculo_conjugal_id IS NOT NULL)", name="chk_coordenacao_tipo"),
        UniqueConstraint("equipe_encontro_id", name="uq_coordenacao_equipe"),
    )
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    equipe_encontro_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("equipes_encontro.id", name="fk_coordenacao_equipe"), nullable=False)
    pessoa_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("pessoas.id", name="fk_coordenacao_pessoa"), nullable=True)
    vinculo_conjugal_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("vinculos_conjugais.id", name="fk_coordenacao_vinculo"), nullable=True)
    created_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, server_default=func.current_timestamp())
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, server_default=func.current_timestamp(), onupdate=func.current_timestamp())
