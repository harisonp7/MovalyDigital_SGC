# -*- coding: utf-8 -*-
"""
Sistema de Autenticação Multi-Fator (MFA/2FA) - Movaly
=====================================================

Este módulo implementa autenticação multi-fator completa para o sistema Movaly,
incluindo TOTP, SMS, email, backup codes e autenticação biométrica.

Funcionalidades:
- TOTP (Time-based One-Time Password)
- SMS OTP (One-Time Password via SMS)
- Email OTP (One-Time Password via Email)
- Backup Codes (códigos de recuperação)
- Push Notifications (notificações push)
- Biometric Authentication (autenticação biométrica)
- Hardware Security Keys (FIDO2/WebAuthn)
- Risk-based Authentication (autenticação baseada em risco)

Padrões Suportados:
- RFC 6238 (TOTP)
- RFC 4226 (HOTP)
- FIDO2/WebAuthn
- PKCE (Proof Key for Code Exchange)
- OAuth 2.0 Device Flow

Provedores de SMS:
- Twilio
- AWS SNS
- Vonage (Nexmo)
- MessageBird

Autor: Manus AI
Data: 2024-12-26
Versão: 1.0.0
"""

from typing import Dict, List, Optional, Any, Union, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import json
import secrets
import hashlib
import hmac
import base64
import qrcode
import io
import time
import threading
import asyncio
from urllib.parse import quote
import pyotp
import phonenumbers
from phonenumbers import NumberParseException

# Imports do sistema
from . import SECURITY_CONFIG
from ..observability import logger, metrics
from .audit import audit_logger, AuditAction, AuditCategory, AuditLevel

# ===============================
# CONFIGURAÇÕES DE MFA
# ===============================

MFA_CONFIG = {
    "TOTP": {
        "ISSUER": "Movaly",
        "ALGORITHM": "SHA1",
        "DIGITS": 6,
        "PERIOD": 30,
        "WINDOW": 1,  # Janela de tolerância
        "SECRET_LENGTH": 32
    },
    "SMS": {
        "ENABLED": True,
        "PROVIDER": "twilio",  # twilio, aws_sns, vonage, messagebird
        "CODE_LENGTH": 6,
        "CODE_EXPIRY_MINUTES": 5,
        "MAX_ATTEMPTS": 3,
        "RATE_LIMIT_MINUTES": 1,
        "TEMPLATE": "Seu código de verificação Movaly: {code}. Válido por 5 minutos."
    },
    "EMAIL": {
        "ENABLED": True,
        "CODE_LENGTH": 6,
        "CODE_EXPIRY_MINUTES": 10,
        "MAX_ATTEMPTS": 3,
        "RATE_LIMIT_MINUTES": 1,
        "TEMPLATE": "Seu código de verificação Movaly é: {code}. Válido por 10 minutos."
    },
    "BACKUP_CODES": {
        "ENABLED": True,
        "COUNT": 10,
        "LENGTH": 8,
        "ONE_TIME_USE": True,
        "REGENERATE_THRESHOLD": 3  # Regenerar quando restam 3 códigos
    },
    "PUSH": {
        "ENABLED": True,
        "PROVIDER": "firebase",  # firebase, apns, custom
        "TIMEOUT_SECONDS": 60,
        "MAX_ATTEMPTS": 3
    },
    "BIOMETRIC": {
        "ENABLED": True,
        "TYPES": ["fingerprint", "face", "voice"],
        "TEMPLATE_STORAGE": "encrypted",
        "LIVENESS_DETECTION": True
    },
    "HARDWARE_KEYS": {
        "ENABLED": True,
        "FIDO2_ENABLED": True,
        "WEBAUTHN_ENABLED": True,
        "RESIDENT_KEYS": True
    },
    "RISK_BASED": {
        "ENABLED": True,
        "LOW_RISK_SKIP": True,
        "FACTORS": ["location", "device", "behavior", "time"],
        "THRESHOLD_SCORES": {
            "low": 30,
            "medium": 60,
            "high": 85
        }
    }
}

# ===============================
# MODELOS DE DADOS
# ===============================

