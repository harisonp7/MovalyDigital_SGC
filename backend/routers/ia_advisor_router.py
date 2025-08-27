from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import uuid
import json
import os
from ..database import get_db
from ..auth import get_current_user
from ..schemas import User

router = APIRouter(prefix="/ia-advisor", tags=["ia-advisor"])

# ===============================
# CHAT COM AGENTE DE IA
# ===============================

@router.post("/chat")
async def chat_com_agente(
    mensagem: str,
    contexto: Optional[str] = None,
    tipo_usuario: str = "sindico",  # sindico, morador, tecnico
    condominio_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Chat com agente de IA especializado em condomínios"""
    try:
        # Simular processamento de IA
        resposta_ia = processar_mensagem_ia(mensagem, tipo_usuario, contexto)
        
        # Salvar conversa no histórico
        conversa = {
            "id": len(get_conversas_mock()) + 1,
            "usuario_id": current_user.id,
            "tipo_usuario": tipo_usuario,
            "condominio_id": condominio_id,
            "mensagem_usuario": mensagem,
            "resposta_ia": resposta_ia["resposta"],
            "fontes": resposta_ia.get("fontes", []),
            "confianca": resposta_ia.get("confianca", 0.95),
            "categoria": resposta_ia.get("categoria", "geral"),
            "data_hora": datetime.now().isoformat(),
            "feedback": None
        }
        
        return {
            "success": True,
            "data": {
                "resposta": resposta_ia["resposta"],
                "fontes": resposta_ia.get("fontes", []),
                "categoria": resposta_ia.get("categoria", "geral"),
                "confianca": resposta_ia.get("confianca", 0.95),
                "sugestoes_acao": resposta_ia.get("sugestoes_acao", []),
                "conversa_id": conversa["id"]
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro no chat com IA: {str(e)}"
        )

@router.get("/chat/historico")
async def obter_historico_chat(
    limite: int = 50,
    tipo_usuario: Optional[str] = None,
    categoria: Optional[str] = None,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obter histórico de conversas com a IA"""
    try:
        conversas = get_conversas_mock()
        
        # Aplicar filtros
        if tipo_usuario:
            conversas = [c for c in conversas if c["tipo_usuario"] == tipo_usuario]
        if categoria:
            conversas = [c for c in conversas if c["categoria"] == categoria]
        
        # Limitar resultados
        conversas = conversas[:limite]
        
        return {
            "success": True,
            "data": conversas,
            "total": len(conversas)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao obter histórico: {str(e)}"
        )

@router.post("/chat/{conversa_id}/feedback")
async def dar_feedback_conversa(
    conversa_id: int,
    feedback: str,  # positivo, negativo, neutro
    comentario: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Dar feedback sobre resposta da IA"""
    try:
        return {
            "success": True,
            "message": "Feedback registrado com sucesso",
            "data": {
                "conversa_id": conversa_id,
                "feedback": feedback,
                "comentario": comentario,
                "data_feedback": datetime.now().isoformat()
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao registrar feedback: {str(e)}"
        )

# ===============================
# BASE DE CONHECIMENTO
# ===============================

@router.post("/conhecimento/upload")
async def upload_documento(
    arquivo: UploadFile = File(...),
    tipo_documento: str = "regulamento",  # regulamento, lei, contrato, ata, convenção
    categoria: str = "geral",
    descricao: Optional[str] = None,
    condominio_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload de documento para base de conhecimento"""
    try:
        # Simular processamento do documento
        documento = {
            "id": len(get_documentos_mock()) + 1,
            "nome": arquivo.filename,
            "tipo": tipo_documento,
            "categoria": categoria,
            "descricao": descricao,
            "condominio_id": condominio_id,
            "tamanho": arquivo.size if hasattr(arquivo, 'size') else 0,
            "status": "processando",
            "data_upload": datetime.now().isoformat(),
            "uploaded_by": current_user.email,
            "indexado": False,
            "extratos": []
        }
        
        return {
            "success": True,
            "message": "Documento enviado para processamento",
            "data": documento
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao fazer upload: {str(e)}"
        )

@router.get("/conhecimento/documentos")
async def listar_documentos(
    tipo: Optional[str] = None,
    categoria: Optional[str] = None,
    status: Optional[str] = None,
    condominio_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Listar documentos da base de conhecimento"""
    try:
        documentos = get_documentos_mock()
        
        # Aplicar filtros
        if tipo:
            documentos = [d for d in documentos if d["tipo"] == tipo]
        if categoria:
            documentos = [d for d in documentos if d["categoria"] == categoria]
        if status:
            documentos = [d for d in documentos if d["status"] == status]
        if condominio_id:
            documentos = [d for d in documentos if d.get("condominio_id") == condominio_id]
        
        return {
            "success": True,
            "data": documentos,
            "total": len(documentos)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao listar documentos: {str(e)}"
        )

@router.delete("/conhecimento/documentos/{documento_id}")
async def remover_documento(
    documento_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remover documento da base de conhecimento"""
    try:
        return {
            "success": True,
            "message": "Documento removido com sucesso"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao remover documento: {str(e)}"
        )

# ===============================
# ANÁLISE DE CONTRATOS
# ===============================

@router.post("/contratos/analisar")
async def analisar_contrato(
    arquivo: UploadFile = File(...),
    tipo_contrato: str = "prestacao_servicos",
    prestador: str = "",
    valor_mensal: Optional[float] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analisar contrato com IA para identificar problemas"""
    try:
        # Simular análise de contrato
        analise = {
            "id": len(get_analises_contratos_mock()) + 1,
            "nome_arquivo": arquivo.filename,
            "tipo_contrato": tipo_contrato,
            "prestador": prestador,
            "valor_mensal": valor_mensal,
            "data_analise": datetime.now().isoformat(),
            "status": "concluida",
            "problemas_encontrados": [
                {
                    "tipo": "sla_ausente",
                    "gravidade": "alta",
                    "descricao": "Contrato não especifica SLA para atendimento de chamados",
                    "recomendacao": "Incluir cláusula com SLA máximo de 24h para chamados urgentes"
                },
                {
                    "tipo": "reajuste_ambiguo",
                    "gravidade": "media",
                    "descricao": "Cláusula de reajuste não especifica índice a ser utilizado",
                    "recomendacao": "Definir índice específico (ex: IPCA, IGP-M) para reajustes anuais"
                }
            ],
            "clausulas_extraidas": {
                "vigencia": "12 meses",
                "valor_mensal": valor_mensal,
                "reajuste": "Anual conforme índices oficiais",
                "rescisao": "30 dias de antecedência",
                "multa_rescisao": "Não especificada"
            },
            "score_qualidade": 7.2,
            "recomendacoes_gerais": [
                "Incluir cláusulas de SLA específicas",
                "Definir penalidades por descumprimento",
                "Especificar índice de reajuste"
            ]
        }
        
        return {
            "success": True,
            "message": "Análise de contrato concluída",
            "data": analise
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro na análise de contrato: {str(e)}"
        )

@router.get("/contratos/analises")
async def listar_analises_contratos(
    tipo_contrato: Optional[str] = None,
    prestador: Optional[str] = None,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Listar análises de contratos realizadas"""
    try:
        analises = get_analises_contratos_mock()
        
        # Aplicar filtros
        if tipo_contrato:
            analises = [a for a in analises if a["tipo_contrato"] == tipo_contrato]
        if prestador:
            analises = [a for a in analises if prestador.lower() in a["prestador"].lower()]
        
        return {
            "success": True,
            "data": analises,
            "total": len(analises)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao listar análises: {str(e)}"
        )

# ===============================
# COMUNICAÇÃO WHATSAPP
# ===============================

@router.post("/whatsapp/broadcast")
async def enviar_broadcast_whatsapp(
    mensagem: str,
    segmentacao: str = "todos",  # todos, torre, bloco, unidades_especificas
    filtros: Optional[Dict[str, Any]] = None,
    agendamento: Optional[str] = None,
    template_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Enviar mensagem broadcast via WhatsApp"""
    try:
        # Simular envio de broadcast
        broadcast = {
            "id": len(get_broadcasts_mock()) + 1,
            "mensagem": mensagem,
            "segmentacao": segmentacao,
            "filtros": filtros or {},
            "agendamento": agendamento,
            "template_id": template_id,
            "status": "enviado" if not agendamento else "agendado",
            "data_envio": datetime.now().isoformat() if not agendamento else agendamento,
            "destinatarios_total": calcular_destinatarios(segmentacao, filtros),
            "entregas": 0,
            "leituras": 0,
            "respostas": 0,
            "created_by": current_user.email
        }
        
        return {
            "success": True,
            "message": "Broadcast enviado com sucesso" if not agendamento else "Broadcast agendado com sucesso",
            "data": broadcast
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao enviar broadcast: {str(e)}"
        )

@router.get("/whatsapp/broadcasts")
async def listar_broadcasts(
    status: Optional[str] = None,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Listar broadcasts enviados"""
    try:
        broadcasts = get_broadcasts_mock()
        
        # Aplicar filtros
        if status:
            broadcasts = [b for b in broadcasts if b["status"] == status]
        
        return {
            "success": True,
            "data": broadcasts,
            "total": len(broadcasts)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao listar broadcasts: {str(e)}"
        )

@router.get("/whatsapp/metricas/{broadcast_id}")
async def obter_metricas_broadcast(
    broadcast_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obter métricas detalhadas de um broadcast"""
    try:
        metricas = {
            "broadcast_id": broadcast_id,
            "destinatarios_total": 150,
            "entregas": 145,
            "falhas_entrega": 5,
            "leituras": 120,
            "respostas": 8,
            "taxa_entrega": 96.7,
            "taxa_leitura": 82.8,
            "taxa_resposta": 5.5,
            "tempo_medio_leitura": "2h 15min",
            "horario_pico_leitura": "19:30",
            "detalhes_falhas": [
                {"motivo": "Número inválido", "quantidade": 3},
                {"motivo": "WhatsApp não instalado", "quantidade": 2}
            ]
        }
        
        return {
            "success": True,
            "data": metricas
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao obter métricas: {str(e)}"
        )

# ===============================
# ALERTAS E MONITORAMENTO
# ===============================

@router.get("/alertas")
async def listar_alertas(
    tipo: Optional[str] = None,
    gravidade: Optional[str] = None,
    status: Optional[str] = "ativo",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Listar alertas gerados pela IA"""
    try:
        alertas = get_alertas_ia_mock()
        
        # Aplicar filtros
        if tipo:
            alertas = [a for a in alertas if a["tipo"] == tipo]
        if gravidade:
            alertas = [a for a in alertas if a["gravidade"] == gravidade]
        if status:
            alertas = [a for a in alertas if a["status"] == status]
        
        return {
            "success": True,
            "data": alertas,
            "total": len(alertas)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao listar alertas: {str(e)}"
        )

@router.put("/alertas/{alerta_id}/status")
async def atualizar_status_alerta(
    alerta_id: int,
    novo_status: str,  # ativo, resolvido, ignorado
    observacoes: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Atualizar status de um alerta"""
    try:
        return {
            "success": True,
            "message": "Status do alerta atualizado com sucesso",
            "data": {
                "alerta_id": alerta_id,
                "status": novo_status,
                "observacoes": observacoes,
                "updated_at": datetime.now().isoformat(),
                "updated_by": current_user.email
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao atualizar alerta: {str(e)}"
        )

# ===============================
# DASHBOARD E ANALYTICS
# ===============================

@router.get("/dashboard")
async def dashboard_ia_advisor(
    periodo: str = "7d",  # 7d, 30d, 90d
    condominio_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Dashboard do IA Advisor com métricas e insights"""
    try:
        dashboard = {
            "periodo": periodo,
            "kpis": {
                "conversas_total": 245,
                "documentos_indexados": 28,
                "alertas_ativos": 5,
                "contratos_analisados": 12,
                "broadcasts_enviados": 18,
                "taxa_satisfacao": 94.2
            },
            "graficos": {
                "conversas_por_dia": get_conversas_por_dia(periodo),
                "categorias_mais_consultadas": get_categorias_populares(),
                "alertas_por_tipo": get_alertas_por_tipo(),
                "satisfacao_por_categoria": get_satisfacao_por_categoria()
            },
            "insights_ia": [
                {
                    "tipo": "tendencia",
                    "titulo": "Aumento de consultas sobre regulamento",
                    "descricao": "Houve um aumento de 35% nas consultas sobre regras de uso de áreas comuns",
                    "recomendacao": "Considere enviar um comunicado esclarecendo as principais regras"
                },
                {
                    "tipo": "oportunidade",
                    "titulo": "Contratos próximos ao vencimento",
                    "descricao": "3 contratos importantes vencem nos próximos 60 dias",
                    "recomendacao": "Inicie processo de renovação ou licitação"
                }
            ],
            "alertas_recentes": get_alertas_ia_mock()[:5],
            "ultima_atualizacao": datetime.now().isoformat()
        }
        
        return {
            "success": True,
            "data": dashboard
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar dashboard: {str(e)}"
        )

# ===============================
# TEMPLATES E CONFIGURAÇÕES
# ===============================

@router.get("/templates")
async def listar_templates(
    tipo: Optional[str] = None,  # comunicado, resposta, contrato
    categoria: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Listar templates disponíveis"""
    try:
        templates = get_templates_mock()
        
        # Aplicar filtros
        if tipo:
            templates = [t for t in templates if t["tipo"] == tipo]
        if categoria:
            templates = [t for t in templates if t["categoria"] == categoria]
        
        return {
            "success": True,
            "data": templates,
            "total": len(templates)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao listar templates: {str(e)}"
        )

@router.post("/templates")
async def criar_template(
    nome: str,
    tipo: str,
    categoria: str,
    conteudo: str,
    variaveis: Optional[List[str]] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Criar novo template"""
    try:
        template = {
            "id": len(get_templates_mock()) + 1,
            "nome": nome,
            "tipo": tipo,
            "categoria": categoria,
            "conteudo": conteudo,
            "variaveis": variaveis or [],
            "ativo": True,
            "created_at": datetime.now().isoformat(),
            "created_by": current_user.email,
            "uso_count": 0
        }
        
        return {
            "success": True,
            "message": "Template criado com sucesso",
            "data": template
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao criar template: {str(e)}"
        )

# ===============================
# FUNÇÕES AUXILIARES (MOCK DATA)
# ===============================

def processar_mensagem_ia(mensagem: str, tipo_usuario: str, contexto: Optional[str] = None):
    """Simular processamento de mensagem pela IA"""
    
    # Respostas baseadas no tipo de usuário e conteúdo da mensagem
    if "regulamento" in mensagem.lower() or "regra" in mensagem.lower():
        return {
            "resposta": "Baseado no regulamento interno do condomínio, as regras para uso de áreas comuns são: 1) Horário de funcionamento das 6h às 22h; 2) Reserva prévia obrigatória; 3) Limite de 4 horas por reserva. Fonte: Regulamento Interno, Artigo 15.",
            "categoria": "regulamento",
            "fontes": ["Regulamento Interno - Artigo 15", "Convenção Condominial - Seção 4.2"],
            "confianca": 0.95,
            "sugestoes_acao": ["Verificar disponibilidade de horários", "Fazer reserva antecipada"]
        }
    
    elif "contrato" in mensagem.lower() or "prestador" in mensagem.lower():
        return {
            "resposta": "Analisando os contratos ativos, identifiquei que o contrato de limpeza possui SLA de 24h para atendimento, mas não especifica penalidades por descumprimento. Recomendo incluir cláusula de multa por atraso. Fonte: Contrato de Limpeza, Cláusula 8.1.",
            "categoria": "contrato",
            "fontes": ["Contrato de Limpeza - Cláusula 8.1", "Lei 8.666/93 - Art. 77"],
            "confianca": 0.88,
            "sugestoes_acao": ["Revisar contrato", "Incluir cláusula de penalidade", "Notificar prestador"]
        }
    
    elif "whatsapp" in mensagem.lower() or "comunicado" in mensagem.lower():
        return {
            "resposta": "Posso ajudar você a criar e enviar comunicados via WhatsApp. Para manutenção de elevador, sugiro o seguinte texto: 'Prezados moradores, informamos que haverá manutenção preventiva do elevador amanhã das 8h às 12h. Pedimos compreensão pelo transtorno.' Deseja que eu envie para todos os moradores?",
            "categoria": "comunicacao",
            "fontes": ["Template de Comunicados", "Boas Práticas de Comunicação"],
            "confianca": 0.92,
            "sugestoes_acao": ["Revisar texto", "Agendar envio", "Segmentar destinatários"]
        }
    
    elif "financeiro" in mensagem.lower() or "orçamento" in mensagem.lower():
        return {
            "resposta": "Com base nos dados financeiros, o orçamento atual está 15% acima do previsto devido ao aumento nos custos de energia. Sugiro revisar contratos de fornecimento e considerar medidas de economia. Fonte: Relatório Financeiro Mensal.",
            "categoria": "financeiro",
            "fontes": ["Relatório Financeiro - Dezembro 2024", "Planilha Orçamentária 2024"],
            "confianca": 0.87,
            "sugestoes_acao": ["Revisar contratos", "Implementar economia", "Convocar assembleia"]
        }
    
    else:
        return {
            "resposta": "Entendi sua consulta. Com base nos documentos disponíveis, posso fornecer informações sobre regulamentos, contratos, comunicações e questões financeiras. Poderia ser mais específico sobre o que precisa saber?",
            "categoria": "geral",
            "fontes": ["Base de Conhecimento Geral"],
            "confianca": 0.75,
            "sugestoes_acao": ["Especificar consulta", "Consultar documentos", "Falar com síndico"]
        }

def calcular_destinatarios(segmentacao: str, filtros: Optional[Dict] = None) -> int:
    """Calcular número de destinatários para broadcast"""
    if segmentacao == "todos":
        return 150
    elif segmentacao == "torre":
        return 75
    elif segmentacao == "bloco":
        return 30
    else:
        return 25

def get_conversas_mock():
    return [
        {
            "id": 1,
            "usuario_id": 1,
            "tipo_usuario": "sindico",
            "mensagem_usuario": "Qual o SLA do contrato de limpeza?",
            "resposta_ia": "O contrato de limpeza possui SLA de 24h para atendimento de solicitações...",
            "categoria": "contrato",
            "confianca": 0.95,
            "data_hora": "2024-12-26T10:30:00",
            "feedback": "positivo"
        },
        {
            "id": 2,
            "usuario_id": 2,
            "tipo_usuario": "morador",
            "mensagem_usuario": "Posso usar a piscina depois das 22h?",
            "resposta_ia": "Conforme o regulamento interno, a piscina funciona das 6h às 22h...",
            "categoria": "regulamento",
            "confianca": 0.98,
            "data_hora": "2024-12-26T15:45:00",
            "feedback": None
        }
    ]

def get_documentos_mock():
    return [
        {
            "id": 1,
            "nome": "Regulamento Interno 2024.pdf",
            "tipo": "regulamento",
            "categoria": "normas",
            "status": "indexado",
            "data_upload": "2024-12-01T09:00:00",
            "tamanho": 2048576,
            "indexado": True
        },
        {
            "id": 2,
            "nome": "Contrato Limpeza.pdf",
            "tipo": "contrato",
            "categoria": "prestadores",
            "status": "indexado",
            "data_upload": "2024-12-15T14:30:00",
            "tamanho": 1024768,
            "indexado": True
        },
        {
            "id": 3,
            "nome": "Lei do Condomínio.pdf",
            "tipo": "lei",
            "categoria": "juridico",
            "status": "processando",
            "data_upload": "2024-12-26T08:15:00",
            "tamanho": 3072000,
            "indexado": False
        }
    ]

def get_analises_contratos_mock():
    return [
        {
            "id": 1,
            "nome_arquivo": "Contrato_Limpeza_2024.pdf",
            "tipo_contrato": "limpeza",
            "prestador": "Empresa Limpa Tudo Ltda",
            "valor_mensal": 3500.00,
            "score_qualidade": 7.2,
            "problemas_encontrados": [
                {
                    "tipo": "sla_ausente",
                    "gravidade": "alta",
                    "descricao": "SLA não especificado para atendimento"
                }
            ],
            "data_analise": "2024-12-20T10:00:00"
        }
    ]

def get_broadcasts_mock():
    return [
        {
            "id": 1,
            "mensagem": "Manutenção do elevador amanhã das 8h às 12h",
            "segmentacao": "todos",
            "status": "enviado",
            "destinatarios_total": 150,
            "entregas": 145,
            "leituras": 120,
            "respostas": 8,
            "data_envio": "2024-12-25T18:00:00"
        },
        {
            "id": 2,
            "mensagem": "Reunião de condomínio na próxima terça",
            "segmentacao": "torre",
            "status": "agendado",
            "destinatarios_total": 75,
            "entregas": 0,
            "leituras": 0,
            "respostas": 0,
            "data_envio": "2024-12-27T09:00:00"
        }
    ]

def get_alertas_ia_mock():
    return [
        {
            "id": 1,
            "tipo": "contrato_vencimento",
            "titulo": "Contrato de segurança vence em 30 dias",
            "descricao": "O contrato com a empresa de segurança vence em 30 dias. Recomendo iniciar processo de renovação.",
            "gravidade": "alta",
            "status": "ativo",
            "data_criacao": "2024-12-26T08:00:00",
            "fonte": "Análise Automática de Contratos"
        },
        {
            "id": 2,
            "tipo": "sla_descumprido",
            "titulo": "SLA de manutenção descumprido",
            "descricao": "Chamado #123 ultrapassou o SLA de 24h estabelecido no contrato.",
            "gravidade": "media",
            "status": "ativo",
            "data_criacao": "2024-12-25T16:30:00",
            "fonte": "Monitoramento de Chamados"
        },
        {
            "id": 3,
            "tipo": "custo_elevado",
            "titulo": "Aumento significativo nos custos",
            "descricao": "Custos de energia aumentaram 25% em relação ao mês anterior.",
            "gravidade": "media",
            "status": "ativo",
            "data_criacao": "2024-12-24T12:00:00",
            "fonte": "Análise Financeira"
        }
    ]

def get_templates_mock():
    return [
        {
            "id": 1,
            "nome": "Comunicado Manutenção",
            "tipo": "comunicado",
            "categoria": "manutencao",
            "conteudo": "Prezados moradores, informamos que haverá manutenção de {equipamento} em {data} das {hora_inicio} às {hora_fim}. Pedimos compreensão pelo transtorno.",
            "variaveis": ["equipamento", "data", "hora_inicio", "hora_fim"],
            "uso_count": 15,
            "ativo": True
        },
        {
            "id": 2,
            "nome": "Resposta Regulamento",
            "tipo": "resposta",
            "categoria": "regulamento",
            "conteudo": "Conforme o regulamento interno, artigo {artigo}, {resposta_especifica}. Para mais informações, consulte o documento completo.",
            "variaveis": ["artigo", "resposta_especifica"],
            "uso_count": 32,
            "ativo": True
        }
    ]

def get_conversas_por_dia(periodo: str):
    return [
        {"data": "2024-12-20", "conversas": 12},
        {"data": "2024-12-21", "conversas": 18},
        {"data": "2024-12-22", "conversas": 15},
        {"data": "2024-12-23", "conversas": 22},
        {"data": "2024-12-24", "conversas": 8},
        {"data": "2024-12-25", "conversas": 5},
        {"data": "2024-12-26", "conversas": 25}
    ]

def get_categorias_populares():
    return [
        {"categoria": "regulamento", "total": 45},
        {"categoria": "contrato", "total": 32},
        {"categoria": "financeiro", "total": 28},
        {"categoria": "comunicacao", "total": 22},
        {"categoria": "geral", "total": 18}
    ]

def get_alertas_por_tipo():
    return [
        {"tipo": "contrato_vencimento", "total": 3},
        {"tipo": "sla_descumprido", "total": 2},
        {"tipo": "custo_elevado", "total": 1},
        {"tipo": "documento_pendente", "total": 1}
    ]

def get_satisfacao_por_categoria():
    return [
        {"categoria": "regulamento", "satisfacao": 96.5},
        {"categoria": "contrato", "satisfacao": 92.3},
        {"categoria": "financeiro", "satisfacao": 89.7},
        {"categoria": "comunicacao", "satisfacao": 94.8},
        {"categoria": "geral", "satisfacao": 87.2}
    ]

