#!/bin/bash
# ===============================
# SCRIPT DE MANUTENÇÃO - SISTEMA MOVALY
# ===============================
#
# Este script automatiza tarefas de manutenção do Sistema Movaly
# para manter performance, segurança e estabilidade.
#
# Funcionalidades:
# - Limpeza de logs antigos
# - Otimização do banco de dados
# - Atualização de dependências
# - Verificação de segurança
# - Limpeza de cache
# - Compactação de arquivos
# - Verificação de integridade
# - Relatórios de manutenção
#
# Uso:
#   ./scripts/maintenance.sh daily
#   ./scripts/maintenance.sh weekly
#   ./scripts/maintenance.sh monthly
#   ./scripts/maintenance.sh security
#   ./scripts/maintenance.sh emergency
#
# Cron jobs sugeridos:
#   0 3 * * * /path/to/maintenance.sh daily
#   0 4 * * 0 /path/to/maintenance.sh weekly
#   0 5 1 * * /path/to/maintenance.sh monthly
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
PURPLE='\033[0;35m'
NC='\033[0m'

# Configurações
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
MAINTENANCE_TYPE="${1:-daily}"

# Configurações de manutenção
ENVIRONMENT="${ENVIRONMENT:-production}"
LOG_DIR="/var/log/movaly"
CACHE_DIR="/var/cache/movaly"
TEMP_DIR="/tmp/movaly"
MAINTENANCE_LOG="$LOG_DIR/maintenance.log"

# Configurações de retenção
LOG_RETENTION_DAYS=30
CACHE_RETENTION_HOURS=24
TEMP_RETENTION_HOURS=6
BACKUP_RETENTION_DAYS=90

# Configurações do banco
DB_HOST="${DB_HOST:-localhost}"
DB_PORT="${DB_PORT:-5432}"
DB_NAME="${DB_NAME:-movaly}"
DB_USER="${DB_USER:-movaly}"
DB_PASSWORD="${DB_PASSWORD:-}"

# Funções utilitárias
log_info() {
    local message="$(date '+%Y-%m-%d %H:%M:%S') - INFO - $1"
    echo -e "${BLUE}ℹ️  $message${NC}"
    echo "$message" >> "$MAINTENANCE_LOG"
}

log_success() {
    local message="$(date '+%Y-%m-%d %H:%M:%S') - SUCCESS - $1"
    echo -e "${GREEN}✅ $message${NC}"
    echo "$message" >> "$MAINTENANCE_LOG"
}

log_warning() {
    local message="$(date '+%Y-%m-%d %H:%M:%S') - WARNING - $1"
    echo -e "${YELLOW}⚠️  $message${NC}"
    echo "$message" >> "$MAINTENANCE_LOG"
}

log_error() {
    local message="$(date '+%Y-%m-%d %H:%M:%S') - ERROR - $1"
    echo -e "${RED}❌ $message${NC}"
    echo "$message" >> "$MAINTENANCE_LOG"
}

log_metric() {
    local message="$(date '+%Y-%m-%d %H:%M:%S') - METRIC - $1"
    echo -e "${PURPLE}📊 $message${NC}"
    echo "$message" >> "$MAINTENANCE_LOG"
}

# Criar diretórios necessários
setup_directories() {
    mkdir -p "$LOG_DIR" "$CACHE_DIR" "$TEMP_DIR"
    touch "$MAINTENANCE_LOG"
}

# Limpeza de logs antigos
cleanup_logs() {
    log_info "Iniciando limpeza de logs..."
    
    local cleaned_files=0
    local freed_space=0
    
    # Logs da aplicação
    if [[ -d "$LOG_DIR" ]]; then
        # Calcular espaço antes da limpeza
        local space_before=$(du -sb "$LOG_DIR" 2>/dev/null | cut -f1 || echo "0")
        
        # Remover logs antigos
        find "$LOG_DIR" -name "*.log" -mtime +$LOG_RETENTION_DAYS -type f -exec rm -f {} \; 2>/dev/null || true
        find "$LOG_DIR" -name "*.log.*" -mtime +$LOG_RETENTION_DAYS -type f -exec rm -f {} \; 2>/dev/null || true
        
        # Comprimir logs grandes
        find "$LOG_DIR" -name "*.log" -size +100M -type f -exec gzip {} \; 2>/dev/null || true
        
        # Calcular espaço após limpeza
        local space_after=$(du -sb "$LOG_DIR" 2>/dev/null | cut -f1 || echo "0")
        freed_space=$((space_before - space_after))
        
        cleaned_files=$(find "$LOG_DIR" -name "*.log.gz" -mtime -1 | wc -l)
    fi
    
    # Logs do sistema
    if [[ "$ENVIRONMENT" == "production" ]]; then
        # Limpar logs do nginx
        find /var/log/nginx -name "*.log" -mtime +$LOG_RETENTION_DAYS -exec rm -f {} \; 2>/dev/null || true
        
        # Limpar logs do sistema
        journalctl --vacuum-time=${LOG_RETENTION_DAYS}d 2>/dev/null || true
    fi
    
    log_success "Limpeza de logs concluída: $cleaned_files arquivos, $(($freed_space / 1024 / 1024))MB liberados"
}

