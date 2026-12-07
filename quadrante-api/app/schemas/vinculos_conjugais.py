from datetime import date, datetime
from pydantic import BaseModel, ConfigDict


class VinculoConjugalCreate(BaseModel):
    pessoa_feminina_id: int
    pessoa_masculina_id: int
    data_casamento: date | None = None


class VinculoConjugalResponse(BaseModel):
    id: int
    pessoa_feminina_id: int
    pessoa_masculina_id: int
    data_casamento: date | None
    ativo: bool
    data_fim: date | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VinculoConjugalDetalheResponse(BaseModel):
    id: int
    pessoa_feminina_id: int
    nome_feminino: str
    pessoa_masculina_id: int
    nome_masculino: str
    data_casamento: date | None
    ativo: bool

    model_config = ConfigDict(from_attributes=True)


class VinculoConjugalEncerrar(BaseModel):
    data_fim: date