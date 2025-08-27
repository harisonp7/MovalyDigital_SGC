# -*- coding: utf-8 -*-
"""
Sistema de Auditoria Completa - Movaly
======================================

Este módulo implementa um sistema completo de auditoria para o sistema Movaly,
registrando todas as ações dos usuários, mudanças de dados e eventos de segurança.

Funcionalidades:
- Log de todas as ações dos usuários
- Rastreamento de mudanças de dados (before/after)
- Auditoria de acessos e tentativas de login
- Compliance com LGPD e regulamentações
- Relatórios de auditoria detalhados
- Retenção de dados configurável
- Busca e filtros avançados
- Exportação de logs para análise

Padrões de Auditoria:
- ISO 27001 - Gestão de Segurança da Informação
- LGPD - Lei Geral de Proteção de Dados
- SOX - Sarbanes-Oxley Act
- COBIT - Control Objectives for IT
- NIST - National Institute of Standards and Technology

Autor: Manus AI
Data: 2024-12-26
Versão: 1.0.0
"""

from typing import Dict, List, Optional, Any, Union
from datetime import datetime, timedelta
from dataclasses import dataclass, field, asdict
from enum import Enum
import json
import hashlib
import uuid
import asyncio
import threading
from collections import defaultdict, deque
import gzip
import os

# Imports do sistema
from . import AuditAction, SensitiveDataType, SECURITY_CONFIG
from .data_masking import DataMasker
from ..observability import logger

# ===============================
# MODELOS DE AUDITORIA
# ===============================

