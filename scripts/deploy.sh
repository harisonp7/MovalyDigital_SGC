#!/bin/bash
# ===============================
# SCRIPT DE DEPLOY AUTOMATIZADO - SISTEMA MOVALY
# ===============================
#
# Este script automatiza o deploy completo do Sistema Movaly
# para ambientes de staging e produção na AWS.
#
# Funcionalidades:
# - Deploy de infraestrutura com Terraform
# - Build e deploy de containers Docker
# - Configuração de banco de dados
# - Setup de monitoramento
# - Verificação de saúde pós-deploy
# - Rollback automático em caso de falha
#
# Uso:
#   ./scripts/deploy.sh staging
#   ./scripts/deploy.sh production
#   ./scripts/deploy.sh production --rollback
#
# Autor: Manus AI
# Data: 2024-12-26
# ===============================

set -euo pipefail

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configurações
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
ENVIRONMENT="${1:-staging}"
ROLLBACK="${2:-}"

# Validar ambiente
if [[ ! "$ENVIRONMENT" =~ ^(staging|production)$ ]]; then
    echo -e "${RED}❌ Ambiente inválido. Use: staging ou production${NC}"
    exit 1
fi

# Configurações por ambiente
if [[ "$ENVIRONMENT" == "production" ]]; then
    AWS_REGION="us-east-1"
    CLUSTER_NAME="movaly-prod"
    DB_INSTANCE="movaly-prod-db"
    DOMAIN="movaly.com"
    REPLICAS=3
else
    AWS_REGION="us-east-1"
    CLUSTER_NAME="movaly-staging"
    DB_INSTANCE="movaly-staging-db"
    DOMAIN="staging.movaly.com"
    REPLICAS=1
fi

# Funções utilitárias
log_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

log_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

log_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Verificar pré-requisitos
check_prerequisites() {
    log_info "Verificando pré-requisitos..."
    
    # Verificar ferramentas necessárias
    local tools=("aws" "docker" "terraform" "kubectl" "jq")
    for tool in "${tools[@]}"; do
        if ! command -v "$tool" &> /dev/null; then
            log_error "$tool não está instalado"
            exit 1
        fi
    done
    
    # Verificar credenciais AWS
    if ! aws sts get-caller-identity &> /dev/null; then
        log_error "Credenciais AWS não configuradas"
        exit 1
    fi
    
    # Verificar variáveis de ambiente
    local required_vars=("DATABASE_URL" "JWT_SECRET" "OPENAI_API_KEY")
    for var in "${required_vars[@]}"; do
        if [[ -z "${!var:-}" ]]; then
            log_error "Variável de ambiente $var não definida"
            exit 1
        fi
    done
    
    log_success "Pré-requisitos verificados"
}

# Fazer backup antes do deploy
backup_before_deploy() {
    log_info "Criando backup antes do deploy..."
    
    # Backup do banco de dados
    local backup_file="backup-$(date +%Y%m%d-%H%M%S).sql"
    
    if [[ "$ENVIRONMENT" == "production" ]]; then
        aws rds create-db-snapshot \
            --db-instance-identifier "$DB_INSTANCE" \
            --db-snapshot-identifier "pre-deploy-$(date +%Y%m%d-%H%M%S)" \
            --region "$AWS_REGION"
    fi
    
    # Backup de configurações
    kubectl get configmaps,secrets -o yaml > "config-backup-$(date +%Y%m%d-%H%M%S).yaml"
    
    log_success "Backup criado"
}

# Deploy da infraestrutura
deploy_infrastructure() {
    log_info "Fazendo deploy da infraestrutura..."
    
    cd "$PROJECT_ROOT/terraform"
    
    # Inicializar Terraform
    terraform init -backend-config="key=movaly-$ENVIRONMENT.tfstate"
    
    # Planejar mudanças
    terraform plan -var="environment=$ENVIRONMENT" -out=tfplan
    
    # Aplicar mudanças
    if [[ "$ENVIRONMENT" == "production" ]]; then
        log_warning "Deploy em PRODUÇÃO. Confirme digitando 'yes':"
        read -r confirmation
        if [[ "$confirmation" != "yes" ]]; then
            log_error "Deploy cancelado"
            exit 1
        fi
    fi
    
    terraform apply tfplan
    
    # Obter outputs
    export CLUSTER_ENDPOINT=$(terraform output -raw cluster_endpoint)
    export DB_ENDPOINT=$(terraform output -raw db_endpoint)
    export LOAD_BALANCER_DNS=$(terraform output -raw load_balancer_dns)
    
    log_success "Infraestrutura deployada"
}

