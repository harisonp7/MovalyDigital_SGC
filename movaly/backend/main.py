# -*- coding: utf-8 -*-
"""
Movaly API - Sistema de Gestão Condominial Enterprise
====================================================

Este é o ponto de entrada principal da API Movaly, um sistema completo de gestão
condominial que oferece funcionalidades avançadas para administração, transparência
e automação de processos em condomínios.

Funcionalidades Principais:
- Gestão de Condomínios e Moradores
- Assembleias Digitais com Votação Eletrônica
- Sistema Financeiro Completo
- Gestão de Chamados com QR Codes
- Módulo de Segurança Avançado
- IA Advisor com Chat Inteligente
- Sorteios Transparentes e Auditáveis

Arquitetura:
- FastAPI como framework principal
- Arquitetura modular com routers separados
- Sistema de segurança multicamadas
- Observabilidade completa
- Compliance LGPD/GDPR

Segurança Implementada:
- Autenticação JWT com refresh tokens
- Autenticação multi-fator (2FA/MFA)
- Rate limiting avançado
- Criptografia de dados sensíveis
- Mascaramento automático (LGPD)
- Detecção de anomalias
- SSO Google/Microsoft
- Auditoria completa

Observabilidade:
- Logs estruturados
- Métricas em tempo real
- Health checks
- Tracing distribuído
- Alertas automáticos

Autor: Manus AI
Data: 2024-12-26
Versão: 1.0.0
Licença: Proprietária
"""

from typing import Dict, Any, Optional
from datetime import datetime
import asyncio
import uvicorn
from contextlib import asynccontextmanager

# FastAPI e middlewares
from fastapi import FastAPI, Request, Response, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi

# Routers dos módulos
from routers.condominio_router import router as condominio_router
from routers.morador_router import router as morador_router
from routers.assembleia_router import router as assembleia_router
from routers.financeiro_router import router as financeiro_router
from routers.seguranca_router import router as seguranca_router
from routers.chamados_router import router as chamados_router
from routers.ia_advisor_router import router as ia_advisor_router
from routers.admin_master_router import router as admin_master_router

# Módulos de segurança
from security.rate_limiting import rate_limiter
from security.anomaly_detection import anomaly_detector
from security.data_masking import data_masker
from security.audit import audit_logger, AuditAction, AuditCategory, AuditLevel

# Observabilidade
from observability import logger, metrics, instrument_function

# ===============================
# CONFIGURAÇÃO DA APLICAÇÃO
# ===============================

