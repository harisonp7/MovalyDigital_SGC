# -*- coding: utf-8 -*-
"""
Admin Master Router - Movaly
============================

Este módulo implementa o painel estratégico exclusivo para Admin Master,
fornecendo visão executiva completa sobre todos os tenants (condomínios),
métricas de negócio, custos, rentabilidade e valor entregue.

Funcionalidades Principais:
- Gestão multi-tenant de condomínios
- Planos, limites e feature flags
- Billing e dunning integrado
- Unit economics e rentabilidade
- KPIs operacionais e valor entregue
- Auditoria e compliance
- Dashboards executivos

Segurança:
- Acesso exclusivo para Admin Master
- RBAC granular por função
- Auditoria completa de ações
- Row Level Security (RLS)

Autor: Manus AI
Data: 2024-12-26
Versão: 1.0.0
"""

from typing import Dict, List, Optional, Any, Union
from datetime import datetime, timedelta, date
from decimal import Decimal
from dataclasses import dataclass, field
from enum import Enum
import json
import secrets
import asyncio
from collections import defaultdict

# FastAPI imports
from fastapi import APIRouter, HTTPException, Depends, Query, Path, Body
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field, validator

# Imports do sistema
from ..observability import logger, metrics, instrument_function
from ..security.audit import audit_logger, AuditAction, AuditCategory, AuditLevel
from ..security.permissions import require_permission, PermissionLevel

# ===============================
# MODELOS DE DADOS
# ===============================

class TenantStatus(str, Enum):
    """Status do tenant (condomínio)."""
    TRIAL = "trial"
    ACTIVE = "active"
    PAST_DUE = "past_due"
    DELINQUENT = "delinquent"
    SUSPENDED = "suspended"
    CANCELED = "canceled"

class PlanoTipo(str, Enum):
    """Tipos de planos disponíveis."""
    STARTER = "starter"
    PRO = "pro"
    ENTERPRISE = "enterprise"
    CUSTOM = "custom"

class BillingStatus(str, Enum):
    """Status de faturamento."""
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"
    CANCELED = "canceled"

class WebhookStatus(str, Enum):
    """Status de processamento de webhook."""
    NOVO = "novo"
    PROCESSADO = "processado"
    ERRO = "erro"
    REPROCESSANDO = "reprocessando"

# ===============================
# SCHEMAS PYDANTIC
# ===============================

class TenantBase(BaseModel):
    """Schema base para tenant."""
    nome: str = Field(..., description="Nome do condomínio")
    cnpj: str = Field(..., description="CNPJ do condomínio")
    endereco: str = Field(..., description="Endereço completo")
    numero_unidades: int = Field(..., description="Número total de unidades")
    contato_sindico: str = Field(..., description="Contato do síndico")
    timezone: str = Field(default="America/Sao_Paulo", description="Timezone")

class TenantCreate(TenantBase):
    """Schema para criação de tenant."""
    plano_id: str = Field(..., description="ID do plano inicial")
    feature_flags: Dict[str, bool] = Field(default_factory=dict, description="Feature flags")
    branding: Dict[str, Any] = Field(default_factory=dict, description="Configurações de marca")

class TenantUpdate(BaseModel):
    """Schema para atualização de tenant."""
    nome: Optional[str] = None
    endereco: Optional[str] = None
    numero_unidades: Optional[int] = None
    contato_sindico: Optional[str] = None
    status: Optional[TenantStatus] = None
    plano_id: Optional[str] = None
    feature_flags: Optional[Dict[str, bool]] = None
    branding: Optional[Dict[str, Any]] = None

class TenantResponse(TenantBase):
    """Schema de resposta para tenant."""
    id: str
    status: TenantStatus
    plano_id: str
    plano_nome: str
    feature_flags: Dict[str, bool]
    branding: Dict[str, Any]
    criado_em: datetime
    atualizado_em: datetime
    
    # Métricas financeiras
    mrr: Decimal
    margem_mensal: Decimal
    custo_total: Decimal
    
    # Métricas operacionais
    usuarios_ativos: int
    chamados_abertos: int
    uptime_percent: float
    
    # Métricas de valor
    economia_estimada: Decimal
    nps_score: Optional[float]
    csat_score: Optional[float]

class PlanoBase(BaseModel):
    """Schema base para plano."""
    nome: str = Field(..., description="Nome do plano")
    tipo: PlanoTipo = Field(..., description="Tipo do plano")
    preco_mensal: Decimal = Field(..., description="Preço mensal em reais")
    descricao: str = Field(..., description="Descrição do plano")

class PlanoLimites(BaseModel):
    """Limites do plano."""
    wa_msgs_mes: int = Field(default=1000, description="Mensagens WhatsApp por mês")
    ia_tokens_mes: int = Field(default=100000, description="Tokens IA por mês")
    storage_gb: int = Field(default=10, description="Storage em GB")
    chamados_simultaneos: int = Field(default=50, description="Chamados simultâneos")
    usuarios_max: int = Field(default=100, description="Usuários máximos")
    api_requests_dia: int = Field(default=10000, description="Requests API por dia")

class PlanoFeatures(BaseModel):
    """Features do plano."""
    chat_ia: bool = Field(default=True, description="Chat com IA")
    whatsapp_broadcast: bool = Field(default=False, description="Broadcast WhatsApp")
    analise_contratos: bool = Field(default=False, description="Análise de contratos")
    relatorios_avancados: bool = Field(default=False, description="Relatórios avançados")
    api_acesso: bool = Field(default=True, description="Acesso à API")
    suporte_prioritario: bool = Field(default=False, description="Suporte prioritário")
    backup_automatico: bool = Field(default=True, description="Backup automático")
    sso_integracoes: bool = Field(default=False, description="SSO e integrações")

