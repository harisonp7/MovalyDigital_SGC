from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db, Morador, Unidade, Condominio, Usuario, UserRole, TipoMorador, UserStatus
from schemas import MoradorCreate, MoradorUpdate, MoradorResponse
from auth import get_current_user

router = APIRouter(prefix="/moradores", tags=["moradores"])

# ==================== MORADORES ====================

@router.post("/", response_model=MoradorResponse)
def criar_morador(
    morador: MoradorCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Criar um novo morador"""
    # Verificar se a unidade existe
    unidade = db.query(Unidade).filter(Unidade.id == morador.unidade_id).first()
    if not unidade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unidade não encontrada"
        )
    
    # Verificar permissão - deve ter acesso ao condomínio da unidade
    condominio = db.query(Condominio).filter(Condominio.id == unidade.condominio_id).first()
    if (current_user.perfil == UserRole.ADMIN_FILHO and 
        condominio.admin_filho_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado a este condomínio"
        )
    
    # Verificar se já existe morador com o mesmo CPF (se fornecido)
    if morador.cpf:
        existing = db.query(Morador).filter(Morador.cpf == morador.cpf).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Já existe um morador cadastrado com este CPF"
            )
    
    # Verificar se já existe morador com o mesmo email (se fornecido)
    if morador.email:
        existing = db.query(Morador).filter(Morador.email == morador.email).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Já existe um morador cadastrado com este email"
            )
    
    # Criar o morador
    db_morador = Morador(**morador.dict())
    db.add(db_morador)
    db.commit()
    db.refresh(db_morador)
    
    return db_morador

@router.get("/", response_model=List[MoradorResponse])
def listar_moradores(
    skip: int = 0,
    limit: int = 100,
    condominio_id: Optional[int] = None,
    unidade_id: Optional[int] = None,
    tipo_morador: Optional[TipoMorador] = None,
    status: Optional[UserStatus] = None,
    elegivel_sorteio: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Listar moradores com filtros opcionais"""
    query = db.query(Morador).join(Unidade).join(Condominio)
    
    # Filtrar por usuário se não for admin_pai
    if current_user.perfil == UserRole.ADMIN_FILHO:
        query = query.filter(Condominio.admin_filho_id == current_user.id)
    elif current_user.perfil not in [UserRole.ADMIN_PAI, UserRole.ADMIN_FILHO]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado"
        )
    
    # Aplicar filtros
    if condominio_id:
        query = query.filter(Condominio.id == condominio_id)
    
    if unidade_id:
        query = query.filter(Morador.unidade_id == unidade_id)
    
    if tipo_morador:
        query = query.filter(Morador.tipo_morador == tipo_morador)
    
    if status:
        query = query.filter(Morador.status == status)
    
    if elegivel_sorteio is not None:
        query = query.filter(Morador.elegivel_sorteio == elegivel_sorteio)
    
    moradores = query.offset(skip).limit(limit).all()
    return moradores

@router.get("/{morador_id}", response_model=MoradorResponse)
def obter_morador(
    morador_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter detalhes de um morador específico"""
    morador = db.query(Morador).filter(Morador.id == morador_id).first()
    
    if not morador:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Morador não encontrado"
        )
    
    # Verificar permissão
    unidade = db.query(Unidade).filter(Unidade.id == morador.unidade_id).first()
    condominio = db.query(Condominio).filter(Condominio.id == unidade.condominio_id).first()
    
    if (current_user.perfil == UserRole.ADMIN_FILHO and 
        condominio.admin_filho_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado a este morador"
        )
    
    return morador

@router.put("/{morador_id}", response_model=MoradorResponse)
def atualizar_morador(
    morador_id: int,
    morador_update: MoradorUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Atualizar dados de um morador"""
    morador = db.query(Morador).filter(Morador.id == morador_id).first()
    
    if not morador:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Morador não encontrado"
        )
    
    # Verificar permissão
    unidade = db.query(Unidade).filter(Unidade.id == morador.unidade_id).first()
    condominio = db.query(Condominio).filter(Condominio.id == unidade.condominio_id).first()
    
    if (current_user.perfil == UserRole.ADMIN_FILHO and 
        condominio.admin_filho_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado a este morador"
        )
    
    # Verificar se CPF já existe em outro morador (se sendo atualizado)
    if morador_update.cpf and morador_update.cpf != morador.cpf:
        existing = db.query(Morador).filter(
            Morador.cpf == morador_update.cpf,
            Morador.id != morador_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Já existe outro morador com este CPF"
            )
    
    # Verificar se email já existe em outro morador (se sendo atualizado)
    if morador_update.email and morador_update.email != morador.email:
        existing = db.query(Morador).filter(
            Morador.email == morador_update.email,
            Morador.id != morador_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Já existe outro morador com este email"
            )
    
    # Atualizar campos
    update_data = morador_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(morador, field, value)
    
    db.commit()
    db.refresh(morador)
    
    return morador