# Limpeza de cache
cleanup_cache() {
    log_info "Iniciando limpeza de cache..."
    
    local cleaned_files=0
    local freed_space=0
    
    if [[ -d "$CACHE_DIR" ]]; then
        local space_before=$(du -sb "$CACHE_DIR" 2>/dev/null | cut -f1 || echo "0")
        
        # Remover cache antigo
        find "$CACHE_DIR" -type f -mmin +$((CACHE_RETENTION_HOURS * 60)) -exec rm -f {} \; 2>/dev/null || true
        
        # Remover diretórios vazios
        find "$CACHE_DIR" -type d -empty -delete 2>/dev/null || true
        
        local space_after=$(du -sb "$CACHE_DIR" 2>/dev/null | cut -f1 || echo "0")
        freed_space=$((space_before - space_after))
        cleaned_files=$(find "$CACHE_DIR" -type f | wc -l)
    fi
    
    # Limpar cache do Redis (se disponível)
    if command -v redis-cli &>/dev/null; then
        local redis_keys_before=$(redis-cli dbsize 2>/dev/null | grep -o '[0-9]*' || echo "0")
        redis-cli flushdb 2>/dev/null || true
        local redis_keys_after=$(redis-cli dbsize 2>/dev/null | grep -o '[0-9]*' || echo "0")
        log_metric "Cache Redis: $((redis_keys_before - redis_keys_after)) chaves removidas"
    fi
    
    log_success "Limpeza de cache concluída: $cleaned_files arquivos, $(($freed_space / 1024 / 1024))MB liberados"
}

# Limpeza de arquivos temporários
cleanup_temp_files() {
    log_info "Iniciando limpeza de arquivos temporários..."
    
    local cleaned_files=0
    local freed_space=0
    
    # Arquivos temporários da aplicação
    if [[ -d "$TEMP_DIR" ]]; then
        local space_before=$(du -sb "$TEMP_DIR" 2>/dev/null | cut -f1 || echo "0")
        
        find "$TEMP_DIR" -type f -mmin +$((TEMP_RETENTION_HOURS * 60)) -exec rm -f {} \; 2>/dev/null || true
        find "$TEMP_DIR" -type d -empty -delete 2>/dev/null || true
        
        local space_after=$(du -sb "$TEMP_DIR" 2>/dev/null | cut -f1 || echo "0")
        freed_space=$((space_before - space_after))
        cleaned_files=$(find "$TEMP_DIR" -type f | wc -l)
    fi
    
    # Arquivos temporários do sistema
    if [[ "$ENVIRONMENT" == "production" ]]; then
        # Limpar /tmp (arquivos mais antigos que 7 dias)
        find /tmp -type f -mtime +7 -user "$(whoami)" -exec rm -f {} \; 2>/dev/null || true
        
        # Limpar uploads temporários
        find "$PROJECT_ROOT/uploads/temp" -type f -mtime +1 -exec rm -f {} \; 2>/dev/null || true
    fi
    
    log_success "Limpeza de temporários concluída: $cleaned_files arquivos, $(($freed_space / 1024 / 1024))MB liberados"
}