class PlanoCreate(PlanoBase):
    """Schema para criação de plano."""
    limites: PlanoLimites
    features: PlanoFeatures
    ativo: bool = Field(default=True, description="Plano ativo")

class PlanoResponse(PlanoCreate):
    """Schema de resposta para plano."""
    id: str
    criado_em: datetime
    atualizado_em: datetime
    tenants_count: int = Field(description="Número de tenants usando este plano")

class UsoMensalResponse(BaseModel):
    """Schema para uso mensal do tenant."""
    tenant_id: str
    mes_referencia: date
    
    # Uso de recursos
    ia_tokens_usados: int
    wa_msgs_enviadas: int
    storage_gb_usado: float
    api_requests: int
    chamados_abertos: int
    chamados_fechados: int
    
    # Métricas de performance
    tempo_resposta_medio: float
    uptime_percent: float
    erros_5xx: int
    
    # Métricas de engajamento
    usuarios_ativos_dia: int
    usuarios_ativos_mes: int
    sessoes_total: int
    tempo_sessao_medio: float

class CustoMensalResponse(BaseModel):
    """Schema para custos mensais do tenant."""
    tenant_id: str
    mes_referencia: date
    
    # Custos por categoria
    custo_ia: Decimal
    custo_whatsapp: Decimal
    custo_storage: Decimal
    custo_compute: Decimal
    custo_database: Decimal
    custo_outros: Decimal
    custo_total: Decimal
    
    # Receita e margem
    receita_mensal: Decimal
    margem_bruta: Decimal
    margem_percent: float

class KPIOperacionalResponse(BaseModel):
    """Schema para KPIs operacionais."""
    tenant_id: str
    periodo: date
    
    # Métricas de atendimento
    mtta_horas: float = Field(description="Mean Time to Acknowledge")
    mttr_horas: float = Field(description="Mean Time to Resolution")
    first_contact_resolution: float = Field(description="% resolução no primeiro contato")
    sla_violacoes: int = Field(description="Número de violações de SLA")
    
    # Métricas de qualidade
    uptime_percent: float
    erro_rate_percent: float
    latencia_p95_ms: float
    
    # Métricas de satisfação
    csat_score: Optional[float] = Field(description="Customer Satisfaction Score")
    nps_score: Optional[float] = Field(description="Net Promoter Score")
    tickets_reabertos: int = Field(description="Tickets reabertos")

class ROIResponse(BaseModel):
    """Schema para métricas de ROI e valor entregue."""
    tenant_id: str
    periodo: date
    
    # Eficiência operacional
    delta_mttr_percent: float = Field(description="Melhoria no MTTR (%)")
    reducao_reincidencia_percent: float = Field(description="Redução de reincidência (%)")
    aumento_resolucao_primeiro_contato: float = Field(description="Aumento FCR (%)")
    
    # Economia financeira
    economia_contratos: Decimal = Field(description="Economia em renegociações")
    economia_energia: Decimal = Field(description="Economia energética")
    economia_manutencao: Decimal = Field(description="Economia em manutenção")
    economia_total: Decimal = Field(description="Economia total estimada")
    
    # Valor intangível
    melhoria_comunicacao: float = Field(description="Melhoria na comunicação (%)")
    reducao_reclamacoes: float = Field(description="Redução de reclamações (%)")
    aumento_transparencia: float = Field(description="Aumento da transparência (%)")
    
    # ROI calculado
    roi_percent: float = Field(description="ROI percentual")
    payback_meses: float = Field(description="Payback em meses")

class DashboardExecutivoResponse(BaseModel):
    """Schema para dashboard executivo."""
    periodo: date
    
    # Métricas financeiras globais
    mrr_total: Decimal = Field(description="Monthly Recurring Revenue total")
    arr_total: Decimal = Field(description="Annual Recurring Revenue total")
    churn_rate: float = Field(description="Taxa de churn mensal (%)")
    nrr_percent: float = Field(description="Net Revenue Retention (%)")
    cac: Decimal = Field(description="Customer Acquisition Cost")
    ltv: Decimal = Field(description="Lifetime Value")
    
    # Métricas operacionais globais
    tenants_ativos: int
    usuarios_ativos_total: int
    uptime_global: float
    tickets_abertos_total: int
    
    # Métricas de crescimento
    novos_tenants_mes: int
    expansion_revenue: Decimal
    upgrade_rate: float
    downgrade_rate: float
    
    # Métricas de uso
    ia_tokens_total: int
    wa_msgs_total: int
    storage_total_gb: float
    api_requests_total: int
    
    # Métricas de valor
    economia_total_estimada: Decimal
    roi_medio: float
    nps_medio: float
    csat_medio: float

# ===============================
# SIMULADOR DE DADOS
# ===============================

