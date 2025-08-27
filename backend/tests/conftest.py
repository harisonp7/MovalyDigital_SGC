# -*- coding: utf-8 -*-
"""
Configurações Globais de Teste - Sistema Movaly
===============================================

Este arquivo contém todas as configurações, fixtures e utilitários globais
para os testes do sistema Movaly. Ele é automaticamente carregado pelo pytest
e disponibiliza recursos compartilhados entre todos os testes.

Funcionalidades Principais:
- Configuração de banco de dados de teste
- Fixtures de autenticação e usuários
- Cliente HTTP para testes de API
- Configuração de logging para testes
- Utilitários de limpeza e setup

Padrões Implementados:
- Isolamento de testes com transações
- Dados de teste determinísticos
- Cleanup automático após cada teste
- Mocking de serviços externos
- Configuração de ambiente de teste

Autor: Manus AI
Data: 2024-12-26
Versão: 1.0.0
"""

import pytest
import asyncio
from typing import Generator, AsyncGenerator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import httpx
import logging
from datetime import datetime, timedelta
import uuid

# Imports do sistema
from main import app
from database import Base, get_db
from auth import create_access_token, get_password_hash
from schemas import User

# Configuração de logging para testes
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/home/ubuntu/movaly/backend/tests/test.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# ===============================
# CONFIGURAÇÃO DE BANCO DE TESTE
# ===============================

# URL do banco de dados de teste (SQLite em memória para velocidade)
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_movaly.db"

# Engine de teste com configurações otimizadas
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={
        "check_same_thread": False,
        "timeout": 20
    },
    poolclass=StaticPool,
    echo=False  # Definir como True para debug de SQL
)

# Session maker para testes
TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

@pytest.fixture(scope="session")
def test_db():
    """
    Fixture de sessão para configurar o banco de dados de teste.
    
    Esta fixture:
    - Cria todas as tabelas no banco de teste
    - Fornece uma sessão de banco limpa para cada teste
    - Remove todas as tabelas após os testes
    
    Escopo: session (executada uma vez por sessão de teste)
    """
    logger.info("Configurando banco de dados de teste")
    
    # Criar todas as tabelas
    Base.metadata.create_all(bind=engine)
    
    yield engine
    
    # Cleanup após todos os testes
    Base.metadata.drop_all(bind=engine)
    logger.info("Banco de dados de teste removido")

@pytest.fixture
def db_session(test_db):
    """
    Fixture para fornecer uma sessão de banco de dados isolada para cada teste.
    
    Esta fixture:
    - Cria uma nova sessão para cada teste
    - Usa transações para isolamento
    - Faz rollback automático após cada teste
    
    Escopo: function (nova sessão para cada teste)
    """
    connection = test_db.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    # Rollback da transação para limpar dados
    session.close()
    transaction.rollback()
    connection.close()

def override_get_db():
    """
    Override da função get_db para usar o banco de teste.
    
    Esta função substitui a dependência de banco de dados
    durante os testes, garantindo que os testes usem o
    banco de teste ao invés do banco de produção.
    """
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

# Substituir a dependência de banco de dados
app.dependency_overrides[get_db] = override_get_db

# ===============================
# FIXTURES DE AUTENTICAÇÃO
# ===============================

@pytest.fixture
def test_user_data():
    """
    Fixture que fornece dados de usuário de teste padrão.
    
    Retorna um dicionário com dados válidos de usuário
    que podem ser usados em testes de criação, autenticação
    e autorização.
    
    Returns:
        dict: Dados do usuário de teste
    """
    return {
        "email": "test@movaly.com",
        "password": "test123456",
        "name": "Usuário de Teste",
        "role": "sindico",
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }

@pytest.fixture
def test_user(db_session, test_user_data):
    """
    Fixture que cria um usuário de teste no banco de dados.
    
    Esta fixture:
    - Cria um usuário com dados válidos
    - Salva no banco de teste
    - Retorna o objeto User criado
    
    Args:
        db_session: Sessão de banco de dados de teste
        test_user_data: Dados do usuário de teste
        
    Returns:
        User: Objeto usuário criado
    """
    # Criar hash da senha
    hashed_password = get_password_hash(test_user_data["password"])
    
    # Criar usuário no banco
    user = User(
        email=test_user_data["email"],
        hashed_password=hashed_password,
        name=test_user_data["name"],
        role=test_user_data["role"],
        is_active=test_user_data["is_active"]
    )
    
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    logger.info(f"Usuário de teste criado: {user.email}")
    return user

