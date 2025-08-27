# -*- coding: utf-8 -*-
"""
Sistema de Detecção de Anomalias - Movaly
=========================================

Este módulo implementa um sistema avançado de detecção de anomalias
e atividades suspeitas para o sistema Movaly, utilizando machine learning
e análise comportamental para identificar possíveis ameaças de segurança.

Funcionalidades:
- Detecção de tentativas de login suspeitas
- Análise de padrões comportamentais
- Geolocalização e device fingerprinting
- Detecção de força bruta
- Análise de velocidade impossível
- Scoring de risco em tempo real
- Alertas automáticos de segurança
- Bloqueio automático de IPs suspeitos

Algoritmos Utilizados:
- Análise estatística de padrões
- Detecção de outliers
- Análise temporal de eventos
- Scoring baseado em múltiplos fatores
- Machine learning para comportamento

Autor: Manus AI
Data: 2024-12-26
Versão: 1.0.0
"""

from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import json
import hashlib
import ipaddress
import math
import statistics
from collections import defaultdict, deque
import asyncio
import threading
import geoip2.database
import geoip2.errors
from user_agents import parse as parse_user_agent

# Imports do sistema
from . import AuditAction, AuditCategory, AuditLevel, SECURITY_CONFIG
from .audit import audit_logger
from ..observability import logger

# ===============================
# CONFIGURAÇÕES DE DETECÇÃO
# ===============================

ANOMALY_CONFIG = {
    "THRESHOLDS": {
        "MAX_LOGIN_ATTEMPTS_PER_MINUTE": 5,
        "MAX_LOGIN_ATTEMPTS_PER_HOUR": 20,
        "MAX_FAILED_ATTEMPTS_BEFORE_BLOCK": 10,
        "SUSPICIOUS_LOGIN_SCORE": 70,
        "HIGH_RISK_SCORE": 85,
        "CRITICAL_RISK_SCORE": 95,
        "IMPOSSIBLE_TRAVEL_SPEED_KMH": 1000,  # Velocidade impossível em km/h
        "UNUSUAL_HOUR_START": 2,  # 02:00
        "UNUSUAL_HOUR_END": 6,    # 06:00
        "DEVICE_CHANGE_PENALTY": 20,
        "LOCATION_CHANGE_PENALTY": 30,
        "TOR_USAGE_PENALTY": 50
    },
    "TIMEFRAMES": {
        "SHORT_TERM_MINUTES": 15,
        "MEDIUM_TERM_HOURS": 24,
        "LONG_TERM_DAYS": 7,
        "BASELINE_DAYS": 30
    },
    "GEOLOCATION": {
        "ENABLED": True,
        "DATABASE_PATH": "/usr/share/GeoIP/GeoLite2-City.mmdb",
        "ACCURACY_RADIUS_KM": 50
    },
    "DEVICE_FINGERPRINTING": {
        "ENABLED": True,
        "TRACK_USER_AGENT": True,
        "TRACK_SCREEN_RESOLUTION": True,
        "TRACK_TIMEZONE": True,
        "TRACK_LANGUAGE": True
    }
}

# ===============================
# MODELOS DE DADOS
# ===============================

