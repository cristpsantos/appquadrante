from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models import CoordenacaoEquipe, Encontro, Equipe, Pessoa, VinculoConjugal
from app.schemas import CoordenacaoEquipeCreate, CoordenacaoEquipeUpdate, CoordenacaoEquipeResponse

router = APIRouter(prefix="/coordenacoes-equipes", tags=["Coordenações de Equipes"])


def _validar_participantes(pessoa_id, vinculo_id, db):
    if (pessoa_id is None) == (vinculo_id is None): raise HTTPException(400, "Informe uma pessoa ou um vínculo conjugal, nunca os dois.")
    if pessoa_id is not None and not db.query(Pessoa).filter(Pessoa.id == pessoa_id).first(): raise HTTPException(404, "Pessoa não encontrada")
    if vinculo_id is not None and not db.query(VinculoConjugal).filter(VinculoConjugal.id == vinculo_id, VinculoConjugal.ativo.is_(True)).first(): raise HTTPException(404, "Vínculo conjugal ativo não encontrado")


def _validar_destino(encontro_id, equipe_id, db):
    if not db.query(Encontro.id).filter(Encontro.id == encontro_id).first(): raise HTTPException(404, "Encontro não encontrado")
    if not db.query(Equipe.id).filter(Equipe.id == equipe_id, Equipe.ativo.is_(True)).first(): raise HTTPException(404, "Equipe não encontrada ou inativa")


@router.post("/", response_model=CoordenacaoEquipeResponse, status_code=201)
def criar_coordenacao(dados: CoordenacaoEquipeCreate, db: Session = Depends(get_db)):
    _validar_destino(dados.encontro_id, dados.equipe_id, db); _validar_participantes(dados.pessoa_id, dados.vinculo_conjugal_id, db)
    item = CoordenacaoEquipe(**dados.model_dump()); db.add(item)
    try: db.commit(); db.refresh(item)
    except IntegrityError: db.rollback(); raise HTTPException(409, "Essa equipe já possui uma coordenação neste encontro.")
    return item


@router.get("/", response_model=list[CoordenacaoEquipeResponse])
def listar_coordenacoes(encontro_id: int | None = None, equipe_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(CoordenacaoEquipe)
    if encontro_id is not None: q = q.filter(CoordenacaoEquipe.encontro_id == encontro_id)
    if equipe_id is not None: q = q.filter(CoordenacaoEquipe.equipe_id == equipe_id)
    return q.order_by(CoordenacaoEquipe.id).all()


@router.get("/{coordenacao_id}", response_model=CoordenacaoEquipeResponse)
def buscar_coordenacao(coordenacao_id: int, db: Session = Depends(get_db)):
    item = db.query(CoordenacaoEquipe).filter(CoordenacaoEquipe.id == coordenacao_id).first()
    if not item: raise HTTPException(404, "Coordenação não encontrada")
    return item


@router.patch("/{coordenacao_id}", response_model=CoordenacaoEquipeResponse)
def atualizar_coordenacao(coordenacao_id: int, dados: CoordenacaoEquipeUpdate, db: Session = Depends(get_db)):
    item = db.query(CoordenacaoEquipe).filter(CoordenacaoEquipe.id == coordenacao_id).first()
    if not item: raise HTTPException(404, "Coordenação não encontrada")
    alteracoes = dados.model_dump(exclude_unset=True)
    pessoa_id = alteracoes.get("pessoa_id", item.pessoa_id); vinculo_id = alteracoes.get("vinculo_conjugal_id", item.vinculo_conjugal_id)
    _validar_participantes(pessoa_id, vinculo_id, db)
    for campo, valor in alteracoes.items(): setattr(item, campo, valor)
    try: db.commit(); db.refresh(item)
    except IntegrityError: db.rollback(); raise HTTPException(409, "Não foi possível atualizar a coordenação.")
    return item


@router.delete("/{coordenacao_id}")
def excluir_coordenacao(coordenacao_id: int, db: Session = Depends(get_db)):
    item = db.query(CoordenacaoEquipe).filter(CoordenacaoEquipe.id == coordenacao_id).first()
    if not item: raise HTTPException(404, "Coordenação não encontrada")
    db.delete(item)
    try: db.commit()
    except IntegrityError: db.rollback(); raise HTTPException(409, "Não foi possível excluir essa coordenação.")
    return {"mensagem": "Coordenação excluída com sucesso"}
