from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import Equipe
from app.schemas import EquipeCreate, EquipeUpdate, EquipeResponse

router = APIRouter(
    prefix="/equipes",
    tags=["Equipes"]
)

@router.post("", response_model=EquipeResponse, status_code=201)
def criar_equipe(
    dados: EquipeCreate,
    db: Session = Depends(get_db)
):
    equipe = Equipe(
        nome=dados.nome
    )

    db.add(equipe)

    try:
        db.commit()
        db.refresh(equipe)
        return equipe

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Já existe uma equipe com esse nome."
        )


@router.get("", response_model=list[EquipeResponse])
def listar_equipes(db: Session = Depends(get_db)):
    equipes = db.query(Equipe).order_by(
        Equipe.nome.asc()
    ).all()

    return equipes

@router.get("/{equipe_id}", response_model=EquipeResponse)
def consultar_equipe(
    equipe_id: int,
    db: Session = Depends(get_db)
):
    equipe = db.query(Equipe).filter(
        Equipe.id == equipe_id
    ).first()

    if equipe is None:
        raise HTTPException(
            status_code=404,
            detail="Equipe não encontrada."
        )

    return equipe

@router.patch("/{equipe_id}", response_model=EquipeResponse)
def atualizar_equipe(
    equipe_id: int,
    dados: EquipeUpdate,
    db: Session = Depends(get_db)
):
    equipe = db.query(Equipe).filter(Equipe.id == equipe_id).first()

    if not equipe:
        raise HTTPException(
            status_code=404,
            detail="Equipe não encontrada"
        )

    dados_atualizacao = dados.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    for campo, valor in dados_atualizacao.items():
        setattr(equipe, campo, valor)

    try:
        db.commit()
        db.refresh(equipe)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Já existe uma equipe com esse nome"
        )

    return equipe

@router.delete("/{equipe_id}")
def excluir_equipe(
    equipe_id: int,
    db: Session = Depends(get_db)
):
    equipe = db.query(Equipe).filter(Equipe.id == equipe_id).first()

    if not equipe:
        raise HTTPException(
            status_code=404,
            detail="Equipe não encontrada"
        )

    try:
        db.delete(equipe)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não é possível excluir esta equipe porque ela possui vínculos cadastrados"
        )

    return {"mensagem": "Equipe excluída com sucesso"}