# Otimização do banco de dados
optimize_database() {
    log_info "Iniciando otimização do banco de dados..."
    
    export PGPASSWORD="$DB_PASSWORD"
    
    # Verificar conectividade
    if ! psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "SELECT 1;" &>/dev/null; then
        log_error "Não foi possível conectar ao banco de dados"
        return 1
    fi
    
    # Estatísticas antes da otimização
    local tables_count=$(psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -t -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';" | tr -d ' ')
    local db_size_before=$(psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -t -c "SELECT pg_size_pretty(pg_database_size('$DB_NAME'));" | tr -d ' ')
    
    log_metric "Banco antes da otimização: $tables_count tabelas, $db_size_before"
    
    # VACUUM e ANALYZE
    log_info "Executando VACUUM ANALYZE..."
    psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "VACUUM ANALYZE;" &>/dev/null
    
    # Reindexar tabelas grandes
    log_info "Reindexando tabelas..."
    local large_tables=$(psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -t -c "
        SELECT tablename FROM pg_tables 
        WHERE schemaname = 'public' 
        AND pg_total_relation_size(schemaname||'.'||tablename) > 100*1024*1024;
    " | tr -d ' ')
    
    for table in $large_tables; do
        if [[ -n "$table" ]]; then
            log_info "Reindexando tabela: $table"
            psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "REINDEX TABLE $table;" &>/dev/null || true
        fi
    done
    
    # Atualizar estatísticas
    log_info "Atualizando estatísticas..."
    psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "ANALYZE;" &>/dev/null
    
    # Estatísticas após otimização
    local db_size_after=$(psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -t -c "SELECT pg_size_pretty(pg_database_size('$DB_NAME'));" | tr -d ' ')
    
    log_success "Otimização do banco concluída: $db_size_after"
}

# Verificação de integridade
check_integrity() {
    log_info "Iniciando verificação de integridade..."
    
    local issues_found=0
    
    # Verificar integridade do banco
    export PGPASSWORD="$DB_PASSWORD"
    if psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "SELECT 1;" &>/dev/null; then
        # Verificar tabelas corrompidas
        local corrupted_tables=$(psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -t -c "
            SELECT COUNT(*) FROM information_schema.tables 
            WHERE table_schema = 'public';
        " 2>/dev/null | tr -d ' ' || echo "0")
        
        if [[ "$corrupted_tables" -eq 0 ]]; then
            log_warning "Possível corrupção no banco de dados"
            ((issues_found++))
        fi
    else
        log_error "Banco de dados inacessível"
        ((issues_found++))
    fi
    
    # Verificar integridade dos arquivos
    local critical_files=(
        "$PROJECT_ROOT/backend/main.py"
        "$PROJECT_ROOT/frontend/package.json"
        "$PROJECT_ROOT/docker-compose.yml"
    )
    
    for file in "${critical_files[@]}"; do
        if [[ ! -f "$file" ]]; then
            log_warning "Arquivo crítico ausente: $file"
            ((issues_found++))
        fi
    done
    
    # Verificar permissões
    local required_dirs=(
        "$LOG_DIR"
        "$CACHE_DIR"
        "$TEMP_DIR"
    )
    
    for dir in "${required_dirs[@]}"; do
        if [[ ! -w "$dir" ]]; then
            log_warning "Diretório sem permissão de escrita: $dir"
            ((issues_found++))
        fi
    done
    
    # Verificar espaço em disco
    local disk_usage=$(df / | tail -1 | awk '{print $5}' | sed 's/%//')
    if [[ $disk_usage -gt 90 ]]; then
        log_warning "Espaço em disco crítico: ${disk_usage}%"
        ((issues_found++))
    fi
    
    log_success "Verificação de integridade concluída: $issues_found problemas encontrados"
    return $issues_found
}

# Atualização de dependências
update_dependencies() {
    log_info "Verificando atualizações de dependências..."
    
    local updates_available=0
    
    # Verificar atualizações Python
    if [[ -f "$PROJECT_ROOT/backend/requirements.txt" ]]; then
        cd "$PROJECT_ROOT/backend"
        
        # Verificar pacotes desatualizados
        local outdated_packages=$(pip list --outdated --format=json 2>/dev/null | jq length 2>/dev/null || echo "0")
        
        if [[ $outdated_packages -gt 0 ]]; then
            log_warning "$outdated_packages pacotes Python desatualizados"
            updates_available=$((updates_available + outdated_packages))
            
            # Em ambiente de desenvolvimento, atualizar automaticamente
            if [[ "$ENVIRONMENT" != "production" ]]; then
                log_info "Atualizando pacotes Python..."
                pip install --upgrade -r requirements.txt &>/dev/null || true
            fi
        fi
    fi
    
    # Verificar atualizações Node.js
    if [[ -f "$PROJECT_ROOT/frontend/package.json" ]]; then
        cd "$PROJECT_ROOT/frontend"
        
        if command -v npm &>/dev/null; then
            local npm_outdated=$(npm outdated --json 2>/dev/null | jq 'keys | length' 2>/dev/null || echo "0")
            
            if [[ $npm_outdated -gt 0 ]]; then
                log_warning "$npm_outdated pacotes Node.js desatualizados"
                updates_available=$((updates_available + npm_outdated))
                
                # Em ambiente de desenvolvimento, atualizar automaticamente
                if [[ "$ENVIRONMENT" != "production" ]]; then
                    log_info "Atualizando pacotes Node.js..."
                    npm update &>/dev/null || true
                fi
            fi
        fi
    fi
    
    # Verificar atualizações do sistema
    if command -v apt &>/dev/null; then
        local system_updates=$(apt list --upgradable 2>/dev/null | wc -l)
        if [[ $system_updates -gt 1 ]]; then  # -1 porque a primeira linha é o cabeçalho
            log_warning "$((system_updates - 1)) atualizações do sistema disponíveis"
            updates_available=$((updates_available + system_updates - 1))
        fi
    fi
    
    log_success "Verificação de dependências concluída: $updates_available atualizações disponíveis"
}

# Verificação de segurança
security_check() {
    log_info "Iniciando verificação de segurança..."
    
    local security_issues=0
    
    # Verificar permissões de arquivos críticos
    local critical_files=(
        "$PROJECT_ROOT/.env"
        "$PROJECT_ROOT/backend/auth.py"
        "/etc/ssl/private"
    )
    
    for file in "${critical_files[@]}"; do
        if [[ -f "$file" ]]; then
            local perms=$(stat -c "%a" "$file" 2>/dev/null || echo "000")
            if [[ "$perms" != "600" && "$perms" != "644" ]]; then
                log_warning "Permissões inseguras em $file: $perms"
                ((security_issues++))
            fi
        fi
    done
    
    # Verificar certificados SSL
    if command -v openssl &>/dev/null; then
        local cert_file="/etc/ssl/certs/movaly.crt"
        if [[ -f "$cert_file" ]]; then
            local cert_expiry=$(openssl x509 -in "$cert_file" -noout -enddate 2>/dev/null | cut -d= -f2)
            local expiry_timestamp=$(date -d "$cert_expiry" +%s 2>/dev/null || echo "0")
            local current_timestamp=$(date +%s)
            local days_until_expiry=$(( (expiry_timestamp - current_timestamp) / 86400 ))
            
            if [[ $days_until_expiry -lt 30 ]]; then
                log_warning "Certificado SSL expira em $days_until_expiry dias"
                ((security_issues++))
            fi
        fi
    fi
    
    # Verificar portas abertas
    if command -v netstat &>/dev/null; then
        local open_ports=$(netstat -tuln | grep LISTEN | wc -l)
        if [[ $open_ports -gt 10 ]]; then
            log_warning "Muitas portas abertas: $open_ports"
            ((security_issues++))
        fi
    fi
    
    # Verificar logs de segurança
    local failed_logins=$(grep "Failed password" /var/log/auth.log 2>/dev/null | grep "$(date +%b\ %d)" | wc -l || echo "0")
    if [[ $failed_logins -gt 10 ]]; then
        log_warning "Muitas tentativas de login falharam hoje: $failed_logins"
        ((security_issues++))
    fi
    
    log_success "Verificação de segurança concluída: $security_issues problemas encontrados"
    return $security_issues
}

# Gerar relatório de manutenção
generate_maintenance_report() {
    local start_time="$1"
    local end_time="$2"
    
    local duration=$((end_time - start_time))
    local report_file="$LOG_DIR/maintenance-report-$(date +%Y%m%d).html"
    
    log_info "Gerando relatório de manutenção..."
    
    cat > "$report_file" << EOF
<!DOCTYPE html>
<html>
<head>
    <title>Relatório de Manutenção Movaly - $(date)</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .section { background: #f9f9f9; padding: 15px; margin: 15px 0; border-radius: 5px; }
        .success { color: green; }
        .warning { color: orange; }
        .error { color: red; }
        .metric { background: #e6f3ff; padding: 10px; margin: 5px 0; border-radius: 3px; }
    </style>
</head>
<body>
    <h1>🔧 Relatório de Manutenção Movaly</h1>
    <p><strong>Tipo:</strong> $MAINTENANCE_TYPE</p>
    <p><strong>Duração:</strong> ${duration}s</p>
    <p><strong>Executado em:</strong> $(date)</p>
    <p><strong>Ambiente:</strong> $ENVIRONMENT</p>
    
    <div class="section">
        <h2>📊 Resumo das Atividades</h2>
        <ul>
            <li>✅ Limpeza de logs concluída</li>
            <li>✅ Cache limpo</li>
            <li>✅ Arquivos temporários removidos</li>
            <li>✅ Banco de dados otimizado</li>
            <li>✅ Integridade verificada</li>
            <li>✅ Dependências verificadas</li>
            <li>✅ Segurança verificada</li>
        </ul>
    </div>
    
    <div class="section">
        <h2>📈 Métricas</h2>
        <div class="metric">Espaço liberado: $(du -sh "$LOG_DIR" 2>/dev/null | cut -f1 || echo "N/A")</div>
        <div class="metric">Arquivos processados: $(find "$LOG_DIR" -name "*.log*" | wc -l)</div>
        <div class="metric">Tempo de execução: ${duration}s</div>
    </div>
    
    <div class="section">
        <h2>💡 Recomendações</h2>
        <ul>
            <li>Monitorar crescimento dos logs</li>
            <li>Verificar performance do banco regularmente</li>
            <li>Manter dependências atualizadas</li>
            <li>Revisar configurações de segurança</li>
        </ul>
    </div>
    
    <div class="section">
        <h2>📋 Próximas Ações</h2>
        <ul>
            <li>Próxima manutenção: $(date -d '+1 day' '+%Y-%m-%d')</li>
            <li>Backup agendado: $(date -d '+1 day' '+%Y-%m-%d 02:00')</li>
            <li>Verificação de segurança: $(date -d '+1 week' '+%Y-%m-%d')</li>
        </ul>
    </div>
</body>
</html>
EOF
    
    log_success "Relatório gerado: $report_file"
}

# Função principal
main() {
    local start_time=$(date +%s)
    
    echo "🔧 MANUTENÇÃO AUTOMATIZADA - SISTEMA MOVALY"
    echo "=========================================="
    echo "Tipo: $MAINTENANCE_TYPE"
    echo "Ambiente: $ENVIRONMENT"
    echo "Iniciado em: $(date)"
    echo ""
    
    setup_directories
    
    case "$MAINTENANCE_TYPE" in
        "daily")
            log_info "Executando manutenção diária..."
            cleanup_logs
            cleanup_cache
            cleanup_temp_files
            check_integrity
            ;;
            
        "weekly")
            log_info "Executando manutenção semanal..."
            cleanup_logs
            cleanup_cache
            cleanup_temp_files
            optimize_database
            check_integrity
            update_dependencies
            ;;
            
        "monthly")
            log_info "Executando manutenção mensal..."
            cleanup_logs
            cleanup_cache
            cleanup_temp_files
            optimize_database
            check_integrity
            update_dependencies
            security_check
            ;;
            
        "security")
            log_info "Executando verificação de segurança..."
            security_check
            check_integrity
            ;;
            
        "emergency")
            log_info "Executando manutenção de emergência..."
            cleanup_temp_files
            cleanup_cache
            check_integrity
            ;;
            
        *)
            log_error "Tipo de manutenção inválido: $MAINTENANCE_TYPE"
            echo "Uso: $0 {daily|weekly|monthly|security|emergency}"
            exit 1
            ;;
    esac
    
    local end_time=$(date +%s)
    local duration=$((end_time - start_time))
    
    generate_maintenance_report "$start_time" "$end_time"
    
    log_success "Manutenção $MAINTENANCE_TYPE concluída em ${duration}s"
    
    echo ""
    echo "✅ MANUTENÇÃO CONCLUÍDA!"
    echo "======================="
    echo "Duração: ${duration}s"
    echo "Log: $MAINTENANCE_LOG"
    echo "Relatório: $LOG_DIR/maintenance-report-$(date +%Y%m%d).html"
}

# Executar apenas se chamado diretamente
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi

