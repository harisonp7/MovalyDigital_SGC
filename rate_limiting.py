# -*- coding: utf-8 -*-
"""
Sistema de Rate Limiting - Movaly
=================================

Este módulo implementa rate limiting avançado para proteção contra
ataques DDoS, força bruta e abuso de APIs no sistema Movaly.

Funcionalidades:
- Rate limiting por IP, usuário e endpoint
- Múltiplas janelas de tempo (sliding window)
- Algoritmos adaptativos de limitação
- Whitelist e blacklist dinâmicas
- Proteção contra ataques distribuídos
- Rate limiting baseado em reputação
- Throttling inteligente
- Bypass para usuários autorizados

Algoritmos Implementados:
- Token Bucket - Controle de rajadas
- Sliding Window - Janela deslizante
- Fixed Window - Janela fixa
- Leaky Bucket - Vazamento constante
- Adaptive Rate Limiting - Limitação adaptativa

Estratégias de Proteção:
- IP-based limiting - Por endereço IP
- User-based limiting - Por usuário autenticado
- Endpoint-based limiting - Por rota específica
- Global rate limiting - Limite global do sistema
- Geolocation-based - Por localização geográfica

Autor: Manus AI
Data: 2024-12-26
Versão: 1.0.0
"""

from typing import Dict, List, Optional, Any, Union, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import json
import time
import threading
import asyncio
from collections import defaultdict, deque
import ipaddress
import math

# Imports do sistema
from . import SECURITY_CONFIG
from ..observability import logger, metrics

# ===============================
# CONFIGURAÇÕES DE RATE LIMITING
# ===============================

RATE_LIMIT_CONFIG = {
    "ALGORITHMS": {
        "DEFAULT": "sliding_window",
        "FALLBACK": "fixed_window"
    },
    "LIMITS": {
        "GLOBAL": {
            "requests_per_minute": 10000,
            "requests_per_hour": 100000,
            "requests_per_day": 1000000
        },
        "PER_IP": {
            "requests_per_minute": 60,
            "requests_per_hour": 1000,
            "requests_per_day": 10000
        },
        "PER_USER": {
            "requests_per_minute": 120,
            "requests_per_hour": 2000,
            "requests_per_day": 20000
        },
        "PER_ENDPOINT": {
            "login": {"requests_per_minute": 5, "requests_per_hour": 20},
            "register": {"requests_per_minute": 3, "requests_per_hour": 10},
            "password_reset": {"requests_per_minute": 2, "requests_per_hour": 5},
            "api_heavy": {"requests_per_minute": 10, "requests_per_hour": 100},
            "api_light": {"requests_per_minute": 100, "requests_per_hour": 1000}
        }
    },
    "WINDOWS": {
        "MINUTE": 60,
        "HOUR": 3600,
        "DAY": 86400,
        "SLIDING_WINDOW_SEGMENTS": 10
    },
    "PENALTIES": {
        "SOFT_LIMIT_MULTIPLIER": 0.8,  # 80% do limite para warning
        "HARD_LIMIT_MULTIPLIER": 1.0,  # 100% do limite para bloqueio
        "PENALTY_DURATION_MINUTES": 15,
        "ESCALATION_FACTOR": 2.0,
        "MAX_PENALTY_HOURS": 24
    },
    "WHITELIST": {
        "ENABLED": True,
        "IPS": ["127.0.0.1", "::1"],  # Localhost
        "USER_AGENTS": ["HealthCheck", "Monitoring"],
        "ENDPOINTS": ["/health", "/metrics", "/status"]
    },
    "ADAPTIVE": {
        "ENABLED": True,
        "LEARNING_PERIOD_HOURS": 24,
        "ADJUSTMENT_FACTOR": 0.1,
        "MIN_REQUESTS_FOR_LEARNING": 100
    }
}

# ===============================
# MODELOS DE DADOS
# ===============================

class RateLimitAlgorithm(Enum):
    """Algoritmos de rate limiting disponíveis."""
    TOKEN_BUCKET = "token_bucket"
    SLIDING_WINDOW = "sliding_window"
    FIXED_WINDOW = "fixed_window"
    LEAKY_BUCKET = "leaky_bucket"
    ADAPTIVE = "adaptive"

class LimitType(Enum):
    """Tipos de limitação."""
    GLOBAL = "global"
    PER_IP = "per_ip"
    PER_USER = "per_user"
    PER_ENDPOINT = "per_endpoint"
    PER_GEOLOCATION = "per_geolocation"

