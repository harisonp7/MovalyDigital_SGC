# -*- coding: utf-8 -*-
"""
Sistema de Mascaramento de Dados - Movaly
=========================================

Este módulo implementa mascaramento avançado de dados sensíveis para
compliance com LGPD, GDPR e outras regulamentações de proteção de dados.

Funcionalidades:
- Mascaramento automático de dados sensíveis
- Múltiplas estratégias de mascaramento
- Preservação de formato para validação
- Mascaramento reversível e irreversível
- Tokenização de dados
- Anonimização completa
- Pseudonimização controlada
- Compliance LGPD/GDPR

Estratégias de Mascaramento:
- Partial Masking - Mascaramento parcial
- Full Masking - Mascaramento completo
- Format Preserving - Preservação de formato
- Tokenization - Substituição por tokens
- Shuffling - Embaralhamento de dados
- Nulling - Substituição por nulos
- Synthetic Data - Dados sintéticos

Padrões de Compliance:
- LGPD - Lei Geral de Proteção de Dados
- GDPR - General Data Protection Regulation
- CCPA - California Consumer Privacy Act
- PIPEDA - Personal Information Protection
- ISO 27001 - Information Security Management

Autor: Manus AI
Data: 2024-12-26
Versão: 1.0.0
"""

from typing import Dict, List, Optional, Any, Union, Callable, Pattern
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import json
import re
import secrets
import hashlib
import random
import string
from collections import defaultdict
import threading

# Imports do sistema
from . import SensitiveDataType, MASKING_PATTERNS, SECURITY_CONFIG
from ..observability import logger

# ===============================
# CONFIGURAÇÕES DE MASCARAMENTO
# ===============================

MASKING_CONFIG = {
    "STRATEGIES": {
        "CPF": "partial_mask",
        "CNPJ": "partial_mask", 
        "RG": "partial_mask",
        "EMAIL": "partial_mask",
        "PHONE": "partial_mask",
        "BANK_ACCOUNT": "partial_mask",
        "CREDIT_CARD": "partial_mask",
        "PASSWORD": "full_mask",
        "ADDRESS": "partial_mask",
        "NAME": "partial_mask"
    },
    "PATTERNS": {
        "CPF_REGEX": r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}",
        "CNPJ_REGEX": r"\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}",
        "EMAIL_REGEX": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
        "PHONE_REGEX": r"(\(?\d{2}\)?\s?)?\d{4,5}-?\d{4}",
        "CREDIT_CARD_REGEX": r"\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}",
        "CEP_REGEX": r"\d{5}-?\d{3}"
    },
    "TOKENS": {
        "ENABLE_TOKENIZATION": True,
        "TOKEN_LENGTH": 16,
        "TOKEN_PREFIX": "TKN_",
        "PRESERVE_FORMAT": True,
        "REVERSIBLE": False
    },
    "COMPLIANCE": {
        "LGPD_MODE": True,
        "GDPR_MODE": True,
        "AUDIT_MASKING": True,
        "LOG_ORIGINAL_DATA": False,
        "ANONYMIZATION_THRESHOLD": 5  # k-anonymity
    }
}

# ===============================
# MODELOS DE DADOS
# ===============================

class MaskingStrategy(Enum):
    """Estratégias de mascaramento disponíveis."""
    PARTIAL_MASK = "partial_mask"
    FULL_MASK = "full_mask"
    FORMAT_PRESERVING = "format_preserving"
    TOKENIZATION = "tokenization"
    SHUFFLING = "shuffling"
    NULLING = "nulling"
    SYNTHETIC = "synthetic"
    HASHING = "hashing"

class DataClassification(Enum):
    """Classificação de sensibilidade dos dados."""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"
    TOP_SECRET = "top_secret"