# Configurações de produção
PRODUCTION_CONFIG = {
    "ALLOWED_HOSTS": ["*"],  # Em produção, especificar hosts permitidos
    "CORS_ORIGINS": ["*"],   # Em produção, especificar origens permitidas
    "RATE_LIMITING": True,
    "SECURITY_HEADERS": True,
    "COMPRESSION": True,
    "DOCS_ENABLED": True     # Em produção, considerar desabilitar
}

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gerenciador de ciclo de vida da aplicação.
    
    Executa tarefas de inicialização e limpeza durante
    o startup e shutdown da aplicação.
    
    Args:
        app: Instância da aplicação FastAPI
    """
    # Startup
    logger.info("🚀 Iniciando Movaly API...")
    
    try:
        # Inicializar componentes de segurança
        logger.info("🔒 Inicializando componentes de segurança...")
        
        # Verificar integridade dos sistemas
        await _verify_system_integrity()
        
        # Registrar métricas iniciais
        metrics.record_gauge("app.startup_time", datetime.utcnow().timestamp())
        
        # Log de auditoria de startup
        await audit_logger.log_action(
            action=AuditAction.SYSTEM_STARTUP,
            category=AuditCategory.SYSTEM,
            level=AuditLevel.INFO,
            description="Sistema Movaly iniciado com sucesso",
            details={
                "version": "1.0.0",
                "modules": [
                    "condomínios", "moradores", "assembleias", 
                    "financeiro", "segurança", "chamados", "ia_advisor"
                ],
                "security_features": [
                    "rate_limiting", "anomaly_detection", "data_masking",
                    "mfa", "encryption", "audit_logging"
                ]
            }
        )
        
        logger.info("✅ Movaly API iniciada com sucesso!")
        
        yield
        
    except Exception as e:
        logger.error(f"❌ Erro durante inicialização: {str(e)}", error=e)
        raise
    
    # Shutdown
    logger.info("🛑 Finalizando Movaly API...")
    
    try:
        # Log de auditoria de shutdown
        await audit_logger.log_action(
            action=AuditAction.SYSTEM_SHUTDOWN,
            category=AuditCategory.SYSTEM,
            level=AuditLevel.INFO,
            description="Sistema Movaly finalizado",
            details={"shutdown_time": datetime.utcnow().isoformat()}
        )
        
        logger.info("✅ Movaly API finalizada com sucesso!")
        
    except Exception as e:
        logger.error(f"❌ Erro durante finalização: {str(e)}", error=e)

async def _verify_system_integrity():
    """
    Verifica integridade dos sistemas críticos.
    
    Executa verificações de saúde em todos os componentes
    essenciais antes de aceitar requisições.
    
    Raises:
        Exception: Se algum componente crítico falhar
    """
    try:
        # Verificar rate limiter
        stats = rate_limiter.get_statistics()
        logger.info(f"Rate Limiter: {stats['total_rules']} regras ativas")
        
        # Verificar detector de anomalias
        anomaly_stats = anomaly_detector.get_statistics()
        logger.info(f"Anomaly Detector: {anomaly_stats['user_baselines']} baselines")
        
        # Verificar mascarador de dados
        masking_stats = data_masker.get_masking_statistics()
        logger.info(f"Data Masker: {masking_stats['total_rules']} regras")
        
        logger.info("🔍 Verificação de integridade concluída")
        
    except Exception as e:
        logger.error(f"❌ Falha na verificação de integridade: {str(e)}", error=e)
        raise

# ===============================
# CRIAÇÃO DA APLICAÇÃO
# ===============================

def create_application() -> FastAPI:
    """
    Factory function para criar instância da aplicação FastAPI.
    
    Configura todos os middlewares, routers e handlers necessários
    para o funcionamento completo do sistema Movaly.
    
    Returns:
        FastAPI: Instância configurada da aplicação
    """
    
    # Criar aplicação com configurações avançadas
    app = FastAPI(
        title="Movaly API - Sistema de Gestão Condominial",
        description="""
        ## Sistema Completo de Gestão Condominial Enterprise
        
        O Movaly é uma plataforma completa para gestão de condomínios que oferece:
        
        ### 🏢 **Módulos Principais**
        - **Condomínios**: Gestão completa de propriedades
        - **Moradores**: Cadastro e gestão de residentes
        - **Assembleias**: Votação eletrônica e transparência
        - **Financeiro**: Controle financeiro completo
        - **Segurança**: Controle de acesso avançado
        - **Chamados**: Sistema de solicitações com QR Codes
        - **IA Advisor**: Assistente inteligente com chat
        
        ### 🔒 **Segurança Enterprise**
        - Autenticação multi-fator (2FA/MFA)
        - Criptografia de dados sensíveis
        - Rate limiting avançado
        - Detecção de anomalias
        - Mascaramento LGPD
        - Auditoria completa
        
        ### 📊 **Observabilidade**
        - Logs estruturados
        - Métricas em tempo real
        - Health checks
        - Alertas automáticos
        
        ### 🎯 **Compliance**
        - LGPD/GDPR compliant
        - Auditoria completa
        - Transparência total
        - Dados anonimizados
        """,
        version="1.0.0",
        contact={
            "name": "Equipe Movaly",
            "email": "suporte@movaly.com",
            "url": "https://movaly.com"
        },
        license_info={
            "name": "Proprietária",
            "url": "https://movaly.com/license"
        },
        openapi_tags=[
            {
                "name": "Condomínios",
                "description": "Gestão de condomínios e propriedades"
            },
            {
                "name": "Moradores", 
                "description": "Cadastro e gestão de moradores"
            },
            {
                "name": "Assembleias",
                "description": "Assembleias digitais e votação eletrônica"
            },
            {
                "name": "Financeiro",
                "description": "Gestão financeira e relatórios"
            },
            {
                "name": "Segurança",
                "description": "Controle de acesso e monitoramento"
            },
            {
                "name": "Chamados",
                "description": "Sistema de chamados e solicitações"
            },
            {
                "name": "IA Advisor",
                "description": "Assistente inteligente e chat"
            },
            {
                "name": "Sistema",
                "description": "Endpoints de sistema e monitoramento"
            }
        ],
        lifespan=lifespan,
        docs_url="/docs" if PRODUCTION_CONFIG["DOCS_ENABLED"] else None,
        redoc_url="/redoc" if PRODUCTION_CONFIG["DOCS_ENABLED"] else None
    )
    
    # ===============================
    # MIDDLEWARES DE SEGURANÇA
    # ===============================
    
    # Middleware de hosts confiáveis
    if PRODUCTION_CONFIG["ALLOWED_HOSTS"] != ["*"]:
        app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=PRODUCTION_CONFIG["ALLOWED_HOSTS"]
        )
    
    # Middleware de compressão
    if PRODUCTION_CONFIG["COMPRESSION"]:
        app.add_middleware(GZipMiddleware, minimum_size=1000)
    
    # Middleware CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=PRODUCTION_CONFIG["CORS_ORIGINS"],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Rate-Limit-*", "X-Request-ID"]
    )
    
    # ===============================
    # MIDDLEWARE CUSTOMIZADO
    # ===============================
    
    @app.middleware("http")
    async def security_middleware(request: Request, call_next):
        """
        Middleware de segurança principal.
        
        Aplica todas as verificações de segurança necessárias
        incluindo rate limiting, detecção de anomalias e headers.
        
        Args:
            request: Requisição HTTP
            call_next: Próximo middleware/handler
            
        Returns:
            Response: Resposta HTTP com headers de segurança
        """
        start_time = datetime.utcnow()
        
        try:
            # Extrair informações da requisição
            client_ip = request.client.host if request.client else "unknown"
            user_agent = request.headers.get("user-agent", "unknown")
            endpoint = str(request.url.path)
            method = request.method
            
            # Gerar ID único da requisição
            request_id = f"req_{int(start_time.timestamp() * 1000000)}"
            
            # Rate limiting (se habilitado)
            if PRODUCTION_CONFIG["RATE_LIMITING"]:
                rate_result = await rate_limiter.check_rate_limit(
                    key=f"{client_ip}:{endpoint}",
                    ip_address=client_ip,
                    endpoint=endpoint,
                    user_agent=user_agent
                )
                
                if not rate_result.allowed:
                    # Requisição bloqueada por rate limiting
                    logger.warning(
                        f"Rate limit exceeded: {client_ip} -> {endpoint}",
                        context={
                            "ip": client_ip,
                            "endpoint": endpoint,
                            "rate_limit": rate_result.to_dict()
                        }
                    )
                    
                    return JSONResponse(
                        status_code=429,
                        content={
                            "error": "Rate limit exceeded",
                            "message": "Muitas requisições. Tente novamente mais tarde.",
                            "retry_after": rate_result.retry_after
                        },
                        headers={
                            "Retry-After": str(rate_result.retry_after or 60),
                            "X-Rate-Limit-Limit": str(rate_result.limit),
                            "X-Rate-Limit-Remaining": str(rate_result.remaining),
                            "X-Rate-Limit-Reset": rate_result.reset_time.isoformat(),
                            "X-Request-ID": request_id
                        }
                    )
            
            # Processar requisição
            response = await call_next(request)
            
            # Calcular tempo de processamento
            process_time = (datetime.utcnow() - start_time).total_seconds()
            
            # Headers de segurança
            if PRODUCTION_CONFIG["SECURITY_HEADERS"]:
                response.headers["X-Content-Type-Options"] = "nosniff"
                response.headers["X-Frame-Options"] = "DENY"
                response.headers["X-XSS-Protection"] = "1; mode=block"
                response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
                response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
                response.headers["Content-Security-Policy"] = "default-src 'self'"
            
            # Headers informativos
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = f"{process_time:.3f}s"
            response.headers["X-API-Version"] = "1.0.0"
            
            # Headers de rate limiting (se aplicável)
            if PRODUCTION_CONFIG["RATE_LIMITING"] and 'rate_result' in locals():
                response.headers["X-Rate-Limit-Limit"] = str(rate_result.limit)
                response.headers["X-Rate-Limit-Remaining"] = str(rate_result.remaining)
                response.headers["X-Rate-Limit-Reset"] = rate_result.reset_time.isoformat()
            
            # Métricas
            metrics.record_counter("http.requests.total", 1, {
                "method": method,
                "endpoint": endpoint,
                "status": str(response.status_code)
            })
            
            metrics.record_histogram("http.request.duration", process_time, {
                "method": method,
                "endpoint": endpoint
            })
            
            # Log da requisição
            logger.info(
                f"{method} {endpoint} - {response.status_code} - {process_time:.3f}s",
                context={
                    "request_id": request_id,
                    "method": method,
                    "endpoint": endpoint,
                    "status_code": response.status_code,
                    "process_time": process_time,
                    "ip": client_ip,
                    "user_agent": user_agent
                }
            )
            
            return response
            
        except Exception as e:
            # Log de erro
            logger.error(
                f"Erro no middleware de segurança: {str(e)}",
                context={
                    "request_id": request_id,
                    "endpoint": endpoint,
                    "ip": client_ip
                },
                error=e
            )
            
            # Retornar erro genérico
            return JSONResponse(
                status_code=500,
                content={
                    "error": "Internal server error",
                    "message": "Erro interno do servidor",
                    "request_id": request_id
                },
                headers={"X-Request-ID": request_id}
            )
    
    # ===============================
    # EXCEPTION HANDLERS
    # ===============================
    
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        """
        Handler para exceções HTTP.
        
        Padroniza respostas de erro e adiciona logging.
        
        Args:
            request: Requisição HTTP
            exc: Exceção HTTP
            
        Returns:
            JSONResponse: Resposta de erro padronizada
        """
        request_id = f"err_{int(datetime.utcnow().timestamp() * 1000000)}"
        
        # Log do erro
        logger.warning(
            f"HTTP Exception: {exc.status_code} - {exc.detail}",
            context={
                "request_id": request_id,
                "status_code": exc.status_code,
                "detail": exc.detail,
                "endpoint": str(request.url.path),
                "method": request.method
            }
        )
        
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": f"HTTP {exc.status_code}",
                "message": exc.detail,
                "request_id": request_id
            },
            headers={"X-Request-ID": request_id}
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """
        Handler para exceções gerais.
        
        Captura erros não tratados e retorna resposta segura.
        
        Args:
            request: Requisição HTTP
            exc: Exceção geral
            
        Returns:
            JSONResponse: Resposta de erro genérica
        """
        request_id = f"err_{int(datetime.utcnow().timestamp() * 1000000)}"
        
        # Log do erro
        logger.error(
            f"Unhandled exception: {str(exc)}",
            context={
                "request_id": request_id,
                "endpoint": str(request.url.path),
                "method": request.method
            },
            error=exc
        )
        
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal server error",
                "message": "Erro interno do servidor",
                "request_id": request_id
            },
            headers={"X-Request-ID": request_id}
        )
    
    # ===============================
    # ROUTERS DOS MÓDULOS
    # ===============================
    
    # Incluir routers com prefixos e tags
    app.include_router(
        condominio_router,
        prefix="/api/v1/condominios",
        tags=["Condomínios"]
    )
    
    app.include_router(
        morador_router,
        prefix="/api/v1/moradores",
        tags=["Moradores"]
    )
    
    app.include_router(
        assembleia_router,
        prefix="/api/v1/assembleias",
        tags=["Assembleias"]
    )
    
    app.include_router(
        financeiro_router,
        prefix="/api/v1/financeiro",
        tags=["Financeiro"]
    )
    
    app.include_router(
        seguranca_router,
        prefix="/api/v1/seguranca",
        tags=["Segurança"]
    )
    
    app.include_router(
        chamados_router,
        prefix="/api/v1/chamados",
        tags=["Chamados"]
    )
    
    app.include_router(
        ia_advisor_router,
        prefix="/api/v1/ia-advisor",
        tags=["IA Advisor"]
    )
    
    app.include_router(
        admin_master_router,
        prefix="/api/v1/admin-master",
        tags=["Admin Master"]
    )
    
    # ===============================
    # ENDPOINTS DE SISTEMA
    # ===============================
    
    @app.get(
        "/",
        summary="Informações da API",
        description="Retorna informações básicas sobre a API Movaly",
        tags=["Sistema"],
        response_model=Dict[str, Any]
    )
    @instrument_function("api.root")
    async def read_root():
        """
        Endpoint raiz da API.
        
        Fornece informações básicas sobre a API e links úteis
        para desenvolvedores e usuários.
        
        Returns:
            Dict: Informações da API
        """
        return {
            "name": "Movaly API",
            "description": "Sistema completo de gestão condominial",
            "version": "1.0.0",
            "status": "operational",
            "timestamp": datetime.utcnow().isoformat(),
            "links": {
                "documentation": "/docs",
                "redoc": "/redoc",
                "health": "/health",
                "metrics": "/metrics"
            },
            "modules": [
                "condomínios", "moradores", "assembleias",
                "financeiro", "segurança", "chamados", "ia_advisor"
            ],
            "features": [
                "autenticação_jwt", "mfa_2fa", "rate_limiting",
                "criptografia", "mascaramento_lgpd", "auditoria"
            ]
        }
    
    @app.get(
        "/health",
        summary="Health Check",
        description="Verifica saúde da aplicação e componentes",
        tags=["Sistema"],
        response_model=Dict[str, Any]
    )
    @instrument_function("api.health")
    async def health_check():
        """
        Endpoint de verificação de saúde.
        
        Executa verificações em todos os componentes críticos
        e retorna status detalhado do sistema.
        
        Returns:
            Dict: Status de saúde detalhado
        """
        try:
            health_status = {
                "status": "healthy",
                "timestamp": datetime.utcnow().isoformat(),
                "version": "1.0.0",
                "uptime": "unknown",  # Em produção, calcular uptime real
                "components": {}
            }
            
            # Verificar rate limiter
            try:
                rate_stats = rate_limiter.get_statistics()
                health_status["components"]["rate_limiter"] = {
                    "status": "healthy",
                    "active_buckets": rate_stats["active_buckets"],
                    "total_rules": rate_stats["total_rules"]
                }
            except Exception as e:
                health_status["components"]["rate_limiter"] = {
                    "status": "unhealthy",
                    "error": str(e)
                }
                health_status["status"] = "degraded"
            
            # Verificar detector de anomalias
            try:
                anomaly_stats = anomaly_detector.get_statistics()
                health_status["components"]["anomaly_detector"] = {
                    "status": "healthy",
                    "total_attempts": anomaly_stats["total_attempts"],
                    "user_baselines": anomaly_stats["user_baselines"]
                }
            except Exception as e:
                health_status["components"]["anomaly_detector"] = {
                    "status": "unhealthy",
                    "error": str(e)
                }
                health_status["status"] = "degraded"
            
            # Verificar mascarador de dados
            try:
                masking_stats = data_masker.get_masking_statistics()
                health_status["components"]["data_masker"] = {
                    "status": "healthy",
                    "total_rules": masking_stats["total_rules"],
                    "cache_size": masking_stats["cache_size"]
                }
            except Exception as e:
                health_status["components"]["data_masker"] = {
                    "status": "unhealthy",
                    "error": str(e)
                }
                health_status["status"] = "degraded"
            
            return health_status
            
        except Exception as e:
            logger.error(f"Erro no health check: {str(e)}", error=e)
            return {
                "status": "unhealthy",
                "timestamp": datetime.utcnow().isoformat(),
                "error": "Health check failed"
            }
    
    @app.get(
        "/metrics",
        summary="Métricas do Sistema",
        description="Retorna métricas de performance e uso",
        tags=["Sistema"],
        response_model=Dict[str, Any]
    )
    @instrument_function("api.metrics")
    async def get_metrics():
        """
        Endpoint de métricas do sistema.
        
        Coleta e retorna métricas de todos os componentes
        para monitoramento e análise de performance.
        
        Returns:
            Dict: Métricas detalhadas do sistema
        """
        try:
            return {
                "timestamp": datetime.utcnow().isoformat(),
                "rate_limiter": rate_limiter.get_statistics(),
                "anomaly_detector": anomaly_detector.get_statistics(),
                "data_masker": data_masker.get_masking_statistics(),
                "system": {
                    "version": "1.0.0",
                    "environment": "production"  # Em produção, ler de variável
                }
            }
            
        except Exception as e:
            logger.error(f"Erro ao obter métricas: {str(e)}", error=e)
            raise HTTPException(status_code=500, detail="Erro ao obter métricas")
    
    return app

# ===============================
# INSTÂNCIA DA APLICAÇÃO
# ===============================

# Criar instância da aplicação
app = create_application()

# ===============================
# FUNÇÃO PRINCIPAL
# ===============================

def main():
    """
    Função principal para execução da aplicação.
    
    Configura e inicia o servidor uvicorn com as
    configurações apropriadas para produção.
    """
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # Em desenvolvimento, usar True
        workers=1,     # Em produção, usar múltiplos workers
        log_level="info",
        access_log=True,
        server_header=False,
        date_header=False
    )

if __name__ == "__main__":
    main()

