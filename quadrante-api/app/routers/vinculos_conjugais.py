from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import or_
from sqlalchemy.orm import aliased

from app.database import get_db
from app.models import Pessoa, VinculoConjugal
from app.schemas import (
    VinculoConjugalCreate,
    VinculoConjugalResponse,
    VinculoConjugalDetalheResponse,
    VinculoConjugalEncerrar
)

router = APIRouter(
    prefix="/vinculos-conjugais",
    tags=["Vínculos Conjugais"]
)

@router.post(
    "",
    response_model=VinculoConjugalResponse,
    status_code=201
)
def cadastrar_vinculo(
    dados: VinculoConjugalCreate,
    db: Session = Depends(get_db)
):
    # Verifica se as duas pessoas são diferentes
    if dados.pessoa_feminina_id == dados.pessoa_masculina_id:
        raise HTTPException(
            status_code=400,
            detail="As pessoas do vínculo devem ser diferentes."
        )

    # Busca a pessoa feminina
    pessoa_feminina = db.query(Pessoa).filter(
        Pessoa.id == dados.pessoa_feminina_id
    ).first()

    # Busca a pessoa masculina
    pessoa_masculina = db.query(Pessoa).filter(
        Pessoa.id == dados.pessoa_masculina_id
    ).first()

    # Verifica se ambas existem
    if pessoa_feminina is None or pessoa_masculina is None:
        raise HTTPException(
            status_code=404,
            detail="Uma ou ambas as pessoas não foram encontradas."
        )

    # Cria o objeto do vínculo
    novo_vinculo = VinculoConjugal(**dados.model_dump())

    try:
        db.add(novo_vinculo)
        db.commit()
        db.refresh(novo_vinculo)
        return novo_vinculo

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível cadastrar o vínculo. Verifique se alguma pessoa já possui outro vínculo ativo."
        )

@router.get(
    "/{vinculo_id}",
    response_model=VinculoConjugalDetalheResponse
)
def consultar_vinculo(
    vinculo_id: int,
    db: Session = Depends(get_db)
):
    pessoa_feminina = aliased(Pessoa)
    pessoa_masculina = aliased(Pessoa)

    resultado = (
        db.query(
            VinculoConjugal.id,
            VinculoConjugal.pessoa_feminina_id,
            pessoa_feminina.nome_completo.label("nome_feminino"),
            VinculoConjugal.pessoa_masculina_id,
            pessoa_masculina.nome_completo.label("nome_masculino"),
            VinculoConjugal.data_casamento,
            VinculoConjugal.ativo
        )
        .join(
            pessoa_feminina,
            pessoa_feminina.id == VinculoConjugal.pessoa_feminina_id
        )
        .join(
            pessoa_masculina,
            pessoa_masculina.id == VinculoConjugal.pessoa_masculina_id
        )
        .filter(VinculoConjugal.id == vinculo_id)
        .first()
    )

    if resultado is None:
        raise HTTPException(
            status_code=404,
            detail="Vínculo conjugal não encontrado."
        )

    return dict(resultado._mapping)

@router.get(
    "/cpf/{cpf}",
    response_model=VinculoConjugalDetalheResponse
)
def consultar_vinculo_por_cpf(
    cpf: str,
    db: Session = Depends(get_db)
):
    pessoa_feminina = aliased(Pessoa)
    pessoa_masculina = aliased(Pessoa)

    resultado = (
        db.query(
            VinculoConjugal.id,
            VinculoConjugal.pessoa_feminina_id,
            pessoa_feminina.nome_completo.label("nome_feminino"),
            VinculoConjugal.pessoa_masculina_id,
            pessoa_masculina.nome_completo.label("nome_masculino"),
            VinculoConjugal.data_casamento,
            VinculoConjugal.ativo
        )
        .join(
            pessoa_feminina,
            pessoa_feminina.id == VinculoConjugal.pessoa_feminina_id
        )
        .join(
            pessoa_masculina,
            pessoa_masculina.id == VinculoConjugal.pessoa_masculina_id
        )
        .filter(
            or_(
                pessoa_feminina.cpf == cpf,
                pessoa_masculina.cpf == cpf
            ),
            VinculoConjugal.ativo.is_(True)
        )
        .first()
    )

    if resultado is None:
        raise HTTPException(
            status_code=404,
            detail="Vínculo conjugal ativo não encontrado."
        )

    return dict(resultado._mapping)


@router.get(
    "",
    response_model=list[VinculoConjugalDetalheResponse]
)
def listar_vinculos(db: Session = Depends(get_db)):

    pessoa_feminina = aliased(Pessoa)
    pessoa_masculina = aliased(Pessoa)

    resultados = (
        db.query(
            VinculoConjugal.id,
            VinculoConjugal.pessoa_feminina_id,
            pessoa_feminina.nome_completo.label("nome_feminino"),
            VinculoConjugal.pessoa_masculina_id,
            pessoa_masculina.nome_completo.label("nome_masculino"),
            VinculoConjugal.data_casamento,
            VinculoConjugal.ativo
        )
        .join(
            pessoa_feminina,
            pessoa_feminina.id == VinculoConjugal.pessoa_feminina_id
        )
        .join(
            pessoa_masculina,
            pessoa_masculina.id == VinculoConjugal.pessoa_masculina_id
        )
        .order_by(VinculoConjugal.id)
        .all()
    )

    return [dict(resultado._mapping) for resultado in resultados]

@router.patch("/{vinculo_id}/encerrar")
def encerrar_vinculo(
    vinculo_id: int,
    dados: VinculoConjugalEncerrar,
    db: Session = Depends(get_db)
):
    vinculo = db.query(VinculoConjugal).filter(
        VinculoConjugal.id == vinculo_id
    ).first()

    if vinculo is None:
        raise HTTPException(
            status_code=404,
            detail="Vínculo conjugal não encontrado."
        )

    if not vinculo.ativo:
        raise HTTPException(
            status_code=409,
            detail="Este vínculo conjugal já está encerrado."
        )

    vinculo.ativo = False
    vinculo.data_fim = dados.data_fim

    try:
        db.commit()
        db.refresh(vinculo)
        return {
            "mensagem": "Vínculo conjugal encerrado com sucesso.",
            "vinculo": vinculo
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível encerrar o vínculo conjugal."
        )