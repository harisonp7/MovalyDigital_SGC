# ===============================
# DOCKERFILE - BACKEND MOVALY
# ===============================
#
# Este Dockerfile cria uma imagem otimizada para o backend
# do Sistema Movaly usando FastAPI e Python 3.11.
#
# Características:
# - Multi-stage build para otimização
# - Usuário não-root para segurança
# - Cache de dependências otimizado
# - Health check integrado
# - Suporte a desenvolvimento e produção
#
# Build:
#   docker build -t movaly/backend .
#   docker build -t movaly/backend --build-arg ENVIRONMENT=production .
#
# Run:
#   docker run -p 8000:8000 movaly/backend
#
# Autor: Manus AI
# Data: 2024-12-26
# ===============================

# ===============================
# ESTÁGIO 1: BASE
# ===============================
FROM python:3.11-slim as base

# Argumentos de build
ARG ENVIRONMENT=development
ARG APP_VERSION=1.0.0

# Metadados da imagem
LABEL maintainer="Manus AI <dev@movaly.com>"
LABEL version="${APP_VERSION}"
LABEL description="Sistema Movaly - Backend FastAPI"
LABEL environment="${ENVIRONMENT}"

# Variáveis de ambiente
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    POETRY_NO_INTERACTION=1 \
    POETRY_VENV_IN_PROJECT=1 \
    POETRY_CACHE_DIR=/tmp/poetry_cache \
    APP_VERSION=${APP_VERSION} \
    ENVIRONMENT=${ENVIRONMENT}

# Instalar dependências do sistema
RUN apt-get update && apt-get install -y \
    # Dependências básicas
    curl \
    wget \
    git \
    # Dependências para compilação
    gcc \
    g++ \
    make \
    # Dependências para PostgreSQL
    libpq-dev \
    # Dependências para imagens
    libjpeg-dev \
    libpng-dev \
    # Dependências para criptografia
    libffi-dev \
    libssl-dev \
    # Utilitários
    procps \
    htop \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Criar usuário não-root
RUN groupadd -r movaly && useradd -r -g movaly movaly

# Criar diretórios da aplicação
RUN mkdir -p /app /app/logs /app/uploads /app/static \
    && chown -R movaly:movaly /app

# ===============================
# ESTÁGIO 2: DEPENDÊNCIAS
# ===============================
FROM base as dependencies

# Instalar Poetry
RUN pip install poetry==1.7.1

# Definir diretório de trabalho
WORKDIR /app

# Copiar arquivos de dependências
COPY pyproject.toml poetry.lock* requirements.txt ./

# Instalar dependências via Poetry (se disponível) ou pip
RUN if [ -f "pyproject.toml" ]; then \
        poetry install --no-dev --no-root && rm -rf $POETRY_CACHE_DIR; \
    else \
        pip install --no-cache-dir -r requirements.txt; \
    fi

# ===============================
# ESTÁGIO 3: DESENVOLVIMENTO
# ===============================
FROM dependencies as development

# Instalar dependências de desenvolvimento
RUN if [ -f "pyproject.toml" ]; then \
        poetry install --no-root && rm -rf $POETRY_CACHE_DIR; \
    else \
        pip install --no-cache-dir pytest pytest-cov black flake8 isort; \
    fi

# Instalar ferramentas de desenvolvimento
RUN pip install --no-cache-dir \
    uvicorn[standard] \
    watchfiles \
    python-multipart \
    debugpy

# Copiar código fonte
COPY --chown=movaly:movaly . .

# Mudar para usuário não-root
USER movaly

# Expor porta
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Comando padrão para desenvolvimento
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--log-level", "info"]

# ===============================
# ESTÁGIO 4: PRODUÇÃO
# ===============================
FROM dependencies as production

# Instalar apenas dependências de produção
RUN pip install --no-cache-dir \
    uvicorn[standard] \
    gunicorn

# Copiar código fonte
COPY --chown=movaly:movaly . .

# Remover arquivos desnecessários em produção
RUN rm -rf \
    tests/ \
    .pytest_cache/ \
    .coverage \
    *.md \
    .git/ \
    .gitignore \
    Dockerfile \
    docker-compose.yml