# Build das imagens Docker
build_images() {
    log_info "Fazendo build das imagens Docker..."
    
    cd "$PROJECT_ROOT"
    
    # Build da imagem do backend
    docker build -t "movaly-backend:$ENVIRONMENT" -f backend/Dockerfile backend/
    
    # Build da imagem do frontend
    docker build -t "movaly-frontend:$ENVIRONMENT" -f frontend/Dockerfile frontend/
    
    # Tag para ECR
    local account_id=$(aws sts get-caller-identity --query Account --output text)
    local ecr_registry="$account_id.dkr.ecr.$AWS_REGION.amazonaws.com"
    
    docker tag "movaly-backend:$ENVIRONMENT" "$ecr_registry/movaly-backend:$ENVIRONMENT"
    docker tag "movaly-frontend:$ENVIRONMENT" "$ecr_registry/movaly-frontend:$ENVIRONMENT"
    
    # Push para ECR
    aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$ecr_registry"
    
    docker push "$ecr_registry/movaly-backend:$ENVIRONMENT"
    docker push "$ecr_registry/movaly-frontend:$ENVIRONMENT"
    
    log_success "Imagens Docker criadas e enviadas"
}

# Deploy no Kubernetes
deploy_kubernetes() {
    log_info "Fazendo deploy no Kubernetes..."
    
    # Configurar kubectl
    aws eks update-kubeconfig --region "$AWS_REGION" --name "$CLUSTER_NAME"
    
    cd "$PROJECT_ROOT/k8s"
    
    # Aplicar configurações
    kubectl apply -f namespace.yaml
    kubectl apply -f configmap-$ENVIRONMENT.yaml
    kubectl apply -f secrets-$ENVIRONMENT.yaml
    kubectl apply -f backend-deployment.yaml
    kubectl apply -f frontend-deployment.yaml
    kubectl apply -f services.yaml
    kubectl apply -f ingress-$ENVIRONMENT.yaml
    
    # Aguardar rollout
    kubectl rollout status deployment/movaly-backend -n movaly-$ENVIRONMENT --timeout=600s
    kubectl rollout status deployment/movaly-frontend -n movaly-$ENVIRONMENT --timeout=600s
    
    log_success "Deploy no Kubernetes concluído"
}

# Executar migrações do banco
run_migrations() {
    log_info "Executando migrações do banco de dados..."
    
    # Executar migrações via job do Kubernetes
    kubectl apply -f "$PROJECT_ROOT/k8s/migration-job-$ENVIRONMENT.yaml"
    
    # Aguardar conclusão
    kubectl wait --for=condition=complete job/db-migration -n movaly-$ENVIRONMENT --timeout=300s
    
    # Verificar se foi bem-sucedida
    if kubectl get job db-migration -n movaly-$ENVIRONMENT -o jsonpath='{.status.conditions[?(@.type=="Failed")].status}' | grep -q True; then
        log_error "Migração do banco falhou"
        kubectl logs job/db-migration -n movaly-$ENVIRONMENT
        exit 1
    fi
    
    log_success "Migrações executadas"
}

# Executar seed data (apenas staging)
run_seed_data() {
    if [[ "$ENVIRONMENT" == "staging" ]]; then
        log_info "Executando seed data..."
        
        kubectl apply -f "$PROJECT_ROOT/k8s/seed-job-staging.yaml"
        kubectl wait --for=condition=complete job/seed-data -n movaly-staging --timeout=600s
        
        log_success "Seed data executado"
    fi
}

# Verificar saúde do sistema
health_check() {
    log_info "Verificando saúde do sistema..."
    
    local max_attempts=30
    local attempt=1
    
    while [[ $attempt -le $max_attempts ]]; do
        if curl -f "https://$DOMAIN/health" &> /dev/null; then
            log_success "Sistema está saudável"
            return 0
        fi
        
        log_warning "Tentativa $attempt/$max_attempts - Sistema ainda não está respondendo"
        sleep 10
        ((attempt++))
    done
    
    log_error "Sistema não está respondendo após $max_attempts tentativas"
    return 1
}

