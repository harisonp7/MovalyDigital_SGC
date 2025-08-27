# ===============================
# DOCKERFILE - FRONTEND MOVALY
# ===============================
#
# Este Dockerfile cria uma imagem otimizada para o frontend
# do Sistema Movaly usando React.js e Node.js 20.
#
# Características:
# - Multi-stage build para otimização
# - Cache de dependências otimizado
# - Build otimizado para produção
# - Servidor Nginx para produção
# - Suporte a desenvolvimento e produção
#
# Build:
#   docker build -t movaly/frontend .
#   docker build -t movaly/frontend --build-arg ENVIRONMENT=production .
#
# Run:
#   docker run -p 3000:3000 movaly/frontend
#
# Autor: Manus AI
# Data: 2024-12-26
# ===============================

# ===============================
# ESTÁGIO 1: BASE
# ===============================
FROM node:20-alpine as base

# Argumentos de build
ARG ENVIRONMENT=development
ARG APP_VERSION=1.0.0
ARG REACT_APP_API_URL=http://localhost:8000
ARG REACT_APP_ENVIRONMENT=development

# Metadados da imagem
LABEL maintainer="Manus AI <dev@movaly.com>"
LABEL version="${APP_VERSION}"
LABEL description="Sistema Movaly - Frontend React"
LABEL environment="${ENVIRONMENT}"

# Variáveis de ambiente
ENV NODE_ENV=${ENVIRONMENT} \
    APP_VERSION=${APP_VERSION} \
    REACT_APP_API_URL=${REACT_APP_API_URL} \
    REACT_APP_ENVIRONMENT=${REACT_APP_ENVIRONMENT} \
    REACT_APP_VERSION=${APP_VERSION}

