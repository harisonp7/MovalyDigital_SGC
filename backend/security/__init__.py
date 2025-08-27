# -*- coding: utf-8 -*-
"""
Módulo de Segurança Avançada - Sistema Movaly
=============================================

Este módulo implementa funcionalidades avançadas de segurança para o sistema Movaly,
incluindo controle de acesso granular, auditoria completa, criptografia de dados,
detecção de atividades suspeitas e integração com provedores SSO.

Funcionalidades Principais:
- Controle de acesso baseado em roles e permissões (RBAC)
- Sistema de auditoria completa de ações
- Criptografia de dados sensíveis
- Detecção de tentativas de login suspeitas
- Integração SSO (Google, Microsoft)
- Mascaramento de dados em logs
- Política de retenção de dados (LGPD)
- Rate limiting avançado
- Monitoramento de segurança

Padrões de Segurança:
- OWASP Security Guidelines
- LGPD Compliance
- ISO 27001 Standards
- NIST Cybersecurity Framework
- Zero Trust Architecture

Autor: Manus AI
Data: 2024-12-26
Versão: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "Manus AI"
__email__ = "security@movaly.com"

# Configurações de segurança
SECURITY_CONFIG = {
    # Configurações de autenticação
    "AUTH": {
        "JWT_ALGORITHM": "HS256",
        "ACCESS_TOKEN_EXPIRE_MINUTES": 30,
        "REFRESH_TOKEN_EXPIRE_DAYS": 7,
        "MAX_LOGIN_ATTEMPTS": 5,
        "LOCKOUT_DURATION_MINUTES": 15,
        "PASSWORD_MIN_LENGTH": 8,
        "PASSWORD_REQUIRE_SPECIAL": True,
        "PASSWORD_REQUIRE_NUMBERS": True,
        "PASSWORD_REQUIRE_UPPERCASE": True
    },
    
    # Configurações de criptografia
    "ENCRYPTION": {
        "ALGORITHM": "AES-256-GCM",
        "KEY_ROTATION_DAYS": 90,
        "SENSITIVE_FIELDS": [
            "cpf", "cnpj", "rg", "password", "hashed_password",
            "bank_account", "credit_card", "phone", "email"
        ]
    },
    
    # Configurações de auditoria
    "AUDIT": {
        "LOG_ALL_ACTIONS": True,
        "RETENTION_DAYS": 2555,  # 7 anos para compliance
        "SENSITIVE_ACTIONS": [
            "login", "logout", "password_change", "user_create",
            "user_delete", "permission_change", "financial_transaction",
            "data_export", "backup_restore"
        ]
    },
    
    # Configurações de detecção de anomalias
    "ANOMALY_DETECTION": {
        "ENABLE_GEO_BLOCKING": True,
        "ENABLE_DEVICE_FINGERPRINTING": True,
        "ENABLE_BEHAVIORAL_ANALYSIS": True,
        "SUSPICIOUS_LOGIN_THRESHOLD": 3,
        "UNUSUAL_ACTIVITY_THRESHOLD": 5
    },
    
    # Configurações LGPD
    "LGPD": {
        "DATA_RETENTION_DAYS": 2555,  # 7 anos
        "ANONYMIZATION_AFTER_DAYS": 2920,  # 8 anos
        "CONSENT_REQUIRED": True,
        "RIGHT_TO_FORGET": True,
        "DATA_PORTABILITY": True
    }
}

# Níveis de permissão
class PermissionLevel:
    """Níveis de permissão do sistema."""
    NONE = 0
    READ = 1
    WRITE = 2
    DELETE = 3
    ADMIN = 4

# Módulos do sistema
class SystemModule:
    """Módulos do sistema para controle de acesso."""
    CONDOMINIOS = "condominios"
    MORADORES = "moradores"
    ASSEMBLEIAS = "assembleias"
    CHAMADOS = "chamados"
    FINANCEIRO = "financeiro"
    SORTEIOS = "sorteios"
    SEGURANCA = "seguranca"
    IA_ADVISOR = "ia_advisor"
    RELATORIOS = "relatorios"
    CONFIGURACOES = "configuracoes"
    AUDITORIA = "auditoria"
    USUARIOS = "usuarios"

# Roles padrão do sistema
class SystemRole:
    """Roles padrão do sistema."""
    ADMIN_MASTER = "admin_master"
    SINDICO = "sindico"
    SUBSINDICO = "subsindico"
    CONSELHEIRO = "conselheiro"
    MORADOR = "morador"
    PORTEIRO = "porteiro"
    TECNICO = "tecnico"
    CONTADOR = "contador"
    ZELADOR = "zelador"
    VISITANTE = "visitante"

# Ações auditáveis
class AuditAction:
    """Ações que devem ser auditadas."""
    # Autenticação
    LOGIN_SUCCESS = "login_success"
    LOGIN_FAILED = "login_failed"
    LOGOUT = "logout"
    PASSWORD_CHANGE = "password_change"
    PASSWORD_RESET = "password_reset"
    
    # Usuários
    USER_CREATE = "user_create"
    USER_UPDATE = "user_update"
    USER_DELETE = "user_delete"
    USER_ACTIVATE = "user_activate"
    USER_DEACTIVATE = "user_deactivate"
    
    # Permissões
    PERMISSION_GRANT = "permission_grant"
    PERMISSION_REVOKE = "permission_revoke"
    ROLE_ASSIGN = "role_assign"
    ROLE_REMOVE = "role_remove"
    
    # Dados
    DATA_CREATE = "data_create"
    DATA_READ = "data_read"
    DATA_UPDATE = "data_update"
    DATA_DELETE = "data_delete"
    DATA_EXPORT = "data_export"
    DATA_IMPORT = "data_import"
    
    # Financeiro
    FINANCIAL_TRANSACTION = "financial_transaction"
    PAYMENT_PROCESS = "payment_process"
    INVOICE_GENERATE = "invoice_generate"
    REPORT_GENERATE = "report_generate"
    
    # Sistema
    BACKUP_CREATE = "backup_create"
    BACKUP_RESTORE = "backup_restore"
    CONFIG_CHANGE = "config_change"
    SYSTEM_MAINTENANCE = "system_maintenance"

# Tipos de dados sensíveis
class SensitiveDataType:
    """Tipos de dados sensíveis para mascaramento."""
    CPF = "cpf"
    CNPJ = "cnpj"
    RG = "rg"
    EMAIL = "email"
    PHONE = "phone"
    BANK_ACCOUNT = "bank_account"
    CREDIT_CARD = "credit_card"
    PASSWORD = "password"
    ADDRESS = "address"

# Configurações de mascaramento
MASKING_PATTERNS = {
    SensitiveDataType.CPF: lambda x: f"{x[:3]}.***.**{x[-2:]}" if len(x) >= 11 else "***",
    SensitiveDataType.CNPJ: lambda x: f"{x[:2]}.***.***/****-{x[-2:]}" if len(x) >= 14 else "***",
    SensitiveDataType.EMAIL: lambda x: f"{x[:2]}***@{x.split('@')[1]}" if "@" in x else "***",
    SensitiveDataType.PHONE: lambda x: f"({x[:2]}) ****-{x[-4:]}" if len(x) >= 10 else "***",
    SensitiveDataType.BANK_ACCOUNT: lambda x: f"****-{x[-4:]}" if len(x) >= 4 else "***",
    SensitiveDataType.CREDIT_CARD: lambda x: f"****-****-****-{x[-4:]}" if len(x) >= 16 else "***"
}

# Imports dos submódulos
from .permissions import PermissionManager, Permission, RolePermission
from .audit import AuditLogger, AuditEntry
from .encryption import DataEncryption, FieldEncryption
from .anomaly_detection import AnomalyDetector, LoginAttempt
from .sso import SSOProvider, GoogleSSO, MicrosoftSSO
from .data_masking import DataMasker
from .lgpd_compliance import LGPDManager
from .rate_limiting import RateLimiter

__all__ = [
    # Classes principais
    "PermissionManager", "Permission", "RolePermission",
    "AuditLogger", "AuditEntry",
    "DataEncryption", "FieldEncryption",
    "AnomalyDetector", "LoginAttempt",
    "SSOProvider", "GoogleSSO", "MicrosoftSSO",
    "DataMasker",
    "LGPDManager",
    "RateLimiter",
    
    # Enums e constantes
    "PermissionLevel", "SystemModule", "SystemRole",
    "AuditAction", "SensitiveDataType",
    
    # Configurações
    "SECURITY_CONFIG", "MASKING_PATTERNS"
]

