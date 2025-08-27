# 📊 Guia de Monitoramento - Sistema Movaly

## 📋 **Índice**

1. [Visão Geral do Monitoramento](#visão-geral-do-monitoramento)
2. [Métricas de Sistema](#métricas-de-sistema)
3. [Métricas de Aplicação](#métricas-de-aplicação)
4. [Métricas de Negócio](#métricas-de-negócio)
5. [Alertas e Notificações](#alertas-e-notificações)
6. [Dashboards](#dashboards)
7. [Logs e Rastreamento](#logs-e-rastreamento)
8. [Health Checks](#health-checks)
9. [SLA e SLO](#sla-e-slo)
10. [Troubleshooting](#troubleshooting)

---

## 🎯 **Visão Geral do Monitoramento**

O Sistema Movaly implementa **observabilidade completa** com três pilares fundamentais:

### **📊 Os Três Pilares**

1. **📈 Métricas** - Dados quantitativos sobre performance
2. **📋 Logs** - Eventos e transações detalhadas
3. **🔍 Traces** - Rastreamento de requisições distribuídas

### **🏗️ Arquitetura de Monitoramento**

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Application   │    │   Prometheus    │    │    Grafana      │
│   Metrics       │───►│   Time Series   │───►│   Dashboards    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   ELK Stack     │    │   AlertManager  │    │   PagerDuty     │
│   Logs          │◄──►│   Notifications │◄──►│   Escalation    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### **🎯 Objetivos do Monitoramento**

- **🚀 Performance** - Garantir resposta rápida
- **🔍 Availability** - Detectar indisponibilidades
- **🛡️ Security** - Identificar ameaças
- **📊 Business** - Acompanhar KPIs de negócio
- **🔧 Capacity** - Planejar crescimento

---

## 🖥️ **Métricas de Sistema**

### **🎯 Infraestrutura**

#### **1. CPU e Memória**
```python
# Métricas coletadas
SYSTEM_METRICS = {
    "cpu_usage_percent": {
        "threshold_warning": 70,
        "threshold_critical": 85,
        "collection_interval": "30s"
    },
    "memory_usage_percent": {
        "threshold_warning": 75,
        "threshold_critical": 90,
        "collection_interval": "30s"
    },
    "disk_usage_percent": {
        "threshold_warning": 80,
        "threshold_critical": 95,
        "collection_interval": "60s"
    }
}
```

#### **2. Rede e I/O**
```python
NETWORK_METRICS = {
    "network_bytes_in": "Taxa de entrada de dados",
    "network_bytes_out": "Taxa de saída de dados",
    "disk_read_iops": "Operações de leitura por segundo",
    "disk_write_iops": "Operações de escrita por segundo",
    "network_connections": "Conexões ativas"
}
```

### **🎯 Banco de Dados**

#### **1. PostgreSQL Metrics**
```sql
-- Queries monitoradas
SELECT 
    datname,
    numbackends as connections,
    xact_commit as commits,
    xact_rollback as rollbacks,
    blks_read,
    blks_hit,
    tup_returned,
    tup_fetched,
    tup_inserted,
    tup_updated,
    tup_deleted
FROM pg_stat_database;
```

#### **2. Performance Queries**
```sql
-- Queries mais lentas
SELECT 
    query,
    calls,
    total_time,
    mean_time,
    rows
FROM pg_stat_statements 
ORDER BY total_time DESC 
LIMIT 10;
```

### **🎯 Redis Metrics**

#### **1. Cache Performance**
```python
REDIS_METRICS = {
    "connected_clients": "Clientes conectados",
    "used_memory": "Memória utilizada",
    "keyspace_hits": "Cache hits",
    "keyspace_misses": "Cache misses",
    "evicted_keys": "Chaves removidas",
    "expired_keys": "Chaves expiradas"
}
```

---

## 🚀 **Métricas de Aplicação**

### **🎯 HTTP Metrics**

#### **1. Request Metrics**
```python
HTTP_METRICS = {
    "http_requests_total": {
        "labels": ["method", "endpoint", "status_code"],
        "type": "counter"
    },
    "http_request_duration_seconds": {
        "labels": ["method", "endpoint"],
        "type": "histogram",
        "buckets": [0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0]
    },
    "http_request_size_bytes": {
        "labels": ["method", "endpoint"],
        "type": "histogram"
    }
}
```

#### **2. Error Tracking**
```python
ERROR_METRICS = {
    "http_errors_total": {
        "labels": ["endpoint", "error_type"],
        "type": "counter"
    },
    "application_errors_total": {
        "labels": ["module", "error_class"],
        "type": "counter"
    }
}
```

### **🎯 Business Metrics**

#### **1. Módulos de Negócio**
```python
BUSINESS_METRICS = {
    # Condomínios
    "condominios_ativos": "Número de condomínios ativos",
    "condominios_novos_mes": "Novos condomínios no mês",
    
    # Moradores
    "moradores_ativos": "Moradores ativos no sistema",
    "login_rate": "Taxa de login diário",
    
    # Assembleias
    "assembleias_mes": "Assembleias realizadas no mês",
    "participacao_media": "Participação média em assembleias",
    
    # Chamados
    "chamados_abertos": "Chamados em aberto",
    "tempo_medio_resolucao": "Tempo médio de resolução",
    "satisfacao_media": "Satisfação média dos chamados",
    
    # Financeiro
    "boletos_gerados_mes": "Boletos gerados no mês",
    "taxa_inadimplencia": "Taxa de inadimplência",
    "receita_mes": "Receita do mês",
    
    # IA Advisor
    "conversas_ia_dia": "Conversas com IA por dia",
    "satisfacao_ia": "Satisfação com IA",
    "tokens_consumidos": "Tokens de IA consumidos"
}
```

### **🎯 User Experience Metrics**

#### **1. Frontend Performance**
```javascript
// Métricas coletadas no frontend
const FRONTEND_METRICS = {
    "page_load_time": "Tempo de carregamento da página",
    "first_contentful_paint": "Primeiro conteúdo visível",
    "largest_contentful_paint": "Maior conteúdo visível",
    "cumulative_layout_shift": "Mudança cumulativa de layout",
    "first_input_delay": "Delay da primeira interação"
};
```

---

## 🚨 **Alertas e Notificações**

### **🎯 Níveis de Alerta**

#### **1. Classificação de Severidade**
```python
ALERT_LEVELS = {
    "critical": {
        "color": "red",
        "response_time": "< 5 minutes",
        "escalation": "immediate",
        "channels": ["pagerduty", "sms", "email", "slack"]
    },
    "warning": {
        "color": "yellow", 
        "response_time": "< 30 minutes",
        "escalation": "after 15 minutes",
        "channels": ["email", "slack"]
    },
    "info": {
        "color": "blue",
        "response_time": "< 2 hours",
        "escalation": "none",
        "channels": ["email"]
    }
}
```

### **🎯 Regras de Alerta**

#### **1. Sistema**
```yaml
# Prometheus Alert Rules
groups:
  - name: system
    rules:
      - alert: HighCPUUsage
        expr: cpu_usage_percent > 85
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "CPU usage is above 85%"
          
      - alert: HighMemoryUsage
        expr: memory_usage_percent > 90
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "Memory usage is above 90%"
          
      - alert: DiskSpaceLow
        expr: disk_usage_percent > 95
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Disk space is above 95%"
```

#### **2. Aplicação**
```yaml
  - name: application
    rules:
      - alert: HighErrorRate
        expr: rate(http_errors_total[5m]) > 0.1
        for: 2m
        labels:
          severity: warning
        annotations:
          summary: "Error rate is above 10%"
          
      - alert: SlowResponseTime
        expr: histogram_quantile(0.95, http_request_duration_seconds) > 2
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "95th percentile response time is above 2s"
          
      - alert: DatabaseConnectionsHigh
        expr: pg_stat_database_numbackends > 80
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Database connections are above 80"
```

#### **3. Negócio**
```yaml
  - name: business
    rules:
      - alert: LowUserActivity
        expr: daily_active_users < 100
        for: 1h
        labels:
          severity: warning
        annotations:
          summary: "Daily active users below threshold"
          
      - alert: HighChurnRate
        expr: monthly_churn_rate > 0.05
        for: 1d
        labels:
          severity: warning
        annotations:
          summary: "Monthly churn rate above 5%"
```

### **🎯 Canais de Notificação**

#### **1. Configuração de Canais**
```python
NOTIFICATION_CHANNELS = {
    "email": {
        "smtp_server": "smtp.gmail.com",
        "port": 587,
        "username": "alerts@movaly.com",
        "templates": {
            "critical": "critical_alert.html",
            "warning": "warning_alert.html"
        }
    },
    "slack": {
        "webhook_url": "https://hooks.slack.com/...",
        "channels": {
            "critical": "#alerts-critical",
            "warning": "#alerts-warning",
            "info": "#alerts-info"
        }
    },
    "sms": {
        "provider": "twilio",
        "account_sid": "...",
        "auth_token": "...",
        "from_number": "+5511999999999"
    },
    "pagerduty": {
        "integration_key": "...",
        "escalation_policy": "..."
    }
}
```

---

## 📊 **Dashboards**

### **🎯 Dashboard Executivo**

#### **1. KPIs Principais**
```python
EXECUTIVE_DASHBOARD = {
    "uptime": {
        "target": "99.9%",
        "current": "99.95%",
        "trend": "up"
    },
    "response_time": {
        "target": "< 200ms",
        "current": "150ms",
        "trend": "stable"
    },
    "error_rate": {
        "target": "< 0.1%",
        "current": "0.05%",
        "trend": "down"
    },
    "active_users": {
        "target": "1000+",
        "current": "1250",
        "trend": "up"
    }
}
```

### **🎯 Dashboard Técnico**

#### **1. Métricas de Sistema**
```python
TECHNICAL_DASHBOARD = {
    "infrastructure": [
        "CPU Usage",
        "Memory Usage", 
        "Disk Usage",
        "Network I/O"
    ],
    "application": [
        "Request Rate",
        "Response Time",
        "Error Rate",
        "Throughput"
    ],
    "database": [
        "Connections",
        "Query Performance",
        "Lock Waits",
        "Cache Hit Ratio"
    ]
}
```

### **🎯 Dashboard de Negócio**

#### **1. Métricas por Módulo**
```python
BUSINESS_DASHBOARD = {
    "condominios": {
        "total_ativos": 150,
        "novos_mes": 12,
        "churn_rate": "2.5%",
        "receita_mes": "R$ 45.750"
    },
    "moradores": {
        "total_ativos": 3500,
        "login_rate": "65%",
        "engajamento": "Alto",
        "satisfacao": "4.2/5"
    },
    "assembleias": {
        "realizadas_mes": 25,
        "participacao_media": "78%",
        "votacoes_online": "95%",
        "transparencia": "100%"
    }
}
```

---

## 📋 **Logs e Rastreamento**

### **🎯 Estrutura de Logs**

#### **1. Formato Padrão**
```json
{
    "timestamp": "2024-12-26T10:30:00Z",
    "level": "INFO",
    "service": "movaly-backend",
    "module": "auth",
    "request_id": "req_123456789",
    "user_id": "user_987654321",
    "message": "User login successful",
    "metadata": {
        "ip_address": "192.168.1.100",
        "user_agent": "Mozilla/5.0...",
        "endpoint": "/api/auth/login",
        "method": "POST",
        "status_code": 200,
        "response_time": 150
    }
}
```

#### **2. Níveis de Log**
```python
LOG_LEVELS = {
    "DEBUG": "Informações detalhadas para debugging",
    "INFO": "Informações gerais sobre operações",
    "WARNING": "Situações que podem causar problemas",
    "ERROR": "Erros que afetam funcionalidades",
    "CRITICAL": "Erros críticos que podem parar o sistema"
}
```

### **🎯 Distributed Tracing**

#### **1. Trace Context**
```python
TRACE_CONTEXT = {
    "trace_id": "trace_abc123def456",
    "span_id": "span_789xyz012",
    "parent_span_id": "span_456abc789",
    "operation_name": "create_user",
    "start_time": "2024-12-26T10:30:00Z",
    "duration": "250ms",
    "tags": {
        "service": "user-service",
        "version": "1.0.0",
        "environment": "production"
    }
}
```

### **🎯 Log Aggregation**

#### **1. ELK Stack Configuration**
```yaml
# Logstash pipeline
input {
  beats {
    port => 5044
  }
}

filter {
  if [service] == "movaly-backend" {
    json {
      source => "message"
    }
    
    date {
      match => [ "timestamp", "ISO8601" ]
    }
    
    mutate {
      add_field => { "environment" => "production" }
    }
  }
}

output {
  elasticsearch {
    hosts => ["elasticsearch:9200"]
    index => "movaly-logs-%{+YYYY.MM.dd}"
  }
}
```

---

## 🏥 **Health Checks**

### **🎯 Tipos de Health Check**

#### **1. Liveness Probe**
```python
@app.get("/health/live")
async def liveness_check():
    """Verifica se a aplicação está rodando"""
    return {
        "status": "alive",
        "timestamp": datetime.utcnow(),
        "version": app_version
    }
```

#### **2. Readiness Probe**
```python
@app.get("/health/ready")
async def readiness_check():
    """Verifica se a aplicação está pronta para receber tráfego"""
    checks = {
        "database": await check_database(),
        "redis": await check_redis(),
        "external_apis": await check_external_apis()
    }
    
    all_healthy = all(checks.values())
    status_code = 200 if all_healthy else 503
    
    return Response(
        content=json.dumps({
            "status": "ready" if all_healthy else "not_ready",
            "checks": checks,
            "timestamp": datetime.utcnow()
        }),
        status_code=status_code
    )
```

#### **3. Startup Probe**
```python
@app.get("/health/startup")
async def startup_check():
    """Verifica se a aplicação terminou de inicializar"""
    return {
        "status": "started",
        "startup_time": startup_time,
        "migrations_applied": migrations_status,
        "cache_warmed": cache_status
    }
```

### **🎯 Health Check Detalhado**

#### **1. Componentes Verificados**
```python
HEALTH_COMPONENTS = {
    "database": {
        "check": "SELECT 1",
        "timeout": "5s",
        "critical": True
    },
    "redis": {
        "check": "PING",
        "timeout": "3s", 
        "critical": True
    },
    "external_apis": {
        "check": "HTTP GET /health",
        "timeout": "10s",
        "critical": False
    },
    "disk_space": {
        "check": "df -h",
        "threshold": "90%",
        "critical": True
    }
}
```

---

## 📈 **SLA e SLO**

### **🎯 Service Level Objectives (SLO)**

#### **1. Availability SLO**
```python
AVAILABILITY_SLO = {
    "target": "99.9%",  # 8.76 hours downtime per year
    "measurement_window": "30 days",
    "error_budget": "0.1%",  # 43.2 minutes per month
    "calculation": "successful_requests / total_requests"
}
```

#### **2. Latency SLO**
```python
LATENCY_SLO = {
    "p50": "< 100ms",
    "p95": "< 200ms", 
    "p99": "< 500ms",
    "measurement_window": "7 days",
    "endpoints": ["critical", "important"]
}
```

#### **3. Error Rate SLO**
```python
ERROR_RATE_SLO = {
    "target": "< 0.1%",
    "measurement_window": "24 hours",
    "calculation": "error_requests / total_requests",
    "error_codes": [500, 502, 503, 504]
}
```

### **🎯 Service Level Agreements (SLA)**

#### **1. Customer SLA**
```python
CUSTOMER_SLA = {
    "uptime": "99.9%",
    "response_time": "< 2 seconds",
    "support_response": {
        "critical": "< 1 hour",
        "high": "< 4 hours", 
        "medium": "< 24 hours",
        "low": "< 72 hours"
    },
    "penalties": {
        "99.0-99.9%": "10% credit",
        "95.0-99.0%": "25% credit",
        "< 95.0%": "50% credit"
    }
}
```

---

## 🔧 **Troubleshooting**

### **🎯 Playbooks de Troubleshooting**

#### **1. High CPU Usage**
```bash
# Investigação
1. Verificar processos: top, htop
2. Analisar threads: ps -eLf
3. Verificar I/O: iotop
4. Analisar queries: pg_stat_activity
5. Verificar logs de aplicação

# Ações corretivas
1. Restart de serviços não críticos
2. Otimização de queries
3. Scale horizontal se necessário
4. Investigar memory leaks
```

#### **2. Database Slow Queries**
```sql
-- Identificar queries lentas
SELECT 
    query,
    calls,
    total_time,
    mean_time,
    (total_time/calls) as avg_time
FROM pg_stat_statements 
WHERE calls > 100
ORDER BY total_time DESC 
LIMIT 10;

-- Verificar locks
SELECT 
    blocked_locks.pid AS blocked_pid,
    blocked_activity.usename AS blocked_user,
    blocking_locks.pid AS blocking_pid,
    blocking_activity.usename AS blocking_user,
    blocked_activity.query AS blocked_statement,
    blocking_activity.query AS current_statement_in_blocking_process
FROM pg_catalog.pg_locks blocked_locks
JOIN pg_catalog.pg_stat_activity blocked_activity 
    ON blocked_activity.pid = blocked_locks.pid
JOIN pg_catalog.pg_locks blocking_locks 
    ON blocking_locks.locktype = blocked_locks.locktype
    AND blocking_locks.DATABASE IS NOT DISTINCT FROM blocked_locks.DATABASE
    AND blocking_locks.relation IS NOT DISTINCT FROM blocked_locks.relation
    AND blocking_locks.page IS NOT DISTINCT FROM blocked_locks.page
    AND blocking_locks.tuple IS NOT DISTINCT FROM blocked_locks.tuple
    AND blocking_locks.virtualxid IS NOT DISTINCT FROM blocked_locks.virtualxid
    AND blocking_locks.transactionid IS NOT DISTINCT FROM blocked_locks.transactionid
    AND blocking_locks.classid IS NOT DISTINCT FROM blocked_locks.classid
    AND blocking_locks.objid IS NOT DISTINCT FROM blocked_locks.objid
    AND blocking_locks.objsubid IS NOT DISTINCT FROM blocked_locks.objsubid
    AND blocking_locks.pid != blocked_locks.pid
JOIN pg_catalog.pg_stat_activity blocking_activity 
    ON blocking_activity.pid = blocking_locks.pid
WHERE NOT blocked_locks.GRANTED;
```

#### **3. Memory Issues**
```bash
# Investigação de memória
1. Verificar uso geral: free -h
2. Processos por memória: ps aux --sort=-%mem
3. Verificar swap: swapon -s
4. Analisar heap dumps (Java/Python)
5. Verificar cache do sistema

# Ações corretivas
1. Restart de aplicações com memory leak
2. Ajustar configurações de cache
3. Otimizar queries que consomem muita memória
4. Scale vertical se necessário
```

### **🎯 Comandos Úteis**

#### **1. Sistema**
```bash
# CPU e Load
top
htop
uptime
vmstat 1

# Memória
free -h
cat /proc/meminfo
ps aux --sort=-%mem | head

# Disco
df -h
du -sh /*
iotop

# Rede
netstat -tulpn
ss -tulpn
iftop
```

#### **2. Aplicação**
```bash
# Logs
tail -f /var/log/movaly/app.log
journalctl -u movaly-backend -f
docker logs -f movaly_backend

# Processos
ps aux | grep movaly
pgrep -f movaly
kill -USR1 <pid>  # Graceful restart

# Conectividade
curl -f http://localhost:8000/health
telnet localhost 8000
nc -zv localhost 8000
```

#### **3. Banco de Dados**
```sql
-- Conexões ativas
SELECT count(*) FROM pg_stat_activity;

-- Queries em execução
SELECT pid, now() - pg_stat_activity.query_start AS duration, query 
FROM pg_stat_activity 
WHERE (now() - pg_stat_activity.query_start) > interval '5 minutes';

-- Tamanho do banco
SELECT pg_size_pretty(pg_database_size('movaly_db'));

-- Índices não utilizados
SELECT schemaname, tablename, attname, n_distinct, correlation 
FROM pg_stats 
WHERE schemaname = 'public';
```

---

## 📞 **Contatos de Monitoramento**

### **🎯 Equipe de Operações**

```
📊 NOC (Network Operations Center)
📧 noc@movaly.com
📱 +55 11 99999-9999

🔧 DevOps Team
📧 devops@movaly.com
📱 +55 11 88888-8888

📈 SRE (Site Reliability Engineering)
📧 sre@movaly.com
📱 +55 11 77777-7777

🚨 On-Call Engineer
📧 oncall@movaly.com
📱 +55 11 66666-6666
```

---

## 📚 **Ferramentas de Monitoramento**

### **🎯 Stack Completo**

```python
MONITORING_STACK = {
    "metrics": {
        "collection": "Prometheus",
        "visualization": "Grafana", 
        "alerting": "AlertManager"
    },
    "logs": {
        "collection": "Filebeat",
        "processing": "Logstash",
        "storage": "Elasticsearch",
        "visualization": "Kibana"
    },
    "tracing": {
        "collection": "Jaeger",
        "instrumentation": "OpenTelemetry"
    },
    "uptime": {
        "external": "Pingdom",
        "internal": "Blackbox Exporter"
    },
    "apm": {
        "application": "New Relic",
        "errors": "Sentry"
    }
}
```

---

**📊 Este guia deve ser revisado mensalmente e atualizado conforme necessário.**

**📋 Última atualização: 26/12/2024**
**👨‍💻 Responsável: Equipe de SRE Movaly**

