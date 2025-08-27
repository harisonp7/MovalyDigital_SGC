# 🚨 Runbooks Operacionais - Sistema Movaly

## 📋 **Índice**

1. [Visão Geral dos Runbooks](#visão-geral-dos-runbooks)
2. [Sistema Fora do Ar](#sistema-fora-do-ar)
3. [Banco de Dados Indisponível](#banco-de-dados-indisponível)
4. [Performance Degradada](#performance-degradada)
5. [Erro de Autenticação](#erro-de-autenticação)
6. [Falha no Deploy](#falha-no-deploy)
7. [Backup e Restore](#backup-e-restore)
8. [Incidente de Segurança](#incidente-de-segurança)
9. [Manutenção Programada](#manutenção-programada)
10. [Escalação de Incidentes](#escalação-de-incidentes)

---

## 🎯 **Visão Geral dos Runbooks**

Os runbooks são **procedimentos operacionais padronizados** para resposta rápida a incidentes no Sistema Movaly.

### **📋 Estrutura Padrão**

Cada runbook segue a estrutura:

1. **🎯 Objetivo** - O que resolver
2. **🚨 Sintomas** - Como identificar o problema
3. **🔍 Diagnóstico** - Como investigar
4. **🛠️ Resolução** - Passos para corrigir
5. **✅ Verificação** - Como confirmar a correção
6. **📊 Pós-incidente** - Ações após resolução

### **⏱️ Tempos de Resposta**

```python
RESPONSE_TIMES = {
    "critical": "< 15 minutes",
    "high": "< 1 hour", 
    "medium": "< 4 hours",
    "low": "< 24 hours"
}
```

---

## 🔴 **Sistema Fora do Ar**

### **🎯 Objetivo**
Restaurar a disponibilidade completa do Sistema Movaly quando está completamente inacessível.

### **🚨 Sintomas**
- ❌ Frontend não carrega (timeout/erro 502/503)
- ❌ API não responde
- ❌ Health checks falhando
- ❌ Usuários reportando indisponibilidade

### **🔍 Diagnóstico Rápido**

#### **1. Verificação Inicial (2 minutos)**
```bash
# Verificar status dos serviços
make check

# Verificar containers
docker ps

# Verificar logs recentes
docker logs --tail=50 movaly_backend
docker logs --tail=50 movaly_frontend

# Verificar conectividade
curl -f http://localhost:8000/health
curl -f http://localhost:3000
```

#### **2. Verificação de Infraestrutura (3 minutos)**
```bash
# Verificar recursos do sistema
free -h
df -h
top

# Verificar rede
ping 8.8.8.8
netstat -tulpn | grep :8000

# Verificar logs do sistema
journalctl -xe --since "10 minutes ago"
```

### **🛠️ Resolução**

#### **Cenário 1: Container Parado**
```bash
# Verificar status
docker ps -a

# Reiniciar containers
docker-compose restart

# Ou reiniciar específico
docker-compose restart backend
docker-compose restart frontend

# Verificar logs
docker-compose logs -f
```

#### **Cenário 2: Erro de Configuração**
```bash
# Verificar arquivo .env
cat .env | grep -v "^#" | grep -v "^$"

# Verificar docker-compose
docker-compose config

# Recriar containers se necessário
docker-compose down
docker-compose up -d --build
```

#### **Cenário 3: Problema de Banco**
```bash
# Verificar PostgreSQL
docker-compose exec postgres pg_isready -U movaly_user

# Verificar conexões
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "SELECT count(*) FROM pg_stat_activity;"

# Reiniciar banco se necessário
docker-compose restart postgres
sleep 30
docker-compose restart backend
```

#### **Cenário 4: Falta de Recursos**
```bash
# Liberar espaço em disco
docker system prune -f
docker volume prune -f

# Verificar memória
free -h

# Reiniciar sistema se necessário
sudo reboot
```

### **✅ Verificação**
```bash
# Verificar todos os serviços
make check

# Testar funcionalidades críticas
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@movaly.com","password":"admin123"}'

# Verificar frontend
curl -f http://localhost:3000

# Monitorar por 10 minutos
watch -n 30 'curl -s http://localhost:8000/health | jq .status'
```

### **📊 Pós-incidente**
1. Documentar causa raiz
2. Atualizar monitoramento se necessário
3. Revisar alertas
4. Comunicar resolução aos usuários

---

## 🗄️ **Banco de Dados Indisponível**

### **🎯 Objetivo**
Restaurar conectividade e funcionalidade do banco de dados PostgreSQL.

### **🚨 Sintomas**
- ❌ Erro "connection refused" nas APIs
- ❌ Timeout de conexão com banco
- ❌ Erro 500 em endpoints que acessam dados
- ❌ Health check do banco falhando

### **🔍 Diagnóstico**

#### **1. Verificação do Container**
```bash
# Status do container PostgreSQL
docker ps | grep postgres

# Logs do PostgreSQL
docker logs movaly_postgres --tail=100

# Verificar se está respondendo
docker-compose exec postgres pg_isready -U movaly_user
```

#### **2. Verificação de Conectividade**
```bash
# Testar conexão direta
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "SELECT 1;"

# Verificar conexões ativas
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "SELECT count(*) FROM pg_stat_activity;"

# Verificar locks
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "SELECT * FROM pg_locks WHERE NOT granted;"
```

#### **3. Verificação de Recursos**
```bash
# Espaço em disco
df -h

# Verificar volume do PostgreSQL
docker volume inspect movaly_postgres_data

# Verificar logs de erro
docker logs movaly_postgres 2>&1 | grep -i error
```

### **🛠️ Resolução**

#### **Cenário 1: Container Parado**
```bash
# Reiniciar PostgreSQL
docker-compose restart postgres

# Aguardar inicialização
sleep 30

# Verificar status
docker-compose exec postgres pg_isready -U movaly_user

# Reiniciar backend
docker-compose restart backend
```

#### **Cenário 2: Corrupção de Dados**
```bash
# Parar aplicação
docker-compose stop backend

# Verificar integridade
docker-compose exec postgres pg_dump -U movaly_user movaly_db > /tmp/backup_check.sql

# Se corrupção detectada, restaurar backup
make db.restore

# Reiniciar serviços
docker-compose up -d
```

#### **Cenário 3: Muitas Conexões**
```bash
# Verificar conexões
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
SELECT 
    count(*) as total_connections,
    count(*) FILTER (WHERE state = 'active') as active_connections,
    count(*) FILTER (WHERE state = 'idle') as idle_connections
FROM pg_stat_activity;"

# Matar conexões idle antigas
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
SELECT pg_terminate_backend(pid) 
FROM pg_stat_activity 
WHERE state = 'idle' 
AND query_start < now() - interval '1 hour';"

# Reiniciar backend
docker-compose restart backend
```

#### **Cenário 4: Falta de Espaço**
```bash
# Limpar logs antigos
docker-compose exec postgres find /var/lib/postgresql/data/log -name "*.log" -mtime +7 -delete

# Vacuum completo
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "VACUUM FULL;"

# Reindex se necessário
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "REINDEX DATABASE movaly_db;"
```

### **✅ Verificação**
```bash
# Testar conexão
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "SELECT current_timestamp;"

# Verificar performance
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
SELECT 
    schemaname,
    tablename,
    n_tup_ins,
    n_tup_upd,
    n_tup_del
FROM pg_stat_user_tables 
ORDER BY n_tup_ins + n_tup_upd + n_tup_del DESC 
LIMIT 5;"

# Testar API
curl -X GET http://localhost:8000/api/condominios
```

---

## ⚡ **Performance Degradada**

### **🎯 Objetivo**
Identificar e resolver problemas de performance que afetam a experiência do usuário.

### **🚨 Sintomas**
- 🐌 Tempo de resposta > 2 segundos
- 🐌 Frontend lento para carregar
- 🐌 Queries de banco demoradas
- 📊 Alertas de latência alta

### **🔍 Diagnóstico**

#### **1. Verificação de Performance**
```bash
# Verificar recursos do sistema
top
htop
iotop

# Verificar tempo de resposta da API
time curl -s http://localhost:8000/health

# Verificar métricas do banco
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
SELECT 
    query,
    calls,
    total_time,
    mean_time,
    rows
FROM pg_stat_statements 
ORDER BY total_time DESC 
LIMIT 10;"
```

#### **2. Análise de Logs**
```bash
# Logs de performance do backend
docker logs movaly_backend 2>&1 | grep -E "(slow|timeout|performance)"

# Verificar queries lentas
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
SELECT 
    pid,
    now() - pg_stat_activity.query_start AS duration,
    query 
FROM pg_stat_activity 
WHERE (now() - pg_stat_activity.query_start) > interval '5 minutes';"
```

### **🛠️ Resolução**

#### **Cenário 1: CPU Alto**
```bash
# Identificar processo consumindo CPU
top -p $(pgrep -d',' -f movaly)

# Verificar threads do backend
ps -eLf | grep movaly

# Reiniciar backend se necessário
docker-compose restart backend

# Verificar se melhorou
top
```

#### **Cenário 2: Queries Lentas**
```bash
# Identificar queries problemáticas
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
SELECT 
    query,
    calls,
    total_time,
    mean_time
FROM pg_stat_statements 
WHERE mean_time > 1000 
ORDER BY total_time DESC;"

# Analisar plano de execução
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
EXPLAIN ANALYZE SELECT * FROM usuarios WHERE email = 'test@example.com';"

# Criar índices se necessário
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
CREATE INDEX CONCURRENTLY idx_usuarios_email ON usuarios(email);"
```

#### **Cenário 3: Memória Insuficiente**
```bash
# Verificar uso de memória
free -h
ps aux --sort=-%mem | head -10

# Limpar cache se necessário
echo 3 > /proc/sys/vm/drop_caches

# Reiniciar serviços com alto uso de memória
docker-compose restart backend
```

#### **Cenário 4: I/O Alto**
```bash
# Verificar I/O por processo
iotop -o

# Verificar espaço em disco
df -h

# Otimizar banco se necessário
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "VACUUM ANALYZE;"
```

### **✅ Verificação**
```bash
# Testar tempo de resposta
for i in {1..10}; do
    time curl -s http://localhost:8000/health > /dev/null
done

# Verificar métricas melhoradas
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
SELECT 
    avg(mean_time) as avg_response_time
FROM pg_stat_statements 
WHERE calls > 10;"
```

---

## 🔐 **Erro de Autenticação**

### **🎯 Objetivo**
Resolver problemas de login e autenticação que impedem acesso ao sistema.

### **🚨 Sintomas**
- ❌ Login retorna erro 401/403
- ❌ Token JWT inválido
- ❌ Sessões expirando rapidamente
- ❌ MFA não funcionando

### **🔍 Diagnóstico**

#### **1. Verificação de Configuração**
```bash
# Verificar variáveis de autenticação
grep -E "(SECRET_KEY|JWT|AUTH)" .env

# Verificar logs de autenticação
docker logs movaly_backend 2>&1 | grep -i auth

# Testar endpoint de login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@movaly.com","password":"admin123"}' \
  -v
```

#### **2. Verificação de Banco**
```bash
# Verificar usuários no banco
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
SELECT id, email, is_active, created_at 
FROM usuarios 
WHERE email = 'admin@movaly.com';"

# Verificar hash de senha
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
SELECT email, password_hash 
FROM usuarios 
WHERE email = 'admin@movaly.com';"
```

### **🛠️ Resolução**

#### **Cenário 1: SECRET_KEY Inválida**
```bash
# Gerar nova SECRET_KEY
openssl rand -hex 32

# Atualizar .env
echo "SECRET_KEY=nova_chave_gerada_aqui" >> .env

# Reiniciar backend
docker-compose restart backend
```

#### **Cenário 2: Usuário Admin Não Existe**
```bash
# Criar usuário admin
docker-compose exec backend python -c "
from auth import create_user, hash_password
create_user(
    email='admin@movaly.com',
    password=hash_password('admin123'),
    role='admin_master'
)
"

# Ou executar seed
make db.seed
```

#### **Cenário 3: Problema com MFA**
```bash
# Desabilitar MFA temporariamente
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
UPDATE usuarios 
SET mfa_enabled = false 
WHERE email = 'admin@movaly.com';"

# Limpar tokens MFA
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
DELETE FROM mfa_tokens 
WHERE user_id = (SELECT id FROM usuarios WHERE email = 'admin@movaly.com');"
```

#### **Cenário 4: Redis Indisponível**
```bash
# Verificar Redis
docker-compose exec redis redis-cli ping

# Reiniciar Redis
docker-compose restart redis

# Limpar cache de sessões
docker-compose exec redis redis-cli FLUSHDB
```

### **✅ Verificação**
```bash
# Testar login completo
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@movaly.com","password":"admin123"}' \
  | jq -r '.access_token')

# Testar token
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/users/me

# Verificar se retorna dados do usuário
```

---

## 🚀 **Falha no Deploy**

### **🎯 Objetivo**
Resolver falhas durante o processo de deploy e restaurar versão estável.

### **🚨 Sintomas**
- ❌ Deploy pipeline falhou
- ❌ Nova versão não funciona
- ❌ Rollback necessário
- ❌ Containers não sobem

### **🔍 Diagnóstico**

#### **1. Verificação do Deploy**
```bash
# Verificar status dos containers
docker ps -a

# Verificar logs de build
docker-compose logs --tail=100

# Verificar imagens
docker images | grep movaly

# Verificar health checks
curl -f http://localhost:8000/health
```

#### **2. Verificação de Configuração**
```bash
# Verificar docker-compose
docker-compose config

# Verificar .env
cat .env | grep -v "^#" | grep -v "^$"

# Verificar migrações
docker-compose exec backend python -m alembic current
```

### **🛠️ Resolução**

#### **Cenário 1: Falha na Build**
```bash
# Limpar cache de build
docker system prune -f
docker builder prune -f

# Rebuild sem cache
docker-compose build --no-cache

# Tentar subir novamente
docker-compose up -d
```

#### **Cenário 2: Migração Falhou**
```bash
# Verificar status das migrações
docker-compose exec backend python -m alembic current

# Verificar histórico
docker-compose exec backend python -m alembic history

# Fazer rollback da migração se necessário
docker-compose exec backend python -m alembic downgrade -1

# Tentar migração novamente
docker-compose exec backend python -m alembic upgrade head
```

#### **Cenário 3: Rollback Necessário**
```bash
# Parar versão atual
docker-compose down

# Restaurar backup
make backup.restore

# Voltar para versão anterior
git checkout HEAD~1

# Rebuild e subir
docker-compose build
docker-compose up -d

# Verificar funcionamento
make check
```

#### **Cenário 4: Dependências Quebradas**
```bash
# Verificar requirements
docker-compose exec backend pip check

# Reinstalar dependências
docker-compose exec backend pip install -r requirements.txt --force-reinstall

# Ou rebuild container
docker-compose build backend --no-cache
docker-compose up -d backend
```

### **✅ Verificação**
```bash
# Verificar todos os serviços
make check

# Testar funcionalidades críticas
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@movaly.com","password":"admin123"}'

# Verificar logs por 10 minutos
docker-compose logs -f --tail=0
```

---

## 💾 **Backup e Restore**

### **🎯 Objetivo**
Executar backup de emergência ou restaurar dados em caso de perda.

### **🚨 Sintomas**
- 🗄️ Perda de dados detectada
- 🗄️ Corrupção de banco
- 🗄️ Necessidade de rollback de dados
- 🗄️ Migração de ambiente

### **🔍 Diagnóstico**

#### **1. Verificação de Integridade**
```bash
# Verificar integridade do banco
docker-compose exec postgres pg_dump -U movaly_user movaly_db > /tmp/integrity_check.sql

# Verificar tamanho dos dados
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
FROM pg_tables 
WHERE schemaname = 'public' 
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;"

# Verificar backups disponíveis
ls -la backups/
```

### **🛠️ Resolução**

#### **Cenário 1: Backup de Emergência**
```bash
# Backup completo imediato
make backup.full

# Verificar backup criado
ls -la backups/full_$(date +%Y%m%d_%H%M%S)/

# Testar integridade do backup
gunzip -t backups/full_*/database.sql.gz
```

#### **Cenário 2: Restore de Backup**
```bash
# Listar backups disponíveis
ls -la backups/

# Parar aplicação
docker-compose stop backend

# Fazer backup atual antes do restore
make db.backup

# Restaurar backup específico
make db.restore

# Reiniciar aplicação
docker-compose start backend

# Verificar dados
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "SELECT count(*) FROM usuarios;"
```

#### **Cenário 3: Restore Seletivo**
```bash
# Restaurar apenas tabela específica
docker-compose exec postgres pg_restore -U movaly_user -d movaly_db -t usuarios backup.sql

# Ou restaurar dados específicos
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
COPY usuarios FROM '/backup/usuarios.csv' WITH CSV HEADER;"
```

#### **Cenário 4: Migração de Dados**
```bash
# Exportar dados do ambiente origem
pg_dump -h origem.com -U user -d movaly_db > migration.sql

# Importar no ambiente destino
docker-compose exec -T postgres psql -U movaly_user -d movaly_db < migration.sql

# Verificar migração
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
SELECT 
    'usuarios' as tabela, count(*) as registros 
FROM usuarios
UNION ALL
SELECT 
    'condominios' as tabela, count(*) as registros 
FROM condominios;"
```

### **✅ Verificação**
```bash
# Verificar integridade dos dados
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
SELECT 
    tablename,
    n_tup_ins,
    n_tup_upd,
    n_tup_del
FROM pg_stat_user_tables;"

# Testar funcionalidades críticas
curl -X GET http://localhost:8000/api/condominios
curl -X GET http://localhost:8000/api/usuarios

# Verificar logs
docker-compose logs backend --tail=50
```

---

## 🛡️ **Incidente de Segurança**

### **🎯 Objetivo**
Responder rapidamente a incidentes de segurança e minimizar impacto.

### **🚨 Sintomas**
- 🚨 Tentativas de login suspeitas
- 🚨 Acesso não autorizado detectado
- 🚨 Anomalias de tráfego
- 🚨 Alertas de segurança

### **🔍 Diagnóstico**

#### **1. Análise Inicial**
```bash
# Verificar logs de segurança
docker logs movaly_backend 2>&1 | grep -E "(failed|unauthorized|suspicious|attack)"

# Verificar tentativas de login
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
SELECT 
    ip_address,
    user_agent,
    count(*) as attempts,
    max(created_at) as last_attempt
FROM audit_logs 
WHERE action = 'login_failed' 
AND created_at > now() - interval '1 hour'
GROUP BY ip_address, user_agent
ORDER BY attempts DESC;"

# Verificar conexões ativas
netstat -tulpn | grep :8000
```

#### **2. Análise de Auditoria**
```bash
# Verificar logs de auditoria
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
SELECT 
    user_id,
    action,
    ip_address,
    created_at,
    metadata
FROM audit_logs 
WHERE created_at > now() - interval '2 hours'
ORDER BY created_at DESC 
LIMIT 50;"
```

### **🛠️ Resolução**

#### **Cenário 1: Ataque de Força Bruta**
```bash
# Bloquear IPs suspeitos
iptables -A INPUT -s IP_SUSPEITO -j DROP

# Ou usar fail2ban
fail2ban-client set movaly banip IP_SUSPEITO

# Aumentar rate limiting temporariamente
docker-compose exec redis redis-cli SET "rate_limit:global" "10"

# Forçar logout de todos os usuários
docker-compose exec redis redis-cli FLUSHDB
```

#### **Cenário 2: Acesso Não Autorizado**
```bash
# Desabilitar usuário comprometido
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
UPDATE usuarios 
SET is_active = false 
WHERE id = 'USER_ID_COMPROMETIDO';"

# Invalidar todas as sessões
docker-compose exec redis redis-cli FLUSHALL

# Forçar mudança de senhas
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
UPDATE usuarios 
SET password_reset_required = true;"

# Habilitar MFA obrigatório
docker-compose exec postgres psql -U movaly_user -d movaly_db -c "
UPDATE usuarios 
SET mfa_required = true;"
```

#### **Cenário 3: Vazamento de Dados**
```bash
# Parar sistema imediatamente
docker-compose down

# Fazer backup forense
make backup.full

# Analisar logs detalhadamente
grep -r "SELECT.*usuarios" logs/

# Notificar autoridades se necessário
echo "Incidente reportado em $(date)" >> incident_log.txt

# Implementar correções
# ... aplicar patches de segurança ...

# Subir sistema com correções
docker-compose up -d
```

#### **Cenário 4: Malware Detectado**
```bash
# Isolar sistema
iptables -A OUTPUT -j DROP

# Escanear sistema
clamscan -r /app/

# Verificar integridade dos arquivos
find /app -type f -exec sha256sum {} \; > checksums.txt

# Comparar com checksums conhecidos
diff checksums.txt checksums_baseline.txt

# Restaurar de backup limpo se necessário
make restore.clean
```

### **✅ Verificação**
```bash
# Verificar logs de segurança
tail -f logs/security.log

# Testar controles de segurança
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test","password":"test"}' \
  -v

# Verificar rate limiting
for i in {1..10}; do
    curl -s http://localhost:8000/api/auth/login
done

# Monitorar por 24 horas
watch -n 300 'grep -c "failed" logs/security.log'
```

---

## 🔧 **Manutenção Programada**

### **🎯 Objetivo**
Executar manutenção programada com mínimo impacto aos usuários.

### **📋 Checklist Pré-Manutenção**

#### **1. Preparação (24h antes)**
```bash
# Verificar saúde do sistema
make check

# Fazer backup completo
make backup.full

# Verificar espaço em disco
df -h

# Notificar usuários
echo "Manutenção programada para $(date)" | mail -s "Manutenção Movaly" users@movaly.com
```

#### **2. Validação (2h antes)**
```bash
# Testar procedimentos em staging
make deploy.staging

# Verificar rollback
make rollback.test

# Confirmar equipe disponível
echo "Equipe confirmada para manutenção"
```

### **🛠️ Execução da Manutenção**

#### **1. Início da Manutenção**
```bash
# Ativar modo de manutenção
echo "MAINTENANCE_MODE=true" >> .env
docker-compose restart

# Aguardar drenagem de conexões
sleep 60

# Parar serviços
docker-compose stop backend frontend
```

#### **2. Executar Atualizações**
```bash
# Atualizar código
git pull origin main

# Atualizar dependências
docker-compose build --no-cache

# Executar migrações
docker-compose run --rm backend python -m alembic upgrade head

# Executar scripts de manutenção
docker-compose run --rm backend python scripts/maintenance.py
```

#### **3. Verificação e Restart**
```bash
# Subir serviços
docker-compose up -d

# Aguardar inicialização
sleep 30

# Verificar saúde
make check

# Desativar modo de manutenção
sed -i 's/MAINTENANCE_MODE=true/MAINTENANCE_MODE=false/' .env
docker-compose restart
```

### **✅ Verificação Pós-Manutenção**
```bash
# Testar funcionalidades críticas
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@movaly.com","password":"admin123"}'

# Verificar performance
time curl -s http://localhost:8000/health

# Monitorar logs
docker-compose logs -f --tail=0 &

# Notificar conclusão
echo "Manutenção concluída com sucesso em $(date)" | mail -s "Manutenção Concluída" users@movaly.com
```

---

## 📞 **Escalação de Incidentes**

### **🎯 Matriz de Escalação**

#### **1. Níveis de Escalação**
```python
ESCALATION_MATRIX = {
    "level_1": {
        "role": "On-Call Engineer",
        "response_time": "< 15 minutes",
        "contact": "+55 11 99999-9999"
    },
    "level_2": {
        "role": "Senior SRE",
        "response_time": "< 30 minutes", 
        "contact": "+55 11 88888-8888"
    },
    "level_3": {
        "role": "Engineering Manager",
        "response_time": "< 1 hour",
        "contact": "+55 11 77777-7777"
    },
    "level_4": {
        "role": "CTO",
        "response_time": "< 2 hours",
        "contact": "+55 11 66666-6666"
    }
}
```

#### **2. Critérios de Escalação**
```python
ESCALATION_CRITERIA = {
    "automatic": [
        "Sistema completamente indisponível > 15 min",
        "Perda de dados detectada",
        "Incidente de segurança crítico",
        "SLA breach > 30 min"
    ],
    "manual": [
        "Resolução não encontrada em 1 hora",
        "Impacto crescente",
        "Necessidade de expertise adicional",
        "Decisão de negócio necessária"
    ]
}
```

### **📋 Processo de Escalação**

#### **1. Escalação Automática**
```bash
# Script de escalação automática
#!/bin/bash
INCIDENT_DURATION=$(cat /tmp/incident_start)
CURRENT_TIME=$(date +%s)
DURATION=$((CURRENT_TIME - INCIDENT_DURATION))

if [ $DURATION -gt 900 ]; then  # 15 minutos
    # Escalar para nível 2
    curl -X POST https://api.pagerduty.com/incidents \
      -H "Authorization: Token token=YOUR_TOKEN" \
      -d '{"incident":{"type":"incident","title":"Auto-escalation","escalation_policy":{"id":"POLICY_ID"}}}'
fi
```

#### **2. Comunicação Durante Escalação**
```bash
# Template de comunicação
INCIDENT_ID="INC-$(date +%Y%m%d-%H%M%S)"
INCIDENT_SUMMARY="Sistema Movaly indisponível"
IMPACT="Usuários não conseguem acessar o sistema"
ACTIONS_TAKEN="Reinicialização de serviços, verificação de logs"
NEXT_STEPS="Escalação para nível 2, análise de causa raiz"

# Enviar update
curl -X POST https://api.slack.com/api/chat.postMessage \
  -H "Authorization: Bearer $SLACK_TOKEN" \
  -d "channel=#incidents" \
  -d "text=**INCIDENT UPDATE**
Incident ID: $INCIDENT_ID
Summary: $INCIDENT_SUMMARY
Impact: $IMPACT
Actions Taken: $ACTIONS_TAKEN
Next Steps: $NEXT_STEPS"
```

---

## 📚 **Recursos Adicionais**

### **🎯 Ferramentas de Diagnóstico**

```bash
# Script de diagnóstico rápido
#!/bin/bash
echo "=== DIAGNÓSTICO RÁPIDO MOVALY ==="
echo "Data: $(date)"
echo ""

echo "=== CONTAINERS ==="
docker ps

echo ""
echo "=== RECURSOS ==="
free -h
df -h

echo ""
echo "=== CONECTIVIDADE ==="
curl -s http://localhost:8000/health | jq .
curl -s http://localhost:3000 -o /dev/null && echo "Frontend OK" || echo "Frontend ERRO"

echo ""
echo "=== LOGS RECENTES ==="
docker logs movaly_backend --tail=10
```

### **🎯 Contatos de Emergência**

```
🚨 EMERGÊNCIA 24/7
📧 oncall@movaly.com
📱 +55 11 99999-9999

👨‍💼 SRE Team Lead
📧 sre-lead@movaly.com
📱 +55 11 88888-8888

🔧 DevOps Manager
📧 devops-manager@movaly.com
📱 +55 11 77777-7777

👨‍💻 CTO
📧 cto@movaly.com
📱 +55 11 66666-6666
```

---

**🚨 Estes runbooks devem ser testados mensalmente e atualizados conforme necessário.**

**📋 Última atualização: 26/12/2024**
**👨‍💻 Responsável: Equipe de SRE Movaly**

