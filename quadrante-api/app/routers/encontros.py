from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models import Encontro, Inscricao, AlocacaoEquipe, CoordenacaoEquipe
from app.schemas import EncontroCreate, EncontroUpdate, EncontroResponse

router = APIRouter(prefix="/encontros", tags=["Encontros"])

@router.post("", response_model=EncontroResponse, status_code=201)
def criar_encontro(dados: EncontroCreate, db: Session = Depends(get_db)):
    encontro = Encontro(**dados.model_dump()); db.add(encontro)
    try: db.commit(); db.refresh(encontro)
    except IntegrityError: db.rollback(); raise HTTPException(409, "Já existe um encontro com esse número de edição e ano.")
    return encontro

@router.get("", response_model=list[EncontroResponse])
def listar_encontros(db: Session = Depends(get_db)):
    return db.query(Encontro).order_by(Encontro.ano.desc()).all()

@router.get("/{encontro_id}", response_model=EncontroResponse)
def consultar_encontro(encontro_id: int, db: Session = Depends(get_db)):
    item = db.query(Encontro).filter(Encontro.id == encontro_id).first()
    if not item: raise HTTPException(404, "Encontro não encontrado.")
    return item

@router.patch("/{encontro_id}", response_model=EncontroResponse)
def atualizar_encontro(encontro_id: int, dados: EncontroUpdate, db: Session = Depends(get_db)):
    item = db.query(Encontro).filter(Encontro.id == encontro_id).first()
    if not item: raise HTTPException(404, "Encontro não encontrado.")
    for campo, valor in dados.model_dump(exclude_unset=True, exclude_none=True).items(): setattr(item, campo, valor)
    try: db.commit(); db.refresh(item)
    except IntegrityError: db.rollback(); raise HTTPException(409, "Já existe um encontro com esse número de edição e ano.")
    return item

@router.delete("/{encontro_id}")
def excluir_encontro(encontro_id: int, db: Session = Depends(get_db)):
    item = db.query(Encontro).filter(Encontro.id == encontro_id).first()
    if not item: raise HTTPException(404, "Encontro não encontrado.")
    possui_registros = any([
        db.query(Inscricao.id).filter(Inscricao.encontro_id == encontro_id).first(),
        db.query(AlocacaoEquipe.id).filter(AlocacaoEquipe.encontro_id == encontro_id).first(),
        db.query(CoordenacaoEquipe.id).filter(CoordenacaoEquipe.encontro_id == encontro_id).first(),
    ])
    if possui_registros:
        raise HTTPException(409, "Não é possível excluir este encontro porque existem inscrições, alocações ou coordenações vinculadas.")
    db.delete(item)
    try: db.commit()
    except IntegrityError: db.rollback(); raise HTTPException(409, "Não foi possível excluir o encontro porque existem outros registros vinculados.")
    return {"mensagem": "Encontro excluído com sucesso."}
