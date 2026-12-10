from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import (
    AlocacaoEquipe, EquipeEncontro, Equipe, Encontro,
    Inscricao, Pessoa, VinculoConjugal
)
from app.schemas import AlocacaoEquipeCreate, AlocacaoEquipeUpdate

router = APIRouter(prefix="/alocacoes-equipes", tags=["Alocação nas equipes"])


def _inscricao_original(db: Session, alocacao: AlocacaoEquipe):
    """Retorna a inscrição que originou esta linha, se houver."""
    q = db.query(Inscricao).filter(
        Inscricao.equipe_encontro_id == alocacao.equipe_encontro_id,
        Inscricao.tipo_participacao == alocacao.tipo_alocacao,
    )
    if alocacao.tipo_alocacao == "Individual":
        q = q.filter(Inscricao.pessoa_id == alocacao.pessoa_id)
    else:
        q = q.filter(Inscricao.vinculo_conjugal_id == alocacao.vinculo_conjugal_id)
    return q.first()


def _detalhes(db: Session, alocacao: AlocacaoEquipe):
    equipe_encontro = db.query(EquipeEncontro).filter(
        EquipeEncontro.id == alocacao.equipe_encontro_id
    ).first()
    encontro = db.query(Encontro).filter(Encontro.id == equipe_encontro.encontro_id).first() if equipe_encontro else None
    nome_equipe = equipe_encontro.nome_no_encontro if equipe_encontro else "Equipe não encontrada"
    if equipe_encontro and not nome_equipe:
        equipe = db.query(Equipe).filter(Equipe.id == equipe_encontro.equipe_id).first()
        nome_equipe = equipe.nome if equipe else "Equipe não encontrada"

    nomes = []
    if alocacao.tipo_alocacao == "Individual":
        pessoa = db.query(Pessoa).filter(Pessoa.id == alocacao.pessoa_id).first()
        if pessoa:
            nomes = [pessoa.nome_completo]
    else:
        vinculo = db.query(VinculoConjugal).filter(VinculoConjugal.id == alocacao.vinculo_conjugal_id).first()
        if vinculo:
            mulher = db.query(Pessoa).filter(Pessoa.id == vinculo.pessoa_feminina_id).first()
            homem = db.query(Pessoa).filter(Pessoa.id == vinculo.pessoa_masculina_id).first()
            nomes = [p.nome_completo for p in (mulher, homem) if p]

    original = _inscricao_original(db, alocacao) is not None
    return {
        "id": alocacao.id,
        "equipe_encontro_id": alocacao.equipe_encontro_id,
        "tipo_alocacao": alocacao.tipo_alocacao,
        "pessoa_id": alocacao.pessoa_id,
        "vinculo_conjugal_id": alocacao.vinculo_conjugal_id,
        "nome_participantes": " e ".join(nomes) if nomes else "Participante não encontrado",
        "nome_equipe": nome_equipe,
        "encontro_id": equipe_encontro.encontro_id if equipe_encontro else None,
        "nome_encontro": encontro.nome if encontro else None,
        "numero_edicao": encontro.numero_edicao if encontro else None,
        "ano": encontro.ano if encontro else None,
        "origem": "Inscrição original" if original else "Adicional",
        "created_at": alocacao.created_at,
        "updated_at": alocacao.updated_at,
    }


def _validar_participante(dados, db: Session):
    if dados.tipo_alocacao == "Individual":
        if dados.pessoa_id is None or dados.vinculo_conjugal_id is not None:
            raise HTTPException(400, "Para alocação individual, informe somente pessoa_id.")
        if not db.query(Pessoa).filter(Pessoa.id == dados.pessoa_id).first():
            raise HTTPException(404, "Pessoa não encontrada.")
    elif dados.tipo_alocacao == "Casal":
        if dados.vinculo_conjugal_id is None or dados.pessoa_id is not None:
            raise HTTPException(400, "Para alocação de casal, informe somente vinculo_conjugal_id.")
        vinculo = db.query(VinculoConjugal).filter(
            VinculoConjugal.id == dados.vinculo_conjugal_id,
            VinculoConjugal.ativo.is_(True)
        ).first()
        if not vinculo:
            raise HTTPException(404, "Vínculo conjugal ativo não encontrado.")
    else:
        raise HTTPException(400, "Tipo de alocação inválido.")


