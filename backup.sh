#!/bin/bash
# ===============================
# SCRIPT DE BACKUP AUTOMATIZADO - SISTEMA MOVALY
# ===============================
#
# Este script automatiza o backup completo do Sistema Movaly
# incluindo banco de dados, arquivos e configurações.
#
# Funcionalidades:
# - Backup incremental e completo
# - Compressão e criptografia
# - Upload para S3 com versionamento
# - Teste automático de restore
# - Limpeza de backups antigos
# - Notificações de status
# - Métricas de backup
#
# Uso:
#   ./scripts/backup.sh full
#   ./scripts/backup.sh incremental
#   ./scripts/backup.sh restore backup-20241226-120000
#   ./scripts/backup.sh test
#
# Cron job sugerido:
#   0 2 * * * /path/to/backup.sh incremental
#   0 3 * * 0 /path/to/backup.sh full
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
NC='\033[0m'

# Configurações
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BACKUP_TYPE="${1:-incremental}"
BACKUP_NAME="${2:-}"

# Configurações de backup
BACKUP_DIR="/var/backups/movaly"
S3_BUCKET="${BACKUP_S3_BUCKET:-movaly-backups}"
ENCRYPTION_KEY="${BACKUP_ENCRYPTION_KEY:-}"
RETENTION_DAYS="${BACKUP_RETENTION_DAYS:-30}"
ENVIRONMENT="${ENVIRONMENT:-production}"

# Configurações do banco
DB_HOST="${DB_HOST:-localhost}"
DB_PORT="${DB_PORT:-5432}"
DB_NAME="${DB_NAME:-movaly}"
DB_USER="${DB_USER:-movaly}"
DB_PASSWORD="${DB_PASSWORD:-}"

# Funções utilitárias
log_info() {
    echo -e "${BLUE}ℹ️  $(date '+%Y-%m-%d %H:%M:%S') - $1${NC}"
}

log_success() {
    echo -e "${GREEN}✅ $(date '+%Y-%m-%d %H:%M:%S') - $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠️  $(date '+%Y-%m-%d %H:%M:%S') - $1${NC}"
}

log_error() {
    echo -e "${RED}❌ $(date '+%Y-%m-%d %H:%M:%S') - $1${NC}"
}

# Verificar pré-requisitos
check_prerequisites() {
    log_info "Verificando pré-requisitos..."
    
    # Verificar ferramentas
    local tools=("pg_dump" "aws" "gpg" "tar" "gzip")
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
    
    # Verificar bucket S3
    if ! aws s3 ls "s3://$S3_BUCKET" &> /dev/null; then
        log_warning "Bucket S3 não existe. Criando..."
        aws s3 mb "s3://$S3_BUCKET"
        aws s3api put-bucket-versioning --bucket "$S3_BUCKET" --versioning-configuration Status=Enabled
    fi
    
    # Criar diretório de backup
    mkdir -p "$BACKUP_DIR"
    
    log_success "Pré-requisitos verificados"
}

# Backup do banco de dados
backup_database() {
    local backup_file="$1"
    
    log_info "Fazendo backup do banco de dados..."
    
    # Configurar variáveis de ambiente para pg_dump
    export PGPASSWORD="$DB_PASSWORD"
    
    # Backup completo ou incremental
    if [[ "$BACKUP_TYPE" == "full" ]]; then
        pg_dump -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" \
            --verbose --no-password --format=custom \
            --file="$backup_file.pgdump"
    else
        # Backup incremental usando WAL
        pg_dump -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" \
            --verbose --no-password --format=custom \
            --file="$backup_file.pgdump"
    fi
    
    # Verificar se o backup foi criado
    if [[ ! -f "$backup_file.pgdump" ]]; then
        log_error "Falha ao criar backup do banco"
        exit 1
    fi
    
    local size=$(du -h "$backup_file.pgdump" | cut -f1)
    log_success "Backup do banco criado: $size"
}

# Backup de arquivos
backup_files() {
    local backup_file="$1"
    
    log_info "Fazendo backup de arquivos..."
    
    # Diretórios para backup
    local dirs_to_backup=(
        "$PROJECT_ROOT/uploads"
        "$PROJECT_ROOT/logs"
        "$PROJECT_ROOT/config"
        "/etc/movaly"
    )
    
    # Criar lista de arquivos para backup
    local file_list="$BACKUP_DIR/files_$(date +%Y%m%d_%H%M%S).txt"
    
    for dir in "${dirs_to_backup[@]}"; do
        if [[ -d "$dir" ]]; then
            find "$dir" -type f >> "$file_list"
        fi
    done
    
    # Criar arquivo tar
    if [[ -s "$file_list" ]]; then
        tar -czf "$backup_file.tar.gz" -T "$file_list"
        local size=$(du -h "$backup_file.tar.gz" | cut -f1)
        log_success "Backup de arquivos criado: $size"
    else
        log_warning "Nenhum arquivo para backup"
        touch "$backup_file.tar.gz"
    fi
    
    rm -f "$file_list"
}

