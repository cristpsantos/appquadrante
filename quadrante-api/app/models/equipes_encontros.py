from sqlalchemy import (
    BigInteger,
    String,
    DateTime,
    Identity,
    ForeignKey,
    UniqueConstraint,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class EquipeEncontro(Base):
    __tablename__ = "equipes_encontro"

    __table_args__ = (
        UniqueConstraint(
            "encontro_id",
            "equipe_id",
            name="uq_equipes_encontro"
        ),
    )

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

    equipe_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("equipes.id"),
        nullable=False
    )

    nome_no_encontro: Mapped[str] = mapped_column(
        String(100),
        nullable=False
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