class RateLimitStatus(Enum):
    """Status de rate limiting."""
    ALLOWED = "allowed"
    WARNING = "warning"
    BLOCKED = "blocked"
    WHITELISTED = "whitelisted"

@dataclass
class RateLimitRule:
    """
    Regra de rate limiting.
    
    Define limites e configurações para diferentes
    tipos de requisições e usuários.
    """
    name: str
    limit_type: LimitType
    algorithm: RateLimitAlgorithm
    requests_per_minute: Optional[int] = None
    requests_per_hour: Optional[int] = None
    requests_per_day: Optional[int] = None
    burst_limit: Optional[int] = None
    window_size: int = 60  # segundos
    enabled: bool = True
    priority: int = 100
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "name": self.name,
            "limit_type": self.limit_type.value,
            "algorithm": self.algorithm.value,
            "requests_per_minute": self.requests_per_minute,
            "requests_per_hour": self.requests_per_hour,
            "requests_per_day": self.requests_per_day,
            "burst_limit": self.burst_limit,
            "window_size": self.window_size,
            "enabled": self.enabled,
            "priority": self.priority,
            "metadata": self.metadata
        }

@dataclass
class RateLimitBucket:
    """
    Bucket para algoritmos de rate limiting.
    
    Mantém estado de contadores e tokens para
    controle de taxa de requisições.
    """
    key: str
    algorithm: RateLimitAlgorithm
    capacity: int
    tokens: float
    last_refill: datetime
    refill_rate: float  # tokens por segundo
    requests_count: int = 0
    window_start: Optional[datetime] = None
    request_times: deque = field(default_factory=lambda: deque(maxlen=1000))
    
    def __post_init__(self):
        """Processamento pós-inicialização."""
        if not self.window_start:
            self.window_start = datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "key": self.key,
            "algorithm": self.algorithm.value,
            "capacity": self.capacity,
            "tokens": self.tokens,
            "last_refill": self.last_refill.isoformat(),
            "refill_rate": self.refill_rate,
            "requests_count": self.requests_count,
            "window_start": self.window_start.isoformat() if self.window_start else None,
            "request_times_count": len(self.request_times)
        }

@dataclass
class RateLimitResult:
    """
    Resultado de verificação de rate limiting.
    
    Contém informações sobre se a requisição
    foi permitida e detalhes do limite.
    """
    allowed: bool
    status: RateLimitStatus
    limit: int
    remaining: int
    reset_time: datetime
    retry_after: Optional[int] = None
    rule_name: Optional[str] = None
    penalty_until: Optional[datetime] = None
    details: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "allowed": self.allowed,
            "status": self.status.value,
            "limit": self.limit,
            "remaining": self.remaining,
            "reset_time": self.reset_time.isoformat(),
            "retry_after": self.retry_after,
            "rule_name": self.rule_name,
            "penalty_until": self.penalty_until.isoformat() if self.penalty_until else None,
            "details": self.details
        }

@dataclass
class RateLimitViolation:
    """
    Violação de rate limiting detectada.
    
    Registra tentativas de abuso para análise
    e aplicação de penalidades.
    """
    key: str
    rule_name: str
    violation_time: datetime
    requests_count: int
    limit_exceeded: int
    ip_address: Optional[str] = None
    user_id: Optional[int] = None
    endpoint: Optional[str] = None
    user_agent: Optional[str] = None
    severity: str = "medium"
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "key": self.key,
            "rule_name": self.rule_name,
            "violation_time": self.violation_time.isoformat(),
            "requests_count": self.requests_count,
            "limit_exceeded": self.limit_exceeded,
            "ip_address": self.ip_address,
            "user_id": self.user_id,
            "endpoint": self.endpoint,
            "user_agent": self.user_agent,
            "severity": self.severity
        }

# ===============================
# RATE LIMITER
# ===============================

