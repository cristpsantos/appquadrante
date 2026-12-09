from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class EncontroCreate(BaseModel):
    nome: str = Field(min_length=3, max_length=150)
    numero_edicao: int = Field(gt=0)
    ano: int = Field(gt=2000)
    inscricoes_abertas: bool = False

class EncontroUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=3, max_length=150)
    numero_edicao: int | None = Field(default=None, gt=0)
    ano: int | None = Field(default=None, gt=2000)
    inscricoes_abertas: bool | None = None


class EncontroResponse(BaseModel):
    id: int
    nome: str
    numero_edicao: int
    ano: int
    inscricoes_abertas: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)