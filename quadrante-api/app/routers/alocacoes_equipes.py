from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models import AlocacaoEquipe, Equipe, Encontro, Inscricao, Pessoa, VinculoConjugal
from app.schemas import AlocacaoEquipeCreate, AlocacaoEquipeUpdate

router = APIRouter(prefix="/alocacoes-equipes", tags=["Alocação nas equipes"])


def _inscricao_original(db: Session, item: AlocacaoEquipe):
    q = db.query(Inscricao).filter(Inscricao.encontro_id == item.encontro_id, Inscricao.tipo_participacao == item.tipo_alocacao)
    if item.tipo_alocacao == "Individual": q = q.filter(Inscricao.pessoa_id == item.pessoa_id)
    else: q = q.filter(Inscricao.vinculo_conjugal_id == item.vinculo_conjugal_id)
    return q.first()


def _detalhes(db: Session, item: AlocacaoEquipe):
    equipe = db.query(Equipe).filter(Equipe.id == item.equipe_id).first()
    encontro = db.query(Encontro).filter(Encontro.id == item.encontro_id).first()
    nomes = []
    if item.tipo_alocacao == "Individual":
        pessoa = db.query(Pessoa).filter(Pessoa.id == item.pessoa_id).first()
        if pessoa: nomes = [pessoa.nome_completo]
    else:
        vinculo = db.query(VinculoConjugal).filter(VinculoConjugal.id == item.vinculo_conjugal_id).first()
        if vinculo:
            mulher = db.query(Pessoa).filter(Pessoa.id == vinculo.pessoa_feminina_id).first()
            homem = db.query(Pessoa).filter(Pessoa.id == vinculo.pessoa_masculina_id).first()
            nomes = [p.nome_completo for p in (mulher, homem) if p]
    return {
        "id": item.id, "encontro_id": item.encontro_id, "equipe_id": item.equipe_id,
        "tipo_alocacao": item.tipo_alocacao, "pessoa_id": item.pessoa_id,
        "vinculo_conjugal_id": item.vinculo_conjugal_id,
        "nome_participantes": " e ".join(nomes) if nomes else "Participante não encontrado",
        "nome_equipe": equipe.nome if equipe else "Equipe não encontrada",
        "nome_encontro": encontro.nome if encontro else None,
        "numero_edicao": encontro.numero_edicao if encontro else None,
        "ano": encontro.ano if encontro else None,
        "origem": "Inscrição original" if _inscricao_original(db, item) else "Adicional",
        "created_at": item.created_at, "updated_at": item.updated_at,
    }


def _validar_participante(dados, db):
    if dados.tipo_alocacao == "Individual":
        if dados.pessoa_id is None or dados.vinculo_conjugal_id is not None: raise HTTPException(400, "Para alocação individual, informe somente pessoa_id.")
        if not db.query(Pessoa).filter(Pessoa.id == dados.pessoa_id).first(): raise HTTPException(404, "Pessoa não encontrada.")
    elif dados.tipo_alocacao == "Casal":
        if dados.vinculo_conjugal_id is None or dados.pessoa_id is not None: raise HTTPException(400, "Para alocação de casal, informe somente vinculo_conjugal_id.")
        if not db.query(VinculoConjugal).filter(VinculoConjugal.id == dados.vinculo_conjugal_id, VinculoConjugal.ativo.is_(True)).first(): raise HTTPException(404, "Vínculo conjugal ativo não encontrado.")
    else: raise HTTPException(400, "Tipo de alocação inválido.")


def _validar_destino(db, encontro_id, equipe_id):
    if not db.query(Encontro.id).filter(Encontro.id == encontro_id).first(): raise HTTPException(404, "Encontro não encontrado.")
    equipe = db.query(Equipe).filter(Equipe.id == equipe_id, Equipe.ativo.is_(True)).first()
    if not equipe: raise HTTPException(404, "Equipe não encontrada ou inativa.")


@router.post("/", status_code=201)
def criar_alocacao(dados: AlocacaoEquipeCreate, db: Session = Depends(get_db)):
    _validar_destino(db, dados.encontro_id, dados.equipe_id); _validar_participante(dados, db)
    item = AlocacaoEquipe(**dados.model_dump()); db.add(item)
    try: db.commit(); db.refresh(item)
    except IntegrityError: db.rollback(); raise HTTPException(409, "Essa pessoa ou casal já está alocado nessa equipe neste encontro.")
    return _detalhes(db, item)


@router.get("/")
def listar_alocacoes(encontro_id: int | None = None, equipe_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(AlocacaoEquipe)
    if encontro_id is not None: q = q.filter(AlocacaoEquipe.encontro_id == encontro_id)
    if equipe_id is not None: q = q.filter(AlocacaoEquipe.equipe_id == equipe_id)
    return [_detalhes(db, item) for item in q.order_by(AlocacaoEquipe.id).all()]


@router.get("/{alocacao_id}")
def buscar_alocacao(alocacao_id: int, db: Session = Depends(get_db)):
    item = db.query(AlocacaoEquipe).filter(AlocacaoEquipe.id == alocacao_id).first()
    if not item: raise HTTPException(404, "Alocação não encontrada.")
    return _detalhes(db, item)


@router.patch("/{alocacao_id}")
def atualizar_alocacao(alocacao_id: int, dados: AlocacaoEquipeUpdate, db: Session = Depends(get_db)):
    item = db.query(AlocacaoEquipe).filter(AlocacaoEquipe.id == alocacao_id).first()
    if not item: raise HTTPException(404, "Alocação não encontrada.")
    if _inscricao_original(db, item): raise HTTPException(409, "A equipe da inscrição original deve ser alterada na aba Inscrições. Esta operação é somente para alocações adicionais.")
    alteracoes = dados.model_dump(exclude_unset=True, exclude_none=True)
    novo_id = alteracoes.get("equipe_id")
    if novo_id is not None:
        _validar_destino(db, item.encontro_id, novo_id); item.equipe_id = novo_id
    try: db.commit(); db.refresh(item)
    except IntegrityError: db.rollback(); raise HTTPException(409, "Essa pessoa ou casal já possui alocação nessa equipe.")
    return _detalhes(db, item)


@router.delete("/{alocacao_id}")
def excluir_alocacao(alocacao_id: int, db: Session = Depends(get_db)):
    item = db.query(AlocacaoEquipe).filter(AlocacaoEquipe.id == alocacao_id).first()
    if not item: raise HTTPException(404, "Alocação não encontrada.")
    if _inscricao_original(db, item): raise HTTPException(409, "A alocação da inscrição original não pode ser excluída aqui. Somente participações adicionais podem ser removidas.")
    db.delete(item)
    try: db.commit()
    except IntegrityError: db.rollback(); raise HTTPException(409, "Não foi possível excluir esta alocação.")
    return {"mensagem": "Alocação adicional excluída com sucesso."}
