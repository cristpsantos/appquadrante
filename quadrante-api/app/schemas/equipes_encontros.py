from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class EquipeEncontroCreate(BaseModel):
    encontro_id: int
    equipe_id: int
    nome_no_encontro: str = Field(min_length=2, max_length=100)


class EquipeEncontroUpdate(BaseModel):
    nome_no_encontro: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )


class EquipeEncontroResponse(BaseModel):
    id: int
    encontro_id: int
    equipe_id: int
    nome_no_encontro: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)