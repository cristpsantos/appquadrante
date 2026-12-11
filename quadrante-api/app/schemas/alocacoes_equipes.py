from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class AlocacaoEquipeCreate(BaseModel):
    encontro_id: int
    equipe_id: int
    tipo_alocacao: str = Field(pattern="^(Individual|Casal)$")
    pessoa_id: int | None = None
    vinculo_conjugal_id: int | None = None

class AlocacaoEquipeUpdate(BaseModel):
    equipe_id: int | None = None

class AlocacaoEquipeResponse(BaseModel):
    id: int
    encontro_id: int
    equipe_id: int
    tipo_alocacao: str
    pessoa_id: int | None
    vinculo_conjugal_id: int | None
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)
