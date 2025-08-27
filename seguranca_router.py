from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import uuid
from ..database import get_db
from ..auth import get_current_user
from ..schemas import User
import json

router = APIRouter(prefix="/seguranca", tags=["seguranca"])

# ===============================
# GESTÃO DE FUNCIONÁRIOS DE SEGURANÇA
# ===============================

@router.post("/funcionarios")
async def criar_funcionario_seguranca(
    nome: str,
    cpf: str,
    cargo: str,  # porteiro, seguranca, zelador
    telefone: str,
    email: str,
    turno: str,  # manha, tarde, noite, madrugada
    condominio_id: int,
    data_admissao: str,
    salario: Optional[float] = None,
    observacoes: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Criar funcionário de segurança"""
    try:
        funcionario = {
            "id": len(get_funcionarios_mock()) + 1,
            "nome": nome,
            "cpf": cpf,
            "cargo": cargo,
            "telefone": telefone,
            "email": email,
            "turno": turno,
            "condominio_id": condominio_id,
            "data_admissao": data_admissao,
            "salario": salario,
            "observacoes": observacoes,
            "ativo": True,
            "created_at": datetime.now().isoformat(),
            "created_by": current_user.email
        }
        
        return {
            "success": True,
            "message": "Funcionário criado com sucesso",
            "data": funcionario
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao criar funcionário: {str(e)}"
        )

@router.get("/funcionarios")
async def listar_funcionarios_seguranca(
    condominio_id: Optional[int] = None,
    cargo: Optional[str] = None,
    turno: Optional[str] = None,
    ativo: Optional[bool] = True,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Listar funcionários de segurança com filtros"""
    try:
        funcionarios = get_funcionarios_mock()
        
        # Aplicar filtros
        if condominio_id:
            funcionarios = [f for f in funcionarios if f["condominio_id"] == condominio_id]
        if cargo:
            funcionarios = [f for f in funcionarios if f["cargo"] == cargo]
        if turno:
            funcionarios = [f for f in funcionarios if f["turno"] == turno]
        if ativo is not None:
            funcionarios = [f for f in funcionarios if f["ativo"] == ativo]
        
        return {
            "success": True,
            "data": funcionarios,
            "total": len(funcionarios)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao listar funcionários: {str(e)}"
        )

@router.get("/funcionarios/{funcionario_id}")
async def obter_funcionario_seguranca(
    funcionario_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obter detalhes de um funcionário"""
    try:
        funcionarios = get_funcionarios_mock()
        funcionario = next((f for f in funcionarios if f["id"] == funcionario_id), None)
        
        if not funcionario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Funcionário não encontrado"
            )
        
        return {
            "success": True,
            "data": funcionario
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao obter funcionário: {str(e)}"
        )

@router.put("/funcionarios/{funcionario_id}")
async def atualizar_funcionario_seguranca(
    funcionario_id: int,
    nome: Optional[str] = None,
    telefone: Optional[str] = None,
    email: Optional[str] = None,
    turno: Optional[str] = None,
    salario: Optional[float] = None,
    observacoes: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Atualizar funcionário de segurança"""
    try:
        return {
            "success": True,
            "message": "Funcionário atualizado com sucesso",
            "data": {
                "id": funcionario_id,
                "nome": nome or "João Silva",
                "telefone": telefone or "(11) 99999-9999",
                "email": email or "joao@email.com",
                "turno": turno or "noite",
                "salario": salario or 2500.00,
                "observacoes": observacoes,
                "updated_at": datetime.now().isoformat(),
                "updated_by": current_user.email
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao atualizar funcionário: {str(e)}"
        )

@router.delete("/funcionarios/{funcionario_id}")
async def desativar_funcionario_seguranca(
    funcionario_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Desativar funcionário de segurança"""
    try:
        return {
            "success": True,
            "message": "Funcionário desativado com sucesso"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao desativar funcionário: {str(e)}"
        )

# ===============================
# CONTROLE DE ACESSO
# ===============================

@router.post("/acessos")
async def registrar_acesso(
    tipo: str,  # entrada, saida
    pessoa_tipo: str,  # morador, visitante, prestador, funcionario
    pessoa_nome: str,
    pessoa_documento: str,
    unidade: Optional[str] = None,
    autorizacao: Optional[str] = None,
    observacoes: Optional[str] = None,
    funcionario_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Registrar entrada/saída de pessoas"""
    try:
        acesso = {
            "id": len(get_acessos_mock()) + 1,
            "tipo": tipo,
            "pessoa_tipo": pessoa_tipo,
            "pessoa_nome": pessoa_nome,
            "pessoa_documento": pessoa_documento,
            "unidade": unidade,
            "autorizacao": autorizacao,
            "observacoes": observacoes,
            "funcionario_id": funcionario_id,
            "data_hora": datetime.now().isoformat(),
            "created_by": current_user.email
        }
        
        return {
            "success": True,
            "message": "Acesso registrado com sucesso",
            "data": acesso
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao registrar acesso: {str(e)}"
        )

@router.get("/acessos")
async def listar_acessos(
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
    tipo: Optional[str] = None,
    pessoa_tipo: Optional[str] = None,
    unidade: Optional[str] = None,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Listar registros de acesso com filtros"""
    try:
        acessos = get_acessos_mock()
        
        # Aplicar filtros
        if tipo:
            acessos = [a for a in acessos if a["tipo"] == tipo]
        if pessoa_tipo:
            acessos = [a for a in acessos if a["pessoa_tipo"] == pessoa_tipo]
        if unidade:
            acessos = [a for a in acessos if a.get("unidade") == unidade]
        
        # Limitar resultados
        acessos = acessos[:limit]
        
        return {
            "success": True,
            "data": acessos,
            "total": len(acessos)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao listar acessos: {str(e)}"
        )

@router.get("/acessos/relatorio")
async def relatorio_acessos(
    data_inicio: str,
    data_fim: str,
    condominio_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Gerar relatório de acessos por período"""
    try:
        acessos = get_acessos_mock()
        
        # Estatísticas
        total_acessos = len(acessos)
        entradas = len([a for a in acessos if a["tipo"] == "entrada"])
        saidas = len([a for a in acessos if a["tipo"] == "saida"])
        
        por_tipo_pessoa = {}
        for acesso in acessos:
            tipo = acesso["pessoa_tipo"]
            por_tipo_pessoa[tipo] = por_tipo_pessoa.get(tipo, 0) + 1
        
        return {
            "success": True,
            "data": {
                "periodo": f"{data_inicio} a {data_fim}",
                "estatisticas": {
                    "total_acessos": total_acessos,
                    "entradas": entradas,
                    "saidas": saidas,
                    "por_tipo_pessoa": por_tipo_pessoa
                },
                "acessos": acessos
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar relatório: {str(e)}"
        )

# ===============================
# GESTÃO DE INCIDENTES
# ===============================

@router.post("/incidentes")
async def criar_incidente(
    titulo: str,
    descricao: str,
    tipo: str,  # furto, vandalismo, acidente, emergencia, suspeita
    gravidade: str,  # baixa, media, alta, critica
    local: str,
    data_ocorrencia: str,
    funcionario_responsavel_id: Optional[int] = None,
    envolvidos: Optional[str] = None,
    providencias: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Criar registro de incidente"""
    try:
        incidente = {
            "id": len(get_incidentes_mock()) + 1,
            "protocolo": f"INC{datetime.now().strftime('%Y%m%d')}{len(get_incidentes_mock()) + 1:03d}",
            "titulo": titulo,
            "descricao": descricao,
            "tipo": tipo,
            "gravidade": gravidade,
            "local": local,
            "data_ocorrencia": data_ocorrencia,
            "funcionario_responsavel_id": funcionario_responsavel_id,
            "envolvidos": envolvidos,
            "providencias": providencias,
            "status": "aberto",
            "created_at": datetime.now().isoformat(),
            "created_by": current_user.email
        }
        
        return {
            "success": True,
            "message": "Incidente registrado com sucesso",
            "data": incidente
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao criar incidente: {str(e)}"
        )

@router.get("/incidentes")
async def listar_incidentes(
    status: Optional[str] = None,
    tipo: Optional[str] = None,
    gravidade: Optional[str] = None,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Listar incidentes com filtros"""
    try:
        incidentes = get_incidentes_mock()
        
        # Aplicar filtros
        if status:
            incidentes = [i for i in incidentes if i["status"] == status]
        if tipo:
            incidentes = [i for i in incidentes if i["tipo"] == tipo]
        if gravidade:
            incidentes = [i for i in incidentes if i["gravidade"] == gravidade]
        
        return {
            "success": True,
            "data": incidentes,
            "total": len(incidentes)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao listar incidentes: {str(e)}"
        )

@router.get("/incidentes/{incidente_id}")
async def obter_incidente(
    incidente_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obter detalhes de um incidente"""
    try:
        incidentes = get_incidentes_mock()
        incidente = next((i for i in incidentes if i["id"] == incidente_id), None)
        
        if not incidente:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Incidente não encontrado"
            )
        
        return {
            "success": True,
            "data": incidente
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao obter incidente: {str(e)}"
        )

@router.put("/incidentes/{incidente_id}/status")
async def atualizar_status_incidente(
    incidente_id: int,
    status: str,  # aberto, em_andamento, resolvido, fechado
    observacoes: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Atualizar status de um incidente"""
    try:
        return {
            "success": True,
            "message": "Status do incidente atualizado com sucesso",
            "data": {
                "incidente_id": incidente_id,
                "status": status,
                "observacoes": observacoes,
                "updated_at": datetime.now().isoformat(),
                "updated_by": current_user.email
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao atualizar status: {str(e)}"
        )

# ===============================
# MONITORAMENTO E CÂMERAS
# ===============================

@router.get("/cameras")
async def listar_cameras(
    condominio_id: Optional[int] = None,
    local: Optional[str] = None,
    ativa: Optional[bool] = True,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Listar câmeras de segurança"""
    try:
        cameras = get_cameras_mock()
        
        # Aplicar filtros
        if condominio_id:
            cameras = [c for c in cameras if c["condominio_id"] == condominio_id]
        if local:
            cameras = [c for c in cameras if local.lower() in c["local"].lower()]
        if ativa is not None:
            cameras = [c for c in cameras if c["ativa"] == ativa]
        
        return {
            "success": True,
            "data": cameras,
            "total": len(cameras)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao listar câmeras: {str(e)}"
        )

@router.post("/cameras/{camera_id}/evento")
async def registrar_evento_camera(
    camera_id: int,
    tipo_evento: str,  # movimento, pessoa_detectada, veiculo, anomalia
    descricao: str,
    confianca: Optional[float] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Registrar evento detectado por câmera"""
    try:
        evento = {
            "id": len(get_eventos_camera_mock()) + 1,
            "camera_id": camera_id,
            "tipo_evento": tipo_evento,
            "descricao": descricao,
            "confianca": confianca,
            "data_hora": datetime.now().isoformat(),
            "processado": False
        }
        
        return {
            "success": True,
            "message": "Evento registrado com sucesso",
            "data": evento
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao registrar evento: {str(e)}"
        )

@router.get("/eventos-camera")
async def listar_eventos_camera(
    camera_id: Optional[int] = None,
    tipo_evento: Optional[str] = None,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
    processado: Optional[bool] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Listar eventos detectados pelas câmeras"""
    try:
        eventos = get_eventos_camera_mock()
        
        # Aplicar filtros
        if camera_id:
            eventos = [e for e in eventos if e["camera_id"] == camera_id]
        if tipo_evento:
            eventos = [e for e in eventos if e["tipo_evento"] == tipo_evento]
        if processado is not None:
            eventos = [e for e in eventos if e["processado"] == processado]
        
        return {
            "success": True,
            "data": eventos,
            "total": len(eventos)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao listar eventos: {str(e)}"
        )

# ===============================
# DASHBOARD E ESTATÍSTICAS
# ===============================

@router.get("/dashboard")
async def dashboard_seguranca(
    condominio_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Dashboard de segurança com KPIs"""
    try:
        hoje = datetime.now().date()
        
        # KPIs principais
        funcionarios_ativos = len([f for f in get_funcionarios_mock() if f["ativo"]])
        acessos_hoje = len([a for a in get_acessos_mock() if a["data_hora"].startswith(hoje.isoformat())])
        incidentes_abertos = len([i for i in get_incidentes_mock() if i["status"] in ["aberto", "em_andamento"]])
        cameras_ativas = len([c for c in get_cameras_mock() if c["ativa"]])
        
        # Estatísticas por período
        acessos_semana = get_acessos_por_periodo(7)
        incidentes_mes = get_incidentes_por_periodo(30)
        
        return {
            "success": True,
            "data": {
                "kpis": {
                    "funcionarios_ativos": funcionarios_ativos,
                    "acessos_hoje": acessos_hoje,
                    "incidentes_abertos": incidentes_abertos,
                    "cameras_ativas": cameras_ativas
                },
                "graficos": {
                    "acessos_semana": acessos_semana,
                    "incidentes_mes": incidentes_mes,
                    "tipos_incidentes": get_tipos_incidentes_stats(),
                    "acessos_por_tipo": get_acessos_por_tipo_stats()
                },
                "alertas": get_alertas_seguranca(),
                "ultima_atualizacao": datetime.now().isoformat()
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar dashboard: {str(e)}"
        )

# ===============================
# FUNÇÕES AUXILIARES (MOCK DATA)
# ===============================

def get_funcionarios_mock():
    return [
        {
            "id": 1,
            "nome": "João Silva",
            "cpf": "123.456.789-00",
            "cargo": "porteiro",
            "telefone": "(11) 99999-9999",
            "email": "joao@email.com",
            "turno": "manha",
            "condominio_id": 1,
            "data_admissao": "2024-01-15",
            "salario": 2500.00,
            "ativo": True,
            "created_at": "2024-01-15T08:00:00"
        },
        {
            "id": 2,
            "nome": "Maria Santos",
            "cpf": "987.654.321-00",
            "cargo": "seguranca",
            "telefone": "(11) 88888-8888",
            "email": "maria@email.com",
            "turno": "noite",
            "condominio_id": 1,
            "data_admissao": "2024-02-01",
            "salario": 2800.00,
            "ativo": True,
            "created_at": "2024-02-01T20:00:00"
        }
    ]

def get_acessos_mock():
    return [
        {
            "id": 1,
            "tipo": "entrada",
            "pessoa_tipo": "morador",
            "pessoa_nome": "Carlos Silva",
            "pessoa_documento": "123.456.789-00",
            "unidade": "101",
            "data_hora": "2024-12-26T08:30:00",
            "funcionario_id": 1
        },
        {
            "id": 2,
            "tipo": "entrada",
            "pessoa_tipo": "visitante",
            "pessoa_nome": "Ana Costa",
            "pessoa_documento": "987.654.321-00",
            "unidade": "205",
            "autorizacao": "Autorizado por telefone",
            "data_hora": "2024-12-26T14:15:00",
            "funcionario_id": 1
        },
        {
            "id": 3,
            "tipo": "saida",
            "pessoa_tipo": "prestador",
            "pessoa_nome": "José Pereira",
            "pessoa_documento": "456.789.123-00",
            "observacoes": "Manutenção elevador",
            "data_hora": "2024-12-26T16:45:00",
            "funcionario_id": 2
        }
    ]

def get_incidentes_mock():
    return [
        {
            "id": 1,
            "protocolo": "INC20241226001",
            "titulo": "Tentativa de furto na garagem",
            "descricao": "Pessoa suspeita tentando abrir veículos na garagem",
            "tipo": "suspeita",
            "gravidade": "alta",
            "local": "Garagem - Subsolo 1",
            "data_ocorrencia": "2024-12-25T23:30:00",
            "funcionario_responsavel_id": 2,
            "status": "em_andamento",
            "created_at": "2024-12-25T23:35:00"
        },
        {
            "id": 2,
            "protocolo": "INC20241226002",
            "titulo": "Vandalismo no playground",
            "descricao": "Equipamentos danificados no playground infantil",
            "tipo": "vandalismo",
            "gravidade": "media",
            "local": "Área de lazer",
            "data_ocorrencia": "2024-12-26T06:00:00",
            "status": "aberto",
            "created_at": "2024-12-26T06:15:00"
        }
    ]

def get_cameras_mock():
    return [
        {
            "id": 1,
            "nome": "Portaria Principal",
            "local": "Entrada principal",
            "ip": "192.168.1.100",
            "modelo": "Hikvision DS-2CD2143G0-I",
            "resolucao": "4MP",
            "condominio_id": 1,
            "ativa": True,
            "ultima_manutencao": "2024-11-15"
        },
        {
            "id": 2,
            "nome": "Garagem Entrada",
            "local": "Garagem - Entrada",
            "ip": "192.168.1.101",
            "modelo": "Hikvision DS-2CD2143G0-I",
            "resolucao": "4MP",
            "condominio_id": 1,
            "ativa": True,
            "ultima_manutencao": "2024-11-15"
        },
        {
            "id": 3,
            "nome": "Playground",
            "local": "Área de lazer",
            "ip": "192.168.1.102",
            "modelo": "Hikvision DS-2CD2143G0-I",
            "resolucao": "4MP",
            "condominio_id": 1,
            "ativa": False,
            "ultima_manutencao": "2024-10-20"
        }
    ]

def get_eventos_camera_mock():
    return [
        {
            "id": 1,
            "camera_id": 1,
            "tipo_evento": "pessoa_detectada",
            "descricao": "Pessoa não identificada na portaria",
            "confianca": 0.85,
            "data_hora": "2024-12-26T02:30:00",
            "processado": False
        },
        {
            "id": 2,
            "camera_id": 2,
            "tipo_evento": "veiculo",
            "descricao": "Veículo não autorizado na garagem",
            "confianca": 0.92,
            "data_hora": "2024-12-26T01:15:00",
            "processado": True
        }
    ]

def get_acessos_por_periodo(dias):
    """Simular dados de acessos por período"""
    return [
        {"data": "2024-12-20", "entradas": 45, "saidas": 42},
        {"data": "2024-12-21", "entradas": 38, "saidas": 35},
        {"data": "2024-12-22", "entradas": 52, "saidas": 48},
        {"data": "2024-12-23", "entradas": 41, "saidas": 39},
        {"data": "2024-12-24", "entradas": 28, "saidas": 25},
        {"data": "2024-12-25", "entradas": 15, "saidas": 12},
        {"data": "2024-12-26", "entradas": 33, "saidas": 30}
    ]

def get_incidentes_por_periodo(dias):
    """Simular dados de incidentes por período"""
    return [
        {"data": "2024-12-01", "total": 2},
        {"data": "2024-12-08", "total": 1},
        {"data": "2024-12-15", "total": 3},
        {"data": "2024-12-22", "total": 1},
        {"data": "2024-12-26", "total": 2}
    ]

def get_tipos_incidentes_stats():
    """Estatísticas por tipo de incidente"""
    return [
        {"tipo": "suspeita", "total": 5},
        {"tipo": "vandalismo", "total": 3},
        {"tipo": "furto", "total": 2},
        {"tipo": "acidente", "total": 1},
        {"tipo": "emergencia", "total": 1}
    ]

def get_acessos_por_tipo_stats():
    """Estatísticas de acessos por tipo de pessoa"""
    return [
        {"tipo": "morador", "total": 150},
        {"tipo": "visitante", "total": 45},
        {"tipo": "prestador", "total": 25},
        {"tipo": "funcionario", "total": 20}
    ]

def get_alertas_seguranca():
    """Alertas de segurança ativos"""
    return [
        {
            "id": 1,
            "tipo": "camera_offline",
            "titulo": "Câmera offline",
            "descricao": "Câmera do playground está offline há 2 horas",
            "gravidade": "media",
            "data_hora": "2024-12-26T10:00:00"
        },
        {
            "id": 2,
            "tipo": "incidente_aberto",
            "titulo": "Incidente em andamento",
            "descricao": "Tentativa de furto na garagem ainda em investigação",
            "gravidade": "alta",
            "data_hora": "2024-12-25T23:35:00"
        }
    ]

