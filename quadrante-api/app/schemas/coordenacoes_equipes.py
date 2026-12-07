
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CoordenacaoEquipeCreate(BaseModel):
    equipe_encontro_id: int
    pessoa_id: int | None = None
    vinculo_conjugal_id: int | None = None


class CoordenacaoEquipeUpdate(BaseModel):
    pessoa_id: int | None = None
    vinculo_conjugal_id: int | None = None


class CoordenacaoEquipeResponse(BaseModel):
    id: int
    equipe_encontro_id: int
    pessoa_id: int | None
    vinculo_conjugal_id: int | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