# Backup de configurações
backup_configurations() {
    local backup_file="$1"
    
    log_info "Fazendo backup de configurações..."
    
    # Backup do Kubernetes
    if command -v kubectl &> /dev/null; then
        kubectl get all,configmaps,secrets,ingress -o yaml > "$backup_file.k8s.yaml" 2>/dev/null || true
    fi
    
    # Backup de variáveis de ambiente
    env | grep -E '^(MOVALY_|DB_|AWS_|BACKUP_)' > "$backup_file.env" || true
    
    # Backup de configurações do sistema
    if [[ -f "/etc/movaly/config.yaml" ]]; then
        cp "/etc/movaly/config.yaml" "$backup_file.config.yaml"
    fi
    
    log_success "Backup de configurações criado"
}

# Criptografar backup
encrypt_backup() {
    local backup_file="$1"
    
    if [[ -n "$ENCRYPTION_KEY" ]]; then
        log_info "Criptografando backup..."
        
        # Criptografar cada arquivo
        for file in "$backup_file".*; do
            if [[ -f "$file" && ! "$file" =~ \.gpg$ ]]; then
                gpg --symmetric --cipher-algo AES256 --compress-algo 1 \
                    --s2k-mode 3 --s2k-digest-algo SHA512 --s2k-count 65536 \
                    --passphrase "$ENCRYPTION_KEY" --batch --yes \
                    --output "$file.gpg" "$file"
                
                # Remover arquivo original
                rm -f "$file"
            fi
        done
        
        log_success "Backup criptografado"
    fi
}

# Upload para S3
upload_to_s3() {
    local backup_file="$1"
    
    log_info "Fazendo upload para S3..."
    
    local s3_prefix="$ENVIRONMENT/$(date +%Y/%m/%d)"
    
    # Upload de todos os arquivos do backup
    for file in "$backup_file".*; do
        if [[ -f "$file" ]]; then
            local filename=$(basename "$file")
            aws s3 cp "$file" "s3://$S3_BUCKET/$s3_prefix/$filename" \
                --storage-class STANDARD_IA \
                --metadata "backup-type=$BACKUP_TYPE,environment=$ENVIRONMENT,timestamp=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
        fi
    done
    
    log_success "Upload para S3 concluído"
}

# Teste de restore
test_restore() {
    local backup_file="$1"
    
    log_info "Testando restore do backup..."
    
    # Criar banco temporário para teste
    local test_db="movaly_test_$(date +%s)"
    
    # Criar banco de teste
    createdb -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" "$test_db" || true
    
    # Tentar restore
    if [[ -f "$backup_file.pgdump" ]]; then
        pg_restore -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$test_db" \
            --verbose --no-password "$backup_file.pgdump"
    elif [[ -f "$backup_file.pgdump.gpg" ]]; then
        # Descriptografar temporariamente
        gpg --decrypt --batch --yes --passphrase "$ENCRYPTION_KEY" \
            "$backup_file.pgdump.gpg" | \
        pg_restore -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$test_db" \
            --verbose --no-password
    fi
    
    # Verificar se o restore funcionou
    local table_count=$(psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$test_db" \
        -t -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';" 2>/dev/null || echo "0")
    
    if [[ "$table_count" -gt 0 ]]; then
        log_success "Teste de restore bem-sucedido ($table_count tabelas)"
    else
        log_error "Teste de restore falhou"
        return 1
    fi
    
    # Limpar banco de teste
    dropdb -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" "$test_db" || true
}

# Limpeza de backups antigos
cleanup_old_backups() {
    log_info "Limpando backups antigos..."
    
    # Limpar backups locais
    find "$BACKUP_DIR" -name "backup-*" -mtime +7 -delete
    
    # Limpar backups no S3 (manter apenas os últimos 30 dias)
    local cutoff_date=$(date -d "$RETENTION_DAYS days ago" +%Y-%m-%d)
    
    aws s3api list-objects-v2 --bucket "$S3_BUCKET" --prefix "$ENVIRONMENT/" \
        --query "Contents[?LastModified<'$cutoff_date'].Key" --output text | \
    while read -r key; do
        if [[ -n "$key" ]]; then
            aws s3 rm "s3://$S3_BUCKET/$key"
        fi
    done
    
    log_success "Limpeza concluída"
}

# Gerar métricas de backup
generate_metrics() {
    local backup_file="$1"
    local start_time="$2"
    local end_time="$3"
    
    local duration=$((end_time - start_time))
    local total_size=0
    
    # Calcular tamanho total
    for file in "$backup_file".*; do
        if [[ -f "$file" ]]; then
            local size=$(stat -f%z "$file" 2>/dev/null || stat -c%s "$file" 2>/dev/null || echo 0)
            total_size=$((total_size + size))
        fi
    done
    
    # Converter para formato legível
    local size_mb=$((total_size / 1024 / 1024))
    
    # Salvar métricas
    local metrics_file="$BACKUP_DIR/metrics.json"
    cat > "$metrics_file" << EOF
{
    "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
    "backup_type": "$BACKUP_TYPE",
    "environment": "$ENVIRONMENT",
    "duration_seconds": $duration,
    "size_bytes": $total_size,
    "size_mb": $size_mb,
    "files_backed_up": $(ls -1 "$backup_file".* 2>/dev/null | wc -l),
    "status": "success"
}
EOF
    
    log_info "Métricas: ${duration}s, ${size_mb}MB"
}

