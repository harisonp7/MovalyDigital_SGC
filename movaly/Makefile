# ===============================
# MAKEFILE - SISTEMA MOVALY
# ===============================
# 
# Este Makefile automatiza tarefas comuns de desenvolvimento,
# deploy e manutenção do Sistema Movaly.
#
# Uso:
#   make help          # Ver todos os comandos disponíveis
#   make setup         # Configurar ambiente local
#   make start         # Iniciar sistema local
#   make deploy        # Deploy para AWS
#
# Autor: Manus AI
# Data: 2024-12-26
# ===============================

.PHONY: help setup start stop clean test deploy backup restore

# Configurações
DOCKER_COMPOSE = docker-compose
TERRAFORM_DIR = infrastructure/terraform
AWS_REGION = us-east-1
PROJECT_NAME = movaly

# Cores para output
RED = \033[0;31m
GREEN = \033[0;32m
YELLOW = \033[1;33m
BLUE = \033[0;34m
NC = \033[0m # No Color

# ===============================
# COMANDOS DE AJUDA
# ===============================

help: ## Mostrar todos os comandos disponíveis
	@echo "$(BLUE)===============================$(NC)"
	@echo "$(BLUE)    SISTEMA MOVALY - MAKEFILE   $(NC)"
	@echo "$(BLUE)===============================$(NC)"
	@echo ""
	@echo "$(GREEN)Comandos de Desenvolvimento:$(NC)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | grep -E "(setup|start|stop|clean|test|logs)" | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(GREEN)Comandos de Deploy:$(NC)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | grep -E "(deploy|backup|restore)" | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(GREEN)Comandos de Banco:$(NC)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | grep -E "(db\.|migrate|seed)" | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(GREEN)Comandos de Utilitários:$(NC)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | grep -E "(check|format|lint)" | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""

# ===============================
# COMANDOS DE DESENVOLVIMENTO
# ===============================

setup: ## Configurar ambiente local completo
	@echo "$(BLUE)🔧 Configurando ambiente local...$(NC)"
	@echo "$(YELLOW)1. Verificando dependências...$(NC)"
	@command -v docker >/dev/null 2>&1 || { echo "$(RED)❌ Docker não instalado$(NC)"; exit 1; }
	@command -v docker-compose >/dev/null 2>&1 || { echo "$(RED)❌ Docker Compose não instalado$(NC)"; exit 1; }
	@echo "$(GREEN)✅ Docker instalado$(NC)"
	@echo "$(YELLOW)2. Criando arquivo .env...$(NC)"
	@if [ ! -f .env ]; then cp .env.example .env; echo "$(GREEN)✅ Arquivo .env criado$(NC)"; else echo "$(YELLOW)⚠️  Arquivo .env já existe$(NC)"; fi
	@echo "$(YELLOW)3. Construindo containers...$(NC)"
	@$(DOCKER_COMPOSE) build
	@echo "$(GREEN)✅ Ambiente configurado com sucesso!$(NC)"
	@echo "$(BLUE)📋 Próximos passos:$(NC)"
	@echo "  1. Edite o arquivo .env com suas configurações"
	@echo "  2. Execute: make start"
	@echo "  3. Execute: make db.migrate"
	@echo "  4. Execute: make db.seed"

start: ## Iniciar sistema local
	@echo "$(BLUE)🚀 Iniciando Sistema Movaly...$(NC)"
	@$(DOCKER_COMPOSE) up -d
	@echo "$(GREEN)✅ Sistema iniciado!$(NC)"
	@echo "$(BLUE)📋 URLs disponíveis:$(NC)"
	@echo "  Frontend: http://localhost:3000"
	@echo "  Backend:  http://localhost:8000"
	@echo "  Docs:     http://localhost:8000/docs"
	@echo "  Health:   http://localhost:8000/health"

start.dev: ## Iniciar sistema em modo desenvolvimento (com logs)
	@echo "$(BLUE)🚀 Iniciando Sistema Movaly (modo dev)...$(NC)"
	@$(DOCKER_COMPOSE) up --build

stop: ## Parar sistema local
	@echo "$(YELLOW)⏹️  Parando Sistema Movaly...$(NC)"
	@$(DOCKER_COMPOSE) down
	@echo "$(GREEN)✅ Sistema parado$(NC)"

restart: ## Reiniciar sistema local
	@echo "$(BLUE)🔄 Reiniciando Sistema Movaly...$(NC)"
	@$(DOCKER_COMPOSE) down
	@$(DOCKER_COMPOSE) up -d
	@echo "$(GREEN)✅ Sistema reiniciado$(NC)"

clean: ## Limpar containers, volumes e imagens
	@echo "$(YELLOW)🧹 Limpando ambiente...$(NC)"
	@$(DOCKER_COMPOSE) down --volumes --remove-orphans
	@docker system prune -f
	@echo "$(GREEN)✅ Ambiente limpo$(NC)"

logs: ## Ver logs do sistema
	@echo "$(BLUE)📋 Logs do Sistema Movaly:$(NC)"
	@$(DOCKER_COMPOSE) logs -f

logs.backend: ## Ver logs apenas do backend
	@echo "$(BLUE)📋 Logs do Backend:$(NC)"
	@$(DOCKER_COMPOSE) logs -f backend

logs.frontend: ## Ver logs apenas do frontend
	@echo "$(BLUE)📋 Logs do Frontend:$(NC)"
	@$(DOCKER_COMPOSE) logs -f frontend

# ===============================
# COMANDOS DE BANCO DE DADOS
# ===============================

db.migrate: ## Executar migrações do banco
	@echo "$(BLUE)🗄️  Executando migrações...$(NC)"
	@$(DOCKER_COMPOSE) exec backend python -m alembic upgrade head
	@echo "$(GREEN)✅ Migrações executadas$(NC)"

db.migrate.create: ## Criar nova migração
	@echo "$(BLUE)🗄️  Criando nova migração...$(NC)"
	@read -p "Nome da migração: " name; \
	$(DOCKER_COMPOSE) exec backend python -m alembic revision --autogenerate -m "$$name"
	@echo "$(GREEN)✅ Migração criada$(NC)"

db.migrate.rollback: ## Reverter última migração
	@echo "$(YELLOW)⚠️  Revertendo última migração...$(NC)"
	@$(DOCKER_COMPOSE) exec backend python -m alembic downgrade -1
	@echo "$(GREEN)✅ Migração revertida$(NC)"

db.seed: ## Carregar dados de exemplo
	@echo "$(BLUE)🌱 Carregando dados de exemplo...$(NC)"
	@$(DOCKER_COMPOSE) exec backend python scripts/seed_data.py
	@echo "$(GREEN)✅ Dados carregados$(NC)"

db.reset: ## Resetar banco de dados completamente
	@echo "$(RED)⚠️  ATENÇÃO: Isso irá apagar todos os dados!$(NC)"
	@read -p "Tem certeza? (y/N): " confirm; \
	if [ "$$confirm" = "y" ] || [ "$$confirm" = "Y" ]; then \
		echo "$(YELLOW)🗄️  Resetando banco...$(NC)"; \
		$(DOCKER_COMPOSE) down -v; \
		$(DOCKER_COMPOSE) up -d postgres; \
		sleep 10; \
		$(DOCKER_COMPOSE) up -d backend; \
		sleep 5; \
		make db.migrate; \
		make db.seed; \
		echo "$(GREEN)✅ Banco resetado$(NC)"; \
	else \
		echo "$(BLUE)ℹ️  Operação cancelada$(NC)"; \
	fi

db.backup: ## Fazer backup do banco local
	@echo "$(BLUE)💾 Fazendo backup do banco...$(NC)"
	@mkdir -p backups
	@$(DOCKER_COMPOSE) exec postgres pg_dump -U movaly_user movaly_db > backups/backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "$(GREEN)✅ Backup criado em backups/$(NC)"

db.restore: ## Restaurar backup do banco
	@echo "$(BLUE)📥 Restaurando backup do banco...$(NC)"
	@ls -la backups/*.sql 2>/dev/null || { echo "$(RED)❌ Nenhum backup encontrado$(NC)"; exit 1; }
	@echo "$(YELLOW)Backups disponíveis:$(NC)"
	@ls -1 backups/*.sql | nl
	@read -p "Escolha o número do backup: " num; \
	file=$$(ls -1 backups/*.sql | sed -n "$${num}p"); \
	if [ -n "$$file" ]; then \
		echo "$(YELLOW)Restaurando $$file...$(NC)"; \
		$(DOCKER_COMPOSE) exec -T postgres psql -U movaly_user -d movaly_db < "$$file"; \
		echo "$(GREEN)✅ Backup restaurado$(NC)"; \
	else \
		echo "$(RED)❌ Backup inválido$(NC)"; \
	fi

# ===============================
# COMANDOS DE TESTE
# ===============================

test: ## Executar todos os testes
	@echo "$(BLUE)🧪 Executando testes...$(NC)"
	@$(DOCKER_COMPOSE) exec backend python -m pytest tests/ -v
	@echo "$(GREEN)✅ Testes executados$(NC)"

test.unit: ## Executar apenas testes unitários
	@echo "$(BLUE)🧪 Executando testes unitários...$(NC)"
	@$(DOCKER_COMPOSE) exec backend python -m pytest tests/unit/ -v

test.api: ## Executar apenas testes de API
	@echo "$(BLUE)🧪 Executando testes de API...$(NC)"
	@$(DOCKER_COMPOSE) exec backend python -m pytest tests/api/ -v

test.coverage: ## Executar testes com cobertura
	@echo "$(BLUE)🧪 Executando testes com cobertura...$(NC)"
	@$(DOCKER_COMPOSE) exec backend python -m pytest tests/ --cov=. --cov-report=html
	@echo "$(GREEN)✅ Relatório de cobertura gerado em htmlcov/$(NC)"

# ===============================
# COMANDOS DE QUALIDADE
# ===============================

lint: ## Verificar qualidade do código
	@echo "$(BLUE)🔍 Verificando qualidade do código...$(NC)"
	@$(DOCKER_COMPOSE) exec backend flake8 .
	@$(DOCKER_COMPOSE) exec backend black --check .
	@$(DOCKER_COMPOSE) exec backend isort --check-only .
	@echo "$(GREEN)✅ Código verificado$(NC)"

format: ## Formatar código automaticamente
	@echo "$(BLUE)✨ Formatando código...$(NC)"
	@$(DOCKER_COMPOSE) exec backend black .
	@$(DOCKER_COMPOSE) exec backend isort .
	@echo "$(GREEN)✅ Código formatado$(NC)"

# ===============================
# COMANDOS DE VERIFICAÇÃO
# ===============================

check: ## Verificar saúde do sistema
	@echo "$(BLUE)🔍 Verificando saúde do sistema...$(NC)"
	@echo "$(YELLOW)1. Verificando containers...$(NC)"
	@$(DOCKER_COMPOSE) ps
	@echo "$(YELLOW)2. Verificando backend...$(NC)"
	@curl -s http://localhost:8000/health | jq . || echo "$(RED)❌ Backend não responde$(NC)"
	@echo "$(YELLOW)3. Verificando frontend...$(NC)"
	@curl -s -o /dev/null -w "%{http_code}" http://localhost:3000 | grep -q "200" && echo "$(GREEN)✅ Frontend OK$(NC)" || echo "$(RED)❌ Frontend não responde$(NC)"
	@echo "$(GREEN)✅ Verificação concluída$(NC)"

check.env: ## Verificar configurações de ambiente
	@echo "$(BLUE)🔍 Verificando arquivo .env...$(NC)"
	@if [ -f .env ]; then \
		echo "$(GREEN)✅ Arquivo .env existe$(NC)"; \
		echo "$(YELLOW)Variáveis configuradas:$(NC)"; \
		grep -v "^#" .env | grep -v "^$$" | cut -d= -f1 | sort; \
	else \
		echo "$(RED)❌ Arquivo .env não encontrado$(NC)"; \
		echo "$(BLUE)Execute: make setup$(NC)"; \
	fi

# ===============================
# COMANDOS DE DEPLOY AWS
# ===============================

deploy.check: ## Verificar pré-requisitos para deploy
	@echo "$(BLUE)🔍 Verificando pré-requisitos para deploy...$(NC)"
	@command -v aws >/dev/null 2>&1 || { echo "$(RED)❌ AWS CLI não instalado$(NC)"; exit 1; }
	@command -v terraform >/dev/null 2>&1 || { echo "$(RED)❌ Terraform não instalado$(NC)"; exit 1; }
	@aws sts get-caller-identity >/dev/null 2>&1 || { echo "$(RED)❌ AWS não configurado$(NC)"; exit 1; }
	@echo "$(GREEN)✅ Pré-requisitos OK$(NC)"

deploy.plan: ## Ver plano de deploy (Terraform plan)
	@echo "$(BLUE)📋 Gerando plano de deploy...$(NC)"
	@cd $(TERRAFORM_DIR) && terraform plan -var-file=terraform.tfvars

deploy.apply: ## Executar deploy na AWS
	@echo "$(BLUE)🚀 Executando deploy na AWS...$(NC)"
	@echo "$(RED)⚠️  ATENÇÃO: Isso irá criar recursos na AWS que podem gerar custos!$(NC)"
	@read -p "Continuar? (y/N): " confirm; \
	if [ "$$confirm" = "y" ] || [ "$$confirm" = "Y" ]; then \
		cd $(TERRAFORM_DIR) && terraform apply -var-file=terraform.tfvars; \
		echo "$(GREEN)✅ Deploy concluído$(NC)"; \
	else \
		echo "$(BLUE)ℹ️  Deploy cancelado$(NC)"; \
	fi

deploy.destroy: ## Destruir infraestrutura AWS
	@echo "$(RED)⚠️  ATENÇÃO: Isso irá destruir TODA a infraestrutura na AWS!$(NC)"
	@echo "$(RED)⚠️  Todos os dados serão perdidos permanentemente!$(NC)"
	@read -p "Tem CERTEZA ABSOLUTA? Digite 'DESTROY' para confirmar: " confirm; \
	if [ "$$confirm" = "DESTROY" ]; then \
		echo "$(YELLOW)🗑️  Destruindo infraestrutura...$(NC)"; \
		cd $(TERRAFORM_DIR) && terraform destroy -var-file=terraform.tfvars; \
		echo "$(GREEN)✅ Infraestrutura destruída$(NC)"; \
	else \
		echo "$(BLUE)ℹ️  Operação cancelada$(NC)"; \
	fi

# ===============================
# COMANDOS DE BACKUP E RESTORE
# ===============================

backup.full: ## Backup completo (código + banco + uploads)
	@echo "$(BLUE)💾 Fazendo backup completo...$(NC)"
	@mkdir -p backups/full_$(shell date +%Y%m%d_%H%M%S)
	@echo "$(YELLOW)1. Backup do código...$(NC)"
	@tar -czf backups/full_$(shell date +%Y%m%d_%H%M%S)/code.tar.gz --exclude=node_modules --exclude=.git --exclude=backups .
	@echo "$(YELLOW)2. Backup do banco...$(NC)"
	@$(DOCKER_COMPOSE) exec postgres pg_dump -U movaly_user movaly_db > backups/full_$(shell date +%Y%m%d_%H%M%S)/database.sql
	@echo "$(YELLOW)3. Backup dos uploads...$(NC)"
	@if [ -d uploads ]; then tar -czf backups/full_$(shell date +%Y%m%d_%H%M%S)/uploads.tar.gz uploads/; fi
	@echo "$(GREEN)✅ Backup completo criado$(NC)"

backup.aws: ## Backup da infraestrutura AWS
	@echo "$(BLUE)💾 Fazendo backup da infraestrutura AWS...$(NC)"
	@mkdir -p backups/aws_$(shell date +%Y%m%d_%H%M%S)
	@echo "$(YELLOW)1. Backup do estado Terraform...$(NC)"
	@cp $(TERRAFORM_DIR)/terraform.tfstate backups/aws_$(shell date +%Y%m%d_%H%M%S)/
	@echo "$(YELLOW)2. Backup das configurações...$(NC)"
	@cp $(TERRAFORM_DIR)/terraform.tfvars backups/aws_$(shell date +%Y%m%d_%H%M%S)/
	@echo "$(GREEN)✅ Backup AWS criado$(NC)"

# ===============================
# COMANDOS DE UTILITÁRIOS
# ===============================

shell.backend: ## Abrir shell no container backend
	@echo "$(BLUE)🐚 Abrindo shell no backend...$(NC)"
	@$(DOCKER_COMPOSE) exec backend bash

shell.frontend: ## Abrir shell no container frontend
	@echo "$(BLUE)🐚 Abrindo shell no frontend...$(NC)"
	@$(DOCKER_COMPOSE) exec frontend sh

shell.postgres: ## Abrir shell no PostgreSQL
	@echo "$(BLUE)🐚 Abrindo shell no PostgreSQL...$(NC)"
	@$(DOCKER_COMPOSE) exec postgres psql -U movaly_user -d movaly_db

update: ## Atualizar dependências
	@echo "$(BLUE)🔄 Atualizando dependências...$(NC)"
	@echo "$(YELLOW)1. Atualizando backend...$(NC)"
	@$(DOCKER_COMPOSE) exec backend pip install --upgrade -r requirements.txt
	@echo "$(YELLOW)2. Atualizando frontend...$(NC)"
	@$(DOCKER_COMPOSE) exec frontend npm update
	@echo "$(GREEN)✅ Dependências atualizadas$(NC)"

docs: ## Gerar documentação da API
	@echo "$(BLUE)📚 Gerando documentação...$(NC)"
	@echo "$(BLUE)📋 URLs da documentação:$(NC)"
	@echo "  Swagger UI: http://localhost:8000/docs"
	@echo "  ReDoc:      http://localhost:8000/redoc"
	@echo "  OpenAPI:    http://localhost:8000/openapi.json"

# ===============================
# COMANDOS DE MONITORAMENTO
# ===============================

monitor: ## Monitorar sistema em tempo real
	@echo "$(BLUE)📊 Monitorando sistema...$(NC)"
	@echo "$(YELLOW)Pressione Ctrl+C para parar$(NC)"
	@while true; do \
		clear; \
		echo "$(BLUE)===============================$(NC)"; \
		echo "$(BLUE)    MONITOR SISTEMA MOVALY     $(NC)"; \
		echo "$(BLUE)===============================$(NC)"; \
		echo ""; \
		echo "$(GREEN)Containers:$(NC)"; \
		$(DOCKER_COMPOSE) ps; \
		echo ""; \
		echo "$(GREEN)Uso de CPU/Memória:$(NC)"; \
		docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}" | head -5; \
		echo ""; \
		echo "$(GREEN)Health Check:$(NC)"; \
		curl -s http://localhost:8000/health | jq -r '.status // "ERROR"' 2>/dev/null || echo "Backend não responde"; \
		echo ""; \
		echo "$(YELLOW)Atualizando em 5 segundos...$(NC)"; \
		sleep 5; \
	done

stats: ## Mostrar estatísticas do sistema
	@echo "$(BLUE)📊 Estatísticas do Sistema Movaly$(NC)"
	@echo "$(BLUE)===============================$(NC)"
	@echo ""
	@echo "$(GREEN)Containers:$(NC)"
	@$(DOCKER_COMPOSE) ps
	@echo ""
	@echo "$(GREEN)Uso de Recursos:$(NC)"
	@docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}\t{{.BlockIO}}"
	@echo ""
	@echo "$(GREEN)Volumes:$(NC)"
	@docker volume ls | grep movaly
	@echo ""
	@echo "$(GREEN)Imagens:$(NC)"
	@docker images | grep movaly

# ===============================
# COMANDOS DE DESENVOLVIMENTO AVANÇADO
# ===============================

dev.reset: ## Reset completo do ambiente de desenvolvimento
	@echo "$(RED)⚠️  ATENÇÃO: Isso irá resetar TUDO no ambiente local!$(NC)"
	@read -p "Continuar? (y/N): " confirm; \
	if [ "$$confirm" = "y" ] || [ "$$confirm" = "Y" ]; then \
		echo "$(YELLOW)🔄 Resetando ambiente...$(NC)"; \
		make clean; \
		make setup; \
		make start; \
		sleep 10; \
		make db.migrate; \
		make db.seed; \
		echo "$(GREEN)✅ Ambiente resetado$(NC)"; \
	else \
		echo "$(BLUE)ℹ️  Reset cancelado$(NC)"; \
	fi

dev.fresh: ## Instalação limpa (para novos desenvolvedores)
	@echo "$(BLUE)🆕 Configuração para novo desenvolvedor...$(NC)"
	@echo "$(YELLOW)1. Verificando dependências...$(NC)"
	@command -v docker >/dev/null 2>&1 || { echo "$(RED)❌ Instale o Docker primeiro$(NC)"; exit 1; }
	@echo "$(YELLOW)2. Configurando ambiente...$(NC)"
	@make setup
	@echo "$(YELLOW)3. Iniciando sistema...$(NC)"
	@make start
	@echo "$(YELLOW)4. Aguardando inicialização...$(NC)"
	@sleep 15
	@echo "$(YELLOW)5. Configurando banco...$(NC)"
	@make db.migrate
	@make db.seed
	@echo "$(YELLOW)6. Verificando sistema...$(NC)"
	@make check
	@echo "$(GREEN)✅ Ambiente pronto para desenvolvimento!$(NC)"
	@echo "$(BLUE)📋 Próximos passos:$(NC)"
	@echo "  1. Acesse: http://localhost:3000"
	@echo "  2. Login: admin@movaly.com / admin123"
	@echo "  3. Explore os módulos"
	@echo "  4. Leia a documentação"

# ===============================
# COMANDOS DE PRODUÇÃO
# ===============================

prod.check: ## Verificar se está pronto para produção
	@echo "$(BLUE)🔍 Verificando prontidão para produção...$(NC)"
	@echo "$(YELLOW)1. Executando testes...$(NC)"
	@make test
	@echo "$(YELLOW)2. Verificando qualidade do código...$(NC)"
	@make lint
	@echo "$(YELLOW)3. Verificando segurança...$(NC)"
	@$(DOCKER_COMPOSE) exec backend safety check
	@echo "$(YELLOW)4. Verificando dependências...$(NC)"
	@$(DOCKER_COMPOSE) exec backend pip check
	@echo "$(GREEN)✅ Sistema pronto para produção$(NC)"

# ===============================
# COMANDOS DE EMERGÊNCIA
# ===============================

emergency.stop: ## Parada de emergência (força parada de tudo)
	@echo "$(RED)🚨 PARADA DE EMERGÊNCIA$(NC)"
	@docker stop $$(docker ps -q) 2>/dev/null || true
	@echo "$(GREEN)✅ Todos os containers parados$(NC)"

emergency.logs: ## Logs de emergência (últimas 100 linhas)
	@echo "$(RED)🚨 LOGS DE EMERGÊNCIA$(NC)"
	@$(DOCKER_COMPOSE) logs --tail=100

# ===============================
# COMANDOS ESPECIAIS
# ===============================

install: setup ## Alias para setup (compatibilidade)

run: start ## Alias para start (compatibilidade)

build: ## Construir imagens Docker
	@echo "$(BLUE)🔨 Construindo imagens...$(NC)"
	@$(DOCKER_COMPOSE) build --no-cache
	@echo "$(GREEN)✅ Imagens construídas$(NC)"

version: ## Mostrar versão do sistema
	@echo "$(BLUE)📋 Versão do Sistema Movaly$(NC)"
	@echo "$(BLUE)===============================$(NC)"
	@echo "Sistema: Movaly v1.0.0"
	@echo "Backend: FastAPI"
	@echo "Frontend: React.js"
	@echo "Banco: PostgreSQL"
	@echo "Cache: Redis"
	@echo "Autor: Manus AI"
	@echo "Data: 2024-12-26"

# ===============================
# CONFIGURAÇÕES PADRÃO
# ===============================

# Comando padrão quando executar apenas 'make'
.DEFAULT_GOAL := help

# Não deletar arquivos intermediários
.PRECIOUS: %.sql %.tar.gz

# Não interpretar nomes de arquivos como targets
.NOTPARALLEL:

