from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, func
from typing import List, Optional
from datetime import datetime, timedelta
import uuid
import json
import qrcode
import io
import base64
from PIL import Image

from database import get_db, Condominio, Tecnico, Ativo, VinculoTecnicoAtivo, Chamado, AnexoChamado, ComentarioChamado, SLARegistro, NotificacaoChamado
from database import StatusChamado, PrioridadeChamado, TipoAtivo, CriticidadeAtivo, TipoAnexo
from auth import get_current_user
from schemas import (
    TecnicoCreate, TecnicoUpdate, TecnicoResponse,
    AtivoCreate, AtivoUpdate, AtivoResponse,
    ChamadoCreate, ChamadoUpdate, ChamadoResponse, ChamadoPublicCreate,
    VinculoTecnicoAtivoCreate, VinculoTecnicoAtivoResponse,
    ComentarioChamadoCreate, ComentarioChamadoResponse
)

router = APIRouter(prefix="/api/chamados", tags=["Gestão de Chamados"])

# ==================== TÉCNICOS ====================

@router.post("/tecnicos", response_model=TecnicoResponse)
def criar_tecnico(
    tecnico: TecnicoCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Criar novo técnico"""
    if current_user.perfil not in ["admin_master", "admin_filho"]:
        raise HTTPException(status_code=403, detail="Acesso negado")
    
    # Verificar se condomínio existe
    condominio = db.query(Condominio).filter(Condominio.id == tecnico.condominio_id).first()
    if not condominio:
        raise HTTPException(status_code=404, detail="Condomínio não encontrado")
    
    # Verificar duplicata por email
    if tecnico.email:
        existing = db.query(Tecnico).filter(
            and_(Tecnico.email == tecnico.email, Tecnico.condominio_id == tecnico.condominio_id)
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email já cadastrado para este condomínio")
    
    db_tecnico = Tecnico(**tecnico.dict())
    db.add(db_tecnico)
    db.commit()
    db.refresh(db_tecnico)
    
    return db_tecnico

@router.get("/tecnicos", response_model=List[TecnicoResponse])
def listar_tecnicos(
    condominio_id: int,
    ativo: Optional[bool] = None,
    especialidade: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Listar técnicos com filtros"""
    query = db.query(Tecnico).filter(Tecnico.condominio_id == condominio_id)
    
    if ativo is not None:
        query = query.filter(Tecnico.ativo == ativo)
    
    if especialidade:
        query = query.filter(Tecnico.especialidades.contains(especialidade))
    
    tecnicos = query.offset(skip).limit(limit).all()
    return tecnicos

@router.get("/tecnicos/{tecnico_id}", response_model=TecnicoResponse)
def obter_tecnico(
    tecnico_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Obter técnico por ID"""
    tecnico = db.query(Tecnico).filter(Tecnico.id == tecnico_id).first()
    if not tecnico:
        raise HTTPException(status_code=404, detail="Técnico não encontrado")
    
    return tecnico

@router.put("/tecnicos/{tecnico_id}", response_model=TecnicoResponse)
def atualizar_tecnico(
    tecnico_id: int,
    tecnico_update: TecnicoUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Atualizar técnico"""
    if current_user.perfil not in ["admin_master", "admin_filho"]:
        raise HTTPException(status_code=403, detail="Acesso negado")
    
    tecnico = db.query(Tecnico).filter(Tecnico.id == tecnico_id).first()
    if not tecnico:
        raise HTTPException(status_code=404, detail="Técnico não encontrado")
    
    for field, value in tecnico_update.dict(exclude_unset=True).items():
        setattr(tecnico, field, value)
    
    db.commit()
    db.refresh(tecnico)
    return tecnico

@router.delete("/tecnicos/{tecnico_id}")
def desativar_tecnico(
    tecnico_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Desativar técnico (soft delete)"""
    if current_user.perfil not in ["admin_master", "admin_filho"]:
        raise HTTPException(status_code=403, detail="Acesso negado")
    
    tecnico = db.query(Tecnico).filter(Tecnico.id == tecnico_id).first()
    if not tecnico:
        raise HTTPException(status_code=404, detail="Técnico não encontrado")
    
    tecnico.ativo = False
    db.commit()
    
    return {"message": "Técnico desativado com sucesso"}

# ==================== ATIVOS ====================

@router.post("/ativos", response_model=AtivoResponse)
def criar_ativo(
    ativo: AtivoCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Criar novo ativo"""
    if current_user.perfil not in ["admin_master", "admin_filho"]:
        raise HTTPException(status_code=403, detail="Acesso negado")
    
    # Verificar se condomínio existe
    condominio = db.query(Condominio).filter(Condominio.id == ativo.condominio_id).first()
    if not condominio:
        raise HTTPException(status_code=404, detail="Condomínio não encontrado")
    
    # Gerar slug único para QR Code
    qr_slug = f"{condominio.nome.lower().replace(' ', '-')}/{ativo.tipo.value}/{uuid.uuid4().hex[:8]}"
    
    db_ativo = Ativo(
        **ativo.dict(),
        qr_slug=qr_slug,
        qr_url=f"/public/chamados/{qr_slug}"
    )
    
    db.add(db_ativo)
    db.commit()
    db.refresh(db_ativo)
    
    return db_ativo

@router.get("/ativos", response_model=List[AtivoResponse])
def listar_ativos(
    condominio_id: int,
    tipo: Optional[TipoAtivo] = None,
    ativo: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Listar ativos com filtros"""
    query = db.query(Ativo).filter(Ativo.condominio_id == condominio_id)
    
    if tipo:
        query = query.filter(Ativo.tipo == tipo)
    
    if ativo is not None:
        query = query.filter(Ativo.ativo == ativo)
    
    ativos = query.offset(skip).limit(limit).all()
    return ativos

@router.get("/ativos/{ativo_id}/qrcode")
def gerar_qrcode(
    ativo_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Gerar QR Code para ativo"""
    ativo = db.query(Ativo).filter(Ativo.id == ativo_id).first()
    if not ativo:
        raise HTTPException(status_code=404, detail="Ativo não encontrado")
    
    # Gerar QR Code
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(f"https://movaly.com{ativo.qr_url}")
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Converter para base64
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    img_str = base64.b64encode(buffer.getvalue()).decode()
    
    return {
        "qr_code": f"data:image/png;base64,{img_str}",
        "url": ativo.qr_url,
        "slug": ativo.qr_slug
    }

# ==================== VÍNCULOS TÉCNICO-ATIVO ====================

@router.post("/vinculos", response_model=VinculoTecnicoAtivoResponse)
def criar_vinculo(
    vinculo: VinculoTecnicoAtivoCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Criar vínculo entre técnico e ativo"""
    if current_user.perfil not in ["admin_master", "admin_filho"]:
        raise HTTPException(status_code=403, detail="Acesso negado")
    
    # Verificar se técnico e ativo existem
    tecnico = db.query(Tecnico).filter(Tecnico.id == vinculo.tecnico_id).first()
    ativo = db.query(Ativo).filter(Ativo.id == vinculo.ativo_id).first()
    
    if not tecnico or not ativo:
        raise HTTPException(status_code=404, detail="Técnico ou ativo não encontrado")
    
    db_vinculo = VinculoTecnicoAtivo(**vinculo.dict())
    db.add(db_vinculo)
    db.commit()
    db.refresh(db_vinculo)
    
    return db_vinculo

# ==================== CHAMADOS ====================

@router.post("/public", response_model=dict)
def criar_chamado_publico(
    problema_slug: str = Form(...),
    descricao: str = Form(...),
    morador_nome: Optional[str] = Form(None),
    morador_unidade: Optional[str] = Form(None),
    morador_email: Optional[str] = Form(None),
    morador_whatsapp: Optional[str] = Form(None),
    consentimento: bool = Form(False),
    arquivos: List[UploadFile] = File([]),
    db: Session = Depends(get_db)
):
    """Criar chamado via QR Code (público)"""
    # Buscar ativo pelo slug
    ativo = db.query(Ativo).filter(Ativo.qr_slug == problema_slug).first()
    if not ativo:
        raise HTTPException(status_code=404, detail="QR Code inválido")
    
    # Gerar protocolo único
    protocolo = f"CH-{datetime.now().year}-{str(uuid.uuid4().hex[:6]).upper()}"
    
    # Buscar técnico responsável
    vinculo = db.query(VinculoTecnicoAtivo).filter(
        and_(
            VinculoTecnicoAtivo.ativo_id == ativo.id,
            VinculoTecnicoAtivo.ativo == True
        )
    ).order_by(VinculoTecnicoAtivo.prioridade).first()
    
    tecnico_id = vinculo.tecnico_id if vinculo else None
    
    # Criar chamado
    chamado = Chamado(
        protocolo=protocolo,
        condominio_id=ativo.condominio_id,
        ativo_id=ativo.id,
        tecnico_atual_id=tecnico_id,
        descricao=descricao,
        origem_qr_slug=problema_slug,
        morador_nome=morador_nome,
        morador_unidade=morador_unidade,
        morador_email=morador_email,
        morador_whatsapp=morador_whatsapp,
        morador_consentimento=consentimento,
        criticidade=ativo.criticidade,
        prioridade=PrioridadeChamado.MEDIA
    )
    
    db.add(chamado)
    db.commit()
    db.refresh(chamado)
    
    # Processar arquivos (simulado - em produção usar storage)
    for arquivo in arquivos:
        if arquivo.filename:
            anexo = AnexoChamado(
                chamado_id=chamado.id,
                tipo=TipoAnexo.FOTO if arquivo.content_type.startswith('image') else TipoAnexo.AUDIO,
                nome_arquivo=arquivo.filename,
                url_storage=f"/uploads/{chamado.protocolo}/{arquivo.filename}",
                tamanho_bytes=0  # Seria calculado na implementação real
            )
            db.add(anexo)
    
    db.commit()
    
    return {
        "protocolo": protocolo,
        "status": "Novo",
        "acompanhar_url": f"/public/chamados/{protocolo}"
    }

@router.get("/", response_model=List[ChamadoResponse])
def listar_chamados(
    condominio_id: int,
    status: Optional[StatusChamado] = None,
    tecnico_id: Optional[int] = None,
    ativo_id: Optional[int] = None,
    prioridade: Optional[PrioridadeChamado] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Listar chamados com filtros"""
    query = db.query(Chamado).filter(Chamado.condominio_id == condominio_id)
    
    if status:
        query = query.filter(Chamado.status == status)
    
    if tecnico_id:
        query = query.filter(Chamado.tecnico_atual_id == tecnico_id)
    
    if ativo_id:
        query = query.filter(Chamado.ativo_id == ativo_id)
    
    if prioridade:
        query = query.filter(Chamado.prioridade == prioridade)
    
    chamados = query.order_by(desc(Chamado.created_at)).offset(skip).limit(limit).all()
    return chamados

@router.get("/{chamado_id}", response_model=ChamadoResponse)
def obter_chamado(
    chamado_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Obter chamado por ID"""
    chamado = db.query(Chamado).filter(Chamado.id == chamado_id).first()
    if not chamado:
        raise HTTPException(status_code=404, detail="Chamado não encontrado")
    
    return chamado

@router.put("/{chamado_id}/status")
def atualizar_status_chamado(
    chamado_id: int,
    novo_status: StatusChamado,
    observacao: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Atualizar status do chamado"""
    chamado = db.query(Chamado).filter(Chamado.id == chamado_id).first()
    if not chamado:
        raise HTTPException(status_code=404, detail="Chamado não encontrado")
    
    # Validar transição de status
    status_anterior = chamado.status
    chamado.status = novo_status
    
    # Atualizar timestamps baseado no status
    now = datetime.now()
    if novo_status == StatusChamado.EM_ATENDIMENTO and not chamado.iniciado_em:
        chamado.iniciado_em = now
    elif novo_status == StatusChamado.RESOLVIDO and not chamado.resolvido_em:
        chamado.resolvido_em = now
    elif novo_status == StatusChamado.FECHADO and not chamado.fechado_em:
        chamado.fechado_em = now
    
    db.commit()
    
    # Adicionar comentário do sistema
    if observacao:
        comentario = ComentarioChamado(
            chamado_id=chamado_id,
            autor_id=current_user.id,
            autor_tipo='sindico' if current_user.perfil in ['admin_master', 'admin_filho'] else 'tecnico',
            texto=f"Status alterado de {status_anterior.value} para {novo_status.value}. {observacao}",
            interno=False
        )
        db.add(comentario)
        db.commit()
    
    return {"message": "Status atualizado com sucesso"}

@router.post("/{chamado_id}/comentarios", response_model=ComentarioChamadoResponse)
def adicionar_comentario(
    chamado_id: int,
    comentario: ComentarioChamadoCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Adicionar comentário ao chamado"""
    chamado = db.query(Chamado).filter(Chamado.id == chamado_id).first()
    if not chamado:
        raise HTTPException(status_code=404, detail="Chamado não encontrado")
    
    db_comentario = ComentarioChamado(
        chamado_id=chamado_id,
        autor_id=current_user.id,
        autor_tipo='sindico' if current_user.perfil in ['admin_master', 'admin_filho'] else 'tecnico',
        **comentario.dict()
    )
    
    db.add(db_comentario)
    db.commit()
    db.refresh(db_comentario)
    
    return db_comentario

@router.get("/{chamado_id}/timeline")
def obter_timeline_chamado(
    chamado_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Obter timeline completa do chamado"""
    chamado = db.query(Chamado).filter(Chamado.id == chamado_id).first()
    if not chamado:
        raise HTTPException(status_code=404, detail="Chamado não encontrado")
    
    # Buscar comentários
    comentarios = db.query(ComentarioChamado).filter(
        ComentarioChamado.chamado_id == chamado_id
    ).order_by(ComentarioChamado.created_at).all()
    
    # Buscar anexos
    anexos = db.query(AnexoChamado).filter(
        AnexoChamado.chamado_id == chamado_id
    ).order_by(AnexoChamado.created_at).all()
    
    return {
        "chamado": chamado,
        "comentarios": comentarios,
        "anexos": anexos,
        "timeline": []  # Seria montada cronologicamente em produção
    }

@router.get("/dashboard/kpis")
def obter_kpis_dashboard(
    condominio_id: int,
    periodo_dias: int = 30,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Obter KPIs para dashboard"""
    data_inicio = datetime.now() - timedelta(days=periodo_dias)
    
    # Chamados por status
    chamados_por_status = db.query(
        Chamado.status,
        func.count(Chamado.id).label('total')
    ).filter(
        and_(
            Chamado.condominio_id == condominio_id,
            Chamado.created_at >= data_inicio
        )
    ).group_by(Chamado.status).all()
    
    # Chamados por ativo
    chamados_por_ativo = db.query(
        Ativo.nome,
        Ativo.tipo,
        func.count(Chamado.id).label('total')
    ).join(Chamado).filter(
        and_(
            Chamado.condominio_id == condominio_id,
            Chamado.created_at >= data_inicio
        )
    ).group_by(Ativo.id).order_by(desc('total')).limit(10).all()
    
    # SLA
    total_chamados = db.query(Chamado).filter(
        and_(
            Chamado.condominio_id == condominio_id,
            Chamado.created_at >= data_inicio
        )
    ).count()
    
    chamados_no_sla = db.query(Chamado).filter(
        and_(
            Chamado.condominio_id == condominio_id,
            Chamado.created_at >= data_inicio,
            or_(
                Chamado.resolvido_em.is_(None),
                Chamado.resolvido_em <= Chamado.created_at + timedelta(hours=4)
            )
        )
    ).count()
    
    return {
        "periodo_dias": periodo_dias,
        "total_chamados": total_chamados,
        "chamados_por_status": [{"status": item[0].value, "total": item[1]} for item in chamados_por_status],
        "chamados_por_ativo": [{"ativo": item[0], "tipo": item[1].value, "total": item[2]} for item in chamados_por_ativo],
        "sla_cumprimento": round((chamados_no_sla / total_chamados * 100) if total_chamados > 0 else 0, 1),
        "chamados_abertos": db.query(Chamado).filter(
            and_(
                Chamado.condominio_id == condominio_id,
                Chamado.status.in_([StatusChamado.NOVO, StatusChamado.EM_TRIAGEM, StatusChamado.EM_ATENDIMENTO])
            )
        ).count()
    }

