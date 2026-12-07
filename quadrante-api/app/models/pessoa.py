from sqlalchemy import (
    BigInteger,
    String,
    Date,
    DateTime,
    Identity,
    func
)

from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Pessoa(Base):
    __tablename__ = "pessoas"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    cpf: Mapped[str] = mapped_column(
        String(11),
        unique=True,
        nullable=False
    )

    nome_completo: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    nome_cracha: Mapped[str] = mapped_column(
        String(80),
        nullable=False
    )

    sexo: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    data_nascimento: Mapped[Date] = mapped_column(
        Date,
        nullable=False
    )

    celular: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    profissao: Mapped[str] = mapped_column(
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