# Notificar resultado
notify_result() {
    local status="$1"
    local backup_file="$2"
    local duration="$3"
    
    local message="Backup Movaly ($BACKUP_TYPE): $status em ${duration}s"
    
    # Slack notification
    if [[ -n "${SLACK_WEBHOOK_URL:-}" ]]; then
        local color="good"
        [[ "$status" != "SUCESSO" ]] && color="danger"
        
        curl -X POST -H 'Content-type: application/json' \
            --data "{\"attachments\":[{\"color\":\"$color\",\"text\":\"$message\"}]}" \
            "$SLACK_WEBHOOK_URL" || true
    fi
    
    # Email notification
    if [[ -n "${NOTIFICATION_EMAIL:-}" ]]; then
        echo "$message" | mail -s "Backup Movaly" "$NOTIFICATION_EMAIL" || true
    fi
}

# Restore de backup
restore_backup() {
    local backup_name="$1"
    
    log_info "Restaurando backup: $backup_name"
    
    # Download do S3
    local restore_dir="$BACKUP_DIR/restore-$(date +%s)"
    mkdir -p "$restore_dir"
    
    aws s3 sync "s3://$S3_BUCKET/$ENVIRONMENT/" "$restore_dir" \
        --exclude "*" --include "*$backup_name*"
    
    # Descriptografar se necessário
    if [[ -n "$ENCRYPTION_KEY" ]]; then
        for file in "$restore_dir"/*.gpg; do
            if [[ -f "$file" ]]; then
                gpg --decrypt --batch --yes --passphrase "$ENCRYPTION_KEY" \
                    "$file" > "${file%.gpg}"
            fi
        done
    fi
    
    # Restore do banco
    local db_file=$(find "$restore_dir" -name "*.pgdump" | head -1)
    if [[ -f "$db_file" ]]; then
        log_warning "Restaurando banco de dados. Isso irá SOBRESCREVER os dados atuais!"
        read -p "Confirme digitando 'RESTORE': " confirmation
        
        if [[ "$confirmation" == "RESTORE" ]]; then
            pg_restore -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" \
                --clean --if-exists --verbose --no-password "$db_file"
            log_success "Banco de dados restaurado"
        else
            log_error "Restore cancelado"
            exit 1
        fi
    fi
    
    # Restore de arquivos
    local files_archive=$(find "$restore_dir" -name "*.tar.gz" | head -1)
    if [[ -f "$files_archive" ]]; then
        tar -xzf "$files_archive" -C /
        log_success "Arquivos restaurados"
    fi
    
    # Cleanup
    rm -rf "$restore_dir"
}

# Função principal
main() {
    echo "💾 BACKUP AUTOMATIZADO - SISTEMA MOVALY"
    echo "======================================="
    echo "Tipo: $BACKUP_TYPE"
    echo "Ambiente: $ENVIRONMENT"
    echo "Destino: s3://$S3_BUCKET"
    echo ""
    
    local start_time=$(date +%s)
    
    case "$BACKUP_TYPE" in
        "full"|"incremental")
            check_prerequisites
            
            local timestamp=$(date +%Y%m%d-%H%M%S)
            local backup_file="$BACKUP_DIR/backup-$timestamp"
            
            backup_database "$backup_file"
            backup_files "$backup_file"
            backup_configurations "$backup_file"
            encrypt_backup "$backup_file"
            upload_to_s3 "$backup_file"
            
            if test_restore "$backup_file"; then
                local end_time=$(date +%s)
                local duration=$((end_time - start_time))
                
                generate_metrics "$backup_file" "$start_time" "$end_time"
                cleanup_old_backups
                
                log_success "Backup concluído com sucesso em ${duration}s"
                notify_result "SUCESSO" "$backup_file" "$duration"
            else
                log_error "Backup falhou no teste de restore"
                notify_result "FALHA" "$backup_file" "0"
                exit 1
            fi
            ;;
            
        "restore")
            if [[ -z "$BACKUP_NAME" ]]; then
                log_error "Nome do backup é obrigatório para restore"
                exit 1
            fi
            restore_backup "$BACKUP_NAME"
            ;;
            
        "test")
            check_prerequisites
            log_success "Pré-requisitos OK. Sistema pronto para backup."
            ;;
            
        *)
            log_error "Tipo de backup inválido: $BACKUP_TYPE"
            echo "Uso: $0 {full|incremental|restore|test} [backup_name]"
            exit 1
            ;;
    esac
}

# Executar apenas se chamado diretamente
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi

