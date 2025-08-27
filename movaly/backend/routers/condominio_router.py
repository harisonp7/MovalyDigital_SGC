from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db, Condominio, Unidade, AreaComum, Usuario, UserRole
from schemas import (
    CondominioCreate, CondominioUpdate, CondominioResponse,
    UnidadeCreate, UnidadeUpdate, UnidadeResponse,
    AreaComumCreate, AreaComumUpdate, AreaComumResponse
)
from auth import get_current_user

router = APIRouter(prefix="/condominios", tags=["condominios"])

# ==================== CONDOMÍNIOS ====================

@router.post("/", response_model=CondominioResponse)
def criar_condominio(
    condominio: CondominioCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Criar um novo condomínio"""
    # Verificar se o usuário tem permissão
    if current_user.perfil not in [UserRole.ADMIN_PAI, UserRole.ADMIN_FILHO]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas administradores podem criar condomínios"
        )
    
    # Verificar se já existe um condomínio com o mesmo nome
    existing = db.query(Condominio).filter(Condominio.nome == condominio.nome).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Já existe um condomínio com este nome"
        )
    
    # Criar o condomínio
    db_condominio = Condominio(**condominio.dict())
    db.add(db_condominio)
    db.commit()
    db.refresh(db_condominio)
    
    return db_condominio

@router.get("/", response_model=List[CondominioResponse])
def listar_condominios(
    skip: int = 0,
    limit: int = 100,
    ativo: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Listar condomínios"""
    query = db.query(Condominio)
    
    # Filtrar por usuário se não for admin_pai
    if current_user.perfil == UserRole.ADMIN_FILHO:
        query = query.filter(Condominio.admin_filho_id == current_user.id)
    elif current_user.perfil not in [UserRole.ADMIN_PAI, UserRole.ADMIN_FILHO]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado"
        )
    
    # Filtrar por status se especificado
    if ativo is not None:
        query = query.filter(Condominio.ativo == ativo)
    
    condominios = query.offset(skip).limit(limit).all()
    return condominios

@router.get("/{condominio_id}", response_model=CondominioResponse)
def obter_condominio(
    condominio_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter detalhes de um condomínio específico"""
    condominio = db.query(Condominio).filter(Condominio.id == condominio_id).first()
    
    if not condominio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condomínio não encontrado"
        )
    
    # Verificar permissão
    if (current_user.perfil == UserRole.ADMIN_FILHO and 
        condominio.admin_filho_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado a este condomínio"
        )
    
    return condominio

@router.put("/{condominio_id}", response_model=CondominioResponse)
def atualizar_condominio(
    condominio_id: int,
    condominio_update: CondominioUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Atualizar dados de um condomínio"""
    condominio = db.query(Condominio).filter(Condominio.id == condominio_id).first()
    
    if not condominio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condomínio não encontrado"
        )
    
    # Verificar permissão
    if (current_user.perfil == UserRole.ADMIN_FILHO and 
        condominio.admin_filho_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado a este condomínio"
        )
    
    # Atualizar campos
    update_data = condominio_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(condominio, field, value)
    
    db.commit()
    db.refresh(condominio)
    
    return condominio

@router.delete("/{condominio_id}")
def deletar_condominio(
    condominio_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Deletar um condomínio (soft delete)"""
    if current_user.perfil != UserRole.ADMIN_PAI:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas admin_pai pode deletar condomínios"
        )
    
    condominio = db.query(Condominio).filter(Condominio.id == condominio_id).first()
    
    if not condominio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condomínio não encontrado"
        )
    
    # Soft delete
    condominio.ativo = False
    db.commit()
    
    return {"message": "Condomínio desativado com sucesso"}

# ==================== UNIDADES ====================

@router.post("/{condominio_id}/unidades", response_model=UnidadeResponse)
def criar_unidade(
    condominio_id: int,
    unidade: UnidadeCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Criar uma nova unidade em um condomínio"""
    # Verificar se o condomínio existe
    condominio = db.query(Condominio).filter(Condominio.id == condominio_id).first()
    if not condominio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condomínio não encontrado"
        )
    
    # Verificar permissão
    if (current_user.perfil == UserRole.ADMIN_FILHO and 
        condominio.admin_filho_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado a este condomínio"
        )
    
    # Verificar se já existe unidade com o mesmo número
    existing = db.query(Unidade).filter(
        Unidade.condominio_id == condominio_id,
        Unidade.numero_apartamento == unidade.numero_apartamento,
        Unidade.torre == unidade.torre
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Já existe uma unidade com este número nesta torre"
        )
    
    # Criar a unidade
    unidade.condominio_id = condominio_id
    db_unidade = Unidade(**unidade.dict())
    db.add(db_unidade)
    
    # Atualizar contador de unidades do condomínio
    condominio.total_unidades = db.query(Unidade).filter(
        Unidade.condominio_id == condominio_id
    ).count() + 1
    
    db.commit()
    db.refresh(db_unidade)
    
    return db_unidade

