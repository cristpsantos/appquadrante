from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models import (
    Inscricao,
    AlocacaoEquipe,
    CoordenacaoEquipe,
    Encontro,
    Equipe,
    Pessoa,
    VinculoConjugal,
)
from app.schemas import InscricaoCreate, InscricaoUpdate, InscricaoResponse

router = APIRouter(prefix="/inscricoes", tags=["Inscrições"])


def _validar_equipe(db: Session, encontro_id: int, equipe_id: int, permitir_inativa: bool = False):
    equipe = db.query(Equipe).filter(Equipe.id == equipe_id).first()
    if not equipe or (not permitir_inativa and not equipe.ativo):
        raise HTTPException(status_code=404, detail="Equipe não encontrada ou inativa.")
    if not db.query(Encontro.id).filter(Encontro.id == encontro_id).first():
        raise HTTPException(status_code=404, detail="Encontro não encontrado.")
    return equipe


def _alocacao_da_inscricao(db: Session, inscricao: Inscricao):
    q = db.query(AlocacaoEquipe).filter(
        AlocacaoEquipe.encontro_id == inscricao.encontro_id,
        AlocacaoEquipe.tipo_alocacao == inscricao.tipo_participacao,
    )
    if inscricao.tipo_participacao == "Individual":
        q = q.filter(AlocacaoEquipe.pessoa_id == inscricao.pessoa_id)
    else:
        q = q.filter(AlocacaoEquipe.vinculo_conjugal_id == inscricao.vinculo_conjugal_id)
    return q.first()


@router.post("/", response_model=InscricaoResponse, status_code=201)
def criar_inscricao(dados: InscricaoCreate, db: Session = Depends(get_db)):
    encontro = db.query(Encontro).filter(Encontro.id == dados.encontro_id).first()
    if not encontro:
        raise HTTPException(404, "Encontro não encontrado")
    if not encontro.inscricoes_abertas:
        raise HTTPException(400, "Inscrições encerradas")
    _validar_equipe(db, dados.encontro_id, dados.equipe_id)

    if dados.tipo_participacao == "Individual":
        if dados.pessoa_id is None or dados.vinculo_conjugal_id is not None:
            raise HTTPException(400, "Inscrição individual exige pessoa_id e não aceita vinculo_conjugal_id")
        pessoa = db.query(Pessoa).filter(Pessoa.id == dados.pessoa_id).first()
        if not pessoa:
            raise HTTPException(404, "Pessoa não encontrada")
        if db.query(Inscricao).filter(Inscricao.encontro_id == dados.encontro_id, Inscricao.pessoa_id == dados.pessoa_id).first():
            raise HTTPException(409, "Esta pessoa já possui inscrição neste encontro")
        vinculo = db.query(VinculoConjugal).filter(
            VinculoConjugal.ativo.is_(True),
            ((VinculoConjugal.pessoa_feminina_id == dados.pessoa_id) | (VinculoConjugal.pessoa_masculina_id == dados.pessoa_id))
        ).first()
        if vinculo and db.query(Inscricao).filter(Inscricao.encontro_id == dados.encontro_id, Inscricao.vinculo_conjugal_id == vinculo.id).first():
            raise HTTPException(409, "Esta pessoa já está inscrita como integrante de um casal")
    elif dados.tipo_participacao == "Casal":
        if dados.vinculo_conjugal_id is None or dados.pessoa_id is not None:
            raise HTTPException(400, "Inscrição de casal exige vinculo_conjugal_id e não aceita pessoa_id")
        vinculo = db.query(VinculoConjugal).filter(VinculoConjugal.id == dados.vinculo_conjugal_id, VinculoConjugal.ativo.is_(True)).first()
        if not vinculo:
            raise HTTPException(404, "Vínculo conjugal não encontrado ou inativo")
        if db.query(Inscricao).filter(Inscricao.encontro_id == dados.encontro_id, Inscricao.vinculo_conjugal_id == dados.vinculo_conjugal_id).first():
            raise HTTPException(409, "Este casal já possui inscrição neste encontro")
        if db.query(Inscricao).filter(Inscricao.encontro_id == dados.encontro_id, Inscricao.pessoa_id.in_([vinculo.pessoa_feminina_id, vinculo.pessoa_masculina_id])).first():
            raise HTTPException(409, "Um dos integrantes deste casal já possui inscrição individual")
    else:
        raise HTTPException(400, "Tipo de participação inválido")

    nova = Inscricao(**dados.model_dump())
    alocacao = AlocacaoEquipe(
        encontro_id=dados.encontro_id, equipe_id=dados.equipe_id,
        tipo_alocacao=dados.tipo_participacao, pessoa_id=dados.pessoa_id,
        vinculo_conjugal_id=dados.vinculo_conjugal_id
    )
    db.add_all([nova, alocacao])
    try:
        db.commit()
        db.refresh(nova)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Não foi possível concluir a inscrição e sua alocação. Verifique se já existe um registro.")
    return nova


