from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import Encontro
from app.schemas import EncontroCreate, EncontroUpdate, EncontroResponse

router = APIRouter(
    prefix="/encontros",
    tags=["Encontros"]
)

@router.post("", response_model=EncontroResponse, status_code=201)
def criar_encontro(
    dados: EncontroCreate,
    db: Session = Depends(get_db)
):
    encontro = Encontro(
        nome=dados.nome,
        numero_edicao=dados.numero_edicao,
        ano=dados.ano,
        inscricoes_abertas=dados.inscricoes_abertas
    )

    db.add(encontro)

    try:
        db.commit()
        db.refresh(encontro)
        return encontro

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Já existe um encontro com esse número de edição e ano."
        )


@router.get("", response_model=list[EncontroResponse])
def listar_encontros(db: Session = Depends(get_db)):
    encontros = db.query(Encontro).order_by(
        Encontro.ano.desc()
    ).all()

    return encontros


@router.get("/{encontro_id}", response_model=EncontroResponse)
def consultar_encontro(
    encontro_id: int,
    db: Session = Depends(get_db)
):
    encontro = db.query(Encontro).filter(
        Encontro.id == encontro_id
    ).first()

    if encontro is None:
        raise HTTPException(
            status_code=404,
            detail="Encontro não encontrado."
        )

    return encontro


@router.patch("/{encontro_id}", response_model=EncontroResponse)
def atualizar_encontro(
    encontro_id: int,
    dados: EncontroUpdate,
    db: Session = Depends(get_db)
):
    encontro = db.query(Encontro).filter(
        Encontro.id == encontro_id
    ).first()

    if encontro is None:
        raise HTTPException(
            status_code=404,
            detail="Encontro não encontrado."
        )

    atualizacoes = dados.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    for campo, valor in atualizacoes.items():
        setattr(encontro, campo, valor)

    try:
        db.commit()
        db.refresh(encontro)
        return encontro

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Já existe um encontro com esse número de edição e ano."
        )


@router.delete("/{encontro_id}")
def excluir_encontro(
    encontro_id: int,
    db: Session = Depends(get_db)
):
    encontro = db.query(Encontro).filter(
        Encontro.id == encontro_id
    ).first()

    if encontro is None:
        raise HTTPException(
            status_code=404,
            detail="Encontro não encontrado."
        )

    try:
        db.delete(encontro)
        db.commit()

        return {
            "mensagem": "Encontro excluído com sucesso."
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não é possível excluir este encontro porque existem registros vinculados a ele."
        )

