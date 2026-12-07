from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class EquipeCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=100)


class EquipeUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=2, max_length=100)
    ativo: bool | None = None


class EquipeResponse(BaseModel):
    id: int
    nome: str
    ativo: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)