from sqlalchemy import (
    BigInteger,
    Date,
    DateTime,
    Identity,
    Boolean,
    ForeignKey,
    func
)

from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class VinculoConjugal(Base):
    __tablename__ = "vinculos_conjugais"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    pessoa_feminina_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("pessoas.id"),
        nullable=False
    )

    pessoa_masculina_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("pessoas.id"),
        nullable=False
    )

    data_casamento: Mapped[Date | None] = mapped_column(
        Date,
        nullable=True
    )

    ativo: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default="true"
    )

    data_fim: Mapped[Date | None] = mapped_column(
        Date,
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