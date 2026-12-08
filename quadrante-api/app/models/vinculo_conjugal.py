from datetime import date, datetime
from sqlalchemy import BigInteger, Boolean, CheckConstraint, Date, DateTime, ForeignKey, Identity, Index, func, text
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base

class VinculoConjugal(Base):
    __tablename__ = "vinculos_conjugais"
    __table_args__ = (
        CheckConstraint("ativo = true OR data_fim IS NOT NULL", name="chk_data_fim"),
        CheckConstraint("pessoa_feminina_id <> pessoa_masculina_id", name="chk_pessoas_diferentes"),
        Index("uq_vinculo_feminino_ativo", "pessoa_feminina_id", unique=True, postgresql_where=text("ativo = true")),
        Index("uq_vinculo_masculino_ativo", "pessoa_masculina_id", unique=True, postgresql_where=text("ativo = true")),
    )
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    pessoa_feminina_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("pessoas.id", name="fk_vinculo_feminino"), nullable=False)
    pessoa_masculina_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("pessoas.id", name="fk_vinculo_masculino"), nullable=False)
    data_casamento: Mapped[date | None] = mapped_column(Date, nullable=True)
    ativo: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="true")
    data_fim: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, server_default=func.current_timestamp())
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, server_default=func.current_timestamp(), onupdate=func.current_timestamp())