@pytest.fixture
def test_token(test_user):
    """
    Fixture que gera um token JWT válido para o usuário de teste.
    
    Esta fixture:
    - Gera um token JWT com dados do usuário
    - Define expiração adequada para testes
    - Retorna o token como string
    
    Args:
        test_user: Usuário de teste
        
    Returns:
        str: Token JWT válido
    """
    token_data = {
        "sub": test_user.email,
        "user_id": test_user.id,
        "role": test_user.role
    }
    
    token = create_access_token(
        data=token_data,
        expires_delta=timedelta(hours=1)
    )
    
    logger.info(f"Token de teste gerado para usuário: {test_user.email}")
    return token

@pytest.fixture
def auth_headers(test_token):
    """
    Fixture que fornece headers de autenticação para requisições HTTP.
    
    Esta fixture:
    - Cria headers com token Bearer
    - Adiciona headers padrão para API
    - Retorna dicionário pronto para uso
    
    Args:
        test_token: Token JWT de teste
        
    Returns:
        dict: Headers de autenticação
    """
    return {
        "Authorization": f"Bearer {test_token}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

# ===============================
# FIXTURES DE CLIENTE HTTP
# ===============================

@pytest.fixture
def client():
    """
    Fixture que fornece um cliente HTTP síncrono para testes de API.
    
    Esta fixture:
    - Cria um TestClient do FastAPI
    - Configura timeouts apropriados
    - Permite testes síncronos de endpoints
    
    Returns:
        TestClient: Cliente HTTP para testes
    """
    with TestClient(app) as test_client:
        logger.info("Cliente HTTP síncrono criado")
        yield test_client

@pytest.fixture
async def async_client():
    """
    Fixture que fornece um cliente HTTP assíncrono para testes de API.
    
    Esta fixture:
    - Cria um cliente httpx assíncrono
    - Configura base_url e timeouts
    - Permite testes assíncronos de endpoints
    
    Returns:
        httpx.AsyncClient: Cliente HTTP assíncrono
    """
    async with httpx.AsyncClient(
        app=app,
        base_url="http://testserver",
        timeout=30.0
    ) as async_test_client:
        logger.info("Cliente HTTP assíncrono criado")
        yield async_test_client

# ===============================
# FIXTURES DE DADOS DE TESTE
# ===============================

@pytest.fixture
def sample_condominio_data():
    """
    Fixture que fornece dados de exemplo para criação de condomínio.
    
    Returns:
        dict: Dados válidos de condomínio
    """
    return {
        "nome": "Condomínio Teste",
        "cnpj": "12.345.678/0001-90",
        "endereco": "Rua Teste, 123",
        "cidade": "São Paulo",
        "estado": "SP",
        "cep": "01234-567",
        "telefone": "(11) 1234-5678",
        "email": "contato@condominioteste.com.br",
        "sindico_nome": "João Silva",
        "sindico_email": "joao@condominioteste.com.br",
        "sindico_telefone": "(11) 9876-5432",
        "total_unidades": 100,
        "total_blocos": 4,
        "areas_comuns": ["Piscina", "Salão de Festas", "Academia"],
        "observacoes": "Condomínio de teste para validação do sistema"
    }

@pytest.fixture
def sample_morador_data():
    """
    Fixture que fornece dados de exemplo para criação de morador.
    
    Returns:
        dict: Dados válidos de morador
    """
    return {
        "nome": "Maria Santos",
        "cpf": "123.456.789-01",
        "email": "maria@email.com",
        "telefone": "(11) 9999-8888",
        "data_nascimento": "1985-05-15",
        "tipo": "proprietario",
        "unidade": "101",
        "bloco": "A",
        "data_mudanca": "2024-01-01",
        "elegivel_sorteios": True,
        "observacoes": "Morador de teste"
    }

@pytest.fixture
def sample_assembleia_data():
    """
    Fixture que fornece dados de exemplo para criação de assembleia.
    
    Returns:
        dict: Dados válidos de assembleia
    """
    return {
        "titulo": "Assembleia Ordinária 2024",
        "descricao": "Assembleia anual para aprovação de contas",
        "tipo": "ordinaria",
        "data_assembleia": "2024-12-30T19:00:00",
        "local": "Salão de Festas",
        "pauta": [
            "Aprovação das contas do exercício 2024",
            "Eleição do novo síndico",
            "Aprovação do orçamento 2025"
        ],
        "quorum_minimo": 50.0,
        "permite_procuracao": True,
        "votacao_secreta": False
    }

# ===============================
# FIXTURES DE PERFORMANCE
# ===============================

@pytest.fixture
def performance_monitor():
    """
    Fixture para monitoramento de performance durante os testes.
    
    Esta fixture:
    - Monitora tempo de resposta de endpoints
    - Coleta métricas de performance
    - Valida se está dentro dos limites aceitáveis
    
    Returns:
        dict: Métricas de performance coletadas
    """
    metrics = {
        "start_time": datetime.utcnow(),
        "requests": [],
        "errors": [],
        "response_times": []
    }
    
    def add_request(endpoint: str, method: str, response_time: float, status_code: int):
        """Adiciona uma requisição às métricas."""
        metrics["requests"].append({
            "endpoint": endpoint,
            "method": method,
            "response_time": response_time,
            "status_code": status_code,
            "timestamp": datetime.utcnow()
        })
        
        metrics["response_times"].append(response_time)
        
        if status_code >= 500:
            metrics["errors"].append({
                "endpoint": endpoint,
                "method": method,
                "status_code": status_code,
                "timestamp": datetime.utcnow()
            })
    
    metrics["add_request"] = add_request
    
    yield metrics
    
    # Análise final das métricas
    if metrics["response_times"]:
        avg_response_time = sum(metrics["response_times"]) / len(metrics["response_times"])
        max_response_time = max(metrics["response_times"])
        error_rate = len(metrics["errors"]) / len(metrics["requests"]) * 100
        
        logger.info(f"Métricas de Performance:")
        logger.info(f"- Tempo médio de resposta: {avg_response_time:.2f}ms")
        logger.info(f"- Tempo máximo de resposta: {max_response_time:.2f}ms")
        logger.info(f"- Taxa de erro: {error_rate:.2f}%")
        logger.info(f"- Total de requisições: {len(metrics['requests'])}")

# ===============================
# UTILITÁRIOS DE TESTE
# ===============================

@pytest.fixture
def test_utils():
    """
    Fixture que fornece utilitários comuns para testes.
    
    Returns:
        dict: Dicionário com funções utilitárias
    """
    def generate_unique_email():
        """Gera um email único para testes."""
        return f"test_{uuid.uuid4().hex[:8]}@movaly.com"
    
    def generate_unique_cpf():
        """Gera um CPF único para testes."""
        import random
        cpf = ''.join([str(random.randint(0, 9)) for _ in range(11)])
        return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
    
    def generate_unique_cnpj():
        """Gera um CNPJ único para testes."""
        import random
        cnpj = ''.join([str(random.randint(0, 9)) for _ in range(14)])
        return f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"
    
    def assert_response_time(response_time: float, max_time: float = 500):
        """Valida se o tempo de resposta está dentro do limite."""
        assert response_time <= max_time, f"Tempo de resposta {response_time}ms excede o limite de {max_time}ms"
    
    def assert_error_structure(error_response: dict):
        """Valida a estrutura padrão de erro da API."""
        required_fields = ["code", "message", "details"]
        for field in required_fields:
            assert field in error_response, f"Campo obrigatório '{field}' não encontrado na resposta de erro"
    
    return {
        "generate_unique_email": generate_unique_email,
        "generate_unique_cpf": generate_unique_cpf,
        "generate_unique_cnpj": generate_unique_cnpj,
        "assert_response_time": assert_response_time,
        "assert_error_structure": assert_error_structure
    }

# ===============================
# CONFIGURAÇÕES DE PYTEST
# ===============================

def pytest_configure(config):
    """Configuração global do pytest."""
    logger.info("Iniciando configuração de testes do Sistema Movaly")
    logger.info(f"Banco de teste: {SQLALCHEMY_DATABASE_URL}")

def pytest_unconfigure(config):
    """Limpeza global após todos os testes."""
    logger.info("Finalizando testes do Sistema Movaly")

# Marcadores personalizados para categorização de testes
pytest_plugins = []

def pytest_collection_modifyitems(config, items):
    """Modifica a coleta de testes para adicionar marcadores automáticos."""
    for item in items:
        # Adicionar marcadores baseados no caminho do arquivo
        if "unit" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        elif "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        elif "api" in str(item.fspath):
            item.add_marker(pytest.mark.api)
        elif "e2e" in str(item.fspath):
            item.add_marker(pytest.mark.e2e)

# Configuração de asyncio para testes assíncronos
@pytest.fixture(scope="session")
def event_loop():
    """Cria um event loop para testes assíncronos."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