@router.delete("/{morador_id}")
def deletar_morador(
    morador_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Deletar um morador (soft delete)"""
    morador = db.query(Morador).filter(Morador.id == morador_id).first()
    
    if not morador:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Morador não encontrado"
        )
    
    # Verificar permissão
    unidade = db.query(Unidade).filter(Unidade.id == morador.unidade_id).first()
    condominio = db.query(Condominio).filter(Condominio.id == unidade.condominio_id).first()
    
    if (current_user.perfil == UserRole.ADMIN_FILHO and 
        condominio.admin_filho_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado a este morador"
        )
    
    # Soft delete
    morador.status = UserStatus.INATIVO
    db.commit()
    
    return {"message": "Morador desativado com sucesso"}

# ==================== FUNCIONALIDADES ESPECÍFICAS ====================

@router.get("/condominio/{condominio_id}", response_model=List[MoradorResponse])
def listar_moradores_por_condominio(
    condominio_id: int,
    skip: int = 0,
    limit: int = 100,
    apenas_ativos: bool = True,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Listar todos os moradores de um condomínio específico"""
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
    
    query = db.query(Morador).join(Unidade).filter(
        Unidade.condominio_id == condominio_id
    )
    
    if apenas_ativos:
        query = query.filter(Morador.status == UserStatus.ATIVO)
    
    moradores = query.offset(skip).limit(limit).all()
    return moradores

@router.get("/unidade/{unidade_id}", response_model=List[MoradorResponse])
def listar_moradores_por_unidade(
    unidade_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Listar todos os moradores de uma unidade específica"""
    # Verificar se a unidade existe
    unidade = db.query(Unidade).filter(Unidade.id == unidade_id).first()
    if not unidade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unidade não encontrada"
        )
    
    # Verificar permissão
    condominio = db.query(Condominio).filter(Condominio.id == unidade.condominio_id).first()
    if (current_user.perfil == UserRole.ADMIN_FILHO and 
        condominio.admin_filho_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado a esta unidade"
        )
    
    moradores = db.query(Morador).filter(Morador.unidade_id == unidade_id).all()
    return moradores

@router.get("/elegiveis-sorteio/{condominio_id}")
def listar_moradores_elegiveis_sorteio(
    condominio_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Listar moradores elegíveis para sorteios em um condomínio"""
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
    
    moradores = db.query(Morador).join(Unidade).filter(
        Unidade.condominio_id == condominio_id,
        Morador.elegivel_sorteio == True,
        Morador.status == UserStatus.ATIVO
    ).all()
    
    return [
        {
            "id": morador.id,
            "nome_completo": morador.nome_completo,
            "unidade": f"{morador.unidade.torre or ''} - Apt {morador.unidade.numero_apartamento}",
            "tipo_morador": morador.tipo_morador.value,
            "vagas_permitidas": morador.vagas_permitidas,
            "telefone_whatsapp": morador.telefone_whatsapp
        }
        for morador in moradores
    ]

@router.post("/{morador_id}/toggle-elegibilidade")
def toggle_elegibilidade_sorteio(
    morador_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Alternar elegibilidade do morador para sorteios"""
    morador = db.query(Morador).filter(Morador.id == morador_id).first()
    
    if not morador:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Morador não encontrado"
        )
    
    # Verificar permissão
    unidade = db.query(Unidade).filter(Unidade.id == morador.unidade_id).first()
    condominio = db.query(Condominio).filter(Condominio.id == unidade.condominio_id).first()
    
    if (current_user.perfil == UserRole.ADMIN_FILHO and 
        condominio.admin_filho_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado a este morador"
        )
    
    # Alternar elegibilidade
    morador.elegivel_sorteio = not morador.elegivel_sorteio
    db.commit()
    
    return {
        "message": f"Elegibilidade {'ativada' if morador.elegivel_sorteio else 'desativada'} com sucesso",
        "elegivel_sorteio": morador.elegivel_sorteio
    }

@router.get("/estatisticas/{condominio_id}")
def obter_estatisticas_moradores(
    condominio_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter estatísticas dos moradores de um condomínio"""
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
    
    # Calcular estatísticas
    total_moradores = db.query(Morador).join(Unidade).filter(
        Unidade.condominio_id == condominio_id
    ).count()
    
    moradores_ativos = db.query(Morador).join(Unidade).filter(
        Unidade.condominio_id == condominio_id,
        Morador.status == UserStatus.ATIVO
    ).count()
    
    moradores_elegiveis = db.query(Morador).join(Unidade).filter(
        Unidade.condominio_id == condominio_id,
        Morador.elegivel_sorteio == True,
        Morador.status == UserStatus.ATIVO
    ).count()
    
    # Estatísticas por tipo
    tipos_morador = db.query(
        Morador.tipo_morador,
        db.func.count(Morador.id).label('count')
    ).join(Unidade).filter(
        Unidade.condominio_id == condominio_id,
        Morador.status == UserStatus.ATIVO
    ).group_by(Morador.tipo_morador).all()
    
    estatisticas_tipos = [
        {"tipo": tipo.value, "quantidade": count}
        for tipo, count in tipos_morador
    ]
    
    return {
        "condominio_id": condominio_id,
        "total_moradores": total_moradores,
        "moradores_ativos": moradores_ativos,
        "moradores_elegiveis_sorteio": moradores_elegiveis,
        "estatisticas_por_tipo": estatisticas_tipos
    }

@router.post("/buscar")
def buscar_moradores(
    termo_busca: str,
    condominio_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Buscar moradores por nome, CPF ou email"""
    if len(termo_busca) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Termo de busca deve ter pelo menos 3 caracteres"
        )
    
    query = db.query(Morador).join(Unidade).join(Condominio)
    
    # Filtrar por usuário se não for admin_pai
    if current_user.perfil == UserRole.ADMIN_FILHO:
        query = query.filter(Condominio.admin_filho_id == current_user.id)
    elif current_user.perfil not in [UserRole.ADMIN_PAI, UserRole.ADMIN_FILHO]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado"
        )
    
    # Filtrar por condomínio se especificado
    if condominio_id:
        query = query.filter(Condominio.id == condominio_id)
    
    # Buscar por nome, CPF ou email
    termo = f"%{termo_busca}%"
    moradores = query.filter(
        db.or_(
            Morador.nome_completo.ilike(termo),
            Morador.cpf.ilike(termo),
            Morador.email.ilike(termo)
        )
    ).limit(50).all()
    
    return [
        {
            "id": morador.id,
            "nome_completo": morador.nome_completo,
            "cpf": morador.cpf,
            "email": morador.email,
            "unidade": f"{morador.unidade.torre or ''} - Apt {morador.unidade.numero_apartamento}",
            "condominio": morador.unidade.condominio.nome,
            "tipo_morador": morador.tipo_morador.value,
            "status": morador.status.value
        }
        for morador in moradores
    ]