class AdminMasterDataSimulator:
    """
    Simulador de dados para o módulo Admin Master.
    
    Gera dados realistas para demonstração das funcionalidades
    até que a integração com dados reais seja implementada.
    """
    
    def __init__(self):
        """Inicializa simulador com dados base."""
        self.tenants_data = self._generate_tenants_data()
        self.planos_data = self._generate_planos_data()
        self.uso_data = self._generate_uso_data()
        self.custos_data = self._generate_custos_data()
        self.kpis_data = self._generate_kpis_data()
        self.roi_data = self._generate_roi_data()
    
    def _generate_tenants_data(self) -> List[Dict[str, Any]]:
        """Gera dados simulados de tenants."""
        tenants = []
        
        # Dados base de condomínios
        condominios_base = [
            {"nome": "Residencial Jardim das Flores", "unidades": 120, "plano": "enterprise"},
            {"nome": "Condomínio Vista Verde", "unidades": 80, "plano": "pro"},
            {"nome": "Edifício Central Park", "unidades": 200, "plano": "enterprise"},
            {"nome": "Residencial Boa Vista", "unidades": 45, "plano": "starter"},
            {"nome": "Condomínio Sunset", "unidades": 95, "plano": "pro"},
            {"nome": "Edifício Copacabana", "unidades": 150, "plano": "enterprise"},
            {"nome": "Residencial Primavera", "unidades": 60, "plano": "pro"},
            {"nome": "Condomínio Harmonia", "unidades": 35, "plano": "starter"},
            {"nome": "Edifício Ipanema", "unidades": 180, "plano": "enterprise"},
            {"nome": "Residencial Esperança", "unidades": 70, "plano": "pro"}
        ]
        
        for i, cond in enumerate(condominios_base):
            tenant = {
                "id": f"tenant_{i+1:03d}",
                "nome": cond["nome"],
                "cnpj": f"12.345.678/000{i+1:02d}-{10+i:02d}",
                "endereco": f"Rua das Flores, {100+i*10}, São Paulo - SP",
                "numero_unidades": cond["unidades"],
                "contato_sindico": f"sindico{i+1}@{cond['nome'].lower().replace(' ', '').replace('ã', 'a').replace('ç', 'c')}.com.br",
                "timezone": "America/Sao_Paulo",
                "status": self._random_status(),
                "plano_id": f"plano_{cond['plano']}",
                "plano_nome": cond['plano'].title(),
                "feature_flags": self._generate_feature_flags(cond['plano']),
                "branding": {"cor_primaria": "#2563eb", "logo_url": ""},
                "criado_em": datetime.utcnow() - timedelta(days=30+i*10),
                "atualizado_em": datetime.utcnow() - timedelta(days=i),
                
                # Métricas financeiras
                "mrr": Decimal(str(self._calculate_mrr(cond['plano'], cond['unidades']))),
                "margem_mensal": Decimal(str(self._calculate_margin(cond['plano'], cond['unidades']))),
                "custo_total": Decimal(str(self._calculate_costs(cond['plano'], cond['unidades']))),
                
                # Métricas operacionais
                "usuarios_ativos": int(cond['unidades'] * 0.7),
                "chamados_abertos": max(1, int(cond['unidades'] * 0.05)),
                "uptime_percent": 99.5 + (i % 5) * 0.1,
                
                # Métricas de valor
                "economia_estimada": Decimal(str(cond['unidades'] * 50 + i * 100)),
                "nps_score": 7.5 + (i % 3) * 0.5,
                "csat_score": 4.2 + (i % 4) * 0.2
            }
            tenants.append(tenant)
        
        return tenants
    
    def _random_status(self) -> TenantStatus:
        """Gera status aleatório com distribuição realista."""
        import random
        weights = [0.05, 0.80, 0.08, 0.03, 0.02, 0.02]  # trial, active, past_due, delinquent, suspended, canceled
        return random.choices(list(TenantStatus), weights=weights)[0]
    
    def _generate_feature_flags(self, plano: str) -> Dict[str, bool]:
        """Gera feature flags baseado no plano."""
        base_features = {
            "chat_ia": True,
            "whatsapp_broadcast": False,
            "analise_contratos": False,
            "relatorios_avancados": False,
            "api_acesso": True,
            "suporte_prioritario": False,
            "backup_automatico": True,
            "sso_integracoes": False
        }
        
        if plano == "pro":
            base_features.update({
                "whatsapp_broadcast": True,
                "relatorios_avancados": True
            })
        elif plano == "enterprise":
            base_features.update({
                "whatsapp_broadcast": True,
                "analise_contratos": True,
                "relatorios_avancados": True,
                "suporte_prioritario": True,
                "sso_integracoes": True
            })
        
        return base_features
    
    def _calculate_mrr(self, plano: str, unidades: int) -> float:
        """Calcula MRR baseado no plano e unidades."""
        base_prices = {"starter": 299, "pro": 599, "enterprise": 1299}
        base_price = base_prices.get(plano, 299)
        
        # Adicionar custo por unidade
        unit_cost = {"starter": 2, "pro": 4, "enterprise": 8}
        total = base_price + (unidades * unit_cost.get(plano, 2))
        
        return total
    
    def _calculate_margin(self, plano: str, unidades: int) -> float:
        """Calcula margem baseada no plano."""
        mrr = self._calculate_mrr(plano, unidades)
        costs = self._calculate_costs(plano, unidades)
        return mrr - costs
    
    def _calculate_costs(self, plano: str, unidades: int) -> float:
        """Calcula custos baseados no uso."""
        # Custos base por plano
        base_costs = {"starter": 89, "pro": 179, "enterprise": 389}
        base_cost = base_costs.get(plano, 89)
        
        # Custo variável por unidade
        variable_cost = unidades * 0.8
        
        return base_cost + variable_cost
    
    def _generate_planos_data(self) -> List[Dict[str, Any]]:
        """Gera dados dos planos."""
        return [
            {
                "id": "plano_starter",
                "nome": "Starter",
                "tipo": "starter",
                "preco_mensal": Decimal("299.00"),
                "descricao": "Plano básico para condomínios pequenos",
                "limites": {
                    "wa_msgs_mes": 1000,
                    "ia_tokens_mes": 50000,
                    "storage_gb": 5,
                    "chamados_simultaneos": 25,
                    "usuarios_max": 50,
                    "api_requests_dia": 5000
                },
                "features": {
                    "chat_ia": True,
                    "whatsapp_broadcast": False,
                    "analise_contratos": False,
                    "relatorios_avancados": False,
                    "api_acesso": True,
                    "suporte_prioritario": False,
                    "backup_automatico": True,
                    "sso_integracoes": False
                },
                "ativo": True,
                "criado_em": datetime.utcnow() - timedelta(days=90),
                "atualizado_em": datetime.utcnow() - timedelta(days=30),
                "tenants_count": 2
            },
            {
                "id": "plano_pro",
                "nome": "Professional",
                "tipo": "pro",
                "preco_mensal": Decimal("599.00"),
                "descricao": "Plano avançado para condomínios médios",
                "limites": {
                    "wa_msgs_mes": 5000,
                    "ia_tokens_mes": 200000,
                    "storage_gb": 20,
                    "chamados_simultaneos": 100,
                    "usuarios_max": 200,
                    "api_requests_dia": 20000
                },
                "features": {
                    "chat_ia": True,
                    "whatsapp_broadcast": True,
                    "analise_contratos": False,
                    "relatorios_avancados": True,
                    "api_acesso": True,
                    "suporte_prioritario": False,
                    "backup_automatico": True,
                    "sso_integracoes": False
                },
                "ativo": True,
                "criado_em": datetime.utcnow() - timedelta(days=90),
                "atualizado_em": datetime.utcnow() - timedelta(days=15),
                "tenants_count": 4
            },
            {
                "id": "plano_enterprise",
                "nome": "Enterprise",
                "tipo": "enterprise",
                "preco_mensal": Decimal("1299.00"),
                "descricao": "Plano completo para condomínios grandes",
                "limites": {
                    "wa_msgs_mes": 20000,
                    "ia_tokens_mes": 1000000,
                    "storage_gb": 100,
                    "chamados_simultaneos": 500,
                    "usuarios_max": 1000,
                    "api_requests_dia": 100000
                },
                "features": {
                    "chat_ia": True,
                    "whatsapp_broadcast": True,
                    "analise_contratos": True,
                    "relatorios_avancados": True,
                    "api_acesso": True,
                    "suporte_prioritario": True,
                    "backup_automatico": True,
                    "sso_integracoes": True
                },
                "ativo": True,
                "criado_em": datetime.utcnow() - timedelta(days=90),
                "atualizado_em": datetime.utcnow() - timedelta(days=5),
                "tenants_count": 4
            }
        ]
    
    def _generate_uso_data(self) -> Dict[str, List[Dict[str, Any]]]:
        """Gera dados de uso por tenant."""
        uso_data = {}
        
        for tenant in self.tenants_data:
            tenant_id = tenant["id"]
            uso_data[tenant_id] = []
            
            # Gerar dados dos últimos 6 meses
            for i in range(6):
                mes = date.today().replace(day=1) - timedelta(days=30*i)
                
                # Calcular uso baseado no plano
                plano = tenant["plano_nome"].lower()
                unidades = tenant["numero_unidades"]
                
                uso = {
                    "tenant_id": tenant_id,
                    "mes_referencia": mes,
                    "ia_tokens_usados": int(unidades * 100 * (0.8 + i * 0.1)),
                    "wa_msgs_enviadas": int(unidades * 5 * (0.9 + i * 0.05)),
                    "storage_gb_usado": round(unidades * 0.1 * (1 + i * 0.1), 2),
                    "api_requests": int(unidades * 50 * (0.85 + i * 0.08)),
                    "chamados_abertos": max(1, int(unidades * 0.05)),
                    "chamados_fechados": max(1, int(unidades * 0.04)),
                    "tempo_resposta_medio": round(150 + i * 10, 2),
                    "uptime_percent": round(99.5 + (i % 3) * 0.1, 2),
                    "erros_5xx": max(0, int(unidades * 0.01)),
                    "usuarios_ativos_dia": int(unidades * 0.3),
                    "usuarios_ativos_mes": int(unidades * 0.7),
                    "sessoes_total": int(unidades * 20),
                    "tempo_sessao_medio": round(15 + i * 2, 2)
                }
                
                uso_data[tenant_id].append(uso)
        
        return uso_data
    
    def _generate_custos_data(self) -> Dict[str, List[Dict[str, Any]]]:
        """Gera dados de custos por tenant."""
        custos_data = {}
        
        for tenant in self.tenants_data:
            tenant_id = tenant["id"]
            custos_data[tenant_id] = []
            
            # Gerar dados dos últimos 6 meses
            for i in range(6):
                mes = date.today().replace(day=1) - timedelta(days=30*i)
                
                # Calcular custos baseado no uso
                unidades = tenant["numero_unidades"]
                plano = tenant["plano_nome"].lower()
                
                custo_ia = Decimal(str(unidades * 2.5 * (0.9 + i * 0.05)))
                custo_wa = Decimal(str(unidades * 1.2 * (0.95 + i * 0.02)))
                custo_storage = Decimal(str(unidades * 0.8 * (1 + i * 0.1)))
                custo_compute = Decimal(str(unidades * 3.0 * (0.85 + i * 0.08)))
                custo_db = Decimal(str(unidades * 1.5 * (0.9 + i * 0.05)))
                custo_outros = Decimal(str(unidades * 0.5))
                
                custo_total = custo_ia + custo_wa + custo_storage + custo_compute + custo_db + custo_outros
                receita = tenant["mrr"]
                margem = receita - custo_total
                
                custos = {
                    "tenant_id": tenant_id,
                    "mes_referencia": mes,
                    "custo_ia": custo_ia,
                    "custo_whatsapp": custo_wa,
                    "custo_storage": custo_storage,
                    "custo_compute": custo_compute,
                    "custo_database": custo_db,
                    "custo_outros": custo_outros,
                    "custo_total": custo_total,
                    "receita_mensal": receita,
                    "margem_bruta": margem,
                    "margem_percent": float(margem / receita * 100) if receita > 0 else 0
                }
                
                custos_data[tenant_id].append(custos)
        
        return custos_data
    
    def _generate_kpis_data(self) -> Dict[str, List[Dict[str, Any]]]:
        """Gera dados de KPIs operacionais."""
        kpis_data = {}
        
        for tenant in self.tenants_data:
            tenant_id = tenant["id"]
            kpis_data[tenant_id] = []
            
            # Gerar dados dos últimos 6 meses
            for i in range(6):
                mes = date.today().replace(day=1) - timedelta(days=30*i)
                
                kpis = {
                    "tenant_id": tenant_id,
                    "periodo": mes,
                    "mtta_horas": round(2.5 - i * 0.2, 2),
                    "mttr_horas": round(8.0 - i * 0.5, 2),
                    "first_contact_resolution": round(75 + i * 2, 2),
                    "sla_violacoes": max(0, 5 - i),
                    "uptime_percent": round(99.5 + (i % 3) * 0.1, 2),
                    "erro_rate_percent": round(0.5 - i * 0.05, 3),
                    "latencia_p95_ms": round(200 - i * 10, 2),
                    "csat_score": round(4.2 + i * 0.1, 2),
                    "nps_score": round(7.5 + i * 0.2, 2),
                    "tickets_reabertos": max(0, 3 - i)
                }
                
                kpis_data[tenant_id].append(kpis)
        
        return kpis_data
    
    def _generate_roi_data(self) -> Dict[str, List[Dict[str, Any]]]:
        """Gera dados de ROI e valor entregue."""
        roi_data = {}
        
        for tenant in self.tenants_data:
            tenant_id = tenant["id"]
            roi_data[tenant_id] = []
            
            # Gerar dados dos últimos 6 meses
            for i in range(6):
                mes = date.today().replace(day=1) - timedelta(days=30*i)
                unidades = tenant["numero_unidades"]
                
                economia_contratos = Decimal(str(unidades * 20 + i * 50))
                economia_energia = Decimal(str(unidades * 15 + i * 30))
                economia_manutencao = Decimal(str(unidades * 10 + i * 20))
                economia_total = economia_contratos + economia_energia + economia_manutencao
                
                investimento_mensal = tenant["mrr"]
                roi_percent = float(economia_total / investimento_mensal * 100) if investimento_mensal > 0 else 0
                
                roi = {
                    "tenant_id": tenant_id,
                    "periodo": mes,
                    "delta_mttr_percent": round(15 + i * 3, 2),
                    "reducao_reincidencia_percent": round(25 + i * 2, 2),
                    "aumento_resolucao_primeiro_contato": round(20 + i * 2, 2),
                    "economia_contratos": economia_contratos,
                    "economia_energia": economia_energia,
                    "economia_manutencao": economia_manutencao,
                    "economia_total": economia_total,
                    "melhoria_comunicacao": round(30 + i * 3, 2),
                    "reducao_reclamacoes": round(40 + i * 2, 2),
                    "aumento_transparencia": round(50 + i * 2, 2),
                    "roi_percent": round(roi_percent, 2),
                    "payback_meses": round(12 / (roi_percent / 100) if roi_percent > 0 else 24, 2)
                }
                
                roi_data[tenant_id].append(roi)
        
        return roi_data