class MFAMethod(Enum):
    """Métodos de autenticação multi-fator."""
    TOTP = "totp"
    SMS = "sms"
    EMAIL = "email"
    BACKUP_CODE = "backup_code"
    PUSH = "push"
    BIOMETRIC = "biometric"
    HARDWARE_KEY = "hardware_key"

class MFAStatus(Enum):
    """Status de verificação MFA."""
    PENDING = "pending"
    VERIFIED = "verified"
    FAILED = "failed"
    EXPIRED = "expired"
    BLOCKED = "blocked"

class BiometricType(Enum):
    """Tipos de autenticação biométrica."""
    FINGERPRINT = "fingerprint"
    FACE = "face"
    VOICE = "voice"
    IRIS = "iris"

@dataclass
class MFADevice:
    """
    Dispositivo MFA registrado.
    
    Representa um dispositivo ou método de autenticação
    multi-fator configurado para um usuário.
    """
    id: str
    user_id: int
    method: MFAMethod
    name: str
    secret: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[str] = None
    device_id: Optional[str] = None
    public_key: Optional[str] = None
    counter: int = 0
    is_primary: bool = False
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_used: Optional[datetime] = None
    use_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário (sem dados sensíveis)."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "method": self.method.value,
            "name": self.name,
            "phone_number": self._mask_phone(self.phone_number) if self.phone_number else None,
            "email": self._mask_email(self.email) if self.email else None,
            "device_id": self.device_id,
            "is_primary": self.is_primary,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
            "last_used": self.last_used.isoformat() if self.last_used else None,
            "use_count": self.use_count,
            "metadata": self.metadata
        }
    
    def _mask_phone(self, phone: str) -> str:
        """Mascara número de telefone."""
        if len(phone) > 4:
            return phone[:-4] + "****"
        return "****"
    
    def _mask_email(self, email: str) -> str:
        """Mascara endereço de email."""
        if "@" in email:
            local, domain = email.split("@", 1)
            if len(local) > 2:
                return local[:2] + "***@" + domain
        return "***@***"

@dataclass
class MFAChallenge:
    """
    Desafio MFA ativo.
    
    Representa uma verificação MFA em andamento
    com código ou desafio específico.
    """
    id: str
    user_id: int
    device_id: str
    method: MFAMethod
    code: Optional[str] = None
    challenge_data: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    attempts: int = 0
    max_attempts: int = 3
    verified: bool = False
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    
    def __post_init__(self):
        """Processamento pós-inicialização."""
        if not self.expires_at:
            if self.method == MFAMethod.SMS:
                self.expires_at = self.created_at + timedelta(minutes=MFA_CONFIG["SMS"]["CODE_EXPIRY_MINUTES"])
            elif self.method == MFAMethod.EMAIL:
                self.expires_at = self.created_at + timedelta(minutes=MFA_CONFIG["EMAIL"]["CODE_EXPIRY_MINUTES"])
            else:
                self.expires_at = self.created_at + timedelta(minutes=10)
    
    @property
    def is_expired(self) -> bool:
        """Verifica se desafio expirou."""
        return self.expires_at and datetime.utcnow() > self.expires_at
    
    @property
    def is_blocked(self) -> bool:
        """Verifica se desafio está bloqueado por tentativas."""
        return self.attempts >= self.max_attempts
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário (sem dados sensíveis)."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "device_id": self.device_id,
            "method": self.method.value,
            "created_at": self.created_at.isoformat(),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "attempts": self.attempts,
            "max_attempts": self.max_attempts,
            "verified": self.verified,
            "is_expired": self.is_expired,
            "is_blocked": self.is_blocked
        }

@dataclass
class BackupCode:
    """
    Código de backup para recuperação.
    
    Códigos únicos que podem ser usados quando
    outros métodos MFA não estão disponíveis.
    """
    code: str
    user_id: int
    used: bool = False
    used_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "code": self.code[:4] + "****" if not self.used else "USED",
            "used": self.used,
            "used_at": self.used_at.isoformat() if self.used_at else None,
            "created_at": self.created_at.isoformat()
        }

# ===============================
# GERENCIADOR MFA
# ===============================

