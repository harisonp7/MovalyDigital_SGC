# -*- coding: utf-8 -*-
"""
Módulo de Testes do Sistema Movaly
==================================

Este módulo contém toda a estrutura de testes automatizados do sistema Movaly,
incluindo testes unitários, de integração, de API e end-to-end.

Estrutura de Testes:
- unit/: Testes unitários para cada módulo
- integration/: Testes de integração entre serviços
- api/: Testes de contrato de API
- e2e/: Testes end-to-end dos fluxos críticos
- fixtures/: Dados de teste reutilizáveis
- utils/: Utilitários para testes

Configuração:
- pytest: Framework principal de testes
- pytest-asyncio: Suporte para testes assíncronos
- httpx: Cliente HTTP para testes de API
- pytest-cov: Cobertura de código
- factory-boy: Geração de dados de teste

Padrões de Teste:
- Cada endpoint deve ter cobertura mínima de 80%
- Testes devem cobrir casos de sucesso e falha
- Autenticação e autorização devem ser testadas
- Validações de entrada devem ser verificadas
- Respostas devem seguir contratos OpenAPI

Autor: Manus AI
Data: 2024-12-26
Versão: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "Manus AI"
__email__ = "dev@manus.ai"

# Configurações globais de teste
TEST_DATABASE_URL = "sqlite:///./test_movaly.db"
TEST_JWT_SECRET = "test-secret-key-for-movaly-system"
TEST_JWT_ALGORITHM = "HS256"

# Configurações de timeout para testes
API_TIMEOUT = 30  # segundos
E2E_TIMEOUT = 60  # segundos

# Configurações de cobertura mínima
MIN_UNIT_COVERAGE = 80  # %
MIN_INTEGRATION_COVERAGE = 70  # %
MIN_API_COVERAGE = 100  # %

# Configurações de performance
MAX_API_RESPONSE_TIME = 500  # ms para endpoints internos
MAX_PUBLIC_RESPONSE_TIME = 1000  # ms para endpoints públicos
MAX_ERROR_RATE = 0.5  # % máximo de taxa de erro