# Criar script de inicialização
RUN echo '#!/bin/bash\n\
set -e\n\
\n\
echo "🚀 Iniciando Movaly Backend..."\n\
echo "Environment: $ENVIRONMENT"\n\
echo "Version: $APP_VERSION"\n\
\n\
# Aguardar banco de dados\n\
echo "⏳ Aguardando banco de dados..."\n\
while ! nc -z ${DATABASE_HOST:-postgres} ${DATABASE_PORT:-5432}; do\n\
    echo "Aguardando PostgreSQL..."\n\
    sleep 2\n\
done\n\
echo "✅ PostgreSQL conectado"\n\
\n\
# Executar migrações\n\
if [ "$ENVIRONMENT" != "test" ]; then\n\
    echo "🗄️ Executando migrações..."\n\
    python -m alembic upgrade head\n\
    echo "✅ Migrações executadas"\n\
fi\n\
\n\
# Iniciar servidor\n\
echo "🌟 Iniciando servidor..."\n\
if [ "$ENVIRONMENT" = "development" ]; then\n\
    exec uvicorn main:app --host 0.0.0.0 --port 8000 --reload\n\
else\n\
    exec gunicorn main:app -w ${WORKERS:-4} -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000 --access-logfile - --error-logfile -\n\
fi\n\
' > /app/start.sh && chmod +x /app/start.sh

# Mudar para usuário não-root
USER movaly

# Expor porta
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Comando padrão para produção
CMD ["/app/start.sh"]

# ===============================
# ESTÁGIO 5: TESTE
# ===============================
FROM dependencies as test

# Instalar dependências de teste
RUN pip install --no-cache-dir \
    pytest \
    pytest-cov \
    pytest-asyncio \
    pytest-mock \
    httpx \
    factory-boy \
    faker

# Copiar código fonte
COPY --chown=movaly:movaly . .

# Mudar para usuário não-root
USER movaly

# Comando para executar testes
CMD ["python", "-m", "pytest", "tests/", "-v", "--cov=.", "--cov-report=html", "--cov-report=term"]

# ===============================
# ESTÁGIO FINAL
# ===============================
FROM ${ENVIRONMENT} as final

# Metadados finais
LABEL build.date="$(date -u +'%Y-%m-%dT%H:%M:%SZ')"
LABEL build.environment="${ENVIRONMENT}"

# ===============================
# CONFIGURAÇÕES ADICIONAIS
# ===============================

# Volumes recomendados
VOLUME ["/app/uploads", "/app/logs"]

# Sinais para graceful shutdown
STOPSIGNAL SIGTERM

# ===============================
# EXEMPLOS DE USO
# ===============================
#
# Build para desenvolvimento:
#   docker build -t movaly/backend:dev --target development .
#
# Build para produção:
#   docker build -t movaly/backend:prod --target production .
#
# Build para testes:
#   docker build -t movaly/backend:test --target test .
#
# Run desenvolvimento:
#   docker run -p 8000:8000 -v $(pwd):/app movaly/backend:dev
#
# Run produção:
#   docker run -p 8000:8000 -e ENVIRONMENT=production movaly/backend:prod
#
# Run testes:
#   docker run --rm movaly/backend:test
#
# ===============================

# ===============================
# VARIÁVEIS DE AMBIENTE SUPORTADAS
# ===============================
#
# Aplicação:
#   ENVIRONMENT - Ambiente (development, staging, production)
#   DEBUG - Modo debug (true/false)
#   APP_VERSION - Versão da aplicação
#   API_HOST - Host do servidor (padrão: 0.0.0.0)
#   API_PORT - Porta do servidor (padrão: 8000)
#   WORKERS - Número de workers Gunicorn (padrão: 4)
#
# Banco de dados:
#   DATABASE_URL - URL completa de conexão
#   DATABASE_HOST - Host do PostgreSQL
#   DATABASE_PORT - Porta do PostgreSQL
#   DATABASE_USER - Usuário do PostgreSQL
#   DATABASE_PASSWORD - Senha do PostgreSQL
#   DATABASE_NAME - Nome do banco
#
# Redis:
#   REDIS_URL - URL completa de conexão
#   REDIS_HOST - Host do Redis
#   REDIS_PORT - Porta do Redis
#   REDIS_PASSWORD - Senha do Redis
#
# Segurança:
#   SECRET_KEY - Chave secreta JWT
#   ALGORITHM - Algoritmo JWT
#   ACCESS_TOKEN_EXPIRE_MINUTES - Expiração do token
#
# ===============================

