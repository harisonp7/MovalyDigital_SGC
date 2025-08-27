# -*- coding: utf-8 -*-
"""
Sistema de Permissões Granular - Movaly
=======================================

Este módulo implementa um sistema completo de controle de acesso baseado em roles
e permissões (RBAC - Role-Based Access Control) para o sistema Movaly.

Funcionalidades:
- Controle granular por módulo e ação
- Hierarquia de roles
- Permissões customizáveis pelo síndico
- Admin master com acesso total
- Herança de permissões
- Cache de permissões para performance
- Auditoria de mudanças de permissão

Arquitetura:
- User -> Role -> Permissions -> Modules/Actions
- Síndico pode gerenciar permissões de seu condomínio
- Admin master tem controle total
- Permissões são verificadas em tempo real

Autor: Manus AI
Data: 2024-12-26
Versão: 1.0.0
"""

from typing import Dict, List, Optional, Set, Tuple, Any
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import json
import hashlib
from collections import defaultdict
import asyncio
import threading

# Imports do sistema
from . import PermissionLevel, SystemModule, SystemRole, AuditAction
from ..observability import logger

# ===============================
# MODELOS DE DADOS
# ===============================

@dataclass
class Permission:
    """
    Representa uma permissão específica no sistema.
    
    Uma permissão define o que um usuário pode fazer em um módulo específico.
    Exemplo: "condominios:write" permite criar/editar condomínios.
    """
    id: Optional[int] = None
    module: str = ""  # Módulo do sistema (ex: "condominios")
    action: str = ""  # Ação permitida (ex: "read", "write", "delete")
    level: int = PermissionLevel.NONE  # Nível de permissão
    description: str = ""  # Descrição da permissão
    is_active: bool = True  # Se a permissão está ativa
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Inicialização pós-criação."""
        if not self.created_at:
            self.created_at = datetime.utcnow()
        if not self.updated_at:
            self.updated_at = datetime.utcnow()
    
    @property
    def permission_key(self) -> str:
        """Chave única da permissão."""
        return f"{self.module}:{self.action}"
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "id": self.id,
            "module": self.module,
            "action": self.action,
            "level": self.level,
            "description": self.description,
            "is_active": self.is_active,
            "permission_key": self.permission_key,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

@dataclass
class RolePermission:
    """
    Associação entre role e permissão.
    
    Define quais permissões cada role possui, permitindo
    controle granular de acesso por função.
    """
    id: Optional[int] = None
    role: str = ""  # Role do usuário
    permission_id: int = 0  # ID da permissão
    condominio_id: Optional[int] = None  # Condomínio específico (se aplicável)
    granted_by: Optional[int] = None  # Usuário que concedeu a permissão
    granted_at: Optional[datetime] = None  # Quando foi concedida
    expires_at: Optional[datetime] = None  # Expiração (opcional)
    is_active: bool = True  # Se a associação está ativa
    
    def __post_init__(self):
        """Inicialização pós-criação."""
        if not self.granted_at:
            self.granted_at = datetime.utcnow()
    
    @property
    def is_expired(self) -> bool:
        """Verifica se a permissão expirou."""
        if not self.expires_at:
            return False
        return datetime.utcnow() > self.expires_at
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "id": self.id,
            "role": self.role,
            "permission_id": self.permission_id,
            "condominio_id": self.condominio_id,
            "granted_by": self.granted_by,
            "granted_at": self.granted_at.isoformat() if self.granted_at else None,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "is_active": self.is_active,
            "is_expired": self.is_expired
        }

@dataclass
class UserPermissionCache:
    """
    Cache de permissões do usuário para performance.
    
    Evita consultas repetidas ao banco de dados,
    melhorando significativamente a performance.
    """
    user_id: int
    permissions: Set[str] = field(default_factory=set)
    roles: Set[str] = field(default_factory=set)
    condominio_id: Optional[int] = None
    cached_at: datetime = field(default_factory=datetime.utcnow)
    expires_at: datetime = field(default_factory=lambda: datetime.utcnow() + timedelta(minutes=15))
    
    @property
    def is_expired(self) -> bool:
        """Verifica se o cache expirou."""
        return datetime.utcnow() > self.expires_at
    
    def refresh_expiry(self):
        """Renova o tempo de expiração do cache."""
        self.expires_at = datetime.utcnow() + timedelta(minutes=15)

# ===============================
# GERENCIADOR DE PERMISSÕES
# ===============================

class PermissionManager:
    """
    Gerenciador central de permissões do sistema Movaly.
    
    Responsável por:
    - Verificar permissões de usuários
    - Gerenciar roles e permissões
    - Cache de permissões para performance
    - Auditoria de mudanças
    - Controle granular por módulo
    """
    
    def __init__(self):
        """Inicializa o gerenciador de permissões."""
        self.permissions_cache: Dict[int, UserPermissionCache] = {}
        self.default_permissions: Dict[str, List[Permission]] = {}
        self.cache_lock = threading.RLock()
        
        # Inicializar permissões padrão
        self._initialize_default_permissions()
        
        logger.info("PermissionManager inicializado")
    
    def _initialize_default_permissions(self):
        """
        Inicializa as permissões padrão do sistema.
        
        Define as permissões básicas para cada role,
        que podem ser customizadas pelo síndico.
        """
        # Permissões do Admin Master (acesso total)
        admin_permissions = []
        for module in [SystemModule.CONDOMINIOS, SystemModule.MORADORES, SystemModule.ASSEMBLEIAS,
                      SystemModule.CHAMADOS, SystemModule.FINANCEIRO, SystemModule.SORTEIOS,
                      SystemModule.SEGURANCA, SystemModule.IA_ADVISOR, SystemModule.RELATORIOS,
                      SystemModule.CONFIGURACOES, SystemModule.AUDITORIA, SystemModule.USUARIOS]:
            for action in ["read", "write", "delete", "admin"]:
                admin_permissions.append(Permission(
                    module=module,
                    action=action,
                    level=PermissionLevel.ADMIN,
                    description=f"Acesso {action} ao módulo {module}"
                ))
        
        self.default_permissions[SystemRole.ADMIN_MASTER] = admin_permissions
        
        # Permissões do Síndico (acesso amplo, exceto admin)
        sindico_permissions = []
        for module in [SystemModule.CONDOMINIOS, SystemModule.MORADORES, SystemModule.ASSEMBLEIAS,
                      SystemModule.CHAMADOS, SystemModule.FINANCEIRO, SystemModule.SORTEIOS,
                      SystemModule.SEGURANCA, SystemModule.IA_ADVISOR, SystemModule.RELATORIOS]:
            for action in ["read", "write", "delete"]:
                sindico_permissions.append(Permission(
                    module=module,
                    action=action,
                    level=PermissionLevel.DELETE,
                    description=f"Acesso {action} ao módulo {module}"
                ))
        
        # Síndico pode gerenciar usuários do seu condomínio
        sindico_permissions.extend([
            Permission(module=SystemModule.USUARIOS, action="read", level=PermissionLevel.READ),
            Permission(module=SystemModule.USUARIOS, action="write", level=PermissionLevel.WRITE),
            Permission(module=SystemModule.CONFIGURACOES, action="read", level=PermissionLevel.READ),
            Permission(module=SystemModule.CONFIGURACOES, action="write", level=PermissionLevel.WRITE)
        ])
        
        self.default_permissions[SystemRole.SINDICO] = sindico_permissions
        
        # Permissões do Subsíndico (similar ao síndico, mas sem financeiro)
        subsindico_permissions = []
        for module in [SystemModule.CONDOMINIOS, SystemModule.MORADORES, SystemModule.ASSEMBLEIAS,
                      SystemModule.CHAMADOS, SystemModule.SORTEIOS, SystemModule.SEGURANCA]:
            for action in ["read", "write"]:
                subsindico_permissions.append(Permission(
                    module=module,
                    action=action,
                    level=PermissionLevel.WRITE,
                    description=f"Acesso {action} ao módulo {module}"
                ))
        
        # Subsíndico tem acesso limitado ao financeiro
        subsindico_permissions.extend([
            Permission(module=SystemModule.FINANCEIRO, action="read", level=PermissionLevel.READ),
            Permission(module=SystemModule.RELATORIOS, action="read", level=PermissionLevel.READ)
        ])
        
        self.default_permissions[SystemRole.SUBSINDICO] = subsindico_permissions
        
        # Permissões do Morador (acesso limitado)
        morador_permissions = [
            Permission(module=SystemModule.ASSEMBLEIAS, action="read", level=PermissionLevel.READ),
            Permission(module=SystemModule.ASSEMBLEIAS, action="vote", level=PermissionLevel.WRITE),
            Permission(module=SystemModule.CHAMADOS, action="read", level=PermissionLevel.READ),
            Permission(module=SystemModule.CHAMADOS, action="create", level=PermissionLevel.WRITE),
            Permission(module=SystemModule.SORTEIOS, action="read", level=PermissionLevel.READ),
            Permission(module=SystemModule.SORTEIOS, action="participate", level=PermissionLevel.WRITE),
            Permission(module=SystemModule.FINANCEIRO, action="read_own", level=PermissionLevel.READ),
            Permission(module=SystemModule.IA_ADVISOR, action="chat", level=PermissionLevel.WRITE)
        ]
        
        self.default_permissions[SystemRole.MORADOR] = morador_permissions
        
        # Permissões do Técnico (foco em chamados e manutenção)
        tecnico_permissions = [
            Permission(module=SystemModule.CHAMADOS, action="read", level=PermissionLevel.READ),
            Permission(module=SystemModule.CHAMADOS, action="write", level=PermissionLevel.WRITE),
            Permission(module=SystemModule.CHAMADOS, action="resolve", level=PermissionLevel.WRITE),
            Permission(module=SystemModule.SEGURANCA, action="read", level=PermissionLevel.READ),
            Permission(module=SystemModule.SEGURANCA, action="incident_report", level=PermissionLevel.WRITE),
            Permission(module=SystemModule.IA_ADVISOR, action="technical_chat", level=PermissionLevel.WRITE)
        ]
        
        self.default_permissions[SystemRole.TECNICO] = tecnico_permissions
        
        # Permissões do Contador (foco em financeiro)
        contador_permissions = [
            Permission(module=SystemModule.FINANCEIRO, action="read", level=PermissionLevel.READ),
            Permission(module=SystemModule.FINANCEIRO, action="write", level=PermissionLevel.WRITE),
            Permission(module=SystemModule.RELATORIOS, action="read", level=PermissionLevel.READ),
            Permission(module=SystemModule.RELATORIOS, action="generate", level=PermissionLevel.WRITE),
            Permission(module=SystemModule.MORADORES, action="read", level=PermissionLevel.READ)
        ]
        
        self.default_permissions[SystemRole.CONTADOR] = contador_permissions
        
        logger.info("Permissões padrão inicializadas para todos os roles")
    
    async def check_permission(self, user_id: int, module: str, action: str, 
                             condominio_id: Optional[int] = None) -> bool:
        """
        Verifica se um usuário tem permissão para uma ação específica.
        
        Args:
            user_id: ID do usuário
            module: Módulo do sistema
            action: Ação a ser verificada
            condominio_id: ID do condomínio (opcional)
            
        Returns:
            bool: True se tem permissão, False caso contrário
        """
        try:
            # Verificar cache primeiro
            cache = await self._get_user_cache(user_id)
            
            if cache and not cache.is_expired:
                permission_key = f"{module}:{action}"
                has_permission = permission_key in cache.permissions
                
                logger.debug(
                    f"Verificação de permissão (cache): user_id={user_id}, "
                    f"permission={permission_key}, result={has_permission}"
                )
                
                return has_permission
            
            # Cache expirado ou não existe, buscar do banco
            permissions = await self._load_user_permissions(user_id, condominio_id)
            
            # Atualizar cache
            await self._update_user_cache(user_id, permissions, condominio_id)
            
            # Verificar permissão
            permission_key = f"{module}:{action}"
            has_permission = permission_key in permissions
            
            logger.info(
                f"Verificação de permissão: user_id={user_id}, "
                f"permission={permission_key}, result={has_permission}",
                context={
                    "user_id": user_id,
                    "module": module,
                    "action": action,
                    "condominio_id": condominio_id,
                    "has_permission": has_permission
                }
            )
            
            return has_permission
            
        except Exception as e:
            logger.error(
                f"Erro ao verificar permissão: {str(e)}",
                error=e,
                context={
                    "user_id": user_id,
                    "module": module,
                    "action": action
                }
            )
            return False
    
    async def _get_user_cache(self, user_id: int) -> Optional[UserPermissionCache]:
        """Obtém cache de permissões do usuário."""
        with self.cache_lock:
            return self.permissions_cache.get(user_id)
    
    async def _load_user_permissions(self, user_id: int, 
                                   condominio_id: Optional[int] = None) -> Set[str]:
        """
        Carrega permissões do usuário do banco de dados.
        
        Args:
            user_id: ID do usuário
            condominio_id: ID do condomínio
            
        Returns:
            Set[str]: Conjunto de permissões do usuário
        """
        permissions = set()
        
        try:
            # Simular busca no banco de dados
            # Em implementação real, fazer query no banco
            
            # Buscar roles do usuário
            user_roles = await self._get_user_roles(user_id, condominio_id)
            
            # Para cada role, buscar permissões
            for role in user_roles:
                role_permissions = await self._get_role_permissions(role, condominio_id)
                permissions.update(role_permissions)
            
            # Admin master tem todas as permissões
            if SystemRole.ADMIN_MASTER in user_roles:
                permissions.update(self._get_all_system_permissions())
            
            logger.debug(
                f"Permissões carregadas para usuário {user_id}: {len(permissions)} permissões"
            )
            
            return permissions
            
        except Exception as e:
            logger.error(
                f"Erro ao carregar permissões do usuário {user_id}: {str(e)}",
                error=e
            )
            return set()
    
    async def _get_user_roles(self, user_id: int, 
                            condominio_id: Optional[int] = None) -> Set[str]:
        """
        Obtém roles do usuário.
        
        Args:
            user_id: ID do usuário
            condominio_id: ID do condomínio
            
        Returns:
            Set[str]: Conjunto de roles do usuário
        """
        # Simular busca no banco de dados
        # Em implementação real, fazer query:
        # SELECT role FROM user_roles WHERE user_id = ? AND (condominio_id = ? OR condominio_id IS NULL)
        
        # Para demonstração, retornar roles baseado no user_id
        if user_id == 1:  # Admin master
            return {SystemRole.ADMIN_MASTER}
        elif user_id == 2:  # Síndico
            return {SystemRole.SINDICO}
        elif user_id <= 10:  # Moradores
            return {SystemRole.MORADOR}
        else:
            return {SystemRole.MORADOR}
    
    async def _get_role_permissions(self, role: str, 
                                  condominio_id: Optional[int] = None) -> Set[str]:
        """
        Obtém permissões de um role específico.
        
        Args:
            role: Nome do role
            condominio_id: ID do condomínio
            
        Returns:
            Set[str]: Conjunto de permissões do role
        """
        permissions = set()
        
        # Buscar permissões padrão do role
        default_perms = self.default_permissions.get(role, [])
        
        for perm in default_perms:
            permissions.add(perm.permission_key)
        
        # Buscar permissões customizadas do banco
        # Em implementação real, fazer query:
        # SELECT p.module, p.action FROM permissions p
        # JOIN role_permissions rp ON p.id = rp.permission_id
        # WHERE rp.role = ? AND (rp.condominio_id = ? OR rp.condominio_id IS NULL)
        
        return permissions
    
    def _get_all_system_permissions(self) -> Set[str]:
        """Obtém todas as permissões do sistema (para admin master)."""
        all_permissions = set()
        
        for module in [SystemModule.CONDOMINIOS, SystemModule.MORADORES, SystemModule.ASSEMBLEIAS,
                      SystemModule.CHAMADOS, SystemModule.FINANCEIRO, SystemModule.SORTEIOS,
                      SystemModule.SEGURANCA, SystemModule.IA_ADVISOR, SystemModule.RELATORIOS,
                      SystemModule.CONFIGURACOES, SystemModule.AUDITORIA, SystemModule.USUARIOS]:
            for action in ["read", "write", "delete", "admin", "create", "update", "export", "import"]:
                all_permissions.add(f"{module}:{action}")
        
        return all_permissions
    
    async def _update_user_cache(self, user_id: int, permissions: Set[str], 
                               condominio_id: Optional[int] = None):
        """
        Atualiza cache de permissões do usuário.
        
        Args:
            user_id: ID do usuário
            permissions: Conjunto de permissões
            condominio_id: ID do condomínio
        """
        with self.cache_lock:
            # Buscar roles do usuário
            user_roles = await self._get_user_roles(user_id, condominio_id)
            
            # Criar/atualizar cache
            cache = UserPermissionCache(
                user_id=user_id,
                permissions=permissions,
                roles=user_roles,
                condominio_id=condominio_id
            )
            
            self.permissions_cache[user_id] = cache
            
            logger.debug(f"Cache de permissões atualizado para usuário {user_id}")
    
    async def invalidate_user_cache(self, user_id: int):
        """
        Invalida cache de permissões do usuário.
        
        Args:
            user_id: ID do usuário
        """
        with self.cache_lock:
            if user_id in self.permissions_cache:
                del self.permissions_cache[user_id]
                logger.info(f"Cache de permissões invalidado para usuário {user_id}")
    
    async def grant_permission(self, user_id: int, role: str, permission_id: int,
                             condominio_id: Optional[int] = None, 
                             granted_by: int = None,
                             expires_at: Optional[datetime] = None) -> bool:
        """
        Concede uma permissão a um usuário.
        
        Args:
            user_id: ID do usuário
            role: Role do usuário
            permission_id: ID da permissão
            condominio_id: ID do condomínio
            granted_by: ID do usuário que concedeu
            expires_at: Data de expiração
            
        Returns:
            bool: True se concedida com sucesso
        """
        try:
            # Criar associação role-permissão
            role_permission = RolePermission(
                role=role,
                permission_id=permission_id,
                condominio_id=condominio_id,
                granted_by=granted_by,
                expires_at=expires_at
            )
            
            # Salvar no banco de dados
            # Em implementação real, fazer INSERT na tabela role_permissions
            
            # Invalidar cache do usuário
            await self.invalidate_user_cache(user_id)
            
            logger.info(
                f"Permissão concedida: user_id={user_id}, role={role}, "
                f"permission_id={permission_id}, granted_by={granted_by}",
                context={
                    "action": AuditAction.PERMISSION_GRANT,
                    "user_id": user_id,
                    "role": role,
                    "permission_id": permission_id,
                    "granted_by": granted_by
                }
            )
            
            return True
            
        except Exception as e:
            logger.error(
                f"Erro ao conceder permissão: {str(e)}",
                error=e,
                context={
                    "user_id": user_id,
                    "role": role,
                    "permission_id": permission_id
                }
            )
            return False
    
    async def revoke_permission(self, user_id: int, role: str, permission_id: int,
                              condominio_id: Optional[int] = None,
                              revoked_by: int = None) -> bool:
        """
        Revoga uma permissão de um usuário.
        
        Args:
            user_id: ID do usuário
            role: Role do usuário
            permission_id: ID da permissão
            condominio_id: ID do condomínio
            revoked_by: ID do usuário que revogou
            
        Returns:
            bool: True se revogada com sucesso
        """
        try:
            # Desativar associação role-permissão no banco
            # Em implementação real, fazer UPDATE na tabela role_permissions
            # SET is_active = FALSE WHERE role = ? AND permission_id = ?
            
            # Invalidar cache do usuário
            await self.invalidate_user_cache(user_id)
            
            logger.info(
                f"Permissão revogada: user_id={user_id}, role={role}, "
                f"permission_id={permission_id}, revoked_by={revoked_by}",
                context={
                    "action": AuditAction.PERMISSION_REVOKE,
                    "user_id": user_id,
                    "role": role,
                    "permission_id": permission_id,
                    "revoked_by": revoked_by
                }
            )
            
            return True
            
        except Exception as e:
            logger.error(
                f"Erro ao revogar permissão: {str(e)}",
                error=e,
                context={
                    "user_id": user_id,
                    "role": role,
                    "permission_id": permission_id
                }
            )
            return False
    
    async def get_user_permissions(self, user_id: int, 
                                 condominio_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Obtém todas as permissões de um usuário.
        
        Args:
            user_id: ID do usuário
            condominio_id: ID do condomínio
            
        Returns:
            Dict com permissões e roles do usuário
        """
        try:
            # Carregar permissões
            permissions = await self._load_user_permissions(user_id, condominio_id)
            roles = await self._get_user_roles(user_id, condominio_id)
            
            # Organizar permissões por módulo
            permissions_by_module = defaultdict(list)
            
            for perm_key in permissions:
                if ":" in perm_key:
                    module, action = perm_key.split(":", 1)
                    permissions_by_module[module].append(action)
            
            return {
                "user_id": user_id,
                "condominio_id": condominio_id,
                "roles": list(roles),
                "permissions": dict(permissions_by_module),
                "total_permissions": len(permissions),
                "cached_at": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(
                f"Erro ao obter permissões do usuário {user_id}: {str(e)}",
                error=e
            )
            return {
                "user_id": user_id,
                "error": str(e),
                "permissions": {},
                "roles": []
            }
    
    async def cleanup_expired_permissions(self):
        """
        Remove permissões expiradas do sistema.
        
        Deve ser executado periodicamente para manter
        a base de dados limpa.
        """
        try:
            # Em implementação real, fazer:
            # UPDATE role_permissions SET is_active = FALSE 
            # WHERE expires_at < NOW() AND is_active = TRUE
            
            # Limpar cache de usuários afetados
            with self.cache_lock:
                self.permissions_cache.clear()
            
            logger.info("Limpeza de permissões expiradas executada")
            
        except Exception as e:
            logger.error(f"Erro na limpeza de permissões expiradas: {str(e)}", error=e)
    
    def get_cache_statistics(self) -> Dict[str, Any]:
        """Obtém estatísticas do cache de permissões."""
        with self.cache_lock:
            total_cached = len(self.permissions_cache)
            expired_count = sum(1 for cache in self.permissions_cache.values() if cache.is_expired)
            
            return {
                "total_cached_users": total_cached,
                "expired_caches": expired_count,
                "active_caches": total_cached - expired_count,
                "cache_hit_ratio": "N/A",  # Implementar contador de hits/misses
                "memory_usage": "N/A"  # Implementar cálculo de uso de memória
            }

# ===============================
# DECORADOR DE PERMISSÃO
# ===============================

def require_permission(module: str, action: str, condominio_field: str = None):
    """
    Decorador para verificar permissões em endpoints.
    
    Args:
        module: Módulo requerido
        action: Ação requerida
        condominio_field: Campo que contém o ID do condomínio (opcional)
    
    Usage:
        @require_permission(SystemModule.CONDOMINIOS, "write")
        async def create_condominio(data, current_user):
            # Função só executa se usuário tiver permissão
            pass
    """
    def decorator(func):
        async def wrapper(*args, **kwargs):
            # Extrair current_user dos argumentos
            current_user = kwargs.get('current_user') or (args[1] if len(args) > 1 else None)
            
            if not current_user:
                raise PermissionError("Usuário não autenticado")
            
            # Extrair condominio_id se especificado
            condominio_id = None
            if condominio_field:
                data = kwargs.get('data') or (args[0] if args else None)
                if data and hasattr(data, condominio_field):
                    condominio_id = getattr(data, condominio_field)
            
            # Verificar permissão
            permission_manager = PermissionManager()
            has_permission = await permission_manager.check_permission(
                user_id=current_user.id,
                module=module,
                action=action,
                condominio_id=condominio_id
            )
            
            if not has_permission:
                raise PermissionError(
                    f"Usuário não tem permissão para {action} em {module}"
                )
            
            # Executar função original
            return await func(*args, **kwargs)
        
        return wrapper
    return decorator

# Instância global do gerenciador de permissões
permission_manager = PermissionManager()

