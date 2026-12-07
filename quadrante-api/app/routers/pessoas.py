from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import Pessoa
from app.schemas import PessoaCreate, PessoaResponse, PessoaUpdate


router = APIRouter(
    prefix="/pessoas",
    tags=["Pessoas"]
)

@router.post("",response_model=PessoaResponse, status_code=201)
def cadastrar_pessoa(
    pessoa: PessoaCreate,
    db: Session = Depends(get_db)
):
    nova_pessoa = Pessoa(**pessoa.model_dump())

    try:
        db.add(nova_pessoa)
        db.commit()
        db.refresh(nova_pessoa)

        return nova_pessoa

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Este CPF já está cadastrado."
        )


@router.get("/{cpf}", response_model=PessoaResponse)
def consultar_pessoa(cpf: str, db: Session = Depends(get_db)):

    pessoa = db.query(Pessoa).filter(Pessoa.cpf == cpf).first()

    if pessoa is None:
        raise HTTPException(
            status_code=404,
            detail="Pessoa não encontrada."
        )

    return pessoa


@router.get("", response_model=list[PessoaResponse])
def listar_pessoas(db: Session = Depends(get_db)):

    pessoas = db.query(Pessoa).order_by(Pessoa.nome_completo).all()

    return pessoas

@router.patch("/{cpf}", response_model=PessoaResponse)
def atualizar_pessoa(
    cpf: str,
    dados: PessoaUpdate,
    db: Session = Depends(get_db)
):
    pessoa = db.query(Pessoa).filter(Pessoa.cpf == cpf).first()

    if pessoa is None:
        raise HTTPException(
            status_code=404,
            detail="Pessoa não encontrada."
        )

    dados_atualizacao = dados.model_dump(exclude_unset=True)

    if not dados_atualizacao:
        raise HTTPException(
            status_code=400,
            detail="Informe pelo menos um campo para atualizar."
        )

    for campo, valor in dados_atualizacao.items():
        setattr(pessoa, campo, valor)

    try:
        db.commit()
        db.refresh(pessoa)
        return pessoa

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível atualizar. Verifique se o CPF já está cadastrado."
        )

@router.delete("/{cpf}")
def excluir_pessoa(cpf: str, db: Session = Depends(get_db)):

    pessoa = db.query(Pessoa).filter(Pessoa.cpf == cpf).first()

    if pessoa is None:
        raise HTTPException(
            status_code=404,
            detail="Pessoa não encontrada."
        )

    try:
        db.delete(pessoa)
        db.commit()

        return {
            "mensagem": "Pessoa excluída com sucesso."
        }

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Não é possível excluir esta pessoa porque existem vínculos associados."
        )