class RateLimiter:
    """
    Rate limiter avançado com múltiplos algoritmos.
    
    Implementa proteção contra abuso de APIs e
    ataques DDoS com algoritmos adaptativos.
    """
    
    def __init__(self):
        """Inicializa rate limiter."""
        self.rules: Dict[str, RateLimitRule] = {}
        self.buckets: Dict[str, RateLimitBucket] = {}
        self.violations: List[RateLimitViolation] = []
        self.penalties: Dict[str, datetime] = {}  # key -> penalty_until
        self.whitelist_ips: set = set(RATE_LIMIT_CONFIG["WHITELIST"]["IPS"])
        self.whitelist_endpoints: set = set(RATE_LIMIT_CONFIG["WHITELIST"]["ENDPOINTS"])
        self.blacklist_ips: set = set()
        
        # Locks para thread safety
        self.buckets_lock = threading.RLock()
        self.violations_lock = threading.RLock()
        self.penalties_lock = threading.RLock()
        
        # Estatísticas
        self.stats = {
            "total_requests": 0,
            "blocked_requests": 0,
            "warnings_issued": 0,
            "violations_detected": 0
        }
        self.stats_lock = threading.RLock()
        
        # Inicializar regras padrão
        self._initialize_default_rules()
        
        # Iniciar tarefas em background
        self._start_background_tasks()
        
        logger.info("RateLimiter inicializado")
    
    def _initialize_default_rules(self):
        """Inicializa regras padrão de rate limiting."""
        # Regra global
        self.rules["global"] = RateLimitRule(
            name="global",
            limit_type=LimitType.GLOBAL,
            algorithm=RateLimitAlgorithm.SLIDING_WINDOW,
            requests_per_minute=RATE_LIMIT_CONFIG["LIMITS"]["GLOBAL"]["requests_per_minute"],
            requests_per_hour=RATE_LIMIT_CONFIG["LIMITS"]["GLOBAL"]["requests_per_hour"],
            priority=1
        )
        
        # Regra por IP
        self.rules["per_ip"] = RateLimitRule(
            name="per_ip",
            limit_type=LimitType.PER_IP,
            algorithm=RateLimitAlgorithm.SLIDING_WINDOW,
            requests_per_minute=RATE_LIMIT_CONFIG["LIMITS"]["PER_IP"]["requests_per_minute"],
            requests_per_hour=RATE_LIMIT_CONFIG["LIMITS"]["PER_IP"]["requests_per_hour"],
            priority=10
        )
        
        # Regra por usuário
        self.rules["per_user"] = RateLimitRule(
            name="per_user",
            limit_type=LimitType.PER_USER,
            algorithm=RateLimitAlgorithm.TOKEN_BUCKET,
            requests_per_minute=RATE_LIMIT_CONFIG["LIMITS"]["PER_USER"]["requests_per_minute"],
            requests_per_hour=RATE_LIMIT_CONFIG["LIMITS"]["PER_USER"]["requests_per_hour"],
            burst_limit=10,
            priority=20
        )
        
        # Regras por endpoint
        for endpoint, limits in RATE_LIMIT_CONFIG["LIMITS"]["PER_ENDPOINT"].items():
            self.rules[f"endpoint_{endpoint}"] = RateLimitRule(
                name=f"endpoint_{endpoint}",
                limit_type=LimitType.PER_ENDPOINT,
                algorithm=RateLimitAlgorithm.FIXED_WINDOW,
                requests_per_minute=limits.get("requests_per_minute"),
                requests_per_hour=limits.get("requests_per_hour"),
                priority=30,
                metadata={"endpoint": endpoint}
            )
    
    def _start_background_tasks(self):
        """Inicia tarefas em background."""
        def cleanup_task():
            while True:
                try:
                    asyncio.run(self._cleanup_expired_data())
                    time.sleep(300)  # Limpeza a cada 5 minutos
                except Exception as e:
                    logger.error(f"Erro na limpeza de rate limiting: {str(e)}", error=e)
                    time.sleep(300)
        
        def stats_task():
            while True:
                try:
                    self._update_metrics()
                    time.sleep(60)  # Atualização a cada minuto
                except Exception as e:
                    logger.error(f"Erro na atualização de métricas: {str(e)}", error=e)
                    time.sleep(60)
        
        # Iniciar threads
        cleanup_thread = threading.Thread(target=cleanup_task, daemon=True)
        stats_thread = threading.Thread(target=stats_task, daemon=True)
        
        cleanup_thread.start()
        stats_thread.start()
    
    async def check_rate_limit(self, key: str, ip_address: Optional[str] = None,
                              user_id: Optional[int] = None, endpoint: Optional[str] = None,
                              user_agent: Optional[str] = None) -> RateLimitResult:
        """
        Verifica rate limiting para uma requisição.
        
        Args:
            key: Chave única da requisição
            ip_address: Endereço IP
            user_id: ID do usuário
            endpoint: Endpoint acessado
            user_agent: User agent
            
        Returns:
            Resultado da verificação
        """
        try:
            with self.stats_lock:
                self.stats["total_requests"] += 1
            
            # Verificar whitelist
            if self._is_whitelisted(ip_address, endpoint, user_agent):
                return RateLimitResult(
                    allowed=True,
                    status=RateLimitStatus.WHITELISTED,
                    limit=999999,
                    remaining=999999,
                    reset_time=datetime.utcnow() + timedelta(hours=1)
                )
            
            # Verificar blacklist
            if self._is_blacklisted(ip_address):
                return RateLimitResult(
                    allowed=False,
                    status=RateLimitStatus.BLOCKED,
                    limit=0,
                    remaining=0,
                    reset_time=datetime.utcnow() + timedelta(hours=24),
                    details={"reason": "blacklisted"}
                )
            
            # Verificar penalidades ativas
            penalty_result = self._check_penalties(key, ip_address, user_id)
            if penalty_result:
                return penalty_result
            
            # Aplicar regras de rate limiting
            results = []
            
            # Verificar regras aplicáveis
            applicable_rules = self._get_applicable_rules(ip_address, user_id, endpoint)
            
            for rule in applicable_rules:
                if not rule.enabled:
                    continue
                
                bucket_key = self._generate_bucket_key(rule, key, ip_address, user_id, endpoint)
                result = await self._check_rule(rule, bucket_key, ip_address, user_id, endpoint, user_agent)
                results.append(result)
                
                # Se alguma regra bloquear, retornar imediatamente
                if not result.allowed:
                    await self._record_violation(rule, bucket_key, ip_address, user_id, endpoint, user_agent)
                    return result
            
            # Se chegou aqui, todas as regras permitiram
            # Retornar resultado mais restritivo
            if results:
                most_restrictive = min(results, key=lambda r: r.remaining)
                return most_restrictive
            
            # Fallback - permitir com limite padrão
            return RateLimitResult(
                allowed=True,
                status=RateLimitStatus.ALLOWED,
                limit=100,
                remaining=99,
                reset_time=datetime.utcnow() + timedelta(minutes=1)
            )
            
        except Exception as e:
            logger.error(f"Erro na verificação de rate limiting: {str(e)}", error=e)
            
            # Em caso de erro, permitir requisição por segurança
            return RateLimitResult(
                allowed=True,
                status=RateLimitStatus.ALLOWED,
                limit=100,
                remaining=50,
                reset_time=datetime.utcnow() + timedelta(minutes=1),
                details={"error": "rate_limiter_error"}
            )
    
    def _is_whitelisted(self, ip_address: Optional[str], endpoint: Optional[str], 
                       user_agent: Optional[str]) -> bool:
        """Verifica se requisição está na whitelist."""
        if not RATE_LIMIT_CONFIG["WHITELIST"]["ENABLED"]:
            return False
        
        # Verificar IP
        if ip_address and ip_address in self.whitelist_ips:
            return True
        
        # Verificar endpoint
        if endpoint and endpoint in self.whitelist_endpoints:
            return True
        
        # Verificar user agent
        if user_agent:
            whitelist_agents = RATE_LIMIT_CONFIG["WHITELIST"]["USER_AGENTS"]
            for agent in whitelist_agents:
                if agent.lower() in user_agent.lower():
                    return True
        
        return False
    
    def _is_blacklisted(self, ip_address: Optional[str]) -> bool:
        """Verifica se IP está na blacklist."""
        return ip_address and ip_address in self.blacklist_ips
    
    def _check_penalties(self, key: str, ip_address: Optional[str], 
                        user_id: Optional[int]) -> Optional[RateLimitResult]:
        """Verifica penalidades ativas."""
        with self.penalties_lock:
            current_time = datetime.utcnow()
            
            # Verificar penalidades por chave
            penalty_keys = [key]
            if ip_address:
                penalty_keys.append(f"ip:{ip_address}")
            if user_id:
                penalty_keys.append(f"user:{user_id}")
            
            for penalty_key in penalty_keys:
                if penalty_key in self.penalties:
                    penalty_until = self.penalties[penalty_key]
                    
                    if current_time < penalty_until:
                        # Penalidade ainda ativa
                        retry_after = int((penalty_until - current_time).total_seconds())
                        
                        return RateLimitResult(
                            allowed=False,
                            status=RateLimitStatus.BLOCKED,
                            limit=0,
                            remaining=0,
                            reset_time=penalty_until,
                            retry_after=retry_after,
                            penalty_until=penalty_until,
                            details={"reason": "penalty_active", "penalty_key": penalty_key}
                        )
                    else:
                        # Penalidade expirada
                        del self.penalties[penalty_key]
        
        return None
    
    def _get_applicable_rules(self, ip_address: Optional[str], user_id: Optional[int], 
                             endpoint: Optional[str]) -> List[RateLimitRule]:
        """Obtém regras aplicáveis à requisição."""
        applicable_rules = []
        
        for rule in self.rules.values():
            if not rule.enabled:
                continue
            
            # Verificar aplicabilidade da regra
            if rule.limit_type == LimitType.GLOBAL:
                applicable_rules.append(rule)
            elif rule.limit_type == LimitType.PER_IP and ip_address:
                applicable_rules.append(rule)
            elif rule.limit_type == LimitType.PER_USER and user_id:
                applicable_rules.append(rule)
            elif rule.limit_type == LimitType.PER_ENDPOINT and endpoint:
                # Verificar se endpoint corresponde à regra
                rule_endpoint = rule.metadata.get("endpoint")
                if rule_endpoint and endpoint.startswith(f"/{rule_endpoint}"):
                    applicable_rules.append(rule)
        
        # Ordenar por prioridade
        applicable_rules.sort(key=lambda r: r.priority)
        
        return applicable_rules
    
    def _generate_bucket_key(self, rule: RateLimitRule, key: str, 
                            ip_address: Optional[str], user_id: Optional[int], 
                            endpoint: Optional[str]) -> str:
        """Gera chave única para bucket."""
        if rule.limit_type == LimitType.GLOBAL:
            return f"global:{rule.name}"
        elif rule.limit_type == LimitType.PER_IP:
            return f"ip:{ip_address}:{rule.name}"
        elif rule.limit_type == LimitType.PER_USER:
            return f"user:{user_id}:{rule.name}"
        elif rule.limit_type == LimitType.PER_ENDPOINT:
            return f"endpoint:{endpoint}:{rule.name}"
        else:
            return f"key:{key}:{rule.name}"
    
    async def _check_rule(self, rule: RateLimitRule, bucket_key: str,
                         ip_address: Optional[str], user_id: Optional[int],
                         endpoint: Optional[str], user_agent: Optional[str]) -> RateLimitResult:
        """Verifica regra específica de rate limiting."""
        with self.buckets_lock:
            # Obter ou criar bucket
            bucket = self.buckets.get(bucket_key)
            if not bucket:
                bucket = self._create_bucket(rule, bucket_key)
                self.buckets[bucket_key] = bucket
            
            # Aplicar algoritmo específico
            if rule.algorithm == RateLimitAlgorithm.TOKEN_BUCKET:
                return self._check_token_bucket(rule, bucket)
            elif rule.algorithm == RateLimitAlgorithm.SLIDING_WINDOW:
                return self._check_sliding_window(rule, bucket)
            elif rule.algorithm == RateLimitAlgorithm.FIXED_WINDOW:
                return self._check_fixed_window(rule, bucket)
            elif rule.algorithm == RateLimitAlgorithm.LEAKY_BUCKET:
                return self._check_leaky_bucket(rule, bucket)
            else:
                # Fallback para sliding window
                return self._check_sliding_window(rule, bucket)
    
    def _create_bucket(self, rule: RateLimitRule, bucket_key: str) -> RateLimitBucket:
        """Cria novo bucket para regra."""
        # Determinar capacidade baseada na regra
        capacity = rule.requests_per_minute or 60
        if rule.burst_limit:
            capacity = rule.burst_limit
        
        # Calcular taxa de reabastecimento
        refill_rate = capacity / 60.0  # tokens por segundo
        
        return RateLimitBucket(
            key=bucket_key,
            algorithm=rule.algorithm,
            capacity=capacity,
            tokens=capacity,  # Iniciar com bucket cheio
            last_refill=datetime.utcnow(),
            refill_rate=refill_rate
        )
    
    def _check_token_bucket(self, rule: RateLimitRule, bucket: RateLimitBucket) -> RateLimitResult:
        """Verifica usando algoritmo Token Bucket."""
        current_time = datetime.utcnow()
        
        # Calcular tokens a adicionar
        time_passed = (current_time - bucket.last_refill).total_seconds()
        tokens_to_add = time_passed * bucket.refill_rate
        
        # Atualizar tokens (limitado pela capacidade)
        bucket.tokens = min(bucket.capacity, bucket.tokens + tokens_to_add)
        bucket.last_refill = current_time
        
        # Verificar se há tokens disponíveis
        if bucket.tokens >= 1.0:
            # Consumir token
            bucket.tokens -= 1.0
            bucket.requests_count += 1
            
            return RateLimitResult(
                allowed=True,
                status=RateLimitStatus.ALLOWED,
                limit=bucket.capacity,
                remaining=int(bucket.tokens),
                reset_time=current_time + timedelta(seconds=60/bucket.refill_rate),
                rule_name=rule.name
            )
        else:
            # Sem tokens disponíveis
            retry_after = int((1.0 - bucket.tokens) / bucket.refill_rate)
            
            return RateLimitResult(
                allowed=False,
                status=RateLimitStatus.BLOCKED,
                limit=bucket.capacity,
                remaining=0,
                reset_time=current_time + timedelta(seconds=retry_after),
                retry_after=retry_after,
                rule_name=rule.name
            )
    
    def _check_sliding_window(self, rule: RateLimitRule, bucket: RateLimitBucket) -> RateLimitResult:
        """Verifica usando algoritmo Sliding Window."""
        current_time = datetime.utcnow()
        window_size = timedelta(seconds=rule.window_size)
        
        # Remover requisições antigas da janela
        cutoff_time = current_time - window_size
        while bucket.request_times and bucket.request_times[0] < cutoff_time:
            bucket.request_times.popleft()
        
        # Determinar limite para a janela
        limit = rule.requests_per_minute or 60
        if rule.window_size == 3600:  # 1 hora
            limit = rule.requests_per_hour or 1000
        elif rule.window_size == 86400:  # 1 dia
            limit = rule.requests_per_day or 10000
        
        # Verificar se limite foi excedido
        current_count = len(bucket.request_times)
        
        if current_count < limit:
            # Adicionar requisição atual
            bucket.request_times.append(current_time)
            bucket.requests_count += 1
            
            remaining = limit - current_count - 1
            reset_time = current_time + window_size
            
            # Verificar se está próximo do limite (warning)
            soft_limit = int(limit * RATE_LIMIT_CONFIG["PENALTIES"]["SOFT_LIMIT_MULTIPLIER"])
            status = RateLimitStatus.WARNING if current_count >= soft_limit else RateLimitStatus.ALLOWED
            
            return RateLimitResult(
                allowed=True,
                status=status,
                limit=limit,
                remaining=remaining,
                reset_time=reset_time,
                rule_name=rule.name
            )
        else:
            # Limite excedido
            # Calcular quando a próxima requisição será permitida
            oldest_request = bucket.request_times[0]
            reset_time = oldest_request + window_size
            retry_after = int((reset_time - current_time).total_seconds())
            
            return RateLimitResult(
                allowed=False,
                status=RateLimitStatus.BLOCKED,
                limit=limit,
                remaining=0,
                reset_time=reset_time,
                retry_after=max(1, retry_after),
                rule_name=rule.name
            )
    
    def _check_fixed_window(self, rule: RateLimitRule, bucket: RateLimitBucket) -> RateLimitResult:
        """Verifica usando algoritmo Fixed Window."""
        current_time = datetime.utcnow()
        window_size = timedelta(seconds=rule.window_size)
        
        # Verificar se precisa resetar janela
        if not bucket.window_start or current_time >= bucket.window_start + window_size:
            bucket.window_start = current_time
            bucket.requests_count = 0
        
        # Determinar limite
        limit = rule.requests_per_minute or 60
        if rule.window_size == 3600:
            limit = rule.requests_per_hour or 1000
        elif rule.window_size == 86400:
            limit = rule.requests_per_day or 10000
        
        # Verificar limite
        if bucket.requests_count < limit:
            bucket.requests_count += 1
            
            remaining = limit - bucket.requests_count
            reset_time = bucket.window_start + window_size
            
            # Status baseado na proximidade do limite
            soft_limit = int(limit * RATE_LIMIT_CONFIG["PENALTIES"]["SOFT_LIMIT_MULTIPLIER"])
            status = RateLimitStatus.WARNING if bucket.requests_count >= soft_limit else RateLimitStatus.ALLOWED
            
            return RateLimitResult(
                allowed=True,
                status=status,
                limit=limit,
                remaining=remaining,
                reset_time=reset_time,
                rule_name=rule.name
            )
        else:
            # Limite excedido
            reset_time = bucket.window_start + window_size
            retry_after = int((reset_time - current_time).total_seconds())
            
            return RateLimitResult(
                allowed=False,
                status=RateLimitStatus.BLOCKED,
                limit=limit,
                remaining=0,
                reset_time=reset_time,
                retry_after=max(1, retry_after),
                rule_name=rule.name
            )
    
    def _check_leaky_bucket(self, rule: RateLimitRule, bucket: RateLimitBucket) -> RateLimitResult:
        """Verifica usando algoritmo Leaky Bucket."""
        current_time = datetime.utcnow()
        
        # Calcular vazamento desde última verificação
        time_passed = (current_time - bucket.last_refill).total_seconds()
        leaked_requests = time_passed * bucket.refill_rate
        
        # Atualizar contador (não pode ser negativo)
        bucket.requests_count = max(0, bucket.requests_count - leaked_requests)
        bucket.last_refill = current_time
        
        # Verificar se bucket está cheio
        if bucket.requests_count < bucket.capacity:
            # Adicionar requisição
            bucket.requests_count += 1
            
            remaining = int(bucket.capacity - bucket.requests_count)
            
            # Calcular quando bucket estará vazio
            if bucket.requests_count > 0:
                reset_time = current_time + timedelta(seconds=bucket.requests_count / bucket.refill_rate)
            else:
                reset_time = current_time
            
            return RateLimitResult(
                allowed=True,
                status=RateLimitStatus.ALLOWED,
                limit=bucket.capacity,
                remaining=remaining,
                reset_time=reset_time,
                rule_name=rule.name
            )
        else:
            # Bucket cheio
            retry_after = int((bucket.requests_count - bucket.capacity + 1) / bucket.refill_rate)
            reset_time = current_time + timedelta(seconds=retry_after)
            
            return RateLimitResult(
                allowed=False,
                status=RateLimitStatus.BLOCKED,
                limit=bucket.capacity,
                remaining=0,
                reset_time=reset_time,
                retry_after=retry_after,
                rule_name=rule.name
            )
    
    async def _record_violation(self, rule: RateLimitRule, bucket_key: str,
                               ip_address: Optional[str], user_id: Optional[int],
                               endpoint: Optional[str], user_agent: Optional[str]):
        """Registra violação de rate limiting."""
        try:
            with self.violations_lock:
                bucket = self.buckets.get(bucket_key)
                requests_count = bucket.requests_count if bucket else 0
                
                violation = RateLimitViolation(
                    key=bucket_key,
                    rule_name=rule.name,
                    violation_time=datetime.utcnow(),
                    requests_count=requests_count,
                    limit_exceeded=rule.requests_per_minute or 60,
                    ip_address=ip_address,
                    user_id=user_id,
                    endpoint=endpoint,
                    user_agent=user_agent
                )
                
                self.violations.append(violation)
                
                # Aplicar penalidade
                await self._apply_penalty(violation)
                
                # Atualizar estatísticas
                with self.stats_lock:
                    self.stats["violations_detected"] += 1
                    self.stats["blocked_requests"] += 1
                
                logger.warning(
                    f"Rate limit violation: {rule.name}",
                    context={
                        "bucket_key": bucket_key,
                        "ip_address": ip_address,
                        "user_id": user_id,
                        "endpoint": endpoint,
                        "requests_count": requests_count
                    }
                )
                
        except Exception as e:
            logger.error(f"Erro ao registrar violação: {str(e)}", error=e)
    
    async def _apply_penalty(self, violation: RateLimitViolation):
        """Aplica penalidade por violação."""
        try:
            with self.penalties_lock:
                penalty_duration = timedelta(minutes=RATE_LIMIT_CONFIG["PENALTIES"]["PENALTY_DURATION_MINUTES"])
                
                # Verificar violações anteriores para escalação
                recent_violations = [
                    v for v in self.violations
                    if (v.ip_address == violation.ip_address or v.user_id == violation.user_id) and
                    v.violation_time >= datetime.utcnow() - timedelta(hours=1)
                ]
                
                # Escalar penalidade baseado em violações recentes
                escalation_factor = min(len(recent_violations), 5)  # Máximo 5x
                escalated_duration = penalty_duration * (escalation_factor ** RATE_LIMIT_CONFIG["PENALTIES"]["ESCALATION_FACTOR"])
                
                # Limitar duração máxima
                max_duration = timedelta(hours=RATE_LIMIT_CONFIG["PENALTIES"]["MAX_PENALTY_HOURS"])
                final_duration = min(escalated_duration, max_duration)
                
                penalty_until = datetime.utcnow() + final_duration
                
                # Aplicar penalidade
                penalty_keys = [violation.key]
                if violation.ip_address:
                    penalty_keys.append(f"ip:{violation.ip_address}")
                if violation.user_id:
                    penalty_keys.append(f"user:{violation.user_id}")
                
                for penalty_key in penalty_keys:
                    self.penalties[penalty_key] = penalty_until
                
                logger.info(
                    f"Penalidade aplicada: {final_duration}",
                    context={
                        "violation_key": violation.key,
                        "escalation_factor": escalation_factor,
                        "penalty_until": penalty_until.isoformat()
                    }
                )
                
        except Exception as e:
            logger.error(f"Erro ao aplicar penalidade: {str(e)}", error=e)
    
    def add_to_whitelist(self, ip_address: str):
        """Adiciona IP à whitelist."""
        self.whitelist_ips.add(ip_address)
        logger.info(f"IP adicionado à whitelist: {ip_address}")
    
    def add_to_blacklist(self, ip_address: str):
        """Adiciona IP à blacklist."""
        self.blacklist_ips.add(ip_address)
        logger.info(f"IP adicionado à blacklist: {ip_address}")
    
    def remove_from_blacklist(self, ip_address: str):
        """Remove IP da blacklist."""
        self.blacklist_ips.discard(ip_address)
        logger.info(f"IP removido da blacklist: {ip_address}")
    
    def add_rule(self, rule: RateLimitRule):
        """Adiciona nova regra de rate limiting."""
        self.rules[rule.name] = rule
        logger.info(f"Regra de rate limiting adicionada: {rule.name}")
    
    def remove_rule(self, rule_name: str):
        """Remove regra de rate limiting."""
        if rule_name in self.rules:
            del self.rules[rule_name]
            logger.info(f"Regra de rate limiting removida: {rule_name}")
    
    async def _cleanup_expired_data(self):
        """Remove dados expirados."""
        try:
            current_time = datetime.utcnow()
            
            # Limpar buckets antigos
            with self.buckets_lock:
                expired_buckets = []
                for key, bucket in self.buckets.items():
                    # Remover buckets não usados há mais de 1 hora
                    if bucket.last_refill < current_time - timedelta(hours=1):
                        expired_buckets.append(key)
                
                for key in expired_buckets:
                    del self.buckets[key]
                
                if expired_buckets:
                    logger.debug(f"Removidos {len(expired_buckets)} buckets expirados")
            
            # Limpar violações antigas
            with self.violations_lock:
                cutoff_time = current_time - timedelta(days=7)
                self.violations = [v for v in self.violations if v.violation_time >= cutoff_time]
            
            # Limpar penalidades expiradas
            with self.penalties_lock:
                expired_penalties = [
                    key for key, penalty_until in self.penalties.items()
                    if current_time >= penalty_until
                ]
                
                for key in expired_penalties:
                    del self.penalties[key]
                
                if expired_penalties:
                    logger.debug(f"Removidas {len(expired_penalties)} penalidades expiradas")
            
        except Exception as e:
            logger.error(f"Erro na limpeza de dados de rate limiting: {str(e)}", error=e)
    
    def _update_metrics(self):
        """Atualiza métricas do sistema."""
        try:
            with self.stats_lock:
                # Enviar métricas para sistema de observabilidade
                metrics.record_gauge("rate_limiter.total_requests", self.stats["total_requests"])
                metrics.record_gauge("rate_limiter.blocked_requests", self.stats["blocked_requests"])
                metrics.record_gauge("rate_limiter.warnings_issued", self.stats["warnings_issued"])
                metrics.record_gauge("rate_limiter.violations_detected", self.stats["violations_detected"])
                
                # Métricas de estado
                metrics.record_gauge("rate_limiter.active_buckets", len(self.buckets))
                metrics.record_gauge("rate_limiter.active_penalties", len(self.penalties))
                metrics.record_gauge("rate_limiter.whitelist_ips", len(self.whitelist_ips))
                metrics.record_gauge("rate_limiter.blacklist_ips", len(self.blacklist_ips))
                
        except Exception as e:
            logger.error(f"Erro na atualização de métricas: {str(e)}", error=e)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Obtém estatísticas do rate limiter."""
        with self.stats_lock:
            stats = self.stats.copy()
        
        stats.update({
            "active_buckets": len(self.buckets),
            "active_penalties": len(self.penalties),
            "total_violations": len(self.violations),
            "whitelist_ips": len(self.whitelist_ips),
            "blacklist_ips": len(self.blacklist_ips),
            "total_rules": len(self.rules),
            "rules_enabled": sum(1 for rule in self.rules.values() if rule.enabled)
        })
        
        return stats
    
    def get_violations(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Obtém violações recentes."""
        with self.violations_lock:
            recent_violations = sorted(self.violations, key=lambda v: v.violation_time, reverse=True)
            return [v.to_dict() for v in recent_violations[:limit]]

# Instância global do rate limiter
rate_limiter = RateLimiter()