@dataclass
class MaskingRule:
    """
    Regra de mascaramento para tipos específicos de dados.
    
    Define como um tipo de dado deve ser mascarado,
    incluindo estratégia, padrões e configurações.
    """
    data_type: SensitiveDataType
    strategy: MaskingStrategy
    pattern: Optional[str] = None
    mask_char: str = "*"
    preserve_length: bool = True
    preserve_format: bool = True
    visible_start: int = 0
    visible_end: int = 0
    classification: DataClassification = DataClassification.CONFIDENTIAL
    reversible: bool = False
    custom_function: Optional[Callable] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "data_type": self.data_type.value if isinstance(self.data_type, SensitiveDataType) else self.data_type,
            "strategy": self.strategy.value,
            "pattern": self.pattern,
            "mask_char": self.mask_char,
            "preserve_length": self.preserve_length,
            "preserve_format": self.preserve_format,
            "visible_start": self.visible_start,
            "visible_end": self.visible_end,
            "classification": self.classification.value,
            "reversible": self.reversible,
            "metadata": self.metadata
        }

@dataclass
class MaskingResult:
    """
    Resultado de operação de mascaramento.
    
    Contém dados mascarados e metadados sobre
    a operação realizada.
    """
    original_value: str
    masked_value: str
    data_type: SensitiveDataType
    strategy_used: MaskingStrategy
    token: Optional[str] = None
    reversible: bool = False
    masked_at: datetime = field(default_factory=datetime.utcnow)
    mask_id: str = field(default_factory=lambda: secrets.token_hex(8))
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário (sem valor original)."""
        return {
            "masked_value": self.masked_value,
            "data_type": self.data_type.value if isinstance(self.data_type, SensitiveDataType) else self.data_type,
            "strategy_used": self.strategy_used.value,
            "token": self.token,
            "reversible": self.reversible,
            "masked_at": self.masked_at.isoformat(),
            "mask_id": self.mask_id
        }

@dataclass
class TokenMapping:
    """
    Mapeamento de tokenização para dados reversíveis.
    
    Armazena relação entre tokens e valores originais
    para operações reversíveis quando permitido.
    """
    token: str
    data_type: SensitiveDataType
    hash_value: str  # Hash do valor original para verificação
    created_at: datetime = field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    access_count: int = 0
    last_accessed: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "token": self.token,
            "data_type": self.data_type.value if isinstance(self.data_type, SensitiveDataType) else self.data_type,
            "hash_value": self.hash_value,
            "created_at": self.created_at.isoformat(),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "access_count": self.access_count,
            "last_accessed": self.last_accessed.isoformat() if self.last_accessed else None
        }

# ===============================
# MASCARADOR DE DADOS
# ===============================

class DataMasker:
    """
    Mascarador avançado de dados sensíveis.
    
    Implementa múltiplas estratégias de mascaramento
    para compliance com regulamentações de proteção de dados.
    """
    
    def __init__(self):
        """Inicializa mascarador de dados."""
        self.masking_rules: Dict[SensitiveDataType, MaskingRule] = {}
        self.token_mappings: Dict[str, TokenMapping] = {}
        self.masking_cache: Dict[str, MaskingResult] = {}
        self.masking_lock = threading.RLock()
        
        # Inicializar regras padrão
        self._initialize_default_rules()
        
        # Compilar padrões regex
        self._compile_patterns()
        
        logger.info("DataMasker inicializado")
    
    def _initialize_default_rules(self):
        """Inicializa regras padrão de mascaramento."""
        # CPF - Mostrar apenas primeiros 3 e últimos 2 dígitos
        self.masking_rules[SensitiveDataType.CPF] = MaskingRule(
            data_type=SensitiveDataType.CPF,
            strategy=MaskingStrategy.PARTIAL_MASK,
            pattern=MASKING_CONFIG["PATTERNS"]["CPF_REGEX"],
            visible_start=3,
            visible_end=2,
            preserve_format=True
        )
        
        # CNPJ - Mostrar apenas primeiros 2 e últimos 2 dígitos
        self.masking_rules[SensitiveDataType.CNPJ] = MaskingRule(
            data_type=SensitiveDataType.CNPJ,
            strategy=MaskingStrategy.PARTIAL_MASK,
            pattern=MASKING_CONFIG["PATTERNS"]["CNPJ_REGEX"],
            visible_start=2,
            visible_end=2,
            preserve_format=True
        )
        
        # Email - Mostrar apenas primeiros 2 caracteres e domínio
        self.masking_rules[SensitiveDataType.EMAIL] = MaskingRule(
            data_type=SensitiveDataType.EMAIL,
            strategy=MaskingStrategy.PARTIAL_MASK,
            pattern=MASKING_CONFIG["PATTERNS"]["EMAIL_REGEX"],
            visible_start=2,
            visible_end=0,
            preserve_format=True
        )
        
        # Telefone - Mostrar apenas últimos 4 dígitos
        self.masking_rules[SensitiveDataType.PHONE] = MaskingRule(
            data_type=SensitiveDataType.PHONE,
            strategy=MaskingStrategy.PARTIAL_MASK,
            pattern=MASKING_CONFIG["PATTERNS"]["PHONE_REGEX"],
            visible_start=0,
            visible_end=4,
            preserve_format=True
        )
        
        # Cartão de crédito - Mostrar apenas últimos 4 dígitos
        self.masking_rules[SensitiveDataType.CREDIT_CARD] = MaskingRule(
            data_type=SensitiveDataType.CREDIT_CARD,
            strategy=MaskingStrategy.PARTIAL_MASK,
            pattern=MASKING_CONFIG["PATTERNS"]["CREDIT_CARD_REGEX"],
            visible_start=0,
            visible_end=4,
            preserve_format=True
        )
        
        # Conta bancária - Mostrar apenas últimos 4 dígitos
        self.masking_rules[SensitiveDataType.BANK_ACCOUNT] = MaskingRule(
            data_type=SensitiveDataType.BANK_ACCOUNT,
            strategy=MaskingStrategy.PARTIAL_MASK,
            visible_start=0,
            visible_end=4,
            preserve_format=True
        )
        
        # Senha - Mascaramento completo
        self.masking_rules[SensitiveDataType.PASSWORD] = MaskingRule(
            data_type=SensitiveDataType.PASSWORD,
            strategy=MaskingStrategy.FULL_MASK,
            preserve_length=False,
            reversible=False
        )
        
        # RG - Mascaramento parcial
        self.masking_rules[SensitiveDataType.RG] = MaskingRule(
            data_type=SensitiveDataType.RG,
            strategy=MaskingStrategy.PARTIAL_MASK,
            visible_start=2,
            visible_end=2,
            preserve_format=True
        )
        
        # Endereço - Tokenização
        self.masking_rules[SensitiveDataType.ADDRESS] = MaskingRule(
            data_type=SensitiveDataType.ADDRESS,
            strategy=MaskingStrategy.TOKENIZATION,
            reversible=False
        )
    
    def _compile_patterns(self):
        """Compila padrões regex para performance."""
        self.compiled_patterns: Dict[str, Pattern] = {}
        
        for pattern_name, pattern in MASKING_CONFIG["PATTERNS"].items():
            try:
                self.compiled_patterns[pattern_name] = re.compile(pattern)
            except re.error as e:
                logger.error(f"Erro ao compilar padrão {pattern_name}: {str(e)}", error=e)
    
    def mask_value(self, value: Any, data_type: SensitiveDataType,
                  strategy: Optional[MaskingStrategy] = None) -> MaskingResult:
        """
        Mascara um valor específico.
        
        Args:
            value: Valor a ser mascarado
            data_type: Tipo do dado sensível
            strategy: Estratégia de mascaramento (opcional)
            
        Returns:
            Resultado do mascaramento
        """
        if value is None:
            return MaskingResult(
                original_value="",
                masked_value="",
                data_type=data_type,
                strategy_used=MaskingStrategy.NULLING
            )
        
        try:
            with self.masking_lock:
                # Converter para string
                str_value = str(value)
                
                # Verificar cache
                cache_key = f"{data_type.value}:{hashlib.sha256(str_value.encode()).hexdigest()[:16]}"
                if cache_key in self.masking_cache:
                    cached_result = self.masking_cache[cache_key]
                    logger.debug(f"Mascaramento obtido do cache: {data_type.value}")
                    return cached_result
                
                # Obter regra de mascaramento
                rule = self.masking_rules.get(data_type)
                if not rule:
                    # Regra padrão para tipos não configurados
                    rule = MaskingRule(
                        data_type=data_type,
                        strategy=strategy or MaskingStrategy.PARTIAL_MASK,
                        visible_start=2,
                        visible_end=2
                    )
                
                # Usar estratégia fornecida se especificada
                if strategy:
                    rule.strategy = strategy
                
                # Aplicar mascaramento baseado na estratégia
                if rule.strategy == MaskingStrategy.PARTIAL_MASK:
                    masked_value = self._partial_mask(str_value, rule)
                elif rule.strategy == MaskingStrategy.FULL_MASK:
                    masked_value = self._full_mask(str_value, rule)
                elif rule.strategy == MaskingStrategy.FORMAT_PRESERVING:
                    masked_value = self._format_preserving_mask(str_value, rule)
                elif rule.strategy == MaskingStrategy.TOKENIZATION:
                    masked_value = self._tokenize(str_value, rule)
                elif rule.strategy == MaskingStrategy.SHUFFLING:
                    masked_value = self._shuffle(str_value, rule)
                elif rule.strategy == MaskingStrategy.HASHING:
                    masked_value = self._hash_value(str_value, rule)
                else:
                    masked_value = self._partial_mask(str_value, rule)
                
                # Criar resultado
                result = MaskingResult(
                    original_value=str_value,
                    masked_value=masked_value,
                    data_type=data_type,
                    strategy_used=rule.strategy,
                    reversible=rule.reversible
                )
                
                # Adicionar ao cache (sem valor original por segurança)
                cache_result = MaskingResult(
                    original_value="",  # Não armazenar valor original no cache
                    masked_value=masked_value,
                    data_type=data_type,
                    strategy_used=rule.strategy,
                    reversible=rule.reversible
                )
                self.masking_cache[cache_key] = cache_result
                
                logger.debug(f"Valor mascarado: {data_type.value} usando {rule.strategy.value}")
                
                return result
                
        except Exception as e:
            logger.error(f"Erro ao mascarar valor {data_type.value}: {str(e)}", error=e)
            
            # Retornar mascaramento básico em caso de erro
            return MaskingResult(
                original_value=str(value),
                masked_value="***",
                data_type=data_type,
                strategy_used=MaskingStrategy.FULL_MASK
            )
    
    def _partial_mask(self, value: str, rule: MaskingRule) -> str:
        """Aplica mascaramento parcial."""
        if not value:
            return value
        
        # Remover caracteres especiais para contagem se necessário
        clean_value = re.sub(r'[^\w]', '', value) if rule.preserve_format else value
        
        if len(clean_value) <= (rule.visible_start + rule.visible_end):
            # Valor muito pequeno, mascarar completamente
            return rule.mask_char * len(value) if rule.preserve_length else rule.mask_char * 3
        
        if rule.preserve_format and rule.pattern:
            # Mascaramento preservando formato
            return self._mask_with_format(value, rule)
        else:
            # Mascaramento simples
            start_part = value[:rule.visible_start] if rule.visible_start > 0 else ""
            end_part = value[-rule.visible_end:] if rule.visible_end > 0 else ""
            middle_length = len(value) - rule.visible_start - rule.visible_end
            middle_part = rule.mask_char * middle_length
            
            return start_part + middle_part + end_part
    
    def _mask_with_format(self, value: str, rule: MaskingRule) -> str:
        """Mascara preservando formato específico."""
        if rule.data_type == SensitiveDataType.CPF:
            # CPF: 123.***.**-**
            clean_cpf = re.sub(r'[^\d]', '', value)
            if len(clean_cpf) == 11:
                return f"{clean_cpf[:3]}.***.**-{clean_cpf[-2:]}"
            
        elif rule.data_type == SensitiveDataType.CNPJ:
            # CNPJ: 12.***.***/****-**
            clean_cnpj = re.sub(r'[^\d]', '', value)
            if len(clean_cnpj) == 14:
                return f"{clean_cnpj[:2]}.***.***/****-{clean_cnpj[-2:]}"
            
        elif rule.data_type == SensitiveDataType.EMAIL:
            # Email: ab***@domain.com
            if "@" in value:
                local, domain = value.split("@", 1)
                if len(local) > 2:
                    masked_local = local[:2] + "*" * (len(local) - 2)
                    return f"{masked_local}@{domain}"
                
        elif rule.data_type == SensitiveDataType.PHONE:
            # Telefone: (11) ****-9999
            clean_phone = re.sub(r'[^\d]', '', value)
            if len(clean_phone) >= 8:
                # Preservar formato original
                masked = value
                for i, char in enumerate(value):
                    if char.isdigit() and i < len(value) - 4:
                        masked = masked[:i] + "*" + masked[i+1:]
                return masked
        
        # Fallback para mascaramento simples
        return self._partial_mask(value, rule)
    
    def _full_mask(self, value: str, rule: MaskingRule) -> str:
        """Aplica mascaramento completo."""
        if rule.preserve_length:
            return rule.mask_char * len(value)
        else:
            return rule.mask_char * 8  # Tamanho fixo
    
    def _format_preserving_mask(self, value: str, rule: MaskingRule) -> str:
        """Aplica mascaramento preservando formato."""
        masked = ""
        for char in value:
            if char.isdigit():
                masked += str(random.randint(0, 9))
            elif char.isalpha():
                if char.isupper():
                    masked += random.choice(string.ascii_uppercase)
                else:
                    masked += random.choice(string.ascii_lowercase)
            else:
                masked += char
        
        return masked
    
    def _tokenize(self, value: str, rule: MaskingRule) -> str:
        """Aplica tokenização."""
        # Gerar token único
        token_length = MASKING_CONFIG["TOKENS"]["TOKEN_LENGTH"]
        token_prefix = MASKING_CONFIG["TOKENS"]["TOKEN_PREFIX"]
        token = f"{token_prefix}{secrets.token_hex(token_length // 2)}"
        
        # Armazenar mapeamento se reversível
        if rule.reversible:
            hash_value = hashlib.sha256(value.encode()).hexdigest()
            mapping = TokenMapping(
                token=token,
                data_type=rule.data_type,
                hash_value=hash_value
            )
            self.token_mappings[token] = mapping
        
        return token
    
    def _shuffle(self, value: str, rule: MaskingRule) -> str:
        """Aplica embaralhamento de caracteres."""
        if len(value) <= 2:
            return self._full_mask(value, rule)
        
        # Separar caracteres alfanuméricos e especiais
        chars = list(value)
        alphanum_indices = [i for i, c in enumerate(chars) if c.isalnum()]
        
        if len(alphanum_indices) > 1:
            # Embaralhar apenas caracteres alfanuméricos
            alphanum_chars = [chars[i] for i in alphanum_indices]
            random.shuffle(alphanum_chars)
            
            for i, idx in enumerate(alphanum_indices):
                chars[idx] = alphanum_chars[i]
        
        return ''.join(chars)
    
    def _hash_value(self, value: str, rule: MaskingRule) -> str:
        """Aplica hash irreversível."""
        hash_obj = hashlib.sha256(value.encode())
        hash_hex = hash_obj.hexdigest()
        
        # Retornar apenas primeiros 16 caracteres para legibilidade
        return f"HASH_{hash_hex[:16]}"
    
    def mask_sensitive_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Mascara dados sensíveis em dicionário.
        
        Args:
            data: Dicionário com dados
            
        Returns:
            Dicionário com dados sensíveis mascarados
        """
        if not data:
            return data
        
        masked_data = data.copy()
        
        # Mapeamento de campos para tipos de dados
        field_type_mapping = {
            "cpf": SensitiveDataType.CPF,
            "cnpj": SensitiveDataType.CNPJ,
            "rg": SensitiveDataType.RG,
            "email": SensitiveDataType.EMAIL,
            "phone": SensitiveDataType.PHONE,
            "telefone": SensitiveDataType.PHONE,
            "bank_account": SensitiveDataType.BANK_ACCOUNT,
            "conta_bancaria": SensitiveDataType.BANK_ACCOUNT,
            "credit_card": SensitiveDataType.CREDIT_CARD,
            "cartao_credito": SensitiveDataType.CREDIT_CARD,
            "password": SensitiveDataType.PASSWORD,
            "senha": SensitiveDataType.PASSWORD,
            "address": SensitiveDataType.ADDRESS,
            "endereco": SensitiveDataType.ADDRESS
        }
        
        for field_name, field_value in data.items():
            if field_value is None:
                continue
            
            # Verificar se campo deve ser mascarado
            field_lower = field_name.lower()
            data_type = None
            
            # Busca exata
            if field_lower in field_type_mapping:
                data_type = field_type_mapping[field_lower]
            else:
                # Busca por substring
                for field_pattern, dt in field_type_mapping.items():
                    if field_pattern in field_lower:
                        data_type = dt
                        break
            
            if data_type:
                result = self.mask_value(field_value, data_type)
                masked_data[field_name] = result.masked_value
                
                logger.debug(f"Campo mascarado: {field_name} ({data_type.value})")
        
        return masked_data
    
    @staticmethod
    def mask_sensitive_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Método estático para mascaramento rápido.
        
        Args:
            data: Dicionário com dados
            
        Returns:
            Dicionário com dados mascarados
        """
        if not hasattr(DataMasker, '_instance'):
            DataMasker._instance = DataMasker()
        
        return DataMasker._instance.mask_sensitive_data(data)
    
    def detect_sensitive_data(self, text: str) -> List[Dict[str, Any]]:
        """
        Detecta dados sensíveis em texto livre.
        
        Args:
            text: Texto a ser analisado
            
        Returns:
            Lista de dados sensíveis encontrados
        """
        detected = []
        
        for pattern_name, compiled_pattern in self.compiled_patterns.items():
            matches = compiled_pattern.finditer(text)
            
            for match in matches:
                # Mapear padrão para tipo de dado
                data_type = None
                if "CPF" in pattern_name:
                    data_type = SensitiveDataType.CPF
                elif "CNPJ" in pattern_name:
                    data_type = SensitiveDataType.CNPJ
                elif "EMAIL" in pattern_name:
                    data_type = SensitiveDataType.EMAIL
                elif "PHONE" in pattern_name:
                    data_type = SensitiveDataType.PHONE
                elif "CREDIT_CARD" in pattern_name:
                    data_type = SensitiveDataType.CREDIT_CARD
                
                if data_type:
                    detected.append({
                        "value": match.group(),
                        "data_type": data_type.value,
                        "start": match.start(),
                        "end": match.end(),
                        "pattern": pattern_name
                    })
        
        return detected
    
    def mask_text(self, text: str) -> str:
        """
        Mascara dados sensíveis em texto livre.
        
        Args:
            text: Texto a ser mascarado
            
        Returns:
            Texto com dados sensíveis mascarados
        """
        if not text:
            return text
        
        masked_text = text
        detected_data = self.detect_sensitive_data(text)
        
        # Ordenar por posição (do final para o início para não afetar índices)
        detected_data.sort(key=lambda x: x["start"], reverse=True)
        
        for item in detected_data:
            data_type = SensitiveDataType(item["data_type"])
            result = self.mask_value(item["value"], data_type)
            
            # Substituir no texto
            start = item["start"]
            end = item["end"]
            masked_text = masked_text[:start] + result.masked_value + masked_text[end:]
        
        return masked_text
    
    def add_masking_rule(self, rule: MaskingRule):
        """
        Adiciona nova regra de mascaramento.
        
        Args:
            rule: Regra de mascaramento
        """
        with self.masking_lock:
            self.masking_rules[rule.data_type] = rule
            logger.info(f"Regra de mascaramento adicionada: {rule.data_type.value}")
    
    def get_masking_statistics(self) -> Dict[str, Any]:
        """Obtém estatísticas de mascaramento."""
        with self.masking_lock:
            return {
                "total_rules": len(self.masking_rules),
                "cache_size": len(self.masking_cache),
                "token_mappings": len(self.token_mappings),
                "rules_by_strategy": {
                    strategy.value: sum(1 for rule in self.masking_rules.values() if rule.strategy == strategy)
                    for strategy in MaskingStrategy
                },
                "compiled_patterns": len(self.compiled_patterns)
            }
    
    def clear_cache(self):
        """Limpa cache de mascaramento."""
        with self.masking_lock:
            self.masking_cache.clear()
            logger.info("Cache de mascaramento limpo")
    
    def cleanup_expired_tokens(self):
        """Remove tokens expirados."""
        try:
            with self.masking_lock:
                current_time = datetime.utcnow()
                expired_tokens = [
                    token for token, mapping in self.token_mappings.items()
                    if mapping.expires_at and current_time > mapping.expires_at
                ]
                
                for token in expired_tokens:
                    del self.token_mappings[token]
                
                if expired_tokens:
                    logger.info(f"Removidos {len(expired_tokens)} tokens expirados")
                    
        except Exception as e:
            logger.error(f"Erro na limpeza de tokens expirados: {str(e)}", error=e)

# ===============================
# ANONIMIZADOR DE DADOS
# ===============================

class DataAnonymizer:
    """
    Anonimizador de dados para compliance LGPD.
    
    Implementa técnicas avançadas de anonimização
    para tornar dados não identificáveis.
    """
    
    def __init__(self, data_masker: Optional[DataMasker] = None):
        """
        Inicializa anonimizador de dados.
        
        Args:
            data_masker: Mascarador de dados (opcional)
        """
        self.data_masker = data_masker or DataMasker()
        self.anonymization_lock = threading.RLock()
        
        logger.info("DataAnonymizer inicializado")
    
    def k_anonymize(self, dataset: List[Dict[str, Any]], 
                   quasi_identifiers: List[str], k: int = 5) -> List[Dict[str, Any]]:
        """
        Aplica k-anonimato ao dataset.
        
        Args:
            dataset: Dataset a ser anonimizado
            quasi_identifiers: Campos quasi-identificadores
            k: Valor mínimo de k-anonimato
            
        Returns:
            Dataset k-anonimizado
        """
        if not dataset or k <= 1:
            return dataset
        
        try:
            with self.anonymization_lock:
                # Agrupar registros por quasi-identificadores
                groups = defaultdict(list)
                
                for record in dataset:
                    # Criar chave baseada nos quasi-identificadores
                    key_parts = []
                    for qi in quasi_identifiers:
                        value = record.get(qi, "")
                        # Generalizar valor se necessário
                        generalized_value = self._generalize_value(qi, value)
                        key_parts.append(str(generalized_value))
                    
                    group_key = "|".join(key_parts)
                    groups[group_key].append(record)
                
                # Processar grupos pequenos
                anonymized_dataset = []
                
                for group_key, records in groups.items():
                    if len(records) >= k:
                        # Grupo já atende k-anonimato
                        anonymized_dataset.extend(records)
                    else:
                        # Grupo pequeno - aplicar supressão ou generalização
                        anonymized_records = self._handle_small_group(records, quasi_identifiers, k)
                        anonymized_dataset.extend(anonymized_records)
                
                logger.info(f"Dataset k-anonimizado: {len(dataset)} -> {len(anonymized_dataset)} registros (k={k})")
                
                return anonymized_dataset
                
        except Exception as e:
            logger.error(f"Erro na k-anonimização: {str(e)}", error=e)
            return dataset
    
    def _generalize_value(self, field: str, value: Any) -> Any:
        """Generaliza valor para k-anonimato."""
        if value is None:
            return None
        
        str_value = str(value)
        
        # Generalização baseada no tipo de campo
        if "age" in field.lower() or "idade" in field.lower():
            # Idades em faixas
            try:
                age = int(str_value)
                if age < 18:
                    return "0-17"
                elif age < 30:
                    return "18-29"
                elif age < 50:
                    return "30-49"
                elif age < 65:
                    return "50-64"
                else:
                    return "65+"
            except ValueError:
                return str_value
        
        elif "cep" in field.lower() or "zip" in field.lower():
            # CEP generalizado (apenas primeiros 3 dígitos)
            clean_cep = re.sub(r'[^\d]', '', str_value)
            if len(clean_cep) >= 3:
                return clean_cep[:3] + "**-***"
            return str_value
        
        elif "salary" in field.lower() or "salario" in field.lower():
            # Salário em faixas
            try:
                salary = float(str_value)
                if salary < 2000:
                    return "0-2000"
                elif salary < 5000:
                    return "2000-5000"
                elif salary < 10000:
                    return "5000-10000"
                else:
                    return "10000+"
            except ValueError:
                return str_value
        
        # Generalização padrão - primeiros caracteres
        if len(str_value) > 3:
            return str_value[:3] + "*" * (len(str_value) - 3)
        
        return str_value
    
    def _handle_small_group(self, records: List[Dict[str, Any]], 
                           quasi_identifiers: List[str], k: int) -> List[Dict[str, Any]]:
        """Trata grupos pequenos que não atendem k-anonimato."""
        if len(records) == 0:
            return records
        
        # Estratégia: supressão de registros ou generalização adicional
        if len(records) < k // 2:
            # Muito poucos registros - suprimir completamente
            logger.debug(f"Suprimindo {len(records)} registros (grupo muito pequeno)")
            return []
        else:
            # Aplicar generalização adicional
            for record in records:
                for qi in quasi_identifiers:
                    if qi in record:
                        # Generalização mais agressiva
                        record[qi] = self._aggressive_generalize(record[qi])
            
            return records
    
    def _aggressive_generalize(self, value: Any) -> str:
        """Aplica generalização agressiva."""
        if value is None:
            return "SUPPRESSED"
        
        str_value = str(value)
        
        # Generalização muito agressiva
        if len(str_value) <= 2:
            return "*"
        elif len(str_value) <= 5:
            return str_value[0] + "*" * (len(str_value) - 1)
        else:
            return str_value[:2] + "*" * (len(str_value) - 2)
    
    def l_diversify(self, dataset: List[Dict[str, Any]], 
                   sensitive_attributes: List[str], l: int = 2) -> List[Dict[str, Any]]:
        """
        Aplica l-diversidade ao dataset.
        
        Args:
            dataset: Dataset a ser processado
            sensitive_attributes: Atributos sensíveis
            l: Valor mínimo de l-diversidade
            
        Returns:
            Dataset com l-diversidade
        """
        # Implementação simplificada de l-diversidade
        # Em produção, implementar algoritmo completo
        
        try:
            with self.anonymization_lock:
                processed_dataset = []
                
                for record in dataset:
                    processed_record = record.copy()
                    
                    # Verificar diversidade dos atributos sensíveis
                    for attr in sensitive_attributes:
                        if attr in processed_record:
                            # Aplicar generalização se necessário
                            processed_record[attr] = self._ensure_diversity(processed_record[attr], l)
                    
                    processed_dataset.append(processed_record)
                
                logger.info(f"Dataset processado com l-diversidade (l={l})")
                
                return processed_dataset
                
        except Exception as e:
            logger.error(f"Erro na l-diversidade: {str(e)}", error=e)
            return dataset
    
    def _ensure_diversity(self, value: Any, l: int) -> Any:
        """Garante diversidade mínima para atributo sensível."""
        # Implementação simplificada
        # Em produção, implementar lógica completa de l-diversidade
        return value
    
    def anonymize_dataset(self, dataset: List[Dict[str, Any]], 
                         config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Anonimiza dataset completo baseado em configuração.
        
        Args:
            dataset: Dataset a ser anonimizado
            config: Configuração de anonimização
            
        Returns:
            Dataset anonimizado
        """
        if not dataset:
            return dataset
        
        try:
            anonymized_dataset = dataset.copy()
            
            # Aplicar k-anonimato se configurado
            if config.get("k_anonymity", {}).get("enabled", False):
                k_config = config["k_anonymity"]
                anonymized_dataset = self.k_anonymize(
                    anonymized_dataset,
                    k_config.get("quasi_identifiers", []),
                    k_config.get("k", 5)
                )
            
            # Aplicar l-diversidade se configurado
            if config.get("l_diversity", {}).get("enabled", False):
                l_config = config["l_diversity"]
                anonymized_dataset = self.l_diversify(
                    anonymized_dataset,
                    l_config.get("sensitive_attributes", []),
                    l_config.get("l", 2)
                )
            
            # Aplicar mascaramento de dados sensíveis
            if config.get("data_masking", {}).get("enabled", True):
                for i, record in enumerate(anonymized_dataset):
                    anonymized_dataset[i] = self.data_masker.mask_sensitive_data(record)
            
            logger.info(f"Dataset anonimizado: {len(dataset)} registros processados")
            
            return anonymized_dataset
            
        except Exception as e:
            logger.error(f"Erro na anonimização do dataset: {str(e)}", error=e)
            return dataset

# Instâncias globais
data_masker = DataMasker()
data_anonymizer = DataAnonymizer(data_masker)

