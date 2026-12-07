
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import (
    AlocacaoEquipe,
    EquipeEncontro,
    Pessoa,
    VinculoConjugal
)
from app.schemas import (
    AlocacaoEquipeCreate,
    AlocacaoEquipeUpdate,
    AlocacaoEquipeResponse
)

router = APIRouter(
    prefix="/alocacoes-equipes",
    tags=["Alocações de Equipes"]
)


# CADASTRAR ALOCAÇÃO
@router.post("/", response_model=AlocacaoEquipeResponse, status_code=201)
def criar_alocacao(dados: AlocacaoEquipeCreate, db: Session = Depends(get_db)):

    equipe = db.query(EquipeEncontro).filter(
        EquipeEncontro.id == dados.equipe_encontro_id
    ).first()

    if not equipe:
        raise HTTPException(status_code=404, detail="Equipe do encontro não encontrada")

    if dados.tipo_alocacao == "Individual":

        if dados.pessoa_id is None or dados.vinculo_conjugal_id is not None:
            raise HTTPException(
                status_code=400,
                detail="Para alocação individual, informe somente pessoa_id"
            )

        pessoa = db.query(Pessoa).filter(
            Pessoa.id == dados.pessoa_id
        ).first()

        if not pessoa:
            raise HTTPException(status_code=404, detail="Pessoa não encontrada")

    elif dados.tipo_alocacao == "Casal":

        if dados.vinculo_conjugal_id is None or dados.pessoa_id is not None:
            raise HTTPException(
                status_code=400,
                detail="Para alocação de casal, informe somente vinculo_conjugal_id"
            )

        vinculo = db.query(VinculoConjugal).filter(
            VinculoConjugal.id == dados.vinculo_conjugal_id,
            VinculoConjugal.ativo == True
        ).first()

        if not vinculo:
            raise HTTPException(
                status_code=404,
                detail="Vínculo conjugal ativo não encontrado"
            )

    nova_alocacao = AlocacaoEquipe(**dados.model_dump())

    db.add(nova_alocacao)

    try:
        db.commit()
        db.refresh(nova_alocacao)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Essa pessoa ou casal já está alocado nessa equipe, ou os dados violam uma restrição do banco"
        )

    return nova_alocacao


# LISTAR ALOCAÇÕES
@router.get("/", response_model=list[AlocacaoEquipeResponse])
def listar_alocacoes(
    equipe_encontro_id: int | None = None,
    db: Session = Depends(get_db)
):
    consulta = db.query(AlocacaoEquipe)

    if equipe_encontro_id is not None:
        consulta = consulta.filter(
            AlocacaoEquipe.equipe_encontro_id == equipe_encontro_id
        )

    return consulta.order_by(AlocacaoEquipe.id).all()


# BUSCAR ALOCAÇÃO POR ID
@router.get("/{alocacao_id}", response_model=AlocacaoEquipeResponse)
def buscar_alocacao(alocacao_id: int, db: Session = Depends(get_db)):

    alocacao = db.query(AlocacaoEquipe).filter(
        AlocacaoEquipe.id == alocacao_id
    ).first()

    if not alocacao:
        raise HTTPException(status_code=404, detail="Alocação não encontrada")

    return alocacao


# ALTERAR EQUIPE DA ALOCAÇÃO
@router.patch("/{alocacao_id}", response_model=AlocacaoEquipeResponse)
def atualizar_alocacao(
    alocacao_id: int,
    dados: AlocacaoEquipeUpdate,
    db: Session = Depends(get_db)
):

    alocacao = db.query(AlocacaoEquipe).filter(
        AlocacaoEquipe.id == alocacao_id
    ).first()

    if not alocacao:
        raise HTTPException(status_code=404, detail="Alocação não encontrada")

    alteracoes = dados.model_dump(exclude_unset=True, exclude_none=True)

    if "equipe_encontro_id" in alteracoes:
        equipe = db.query(EquipeEncontro).filter(
            EquipeEncontro.id == alteracoes["equipe_encontro_id"]
        ).first()

        if not equipe:
            raise HTTPException(status_code=404, detail="Equipe do encontro não encontrada")

    for campo, valor in alteracoes.items():
        setattr(alocacao, campo, valor)

    try:
        db.commit()
        db.refresh(alocacao)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível alterar: essa alocação já existe na equipe informada"
        )

    return alocacao


# EXCLUIR ALOCAÇÃO
@router.delete("/{alocacao_id}")
def excluir_alocacao(alocacao_id: int, db: Session = Depends(get_db)):

    alocacao = db.query(AlocacaoEquipe).filter(
        AlocacaoEquipe.id == alocacao_id
    ).first()

    if not alocacao:
        raise HTTPException(status_code=404, detail="Alocação não encontrada")

    db.delete(alocacao)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível excluir essa alocação porque existem vínculos relacionados"
        )

    return {"mensagem": "Alocação excluída com sucesso"}