@router.post("/", status_code=201)
def criar_alocacao(dados: AlocacaoEquipeCreate, db: Session = Depends(get_db)):
    equipe = db.query(EquipeEncontro).filter(EquipeEncontro.id == dados.equipe_encontro_id).first()
    if not equipe:
        raise HTTPException(404, "Equipe do encontro não encontrada.")
    _validar_participante(dados, db)
    nova = AlocacaoEquipe(**dados.model_dump())
    db.add(nova)
    try:
        db.commit()
        db.refresh(nova)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Essa pessoa ou casal já está alocado nessa equipe.")
    return _detalhes(db, nova)


@router.get("/")
def listar_alocacoes(encontro_id: int | None = None, equipe_encontro_id: int | None = None, db: Session = Depends(get_db)):
    consulta = db.query(AlocacaoEquipe).join(
        EquipeEncontro, AlocacaoEquipe.equipe_encontro_id == EquipeEncontro.id
    )
    if encontro_id is not None:
        consulta = consulta.filter(EquipeEncontro.encontro_id == encontro_id)
    if equipe_encontro_id is not None:
        consulta = consulta.filter(AlocacaoEquipe.equipe_encontro_id == equipe_encontro_id)
    return [_detalhes(db, item) for item in consulta.order_by(AlocacaoEquipe.id).all()]


@router.get("/{alocacao_id}")
def buscar_alocacao(alocacao_id: int, db: Session = Depends(get_db)):
    item = db.query(AlocacaoEquipe).filter(AlocacaoEquipe.id == alocacao_id).first()
    if not item:
        raise HTTPException(404, "Alocação não encontrada.")
    return _detalhes(db, item)


@router.patch("/{alocacao_id}")
def atualizar_alocacao(alocacao_id: int, dados: AlocacaoEquipeUpdate, db: Session = Depends(get_db)):
    item = db.query(AlocacaoEquipe).filter(AlocacaoEquipe.id == alocacao_id).first()
    if not item:
        raise HTTPException(404, "Alocação não encontrada.")
    if _inscricao_original(db, item):
        raise HTTPException(409, "A equipe da inscrição original deve ser alterada na aba Inscrições. Esta operação é somente para alocações adicionais.")
    alteracoes = dados.model_dump(exclude_unset=True, exclude_none=True)
    novo_id = alteracoes.get("equipe_encontro_id")
    if novo_id is not None:
        equipe = db.query(EquipeEncontro).filter(EquipeEncontro.id == novo_id).first()
        if not equipe:
            raise HTTPException(404, "Equipe do encontro não encontrada.")
        equipe_atual = db.query(EquipeEncontro).filter(EquipeEncontro.id == item.equipe_encontro_id).first()
        if equipe_atual and equipe.encontro_id != equipe_atual.encontro_id:
            raise HTTPException(400, "A alocação só pode ser movida entre equipes da mesma edição.")
        item.equipe_encontro_id = novo_id
    try:
        db.commit()
        db.refresh(item)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Essa pessoa ou casal já possui alocação nessa equipe.")
    return _detalhes(db, item)


@router.delete("/{alocacao_id}")
def excluir_alocacao(alocacao_id: int, db: Session = Depends(get_db)):
    item = db.query(AlocacaoEquipe).filter(AlocacaoEquipe.id == alocacao_id).first()
    if not item:
        raise HTTPException(404, "Alocação não encontrada.")
    if _inscricao_original(db, item):
        raise HTTPException(409, "A alocação da inscrição original não pode ser excluída aqui. Somente participações adicionais podem ser removidas.")
    db.delete(item)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Não foi possível excluir esta alocação.")
    return {"mensagem": "Alocação adicional excluída com sucesso."}