# Instância global do simulador
data_simulator = AdminMasterDataSimulator()

# ===============================
# ROUTER
# ===============================

router = APIRouter()

# ===============================
# ENDPOINTS DE TENANTS
# ===============================

@router.get(
    "/tenants",
    summary="Listar Tenants",
    description="Lista todos os tenants (condomínios) com filtros e paginação",
    response_model=List[TenantResponse],
    tags=["Admin Master - Tenants"]
)
@require_permission("admin_master", "read")
@instrument_function("admin_master.list_tenants")
async def list_tenants(
    status: Optional[TenantStatus] = Query(None, description="Filtrar por status"),
    plano: Optional[str] = Query(None, description="Filtrar por plano"),
    q: Optional[str] = Query(None, description="Busca por nome ou CNPJ"),
    limit: int = Query(50, ge=1, le=100, description="Limite de resultados"),
    offset: int = Query(0, ge=0, description="Offset para paginação")
):
    """
    Lista todos os tenants com filtros opcionais.
    
    Permite filtrar por status, plano e busca textual.
    Inclui métricas financeiras e operacionais básicas.
    """
    try:
        tenants = data_simulator.tenants_data.copy()
        
        # Aplicar filtros
        if status:
            tenants = [t for t in tenants if t["status"] == status]
        
        if plano:
            tenants = [t for t in tenants if plano.lower() in t["plano_nome"].lower()]
        
        if q:
            q_lower = q.lower()
            tenants = [t for t in tenants if 
                      q_lower in t["nome"].lower() or 
                      q_lower in t["cnpj"]]
        
        # Aplicar paginação
        total = len(tenants)
        tenants = tenants[offset:offset + limit]
        
        # Log da operação
        logger.info(
            f"Listagem de tenants: {len(tenants)} resultados",
            context={
                "total": total,
                "filters": {"status": status, "plano": plano, "q": q},
                "pagination": {"limit": limit, "offset": offset}
            }
        )
        
        return tenants
        
    except Exception as e:
        logger.error(f"Erro ao listar tenants: {str(e)}", error=e)
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@router.get(
    "/tenants/{tenant_id}",
    summary="Obter Tenant",
    description="Obtém detalhes completos de um tenant específico",
    response_model=TenantResponse,
    tags=["Admin Master - Tenants"]
)
@require_permission("admin_master", "read")
@instrument_function("admin_master.get_tenant")
async def get_tenant(
    tenant_id: str = Path(..., description="ID do tenant")
):
    """
    Obtém detalhes completos de um tenant.
    
    Inclui todas as métricas financeiras, operacionais
    e de valor entregue.
    """
    try:
        tenant = next((t for t in data_simulator.tenants_data if t["id"] == tenant_id), None)
        
        if not tenant:
            raise HTTPException(status_code=404, detail="Tenant não encontrado")
        
        logger.info(f"Detalhes do tenant obtidos: {tenant_id}")
        
        return tenant
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao obter tenant {tenant_id}: {str(e)}", error=e)
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@router.put(
    "/tenants/{tenant_id}",
    summary="Atualizar Tenant",
    description="Atualiza dados de um tenant",
    response_model=TenantResponse,
    tags=["Admin Master - Tenants"]
)
@require_permission("admin_master", "write")
@instrument_function("admin_master.update_tenant")
async def update_tenant(
    tenant_id: str = Path(..., description="ID do tenant"),
    tenant_data: TenantUpdate = Body(..., description="Dados para atualização")
):
    """
    Atualiza dados de um tenant.
    
    Permite alterar informações básicas, status, plano
    e configurações avançadas.
    """
    try:
        # Encontrar tenant
        tenant_index = next((i for i, t in enumerate(data_simulator.tenants_data) if t["id"] == tenant_id), None)
        
        if tenant_index is None:
            raise HTTPException(status_code=404, detail="Tenant não encontrado")
        
        tenant = data_simulator.tenants_data[tenant_index]
        
        # Dados antes da alteração (para auditoria)
        dados_antes = tenant.copy()
        
        # Aplicar atualizações
        update_data = tenant_data.dict(exclude_unset=True)
        for key, value in update_data.items():
            if key in tenant:
                tenant[key] = value
        
        tenant["atualizado_em"] = datetime.utcnow()
        
        # Auditoria
        await audit_logger.log_action(
            action=AuditAction.TENANT_UPDATED,
            category=AuditCategory.ADMIN,
            level=AuditLevel.INFO,
            description=f"Tenant {tenant_id} atualizado",
            details={
                "tenant_id": tenant_id,
                "changes": update_data,
                "before": dados_antes,
                "after": tenant
            }
        )
        
        logger.info(f"Tenant atualizado: {tenant_id}")
        
        return tenant
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao atualizar tenant {tenant_id}: {str(e)}", error=e)
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@router.post(
    "/tenants/{tenant_id}/actions/{action}",
    summary="Ações do Tenant",
    description="Executa ações específicas no tenant (bloquear, desbloquear, etc.)",
    tags=["Admin Master - Tenants"]
)
@require_permission("admin_master", "admin")
@instrument_function("admin_master.tenant_action")
async def tenant_action(
    tenant_id: str = Path(..., description="ID do tenant"),
    action: str = Path(..., description="Ação a executar"),
    reason: Optional[str] = Body(None, description="Motivo da ação")
):
    """
    Executa ações administrativas no tenant.
    
    Ações disponíveis:
    - bloquear: Bloqueia acesso do tenant
    - desbloquear: Desbloqueia acesso do tenant
    - suspender: Suspende temporariamente
    - reativar: Reativa tenant suspenso
    """
    try:
        # Encontrar tenant
        tenant_index = next((i for i, t in enumerate(data_simulator.tenants_data) if t["id"] == tenant_id), None)
        
        if tenant_index is None:
            raise HTTPException(status_code=404, detail="Tenant não encontrado")
        
        tenant = data_simulator.tenants_data[tenant_index]
        status_anterior = tenant["status"]
        
        # Executar ação
        if action == "bloquear":
            tenant["status"] = TenantStatus.SUSPENDED
        elif action == "desbloquear":
            tenant["status"] = TenantStatus.ACTIVE
        elif action == "suspender":
            tenant["status"] = TenantStatus.SUSPENDED
        elif action == "reativar":
            tenant["status"] = TenantStatus.ACTIVE
        else:
            raise HTTPException(status_code=400, detail=f"Ação não suportada: {action}")
        
        tenant["atualizado_em"] = datetime.utcnow()
        
        # Auditoria
        await audit_logger.log_action(
            action=AuditAction.TENANT_ACTION,
            category=AuditCategory.ADMIN,
            level=AuditLevel.WARNING,
            description=f"Ação '{action}' executada no tenant {tenant_id}",
            details={
                "tenant_id": tenant_id,
                "action": action,
                "status_anterior": status_anterior,
                "status_novo": tenant["status"],
                "reason": reason
            }
        )
        
        logger.info(f"Ação '{action}' executada no tenant {tenant_id}")
        
        return {
            "success": True,
            "message": f"Ação '{action}' executada com sucesso",
            "tenant_id": tenant_id,
            "status_anterior": status_anterior,
            "status_novo": tenant["status"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao executar ação '{action}' no tenant {tenant_id}: {str(e)}", error=e)
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

# ===============================
# ENDPOINTS DE PLANOS
# ===============================

@router.get(
    "/planos",
    summary="Listar Planos",
    description="Lista todos os planos disponíveis",
    response_model=List[PlanoResponse],
    tags=["Admin Master - Planos"]
)
@require_permission("admin_master", "read")
@instrument_function("admin_master.list_planos")
async def list_planos():
    """
    Lista todos os planos disponíveis.
    
    Inclui limites, features e número de tenants
    usando cada plano.
    """
    try:
        planos = data_simulator.planos_data.copy()
        
        logger.info(f"Listagem de planos: {len(planos)} planos")
        
        return planos
        
    except Exception as e:
        logger.error(f"Erro ao listar planos: {str(e)}", error=e)
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@router.post(
    "/planos",
    summary="Criar Plano",
    description="Cria novo plano",
    response_model=PlanoResponse,
    tags=["Admin Master - Planos"]
)
@require_permission("admin_master", "admin")
@instrument_function("admin_master.create_plano")
async def create_plano(
    plano_data: PlanoCreate = Body(..., description="Dados do novo plano")
):
    """
    Cria novo plano.
    
    Define limites, features e preços para
    um novo plano de assinatura.
    """
    try:
        # Gerar ID único
        plano_id = f"plano_{secrets.token_hex(8)}"
        
        # Criar plano
        novo_plano = {
            "id": plano_id,
            **plano_data.dict(),
            "criado_em": datetime.utcnow(),
            "atualizado_em": datetime.utcnow(),
            "tenants_count": 0
        }
        
        # Adicionar à lista
        data_simulator.planos_data.append(novo_plano)
        
        # Auditoria
        await audit_logger.log_action(
            action=AuditAction.PLAN_CREATED,
            category=AuditCategory.ADMIN,
            level=AuditLevel.INFO,
            description=f"Plano criado: {novo_plano['nome']}",
            details={
                "plano_id": plano_id,
                "plano_data": novo_plano
            }
        )
        
        logger.info(f"Plano criado: {plano_id}")
        
        return novo_plano
        
    except Exception as e:
        logger.error(f"Erro ao criar plano: {str(e)}", error=e)
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

# ===============================
# ENDPOINTS DE USO E CUSTOS
# ===============================

@router.get(
    "/tenants/{tenant_id}/uso",
    summary="Uso do Tenant",
    description="Obtém dados de uso de recursos do tenant",
    response_model=List[UsoMensalResponse],
    tags=["Admin Master - Uso"]
)
@require_permission("admin_master", "read")
@instrument_function("admin_master.get_tenant_usage")
async def get_tenant_usage(
    tenant_id: str = Path(..., description="ID do tenant"),
    meses: int = Query(6, ge=1, le=12, description="Número de meses")
):
    """
    Obtém dados de uso de recursos do tenant.
    
    Inclui tokens IA, mensagens WhatsApp, storage,
    API requests e métricas de performance.
    """
    try:
        uso_data = data_simulator.uso_data.get(tenant_id, [])
        
        if not uso_data:
            raise HTTPException(status_code=404, detail="Dados de uso não encontrados")
        
        # Limitar aos últimos N meses
        uso_data = uso_data[:meses]
        
        logger.info(f"Dados de uso obtidos para tenant {tenant_id}: {len(uso_data)} meses")
        
        return uso_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao obter uso do tenant {tenant_id}: {str(e)}", error=e)
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@router.get(
    "/tenants/{tenant_id}/custos",
    summary="Custos do Tenant",
    description="Obtém dados de custos e rentabilidade do tenant",
    response_model=List[CustoMensalResponse],
    tags=["Admin Master - Custos"]
)
@require_permission("admin_master", "read")
@instrument_function("admin_master.get_tenant_costs")
async def get_tenant_costs(
    tenant_id: str = Path(..., description="ID do tenant"),
    meses: int = Query(6, ge=1, le=12, description="Número de meses")
):
    """
    Obtém dados de custos e rentabilidade do tenant.
    
    Inclui custos por categoria, receita e margem
    para análise de unit economics.
    """
    try:
        custos_data = data_simulator.custos_data.get(tenant_id, [])
        
        if not custos_data:
            raise HTTPException(status_code=404, detail="Dados de custos não encontrados")
        
        # Limitar aos últimos N meses
        custos_data = custos_data[:meses]
        
        logger.info(f"Dados de custos obtidos para tenant {tenant_id}: {len(custos_data)} meses")
        
        return custos_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao obter custos do tenant {tenant_id}: {str(e)}", error=e)
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

# ===============================
# ENDPOINTS DE KPIs E ROI
# ===============================

@router.get(
    "/tenants/{tenant_id}/kpis",
    summary="KPIs Operacionais",
    description="Obtém KPIs operacionais do tenant",
    response_model=List[KPIOperacionalResponse],
    tags=["Admin Master - KPIs"]
)
@require_permission("admin_master", "read")
@instrument_function("admin_master.get_tenant_kpis")
async def get_tenant_kpis(
    tenant_id: str = Path(..., description="ID do tenant"),
    meses: int = Query(6, ge=1, le=12, description="Número de meses")
):
    """
    Obtém KPIs operacionais do tenant.
    
    Inclui MTTA, MTTR, uptime, satisfação
    e outras métricas de qualidade.
    """
    try:
        kpis_data = data_simulator.kpis_data.get(tenant_id, [])
        
        if not kpis_data:
            raise HTTPException(status_code=404, detail="Dados de KPIs não encontrados")
        
        # Limitar aos últimos N meses
        kpis_data = kpis_data[:meses]
        
        logger.info(f"KPIs obtidos para tenant {tenant_id}: {len(kpis_data)} meses")
        
        return kpis_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao obter KPIs do tenant {tenant_id}: {str(e)}", error=e)
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@router.get(
    "/tenants/{tenant_id}/roi",
    summary="ROI e Valor Entregue",
    description="Obtém métricas de ROI e valor entregue do tenant",
    response_model=List[ROIResponse],
    tags=["Admin Master - ROI"]
)
@require_permission("admin_master", "read")
@instrument_function("admin_master.get_tenant_roi")
async def get_tenant_roi(
    tenant_id: str = Path(..., description="ID do tenant"),
    meses: int = Query(6, ge=1, le=12, description="Número de meses")
):
    """
    Obtém métricas de ROI e valor entregue.
    
    Inclui economia gerada, melhorias operacionais
    e cálculo de retorno sobre investimento.
    """
    try:
        roi_data = data_simulator.roi_data.get(tenant_id, [])
        
        if not roi_data:
            raise HTTPException(status_code=404, detail="Dados de ROI não encontrados")
        
        # Limitar aos últimos N meses
        roi_data = roi_data[:meses]
        
        logger.info(f"Dados de ROI obtidos para tenant {tenant_id}: {len(roi_data)} meses")
        
        return roi_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao obter ROI do tenant {tenant_id}: {str(e)}", error=e)
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

# ===============================
# DASHBOARD EXECUTIVO
# ===============================

@router.get(
    "/dashboard",
    summary="Dashboard Executivo",
    description="Dashboard executivo com métricas consolidadas",
    response_model=DashboardExecutivoResponse,
    tags=["Admin Master - Dashboard"]
)
@require_permission("admin_master", "read")
@instrument_function("admin_master.get_dashboard")
async def get_dashboard():
    """
    Dashboard executivo com métricas consolidadas.
    
    Fornece visão geral de todos os tenants,
    métricas financeiras, operacionais e de crescimento.
    """
    try:
        # Calcular métricas consolidadas
        tenants = data_simulator.tenants_data
        tenants_ativos = [t for t in tenants if t["status"] == TenantStatus.ACTIVE]
        
        # Métricas financeiras
        mrr_total = sum(t["mrr"] for t in tenants_ativos)
        arr_total = mrr_total * 12
        
        # Métricas operacionais
        usuarios_ativos_total = sum(t["usuarios_ativos"] for t in tenants_ativos)
        tickets_abertos_total = sum(t["chamados_abertos"] for t in tenants_ativos)
        uptime_global = sum(t["uptime_percent"] for t in tenants_ativos) / len(tenants_ativos) if tenants_ativos else 0
        
        # Métricas de crescimento (simuladas)
        novos_tenants_mes = 2
        expansion_revenue = mrr_total * Decimal("0.15")  # 15% de expansão
        
        # Métricas de uso consolidadas
        ia_tokens_total = sum(
            sum(uso["ia_tokens_usados"] for uso in data_simulator.uso_data.get(t["id"], [])[:1])
            for t in tenants_ativos
        )
        
        wa_msgs_total = sum(
            sum(uso["wa_msgs_enviadas"] for uso in data_simulator.uso_data.get(t["id"], [])[:1])
            for t in tenants_ativos
        )
        
        storage_total_gb = sum(
            sum(uso["storage_gb_usado"] for uso in data_simulator.uso_data.get(t["id"], [])[:1])
            for t in tenants_ativos
        )
        
        api_requests_total = sum(
            sum(uso["api_requests"] for uso in data_simulator.uso_data.get(t["id"], [])[:1])
            for t in tenants_ativos
        )
        
        # Métricas de valor
        economia_total_estimada = sum(t["economia_estimada"] for t in tenants_ativos)
        nps_medio = sum(t["nps_score"] for t in tenants_ativos if t["nps_score"]) / len([t for t in tenants_ativos if t["nps_score"]]) if tenants_ativos else 0
        csat_medio = sum(t["csat_score"] for t in tenants_ativos if t["csat_score"]) / len([t for t in tenants_ativos if t["csat_score"]]) if tenants_ativos else 0
        
        dashboard = {
            "periodo": date.today(),
            "mrr_total": mrr_total,
            "arr_total": arr_total,
            "churn_rate": 2.5,  # Simulado
            "nrr_percent": 115.0,  # Simulado
            "cac": Decimal("450.00"),  # Simulado
            "ltv": Decimal("8500.00"),  # Simulado
            "tenants_ativos": len(tenants_ativos),
            "usuarios_ativos_total": usuarios_ativos_total,
            "uptime_global": round(uptime_global, 2),
            "tickets_abertos_total": tickets_abertos_total,
            "novos_tenants_mes": novos_tenants_mes,
            "expansion_revenue": expansion_revenue,
            "upgrade_rate": 8.5,  # Simulado
            "downgrade_rate": 2.1,  # Simulado
            "ia_tokens_total": ia_tokens_total,
            "wa_msgs_total": wa_msgs_total,
            "storage_total_gb": round(storage_total_gb, 2),
            "api_requests_total": api_requests_total,
            "economia_total_estimada": economia_total_estimada,
            "roi_medio": 185.5,  # Simulado
            "nps_medio": round(nps_medio, 2),
            "csat_medio": round(csat_medio, 2)
        }
        
        logger.info("Dashboard executivo gerado")
        
        return dashboard
        
    except Exception as e:
        logger.error(f"Erro ao gerar dashboard: {str(e)}", error=e)
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

# ===============================
# ENDPOINTS DE AUDITORIA
# ===============================

@router.get(
    "/auditoria",
    summary="Logs de Auditoria",
    description="Obtém logs de auditoria com filtros",
    tags=["Admin Master - Auditoria"]
)
@require_permission("admin_master", "read")
@instrument_function("admin_master.get_audit_logs")
async def get_audit_logs(
    tenant_id: Optional[str] = Query(None, description="Filtrar por tenant"),
    acao: Optional[str] = Query(None, description="Filtrar por ação"),
    de: Optional[datetime] = Query(None, description="Data inicial"),
    ate: Optional[datetime] = Query(None, description="Data final"),
    limit: int = Query(100, ge=1, le=1000, description="Limite de resultados")
):
    """
    Obtém logs de auditoria com filtros.
    
    Permite filtrar por tenant, ação, período
    para investigação e compliance.
    """
    try:
        # Simulação de logs de auditoria
        logs = [
            {
                "id": f"audit_{i:06d}",
                "timestamp": datetime.utcnow() - timedelta(hours=i),
                "ator": "admin_master",
                "acao": "tenant_updated" if i % 3 == 0 else "plan_changed" if i % 3 == 1 else "action_executed",
                "tenant_id": f"tenant_{(i % 10) + 1:03d}",
                "detalhes": f"Operação {i} executada com sucesso",
                "ip_address": f"192.168.1.{(i % 254) + 1}",
                "user_agent": "Mozilla/5.0 (Admin Dashboard)"
            }
            for i in range(limit)
        ]
        
        # Aplicar filtros
        if tenant_id:
            logs = [log for log in logs if log["tenant_id"] == tenant_id]
        
        if acao:
            logs = [log for log in logs if acao.lower() in log["acao"].lower()]
        
        if de:
            logs = [log for log in logs if log["timestamp"] >= de]
        
        if ate:
            logs = [log for log in logs if log["timestamp"] <= ate]
        
        logger.info(f"Logs de auditoria obtidos: {len(logs)} registros")
        
        return logs
        
    except Exception as e:
        logger.error(f"Erro ao obter logs de auditoria: {str(e)}", error=e)
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

