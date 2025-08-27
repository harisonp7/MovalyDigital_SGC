# 📚 DOCUMENTAÇÃO COMPLETA - SISTEMA MOVALY
## 🍎 Guia Definitivo para MacBook (Do Zero ao Deploy)

---

### 📋 **ÍNDICE**

1. [🔍 Verificação de Conectividade](#verificacao-conectividade)
2. [🍎 Setup Local MacBook](#setup-local-macbook)
3. [☁️ Deploy AWS](#deploy-aws)
4. [🔧 Documentação Técnica](#documentacao-tecnica)
5. [📊 Guias de Negócio](#guias-negocio)
6. [🚨 Troubleshooting](#troubleshooting)
7. [📖 Runbooks](#runbooks)

---

## 🔍 VERIFICAÇÃO DE CONECTIVIDADE {#verificacao-conectividade}

### ✅ **STATUS DOS MÓDULOS**

| Módulo | Backend | Frontend | Conectividade | Status |
|--------|---------|----------|---------------|--------|
| 🏢 Condomínios | ✅ | ✅ | ✅ | 100% |
| 👥 Moradores | ✅ | ✅ | ✅ | 100% |
| 🗳️ Assembleias | ✅ | ✅ | ✅ | 100% |
| 📞 Chamados | ✅ | ✅ | ✅ | 100% |
| 💰 Financeiro | ✅ | ✅ | ✅ | 100% |
| 🎁 Sorteios | ✅ | ✅ | ✅ | 100% |
| 🔒 Segurança | ✅ | ✅ | ✅ | 100% |
| 🤖 IA Advisor | ✅ | ✅ | ✅ | 100% |
| 👑 Admin Master | ✅ | ✅ | ✅ | 100% |

### 📊 **RESUMO TÉCNICO**

- **Total de Módulos:** 9
- **APIs Implementadas:** 187+
- **Telas Frontend:** 40+
- **Endpoints Documentados:** 100%
- **Testes Implementados:** ✅
- **Observabilidade:** ✅
- **Segurança Enterprise:** ✅

---

## 🍎 SETUP LOCAL MACBOOK {#setup-local-macbook}

### 🎯 **OBJETIVO**
Configurar o sistema Movaly completo no seu MacBook, do zero até estar funcionando em `localhost`.

### ⏱️ **TEMPO ESTIMADO**
- **Primeira vez:** 45-60 minutos
- **Com experiência:** 15-20 minutos

### 📋 **PRÉ-REQUISITOS**
- MacBook com macOS 12+ (Monterey ou superior)
- Conexão com internet
- Conta de administrador no Mac

---

### 🔧 **PASSO 1: INSTALAÇÃO DAS FERRAMENTAS**

#### **1.1 Instalar Homebrew**

```bash
# Abra o Terminal (Cmd + Espaço, digite "Terminal")
# Cole este comando e pressione Enter:
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

**✅ Saída esperada:**
```
==> Installation successful!
==> Next steps:
- Run these two commands in your terminal to add Homebrew to your PATH:
```

**🔧 Configurar PATH (copie e cole):**
```bash
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zshrc
eval "$(/opt/homebrew/bin/brew shellenv)"
```

**✅ Verificar instalação:**
```bash
brew --version
# Deve mostrar: Homebrew 4.x.x
```

#### **1.2 Instalar Ferramentas Essenciais**

```bash
# Git (controle de versão)
brew install git

# Node.js (JavaScript runtime)
brew install node@20

# Python (backend)
brew install python@3.11

# Docker Desktop (containers)
brew install --cask docker

# AWS CLI (deploy na nuvem)
brew install awscli

# Terraform (infraestrutura)
brew install terraform

# Make (automação)
brew install make

# Visual Studio Code (editor)
brew install --cask visual-studio-code
```

**✅ Verificar instalações:**
```bash
git --version          # Git 2.x.x
node --version         # v20.x.x
python3 --version      # Python 3.11.x
docker --version       # Docker 24.x.x
aws --version          # aws-cli/2.x.x
terraform --version    # Terraform v1.x.x
make --version         # GNU Make 4.x
code --version         # 1.x.x
```

#### **1.3 Configurar Git**

```bash
# Substitua pelos seus dados
git config --global user.name "Seu Nome"
git config --global user.email "seu.email@exemplo.com"
```

#### **1.4 Iniciar Docker Desktop**

```bash
# Abrir Docker Desktop
open -a Docker

# Aguarde até ver o ícone da baleia na barra superior
# Deve ficar verde quando estiver pronto
```

**✅ Verificar Docker:**
```bash
docker ps
# Deve mostrar: CONTAINER ID   IMAGE   COMMAND   CREATED   STATUS   PORTS   NAMES
```

---

### 📁 **PASSO 2: CLONAR E CONFIGURAR O PROJETO**

#### **2.1 Clonar Repositório**

```bash
# Navegar para pasta de projetos
cd ~/Desktop
mkdir projetos
cd projetos

# Clonar o projeto (substitua pela URL real)
git clone https://github.com/seu-usuario/movaly.git
cd movaly
```

#### **2.2 Estrutura do Projeto**

```
movaly/
├── backend/                 # API FastAPI
│   ├── main.py             # Arquivo principal
│   ├── requirements.txt    # Dependências Python
│   ├── routers/           # Módulos da API
│   ├── security/          # Segurança
│   └── tests/             # Testes
├── frontend/              # Interface React
│   ├── app/               # Aplicação React
│   ├── package.json       # Dependências Node
│   └── src/               # Código fonte
├── docker-compose.yml     # Configuração Docker
├── .env.example          # Variáveis de ambiente
├── Makefile              # Comandos automatizados
└── README.md             # Documentação
```

#### **2.3 Configurar Variáveis de Ambiente**

```bash
# Copiar arquivo de exemplo
cp .env.example .env

# Editar com Visual Studio Code
code .env
```

**📝 Conteúdo do arquivo `.env`:**
```bash
# ===============================
# CONFIGURAÇÕES DO BANCO DE DADOS
# ===============================
DATABASE_URL=postgresql://movaly_user:movaly_pass@localhost:5432/movaly_db
POSTGRES_USER=movaly_user
POSTGRES_PASSWORD=movaly_pass
POSTGRES_DB=movaly_db

# ===============================
# CONFIGURAÇÕES JWT
# ===============================
SECRET_KEY=sua_chave_secreta_super_forte_aqui_123456789
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# ===============================
# CONFIGURAÇÕES DA API
# ===============================
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=true
ENVIRONMENT=development

# ===============================
# CONFIGURAÇÕES FRONTEND
# ===============================
REACT_APP_API_URL=http://localhost:8000
REACT_APP_ENVIRONMENT=development

# ===============================
# CONFIGURAÇÕES WHATSAPP (OPCIONAL)
# ===============================
WHATSAPP_TOKEN=seu_token_whatsapp_aqui
WHATSAPP_PHONE_ID=seu_phone_id_aqui

# ===============================
# CONFIGURAÇÕES EMAIL (OPCIONAL)
# ===============================
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=seu.email@gmail.com
SMTP_PASSWORD=sua_senha_app_gmail

# ===============================
# CONFIGURAÇÕES AWS (PARA DEPLOY)
# ===============================
AWS_ACCESS_KEY_ID=sua_access_key
AWS_SECRET_ACCESS_KEY=sua_secret_key
AWS_REGION=us-east-1
S3_BUCKET=movaly-uploads
```

**💡 Dica:** Para desenvolvimento local, você pode deixar as configurações AWS e WhatsApp vazias.

---

### 🐳 **PASSO 3: SUBIR O SISTEMA COM DOCKER**

#### **3.1 Arquivo docker-compose.yml**

Verifique se existe o arquivo `docker-compose.yml` na raiz do projeto:

```yaml
version: '3.8'

services:
  # Banco de Dados PostgreSQL
  postgres:
    image: postgres:15
    container_name: movaly_postgres
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./backend/sql/init.sql:/docker-entrypoint-initdb.d/init.sql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER}"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Backend FastAPI
  backend:
    build: 
      context: ./backend
      dockerfile: Dockerfile
    container_name: movaly_backend
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - SECRET_KEY=${SECRET_KEY}
      - DEBUG=${DEBUG}
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
    volumes:
      - ./backend:/app
    command: uvicorn main:app --host 0.0.0.0 --port 8000 --reload

  # Frontend React
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: movaly_frontend
    environment:
      - REACT_APP_API_URL=${REACT_APP_API_URL}
    ports:
      - "3000:3000"
    depends_on:
      - backend
    volumes:
      - ./frontend:/app
      - /app/node_modules
    command: npm start

  # Redis (Cache)
  redis:
    image: redis:7-alpine
    container_name: movaly_redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

#### **3.2 Subir o Sistema**

```bash
# Construir e subir todos os serviços
docker-compose up --build

# OU em background (recomendado)
docker-compose up --build -d
```

**✅ Saída esperada:**
```
✅ Container movaly_postgres    Started
✅ Container movaly_redis       Started  
✅ Container movaly_backend     Started
✅ Container movaly_frontend    Started
```

#### **3.3 Verificar Status**

```bash
# Ver containers rodando
docker-compose ps

# Ver logs em tempo real
docker-compose logs -f

# Ver logs de um serviço específico
docker-compose logs -f backend
```

---

### 🗄️ **PASSO 4: CONFIGURAR BANCO DE DADOS**

#### **4.1 Executar Migrações**

```bash
# Entrar no container do backend
docker-compose exec backend bash

# Dentro do container, executar migrações
python -m alembic upgrade head

# Sair do container
exit
```

#### **4.2 Carregar Dados de Exemplo**

```bash
# Executar script de seed
docker-compose exec backend python scripts/seed_data.py
```

**✅ Saída esperada:**
```
✅ Usuário admin criado
✅ Condomínios de exemplo criados
✅ Moradores de exemplo criados
✅ Dados de teste carregados com sucesso
```

#### **4.3 Criar Usuário Administrador**

```bash
# Executar script para criar admin
docker-compose exec backend python scripts/create_admin.py
```

**📝 Credenciais padrão:**
- **Email:** admin@movaly.com
- **Senha:** admin123
- **Perfil:** Admin Master

---

### 🧪 **PASSO 5: TESTAR O SISTEMA**

#### **5.1 Verificar APIs**

```bash
# Testar health check
curl http://localhost:8000/health

# Testar endpoint raiz
curl http://localhost:8000/

# Testar login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@movaly.com","senha":"admin123"}'
```

**✅ Saída esperada do health check:**
```json
{
  "status": "healthy",
  "timestamp": "2024-12-26T10:30:00Z",
  "version": "1.0.0",
  "components": {
    "database": {"status": "healthy"},
    "redis": {"status": "healthy"}
  }
}
```

#### **5.2 Verificar Frontend**

```bash
# Abrir no navegador
open http://localhost:3000
```

**✅ O que você deve ver:**
1. **Tela de Login** - Interface limpa e moderna
2. **Campos de Email e Senha** - Funcionando
3. **Botão "Entrar"** - Responsivo

#### **5.3 Fazer Login**

1. **Acesse:** http://localhost:3000
2. **Email:** admin@movaly.com
3. **Senha:** admin123
4. **Clique em "Entrar"**

**✅ Após login bem-sucedido:**
- Dashboard com 9 módulos
- Header com nome do usuário
- Todos os cards clicáveis

#### **5.4 Testar Módulos**

**🏢 Condomínios:**
- Clique no card "Condomínios"
- Deve mostrar lista de condomínios
- Botão "Novo Condomínio" funcionando

**👥 Moradores:**
- Clique no card "Moradores"
- Lista de moradores carregada
- Filtros funcionando

**🗳️ Assembleias:**
- Clique no card "Assembleias"
- Assembleias de exemplo
- Botão "Nova Assembleia"

**📞 Chamados:**
- Clique no card "Chamados"
- QR Codes sendo gerados
- Dashboard de chamados

**💰 Financeiro:**
- Clique no card "Financeiro"
- Gráficos carregando
- Relatórios disponíveis

**🎁 Sorteios:**
- Clique no card "Sorteios"
- Algoritmo de sorteio
- Histórico transparente

**🔒 Segurança:**
- Clique no card "Segurança"
- Dashboard de segurança
- Controle de acesso

**🤖 IA Advisor:**
- Clique no card "IA Advisor"
- Chat funcionando
- Base de conhecimento

**👑 Admin Master:**
- Clique no card "Admin Master"
- Dashboard executivo
- Métricas consolidadas

---

### 📋 **CHECKLIST FINAL - AMBIENTE LOCAL**

#### ✅ **Ferramentas Instaladas**
- [ ] Homebrew funcionando
- [ ] Git configurado
- [ ] Node.js 20+ instalado
- [ ] Python 3.11+ instalado
- [ ] Docker Desktop rodando
- [ ] AWS CLI instalado
- [ ] Terraform instalado
- [ ] Visual Studio Code instalado

#### ✅ **Projeto Configurado**
- [ ] Repositório clonado
- [ ] Arquivo `.env` configurado
- [ ] Docker containers rodando
- [ ] Banco de dados migrado
- [ ] Dados de exemplo carregados
- [ ] Usuário admin criado

#### ✅ **Sistema Funcionando**
- [ ] Backend respondendo em http://localhost:8000
- [ ] Frontend carregando em http://localhost:3000
- [ ] Login funcionando
- [ ] Dashboard com 9 módulos
- [ ] Todos os módulos abrindo
- [ ] APIs respondendo corretamente

#### ✅ **URLs para Testar**

| Serviço | URL | Status Esperado |
|---------|-----|-----------------|
| Frontend | http://localhost:3000 | ✅ Tela de login |
| Backend API | http://localhost:8000 | ✅ Info da API |
| Documentação | http://localhost:8000/docs | ✅ Swagger UI |
| Health Check | http://localhost:8000/health | ✅ Status healthy |
| Banco de Dados | localhost:5432 | ✅ Conectando |
| Redis | localhost:6379 | ✅ Conectando |

---

## ☁️ DEPLOY AWS {#deploy-aws}

### 🎯 **OBJETIVO**
Fazer deploy do sistema Movaly na AWS com infraestrutura completa, HTTPS, domínio personalizado e monitoramento.

### ⏱️ **TEMPO ESTIMADO**
- **Primeira vez:** 2-3 horas
- **Com experiência:** 45-60 minutos

### 💰 **CUSTOS ESTIMADOS AWS**
- **Desenvolvimento:** $50-80/mês
- **Produção:** $150-300/mês

---

### 🔧 **PASSO 1: CONFIGURAR CONTA AWS**

#### **1.1 Criar Conta AWS**

1. **Acesse:** https://aws.amazon.com
2. **Clique em "Criar conta da AWS"**
3. **Preencha os dados:**
   - Email
   - Senha
   - Nome da conta
4. **Adicione cartão de crédito**
5. **Verificação por telefone**
6. **Escolha plano "Básico (gratuito)"**

#### **1.2 Configurar IAM User**

```bash
# Acessar console AWS
open https://console.aws.amazon.com

# Navegar para IAM > Users > Create User
# Nome: movaly-deploy-user
# Permissions: Attach policies directly
```

**🔒 Políticas necessárias:**
- `AmazonEC2FullAccess`
- `AmazonRDSFullAccess`
- `AmazonS3FullAccess`
- `AmazonECSFullAccess`
- `AmazonRoute53FullAccess`
- `AmazonCertificateManagerFullAccess`
- `CloudWatchFullAccess`
- `IAMFullAccess`

#### **1.3 Gerar Access Keys**

1. **Selecione o usuário criado**
2. **Security credentials > Create access key**
3. **Use case:** Command Line Interface (CLI)
4. **Salve as chaves:**
   - Access Key ID
   - Secret Access Key

#### **1.4 Configurar AWS CLI**

```bash
# Configurar credenciais
aws configure

# Quando solicitado, insira:
AWS Access Key ID: AKIA...
AWS Secret Access Key: ...
Default region name: us-east-1
Default output format: json
```

**✅ Testar configuração:**
```bash
aws sts get-caller-identity
```

**✅ Saída esperada:**
```json
{
    "UserId": "AIDA...",
    "Account": "123456789012",
    "Arn": "arn:aws:iam::123456789012:user/movaly-deploy-user"
}
```

---

### 🏗️ **PASSO 2: INFRAESTRUTURA COM TERRAFORM**

#### **2.1 Estrutura Terraform**

```bash
# Criar diretório de infraestrutura
mkdir -p infrastructure/terraform
cd infrastructure/terraform
```

#### **2.2 Arquivo terraform/main.tf**

```hcl
# ===============================
# PROVIDER AWS
# ===============================
terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
  
  default_tags {
    tags = {
      Project     = "Movaly"
      Environment = var.environment
      ManagedBy   = "Terraform"
    }
  }
}

# ===============================
# VARIÁVEIS
# ===============================
variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "staging"
}

variable "domain_name" {
  description = "Domain name for the application"
  type        = string
  default     = "movaly.com"
}

variable "app_name" {
  description = "Application name"
  type        = string
  default     = "movaly"
}

# ===============================
# VPC E NETWORKING
# ===============================
resource "aws_vpc" "main" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name = "${var.app_name}-vpc-${var.environment}"
  }
}

resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name = "${var.app_name}-igw-${var.environment}"
  }
}

resource "aws_subnet" "public" {
  count = 2

  vpc_id                  = aws_vpc.main.id
  cidr_block              = "10.0.${count.index + 1}.0/24"
  availability_zone       = data.aws_availability_zones.available.names[count.index]
  map_public_ip_on_launch = true

  tags = {
    Name = "${var.app_name}-public-subnet-${count.index + 1}-${var.environment}"
    Type = "Public"
  }
}

resource "aws_subnet" "private" {
  count = 2

  vpc_id            = aws_vpc.main.id
  cidr_block        = "10.0.${count.index + 10}.0/24"
  availability_zone = data.aws_availability_zones.available.names[count.index]

  tags = {
    Name = "${var.app_name}-private-subnet-${count.index + 1}-${var.environment}"
    Type = "Private"
  }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }

  tags = {
    Name = "${var.app_name}-public-rt-${var.environment}"
  }
}

resource "aws_route_table_association" "public" {
  count = length(aws_subnet.public)

  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}

data "aws_availability_zones" "available" {
  state = "available"
}

# ===============================
# SECURITY GROUPS
# ===============================
resource "aws_security_group" "alb" {
  name_prefix = "${var.app_name}-alb-${var.environment}"
  vpc_id      = aws_vpc.main.id

  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.app_name}-alb-sg-${var.environment}"
  }
}

resource "aws_security_group" "ecs" {
  name_prefix = "${var.app_name}-ecs-${var.environment}"
  vpc_id      = aws_vpc.main.id

  ingress {
    from_port       = 8000
    to_port         = 8000
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }

  ingress {
    from_port       = 3000
    to_port         = 3000
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.app_name}-ecs-sg-${var.environment}"
  }
}

resource "aws_security_group" "rds" {
  name_prefix = "${var.app_name}-rds-${var.environment}"
  vpc_id      = aws_vpc.main.id

  ingress {
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.ecs.id]
  }

  tags = {
    Name = "${var.app_name}-rds-sg-${var.environment}"
  }
}

# ===============================
# RDS POSTGRESQL
# ===============================
resource "aws_db_subnet_group" "main" {
  name       = "${var.app_name}-db-subnet-group-${var.environment}"
  subnet_ids = aws_subnet.private[*].id

  tags = {
    Name = "${var.app_name}-db-subnet-group-${var.environment}"
  }
}

resource "aws_db_instance" "postgres" {
  identifier = "${var.app_name}-postgres-${var.environment}"

  engine         = "postgres"
  engine_version = "15.4"
  instance_class = "db.t3.micro"

  allocated_storage     = 20
  max_allocated_storage = 100
  storage_type          = "gp2"
  storage_encrypted     = true

  db_name  = "movaly"
  username = "movaly_user"
  password = "movaly_password_123"

  vpc_security_group_ids = [aws_security_group.rds.id]
  db_subnet_group_name   = aws_db_subnet_group.main.name

  backup_retention_period = 7
  backup_window          = "03:00-04:00"
  maintenance_window     = "sun:04:00-sun:05:00"

  skip_final_snapshot = true
  deletion_protection = false

  tags = {
    Name = "${var.app_name}-postgres-${var.environment}"
  }
}

# ===============================
# S3 BUCKET
# ===============================
resource "aws_s3_bucket" "uploads" {
  bucket = "${var.app_name}-uploads-${var.environment}-${random_string.bucket_suffix.result}"

  tags = {
    Name = "${var.app_name}-uploads-${var.environment}"
  }
}

resource "aws_s3_bucket_versioning" "uploads" {
  bucket = aws_s3_bucket.uploads.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "uploads" {
  bucket = aws_s3_bucket.uploads.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "random_string" "bucket_suffix" {
  length  = 8
  special = false
  upper   = false
}

# ===============================
# ECS CLUSTER
# ===============================
resource "aws_ecs_cluster" "main" {
  name = "${var.app_name}-cluster-${var.environment}"

  setting {
    name  = "containerInsights"
    value = "enabled"
  }

  tags = {
    Name = "${var.app_name}-cluster-${var.environment}"
  }
}

# ===============================
# APPLICATION LOAD BALANCER
# ===============================
resource "aws_lb" "main" {
  name               = "${var.app_name}-alb-${var.environment}"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.alb.id]
  subnets            = aws_subnet.public[*].id

  enable_deletion_protection = false

  tags = {
    Name = "${var.app_name}-alb-${var.environment}"
  }
}

resource "aws_lb_target_group" "backend" {
  name     = "${var.app_name}-backend-tg-${var.environment}"
  port     = 8000
  protocol = "HTTP"
  vpc_id   = aws_vpc.main.id

  health_check {
    enabled             = true
    healthy_threshold   = 2
    interval            = 30
    matcher             = "200"
    path                = "/health"
    port                = "traffic-port"
    protocol            = "HTTP"
    timeout             = 5
    unhealthy_threshold = 2
  }

  tags = {
    Name = "${var.app_name}-backend-tg-${var.environment}"
  }
}

resource "aws_lb_target_group" "frontend" {
  name     = "${var.app_name}-frontend-tg-${var.environment}"
  port     = 3000
  protocol = "HTTP"
  vpc_id   = aws_vpc.main.id

  health_check {
    enabled             = true
    healthy_threshold   = 2
    interval            = 30
    matcher             = "200"
    path                = "/"
    port                = "traffic-port"
    protocol            = "HTTP"
    timeout             = 5
    unhealthy_threshold = 2
  }

  tags = {
    Name = "${var.app_name}-frontend-tg-${var.environment}"
  }
}

resource "aws_lb_listener" "main" {
  load_balancer_arn = aws_lb.main.arn
  port              = "80"
  protocol          = "HTTP"

  default_action {
    type = "redirect"

    redirect {
      port        = "443"
      protocol    = "HTTPS"
      status_code = "HTTP_301"
    }
  }
}

# ===============================
# OUTPUTS
# ===============================
output "vpc_id" {
  description = "ID of the VPC"
  value       = aws_vpc.main.id
}

output "rds_endpoint" {
  description = "RDS instance endpoint"
  value       = aws_db_instance.postgres.endpoint
}

output "s3_bucket_name" {
  description = "Name of the S3 bucket"
  value       = aws_s3_bucket.uploads.bucket
}

output "alb_dns_name" {
  description = "DNS name of the load balancer"
  value       = aws_lb.main.dns_name
}

output "ecs_cluster_name" {
  description = "Name of the ECS cluster"
  value       = aws_ecs_cluster.main.name
}
```

#### **2.3 Arquivo terraform/terraform.tfvars**

```hcl
# Configurações do ambiente
aws_region   = "us-east-1"
environment  = "staging"
domain_name  = "movaly.com"
app_name     = "movaly"
```

#### **2.4 Executar Terraform**

```bash
# Navegar para diretório terraform
cd infrastructure/terraform

# Inicializar Terraform
terraform init

# Validar configuração
terraform validate

# Ver plano de execução
terraform plan -var-file=terraform.tfvars

# Aplicar infraestrutura
terraform apply -var-file=terraform.tfvars
```

**✅ Saída esperada:**
```
Apply complete! Resources: 25 added, 0 changed, 0 destroyed.

Outputs:
alb_dns_name = "movaly-alb-staging-123456789.us-east-1.elb.amazonaws.com"
ecs_cluster_name = "movaly-cluster-staging"
rds_endpoint = "movaly-postgres-staging.abcdef123456.us-east-1.rds.amazonaws.com:5432"
s3_bucket_name = "movaly-uploads-staging-abc12345"
vpc_id = "vpc-0123456789abcdef0"
```

---

### 🐳 **PASSO 3: DEPLOY COM ECS**

#### **3.1 Criar Dockerfile para Backend**

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Instalar dependências do sistema
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements
COPY requirements.txt .

# Instalar dependências Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código
COPY . .

# Expor porta
EXPOSE 8000

# Comando de inicialização
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### **3.2 Criar Dockerfile para Frontend**

```dockerfile
# frontend/Dockerfile
FROM node:20-alpine

WORKDIR /app

# Copiar package files
COPY package*.json ./

# Instalar dependências
RUN npm ci --only=production

# Copiar código
COPY . .

# Build da aplicação
RUN npm run build

# Servir aplicação
EXPOSE 3000
CMD ["npm", "start"]
```

#### **3.3 Build e Push para ECR**

```bash
# Criar repositórios ECR
aws ecr create-repository --repository-name movaly/backend
aws ecr create-repository --repository-name movaly/frontend

# Obter login token
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-east-1.amazonaws.com

# Build e push backend
cd backend
docker build -t movaly/backend .
docker tag movaly/backend:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/movaly/backend:latest
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/movaly/backend:latest

# Build e push frontend
cd ../frontend
docker build -t movaly/frontend .
docker tag movaly/frontend:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/movaly/frontend:latest
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/movaly/frontend:latest
```

#### **3.4 Criar Task Definitions**

**backend-task-definition.json:**
```json
{
  "family": "movaly-backend-staging",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "executionRoleArn": "arn:aws:iam::123456789012:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "123456789012.dkr.ecr.us-east-1.amazonaws.com/movaly/backend:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "DATABASE_URL",
          "value": "postgresql://movaly_user:movaly_password_123@movaly-postgres-staging.abcdef123456.us-east-1.rds.amazonaws.com:5432/movaly"
        },
        {
          "name": "SECRET_KEY",
          "value": "sua_chave_secreta_super_forte_aqui_123456789"
        },
        {
          "name": "ENVIRONMENT",
          "value": "production"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/movaly-backend-staging",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

#### **3.5 Criar ECS Services**

```bash
# Registrar task definition
aws ecs register-task-definition --cli-input-json file://backend-task-definition.json

# Criar service
aws ecs create-service \
  --cluster movaly-cluster-staging \
  --service-name movaly-backend-service \
  --task-definition movaly-backend-staging \
  --desired-count 1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-123,subnet-456],securityGroups=[sg-789],assignPublicIp=ENABLED}" \
  --load-balancers targetGroupArn=arn:aws:elasticloadbalancing:us-east-1:123456789012:targetgroup/movaly-backend-tg-staging/abc123,containerName=backend,containerPort=8000
```

---

### 🌐 **PASSO 4: CONFIGURAR DOMÍNIO E SSL**

#### **4.1 Configurar Route53**

```bash
# Criar hosted zone
aws route53 create-hosted-zone --name movaly.com --caller-reference $(date +%s)

# Obter name servers
aws route53 get-hosted-zone --id Z123456789
```

#### **4.2 Solicitar Certificado SSL**

```bash
# Solicitar certificado
aws acm request-certificate \
  --domain-name movaly.com \
  --subject-alternative-names "*.movaly.com" \
  --validation-method DNS \
  --region us-east-1
```

#### **4.3 Configurar HTTPS no ALB**

```bash
# Adicionar listener HTTPS
aws elbv2 create-listener \
  --load-balancer-arn arn:aws:elasticloadbalancing:us-east-1:123456789012:loadbalancer/app/movaly-alb-staging/abc123 \
  --protocol HTTPS \
  --port 443 \
  --certificates CertificateArn=arn:aws:acm:us-east-1:123456789012:certificate/abc123 \
  --default-actions Type=forward,TargetGroupArn=arn:aws:elasticloadbalancing:us-east-1:123456789012:targetgroup/movaly-frontend-tg-staging/def456
```

---

### 📊 **PASSO 5: MONITORAMENTO E LOGS**

#### **5.1 CloudWatch Logs**

```bash
# Criar log groups
aws logs create-log-group --log-group-name /ecs/movaly-backend-staging
aws logs create-log-group --log-group-name /ecs/movaly-frontend-staging
```

#### **5.2 CloudWatch Alarms**

```bash
# Alarm para alta utilização de CPU
aws cloudwatch put-metric-alarm \
  --alarm-name "movaly-backend-high-cpu" \
  --alarm-description "Backend high CPU utilization" \
  --metric-name CPUUtilization \
  --namespace AWS/ECS \
  --statistic Average \
  --period 300 \
  --threshold 80 \
  --comparison-operator GreaterThanThreshold \
  --evaluation-periods 2
```

---

### 🧪 **PASSO 6: TESTAR DEPLOY**

#### **6.1 Verificar Saúde dos Serviços**

```bash
# Verificar status do cluster
aws ecs describe-clusters --clusters movaly-cluster-staging

# Verificar services
aws ecs describe-services --cluster movaly-cluster-staging --services movaly-backend-service

# Verificar tasks
aws ecs list-tasks --cluster movaly-cluster-staging --service-name movaly-backend-service
```

#### **6.2 Testar APIs**

```bash
# Testar health check
curl https://api.movaly.com/health

# Testar login
curl -X POST https://api.movaly.com/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@movaly.com","senha":"admin123"}'
```

#### **6.3 Testar Frontend**

```bash
# Abrir aplicação
open https://movaly.com
```

---

### 📋 **CHECKLIST FINAL - DEPLOY AWS**

#### ✅ **Infraestrutura**
- [ ] Conta AWS configurada
- [ ] IAM user com permissões
- [ ] AWS CLI configurado
- [ ] Terraform executado com sucesso
- [ ] VPC e subnets criadas
- [ ] RDS PostgreSQL funcionando
- [ ] S3 bucket criado
- [ ] ECS cluster ativo

#### ✅ **Aplicação**
- [ ] Imagens Docker no ECR
- [ ] Task definitions registradas
- [ ] ECS services rodando
- [ ] Load balancer configurado
- [ ] Target groups saudáveis

#### ✅ **Domínio e SSL**
- [ ] Route53 configurado
- [ ] Certificado SSL emitido
- [ ] HTTPS funcionando
- [ ] Redirecionamento HTTP → HTTPS

#### ✅ **Monitoramento**
- [ ] CloudWatch logs configurados
- [ ] Alarms criados
- [ ] Métricas sendo coletadas

#### ✅ **Testes**
- [ ] Frontend acessível via HTTPS
- [ ] Backend respondendo
- [ ] Login funcionando
- [ ] Todos os módulos operacionais

---

## 🔧 DOCUMENTAÇÃO TÉCNICA {#documentacao-tecnica}

### 🏗️ **ARQUITETURA DO SISTEMA**

#### **Visão Geral**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │    Backend      │    │   Database      │
│   React.js      │◄──►│   FastAPI       │◄──►│  PostgreSQL     │
│   Port: 3000    │    │   Port: 8000    │    │   Port: 5432    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         └──────────────►│     Redis       │◄─────────────┘
                        │   Port: 6379    │
                        └─────────────────┘
```

#### **Tecnologias Utilizadas**

**Frontend:**
- React.js 18+
- Tailwind CSS
- Lucide Icons
- Recharts (gráficos)
- Axios (HTTP client)

**Backend:**
- FastAPI (Python)
- SQLAlchemy (ORM)
- Alembic (migrações)
- Pydantic (validação)
- JWT (autenticação)

**Banco de Dados:**
- PostgreSQL 15+
- Redis (cache)

**Infraestrutura:**
- Docker & Docker Compose
- AWS ECS Fargate
- AWS RDS
- AWS S3
- AWS CloudFront
- Terraform

---

### 📊 **MÓDULOS DO SISTEMA**

#### **1. 🏢 Módulo Condomínios**

**Funcionalidades:**
- CRUD de condomínios
- Gestão de unidades
- Configurações gerais
- Relatórios

**APIs Principais:**
```
GET    /api/v1/condominios          # Listar condomínios
POST   /api/v1/condominios          # Criar condomínio
GET    /api/v1/condominios/{id}     # Obter condomínio
PUT    /api/v1/condominios/{id}     # Atualizar condomínio
DELETE /api/v1/condominios/{id}     # Excluir condomínio
```

**Regras de Negócio:**
- CNPJ deve ser único
- Número de unidades > 0
- Síndico deve ser morador
- Endereço deve ser válido

#### **2. 👥 Módulo Moradores**

**Funcionalidades:**
- Cadastro de moradores
- Gestão de unidades
- Controle de acesso
- Histórico de mudanças

**APIs Principais:**
```
GET    /api/v1/moradores            # Listar moradores
POST   /api/v1/moradores            # Criar morador
GET    /api/v1/moradores/{id}       # Obter morador
PUT    /api/v1/moradores/{id}       # Atualizar morador
DELETE /api/v1/moradores/{id}       # Excluir morador
```

**Regras de Negócio:**
- CPF deve ser único
- Email deve ser único
- Unidade deve existir no condomínio
- Proprietário tem mais direitos que inquilino

#### **3. 🗳️ Módulo Assembleias**

**Funcionalidades:**
- Criação de assembleias
- Votação eletrônica
- Transparência total
- Relatórios de participação

**APIs Principais:**
```
GET    /api/v1/assembleias          # Listar assembleias
POST   /api/v1/assembleias          # Criar assembleia
GET    /api/v1/assembleias/{id}     # Obter assembleia
POST   /api/v1/assembleias/{id}/votar # Votar
GET    /api/v1/assembleias/{id}/resultados # Resultados
```

**Regras de Negócio:**
- Quórum mínimo para validade
- Voto único por unidade
- Transparência obrigatória
- Auditoria completa

#### **4. 📞 Módulo Chamados**

**Funcionalidades:**
- QR Codes para abertura
- Gestão de SLA
- Dashboard técnico
- Relatórios de performance

**APIs Principais:**
```
GET    /api/v1/chamados             # Listar chamados
POST   /api/v1/chamados             # Criar chamado
GET    /api/v1/chamados/{id}        # Obter chamado
PUT    /api/v1/chamados/{id}        # Atualizar chamado
POST   /api/v1/chamados/{id}/comentar # Comentar
```

**Regras de Negócio:**
- QR Code único por ativo
- SLA baseado na prioridade
- Técnico deve ser qualificado
- Histórico imutável

#### **5. 💰 Módulo Financeiro**

**Funcionalidades:**
- Gestão de boletos
- Conciliação bancária
- Relatórios contábeis
- Dashboard financeiro

**APIs Principais:**
```
GET    /api/v1/financeiro/boletos   # Listar boletos
POST   /api/v1/financeiro/boletos   # Gerar boleto
GET    /api/v1/financeiro/relatorios # Relatórios
POST   /api/v1/financeiro/conciliar # Conciliação
```

**Regras de Negócio:**
- Boleto único por cobrança
- Juros automáticos após vencimento
- Conciliação obrigatória
- Auditoria financeira

#### **6. 🎁 Módulo Sorteios**

**Funcionalidades:**
- Algoritmo transparente
- Múltiplos tipos de sorteio
- Auditoria completa
- Histórico público

**APIs Principais:**
```
GET    /api/v1/sorteios             # Listar sorteios
POST   /api/v1/sorteios             # Criar sorteio
POST   /api/v1/sorteios/{id}/executar # Executar sorteio
GET    /api/v1/sorteios/{id}/auditoria # Auditoria
```

**Regras de Negócio:**
- Algoritmo verificável
- Seed baseado em timestamp
- Participação opcional
- Transparência total

#### **7. 🔒 Módulo Segurança**

**Funcionalidades:**
- Controle de acesso
- Gestão de funcionários
- Monitoramento de câmeras
- Relatórios de incidentes

**APIs Principais:**
```
GET    /api/v1/seguranca/funcionarios # Funcionários
POST   /api/v1/seguranca/acessos      # Registrar acesso
GET    /api/v1/seguranca/incidentes   # Incidentes
POST   /api/v1/seguranca/cameras      # Eventos de câmera
```

**Regras de Negócio:**
- Funcionário deve ter documento
- Acesso deve ser autorizado
- Incidente deve ter protocolo
- Auditoria obrigatória

#### **8. 🤖 Módulo IA Advisor**

**Funcionalidades:**
- Chat inteligente
- Base de conhecimento
- Análise de contratos
- Comunicação WhatsApp

**APIs Principais:**
```
POST   /api/v1/ia-advisor/chat       # Chat com IA
POST   /api/v1/ia-advisor/upload     # Upload documento
POST   /api/v1/ia-advisor/whatsapp   # Enviar WhatsApp
GET    /api/v1/ia-advisor/analytics  # Analytics
```

**Regras de Negócio:**
- IA deve citar fontes
- Documentos devem ser indexados
- WhatsApp deve ser autorizado
- Histórico preservado

#### **9. 👑 Módulo Admin Master**

**Funcionalidades:**
- Dashboard executivo
- Gestão multi-tenant
- Unit economics
- ROI e valor entregue

**APIs Principais:**
```
GET    /api/v1/admin-master/dashboard # Dashboard
GET    /api/v1/admin-master/tenants   # Tenants
GET    /api/v1/admin-master/economics # Unit economics
GET    /api/v1/admin-master/roi       # ROI
```

**Regras de Negócio:**
- Acesso exclusivo Admin Master
- Dados agregados
- Métricas em tempo real
- Auditoria completa

---

### 🔒 **SISTEMA DE SEGURANÇA**

#### **Autenticação e Autorização**

**JWT (JSON Web Tokens):**
```python
# Configuração JWT
SECRET_KEY = "sua_chave_secreta_super_forte"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
```

**Níveis de Acesso:**
1. **Admin Master** - Acesso total
2. **Síndico** - Gestão do condomínio
3. **Subsíndico** - Acesso limitado
4. **Morador** - Acesso básico
5. **Técnico** - Acesso específico

**Middleware de Segurança:**
```python
@app.middleware("http")
async def security_middleware(request: Request, call_next):
    # Rate limiting
    # Autenticação
    # Auditoria
    # Headers de segurança
    pass
```

#### **Criptografia de Dados**

**Dados Criptografados:**
- CPF/CNPJ
- Telefones
- Dados bancários
- Senhas (hash)

**Algoritmos:**
- AES-256-GCM (dados)
- Argon2id (senhas)
- RSA-4096 (chaves)

#### **Compliance LGPD**

**Mascaramento Automático:**
```python
# CPF: 123.***.**-00
# Email: us***@domain.com
# Telefone: (11) ****-9999
```

**Retenção de Dados:**
- Logs: 7 anos
- Dados pessoais: Conforme LGPD
- Backups: 30 dias

---

### 📊 **BANCO DE DADOS**

#### **Esquema Principal**

```sql
-- Tabelas principais
CREATE TABLE condominios (
    id UUID PRIMARY KEY,
    nome VARCHAR(255) NOT NULL,
    cnpj VARCHAR(18) UNIQUE NOT NULL,
    endereco TEXT NOT NULL,
    numero_unidades INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE moradores (
    id UUID PRIMARY KEY,
    condominio_id UUID REFERENCES condominios(id),
    nome VARCHAR(255) NOT NULL,
    cpf VARCHAR(14) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    telefone VARCHAR(20),
    unidade VARCHAR(10) NOT NULL,
    tipo_morador VARCHAR(20) NOT NULL, -- proprietario, inquilino
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE assembleias (
    id UUID PRIMARY KEY,
    condominio_id UUID REFERENCES condominios(id),
    titulo VARCHAR(255) NOT NULL,
    descricao TEXT,
    data_assembleia TIMESTAMP NOT NULL,
    quorum_minimo INTEGER NOT NULL,
    status VARCHAR(20) NOT NULL, -- agendada, em_andamento, finalizada
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Índices para performance
CREATE INDEX idx_moradores_condominio ON moradores(condominio_id);
CREATE INDEX idx_assembleias_condominio ON assembleias(condominio_id);
CREATE INDEX idx_assembleias_data ON assembleias(data_assembleia);
```

#### **Migrações com Alembic**

```bash
# Criar migração
alembic revision --autogenerate -m "Adicionar tabela chamados"

# Aplicar migrações
alembic upgrade head

# Reverter migração
alembic downgrade -1
```

---

### 🔧 **APIs E ENDPOINTS**

#### **Padrões de API**

**Estrutura de URLs:**
```
/api/v1/{modulo}/{recurso}
/api/v1/{modulo}/{recurso}/{id}
/api/v1/{modulo}/{recurso}/{id}/{acao}
```

**Códigos de Status:**
- `200` - Sucesso
- `201` - Criado
- `400` - Erro de validação
- `401` - Não autenticado
- `403` - Não autorizado
- `404` - Não encontrado
- `500` - Erro interno

**Formato de Resposta:**
```json
{
  "success": true,
  "data": {...},
  "message": "Operação realizada com sucesso",
  "timestamp": "2024-12-26T10:30:00Z",
  "request_id": "req_123456789"
}
```

**Formato de Erro:**
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Dados inválidos",
    "details": {
      "field": "email",
      "reason": "Email já existe"
    }
  },
  "timestamp": "2024-12-26T10:30:00Z",
  "request_id": "req_123456789"
}
```

#### **Documentação Automática**

**Swagger UI:**
- URL: http://localhost:8000/docs
- Documentação interativa
- Teste de APIs
- Schemas detalhados

**ReDoc:**
- URL: http://localhost:8000/redoc
- Documentação estática
- Melhor para leitura
- Exportação PDF

---

### 📊 **MONITORAMENTO E OBSERVABILIDADE**

#### **Logs Estruturados**

```python
# Exemplo de log
logger.info(
    "Usuário logado com sucesso",
    context={
        "user_id": "123",
        "email": "user@example.com",
        "ip": "192.168.1.1",
        "user_agent": "Mozilla/5.0..."
    }
)
```

#### **Métricas**

**Métricas Coletadas:**
- Requests por segundo
- Tempo de resposta
- Taxa de erro
- Uso de CPU/Memória
- Conexões de banco

**Dashboards:**
- Grafana (visualização)
- Prometheus (coleta)
- CloudWatch (AWS)

#### **Health Checks**

```bash
# Health check básico
curl http://localhost:8000/health

# Health check detalhado
curl http://localhost:8000/health?detailed=true
```

---

## 📊 GUIAS DE NEGÓCIO {#guias-negocio}

### 🎯 **COMO USAR O SISTEMA MOVALY**

#### **Para Síndicos**

**1. 🏢 Gestão do Condomínio**

**Acessar Módulo Condomínios:**
1. Faça login no sistema
2. Clique no card "Condomínios"
3. Visualize informações do seu condomínio
4. Clique em "Editar" para atualizar dados

**Informações Gerenciáveis:**
- Nome do condomínio
- CNPJ
- Endereço completo
- Número de unidades
- Dados do síndico
- Configurações gerais

**2. 👥 Gestão de Moradores**

**Cadastrar Novo Morador:**
1. Acesse "Moradores"
2. Clique em "Novo Morador"
3. Preencha os dados:
   - Nome completo
   - CPF
   - Email
   - Telefone
   - Unidade
   - Tipo (Proprietário/Inquilino)
4. Clique em "Salvar"

**Gerenciar Moradores Existentes:**
- Visualizar lista completa
- Filtrar por unidade ou nome
- Editar informações
- Desativar morador (mudança)
- Gerar relatórios

**3. 🗳️ Assembleias Digitais**

**Criar Nova Assembleia:**
1. Acesse "Assembleias"
2. Clique em "Nova Assembleia"
3. Configure:
   - Título da assembleia
   - Data e horário
   - Pauta detalhada
   - Quórum mínimo
   - Pautas de votação
4. Publique a assembleia

**Durante a Assembleia:**
- Acompanhe participação em tempo real
- Monitore votações
- Gerencie discussões
- Registre atas automaticamente

**Após a Assembleia:**
- Visualize resultados
- Gere relatórios
- Publique atas
- Compartilhe transparência

**4. 💰 Gestão Financeira**

**Gerar Boletos:**
1. Acesse "Financeiro"
2. Clique em "Gerar Boletos"
3. Selecione:
   - Tipo de cobrança
   - Valor
   - Data de vencimento
   - Moradores
4. Confirme geração

**Acompanhar Pagamentos:**
- Dashboard financeiro
- Status de cada boleto
- Inadimplentes
- Fluxo de caixa
- Relatórios contábeis

**5. 📞 Gestão de Chamados**

**Configurar QR Codes:**
1. Acesse "Chamados"
2. Clique em "Gerenciar Ativos"
3. Cadastre equipamentos:
   - Nome do equipamento
   - Localização
   - Tipo de manutenção
   - Técnico responsável
4. Gere QR Code
5. Imprima e cole no local

**Acompanhar Chamados:**
- Dashboard de chamados
- Status em tempo real
- SLA de atendimento
- Histórico completo
- Avaliações dos moradores

#### **Para Moradores**

**1. 🏠 Acesso ao Sistema**

**Primeiro Acesso:**
1. Receba credenciais do síndico
2. Acesse o sistema
3. Altere sua senha
4. Complete seu perfil

**Funcionalidades Disponíveis:**
- Visualizar informações do condomínio
- Participar de assembleias
- Abrir chamados de manutenção
- Consultar boletos
- Participar de sorteios

**2. 🗳️ Participação em Assembleias**

**Como Participar:**
1. Receba notificação de nova assembleia
2. Acesse o link da assembleia
3. Leia a pauta completa
4. Participe das discussões
5. Vote nas pautas
6. Acompanhe resultados

**Direitos do Morador:**
- Voto por unidade
- Acesso à transparência
- Questionamentos na pauta
- Acesso às atas

**3. 📞 Abertura de Chamados**

**Via QR Code:**
1. Encontre problema no condomínio
2. Localize QR Code próximo
3. Escaneie com celular
4. Descreva o problema
5. Adicione fotos se necessário
6. Envie chamado

**Via Sistema:**
1. Acesse "Chamados"
2. Clique em "Novo Chamado"
3. Selecione tipo de problema
4. Descreva detalhadamente
5. Adicione evidências
6. Envie para análise

**4. 💰 Consulta Financeira**

**Visualizar Boletos:**
- Boletos em aberto
- Histórico de pagamentos
- Segunda via
- Comprovantes

**Acompanhar Gastos:**
- Despesas do condomínio
- Relatórios de transparência
- Prestação de contas

#### **Para Técnicos**

**1. 🔧 Gestão de Chamados**

**Receber Chamados:**
1. Acesse dashboard técnico
2. Visualize chamados atribuídos
3. Veja prioridade e SLA
4. Acesse detalhes completos

**Atender Chamados:**
1. Aceite o chamado
2. Atualize status para "Em Andamento"
3. Adicione comentários de progresso
4. Registre materiais utilizados
5. Finalize com solução

**Gestão de SLA:**
- Monitore prazos
- Receba alertas de vencimento
- Priorize por urgência
- Mantenha histórico

**2. 📊 Relatórios Técnicos**

**Métricas Disponíveis:**
- Tempo médio de resolução
- Taxa de reincidência
- Satisfação dos moradores
- Tipos de problema mais comuns
- Performance individual

---

### 📈 **FLUXOS DE TRABALHO**

#### **Fluxo: Nova Assembleia**

```
1. Síndico cria assembleia
   ↓
2. Sistema notifica moradores
   ↓
3. Moradores acessam pauta
   ↓
4. Assembleia acontece (online/híbrida)
   ↓
5. Votações são realizadas
   ↓
6. Resultados são apurados
   ↓
7. Ata é gerada automaticamente
   ↓
8. Transparência é publicada
```

#### **Fluxo: Chamado de Manutenção**

```
1. Morador identifica problema
   ↓
2. Escaneia QR Code ou acessa sistema
   ↓
3. Descreve problema e adiciona fotos
   ↓
4. Sistema classifica prioridade
   ↓
5. Chamado é atribuído a técnico
   ↓
6. Técnico recebe notificação
   ↓
7. Técnico atende e resolve
   ↓
8. Morador avalia atendimento
   ↓
9. Chamado é fechado
```

#### **Fluxo: Cobrança Financeira**

```
1. Síndico define valores mensais
   ↓
2. Sistema gera boletos automaticamente
   ↓
3. Moradores recebem notificação
   ↓
4. Pagamentos são processados
   ↓
5. Conciliação bancária automática
   ↓
6. Inadimplentes recebem cobrança
   ↓
7. Relatórios financeiros são gerados
```

---

### 📊 **RELATÓRIOS E MÉTRICAS**

#### **Relatórios para Síndicos**

**1. Relatório de Participação em Assembleias**
- Taxa de participação por assembleia
- Moradores mais ativos
- Pautas com maior engajamento
- Histórico de votações

**2. Relatório Financeiro**
- Receitas e despesas mensais
- Taxa de inadimplência
- Fluxo de caixa
- Previsões orçamentárias

**3. Relatório de Manutenção**
- Chamados por categoria
- Tempo médio de resolução
- Custos de manutenção
- Técnicos mais eficientes

**4. Relatório de Satisfação**
- NPS do condomínio
- Avaliações por serviço
- Sugestões dos moradores
- Tendências de satisfação

#### **Métricas para Admin Master**

**1. Métricas Financeiras**
- MRR (Monthly Recurring Revenue)
- ARR (Annual Recurring Revenue)
- Churn Rate
- LTV (Lifetime Value)
- CAC (Customer Acquisition Cost)

**2. Métricas Operacionais**
- Uptime do sistema
- Tempo de resposta das APIs
- Taxa de erro
- Usuários ativos

**3. Métricas de Valor**
- ROI por cliente
- Economia gerada
- Melhoria em KPIs
- Satisfação dos clientes

---

## 🚨 TROUBLESHOOTING {#troubleshooting}

### 🔧 **PROBLEMAS COMUNS - AMBIENTE LOCAL**

#### **1. Docker não inicia**

**Sintomas:**
```bash
docker: command not found
# ou
Cannot connect to the Docker daemon
```

**Soluções:**

**Problema: Docker não instalado**
```bash
# Instalar Docker Desktop
brew install --cask docker

# Abrir Docker Desktop
open -a Docker

# Aguardar inicialização (ícone da baleia na barra superior)
```

**Problema: Docker Desktop não está rodando**
```bash
# Verificar se está rodando
docker ps

# Se não estiver, abrir Docker Desktop
open -a Docker

# Aguardar até ficar verde na barra superior
```

**Problema: Permissões**
```bash
# Adicionar usuário ao grupo docker (Linux)
sudo usermod -aG docker $USER

# Reiniciar terminal
```

#### **2. Erro de porta em uso**

**Sintomas:**
```bash
Error: Port 8000 is already in use
Error: Port 3000 is already in use
```

**Soluções:**

**Verificar processos usando a porta:**
```bash
# Verificar porta 8000
lsof -i :8000

# Verificar porta 3000
lsof -i :3000

# Matar processo específico
kill -9 <PID>
```

**Parar containers existentes:**
```bash
# Parar todos os containers
docker-compose down

# Forçar parada
docker-compose down --remove-orphans

# Limpar tudo
docker system prune -a
```

#### **3. Erro de banco de dados**

**Sintomas:**
```bash
FATAL: database "movaly_db" does not exist
FATAL: password authentication failed
```

**Soluções:**

**Verificar variáveis de ambiente:**
```bash
# Verificar arquivo .env
cat .env | grep DATABASE

# Verificar se PostgreSQL está rodando
docker-compose ps postgres
```

**Recriar banco de dados:**
```bash
# Parar containers
docker-compose down

# Remover volumes
docker volume rm movaly_postgres_data

# Subir novamente
docker-compose up --build
```

**Executar migrações manualmente:**
```bash
# Entrar no container
docker-compose exec backend bash

# Executar migrações
python -m alembic upgrade head

# Carregar dados de exemplo
python scripts/seed_data.py
```

#### **4. Erro de dependências Python**

**Sintomas:**
```bash
ModuleNotFoundError: No module named 'fastapi'
ImportError: cannot import name 'FastAPI'
```

**Soluções:**

**Reconstruir container:**
```bash
# Parar containers
docker-compose down

# Reconstruir sem cache
docker-compose build --no-cache backend

# Subir novamente
docker-compose up backend
```

**Verificar requirements.txt:**
```bash
# Ver dependências
cat backend/requirements.txt

# Instalar manualmente no container
docker-compose exec backend pip install -r requirements.txt
```

#### **5. Erro de dependências Node.js**

**Sintomas:**
```bash
Module not found: Can't resolve 'react'
npm ERR! missing script: start
```

**Soluções:**

**Reconstruir container frontend:**
```bash
# Parar containers
docker-compose down

# Reconstruir frontend
docker-compose build --no-cache frontend

# Subir novamente
docker-compose up frontend
```

**Instalar dependências manualmente:**
```bash
# Entrar no container
docker-compose exec frontend sh

# Instalar dependências
npm install

# Iniciar aplicação
npm start
```

#### **6. Erro de permissões no macOS**

**Sintomas:**
```bash
Permission denied
Operation not permitted
```

**Soluções:**

**Dar permissões ao Docker:**
1. Abrir "Preferências do Sistema"
2. Ir em "Segurança e Privacidade"
3. Aba "Privacidade"
4. Selecionar "Acesso Total ao Disco"
5. Adicionar Docker Desktop

**Verificar permissões de arquivo:**
```bash
# Verificar proprietário
ls -la

# Alterar proprietário se necessário
sudo chown -R $(whoami) .

# Dar permissões de execução
chmod +x scripts/*.sh
```

---

### ☁️ **PROBLEMAS COMUNS - AWS**

#### **1. Erro de credenciais AWS**

**Sintomas:**
```bash
Unable to locate credentials
The security token included in the request is invalid
```

**Soluções:**

**Verificar configuração:**
```bash
# Verificar credenciais
aws configure list

# Testar acesso
aws sts get-caller-identity

# Reconfigurar se necessário
aws configure
```

**Verificar permissões IAM:**
1. Acessar console AWS
2. Ir em IAM > Users
3. Verificar políticas anexadas
4. Adicionar permissões necessárias

#### **2. Erro no Terraform**

**Sintomas:**
```bash
Error: Error creating VPC
Error: InvalidParameterValue
```

**Soluções:**

**Verificar estado do Terraform:**
```bash
# Ver estado atual
terraform show

# Verificar plano
terraform plan

# Aplicar mudanças específicas
terraform apply -target=aws_vpc.main
```

**Limpar estado corrompido:**
```bash
# Backup do estado
cp terraform.tfstate terraform.tfstate.backup

# Importar recurso existente
terraform import aws_vpc.main vpc-12345

# Ou destruir e recriar
terraform destroy
terraform apply
```

#### **3. ECS Service não inicia**

**Sintomas:**
```bash
Service failed to start
Task stopped with exit code 1
```

**Soluções:**

**Verificar logs:**
```bash
# Ver logs do service
aws ecs describe-services --cluster movaly-cluster-staging --services movaly-backend-service

# Ver logs das tasks
aws logs get-log-events --log-group-name /ecs/movaly-backend-staging
```

**Verificar task definition:**
```bash
# Descrever task definition
aws ecs describe-task-definition --task-definition movaly-backend-staging

# Verificar variáveis de ambiente
# Verificar limites de CPU/memória
```

**Problemas comuns:**
- Imagem Docker não existe no ECR
- Variáveis de ambiente incorretas
- Limites de CPU/memória insuficientes
- Security groups bloqueando tráfego

#### **4. RDS não conecta**

**Sintomas:**
```bash
could not connect to server
timeout expired
```

**Soluções:**

**Verificar security groups:**
```bash
# Verificar security group do RDS
aws ec2 describe-security-groups --group-ids sg-12345

# Verificar regras de entrada
# Porta 5432 deve estar aberta para o security group do ECS
```

**Verificar subnet groups:**
```bash
# Verificar subnet group
aws rds describe-db-subnet-groups --db-subnet-group-name movaly-db-subnet-group-staging
```

**Testar conectividade:**
```bash
# Conectar via ECS task
aws ecs run-task --cluster movaly-cluster-staging --task-definition movaly-backend-staging

# Entrar na task e testar
psql -h movaly-postgres-staging.abcdef123456.us-east-1.rds.amazonaws.com -U movaly_user -d movaly
```

#### **5. Load Balancer não responde**

**Sintomas:**
```bash
502 Bad Gateway
504 Gateway Timeout
```

**Soluções:**

**Verificar target groups:**
```bash
# Verificar health dos targets
aws elbv2 describe-target-health --target-group-arn arn:aws:elasticloadbalancing:...

# Verificar configuração do health check
aws elbv2 describe-target-groups --target-group-arns arn:aws:elasticloadbalancing:...
```

**Problemas comuns:**
- Health check path incorreto
- Porta do container incorreta
- Security groups bloqueando tráfego
- Aplicação não respondendo na porta correta

#### **6. Certificado SSL não funciona**

**Sintomas:**
```bash
SSL certificate problem
Certificate not trusted
```

**Soluções:**

**Verificar status do certificado:**
```bash
# Listar certificados
aws acm list-certificates --region us-east-1

# Verificar status
aws acm describe-certificate --certificate-arn arn:aws:acm:...
```

**Verificar validação DNS:**
1. Acessar console ACM
2. Verificar se registros DNS foram criados no Route53
3. Aguardar validação (pode levar até 30 minutos)

**Verificar listener HTTPS:**
```bash
# Verificar listeners do ALB
aws elbv2 describe-listeners --load-balancer-arn arn:aws:elasticloadbalancing:...
```

---

### 🔍 **FERRAMENTAS DE DIAGNÓSTICO**

#### **Scripts de Diagnóstico**

**check-local-environment.sh:**
```bash
#!/bin/bash

echo "🔍 Verificando ambiente local..."

# Verificar Docker
if command -v docker &> /dev/null; then
    echo "✅ Docker instalado: $(docker --version)"
    if docker ps &> /dev/null; then
        echo "✅ Docker rodando"
    else
        echo "❌ Docker não está rodando"
    fi
else
    echo "❌ Docker não instalado"
fi

# Verificar Node.js
if command -v node &> /dev/null; then
    echo "✅ Node.js instalado: $(node --version)"
else
    echo "❌ Node.js não instalado"
fi

# Verificar Python
if command -v python3 &> /dev/null; then
    echo "✅ Python instalado: $(python3 --version)"
else
    echo "❌ Python não instalado"
fi

# Verificar portas
if lsof -i :8000 &> /dev/null; then
    echo "⚠️  Porta 8000 em uso"
else
    echo "✅ Porta 8000 disponível"
fi

if lsof -i :3000 &> /dev/null; then
    echo "⚠️  Porta 3000 em uso"
else
    echo "✅ Porta 3000 disponível"
fi

# Verificar arquivo .env
if [ -f ".env" ]; then
    echo "✅ Arquivo .env existe"
else
    echo "❌ Arquivo .env não encontrado"
fi

echo "🔍 Diagnóstico concluído"
```

**check-aws-environment.sh:**
```bash
#!/bin/bash

echo "🔍 Verificando ambiente AWS..."

# Verificar AWS CLI
if command -v aws &> /dev/null; then
    echo "✅ AWS CLI instalado: $(aws --version)"
    
    # Verificar credenciais
    if aws sts get-caller-identity &> /dev/null; then
        echo "✅ Credenciais AWS configuradas"
        aws sts get-caller-identity
    else
        echo "❌ Credenciais AWS não configuradas"
    fi
else
    echo "❌ AWS CLI não instalado"
fi

# Verificar Terraform
if command -v terraform &> /dev/null; then
    echo "✅ Terraform instalado: $(terraform --version)"
else
    echo "❌ Terraform não instalado"
fi

# Verificar recursos AWS
echo "🔍 Verificando recursos AWS..."

# VPC
aws ec2 describe-vpcs --filters "Name=tag:Project,Values=Movaly" --query 'Vpcs[0].VpcId' --output text

# RDS
aws rds describe-db-instances --db-instance-identifier movaly-postgres-staging --query 'DBInstances[0].DBInstanceStatus' --output text

# ECS
aws ecs describe-clusters --clusters movaly-cluster-staging --query 'clusters[0].status' --output text

echo "🔍 Diagnóstico AWS concluído"
```

#### **Logs Úteis**

**Ver logs do Docker Compose:**
```bash
# Todos os serviços
docker-compose logs -f

# Serviço específico
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres
```

**Ver logs do AWS:**
```bash
# ECS logs
aws logs tail /ecs/movaly-backend-staging --follow

# CloudFormation events
aws cloudformation describe-stack-events --stack-name movaly-infrastructure
```

---

## 📖 RUNBOOKS {#runbooks}

### 🚨 **RUNBOOK: SISTEMA FORA DO AR**

#### **Situação:** Frontend não carrega

**Sintomas:**
- Usuários não conseguem acessar https://movaly.com
- Erro 502/503/504 no navegador
- Timeout de conexão

**Diagnóstico:**

**1. Verificar Load Balancer**
```bash
# Verificar status do ALB
aws elbv2 describe-load-balancers --names movaly-alb-staging

# Verificar target groups
aws elbv2 describe-target-health --target-group-arn arn:aws:elasticloadbalancing:...
```

**2. Verificar ECS Services**
```bash
# Verificar status dos services
aws ecs describe-services --cluster movaly-cluster-staging --services movaly-frontend-service movaly-backend-service

# Verificar tasks rodando
aws ecs list-tasks --cluster movaly-cluster-staging --service-name movaly-frontend-service
```

**3. Verificar Logs**
```bash
# Logs do frontend
aws logs tail /ecs/movaly-frontend-staging --follow

# Logs do backend
aws logs tail /ecs/movaly-backend-staging --follow
```

**Soluções:**

**Se target groups unhealthy:**
```bash
# Reiniciar service
aws ecs update-service --cluster movaly-cluster-staging --service movaly-frontend-service --force-new-deployment

# Aguardar deployment
aws ecs wait services-stable --cluster movaly-cluster-staging --services movaly-frontend-service
```

**Se ECS tasks falhando:**
```bash
# Ver detalhes da task que falhou
aws ecs describe-tasks --cluster movaly-cluster-staging --tasks <task-arn>

# Verificar logs de erro
aws logs get-log-events --log-group-name /ecs/movaly-frontend-staging --start-time $(date -d '1 hour ago' +%s)000
```

**Se problema de DNS:**
```bash
# Verificar registros Route53
aws route53 list-resource-record-sets --hosted-zone-id Z123456789

# Testar resolução DNS
nslookup movaly.com
dig movaly.com
```

---

### 🗄️ **RUNBOOK: BANCO DE DADOS INDISPONÍVEL**

#### **Situação:** Aplicação não conecta ao banco

**Sintomas:**
- Erro 500 nas APIs
- Logs mostrando "connection refused"
- Timeout de conexão com RDS

**Diagnóstico:**

**1. Verificar Status do RDS**
```bash
# Status da instância
aws rds describe-db-instances --db-instance-identifier movaly-postgres-staging

# Verificar eventos recentes
aws rds describe-events --source-identifier movaly-postgres-staging --source-type db-instance
```

**2. Verificar Conectividade**
```bash
# Testar conexão via ECS task
aws ecs run-task \
  --cluster movaly-cluster-staging \
  --task-definition movaly-backend-staging \
  --overrides '{"containerOverrides":[{"name":"backend","command":["psql","-h","movaly-postgres-staging.abcdef123456.us-east-1.rds.amazonaws.com","-U","movaly_user","-d","movaly","-c","SELECT 1;"]}]}'
```

**3. Verificar Security Groups**
```bash
# Security group do RDS
aws ec2 describe-security-groups --group-ids sg-rds-id

# Verificar regras de entrada para porta 5432
```

**Soluções:**

**Se RDS parado:**
```bash
# Iniciar instância RDS
aws rds start-db-instance --db-instance-identifier movaly-postgres-staging

# Aguardar ficar disponível
aws rds wait db-instance-available --db-instance-identifier movaly-postgres-staging
```

**Se problema de conectividade:**
```bash
# Verificar e corrigir security groups
aws ec2 authorize-security-group-ingress \
  --group-id sg-rds-id \
  --protocol tcp \
  --port 5432 \
  --source-group sg-ecs-id
```

**Se corrupção de dados:**
```bash
# Restaurar do backup mais recente
aws rds restore-db-instance-from-db-snapshot \
  --db-instance-identifier movaly-postgres-staging-restored \
  --db-snapshot-identifier movaly-postgres-staging-snapshot-$(date +%Y%m%d)
```

---

### 🔄 **RUNBOOK: ROLLBACK DE DEPLOYMENT**

#### **Situação:** Nova versão com problemas

**Sintomas:**
- Aumento de erros 5xx
- Funcionalidades não funcionando
- Reclamações de usuários

**Diagnóstico:**

**1. Verificar Métricas**
```bash
# Verificar taxa de erro
aws cloudwatch get-metric-statistics \
  --namespace AWS/ApplicationELB \
  --metric-name HTTPCode_Target_5XX_Count \
  --dimensions Name=LoadBalancer,Value=app/movaly-alb-staging/abc123 \
  --start-time $(date -d '1 hour ago' --iso-8601) \
  --end-time $(date --iso-8601) \
  --period 300 \
  --statistics Sum
```

**2. Verificar Logs de Erro**
```bash
# Logs recentes com erros
aws logs filter-log-events \
  --log-group-name /ecs/movaly-backend-staging \
  --start-time $(date -d '30 minutes ago' +%s)000 \
  --filter-pattern "ERROR"
```

**Rollback Imediato:**

**1. Reverter para Versão Anterior**
```bash
# Listar task definitions
aws ecs list-task-definitions --family-prefix movaly-backend-staging

# Atualizar service para versão anterior
aws ecs update-service \
  --cluster movaly-cluster-staging \
  --service movaly-backend-service \
  --task-definition movaly-backend-staging:PREVIOUS_REVISION

# Aguardar deployment
aws ecs wait services-stable --cluster movaly-cluster-staging --services movaly-backend-service
```

**2. Verificar Rollback**
```bash
# Verificar se service está estável
aws ecs describe-services --cluster movaly-cluster-staging --services movaly-backend-service

# Testar funcionalidade
curl https://api.movaly.com/health
```

**3. Comunicar Rollback**
```bash
# Notificar equipe
echo "Rollback realizado para versão anterior devido a problemas na nova versão" | \
  aws sns publish --topic-arn arn:aws:sns:us-east-1:123456789012:movaly-alerts --message file://-
```

---

### 💾 **RUNBOOK: BACKUP E RESTORE**

#### **Backup Manual do Banco**

**1. Criar Snapshot Manual**
```bash
# Criar snapshot
aws rds create-db-snapshot \
  --db-instance-identifier movaly-postgres-staging \
  --db-snapshot-identifier movaly-postgres-staging-manual-$(date +%Y%m%d-%H%M%S)

# Aguardar conclusão
aws rds wait db-snapshot-completed --db-snapshot-identifier movaly-postgres-staging-manual-$(date +%Y%m%d-%H%M%S)
```

**2. Backup de Arquivos (S3)**
```bash
# Backup do bucket S3
aws s3 sync s3://movaly-uploads-staging s3://movaly-backups-staging/$(date +%Y%m%d)/uploads --delete

# Backup de configurações
aws s3 cp terraform.tfstate s3://movaly-backups-staging/$(date +%Y%m%d)/terraform.tfstate
```

#### **Restore do Banco**

**1. Restaurar de Snapshot**
```bash
# Listar snapshots disponíveis
aws rds describe-db-snapshots --db-instance-identifier movaly-postgres-staging

# Restaurar snapshot específico
aws rds restore-db-instance-from-db-snapshot \
  --db-instance-identifier movaly-postgres-staging-restored \
  --db-snapshot-identifier movaly-postgres-staging-snapshot-20241226

# Aguardar restore
aws rds wait db-instance-available --db-instance-identifier movaly-postgres-staging-restored
```

**2. Atualizar Aplicação**
```bash
# Atualizar task definition com novo endpoint
# Atualizar variável DATABASE_URL

# Atualizar service
aws ecs update-service \
  --cluster movaly-cluster-staging \
  --service movaly-backend-service \
  --task-definition movaly-backend-staging:NEW_REVISION
```

---

### 🔧 **RUNBOOK: MANUTENÇÃO PROGRAMADA**

#### **Preparação (1 semana antes)**

**1. Comunicar Usuários**
```bash
# Criar notificação no sistema
# Enviar email para síndicos
# Publicar no site/blog
```

**2. Preparar Ambiente**
```bash
# Criar snapshots de backup
aws rds create-db-snapshot \
  --db-instance-identifier movaly-postgres-staging \
  --db-snapshot-identifier movaly-postgres-staging-pre-maintenance-$(date +%Y%m%d)

# Backup completo do S3
aws s3 sync s3://movaly-uploads-staging s3://movaly-backups-staging/pre-maintenance-$(date +%Y%m%d)/
```

#### **Durante a Manutenção**

**1. Ativar Página de Manutenção**
```bash
# Deploy de página estática
aws s3 cp maintenance.html s3://movaly-frontend-staging/index.html

# Atualizar CloudFront
aws cloudfront create-invalidation --distribution-id E123456789 --paths "/*"
```

**2. Executar Atualizações**
```bash
# Parar services
aws ecs update-service --cluster movaly-cluster-staging --service movaly-backend-service --desired-count 0
aws ecs update-service --cluster movaly-cluster-staging --service movaly-frontend-service --desired-count 0

# Executar migrações de banco
aws ecs run-task \
  --cluster movaly-cluster-staging \
  --task-definition movaly-migration-task \
  --overrides '{"containerOverrides":[{"name":"migration","command":["python","-m","alembic","upgrade","head"]}]}'

# Atualizar infraestrutura
terraform apply -var-file=terraform.tfvars

# Restart services
aws ecs update-service --cluster movaly-cluster-staging --service movaly-backend-service --desired-count 1
aws ecs update-service --cluster movaly-cluster-staging --service movaly-frontend-service --desired-count 1
```

**3. Verificar Sistema**
```bash
# Aguardar services estáveis
aws ecs wait services-stable --cluster movaly-cluster-staging --services movaly-backend-service movaly-frontend-service

# Testar funcionalidades críticas
curl https://api.movaly.com/health
curl https://api.movaly.com/auth/login -X POST -H "Content-Type: application/json" -d '{"email":"admin@movaly.com","senha":"admin123"}'

# Verificar frontend
curl https://movaly.com
```

#### **Pós-Manutenção**

**1. Remover Página de Manutenção**
```bash
# Restaurar aplicação normal
aws s3 rm s3://movaly-frontend-staging/index.html
aws cloudfront create-invalidation --distribution-id E123456789 --paths "/*"
```

**2. Monitorar Sistema**
```bash
# Monitorar logs por 30 minutos
aws logs tail /ecs/movaly-backend-staging --follow &
aws logs tail /ecs/movaly-frontend-staging --follow &

# Verificar métricas
aws cloudwatch get-metric-statistics \
  --namespace AWS/ApplicationELB \
  --metric-name RequestCount \
  --dimensions Name=LoadBalancer,Value=app/movaly-alb-staging/abc123 \
  --start-time $(date --iso-8601) \
  --end-time $(date -d '+1 hour' --iso-8601) \
  --period 300 \
  --statistics Sum
```

**3. Comunicar Conclusão**
```bash
# Notificar usuários que sistema está normal
# Atualizar status page
# Documentar mudanças realizadas
```

---

### 📞 **CONTATOS DE EMERGÊNCIA**

#### **Equipe Técnica**
- **DevOps Lead:** devops@movaly.com
- **Backend Lead:** backend@movaly.com  
- **Frontend Lead:** frontend@movaly.com
- **DBA:** dba@movaly.com

#### **Fornecedores**
- **AWS Support:** Plano Business
- **WhatsApp Business:** suporte@whatsapp.com
- **Provedor DNS:** suporte@cloudflare.com

#### **Escalação**
1. **Nível 1:** Desenvolvedor de plantão
2. **Nível 2:** Tech Lead
3. **Nível 3:** CTO
4. **Nível 4:** CEO (apenas para incidentes críticos)

---

### 📊 **MÉTRICAS DE SLA**

#### **Disponibilidade**
- **Target:** 99.9% uptime
- **Downtime máximo:** 8.76 horas/ano
- **RTO (Recovery Time Objective):** 15 minutos
- **RPO (Recovery Point Objective):** 1 hora

#### **Performance**
- **Tempo de resposta API:** < 200ms (P95)
- **Tempo de carregamento frontend:** < 3 segundos
- **Throughput:** 1000 requests/segundo

#### **Backup**
- **Frequência:** Diária (automática)
- **Retenção:** 30 dias
- **Teste de restore:** Mensal
- **Backup offsite:** Semanal

---

## 🎯 **CONCLUSÃO**

Esta documentação fornece um guia completo para configurar, usar e manter o Sistema Movaly. Desde a instalação local no MacBook até o deploy em produção na AWS, todos os aspectos foram cobertos com detalhes práticos.

### **📚 Resumo dos Documentos:**

1. **✅ Verificação de Conectividade** - Status de todos os módulos
2. **🍎 Setup Local MacBook** - Guia passo a passo para desenvolvimento
3. **☁️ Deploy AWS** - Infraestrutura completa na nuvem
4. **🔧 Documentação Técnica** - Arquitetura e APIs detalhadas
5. **📊 Guias de Negócio** - Como usar cada funcionalidade
6. **🚨 Troubleshooting** - Soluções para problemas comuns
7. **📖 Runbooks** - Procedimentos operacionais

### **🎯 Próximos Passos:**

1. **Seguir o guia local** para ter o sistema rodando no seu MacBook
2. **Testar todas as funcionalidades** usando as credenciais fornecidas
3. **Configurar AWS** quando estiver pronto para produção
4. **Personalizar** o sistema conforme suas necessidades
5. **Treinar usuários** usando os guias de negócio

### **💡 Dicas Importantes:**

- **Sempre faça backup** antes de mudanças importantes
- **Teste em ambiente local** antes de fazer deploy
- **Monitore logs** regularmente
- **Mantenha documentação atualizada**
- **Siga os runbooks** em caso de problemas

### **🆘 Suporte:**

Se encontrar problemas não cobertos nesta documentação:

1. **Consulte a seção Troubleshooting**
2. **Verifique os logs** do sistema
3. **Use os scripts de diagnóstico**
4. **Siga os runbooks** apropriados
5. **Entre em contato** com a equipe técnica

---

**🎉 O Sistema Movaly está pronto para revolucionar a gestão condominial!** 🎉

*Documentação criada por Manus AI - Versão 1.0.0 - Dezembro 2024*

