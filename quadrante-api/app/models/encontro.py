from sqlalchemy import (
    BigInteger,
    String,
    DateTime,
    Identity,
    Boolean,
    Integer,
    func
)

from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Encontro(Base):
    __tablename__ = "encontros"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    nome: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    numero_edicao: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    ano: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    inscricoes_abertas: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default="false"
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