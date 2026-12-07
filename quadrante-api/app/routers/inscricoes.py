from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import (
    Inscricao,
    Encontro,
    EquipeEncontro,
    Pessoa,
    VinculoConjugal
)
from app.schemas import (
    InscricaoCreate,
    InscricaoUpdate,
    InscricaoResponse
)

router = APIRouter(
    prefix="/inscricoes",
    tags=["Inscrições"]
)


# CADASTRAR inscrição
@router.post("/", response_model=InscricaoResponse, status_code=201)
def criar_inscricao(
    dados: InscricaoCreate,
    db: Session = Depends(get_db)
):
    encontro = db.query(Encontro).filter(
        Encontro.id == dados.encontro_id
    ).first()

    if not encontro:
        raise HTTPException(status_code=404, detail="Encontro não encontrado")

    if not encontro.inscricoes_abertas:
        raise HTTPException(status_code=400, detail="Inscrições encerradas")

    equipe = db.query(EquipeEncontro).filter(
        EquipeEncontro.id == dados.equipe_encontro_id,
        EquipeEncontro.encontro_id == dados.encontro_id
    ).first()

    if not equipe:
        raise HTTPException(
            status_code=404,
            detail="Equipe não encontrada nesta edição"
        )

    # VALIDAR inscrição individual
    if dados.tipo_participacao == "Individual":

        if dados.pessoa_id is None or dados.vinculo_conjugal_id is not None:
            raise HTTPException(
                status_code=400,
                detail="Inscrição individual exige pessoa_id e não aceita vinculo_conjugal_id"
            )

        pessoa = db.query(Pessoa).filter(
            Pessoa.id == dados.pessoa_id
        ).first()

        if not pessoa:
            raise HTTPException(status_code=404, detail="Pessoa não encontrada")

        # Verifica inscrição individual duplicada
        existente = db.query(Inscricao).filter(
            Inscricao.encontro_id == dados.encontro_id,
            Inscricao.pessoa_id == dados.pessoa_id
        ).first()

        if existente:
            raise HTTPException(
                status_code=409,
                detail="Esta pessoa já possui inscrição neste encontro"
            )

        # Verifica se a pessoa já está inscrita como parte de um casal
        vinculo = db.query(VinculoConjugal).filter(
            VinculoConjugal.ativo == True,
            (
                (VinculoConjugal.pessoa_feminina_id == dados.pessoa_id) |
                (VinculoConjugal.pessoa_masculina_id == dados.pessoa_id)
            )
        ).first()

        if vinculo:
            casal_inscrito = db.query(Inscricao).filter(
                Inscricao.encontro_id == dados.encontro_id,
                Inscricao.vinculo_conjugal_id == vinculo.id
            ).first()

            if casal_inscrito:
                raise HTTPException(
                    status_code=409,
                    detail="Esta pessoa já está inscrita como integrante de um casal"
                )

    # VALIDAR inscrição de casal
    elif dados.tipo_participacao == "Casal":

        if dados.vinculo_conjugal_id is None or dados.pessoa_id is not None:
            raise HTTPException(
                status_code=400,
                detail="Inscrição de casal exige vinculo_conjugal_id e não aceita pessoa_id"
            )

        vinculo = db.query(VinculoConjugal).filter(
            VinculoConjugal.id == dados.vinculo_conjugal_id,
            VinculoConjugal.ativo == True
        ).first()

        if not vinculo:
            raise HTTPException(
                status_code=404,
                detail="Vínculo conjugal não encontrado ou inativo"
            )

        # Verifica se o casal já está inscrito
        existente = db.query(Inscricao).filter(
            Inscricao.encontro_id == dados.encontro_id,
            Inscricao.vinculo_conjugal_id == dados.vinculo_conjugal_id
        ).first()

        if existente:
            raise HTTPException(
                status_code=409,
                detail="Este casal já possui inscrição neste encontro"
            )

        # Verifica se algum dos cônjuges já está inscrito individualmente
        pessoa_inscrita = db.query(Inscricao).filter(
            Inscricao.encontro_id == dados.encontro_id,
            Inscricao.pessoa_id.in_([
                vinculo.pessoa_feminina_id,
                vinculo.pessoa_masculina_id
            ])
        ).first()

        if pessoa_inscrita:
            raise HTTPException(
                status_code=409,
                detail="Um dos integrantes deste casal já possui inscrição individual"
            )

    nova_inscricao = Inscricao(**dados.model_dump())

    db.add(nova_inscricao)

    try:
        db.commit()
        db.refresh(nova_inscricao)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível cadastrar: existe uma inscrição duplicada ou um vínculo inválido"
        )

    return nova_inscricao


# LISTAR inscrições
@router.get("/", response_model=list[InscricaoResponse])
def listar_inscricoes(
    encontro_id: int | None = None,
    db: Session = Depends(get_db)
):
    consulta = db.query(Inscricao)

    if encontro_id is not None:
        consulta = consulta.filter(
            Inscricao.encontro_id == encontro_id
        )

    return consulta.order_by(Inscricao.id).all()


# CONSULTAR inscrição por ID
@router.get("/{inscricao_id}", response_model=InscricaoResponse)
def buscar_inscricao(
    inscricao_id: int,
    db: Session = Depends(get_db)
):
    inscricao = db.query(Inscricao).filter(
        Inscricao.id == inscricao_id
    ).first()

    if not inscricao:
        raise HTTPException(status_code=404, detail="Inscrição não encontrada")

    return inscricao


# ATUALIZAR equipe da inscrição
@router.patch("/{inscricao_id}", response_model=InscricaoResponse)
def atualizar_inscricao(
    inscricao_id: int,
    dados: InscricaoUpdate,
    db: Session = Depends(get_db)
):
    inscricao = db.query(Inscricao).filter(
        Inscricao.id == inscricao_id
    ).first()

    if not inscricao:
        raise HTTPException(status_code=404, detail="Inscrição não encontrada")

    encontro = db.query(Encontro).filter(
        Encontro.id == inscricao.encontro_id
    ).first()

    if not encontro.inscricoes_abertas:
        raise HTTPException(status_code=400, detail="Inscrições encerradas")

    alteracoes = dados.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    if "equipe_encontro_id" in alteracoes:
        equipe = db.query(EquipeEncontro).filter(
            EquipeEncontro.id == alteracoes["equipe_encontro_id"],
            EquipeEncontro.encontro_id == inscricao.encontro_id
        ).first()

        if not equipe:
            raise HTTPException(
                status_code=404,
                detail="Equipe não encontrada nesta edição"
            )

    for campo, valor in alteracoes.items():
        setattr(inscricao, campo, valor)

    db.commit()
    db.refresh(inscricao)

    return inscricao


# EXCLUIR inscrição
@router.delete("/{inscricao_id}")
def excluir_inscricao(
    inscricao_id: int,
    db: Session = Depends(get_db)
):
    inscricao = db.query(Inscricao).filter(
        Inscricao.id == inscricao_id
    ).first()

    if not inscricao:
        raise HTTPException(status_code=404, detail="Inscrição não encontrada")

    encontro = db.query(Encontro).filter(
        Encontro.id == inscricao.encontro_id
    ).first()

    if not encontro.inscricoes_abertas:
        raise HTTPException(status_code=400, detail="Inscrições encerradas")

    db.delete(inscricao)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não é possível excluir: existem registros vinculados à inscrição"
        )

    return {"mensagem": "Inscrição excluída com sucesso"}