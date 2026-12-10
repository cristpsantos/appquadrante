
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import (
    Inscricao,
    AlocacaoEquipe,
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


# CADASTRAR inscrição e criar alocação automaticamente
@router.post("/", response_model=InscricaoResponse, status_code=201)
def criar_inscricao(
    dados: InscricaoCreate,
    db: Session = Depends(get_db)
):
    encontro = db.query(Encontro).filter(
        Encontro.id == dados.encontro_id
    ).first()

    if not encontro:
        raise HTTPException(
            status_code=404,
            detail="Encontro não encontrado"
        )

    if not encontro.inscricoes_abertas:
        raise HTTPException(
            status_code=400,
            detail="Inscrições encerradas"
        )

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
            raise HTTPException(
                status_code=404,
                detail="Pessoa não encontrada"
            )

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
            VinculoConjugal.ativo.is_(True),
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
            VinculoConjugal.ativo.is_(True)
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

    else:
        raise HTTPException(
            status_code=400,
            detail="Tipo de participação inválido"
        )

    # CRIAR A INSCRIÇÃO
    nova_inscricao = Inscricao(**dados.model_dump())

    db.add(nova_inscricao)

    # CRIAR A ALOCAÇÃO AUTOMATICAMENTE
    nova_alocacao = AlocacaoEquipe(
        equipe_encontro_id=dados.equipe_encontro_id,
        tipo_alocacao=dados.tipo_participacao,
        pessoa_id=dados.pessoa_id,
        vinculo_conjugal_id=dados.vinculo_conjugal_id
    )

    db.add(nova_alocacao)

    # SALVAR AS DUAS OPERAÇÕES NA MESMA TRANSAÇÃO
    try:
        db.commit()
        db.refresh(nova_inscricao)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Não foi possível concluir a inscrição e sua alocação. Verifique se já existe um registro ou se os dados violam uma restrição do banco."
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


# CONSULTAR inscrição existente pelo CPF e pela edição atual
@router.get("/por-cpf/{cpf}")
def consultar_inscricao_por_cpf(
    cpf: str,
    encontro_id: int,
    db: Session = Depends(get_db)
):
    pessoa = db.query(Pessoa).filter(Pessoa.cpf == cpf).first()
    if not pessoa:
        raise HTTPException(status_code=404, detail="Pessoa não encontrada")

    encontro = db.query(Encontro).filter(Encontro.id == encontro_id).first()
    if not encontro:
        raise HTTPException(status_code=404, detail="Encontro não encontrado")

    # Primeiro procura uma inscrição individual da pessoa.
    inscricao = db.query(Inscricao).filter(
        Inscricao.encontro_id == encontro_id,
        Inscricao.pessoa_id == pessoa.id
    ).first()

    # Se não houver, procura a inscrição do casal por meio do vínculo ativo.
    vinculo = db.query(VinculoConjugal).filter(
        VinculoConjugal.ativo.is_(True),
        ((VinculoConjugal.pessoa_feminina_id == pessoa.id) |
         (VinculoConjugal.pessoa_masculina_id == pessoa.id))
    ).first()

    if not inscricao and vinculo:
        inscricao = db.query(Inscricao).filter(
            Inscricao.encontro_id == encontro_id,
            Inscricao.vinculo_conjugal_id == vinculo.id
        ).first()

    if not inscricao:
        raise HTTPException(status_code=404, detail="Não existe inscrição desta pessoa neste encontro")

    titular = pessoa
    conjuge = None
    if inscricao.tipo_participacao == "Casal":
        if not vinculo or vinculo.id != inscricao.vinculo_conjugal_id:
            vinculo = db.query(VinculoConjugal).filter(
                VinculoConjugal.id == inscricao.vinculo_conjugal_id
            ).first()
        if not vinculo:
            raise HTTPException(status_code=409, detail="Vínculo conjugal da inscrição não foi encontrado")
        id_conjuge = (vinculo.pessoa_masculina_id
                      if vinculo.pessoa_feminina_id == pessoa.id
                      else vinculo.pessoa_feminina_id)
        conjuge = db.query(Pessoa).filter(Pessoa.id == id_conjuge).first()
        if not conjuge:
            raise HTTPException(status_code=409, detail="Cadastro do cônjuge não foi encontrado")

    equipe = db.query(EquipeEncontro).filter(
        EquipeEncontro.id == inscricao.equipe_encontro_id
    ).first()

    return {
        "inscricao": inscricao,
        "titular": titular,
        "conjuge": conjuge,
        "vinculo": vinculo if inscricao.tipo_participacao == "Casal" else None,
        "equipe": equipe
    }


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
        raise HTTPException(
            status_code=404,
            detail="Inscrição não encontrada"
        )

    return inscricao


# ATUALIZAR equipe de preferência da inscrição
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
        raise HTTPException(
            status_code=404,
            detail="Inscrição não encontrada"
        )

    encontro = db.query(Encontro).filter(
        Encontro.id == inscricao.encontro_id
    ).first()

    if not encontro.inscricoes_abertas:
        raise HTTPException(
            status_code=400,
            detail="Inscrições encerradas"
        )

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

    if "equipe_encontro_id" in alteracoes:
        # A inscrição e sua alocação precisam permanecer sincronizadas.
        consulta_alocacao = db.query(AlocacaoEquipe).join(
            EquipeEncontro,
            AlocacaoEquipe.equipe_encontro_id == EquipeEncontro.id
        ).filter(EquipeEncontro.encontro_id == inscricao.encontro_id)

        if inscricao.tipo_participacao == "Individual":
            consulta_alocacao = consulta_alocacao.filter(
                AlocacaoEquipe.pessoa_id == inscricao.pessoa_id
            )
        else:
            consulta_alocacao = consulta_alocacao.filter(
                AlocacaoEquipe.vinculo_conjugal_id == inscricao.vinculo_conjugal_id
            )

        alocacoes = consulta_alocacao.all()
        if not alocacoes:
            raise HTTPException(
                status_code=409,
                detail="A alocação correspondente à inscrição não foi encontrada. A equipe não foi alterada."
            )
        for alocacao in alocacoes:
            alocacao.equipe_encontro_id = alteracoes["equipe_encontro_id"]

    for campo, valor in alteracoes.items():
        setattr(inscricao, campo, valor)

    try:
        db.commit()
        db.refresh(inscricao)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível atualizar a inscrição"
        )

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
        raise HTTPException(
            status_code=404,
            detail="Inscrição não encontrada"
        )

    encontro = db.query(Encontro).filter(
        Encontro.id == inscricao.encontro_id
    ).first()

    if not encontro.inscricoes_abertas:
        raise HTTPException(
            status_code=400,
            detail="Inscrições encerradas"
        )

    # Localiza a alocação correspondente, mesmo que a equipe
    # tenha sido alterada posteriormente pela administração.
    consulta_alocacao = db.query(AlocacaoEquipe).join(
        EquipeEncontro,
        AlocacaoEquipe.equipe_encontro_id == EquipeEncontro.id
    ).filter(
        EquipeEncontro.encontro_id == inscricao.encontro_id
    )

    if inscricao.tipo_participacao == "Individual":
        consulta_alocacao = consulta_alocacao.filter(
            AlocacaoEquipe.pessoa_id == inscricao.pessoa_id
        )
    else:
        consulta_alocacao = consulta_alocacao.filter(
            AlocacaoEquipe.vinculo_conjugal_id == inscricao.vinculo_conjugal_id
        )

    alocacoes = consulta_alocacao.all()

    for alocacao in alocacoes:
        db.delete(alocacao)

    db.delete(inscricao)

    try:
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não é possível excluir: existem registros vinculados à inscrição ou à alocação"
        )

    return {
        "mensagem": "Inscrição e alocação excluídas com sucesso"
    }
