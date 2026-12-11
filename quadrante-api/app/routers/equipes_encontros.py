from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import EquipeEncontro, Encontro, Equipe
from app.schemas import EquipeEncontroCreate, EquipeEncontroUpdate, EquipeEncontroResponse

router = APIRouter(prefix="/equipes-encontros", tags=["Equipes por Encontro"])


def _completar_associacoes(db: Session) -> None:
    """Backfill idempotente: associa equipes faltantes a todos os encontros."""
    existentes = set(db.query(EquipeEncontro.encontro_id, EquipeEncontro.equipe_id).all())
    encontros = db.query(Encontro).all()
    equipes = db.query(Equipe).all()
    faltantes = [
        EquipeEncontro(encontro_id=encontro.id, equipe_id=equipe.id, nome_no_encontro=equipe.nome)
        for encontro in encontros for equipe in equipes
        if (encontro.id, equipe.id) not in existentes
    ]
    if faltantes:
        db.add_all(faltantes)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            # Em caso de duas requisições simultâneas, a restrição única protege os dados.


@router.post("/", response_model=EquipeEncontroResponse, status_code=201)
def criar_equipe_encontro(dados: EquipeEncontroCreate, db: Session = Depends(get_db)):
    encontro = db.query(Encontro).filter(Encontro.id == dados.encontro_id).first()
    if not encontro:
        raise HTTPException(status_code=404, detail="Encontro não encontrado.")
    equipe = db.query(Equipe).filter(Equipe.id == dados.equipe_id).first()
    if not equipe:
        raise HTTPException(status_code=404, detail="Equipe não encontrada.")
    nova = EquipeEncontro(**dados.model_dump())
    db.add(nova)
    try:
        db.commit()
        db.refresh(nova)
        return nova
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Esta equipe já está associada a esse encontro.")


@router.get("/", response_model=list[EquipeEncontroResponse])
def listar_equipes_encontros(encontro_id: int | None = None, db: Session = Depends(get_db)):
    _completar_associacoes(db)
    consulta = db.query(EquipeEncontro)
    if encontro_id is not None:
        consulta = consulta.filter(EquipeEncontro.encontro_id == encontro_id)
    return consulta.order_by(EquipeEncontro.nome_no_encontro).all()


@router.get("/{associacao_id}", response_model=EquipeEncontroResponse)
def buscar_equipe_encontro(associacao_id: int, db: Session = Depends(get_db)):
    associacao = db.query(EquipeEncontro).filter(EquipeEncontro.id == associacao_id).first()
    if not associacao:
        raise HTTPException(status_code=404, detail="Associação não encontrada.")
    return associacao


@router.patch("/{associacao_id}", response_model=EquipeEncontroResponse)
def atualizar_equipe_encontro(associacao_id: int, dados: EquipeEncontroUpdate, db: Session = Depends(get_db)):
    associacao = db.query(EquipeEncontro).filter(EquipeEncontro.id == associacao_id).first()
    if not associacao:
        raise HTTPException(status_code=404, detail="Associação não encontrada.")
    for campo, valor in dados.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(associacao, campo, valor)
    try:
        db.commit()
        db.refresh(associacao)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Não foi possível atualizar esta associação.")
    return associacao


@router.delete("/{associacao_id}")
def excluir_equipe_encontro(associacao_id: int, db: Session = Depends(get_db)):
    associacao = db.query(EquipeEncontro).filter(EquipeEncontro.id == associacao_id).first()
    if not associacao:
        raise HTTPException(status_code=404, detail="Associação não encontrada.")
    db.delete(associacao)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Não é possível excluir: existem registros vinculados a esta associação.")
    return {"mensagem": "Associação excluída com sucesso."}