@router.get("/", response_model=list[InscricaoResponse])
def listar_inscricoes(encontro_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(Inscricao)
    if encontro_id is not None:
        q = q.filter(Inscricao.encontro_id == encontro_id)
    return q.order_by(Inscricao.id).all()


@router.get("/por-cpf/{cpf}")
def consultar_inscricao_por_cpf(cpf: str, encontro_id: int, db: Session = Depends(get_db)):
    pessoa = db.query(Pessoa).filter(Pessoa.cpf == cpf).first()
    if not pessoa:
        raise HTTPException(404, "Pessoa não encontrada")
    if not db.query(Encontro.id).filter(Encontro.id == encontro_id).first():
        raise HTTPException(404, "Encontro não encontrado")
    inscricao = db.query(Inscricao).filter(Inscricao.encontro_id == encontro_id, Inscricao.pessoa_id == pessoa.id).first()
    vinculo = db.query(VinculoConjugal).filter(
        VinculoConjugal.ativo.is_(True),
        ((VinculoConjugal.pessoa_feminina_id == pessoa.id) | (VinculoConjugal.pessoa_masculina_id == pessoa.id))
    ).first()
    if not inscricao and vinculo:
        inscricao = db.query(Inscricao).filter(Inscricao.encontro_id == encontro_id, Inscricao.vinculo_conjugal_id == vinculo.id).first()
    if not inscricao:
        raise HTTPException(404, "Não existe inscrição desta pessoa neste encontro")
    conjuge = None
    if inscricao.tipo_participacao == "Casal":
        if not vinculo or vinculo.id != inscricao.vinculo_conjugal_id:
            vinculo = db.query(VinculoConjugal).filter(VinculoConjugal.id == inscricao.vinculo_conjugal_id).first()
        if not vinculo:
            raise HTTPException(409, "Vínculo conjugal da inscrição não foi encontrado")
        id_conjuge = vinculo.pessoa_masculina_id if vinculo.pessoa_feminina_id == pessoa.id else vinculo.pessoa_feminina_id
        conjuge = db.query(Pessoa).filter(Pessoa.id == id_conjuge).first()
        if not conjuge:
            raise HTTPException(409, "Cadastro do cônjuge não foi encontrado")
    equipe = db.query(Equipe).filter(Equipe.id == inscricao.equipe_id).first()
    return {"inscricao": inscricao, "titular": pessoa, "conjuge": conjuge, "vinculo": vinculo if inscricao.tipo_participacao == "Casal" else None, "equipe": equipe}


@router.get("/{inscricao_id}", response_model=InscricaoResponse)
def buscar_inscricao(inscricao_id: int, db: Session = Depends(get_db)):
    item = db.query(Inscricao).filter(Inscricao.id == inscricao_id).first()
    if not item:
        raise HTTPException(404, "Inscrição não encontrada")
    return item


@router.patch("/{inscricao_id}", response_model=InscricaoResponse)
def atualizar_inscricao(inscricao_id: int, dados: InscricaoUpdate, db: Session = Depends(get_db)):
    item = db.query(Inscricao).filter(Inscricao.id == inscricao_id).first()
    if not item:
        raise HTTPException(404, "Inscrição não encontrada")
    encontro = db.query(Encontro).filter(Encontro.id == item.encontro_id).first()
    if not encontro.inscricoes_abertas:
        raise HTTPException(400, "Inscrições encerradas")
    alteracoes = dados.model_dump(exclude_unset=True, exclude_none=True)
    if "equipe_id" in alteracoes:
        _validar_equipe(db, item.encontro_id, alteracoes["equipe_id"])
        alocacao = _alocacao_da_inscricao(db, item)
        if not alocacao:
            raise HTTPException(409, "A alocação correspondente à inscrição não foi encontrada. A equipe não foi alterada.")
        alocacao.equipe_id = alteracoes["equipe_id"]
    for campo, valor in alteracoes.items():
        setattr(item, campo, valor)
    try:
        db.commit()
        db.refresh(item)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Não foi possível atualizar a inscrição")
    return item


@router.delete("/{inscricao_id}")
def excluir_inscricao(inscricao_id: int, db: Session = Depends(get_db)):
    item = db.query(Inscricao).filter(Inscricao.id == inscricao_id).first()
    if not item:
        raise HTTPException(404, "Inscrição não encontrada")

    # A exclusão administrativa representa a saída do participante/casal
    # deste encontro, mesmo que as inscrições já estejam encerradas.
    alocacoes = db.query(AlocacaoEquipe).filter(
        AlocacaoEquipe.encontro_id == item.encontro_id
    )
    coordenacoes = db.query(CoordenacaoEquipe).filter(
        CoordenacaoEquipe.encontro_id == item.encontro_id
    )

    if item.tipo_participacao == "Individual":
        alocacoes = alocacoes.filter(AlocacaoEquipe.pessoa_id == item.pessoa_id)
        coordenacoes = coordenacoes.filter(CoordenacaoEquipe.pessoa_id == item.pessoa_id)
    else:
        alocacoes = alocacoes.filter(AlocacaoEquipe.vinculo_conjugal_id == item.vinculo_conjugal_id)
        coordenacoes = coordenacoes.filter(CoordenacaoEquipe.vinculo_conjugal_id == item.vinculo_conjugal_id)

    try:
        # Remove todas as participações e coordenações da pessoa/casal
        # em todas as equipes deste encontro, mas não afeta outras edições.
        alocacoes.delete(synchronize_session=False)
        coordenacoes.delete(synchronize_session=False)
        db.delete(item)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Não foi possível excluir a inscrição e seus vínculos neste encontro.")

    return {
        "mensagem": "Inscrição excluída. Todas as alocações e coordenações deste participante neste encontro também foram removidas."
    }