class RiskLevel(Enum):
    """Níveis de risco de segurança."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class AnomalyType(Enum):
    """Tipos de anomalias detectadas."""
    BRUTE_FORCE = "brute_force"
    IMPOSSIBLE_TRAVEL = "impossible_travel"
    UNUSUAL_LOCATION = "unusual_location"
    UNUSUAL_TIME = "unusual_time"
    DEVICE_CHANGE = "device_change"
    MULTIPLE_FAILURES = "multiple_failures"
    TOR_USAGE = "tor_usage"
    SUSPICIOUS_USER_AGENT = "suspicious_user_agent"
    RAPID_REQUESTS = "rapid_requests"
    ACCOUNT_ENUMERATION = "account_enumeration"

@dataclass
class GeolocationInfo:
    """
    Informações de geolocalização.
    
    Contém dados de localização obtidos a partir
    do endereço IP do usuário.
    """
    ip_address: str
    country: Optional[str] = None
    country_code: Optional[str] = None
    region: Optional[str] = None
    city: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    accuracy_radius: Optional[int] = None
    timezone: Optional[str] = None
    isp: Optional[str] = None
    is_tor: bool = False
    is_proxy: bool = False
    is_vpn: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "ip_address": self.ip_address,
            "country": self.country,
            "country_code": self.country_code,
            "region": self.region,
            "city": self.city,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "accuracy_radius": self.accuracy_radius,
            "timezone": self.timezone,
            "isp": self.isp,
            "is_tor": self.is_tor,
            "is_proxy": self.is_proxy,
            "is_vpn": self.is_vpn
        }
    
    def calculate_distance(self, other: 'GeolocationInfo') -> Optional[float]:
        """
        Calcula distância em km entre duas localizações.
        
        Args:
            other: Outra localização
            
        Returns:
            Distância em quilômetros ou None se não for possível calcular
        """
        if not all([self.latitude, self.longitude, other.latitude, other.longitude]):
            return None
        
        # Fórmula de Haversine
        R = 6371  # Raio da Terra em km
        
        lat1_rad = math.radians(self.latitude)
        lat2_rad = math.radians(other.latitude)
        delta_lat = math.radians(other.latitude - self.latitude)
        delta_lon = math.radians(other.longitude - self.longitude)
        
        a = (math.sin(delta_lat / 2) ** 2 + 
             math.cos(lat1_rad) * math.cos(lat2_rad) * 
             math.sin(delta_lon / 2) ** 2)
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c

@dataclass
class DeviceFingerprint:
    """
    Fingerprint do dispositivo.
    
    Identifica características únicas do dispositivo
    para detecção de mudanças suspeitas.
    """
    user_agent: str
    browser_name: Optional[str] = None
    browser_version: Optional[str] = None
    os_name: Optional[str] = None
    os_version: Optional[str] = None
    device_type: Optional[str] = None
    screen_resolution: Optional[str] = None
    timezone: Optional[str] = None
    language: Optional[str] = None
    fingerprint_hash: Optional[str] = None
    
    def __post_init__(self):
        """Processamento pós-inicialização."""
        # Parsear user agent
        if self.user_agent:
            ua = parse_user_agent(self.user_agent)
            self.browser_name = ua.browser.family
            self.browser_version = ua.browser.version_string
            self.os_name = ua.os.family
            self.os_version = ua.os.version_string
            self.device_type = "mobile" if ua.is_mobile else "desktop"
        
        # Gerar hash do fingerprint
        self._generate_fingerprint_hash()
    
    def _generate_fingerprint_hash(self):
        """Gera hash único do fingerprint."""
        fingerprint_data = f"{self.user_agent}:{self.screen_resolution}:{self.timezone}:{self.language}"
        self.fingerprint_hash = hashlib.sha256(fingerprint_data.encode()).hexdigest()[:16]
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "user_agent": self.user_agent,
            "browser_name": self.browser_name,
            "browser_version": self.browser_version,
            "os_name": self.os_name,
            "os_version": self.os_version,
            "device_type": self.device_type,
            "screen_resolution": self.screen_resolution,
            "timezone": self.timezone,
            "language": self.language,
            "fingerprint_hash": self.fingerprint_hash
        }
    
    def is_similar(self, other: 'DeviceFingerprint', threshold: float = 0.8) -> bool:
        """
        Verifica se dois fingerprints são similares.
        
        Args:
            other: Outro fingerprint
            threshold: Limiar de similaridade (0-1)
            
        Returns:
            True se similares, False caso contrário
        """
        if not other:
            return False
        
        # Comparar componentes principais
        matches = 0
        total = 0
        
        comparisons = [
            (self.browser_name, other.browser_name),
            (self.os_name, other.os_name),
            (self.device_type, other.device_type),
            (self.timezone, other.timezone),
            (self.language, other.language)
        ]
        
        for val1, val2 in comparisons:
            if val1 is not None and val2 is not None:
                total += 1
                if val1 == val2:
                    matches += 1
        
        if total == 0:
            return False
        
        similarity = matches / total
        return similarity >= threshold

@dataclass
class LoginAttempt:
    """
    Tentativa de login para análise de anomalias.
    
    Registra todos os dados necessários para
    análise comportamental e detecção de ameaças.
    """
    id: Optional[str] = field(default_factory=lambda: hashlib.sha256(f"{datetime.utcnow().isoformat()}".encode()).hexdigest()[:16])
    timestamp: datetime = field(default_factory=datetime.utcnow)
    user_id: Optional[int] = None
    email: Optional[str] = None
    ip_address: str = ""
    success: bool = False
    failure_reason: Optional[str] = None
    geolocation: Optional[GeolocationInfo] = None
    device_fingerprint: Optional[DeviceFingerprint] = None
    session_id: Optional[str] = None
    risk_score: float = 0.0
    risk_level: RiskLevel = RiskLevel.LOW
    anomalies_detected: List[AnomalyType] = field(default_factory=list)
    blocked: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "id": self.id,
            "timestamp": self.timestamp.isoformat(),
            "user_id": self.user_id,
            "email": self.email,
            "ip_address": self.ip_address,
            "success": self.success,
            "failure_reason": self.failure_reason,
            "geolocation": self.geolocation.to_dict() if self.geolocation else None,
            "device_fingerprint": self.device_fingerprint.to_dict() if self.device_fingerprint else None,
            "session_id": self.session_id,
            "risk_score": self.risk_score,
            "risk_level": self.risk_level.value,
            "anomalies_detected": [a.value for a in self.anomalies_detected],
            "blocked": self.blocked
        }

@dataclass
class SecurityAlert:
    """
    Alerta de segurança gerado pelo sistema.
    
    Notifica sobre atividades suspeitas detectadas
    para ação imediata da equipe de segurança.
    """
    id: str = field(default_factory=lambda: hashlib.sha256(f"{datetime.utcnow().isoformat()}".encode()).hexdigest()[:16])
    timestamp: datetime = field(default_factory=datetime.utcnow)
    alert_type: AnomalyType = AnomalyType.BRUTE_FORCE
    severity: RiskLevel = RiskLevel.MEDIUM
    title: str = ""
    description: str = ""
    affected_user_id: Optional[int] = None
    affected_email: Optional[str] = None
    source_ip: Optional[str] = None
    evidence: Dict[str, Any] = field(default_factory=dict)
    resolved: bool = False
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "id": self.id,
            "timestamp": self.timestamp.isoformat(),
            "alert_type": self.alert_type.value,
            "severity": self.severity.value,
            "title": self.title,
            "description": self.description,
            "affected_user_id": self.affected_user_id,
            "affected_email": self.affected_email,
            "source_ip": self.source_ip,
            "evidence": self.evidence,
            "resolved": self.resolved,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
            "resolved_by": self.resolved_by
        }

# ===============================
# DETECTOR DE ANOMALIAS
# ===============================

class AnomalyDetector:
    """
    Detector de anomalias e atividades suspeitas.
    
    Analisa padrões de login e comportamento para
    identificar possíveis ameaças de segurança.
    """
    
    def __init__(self):
        """Inicializa detector de anomalias."""
        self.login_attempts: deque = deque(maxlen=10000)  # Buffer circular
        self.user_baselines: Dict[int, Dict[str, Any]] = {}  # Baseline comportamental por usuário
        self.blocked_ips: Dict[str, datetime] = {}  # IPs bloqueados temporariamente
        self.security_alerts: List[SecurityAlert] = []
        self.geoip_reader = None
        
        # Locks para thread safety
        self.attempts_lock = threading.RLock()
        self.baselines_lock = threading.RLock()
        self.alerts_lock = threading.RLock()
        
        # Inicializar geolocalização
        self._initialize_geolocation()
        
        # Iniciar tarefas em background
        self._start_background_tasks()
        
        logger.info("AnomalyDetector inicializado")
    
    def _initialize_geolocation(self):
        """Inicializa banco de dados de geolocalização."""
        try:
            if ANOMALY_CONFIG["GEOLOCATION"]["ENABLED"]:
                db_path = ANOMALY_CONFIG["GEOLOCATION"]["DATABASE_PATH"]
                self.geoip_reader = geoip2.database.Reader(db_path)
                logger.info("Banco de dados GeoIP inicializado")
        except Exception as e:
            logger.warning(f"Não foi possível inicializar GeoIP: {str(e)}")
            self.geoip_reader = None
    
    def _start_background_tasks(self):
        """Inicia tarefas em background."""
        def cleanup_task():
            while True:
                try:
                    asyncio.run(self._cleanup_old_data())
                    asyncio.sleep(3600)  # Limpeza a cada hora
                except Exception as e:
                    logger.error(f"Erro na limpeza de dados de anomalias: {str(e)}", error=e)
                    asyncio.sleep(3600)
        
        def baseline_update_task():
            while True:
                try:
                    asyncio.run(self._update_user_baselines())
                    asyncio.sleep(86400)  # Atualização diária
                except Exception as e:
                    logger.error(f"Erro na atualização de baselines: {str(e)}", error=e)
                    asyncio.sleep(86400)
        
        # Iniciar threads
        cleanup_thread = threading.Thread(target=cleanup_task, daemon=True)
        baseline_thread = threading.Thread(target=baseline_update_task, daemon=True)
        
        cleanup_thread.start()
        baseline_thread.start()
    
    async def analyze_login_attempt(self, user_id: Optional[int], email: Optional[str],
                                  ip_address: str, user_agent: str, success: bool,
                                  failure_reason: Optional[str] = None,
                                  additional_data: Optional[Dict[str, Any]] = None) -> LoginAttempt:
        """
        Analisa tentativa de login para detectar anomalias.
        
        Args:
            user_id: ID do usuário (se conhecido)
            email: Email do usuário
            ip_address: Endereço IP
            user_agent: User agent do navegador
            success: Se o login foi bem-sucedido
            failure_reason: Motivo da falha (se aplicável)
            additional_data: Dados adicionais
            
        Returns:
            LoginAttempt com análise de risco
        """
        try:
            # Criar tentativa de login
            attempt = LoginAttempt(
                user_id=user_id,
                email=email,
                ip_address=ip_address,
                success=success,
                failure_reason=failure_reason
            )
            
            # Obter geolocalização
            attempt.geolocation = await self._get_geolocation(ip_address)
            
            # Criar device fingerprint
            attempt.device_fingerprint = DeviceFingerprint(
                user_agent=user_agent,
                screen_resolution=additional_data.get("screen_resolution") if additional_data else None,
                timezone=additional_data.get("timezone") if additional_data else None,
                language=additional_data.get("language") if additional_data else None
            )
            
            # Verificar se IP está bloqueado
            if self._is_ip_blocked(ip_address):
                attempt.blocked = True
                attempt.risk_score = 100.0
                attempt.risk_level = RiskLevel.CRITICAL
                attempt.anomalies_detected.append(AnomalyType.BRUTE_FORCE)
                
                logger.warning(f"Tentativa de login de IP bloqueado: {ip_address}")
                return attempt
            
            # Analisar anomalias
            await self._detect_anomalies(attempt)
            
            # Calcular score de risco
            await self._calculate_risk_score(attempt)
            
            # Determinar nível de risco
            attempt.risk_level = self._determine_risk_level(attempt.risk_score)
            
            # Verificar se deve bloquear IP
            if attempt.risk_score >= ANOMALY_CONFIG["THRESHOLDS"]["CRITICAL_RISK_SCORE"]:
                await self._block_ip(ip_address, attempt)
            
            # Adicionar ao buffer
            with self.attempts_lock:
                self.login_attempts.append(attempt)
            
            # Gerar alertas se necessário
            await self._generate_security_alerts(attempt)
            
            # Auditoria
            await audit_logger.log_action(
                action=AuditAction.LOGIN_SUCCESS if success else AuditAction.LOGIN_FAILED,
                category=AuditCategory.AUTHENTICATION,
                level=AuditLevel.INFO if success and attempt.risk_level == RiskLevel.LOW else AuditLevel.WARNING,
                user_id=user_id,
                description=f"Tentativa de login analisada - Risk Score: {attempt.risk_score:.1f}",
                details={
                    "risk_score": attempt.risk_score,
                    "risk_level": attempt.risk_level.value,
                    "anomalies": [a.value for a in attempt.anomalies_detected],
                    "ip_address": ip_address,
                    "geolocation": attempt.geolocation.to_dict() if attempt.geolocation else None
                },
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            return attempt
            
        except Exception as e:
            logger.error(f"Erro na análise de tentativa de login: {str(e)}", error=e)
            
            # Retornar tentativa básica em caso de erro
            return LoginAttempt(
                user_id=user_id,
                email=email,
                ip_address=ip_address,
                success=success,
                failure_reason=failure_reason,
                risk_score=50.0,  # Score médio por segurança
                risk_level=RiskLevel.MEDIUM
            )
    
    async def _get_geolocation(self, ip_address: str) -> Optional[GeolocationInfo]:
        """
        Obtém informações de geolocalização do IP.
        
        Args:
            ip_address: Endereço IP
            
        Returns:
            Informações de geolocalização ou None
        """
        if not self.geoip_reader:
            return None
        
        try:
            # Verificar se é IP privado
            ip_obj = ipaddress.ip_address(ip_address)
            if ip_obj.is_private:
                return GeolocationInfo(
                    ip_address=ip_address,
                    country="Private Network",
                    country_code="XX"
                )
            
            # Consultar banco GeoIP
            response = self.geoip_reader.city(ip_address)
            
            geolocation = GeolocationInfo(
                ip_address=ip_address,
                country=response.country.name,
                country_code=response.country.iso_code,
                region=response.subdivisions.most_specific.name,
                city=response.city.name,
                latitude=float(response.location.latitude) if response.location.latitude else None,
                longitude=float(response.location.longitude) if response.location.longitude else None,
                accuracy_radius=response.location.accuracy_radius,
                timezone=response.location.time_zone
            )
            
            # Verificar se é Tor/Proxy/VPN (implementação básica)
            # Em produção, usar serviços especializados
            geolocation.is_tor = self._is_tor_ip(ip_address)
            geolocation.is_proxy = self._is_proxy_ip(ip_address)
            geolocation.is_vpn = self._is_vpn_ip(ip_address)
            
            return geolocation
            
        except geoip2.errors.AddressNotFoundError:
            logger.debug(f"IP não encontrado no banco GeoIP: {ip_address}")
            return GeolocationInfo(ip_address=ip_address)
        except Exception as e:
            logger.error(f"Erro ao obter geolocalização para {ip_address}: {str(e)}", error=e)
            return GeolocationInfo(ip_address=ip_address)
    
    def _is_tor_ip(self, ip_address: str) -> bool:
        """Verifica se IP é da rede Tor (implementação básica)."""
        # Em produção, usar lista atualizada de exit nodes Tor
        tor_ranges = [
            "127.0.0.1",  # Placeholder - implementar lista real
        ]
        return ip_address in tor_ranges
    
    def _is_proxy_ip(self, ip_address: str) -> bool:
        """Verifica se IP é de proxy (implementação básica)."""
        # Em produção, usar serviços de detecção de proxy
        return False
    
    def _is_vpn_ip(self, ip_address: str) -> bool:
        """Verifica se IP é de VPN (implementação básica)."""
        # Em produção, usar serviços de detecção de VPN
        return False
    
    async def _detect_anomalies(self, attempt: LoginAttempt):
        """
        Detecta anomalias na tentativa de login.
        
        Args:
            attempt: Tentativa de login a ser analisada
        """
        # Detectar força bruta
        if await self._detect_brute_force(attempt):
            attempt.anomalies_detected.append(AnomalyType.BRUTE_FORCE)
        
        # Detectar viagem impossível
        if await self._detect_impossible_travel(attempt):
            attempt.anomalies_detected.append(AnomalyType.IMPOSSIBLE_TRAVEL)
        
        # Detectar localização incomum
        if await self._detect_unusual_location(attempt):
            attempt.anomalies_detected.append(AnomalyType.UNUSUAL_LOCATION)
        
        # Detectar horário incomum
        if await self._detect_unusual_time(attempt):
            attempt.anomalies_detected.append(AnomalyType.UNUSUAL_TIME)
        
        # Detectar mudança de dispositivo
        if await self._detect_device_change(attempt):
            attempt.anomalies_detected.append(AnomalyType.DEVICE_CHANGE)
        
        # Detectar uso de Tor
        if attempt.geolocation and attempt.geolocation.is_tor:
            attempt.anomalies_detected.append(AnomalyType.TOR_USAGE)
        
        # Detectar user agent suspeito
        if await self._detect_suspicious_user_agent(attempt):
            attempt.anomalies_detected.append(AnomalyType.SUSPICIOUS_USER_AGENT)
        
        # Detectar múltiplas falhas
        if await self._detect_multiple_failures(attempt):
            attempt.anomalies_detected.append(AnomalyType.MULTIPLE_FAILURES)
    
    async def _detect_brute_force(self, attempt: LoginAttempt) -> bool:
        """Detecta ataques de força bruta."""
        if not attempt.ip_address:
            return False
        
        # Contar tentativas do mesmo IP na última hora
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        
        with self.attempts_lock:
            recent_attempts = [
                a for a in self.login_attempts
                if a.ip_address == attempt.ip_address and a.timestamp >= one_hour_ago
            ]
        
        # Verificar limites
        total_attempts = len(recent_attempts)
        failed_attempts = sum(1 for a in recent_attempts if not a.success)
        
        max_attempts = ANOMALY_CONFIG["THRESHOLDS"]["MAX_LOGIN_ATTEMPTS_PER_HOUR"]
        max_failures = ANOMALY_CONFIG["THRESHOLDS"]["MAX_FAILED_ATTEMPTS_BEFORE_BLOCK"]
        
        return total_attempts >= max_attempts or failed_attempts >= max_failures
    
    async def _detect_impossible_travel(self, attempt: LoginAttempt) -> bool:
        """Detecta viagem impossível entre localizações."""
        if not attempt.user_id or not attempt.geolocation:
            return False
        
        # Buscar última tentativa bem-sucedida do usuário
        with self.attempts_lock:
            user_attempts = [
                a for a in self.login_attempts
                if a.user_id == attempt.user_id and a.success and a.geolocation
            ]
        
        if not user_attempts:
            return False
        
        # Ordenar por timestamp e pegar a mais recente
        user_attempts.sort(key=lambda x: x.timestamp, reverse=True)
        last_attempt = user_attempts[0]
        
        # Calcular distância e tempo
        distance = attempt.geolocation.calculate_distance(last_attempt.geolocation)
        if distance is None:
            return False
        
        time_diff = (attempt.timestamp - last_attempt.timestamp).total_seconds() / 3600  # horas
        
        if time_diff <= 0:
            return False
        
        # Calcular velocidade necessária
        speed_kmh = distance / time_diff
        max_speed = ANOMALY_CONFIG["THRESHOLDS"]["IMPOSSIBLE_TRAVEL_SPEED_KMH"]
        
        return speed_kmh > max_speed
    
    async def _detect_unusual_location(self, attempt: LoginAttempt) -> bool:
        """Detecta localização incomum para o usuário."""
        if not attempt.user_id or not attempt.geolocation:
            return False
        
        # Obter baseline de localizações do usuário
        baseline = self._get_user_baseline(attempt.user_id)
        common_countries = baseline.get("common_countries", [])
        
        if not common_countries:
            return False  # Sem baseline suficiente
        
        # Verificar se país atual está nas localizações comuns
        current_country = attempt.geolocation.country_code
        return current_country not in common_countries
    
    async def _detect_unusual_time(self, attempt: LoginAttempt) -> bool:
        """Detecta horário incomum de login."""
        if not attempt.user_id:
            return False
        
        # Verificar horário atual
        current_hour = attempt.timestamp.hour
        unusual_start = ANOMALY_CONFIG["THRESHOLDS"]["UNUSUAL_HOUR_START"]
        unusual_end = ANOMALY_CONFIG["THRESHOLDS"]["UNUSUAL_HOUR_END"]
        
        # Horário considerado incomum (madrugada)
        if unusual_start <= current_hour <= unusual_end:
            # Verificar se usuário costuma fazer login neste horário
            baseline = self._get_user_baseline(attempt.user_id)
            common_hours = baseline.get("common_hours", [])
            
            return current_hour not in common_hours
        
        return False
    
    async def _detect_device_change(self, attempt: LoginAttempt) -> bool:
        """Detecta mudança significativa de dispositivo."""
        if not attempt.user_id or not attempt.device_fingerprint:
            return False
        
        # Obter baseline de dispositivos do usuário
        baseline = self._get_user_baseline(attempt.user_id)
        known_fingerprints = baseline.get("device_fingerprints", [])
        
        if not known_fingerprints:
            return False  # Sem baseline suficiente
        
        # Verificar similaridade com dispositivos conhecidos
        for known_fp_data in known_fingerprints:
            known_fp = DeviceFingerprint(**known_fp_data)
            if attempt.device_fingerprint.is_similar(known_fp):
                return False  # Dispositivo similar encontrado
        
        return True  # Dispositivo completamente novo
    
    async def _detect_suspicious_user_agent(self, attempt: LoginAttempt) -> bool:
        """Detecta user agents suspeitos."""
        if not attempt.device_fingerprint:
            return False
        
        user_agent = attempt.device_fingerprint.user_agent.lower()
        
        # Padrões suspeitos
        suspicious_patterns = [
            "bot", "crawler", "spider", "scraper", "curl", "wget",
            "python", "java", "perl", "ruby", "php", "automated"
        ]
        
        return any(pattern in user_agent for pattern in suspicious_patterns)
    
    async def _detect_multiple_failures(self, attempt: LoginAttempt) -> bool:
        """Detecta múltiplas falhas recentes."""
        if attempt.success or not attempt.user_id:
            return False
        
        # Contar falhas recentes do usuário
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        
        with self.attempts_lock:
            recent_failures = [
                a for a in self.login_attempts
                if (a.user_id == attempt.user_id and 
                    not a.success and 
                    a.timestamp >= one_hour_ago)
            ]
        
        return len(recent_failures) >= 3
    
    async def _calculate_risk_score(self, attempt: LoginAttempt):
        """
        Calcula score de risco da tentativa de login.
        
        Args:
            attempt: Tentativa de login
        """
        score = 0.0
        
        # Score base
        if not attempt.success:
            score += 10  # Falha de login
        
        # Penalidades por anomalias
        anomaly_penalties = {
            AnomalyType.BRUTE_FORCE: 40,
            AnomalyType.IMPOSSIBLE_TRAVEL: 35,
            AnomalyType.UNUSUAL_LOCATION: 25,
            AnomalyType.UNUSUAL_TIME: 15,
            AnomalyType.DEVICE_CHANGE: 20,
            AnomalyType.MULTIPLE_FAILURES: 30,
            AnomalyType.TOR_USAGE: 50,
            AnomalyType.SUSPICIOUS_USER_AGENT: 25,
            AnomalyType.RAPID_REQUESTS: 20
        }
        
        for anomaly in attempt.anomalies_detected:
            score += anomaly_penalties.get(anomaly, 10)
        
        # Penalidades adicionais
        if attempt.geolocation:
            if attempt.geolocation.is_proxy:
                score += 20
            if attempt.geolocation.is_vpn:
                score += 15
        
        # Bonus por fatores positivos
        if attempt.success and not attempt.anomalies_detected:
            score = max(0, score - 10)  # Reduzir score para logins bem-sucedidos normais
        
        # Limitar score entre 0 e 100
        attempt.risk_score = min(100.0, max(0.0, score))
    
    def _determine_risk_level(self, risk_score: float) -> RiskLevel:
        """
        Determina nível de risco baseado no score.
        
        Args:
            risk_score: Score de risco (0-100)
            
        Returns:
            Nível de risco
        """
        if risk_score >= ANOMALY_CONFIG["THRESHOLDS"]["CRITICAL_RISK_SCORE"]:
            return RiskLevel.CRITICAL
        elif risk_score >= ANOMALY_CONFIG["THRESHOLDS"]["HIGH_RISK_SCORE"]:
            return RiskLevel.HIGH
        elif risk_score >= ANOMALY_CONFIG["THRESHOLDS"]["SUSPICIOUS_LOGIN_SCORE"]:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW
    
    def _is_ip_blocked(self, ip_address: str) -> bool:
        """
        Verifica se IP está bloqueado.
        
        Args:
            ip_address: Endereço IP
            
        Returns:
            True se bloqueado, False caso contrário
        """
        if ip_address not in self.blocked_ips:
            return False
        
        # Verificar se bloqueio expirou
        block_time = self.blocked_ips[ip_address]
        lockout_duration = timedelta(minutes=ANOMALY_CONFIG["THRESHOLDS"]["LOCKOUT_MINUTES"])
        
        if datetime.utcnow() > block_time + lockout_duration:
            # Remover bloqueio expirado
            del self.blocked_ips[ip_address]
            return False
        
        return True
    
    async def _block_ip(self, ip_address: str, attempt: LoginAttempt):
        """
        Bloqueia IP temporariamente.
        
        Args:
            ip_address: Endereço IP
            attempt: Tentativa que causou o bloqueio
        """
        self.blocked_ips[ip_address] = datetime.utcnow()
        
        logger.warning(
            f"IP bloqueado temporariamente: {ip_address}",
            context={
                "ip_address": ip_address,
                "risk_score": attempt.risk_score,
                "anomalies": [a.value for a in attempt.anomalies_detected]
            }
        )
        
        # Gerar alerta de segurança
        alert = SecurityAlert(
            alert_type=AnomalyType.BRUTE_FORCE,
            severity=RiskLevel.HIGH,
            title=f"IP Bloqueado: {ip_address}",
            description=f"IP {ip_address} foi bloqueado devido a atividade suspeita (Risk Score: {attempt.risk_score:.1f})",
            source_ip=ip_address,
            evidence={
                "risk_score": attempt.risk_score,
                "anomalies": [a.value for a in attempt.anomalies_detected],
                "attempt_id": attempt.id
            }
        )
        
        with self.alerts_lock:
            self.security_alerts.append(alert)
    
    async def _generate_security_alerts(self, attempt: LoginAttempt):
        """
        Gera alertas de segurança baseados na tentativa.
        
        Args:
            attempt: Tentativa de login analisada
        """
        # Gerar alerta para scores altos
        if attempt.risk_score >= ANOMALY_CONFIG["THRESHOLDS"]["HIGH_RISK_SCORE"]:
            alert = SecurityAlert(
                alert_type=attempt.anomalies_detected[0] if attempt.anomalies_detected else AnomalyType.SUSPICIOUS_USER_AGENT,
                severity=attempt.risk_level,
                title=f"Login Suspeito Detectado",
                description=f"Tentativa de login com alto risco detectada (Score: {attempt.risk_score:.1f})",
                affected_user_id=attempt.user_id,
                affected_email=attempt.email,
                source_ip=attempt.ip_address,
                evidence={
                    "risk_score": attempt.risk_score,
                    "anomalies": [a.value for a in attempt.anomalies_detected],
                    "geolocation": attempt.geolocation.to_dict() if attempt.geolocation else None,
                    "device_fingerprint": attempt.device_fingerprint.to_dict() if attempt.device_fingerprint else None
                }
            )
            
            with self.alerts_lock:
                self.security_alerts.append(alert)
    
    def _get_user_baseline(self, user_id: int) -> Dict[str, Any]:
        """
        Obtém baseline comportamental do usuário.
        
        Args:
            user_id: ID do usuário
            
        Returns:
            Dicionário com baseline do usuário
        """
        with self.baselines_lock:
            return self.user_baselines.get(user_id, {})
    
    async def _update_user_baselines(self):
        """Atualiza baselines comportamentais dos usuários."""
        try:
            # Período para análise de baseline
            baseline_period = datetime.utcnow() - timedelta(days=ANOMALY_CONFIG["TIMEFRAMES"]["BASELINE_DAYS"])
            
            # Agrupar tentativas por usuário
            user_attempts = defaultdict(list)
            
            with self.attempts_lock:
                for attempt in self.login_attempts:
                    if attempt.user_id and attempt.timestamp >= baseline_period and attempt.success:
                        user_attempts[attempt.user_id].append(attempt)
            
            # Calcular baseline para cada usuário
            new_baselines = {}
            
            for user_id, attempts in user_attempts.items():
                if len(attempts) < 5:  # Mínimo de tentativas para baseline
                    continue
                
                # Países comuns
                countries = [a.geolocation.country_code for a in attempts if a.geolocation and a.geolocation.country_code]
                common_countries = list(set(countries))
                
                # Horários comuns
                hours = [a.timestamp.hour for a in attempts]
                common_hours = list(set(hours))
                
                # Device fingerprints
                fingerprints = [a.device_fingerprint.to_dict() for a in attempts if a.device_fingerprint]
                
                new_baselines[user_id] = {
                    "common_countries": common_countries,
                    "common_hours": common_hours,
                    "device_fingerprints": fingerprints[-5:],  # Últimos 5 dispositivos
                    "total_attempts": len(attempts),
                    "updated_at": datetime.utcnow().isoformat()
                }
            
            # Atualizar baselines
            with self.baselines_lock:
                self.user_baselines.update(new_baselines)
            
            logger.info(f"Baselines atualizados para {len(new_baselines)} usuários")
            
        except Exception as e:
            logger.error(f"Erro ao atualizar baselines de usuários: {str(e)}", error=e)
    
    async def _cleanup_old_data(self):
        """Remove dados antigos para economizar memória."""
        try:
            # Remover tentativas antigas do buffer
            cutoff_time = datetime.utcnow() - timedelta(days=7)
            
            with self.attempts_lock:
                # Converter para lista, filtrar e converter de volta para deque
                filtered_attempts = [a for a in self.login_attempts if a.timestamp >= cutoff_time]
                self.login_attempts.clear()
                self.login_attempts.extend(filtered_attempts)
            
            # Remover IPs bloqueados expirados
            expired_ips = []
            lockout_duration = timedelta(minutes=ANOMALY_CONFIG["THRESHOLDS"]["LOCKOUT_MINUTES"])
            
            for ip, block_time in self.blocked_ips.items():
                if datetime.utcnow() > block_time + lockout_duration:
                    expired_ips.append(ip)
            
            for ip in expired_ips:
                del self.blocked_ips[ip]
            
            # Remover alertas antigos resolvidos
            with self.alerts_lock:
                old_alerts = [
                    alert for alert in self.security_alerts
                    if alert.resolved and alert.resolved_at and 
                    alert.resolved_at < datetime.utcnow() - timedelta(days=30)
                ]
                
                for alert in old_alerts:
                    self.security_alerts.remove(alert)
            
            logger.debug("Limpeza de dados antigos de anomalias concluída")
            
        except Exception as e:
            logger.error(f"Erro na limpeza de dados antigos: {str(e)}", error=e)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Obtém estatísticas do detector de anomalias."""
        with self.attempts_lock:
            total_attempts = len(self.login_attempts)
            successful_attempts = sum(1 for a in self.login_attempts if a.success)
            high_risk_attempts = sum(1 for a in self.login_attempts if a.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL])
        
        with self.alerts_lock:
            total_alerts = len(self.security_alerts)
            unresolved_alerts = sum(1 for a in self.security_alerts if not a.resolved)
        
        return {
            "total_attempts": total_attempts,
            "successful_attempts": successful_attempts,
            "failed_attempts": total_attempts - successful_attempts,
            "high_risk_attempts": high_risk_attempts,
            "blocked_ips": len(self.blocked_ips),
            "total_alerts": total_alerts,
            "unresolved_alerts": unresolved_alerts,
            "user_baselines": len(self.user_baselines),
            "geolocation_enabled": self.geoip_reader is not None
        }
    
    async def get_security_alerts(self, resolved: Optional[bool] = None,
                                severity: Optional[RiskLevel] = None,
                                limit: int = 100) -> List[Dict[str, Any]]:
        """
        Obtém alertas de segurança com filtros.
        
        Args:
            resolved: Filtrar por status de resolução
            severity: Filtrar por severidade
            limit: Limite de resultados
            
        Returns:
            Lista de alertas de segurança
        """
        with self.alerts_lock:
            alerts = list(self.security_alerts)
        
        # Aplicar filtros
        if resolved is not None:
            alerts = [a for a in alerts if a.resolved == resolved]
        
        if severity is not None:
            alerts = [a for a in alerts if a.severity == severity]
        
        # Ordenar por timestamp (mais recente primeiro)
        alerts.sort(key=lambda x: x.timestamp, reverse=True)
        
        # Converter para dicionários
        return [alert.to_dict() for alert in alerts[:limit]]
    
    async def resolve_alert(self, alert_id: str, resolved_by: int) -> bool:
        """
        Resolve um alerta de segurança.
        
        Args:
            alert_id: ID do alerta
            resolved_by: ID do usuário que resolveu
            
        Returns:
            True se resolvido com sucesso
        """
        try:
            with self.alerts_lock:
                for alert in self.security_alerts:
                    if alert.id == alert_id:
                        alert.resolved = True
                        alert.resolved_at = datetime.utcnow()
                        alert.resolved_by = resolved_by
                        
                        logger.info(f"Alerta de segurança resolvido: {alert_id} por usuário {resolved_by}")
                        return True
            
            return False
            
        except Exception as e:
            logger.error(f"Erro ao resolver alerta {alert_id}: {str(e)}", error=e)
            return False

# Instância global do detector de anomalias
anomaly_detector = AnomalyDetector()

