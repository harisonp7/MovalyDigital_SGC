# ⚡ GUIA DE INSTALAÇÃO RÁPIDA - MOVALY

## 🎯 SETUP EM 10 PASSOS (MacBook)

### **⏱️ Tempo Estimado: 30 minutos**

---

## 📋 PRÉ-REQUISITOS

Certifique-se de ter instalado:
- **macOS** 12.0 ou superior
- **Terminal** (aplicativo nativo)
- **Conexão com internet** estável

---

## 🚀 INSTALAÇÃO AUTOMÁTICA

### **1️⃣ Instalar Homebrew**
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### **2️⃣ Instalar Dependências**
```bash
# Git, Node.js, Python, Docker
brew install git node python@3.11 docker docker-compose

# PostgreSQL (opcional para desenvolvimento local)
brew install postgresql@14
```

### **3️⃣ Clonar Repositório**
```bash
git clone https://github.com/seu-usuario/movaly.git
cd movaly
```

### **4️⃣ Configurar Ambiente**
```bash
# Comando único que faz tudo
make setup
```

**O que o `make setup` faz:**
- ✅ Cria ambiente virtual Python
- ✅ Instala dependências backend
- ✅ Instala dependências frontend
- ✅ Configura banco de dados
- ✅ Cria arquivo .env
- ✅ Executa migrações
- ✅ Popula dados iniciais

### **5️⃣ Iniciar Sistema**
```bash
# Comando único para subir tudo
make start
```

**O que o `make start` faz:**
- 🚀 Inicia backend FastAPI (porta 8000)
- 🎨 Inicia frontend React (porta 5173)
- 🗄️ Inicia banco PostgreSQL
- 📊 Configura monitoramento

### **6️⃣ Verificar Funcionamento**
```bash
# Testa se tudo está funcionando
make check
```

### **7️⃣ Acessar Sistema**
- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **Documentação:** http://localhost:8000/docs

### **8️⃣ Login Inicial**
- **Email:** admin@movaly.com
- **Senha:** admin123

### **9️⃣ Explorar Módulos**
- 🏢 Condomínios
- 👥 Moradores
- 🗳️ Assembleias
- 📞 Chamados
- 💰 Financeiro
- 🎁 Sorteios
- 🔒 Segurança
- 🤖 IA Advisor
- 👑 Admin Master

### **🔟 Parar Sistema**
```bash
# Para todos os serviços
make stop
```

---

## 🔧 COMANDOS ÚTEIS

### **📊 Monitoramento:**
```bash
# Dashboard em tempo real
make monitor

# Logs do sistema
make logs

# Status dos serviços
make status
```

### **🗄️ Banco de Dados:**
```bash
# Resetar banco com dados de exemplo
make db.reset

# Backup do banco
make db.backup

# Restaurar backup
make db.restore
```

### **🧪 Testes:**
```bash
# Executar todos os testes
make test

# Testes específicos
make test.unit
make test.api
make test.e2e
```

### **📦 Build e Deploy:**
```bash
# Build para produção
make build

# Deploy local com Docker
make deploy.local

# Deploy na AWS
make deploy.aws
```

---

## 🚨 TROUBLESHOOTING

### **❌ Erro: "Command not found: make"**
```bash
# Instalar make
brew install make
```

### **❌ Erro: "Port 5173 already in use"**
```bash
# Matar processo na porta
make kill.frontend
# ou
lsof -ti:5173 | xargs kill -9
```

### **❌ Erro: "Port 8000 already in use"**
```bash
# Matar processo na porta
make kill.backend
# ou
lsof -ti:8000 | xargs kill -9
```

### **❌ Erro: "Database connection failed"**
```bash
# Reiniciar PostgreSQL
brew services restart postgresql@14

# Verificar status
brew services list | grep postgresql
```

### **❌ Erro: "Permission denied"**
```bash
# Dar permissão aos scripts
chmod +x scripts/*.sh
```

### **❌ Frontend não carrega**
```bash
# Limpar cache e reinstalar
make clean
make setup
make start
```

---

## 📱 ACESSO MOBILE

### **📲 Testar no Celular:**
1. **Conecte** seu celular na mesma rede WiFi
2. **Descubra** o IP do seu Mac:
   ```bash
   ifconfig | grep "inet " | grep -v 127.0.0.1
   ```
3. **Acesse** no celular: `http://[SEU_IP]:5173`

### **🔧 Configurar para Acesso Externo:**
```bash
# Permitir acesso externo
make dev.external
```

---

## 🌐 DEPLOY EM PRODUÇÃO

### **☁️ AWS (Recomendado):**
```bash
# Configurar credenciais AWS
aws configure

# Deploy completo
make deploy.aws

# Verificar deploy
make deploy.check
```

### **🐳 Docker Local:**
```bash
# Build e run com Docker
make docker.build
make docker.run

# Acessar em: http://localhost
```

---

## 📚 PRÓXIMOS PASSOS

### **📖 Documentação Completa:**
- `docs/MANUAL_SINDICO.md` - Como usar como síndico
- `docs/MANUAL_MORADOR.md` - Como usar como morador
- `docs/MANUAL_TECNICO.md` - Como usar como técnico
- `docs/FAQ.md` - Perguntas frequentes

### **🔧 Desenvolvimento:**
- `docs/GUIA_DESENVOLVIMENTO.md` - Como contribuir
- `docs/API_DOCUMENTATION.md` - Documentação das APIs
- `docs/ARQUITETURA.md` - Arquitetura do sistema

### **🚀 Produção:**
- `docs/DEPLOY_AWS.md` - Deploy detalhado na AWS
- `docs/MONITORAMENTO.md` - Como monitorar o sistema
- `docs/BACKUP.md` - Estratégias de backup

---

## 📞 SUPORTE

### **🆘 Precisa de Ajuda?**
- **Chat:** Disponível no sistema
- **Email:** suporte@movaly.com
- **WhatsApp:** +55 11 99999-9999
- **Documentação:** Pasta `docs/`

### **🐛 Reportar Bugs:**
- **GitHub Issues:** Para bugs técnicos
- **Email:** bugs@movaly.com
- **Logs:** Use `make logs` para capturar

---

## ✅ CHECKLIST DE VERIFICAÇÃO

Após a instalação, verifique:

- [ ] **Frontend** carrega em http://localhost:5173
- [ ] **Backend** responde em http://localhost:8000
- [ ] **Login** funciona com admin@movaly.com
- [ ] **Dashboard** exibe os 9 módulos
- [ ] **Banco** tem dados de exemplo
- [ ] **APIs** respondem em /docs
- [ ] **Logs** aparecem no terminal
- [ ] **Testes** passam com `make test`

---

**🎉 Parabéns! O Sistema Movaly está funcionando!**

**📋 Versão:** 1.0  
**📅 Atualizado:** 26/12/2024  
**⚡ Tempo de Setup:** ~30 minutos

