from sqlalchemy import (
    BigInteger,
    String,
    DateTime,
    Identity,
    ForeignKey,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Inscricao(Base):
    __tablename__ = "inscricoes"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    encontro_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("encontros.id"),
        nullable=False
    )

    equipe_encontro_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("equipes_encontro.id"),
        nullable=False
    )

    tipo_participacao: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    pessoa_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("pessoas.id"),
        nullable=True
    )

    vinculo_conjugal_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("vinculos_conjugais.id"),
        nullable=True
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp()
    )

    updated_at: Mapped[DateTime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp()
    )