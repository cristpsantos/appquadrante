from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, Field


class PessoaCreate(BaseModel):
    cpf: str = Field(min_length=11, max_length=11)
    nome_completo: str = Field(min_length=3, max_length=150)
    nome_cracha: str = Field(min_length=2, max_length=80)
    sexo: str
    data_nascimento: date
    celular: str = Field(min_length=10, max_length=20)
    profissao: str = Field(min_length=2, max_length=100)


class PessoaResponse(BaseModel):
    id: int
    cpf: str
    nome_completo: str
    nome_cracha: str
    sexo: str
    data_nascimento: date
    celular: str
    profissao: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PessoaUpdate(BaseModel):
    cpf: str | None = Field(default=None, min_length=11, max_length=11)
    nome_completo: str | None = Field(default=None, min_length=3, max_length=150)
    nome_cracha: str | None = Field(default=None, min_length=2, max_length=80)
    sexo: str | None = None
    data_nascimento: date | None = None
    celular: str | None = Field(default=None, min_length=10, max_length=20)
    profissao: str | None = Field(default=None, min_length=2, max_length=100)