# Executar testes de fumaça
smoke_tests() {
    log_info "Executando testes de fumaça..."
    
    # Testes básicos de API
    local endpoints=(
        "/health"
        "/api/v1/auth/me"
        "/api/v1/condominios"
        "/api/v1/dashboard"
    )
    
    for endpoint in "${endpoints[@]}"; do
        if ! curl -f "https://$DOMAIN$endpoint" &> /dev/null; then
            log_error "Endpoint $endpoint não está respondendo"
            return 1
        fi
    done
    
    log_success "Testes de fumaça passaram"
}

# Configurar monitoramento
setup_monitoring() {
    log_info "Configurando monitoramento..."
    
    # Deploy do Prometheus e Grafana
    kubectl apply -f "$PROJECT_ROOT/k8s/monitoring/"
    
    # Configurar alertas
    kubectl apply -f "$PROJECT_ROOT/k8s/alerts-$ENVIRONMENT.yaml"
    
    log_success "Monitoramento configurado"
}

# Rollback em caso de falha
rollback() {
    log_warning "Iniciando rollback..."
    
    # Rollback do Kubernetes
    kubectl rollout undo deployment/movaly-backend -n movaly-$ENVIRONMENT
    kubectl rollout undo deployment/movaly-frontend -n movaly-$ENVIRONMENT
    
    # Aguardar rollback
    kubectl rollout status deployment/movaly-backend -n movaly-$ENVIRONMENT --timeout=300s
    kubectl rollout status deployment/movaly-frontend -n movaly-$ENVIRONMENT --timeout=300s
    
    log_success "Rollback concluído"
}

# Notificar equipe
notify_team() {
    local status="$1"
    local message="Deploy do Movaly para $ENVIRONMENT: $status"
    
    # Slack notification (se configurado)
    if [[ -n "${SLACK_WEBHOOK_URL:-}" ]]; then
        curl -X POST -H 'Content-type: application/json' \
            --data "{\"text\":\"$message\"}" \
            "$SLACK_WEBHOOK_URL"
    fi
    
    # Email notification (se configurado)
    if [[ -n "${NOTIFICATION_EMAIL:-}" ]]; then
        echo "$message" | mail -s "Deploy Movaly" "$NOTIFICATION_EMAIL"
    fi
}

# Função principal
main() {
    echo "🚀 DEPLOY AUTOMATIZADO - SISTEMA MOVALY"
    echo "========================================"
    echo "Ambiente: $ENVIRONMENT"
    echo "Região AWS: $AWS_REGION"
    echo "Cluster: $CLUSTER_NAME"
    echo "Domínio: $DOMAIN"
    echo ""
    
    # Verificar se é rollback
    if [[ "$ROLLBACK" == "--rollback" ]]; then
        rollback
        notify_team "ROLLBACK CONCLUÍDO"
        exit 0
    fi
    
    # Executar deploy
    local start_time=$(date +%s)
    
    trap 'log_error "Deploy falhou. Executando rollback..."; rollback; notify_team "FALHOU"; exit 1' ERR
    
    check_prerequisites
    backup_before_deploy
    deploy_infrastructure
    build_images
    deploy_kubernetes
    run_migrations
    run_seed_data
    setup_monitoring
    
    if health_check && smoke_tests; then
        local end_time=$(date +%s)
        local duration=$((end_time - start_time))
        
        log_success "Deploy concluído com sucesso em ${duration}s"
        notify_team "SUCESSO"
        
        echo ""
        echo "🎉 DEPLOY CONCLUÍDO!"
        echo "==================="
        echo "URL: https://$DOMAIN"
        echo "Admin: https://$DOMAIN/admin"
        echo "Monitoramento: https://monitoring.$DOMAIN"
        echo "Documentação: https://docs.$DOMAIN"
    else
        log_error "Verificações de saúde falharam"
        rollback
        notify_team "FALHOU"
        exit 1
    fi
}

# Executar apenas se chamado diretamente
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi

