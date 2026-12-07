
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import (
    CoordenacaoEquipe,
    EquipeEncontro,
    Pessoa,
    VinculoConjugal
)
from app.schemas import (
    CoordenacaoEquipeCreate,
    CoordenacaoEquipeUpdate,
    CoordenacaoEquipeResponse
)

router = APIRouter(
    prefix="/coordenacoes-equipes",
    tags=["Coordenações de Equipes"]
)


# CADASTRAR COORDENAÇÃO
@router.post("/", response_model=CoordenacaoEquipeResponse, status_code=201)
def criar_coordenacao(
    dados: CoordenacaoEquipeCreate,
    db: Session = Depends(get_db)
):

    equipe = db.query(EquipeEncontro).filter(
        EquipeEncontro.id == dados.equipe_encontro_id
    ).first()

    if not equipe:
        raise HTTPException(
            status_code=404,
            detail="Equipe do encontro não encontrada"
        )

    if (dados.pessoa_id is None) == (dados.vinculo_conjugal_id is None):
        raise HTTPException(
            status_code=400,
            detail="Informe uma pessoa ou um vínculo conjugal, nunca os dois"
        )

    if dados.pessoa_id is not None:
        pessoa = db.query(Pessoa).filter(
            Pessoa.id == dados.pessoa_id
        ).first()

        if not pessoa:
            raise HTTPException(status_code=404, detail="Pessoa não encontrada")

    if dados.vinculo_conjugal_id is not None:
        vinculo = db.query(VinculoConjugal).filter(
            VinculoConjugal.id == dados.vinculo_conjugal_id,
            VinculoConjugal.ativo == True
        ).first()

        if not vinculo:
            raise HTTPException(
                status_code=404,
                detail="Vínculo conjugal ativo não encontrado"
            )

    nova_coordenacao = CoordenacaoEquipe(**dados.model_dump())

    db.add(nova_coordenacao)

    try:
        db.commit()
        db.refresh(nova_coordenacao)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Essa equipe já possui uma coordenação ou os dados violam uma restrição do banco"
        )

    return nova_coordenacao


# LISTAR COORDENAÇÕES
@router.get("/", response_model=list[CoordenacaoEquipeResponse])
def listar_coordenacoes(
    equipe_encontro_id: int | None = None,
    db: Session = Depends(get_db)
):

    consulta = db.query(CoordenacaoEquipe)

    if equipe_encontro_id is not None:
        consulta = consulta.filter(
            CoordenacaoEquipe.equipe_encontro_id == equipe_encontro_id
        )

    return consulta.order_by(CoordenacaoEquipe.id).all()


# BUSCAR COORDENAÇÃO POR ID
@router.get("/{coordenacao_id}", response_model=CoordenacaoEquipeResponse)
def buscar_coordenacao(
    coordenacao_id: int,
    db: Session = Depends(get_db)
):

    coordenacao = db.query(CoordenacaoEquipe).filter(
        CoordenacaoEquipe.id == coordenacao_id
    ).first()

    if not coordenacao:
        raise HTTPException(
            status_code=404,
            detail="Coordenação não encontrada"
        )

    return coordenacao


# ALTERAR COORDENAÇÃO
@router.patch("/{coordenacao_id}", response_model=CoordenacaoEquipeResponse)
def atualizar_coordenacao(
    coordenacao_id: int,
    dados: CoordenacaoEquipeUpdate,
    db: Session = Depends(get_db)
):

    coordenacao = db.query(CoordenacaoEquipe).filter(
        CoordenacaoEquipe.id == coordenacao_id
    ).first()

    if not coordenacao:
        raise HTTPException(
            status_code=404,
            detail="Coordenação não encontrada"
        )

    alteracoes = dados.model_dump(exclude_unset=True)

    nova_pessoa_id = alteracoes.get("pessoa_id", coordenacao.pessoa_id)
    novo_vinculo_id = alteracoes.get(
        "vinculo_conjugal_id",
        coordenacao.vinculo_conjugal_id
    )

    if (nova_pessoa_id is None) == (novo_vinculo_id is None):
        raise HTTPException(
            status_code=400,
            detail="A coordenação deve ter exatamente uma pessoa ou um casal"
        )

    if nova_pessoa_id is not None:
        pessoa = db.query(Pessoa).filter(
            Pessoa.id == nova_pessoa_id
        ).first()

        if not pessoa:
            raise HTTPException(status_code=404, detail="Pessoa não encontrada")

    if novo_vinculo_id is not None:
        vinculo = db.query(VinculoConjugal).filter(
            VinculoConjugal.id == novo_vinculo_id,
            VinculoConjugal.ativo == True
        ).first()

        if not vinculo:
            raise HTTPException(
                status_code=404,
                detail="Vínculo conjugal ativo não encontrado"
            )

    for campo, valor in alteracoes.items():
        setattr(coordenacao, campo, valor)

    try:
        db.commit()
        db.refresh(coordenacao)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Essa equipe já possui uma coordenação ou os dados violam uma restrição do banco"
        )

    return coordenacao


# EXCLUIR COORDENAÇÃO
@router.delete("/{coordenacao_id}")
def excluir_coordenacao(
    coordenacao_id: int,
    db: Session = Depends(get_db)
):

    coordenacao = db.query(CoordenacaoEquipe).filter(
        CoordenacaoEquipe.id == coordenacao_id
    ).first()

    if not coordenacao:
        raise HTTPException(
            status_code=404,
            detail="Coordenação não encontrada"
        )

    db.delete(coordenacao)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível excluir essa coordenação porque existem vínculos relacionados"
        )

    return {"mensagem": "Coordenação excluída com sucesso"}