@router.get("/{condominio_id}/unidades", response_model=List[UnidadeResponse])
def listar_unidades(
    condominio_id: int,
    skip: int = 0,
    limit: int = 100,
    torre: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Listar unidades de um condomínio"""
    # Verificar se o condomínio existe e permissão
    condominio = db.query(Condominio).filter(Condominio.id == condominio_id).first()
    if not condominio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condomínio não encontrado"
        )
    
    if (current_user.perfil == UserRole.ADMIN_FILHO and 
        condominio.admin_filho_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado a este condomínio"
        )
    
    query = db.query(Unidade).filter(Unidade.condominio_id == condominio_id)
    
    if torre:
        query = query.filter(Unidade.torre == torre)
    
    unidades = query.offset(skip).limit(limit).all()
    return unidades

@router.get("/{condominio_id}/unidades/{unidade_id}", response_model=UnidadeResponse)
def obter_unidade(
    condominio_id: int,
    unidade_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter detalhes de uma unidade específica"""
    unidade = db.query(Unidade).filter(
        Unidade.id == unidade_id,
        Unidade.condominio_id == condominio_id
    ).first()
    
    if not unidade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unidade não encontrada"
        )
    
    # Verificar permissão
    condominio = db.query(Condominio).filter(Condominio.id == condominio_id).first()
    if (current_user.perfil == UserRole.ADMIN_FILHO and 
        condominio.admin_filho_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado"
        )
    
    return unidade

@router.put("/{condominio_id}/unidades/{unidade_id}", response_model=UnidadeResponse)
def atualizar_unidade(
    condominio_id: int,
    unidade_id: int,
    unidade_update: UnidadeUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Atualizar dados de uma unidade"""
    unidade = db.query(Unidade).filter(
        Unidade.id == unidade_id,
        Unidade.condominio_id == condominio_id
    ).first()
    
    if not unidade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unidade não encontrada"
        )
    
    # Verificar permissão
    condominio = db.query(Condominio).filter(Condominio.id == condominio_id).first()
    if (current_user.perfil == UserRole.ADMIN_FILHO and 
        condominio.admin_filho_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado"
        )
    
    # Atualizar campos
    update_data = unidade_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(unidade, field, value)
    
    db.commit()
    db.refresh(unidade)
    
    return unidade

# ==================== ÁREAS COMUNS ====================

@router.post("/{condominio_id}/areas-comuns", response_model=AreaComumResponse)
def criar_area_comum(
    condominio_id: int,
    area: AreaComumCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Criar uma nova área comum"""
    # Verificar se o condomínio existe
    condominio = db.query(Condominio).filter(Condominio.id == condominio_id).first()
    if not condominio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condomínio não encontrado"
        )
    
    # Verificar permissão
    if (current_user.perfil == UserRole.ADMIN_FILHO and 
        condominio.admin_filho_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado a este condomínio"
        )
    
    # Criar a área comum
    area.condominio_id = condominio_id
    db_area = AreaComum(**area.dict())
    db.add(db_area)
    db.commit()
    db.refresh(db_area)
    
    return db_area

@router.get("/{condominio_id}/areas-comuns", response_model=List[AreaComumResponse])
def listar_areas_comuns(
    condominio_id: int,
    skip: int = 0,
    limit: int = 100,
    ativo: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Listar áreas comuns de um condomínio"""
    # Verificar se o condomínio existe e permissão
    condominio = db.query(Condominio).filter(Condominio.id == condominio_id).first()
    if not condominio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condomínio não encontrado"
        )
    
    if (current_user.perfil == UserRole.ADMIN_FILHO and 
        condominio.admin_filho_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado a este condomínio"
        )
    
    query = db.query(AreaComum).filter(AreaComum.condominio_id == condominio_id)
    
    if ativo is not None:
        query = query.filter(AreaComum.ativo == ativo)
    
    areas = query.offset(skip).limit(limit).all()
    return areas

@router.get("/{condominio_id}/estatisticas")
def obter_estatisticas_condominio(
    condominio_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter estatísticas do condomínio"""
    # Verificar se o condomínio existe e permissão
    condominio = db.query(Condominio).filter(Condominio.id == condominio_id).first()
    if not condominio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condomínio não encontrado"
        )
    
    if (current_user.perfil == UserRole.ADMIN_FILHO and 
        condominio.admin_filho_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado a este condomínio"
        )
    
    # Calcular estatísticas
    total_unidades = db.query(Unidade).filter(Unidade.condominio_id == condominio_id).count()
    total_areas_comuns = db.query(AreaComum).filter(
        AreaComum.condominio_id == condominio_id,
        AreaComum.ativo == True
    ).count()
    
    # Estatísticas por torre
    torres = db.query(Unidade.torre).filter(
        Unidade.condominio_id == condominio_id,
        Unidade.torre.isnot(None)
    ).distinct().all()
    
    estatisticas_torres = []
    for (torre,) in torres:
        count = db.query(Unidade).filter(
            Unidade.condominio_id == condominio_id,
            Unidade.torre == torre
        ).count()
        estatisticas_torres.append({"torre": torre, "unidades": count})
    
    return {
        "condominio_id": condominio_id,
        "nome": condominio.nome,
        "total_unidades": total_unidades,
        "total_areas_comuns": total_areas_comuns,
        "estatisticas_torres": estatisticas_torres,
        "ativo": condominio.ativo
    }