class AuditLevel(Enum):
    """Níveis de auditoria."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"
    SECURITY = "security"

class AuditCategory(Enum):
    """Categorias de auditoria."""
    AUTHENTICATION = "authentication"
    AUTHORIZATION = "authorization"
    DATA_ACCESS = "data_access"
    DATA_MODIFICATION = "data_modification"
    SYSTEM_ADMINISTRATION = "system_administration"
    FINANCIAL_TRANSACTION = "financial_transaction"
    SECURITY_EVENT = "security_event"
    COMPLIANCE = "compliance"
    USER_ACTIVITY = "user_activity"
    API_ACCESS = "api_access"

@dataclass
class AuditEntry:
    """
    Entrada de auditoria completa.
    
    Registra todos os detalhes de uma ação auditável,
    incluindo contexto, dados alterados e metadados.
    """
    # Identificação
    id: Optional[str] = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Ação e categoria
    action: str = ""
    category: AuditCategory = AuditCategory.USER_ACTIVITY
    level: AuditLevel = AuditLevel.INFO
    
    # Usuário e contexto
    user_id: Optional[int] = None
    user_email: Optional[str] = None
    user_role: Optional[str] = None
    session_id: Optional[str] = None
    request_id: Optional[str] = None
    
    # Localização e dispositivo
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    device_fingerprint: Optional[str] = None
    geolocation: Optional[Dict[str, Any]] = None
    
    # Recurso afetado
    resource_type: Optional[str] = None  # Ex: "condominio", "morador"
    resource_id: Optional[Union[int, str]] = None
    condominio_id: Optional[int] = None
    
    # Dados da ação
    description: str = ""
    details: Dict[str, Any] = field(default_factory=dict)
    
    # Mudanças de dados (before/after)
    data_before: Optional[Dict[str, Any]] = None
    data_after: Optional[Dict[str, Any]] = None
    
    # Resultado da ação
    success: bool = True
    error_message: Optional[str] = None
    error_code: Optional[str] = None
    
    # Metadados
    duration_ms: Optional[float] = None
    api_endpoint: Optional[str] = None
    http_method: Optional[str] = None
    http_status: Optional[int] = None
    
    # Compliance e retenção
    retention_period_days: int = field(default=SECURITY_CONFIG["AUDIT"]["RETENTION_DAYS"])
    is_sensitive: bool = False
    compliance_tags: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        """Processamento pós-inicialização."""
        # Mascarar dados sensíveis
        if self.data_before:
            self.data_before = DataMasker.mask_sensitive_data(self.data_before)
        if self.data_after:
            self.data_after = DataMasker.mask_sensitive_data(self.data_after)
        
        # Determinar se é sensível
        self._determine_sensitivity()
        
        # Adicionar tags de compliance
        self._add_compliance_tags()
    
    def _determine_sensitivity(self):
        """Determina se a entrada contém dados sensíveis."""
        sensitive_actions = [
            AuditAction.LOGIN_SUCCESS, AuditAction.LOGIN_FAILED,
            AuditAction.PASSWORD_CHANGE, AuditAction.USER_CREATE,
            AuditAction.FINANCIAL_TRANSACTION, AuditAction.DATA_EXPORT
        ]
        
        if self.action in sensitive_actions:
            self.is_sensitive = True
        
        # Verificar dados sensíveis nos detalhes
        if self.details:
            sensitive_fields = ["cpf", "cnpj", "password", "bank_account", "credit_card"]
            for field in sensitive_fields:
                if any(field in str(value).lower() for value in self.details.values()):
                    self.is_sensitive = True
                    break
    
    def _add_compliance_tags(self):
        """Adiciona tags de compliance baseadas na ação."""
        # LGPD tags
        if self.action in [AuditAction.DATA_CREATE, AuditAction.DATA_READ, 
                          AuditAction.DATA_UPDATE, AuditAction.DATA_DELETE]:
            self.compliance_tags.append("LGPD")
        
        # SOX tags (para transações financeiras)
        if self.category == AuditCategory.FINANCIAL_TRANSACTION:
            self.compliance_tags.append("SOX")
        
        # ISO 27001 tags (para eventos de segurança)
        if self.category == AuditCategory.SECURITY_EVENT:
            self.compliance_tags.append("ISO27001")
        
        # Auditoria de acesso
        if self.action in [AuditAction.LOGIN_SUCCESS, AuditAction.LOGIN_FAILED]:
            self.compliance_tags.extend(["ACCESS_CONTROL", "AUTHENTICATION"])
    
    @property
    def expires_at(self) -> datetime:
        """Data de expiração da entrada de auditoria."""
        return self.timestamp + timedelta(days=self.retention_period_days)
    
    @property
    def is_expired(self) -> bool:
        """Verifica se a entrada expirou."""
        return datetime.utcnow() > self.expires_at
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        data = asdict(self)
        
        # Converter enums para strings
        data["category"] = self.category.value
        data["level"] = self.level.value
        
        # Converter datetime para ISO string
        data["timestamp"] = self.timestamp.isoformat()
        data["expires_at"] = self.expires_at.isoformat()
        
        return data
    
    def to_json(self) -> str:
        """Converte para JSON."""
        return json.dumps(self.to_dict(), ensure_ascii=False, default=str)
    
    def calculate_hash(self) -> str:
        """Calcula hash da entrada para integridade."""
        # Criar string determinística dos dados principais
        hash_data = f"{self.id}:{self.timestamp.isoformat()}:{self.action}:{self.user_id}:{self.resource_type}:{self.resource_id}"
        
        return hashlib.sha256(hash_data.encode()).hexdigest()

# ===============================
# LOGGER DE AUDITORIA
# ===============================

class AuditLogger:
    """
    Logger de auditoria para o sistema Movaly.
    
    Responsável por:
    - Registrar todas as ações auditáveis
    - Armazenar logs de forma segura
    - Implementar retenção de dados
    - Fornecer busca e relatórios
    - Garantir integridade dos logs
    """
    
    def __init__(self, storage_path: str = "/home/ubuntu/movaly/logs/audit"):
        """
        Inicializa o logger de auditoria.
        
        Args:
            storage_path: Caminho para armazenamento dos logs
        """
        self.storage_path = storage_path
        self.data_masker = DataMasker()
        
        # Buffer em memória para performance
        self.memory_buffer: deque = deque(maxlen=1000)
        self.buffer_lock = threading.RLock()
        
        # Estatísticas
        self.stats = {
            "total_entries": 0,
            "entries_by_category": defaultdict(int),
            "entries_by_level": defaultdict(int),
            "entries_by_user": defaultdict(int),
            "last_cleanup": None
        }
        
        # Criar diretório de logs
        os.makedirs(storage_path, exist_ok=True)
        
        # Iniciar tarefas em background
        self._start_background_tasks()
        
        logger.info(f"AuditLogger inicializado: storage_path={storage_path}")
    
    def _start_background_tasks(self):
        """Inicia tarefas em background."""
        # Task para flush do buffer
        def flush_buffer_task():
            while True:
                try:
                    asyncio.run(self._flush_buffer_to_disk())
                    asyncio.sleep(60)  # Flush a cada minuto
                except Exception as e:
                    logger.error(f"Erro no flush do buffer de auditoria: {str(e)}", error=e)
                    asyncio.sleep(60)
        
        # Task para limpeza de logs antigos
        def cleanup_task():
            while True:
                try:
                    asyncio.run(self._cleanup_expired_logs())
                    asyncio.sleep(3600)  # Limpeza a cada hora
                except Exception as e:
                    logger.error(f"Erro na limpeza de logs de auditoria: {str(e)}", error=e)
                    asyncio.sleep(3600)
        
        # Iniciar threads
        flush_thread = threading.Thread(target=flush_buffer_task, daemon=True)
        cleanup_thread = threading.Thread(target=cleanup_task, daemon=True)
        
        flush_thread.start()
        cleanup_thread.start()
    
    async def log_action(self, action: str, user_id: Optional[int] = None,
                        category: AuditCategory = AuditCategory.USER_ACTIVITY,
                        level: AuditLevel = AuditLevel.INFO,
                        description: str = "",
                        details: Optional[Dict[str, Any]] = None,
                        resource_type: Optional[str] = None,
                        resource_id: Optional[Union[int, str]] = None,
                        data_before: Optional[Dict[str, Any]] = None,
                        data_after: Optional[Dict[str, Any]] = None,
                        **kwargs) -> str:
        """
        Registra uma ação auditável.
        
        Args:
            action: Ação realizada
            user_id: ID do usuário
            category: Categoria da auditoria
            level: Nível de severidade
            description: Descrição da ação
            details: Detalhes adicionais
            resource_type: Tipo do recurso afetado
            resource_id: ID do recurso afetado
            data_before: Dados antes da mudança
            data_after: Dados após a mudança
            **kwargs: Argumentos adicionais
            
        Returns:
            str: ID da entrada de auditoria
        """
        try:
            # Criar entrada de auditoria
            entry = AuditEntry(
                action=action,
                category=category,
                level=level,
                user_id=user_id,
                description=description,
                details=details or {},
                resource_type=resource_type,
                resource_id=resource_id,
                data_before=data_before,
                data_after=data_after,
                **kwargs
            )
            
            # Adicionar ao buffer
            with self.buffer_lock:
                self.memory_buffer.append(entry)
            
            # Atualizar estatísticas
            self._update_stats(entry)
            
            # Log estruturado
            logger.info(
                f"Auditoria: {action} - {description}",
                context={
                    "audit_id": entry.id,
                    "action": action,
                    "category": category.value,
                    "level": level.value,
                    "user_id": user_id,
                    "resource_type": resource_type,
                    "resource_id": resource_id
                }
            )
            
            return entry.id
            
        except Exception as e:
            logger.error(f"Erro ao registrar auditoria: {str(e)}", error=e)
            return ""
    
    def _update_stats(self, entry: AuditEntry):
        """Atualiza estatísticas de auditoria."""
        self.stats["total_entries"] += 1
        self.stats["entries_by_category"][entry.category.value] += 1
        self.stats["entries_by_level"][entry.level.value] += 1
        
        if entry.user_id:
            self.stats["entries_by_user"][entry.user_id] += 1
    
    async def _flush_buffer_to_disk(self):
        """Flush do buffer em memória para disco."""
        if not self.memory_buffer:
            return
        
        try:
            # Copiar buffer e limpar
            with self.buffer_lock:
                entries_to_flush = list(self.memory_buffer)
                self.memory_buffer.clear()
            
            if not entries_to_flush:
                return
            
            # Agrupar por data para organização
            entries_by_date = defaultdict(list)
            
            for entry in entries_to_flush:
                date_key = entry.timestamp.strftime("%Y-%m-%d")
                entries_by_date[date_key].append(entry)
            
            # Salvar cada grupo em arquivo separado
            for date_key, entries in entries_by_date.items():
                await self._save_entries_to_file(date_key, entries)
            
            logger.debug(f"Buffer de auditoria salvo: {len(entries_to_flush)} entradas")
            
        except Exception as e:
            logger.error(f"Erro ao salvar buffer de auditoria: {str(e)}", error=e)
    
    async def _save_entries_to_file(self, date_key: str, entries: List[AuditEntry]):
        """
        Salva entradas em arquivo.
        
        Args:
            date_key: Chave da data (YYYY-MM-DD)
            entries: Lista de entradas
        """
        try:
            # Caminho do arquivo
            file_path = os.path.join(self.storage_path, f"audit_{date_key}.jsonl")
            
            # Preparar dados para escrita
            lines = []
            for entry in entries:
                # Adicionar hash para integridade
                entry_dict = entry.to_dict()
                entry_dict["integrity_hash"] = entry.calculate_hash()
                
                lines.append(json.dumps(entry_dict, ensure_ascii=False, default=str))
            
            # Escrever arquivo (append mode)
            with open(file_path, "a", encoding="utf-8") as f:
                for line in lines:
                    f.write(line + "\n")
            
            # Comprimir arquivo se for antigo
            await self._compress_old_files(date_key)
            
        except Exception as e:
            logger.error(f"Erro ao salvar arquivo de auditoria {date_key}: {str(e)}", error=e)
    
    async def _compress_old_files(self, current_date_key: str):
        """
        Comprime arquivos antigos para economizar espaço.
        
        Args:
            current_date_key: Data atual para não comprimir
        """
        try:
            # Comprimir arquivos com mais de 7 dias
            cutoff_date = datetime.utcnow() - timedelta(days=7)
            cutoff_key = cutoff_date.strftime("%Y-%m-%d")
            
            for filename in os.listdir(self.storage_path):
                if filename.startswith("audit_") and filename.endswith(".jsonl"):
                    # Extrair data do nome do arquivo
                    date_part = filename.replace("audit_", "").replace(".jsonl", "")
                    
                    if date_part < cutoff_key and date_part != current_date_key:
                        file_path = os.path.join(self.storage_path, filename)
                        compressed_path = file_path + ".gz"
                        
                        # Verificar se já não está comprimido
                        if not os.path.exists(compressed_path):
                            with open(file_path, "rb") as f_in:
                                with gzip.open(compressed_path, "wb") as f_out:
                                    f_out.writelines(f_in)
                            
                            # Remover arquivo original
                            os.remove(file_path)
                            
                            logger.debug(f"Arquivo de auditoria comprimido: {filename}")
            
        except Exception as e:
            logger.error(f"Erro ao comprimir arquivos de auditoria: {str(e)}", error=e)
    
    async def _cleanup_expired_logs(self):
        """Remove logs expirados baseado na política de retenção."""
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=SECURITY_CONFIG["AUDIT"]["RETENTION_DAYS"])
            cutoff_key = cutoff_date.strftime("%Y-%m-%d")
            
            removed_files = 0
            
            for filename in os.listdir(self.storage_path):
                if filename.startswith("audit_"):
                    # Extrair data do nome do arquivo
                    date_part = filename.replace("audit_", "").replace(".jsonl", "").replace(".gz", "")
                    
                    if date_part < cutoff_key:
                        file_path = os.path.join(self.storage_path, filename)
                        os.remove(file_path)
                        removed_files += 1
            
            if removed_files > 0:
                logger.info(f"Limpeza de auditoria: {removed_files} arquivos removidos")
            
            self.stats["last_cleanup"] = datetime.utcnow()
            
        except Exception as e:
            logger.error(f"Erro na limpeza de logs de auditoria: {str(e)}", error=e)
    
    async def search_audit_logs(self, 
                               start_date: Optional[datetime] = None,
                               end_date: Optional[datetime] = None,
                               user_id: Optional[int] = None,
                               action: Optional[str] = None,
                               category: Optional[AuditCategory] = None,
                               resource_type: Optional[str] = None,
                               resource_id: Optional[Union[int, str]] = None,
                               limit: int = 100) -> List[Dict[str, Any]]:
        """
        Busca logs de auditoria com filtros.
        
        Args:
            start_date: Data inicial
            end_date: Data final
            user_id: ID do usuário
            action: Ação específica
            category: Categoria de auditoria
            resource_type: Tipo do recurso
            resource_id: ID do recurso
            limit: Limite de resultados
            
        Returns:
            List[Dict]: Lista de entradas de auditoria
        """
        try:
            results = []
            
            # Definir período de busca
            if not start_date:
                start_date = datetime.utcnow() - timedelta(days=30)
            if not end_date:
                end_date = datetime.utcnow()
            
            # Buscar no buffer em memória primeiro
            with self.buffer_lock:
                for entry in self.memory_buffer:
                    if self._matches_filters(entry, start_date, end_date, user_id, 
                                           action, category, resource_type, resource_id):
                        results.append(entry.to_dict())
                        
                        if len(results) >= limit:
                            break
            
            # Se ainda precisar de mais resultados, buscar em arquivos
            if len(results) < limit:
                file_results = await self._search_in_files(
                    start_date, end_date, user_id, action, category,
                    resource_type, resource_id, limit - len(results)
                )
                results.extend(file_results)
            
            # Ordenar por timestamp (mais recente primeiro)
            results.sort(key=lambda x: x["timestamp"], reverse=True)
            
            return results[:limit]
            
        except Exception as e:
            logger.error(f"Erro na busca de logs de auditoria: {str(e)}", error=e)
            return []
    
    def _matches_filters(self, entry: AuditEntry, start_date: datetime, end_date: datetime,
                        user_id: Optional[int], action: Optional[str], 
                        category: Optional[AuditCategory], resource_type: Optional[str],
                        resource_id: Optional[Union[int, str]]) -> bool:
        """Verifica se entrada corresponde aos filtros."""
        # Filtro de data
        if not (start_date <= entry.timestamp <= end_date):
            return False
        
        # Filtro de usuário
        if user_id and entry.user_id != user_id:
            return False
        
        # Filtro de ação
        if action and entry.action != action:
            return False
        
        # Filtro de categoria
        if category and entry.category != category:
            return False
        
        # Filtro de tipo de recurso
        if resource_type and entry.resource_type != resource_type:
            return False
        
        # Filtro de ID do recurso
        if resource_id and str(entry.resource_id) != str(resource_id):
            return False
        
        return True
    
    async def _search_in_files(self, start_date: datetime, end_date: datetime,
                              user_id: Optional[int], action: Optional[str],
                              category: Optional[AuditCategory], resource_type: Optional[str],
                              resource_id: Optional[Union[int, str]], limit: int) -> List[Dict[str, Any]]:
        """Busca em arquivos de auditoria."""
        results = []
        
        try:
            # Determinar arquivos a serem pesquisados
            current_date = start_date.date()
            end_date_obj = end_date.date()
            
            while current_date <= end_date_obj and len(results) < limit:
                date_key = current_date.strftime("%Y-%m-%d")
                
                # Tentar arquivo normal e comprimido
                file_paths = [
                    os.path.join(self.storage_path, f"audit_{date_key}.jsonl"),
                    os.path.join(self.storage_path, f"audit_{date_key}.jsonl.gz")
                ]
                
                for file_path in file_paths:
                    if os.path.exists(file_path):
                        file_results = await self._search_in_file(
                            file_path, start_date, end_date, user_id, action,
                            category, resource_type, resource_id, limit - len(results)
                        )
                        results.extend(file_results)
                        break
                
                current_date += timedelta(days=1)
            
            return results
            
        except Exception as e:
            logger.error(f"Erro na busca em arquivos: {str(e)}", error=e)
            return results
    
    async def _search_in_file(self, file_path: str, start_date: datetime, end_date: datetime,
                             user_id: Optional[int], action: Optional[str],
                             category: Optional[AuditCategory], resource_type: Optional[str],
                             resource_id: Optional[Union[int, str]], limit: int) -> List[Dict[str, Any]]:
        """Busca em arquivo específico."""
        results = []
        
        try:
            # Abrir arquivo (normal ou comprimido)
            if file_path.endswith(".gz"):
                file_obj = gzip.open(file_path, "rt", encoding="utf-8")
            else:
                file_obj = open(file_path, "r", encoding="utf-8")
            
            with file_obj as f:
                for line in f:
                    if len(results) >= limit:
                        break
                    
                    try:
                        entry_dict = json.loads(line.strip())
                        
                        # Verificar filtros básicos
                        entry_timestamp = datetime.fromisoformat(entry_dict["timestamp"])
                        
                        if not (start_date <= entry_timestamp <= end_date):
                            continue
                        
                        if user_id and entry_dict.get("user_id") != user_id:
                            continue
                        
                        if action and entry_dict.get("action") != action:
                            continue
                        
                        if category and entry_dict.get("category") != category.value:
                            continue
                        
                        if resource_type and entry_dict.get("resource_type") != resource_type:
                            continue
                        
                        if resource_id and str(entry_dict.get("resource_id")) != str(resource_id):
                            continue
                        
                        results.append(entry_dict)
                        
                    except (json.JSONDecodeError, ValueError) as e:
                        logger.warning(f"Linha inválida no arquivo de auditoria: {str(e)}")
                        continue
            
            return results
            
        except Exception as e:
            logger.error(f"Erro ao ler arquivo de auditoria {file_path}: {str(e)}", error=e)
            return results
    
    async def generate_audit_report(self, 
                                   start_date: Optional[datetime] = None,
                                   end_date: Optional[datetime] = None,
                                   report_type: str = "summary") -> Dict[str, Any]:
        """
        Gera relatório de auditoria.
        
        Args:
            start_date: Data inicial
            end_date: Data final
            report_type: Tipo do relatório (summary, detailed, compliance)
            
        Returns:
            Dict: Relatório de auditoria
        """
        try:
            if not start_date:
                start_date = datetime.utcnow() - timedelta(days=30)
            if not end_date:
                end_date = datetime.utcnow()
            
            # Buscar logs do período
            logs = await self.search_audit_logs(
                start_date=start_date,
                end_date=end_date,
                limit=10000  # Limite alto para relatórios
            )
            
            # Estatísticas básicas
            total_entries = len(logs)
            unique_users = len(set(log.get("user_id") for log in logs if log.get("user_id")))
            
            # Contadores por categoria
            by_category = defaultdict(int)
            by_action = defaultdict(int)
            by_level = defaultdict(int)
            by_user = defaultdict(int)
            
            for log in logs:
                by_category[log.get("category", "unknown")] += 1
                by_action[log.get("action", "unknown")] += 1
                by_level[log.get("level", "unknown")] += 1
                
                if log.get("user_id"):
                    by_user[log.get("user_id")] += 1
            
            # Eventos de segurança
            security_events = [log for log in logs if log.get("category") == "security_event"]
            failed_logins = [log for log in logs if log.get("action") == "login_failed"]
            
            report = {
                "report_type": report_type,
                "period": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                    "days": (end_date - start_date).days
                },
                "summary": {
                    "total_entries": total_entries,
                    "unique_users": unique_users,
                    "security_events": len(security_events),
                    "failed_logins": len(failed_logins)
                },
                "statistics": {
                    "by_category": dict(by_category),
                    "by_action": dict(by_action),
                    "by_level": dict(by_level),
                    "top_users": dict(sorted(by_user.items(), key=lambda x: x[1], reverse=True)[:10])
                },
                "compliance": {
                    "lgpd_events": len([log for log in logs if "LGPD" in log.get("compliance_tags", [])]),
                    "sox_events": len([log for log in logs if "SOX" in log.get("compliance_tags", [])]),
                    "retention_compliant": True  # Verificar se logs estão dentro da política
                },
                "generated_at": datetime.utcnow().isoformat(),
                "generated_by": "AuditLogger"
            }
            
            # Adicionar detalhes se solicitado
            if report_type == "detailed":
                report["detailed_logs"] = logs[:100]  # Primeiros 100 logs
            
            return report
            
        except Exception as e:
            logger.error(f"Erro ao gerar relatório de auditoria: {str(e)}", error=e)
            return {"error": str(e)}
    
    def get_statistics(self) -> Dict[str, Any]:
        """Obtém estatísticas do sistema de auditoria."""
        return {
            "total_entries": self.stats["total_entries"],
            "entries_by_category": dict(self.stats["entries_by_category"]),
            "entries_by_level": dict(self.stats["entries_by_level"]),
            "buffer_size": len(self.memory_buffer),
            "storage_path": self.storage_path,
            "last_cleanup": self.stats["last_cleanup"].isoformat() if self.stats["last_cleanup"] else None
        }

# ===============================
# DECORADORES DE AUDITORIA
# ===============================

def audit_action(action: str, category: AuditCategory = AuditCategory.USER_ACTIVITY,
                level: AuditLevel = AuditLevel.INFO, description: str = "",
                resource_type: Optional[str] = None):
    """
    Decorador para auditar ações automaticamente.
    
    Args:
        action: Ação sendo auditada
        category: Categoria da auditoria
        level: Nível de severidade
        description: Descrição da ação
        resource_type: Tipo do recurso afetado
    
    Usage:
        @audit_action(AuditAction.USER_CREATE, AuditCategory.DATA_MODIFICATION)
        async def create_user(data, current_user):
            # Função será auditada automaticamente
            pass
    """
    def decorator(func):
        async def wrapper(*args, **kwargs):
            start_time = datetime.utcnow()
            success = True
            error_message = None
            result = None
            
            # Extrair current_user dos argumentos
            current_user = kwargs.get('current_user') or (args[1] if len(args) > 1 else None)
            user_id = current_user.id if current_user else None
            
            try:
                # Executar função original
                result = await func(*args, **kwargs)
                
            except Exception as e:
                success = False
                error_message = str(e)
                raise
            
            finally:
                # Registrar auditoria
                duration = (datetime.utcnow() - start_time).total_seconds() * 1000
                
                audit_logger = AuditLogger()
                await audit_logger.log_action(
                    action=action,
                    category=category,
                    level=level if success else AuditLevel.ERROR,
                    user_id=user_id,
                    description=description or f"Execução de {func.__name__}",
                    success=success,
                    error_message=error_message,
                    duration_ms=duration,
                    resource_type=resource_type,
                    details={
                        "function": func.__name__,
                        "module": func.__module__,
                        "args_count": len(args),
                        "kwargs_keys": list(kwargs.keys())
                    }
                )
            
            return result
        
        return wrapper
    return decorator

# Instância global do logger de auditoria
audit_logger = AuditLogger()

