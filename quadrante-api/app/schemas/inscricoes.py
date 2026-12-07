from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class InscricaoCreate(BaseModel):
    encontro_id: int
    equipe_encontro_id: int
    tipo_participacao: str = Field(pattern="^(Individual|Casal)$")
    pessoa_id: int | None = None
    vinculo_conjugal_id: int | None = None


class InscricaoUpdate(BaseModel):
    equipe_encontro_id: int | None = None


class InscricaoResponse(BaseModel):
    id: int
    encontro_id: int
    equipe_encontro_id: int
    tipo_participacao: str
    pessoa_id: int | None
    vinculo_conjugal_id: int | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)