# Instalar dependências do sistema
RUN apk add --no-cache \
    # Dependências básicas
    curl \
    wget \
    git \
    # Dependências para compilação
    python3 \
    make \
    g++ \
    # Utilitários
    bash \
    && rm -rf /var/cache/apk/*

# Criar usuário não-root
RUN addgroup -g 1001 -S movaly && \
    adduser -S movaly -u 1001 -G movaly

# Criar diretórios da aplicação
RUN mkdir -p /app /app/logs \
    && chown -R movaly:movaly /app

# ===============================
# ESTÁGIO 2: DEPENDÊNCIAS
# ===============================
FROM base as dependencies

# Definir diretório de trabalho
WORKDIR /app

# Copiar arquivos de dependências
COPY package*.json ./

# Instalar dependências
RUN npm ci --only=production --silent && \
    npm cache clean --force

# ===============================
# ESTÁGIO 3: DESENVOLVIMENTO
# ===============================
FROM dependencies as development

# Instalar todas as dependências (incluindo dev)
RUN npm ci --silent && \
    npm cache clean --force

# Instalar ferramentas globais de desenvolvimento
RUN npm install -g \
    @storybook/cli \
    eslint \
    prettier

# Copiar código fonte
COPY --chown=movaly:movaly . .

# Mudar para usuário não-root
USER movaly

# Expor porta
EXPOSE 3000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:3000 || exit 1

# Comando padrão para desenvolvimento
CMD ["npm", "start"]

# ===============================
# ESTÁGIO 4: BUILD
# ===============================
FROM dependencies as build

# Copiar código fonte
COPY --chown=movaly:movaly . .

# Instalar dependências de desenvolvimento para build
RUN npm ci --silent && \
    npm cache clean --force

# Configurar variáveis de ambiente para build
ENV GENERATE_SOURCEMAP=false \
    INLINE_RUNTIME_CHUNK=false \
    IMAGE_INLINE_SIZE_LIMIT=0

# Executar build otimizado
RUN npm run build && \
    # Remover arquivos desnecessários
    rm -rf node_modules src public package*.json && \
    # Manter apenas o build
    ls -la build/

# ===============================
# ESTÁGIO 5: PRODUÇÃO
# ===============================
FROM nginx:alpine as production

# Metadados
LABEL stage="production"

# Instalar dependências
RUN apk add --no-cache \
    curl \
    bash \
    && rm -rf /var/cache/apk/*

# Criar usuário não-root
RUN addgroup -g 1001 -S movaly && \
    adduser -S movaly -u 1001 -G movaly

# Copiar build da aplicação
COPY --from=build --chown=movaly:movaly /app/build /usr/share/nginx/html

# Copiar configuração customizada do Nginx
COPY --chown=movaly:movaly nginx.conf /etc/nginx/nginx.conf
COPY --chown=movaly:movaly default.conf /etc/nginx/conf.d/default.conf

# Criar script de inicialização
RUN echo '#!/bin/bash\n\
set -e\n\
\n\
echo "🚀 Iniciando Movaly Frontend..."\n\
echo "Environment: $REACT_APP_ENVIRONMENT"\n\
echo "API URL: $REACT_APP_API_URL"\n\
echo "Version: $APP_VERSION"\n\
\n\
# Substituir variáveis de ambiente no build\n\
echo "🔧 Configurando variáveis de ambiente..."\n\
find /usr/share/nginx/html -name "*.js" -exec sed -i "s|REACT_APP_API_URL_PLACEHOLDER|$REACT_APP_API_URL|g" {} +\n\
find /usr/share/nginx/html -name "*.js" -exec sed -i "s|REACT_APP_ENVIRONMENT_PLACEHOLDER|$REACT_APP_ENVIRONMENT|g" {} +\n\
\n\
# Iniciar Nginx\n\
echo "🌟 Iniciando Nginx..."\n\
exec nginx -g "daemon off;"\n\
' > /docker-entrypoint.sh && chmod +x /docker-entrypoint.sh

# Expor porta
EXPOSE 80

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost/health || exit 1

# Comando padrão
CMD ["/docker-entrypoint.sh"]

# ===============================
# ESTÁGIO 6: TESTE
# ===============================
FROM dependencies as test

# Instalar dependências de teste
RUN npm ci --silent && \
    npm cache clean --force

# Instalar ferramentas de teste
RUN npm install -g \
    jest \
    @testing-library/react \
    @testing-library/jest-dom

# Copiar código fonte
COPY --chown=movaly:movaly . .

# Mudar para usuário não-root
USER movaly

# Comando para executar testes
CMD ["npm", "test", "--", "--coverage", "--watchAll=false"]

# ===============================
# ESTÁGIO FINAL
# ===============================
FROM ${ENVIRONMENT} as final

# Metadados finais
LABEL build.date="$(date -u +'%Y-%m-%dT%H:%M:%SZ')"
LABEL build.environment="${ENVIRONMENT}"

# ===============================
# CONFIGURAÇÕES NGINX PARA PRODUÇÃO
# ===============================

# Arquivo nginx.conf
RUN if [ "${ENVIRONMENT}" = "production" ]; then \
    echo 'user nginx;\n\
worker_processes auto;\n\
error_log /var/log/nginx/error.log warn;\n\
pid /var/run/nginx.pid;\n\
\n\
events {\n\
    worker_connections 1024;\n\
    use epoll;\n\
    multi_accept on;\n\
}\n\
\n\
http {\n\
    include /etc/nginx/mime.types;\n\
    default_type application/octet-stream;\n\
\n\
    # Logging\n\
    log_format main '\''$remote_addr - $remote_user [$time_local] "$request" '\''\n\
                    '\''$status $body_bytes_sent "$http_referer" '\''\n\
                    '\''"$http_user_agent" "$http_x_forwarded_for"'\'';\n\
    access_log /var/log/nginx/access.log main;\n\
\n\
    # Performance\n\
    sendfile on;\n\
    tcp_nopush on;\n\
    tcp_nodelay on;\n\
    keepalive_timeout 65;\n\
    types_hash_max_size 2048;\n\
\n\
    # Gzip\n\
    gzip on;\n\
    gzip_vary on;\n\
    gzip_min_length 1024;\n\
    gzip_proxied any;\n\
    gzip_comp_level 6;\n\
    gzip_types\n\
        text/plain\n\
        text/css\n\
        text/xml\n\
        text/javascript\n\
        application/json\n\
        application/javascript\n\
        application/xml+rss\n\
        application/atom+xml\n\
        image/svg+xml;\n\
\n\
    # Security headers\n\
    add_header X-Frame-Options DENY;\n\
    add_header X-Content-Type-Options nosniff;\n\
    add_header X-XSS-Protection "1; mode=block";\n\
    add_header Referrer-Policy "strict-origin-when-cross-origin";\n\
\n\
    include /etc/nginx/conf.d/*.conf;\n\
}\n\
' > /etc/nginx/nginx.conf; fi

# Arquivo default.conf
RUN if [ "${ENVIRONMENT}" = "production" ]; then \
    echo 'server {\n\
    listen 80;\n\
    server_name localhost;\n\
    root /usr/share/nginx/html;\n\
    index index.html;\n\
\n\
    # Security headers\n\
    add_header X-Frame-Options DENY;\n\
    add_header X-Content-Type-Options nosniff;\n\
    add_header X-XSS-Protection "1; mode=block";\n\
    add_header Referrer-Policy "strict-origin-when-cross-origin";\n\
\n\
    # Static files caching\n\
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {\n\
        expires 1y;\n\
        add_header Cache-Control "public, immutable";\n\
        access_log off;\n\
    }\n\
\n\
    # HTML files\n\
    location ~* \.html$ {\n\
        expires -1;\n\
        add_header Cache-Control "no-cache, no-store, must-revalidate";\n\
    }\n\
\n\
    # API proxy\n\
    location /api/ {\n\
        proxy_pass http://backend:8000;\n\
        proxy_set_header Host $host;\n\
        proxy_set_header X-Real-IP $remote_addr;\n\
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n\
        proxy_set_header X-Forwarded-Proto $scheme;\n\
    }\n\
\n\
    # Health check\n\
    location /health {\n\
        access_log off;\n\
        return 200 "healthy\n";\n\
        add_header Content-Type text/plain;\n\
    }\n\
\n\
    # React Router (SPA)\n\
    location / {\n\
        try_files $uri $uri/ /index.html;\n\
    }\n\
\n\
    # Error pages\n\
    error_page 404 /index.html;\n\
    error_page 500 502 503 504 /50x.html;\n\
    location = /50x.html {\n\
        root /usr/share/nginx/html;\n\
    }\n\
}\n\
' > /etc/nginx/conf.d/default.conf; fi

# ===============================
# VOLUMES E SINAIS
# ===============================

# Volumes recomendados
VOLUME ["/app/logs"]

# Sinais para graceful shutdown
STOPSIGNAL SIGTERM

# ===============================
# EXEMPLOS DE USO
# ===============================
#
# Build para desenvolvimento:
#   docker build -t movaly/frontend:dev --target development .
#
# Build para produção:
#   docker build -t movaly/frontend:prod --target production \
#     --build-arg REACT_APP_API_URL=https://api.movaly.com .
#
# Build para testes:
#   docker build -t movaly/frontend:test --target test .
#
# Run desenvolvimento:
#   docker run -p 3000:3000 -v $(pwd):/app movaly/frontend:dev
#
# Run produção:
#   docker run -p 80:80 movaly/frontend:prod
#
# Run testes:
#   docker run --rm movaly/frontend:test
#
# ===============================

# ===============================
# VARIÁVEIS DE AMBIENTE SUPORTADAS
# ===============================
#
# Build time:
#   REACT_APP_API_URL - URL da API backend
#   REACT_APP_ENVIRONMENT - Ambiente (development, staging, production)
#   REACT_APP_VERSION - Versão da aplicação
#   REACT_APP_GA_TRACKING_ID - Google Analytics ID
#   REACT_APP_SENTRY_DSN - Sentry DSN para monitoramento
#
# Runtime (produção):
#   NGINX_WORKER_PROCESSES - Número de workers Nginx
#   NGINX_WORKER_CONNECTIONS - Conexões por worker
#
# ===============================

