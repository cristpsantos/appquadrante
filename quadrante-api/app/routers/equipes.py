from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models import Equipe, Inscricao, AlocacaoEquipe, CoordenacaoEquipe
from app.schemas import EquipeCreate, EquipeUpdate, EquipeResponse

router = APIRouter(prefix="/equipes", tags=["Equipes"])

@router.post("", response_model=EquipeResponse, status_code=201)
def criar_equipe(dados: EquipeCreate, db: Session = Depends(get_db)):
    equipe = Equipe(nome=dados.nome)
    db.add(equipe)
    try: db.commit(); db.refresh(equipe)
    except IntegrityError: db.rollback(); raise HTTPException(409, "Já existe uma equipe com esse nome.")
    return equipe

@router.get("", response_model=list[EquipeResponse])
def listar_equipes(ativas: bool | None = None, db: Session = Depends(get_db)):
    q = db.query(Equipe)
    if ativas is True: q = q.filter(Equipe.ativo.is_(True))
    elif ativas is False: q = q.filter(Equipe.ativo.is_(False))
    return q.order_by(Equipe.nome.asc()).all()

@router.get("/{equipe_id}", response_model=EquipeResponse)
def consultar_equipe(equipe_id: int, db: Session = Depends(get_db)):
    equipe = db.query(Equipe).filter(Equipe.id == equipe_id).first()
    if not equipe: raise HTTPException(404, "Equipe não encontrada.")
    return equipe

@router.patch("/{equipe_id}", response_model=EquipeResponse)
def atualizar_equipe(equipe_id: int, dados: EquipeUpdate, db: Session = Depends(get_db)):
    equipe = db.query(Equipe).filter(Equipe.id == equipe_id).first()
    if not equipe: raise HTTPException(404, "Equipe não encontrada.")
    for campo, valor in dados.model_dump(exclude_unset=True, exclude_none=True).items(): setattr(equipe, campo, valor)
    try: db.commit(); db.refresh(equipe)
    except IntegrityError: db.rollback(); raise HTTPException(409, "Já existe uma equipe com esse nome.")
    return equipe

@router.delete("/{equipe_id}")
def excluir_equipe(equipe_id: int, db: Session = Depends(get_db)):
    equipe = db.query(Equipe).filter(Equipe.id == equipe_id).first()
    if not equipe: raise HTTPException(404, "Equipe não encontrada.")
    utilizada = any([
        db.query(Inscricao.id).filter(Inscricao.equipe_id == equipe_id).first(),
        db.query(AlocacaoEquipe.id).filter(AlocacaoEquipe.equipe_id == equipe_id).first(),
        db.query(CoordenacaoEquipe.id).filter(CoordenacaoEquipe.equipe_id == equipe_id).first(),
    ])
    if utilizada:
        raise HTTPException(409, "Esta equipe já foi utilizada. Em vez de excluir, inative-a para preservar os registros existentes.")
    db.delete(equipe)
    try: db.commit()
    except IntegrityError: db.rollback(); raise HTTPException(409, "Não foi possível excluir esta equipe porque existem vínculos cadastrados.")
    return {"mensagem": "Equipe excluída com sucesso."}