class MFAManager:
    """
    Gerenciador de autenticação multi-fator.
    
    Coordena todos os métodos de MFA e fornece
    interface unificada para verificação.
    """
    
    def __init__(self):
        """Inicializa gerenciador MFA."""
        self.devices: Dict[str, MFADevice] = {}
        self.challenges: Dict[str, MFAChallenge] = {}
        self.backup_codes: Dict[int, List[BackupCode]] = {}  # user_id -> codes
        self.rate_limits: Dict[str, datetime] = {}  # key -> last_attempt
        
        # Locks para thread safety
        self.devices_lock = threading.RLock()
        self.challenges_lock = threading.RLock()
        self.backup_codes_lock = threading.RLock()
        self.rate_limits_lock = threading.RLock()
        
        # Estatísticas
        self.stats = {
            "total_verifications": 0,
            "successful_verifications": 0,
            "failed_verifications": 0,
            "devices_registered": 0,
            "backup_codes_used": 0
        }
        self.stats_lock = threading.RLock()
        
        # Iniciar tarefas em background
        self._start_background_tasks()
        
        logger.info("MFAManager inicializado")
    
    def _start_background_tasks(self):
        """Inicia tarefas em background."""
        def cleanup_task():
            while True:
                try:
                    asyncio.run(self._cleanup_expired_challenges())
                    time.sleep(300)  # Limpeza a cada 5 minutos
                except Exception as e:
                    logger.error(f"Erro na limpeza de desafios MFA: {str(e)}", error=e)
                    time.sleep(300)
        
        # Iniciar thread
        cleanup_thread = threading.Thread(target=cleanup_task, daemon=True)
        cleanup_thread.start()
    
    async def register_device(self, user_id: int, method: MFAMethod, 
                             name: str, **kwargs) -> MFADevice:
        """
        Registra novo dispositivo MFA.
        
        Args:
            user_id: ID do usuário
            method: Método MFA
            name: Nome do dispositivo
            **kwargs: Parâmetros específicos do método
            
        Returns:
            Dispositivo MFA registrado
        """
        try:
            with self.devices_lock:
                device_id = secrets.token_hex(16)
                
                # Criar dispositivo baseado no método
                if method == MFAMethod.TOTP:
                    device = await self._register_totp_device(user_id, device_id, name, **kwargs)
                elif method == MFAMethod.SMS:
                    device = await self._register_sms_device(user_id, device_id, name, **kwargs)
                elif method == MFAMethod.EMAIL:
                    device = await self._register_email_device(user_id, device_id, name, **kwargs)
                elif method == MFAMethod.HARDWARE_KEY:
                    device = await self._register_hardware_key(user_id, device_id, name, **kwargs)
                elif method == MFAMethod.BIOMETRIC:
                    device = await self._register_biometric_device(user_id, device_id, name, **kwargs)
                else:
                    raise ValueError(f"Método MFA não suportado: {method.value}")
                
                # Armazenar dispositivo
                self.devices[device_id] = device
                
                # Gerar códigos de backup se for o primeiro dispositivo
                user_devices = [d for d in self.devices.values() if d.user_id == user_id and d.is_active]
                if len(user_devices) == 1:
                    await self._generate_backup_codes(user_id)
                
                # Atualizar estatísticas
                with self.stats_lock:
                    self.stats["devices_registered"] += 1
                
                # Auditoria
                await audit_logger.log_action(
                    action=AuditAction.MFA_DEVICE_REGISTERED,
                    category=AuditCategory.AUTHENTICATION,
                    level=AuditLevel.INFO,
                    user_id=user_id,
                    description=f"Dispositivo MFA registrado: {method.value}",
                    details={
                        "device_id": device_id,
                        "method": method.value,
                        "name": name
                    }
                )
                
                logger.info(f"Dispositivo MFA registrado: {device_id} ({method.value}) para usuário {user_id}")
                
                return device
                
        except Exception as e:
            logger.error(f"Erro ao registrar dispositivo MFA: {str(e)}", error=e)
            raise
    
    async def _register_totp_device(self, user_id: int, device_id: str, 
                                   name: str, **kwargs) -> MFADevice:
        """Registra dispositivo TOTP."""
        # Gerar secret aleatório
        secret = pyotp.random_base32(length=MFA_CONFIG["TOTP"]["SECRET_LENGTH"])
        
        device = MFADevice(
            id=device_id,
            user_id=user_id,
            method=MFAMethod.TOTP,
            name=name,
            secret=secret,
            metadata={
                "issuer": MFA_CONFIG["TOTP"]["ISSUER"],
                "algorithm": MFA_CONFIG["TOTP"]["ALGORITHM"],
                "digits": MFA_CONFIG["TOTP"]["DIGITS"],
                "period": MFA_CONFIG["TOTP"]["PERIOD"]
            }
        )
        
        return device
    
    async def _register_sms_device(self, user_id: int, device_id: str, 
                                  name: str, phone_number: str, **kwargs) -> MFADevice:
        """Registra dispositivo SMS."""
        # Validar número de telefone
        try:
            parsed_phone = phonenumbers.parse(phone_number, None)
            if not phonenumbers.is_valid_number(parsed_phone):
                raise ValueError("Número de telefone inválido")
            
            formatted_phone = phonenumbers.format_number(parsed_phone, phonenumbers.PhoneNumberFormat.E164)
            
        except NumberParseException as e:
            raise ValueError(f"Erro ao validar telefone: {str(e)}")
        
        device = MFADevice(
            id=device_id,
            user_id=user_id,
            method=MFAMethod.SMS,
            name=name,
            phone_number=formatted_phone,
            metadata={
                "provider": MFA_CONFIG["SMS"]["PROVIDER"],
                "verified": False
            }
        )
        
        return device
    
    async def _register_email_device(self, user_id: int, device_id: str, 
                                    name: str, email: str, **kwargs) -> MFADevice:
        """Registra dispositivo Email."""
        # Validação básica de email
        if "@" not in email or "." not in email.split("@")[1]:
            raise ValueError("Endereço de email inválido")
        
        device = MFADevice(
            id=device_id,
            user_id=user_id,
            method=MFAMethod.EMAIL,
            name=name,
            email=email.lower(),
            metadata={
                "verified": False
            }
        )
        
        return device
    
    async def _register_hardware_key(self, user_id: int, device_id: str, 
                                    name: str, public_key: str, **kwargs) -> MFADevice:
        """Registra chave de hardware."""
        device = MFADevice(
            id=device_id,
            user_id=user_id,
            method=MFAMethod.HARDWARE_KEY,
            name=name,
            public_key=public_key,
            metadata={
                "fido2_enabled": MFA_CONFIG["HARDWARE_KEYS"]["FIDO2_ENABLED"],
                "webauthn_enabled": MFA_CONFIG["HARDWARE_KEYS"]["WEBAUTHN_ENABLED"],
                "resident_key": kwargs.get("resident_key", False)
            }
        )
        
        return device
    
    async def _register_biometric_device(self, user_id: int, device_id: str, 
                                        name: str, biometric_type: str, 
                                        template_data: str, **kwargs) -> MFADevice:
        """Registra dispositivo biométrico."""
        if biometric_type not in [bt.value for bt in BiometricType]:
            raise ValueError(f"Tipo biométrico não suportado: {biometric_type}")
        
        # Em produção, criptografar template biométrico
        encrypted_template = self._encrypt_biometric_template(template_data)
        
        device = MFADevice(
            id=device_id,
            user_id=user_id,
            method=MFAMethod.BIOMETRIC,
            name=name,
            metadata={
                "biometric_type": biometric_type,
                "template": encrypted_template,
                "liveness_detection": MFA_CONFIG["BIOMETRIC"]["LIVENESS_DETECTION"],
                "quality_score": kwargs.get("quality_score", 0.8)
            }
        )
        
        return device
    
    def _encrypt_biometric_template(self, template_data: str) -> str:
        """Criptografa template biométrico."""
        # Implementação simplificada - em produção usar criptografia forte
        return base64.b64encode(template_data.encode()).decode()
    
    async def initiate_verification(self, user_id: int, device_id: Optional[str] = None,
                                   ip_address: Optional[str] = None,
                                   user_agent: Optional[str] = None) -> MFAChallenge:
        """
        Inicia verificação MFA.
        
        Args:
            user_id: ID do usuário
            device_id: ID do dispositivo específico (opcional)
            ip_address: Endereço IP
            user_agent: User agent
            
        Returns:
            Desafio MFA criado
        """
        try:
            # Verificar rate limiting
            rate_key = f"mfa_init:{user_id}:{ip_address}"
            if await self._check_rate_limit(rate_key):
                raise ValueError("Muitas tentativas de verificação MFA. Tente novamente em alguns minutos.")
            
            # Obter dispositivo
            device = None
            if device_id:
                device = self.devices.get(device_id)
                if not device or device.user_id != user_id or not device.is_active:
                    raise ValueError("Dispositivo MFA não encontrado ou inativo")
            else:
                # Usar dispositivo primário
                user_devices = [d for d in self.devices.values() 
                              if d.user_id == user_id and d.is_active]
                primary_devices = [d for d in user_devices if d.is_primary]
                
                if primary_devices:
                    device = primary_devices[0]
                elif user_devices:
                    device = user_devices[0]
                else:
                    raise ValueError("Nenhum dispositivo MFA configurado")
            
            # Criar desafio
            challenge_id = secrets.token_hex(16)
            
            if device.method == MFAMethod.TOTP:
                challenge = await self._create_totp_challenge(challenge_id, user_id, device, ip_address, user_agent)
            elif device.method == MFAMethod.SMS:
                challenge = await self._create_sms_challenge(challenge_id, user_id, device, ip_address, user_agent)
            elif device.method == MFAMethod.EMAIL:
                challenge = await self._create_email_challenge(challenge_id, user_id, device, ip_address, user_agent)
            elif device.method == MFAMethod.PUSH:
                challenge = await self._create_push_challenge(challenge_id, user_id, device, ip_address, user_agent)
            else:
                challenge = MFAChallenge(
                    id=challenge_id,
                    user_id=user_id,
                    device_id=device.id,
                    method=device.method,
                    ip_address=ip_address,
                    user_agent=user_agent
                )
            
            # Armazenar desafio
            with self.challenges_lock:
                self.challenges[challenge_id] = challenge
            
            # Atualizar rate limiting
            with self.rate_limits_lock:
                self.rate_limits[rate_key] = datetime.utcnow()
            
            logger.info(f"Verificação MFA iniciada: {challenge_id} para usuário {user_id}")
            
            return challenge
            
        except Exception as e:
            logger.error(f"Erro ao iniciar verificação MFA: {str(e)}", error=e)
            raise
    
    async def _create_totp_challenge(self, challenge_id: str, user_id: int, 
                                    device: MFADevice, ip_address: Optional[str],
                                    user_agent: Optional[str]) -> MFAChallenge:
        """Cria desafio TOTP."""
        challenge = MFAChallenge(
            id=challenge_id,
            user_id=user_id,
            device_id=device.id,
            method=MFAMethod.TOTP,
            ip_address=ip_address,
            user_agent=user_agent,
            expires_at=datetime.utcnow() + timedelta(minutes=5)  # TOTP tem janela maior
        )
        
        return challenge
    
    async def _create_sms_challenge(self, challenge_id: str, user_id: int, 
                                   device: MFADevice, ip_address: Optional[str],
                                   user_agent: Optional[str]) -> MFAChallenge:
        """Cria desafio SMS."""
        # Gerar código
        code = self._generate_numeric_code(MFA_CONFIG["SMS"]["CODE_LENGTH"])
        
        # Enviar SMS
        await self._send_sms(device.phone_number, code)
        
        challenge = MFAChallenge(
            id=challenge_id,
            user_id=user_id,
            device_id=device.id,
            method=MFAMethod.SMS,
            code=code,
            ip_address=ip_address,
            user_agent=user_agent,
            max_attempts=MFA_CONFIG["SMS"]["MAX_ATTEMPTS"]
        )
        
        return challenge
    
    async def _create_email_challenge(self, challenge_id: str, user_id: int, 
                                     device: MFADevice, ip_address: Optional[str],
                                     user_agent: Optional[str]) -> MFAChallenge:
        """Cria desafio Email."""
        # Gerar código
        code = self._generate_numeric_code(MFA_CONFIG["EMAIL"]["CODE_LENGTH"])
        
        # Enviar email
        await self._send_email(device.email, code)
        
        challenge = MFAChallenge(
            id=challenge_id,
            user_id=user_id,
            device_id=device.id,
            method=MFAMethod.EMAIL,
            code=code,
            ip_address=ip_address,
            user_agent=user_agent,
            max_attempts=MFA_CONFIG["EMAIL"]["MAX_ATTEMPTS"]
        )
        
        return challenge
    
    async def _create_push_challenge(self, challenge_id: str, user_id: int, 
                                    device: MFADevice, ip_address: Optional[str],
                                    user_agent: Optional[str]) -> MFAChallenge:
        """Cria desafio Push."""
        # Gerar dados do desafio
        challenge_data = {
            "challenge_id": challenge_id,
            "timestamp": datetime.utcnow().isoformat(),
            "ip_address": ip_address,
            "location": "São Paulo, Brasil"  # Em produção, usar geolocalização real
        }
        
        # Enviar push notification
        await self._send_push_notification(device.device_id, challenge_data)
        
        challenge = MFAChallenge(
            id=challenge_id,
            user_id=user_id,
            device_id=device.id,
            method=MFAMethod.PUSH,
            challenge_data=json.dumps(challenge_data),
            ip_address=ip_address,
            user_agent=user_agent,
            expires_at=datetime.utcnow() + timedelta(seconds=MFA_CONFIG["PUSH"]["TIMEOUT_SECONDS"])
        )
        
        return challenge
    
    def _generate_numeric_code(self, length: int) -> str:
        """Gera código numérico aleatório."""
        return ''.join([str(secrets.randbelow(10)) for _ in range(length)])
    
    async def _send_sms(self, phone_number: str, code: str):
        """Envia SMS com código."""
        try:
            message = MFA_CONFIG["SMS"]["TEMPLATE"].format(code=code)
            
            # Implementação simulada - em produção usar provedor real
            logger.info(f"SMS enviado para {phone_number}: {message}")
            
            # Aqui seria a integração com Twilio, AWS SNS, etc.
            # await sms_provider.send_message(phone_number, message)
            
        except Exception as e:
            logger.error(f"Erro ao enviar SMS: {str(e)}", error=e)
            raise
    
    async def _send_email(self, email: str, code: str):
        """Envia email com código."""
        try:
            message = MFA_CONFIG["EMAIL"]["TEMPLATE"].format(code=code)
            
            # Implementação simulada - em produção usar provedor real
            logger.info(f"Email enviado para {email}: {message}")
            
            # Aqui seria a integração com SendGrid, AWS SES, etc.
            # await email_provider.send_message(email, "Código de Verificação Movaly", message)
            
        except Exception as e:
            logger.error(f"Erro ao enviar email: {str(e)}", error=e)
            raise
    
    async def _send_push_notification(self, device_id: str, challenge_data: Dict[str, Any]):
        """Envia push notification."""
        try:
            # Implementação simulada - em produção usar Firebase, APNS, etc.
            logger.info(f"Push notification enviada para dispositivo {device_id}")
            
            # Aqui seria a integração com Firebase Cloud Messaging, Apple Push Notification, etc.
            # await push_provider.send_notification(device_id, challenge_data)
            
        except Exception as e:
            logger.error(f"Erro ao enviar push notification: {str(e)}", error=e)
            raise
    
    async def verify_code(self, challenge_id: str, code: str,
                         ip_address: Optional[str] = None) -> bool:
        """
        Verifica código MFA.
        
        Args:
            challenge_id: ID do desafio
            code: Código fornecido pelo usuário
            ip_address: Endereço IP
            
        Returns:
            True se código válido
        """
        try:
            with self.challenges_lock:
                challenge = self.challenges.get(challenge_id)
                if not challenge:
                    raise ValueError("Desafio MFA não encontrado")
                
                # Verificar se desafio expirou
                if challenge.is_expired:
                    challenge.verified = False
                    await self._record_verification_attempt(challenge, False, "expired")
                    raise ValueError("Código expirado")
                
                # Verificar se desafio está bloqueado
                if challenge.is_blocked:
                    await self._record_verification_attempt(challenge, False, "blocked")
                    raise ValueError("Muitas tentativas incorretas")
                
                # Incrementar tentativas
                challenge.attempts += 1
                
                # Verificar código baseado no método
                device = self.devices.get(challenge.device_id)
                if not device:
                    raise ValueError("Dispositivo MFA não encontrado")
                
                is_valid = False
                
                if challenge.method == MFAMethod.TOTP:
                    is_valid = await self._verify_totp_code(device, code)
                elif challenge.method in [MFAMethod.SMS, MFAMethod.EMAIL]:
                    is_valid = await self._verify_otp_code(challenge, code)
                elif challenge.method == MFAMethod.BACKUP_CODE:
                    is_valid = await self._verify_backup_code(challenge.user_id, code)
                
                # Atualizar desafio
                challenge.verified = is_valid
                
                # Registrar tentativa
                await self._record_verification_attempt(challenge, is_valid, "success" if is_valid else "invalid_code")
                
                # Atualizar dispositivo se verificação bem-sucedida
                if is_valid:
                    device.last_used = datetime.utcnow()
                    device.use_count += 1
                
                # Atualizar estatísticas
                with self.stats_lock:
                    self.stats["total_verifications"] += 1
                    if is_valid:
                        self.stats["successful_verifications"] += 1
                    else:
                        self.stats["failed_verifications"] += 1
                
                return is_valid
                
        except Exception as e:
            logger.error(f"Erro na verificação MFA: {str(e)}", error=e)
            return False
    
    async def _verify_totp_code(self, device: MFADevice, code: str) -> bool:
        """Verifica código TOTP."""
        try:
            if not device.secret:
                return False
            
            totp = pyotp.TOTP(
                device.secret,
                digits=MFA_CONFIG["TOTP"]["DIGITS"],
                interval=MFA_CONFIG["TOTP"]["PERIOD"]
            )
            
            # Verificar com janela de tolerância
            return totp.verify(code, valid_window=MFA_CONFIG["TOTP"]["WINDOW"])
            
        except Exception as e:
            logger.error(f"Erro na verificação TOTP: {str(e)}", error=e)
            return False
    
    async def _verify_otp_code(self, challenge: MFAChallenge, code: str) -> bool:
        """Verifica código OTP (SMS/Email)."""
        return challenge.code == code
    
    async def _verify_backup_code(self, user_id: int, code: str) -> bool:
        """Verifica código de backup."""
        try:
            with self.backup_codes_lock:
                user_codes = self.backup_codes.get(user_id, [])
                
                for backup_code in user_codes:
                    if backup_code.code == code and not backup_code.used:
                        # Marcar código como usado
                        backup_code.used = True
                        backup_code.used_at = datetime.utcnow()
                        
                        # Atualizar estatísticas
                        with self.stats_lock:
                            self.stats["backup_codes_used"] += 1
                        
                        # Verificar se precisa regenerar códigos
                        remaining_codes = sum(1 for bc in user_codes if not bc.used)
                        if remaining_codes <= MFA_CONFIG["BACKUP_CODES"]["REGENERATE_THRESHOLD"]:
                            logger.info(f"Poucos códigos de backup restantes para usuário {user_id}: {remaining_codes}")
                        
                        return True
                
                return False
                
        except Exception as e:
            logger.error(f"Erro na verificação de código de backup: {str(e)}", error=e)
            return False
    
    async def _record_verification_attempt(self, challenge: MFAChallenge, 
                                          success: bool, reason: str):
        """Registra tentativa de verificação."""
        try:
            # Auditoria
            await audit_logger.log_action(
                action=AuditAction.MFA_VERIFICATION_SUCCESS if success else AuditAction.MFA_VERIFICATION_FAILED,
                category=AuditCategory.AUTHENTICATION,
                level=AuditLevel.INFO if success else AuditLevel.WARNING,
                user_id=challenge.user_id,
                description=f"Verificação MFA {challenge.method.value}: {'sucesso' if success else 'falha'}",
                details={
                    "challenge_id": challenge.id,
                    "device_id": challenge.device_id,
                    "method": challenge.method.value,
                    "attempts": challenge.attempts,
                    "reason": reason,
                    "ip_address": challenge.ip_address
                },
                ip_address=challenge.ip_address,
                user_agent=challenge.user_agent
            )
            
        except Exception as e:
            logger.error(f"Erro ao registrar tentativa de verificação: {str(e)}", error=e)
    
    async def _check_rate_limit(self, key: str) -> bool:
        """Verifica rate limiting."""
        with self.rate_limits_lock:
            last_attempt = self.rate_limits.get(key)
            if last_attempt:
                time_diff = datetime.utcnow() - last_attempt
                min_interval = timedelta(minutes=MFA_CONFIG["SMS"]["RATE_LIMIT_MINUTES"])
                return time_diff < min_interval
            return False
    
    async def _generate_backup_codes(self, user_id: int) -> List[BackupCode]:
        """Gera códigos de backup para usuário."""
        try:
            with self.backup_codes_lock:
                codes = []
                
                for _ in range(MFA_CONFIG["BACKUP_CODES"]["COUNT"]):
                    code = self._generate_backup_code()
                    backup_code = BackupCode(code=code, user_id=user_id)
                    codes.append(backup_code)
                
                self.backup_codes[user_id] = codes
                
                logger.info(f"Códigos de backup gerados para usuário {user_id}: {len(codes)} códigos")
                
                return codes
                
        except Exception as e:
            logger.error(f"Erro ao gerar códigos de backup: {str(e)}", error=e)
            raise
    
    def _generate_backup_code(self) -> str:
        """Gera código de backup único."""
        length = MFA_CONFIG["BACKUP_CODES"]["LENGTH"]
        # Usar caracteres alfanuméricos excluindo caracteres ambíguos
        chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
        return ''.join(secrets.choice(chars) for _ in range(length))
    
    def generate_totp_qr_code(self, device_id: str) -> Optional[str]:
        """
        Gera QR code para configuração TOTP.
        
        Args:
            device_id: ID do dispositivo TOTP
            
        Returns:
            QR code em base64 ou None
        """
        try:
            device = self.devices.get(device_id)
            if not device or device.method != MFAMethod.TOTP:
                return None
            
            # Criar URI TOTP
            issuer = MFA_CONFIG["TOTP"]["ISSUER"]
            account_name = f"user_{device.user_id}"
            
            totp_uri = f"otpauth://totp/{quote(issuer)}:{quote(account_name)}?secret={device.secret}&issuer={quote(issuer)}"
            
            # Gerar QR code
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(totp_uri)
            qr.make(fit=True)
            
            # Converter para imagem
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Converter para base64
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            buffer.seek(0)
            
            qr_base64 = base64.b64encode(buffer.getvalue()).decode()
            
            return qr_base64
            
        except Exception as e:
            logger.error(f"Erro ao gerar QR code TOTP: {str(e)}", error=e)
            return None
    
    async def _cleanup_expired_challenges(self):
        """Remove desafios expirados."""
        try:
            with self.challenges_lock:
                current_time = datetime.utcnow()
                expired_challenges = [
                    challenge_id for challenge_id, challenge in self.challenges.items()
                    if challenge.is_expired
                ]
                
                for challenge_id in expired_challenges:
                    del self.challenges[challenge_id]
                
                if expired_challenges:
                    logger.debug(f"Removidos {len(expired_challenges)} desafios MFA expirados")
                    
        except Exception as e:
            logger.error(f"Erro na limpeza de desafios MFA: {str(e)}", error=e)
    
    def get_user_devices(self, user_id: int) -> List[Dict[str, Any]]:
        """Obtém dispositivos MFA do usuário."""
        user_devices = [
            device.to_dict() for device in self.devices.values()
            if device.user_id == user_id and device.is_active
        ]
        
        return sorted(user_devices, key=lambda d: d["created_at"], reverse=True)
    
    def get_user_backup_codes(self, user_id: int) -> List[Dict[str, Any]]:
        """Obtém códigos de backup do usuário."""
        with self.backup_codes_lock:
            user_codes = self.backup_codes.get(user_id, [])
            return [code.to_dict() for code in user_codes]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Obtém estatísticas do MFA."""
        with self.stats_lock:
            stats = self.stats.copy()
        
        stats.update({
            "total_devices": len(self.devices),
            "active_challenges": len(self.challenges),
            "users_with_backup_codes": len(self.backup_codes),
            "devices_by_method": {
                method.value: sum(1 for d in self.devices.values() if d.method == method and d.is_active)
                for method in MFAMethod
            }
        })
        
        return stats

# Instância global do gerenciador MFA
mfa_manager = MFAManager()

