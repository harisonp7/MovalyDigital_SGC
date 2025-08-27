#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===============================
SCRIPT DE CARGA INICIAL - SISTEMA MOVALY
===============================

Este script popula o banco de dados com dados iniciais realistas
para demonstração e desenvolvimento do Sistema Movaly.

Dados inseridos:
- Admin Master e usuários de diferentes perfis
- Condomínios de diferentes portes e planos
- Moradores, unidades e relacionamentos
- Assembleias, votações e transparência
- Chamados, técnicos e SLA
- Boletos, pagamentos e inadimplência
- Sorteios e participantes
- Funcionários de segurança
- Conversas com IA Advisor
- Métricas e analytics

Uso:
    python scripts/seed_data.py
    python scripts/seed_data.py --reset  # Limpa dados antes
    python scripts/seed_data.py --env production  # Para produção

Autor: Manus AI
Data: 2024-12-26
===============================
"""

import os
import sys
import argparse
import random
import uuid
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Dict, Any

# Adicionar path do projeto
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Imports do projeto
from database import get_db, engine
from sqlalchemy.orm import Session
from sqlalchemy import text
import bcrypt
from faker import Faker

# Configurar Faker para português brasileiro
fake = Faker('pt_BR')
Faker.seed(42)  # Seed fixo para dados consistentes
random.seed(42)

# ===============================
# CONFIGURAÇÕES
# ===============================

# Configurações de dados
CONFIG = {
    "condominios": 10,
    "usuarios_por_condominio": 50,
    "unidades_por_condominio": 100,
    "assembleias_por_condominio": 6,
    "chamados_por_condominio": 25,
    "boletos_por_unidade": 12,
    "sorteios_por_condominio": 4,
    "funcionarios_por_condominio": 8,
    "conversas_ia_por_usuario": 3,
    "meses_historico": 12
}

# Tipos de dados
TIPOS_CONDOMINIO = [
    "Residencial", "Comercial", "Misto", "Condomínio Clube", "Loteamento"
]

PLANOS = [
    {"nome": "Starter", "preco": 299.90, "limite_whatsapp": 1000, "limite_ia": 500},
    {"nome": "Pro", "preco": 599.90, "limite_whatsapp": 5000, "limite_ia": 2000},
    {"nome": "Enterprise", "preco": 1299.90, "limite_whatsapp": 20000, "limite_ia": 10000}
]

ROLES = ["admin_master", "sindico", "subsindico", "morador", "tecnico"]

TIPOS_UNIDADE = ["Apartamento", "Casa", "Sala Comercial", "Loja", "Escritório"]

TIPOS_CHAMADO = [
    "Manutenção Elétrica", "Manutenção Hidráulica", "Limpeza", 
    "Segurança", "Jardinagem", "Pintura", "Portaria", "Elevador"
]

STATUS_CHAMADO = ["aberto", "em_andamento", "resolvido", "fechado"]

TIPOS_ASSEMBLEIA = ["Ordinária", "Extraordinária", "Prestação de Contas"]

TIPOS_SORTEIO = ["Vaga de Garagem", "Área de Lazer", "Desconto Condomínio", "Brinde"]

CARGOS_FUNCIONARIO = ["Porteiro", "Segurança", "Zelador", "Jardineiro", "Faxineiro"]

TURNOS = ["manha", "tarde", "noite", "madrugada"]

# ===============================
# CLASSES DE DADOS
# ===============================

class DataSeeder:
    """Classe principal para inserção de dados"""
    
    def __init__(self, db: Session, reset: bool = False, env: str = "development"):
        self.db = db
        self.reset = reset
        self.env = env
        self.created_data = {
            "condominios": [],
            "usuarios": [],
            "unidades": [],
            "assembleias": [],
            "chamados": [],
            "boletos": [],
            "sorteios": [],
            "funcionarios": [],
            "conversas": []
        }
        
    def seed_all(self):
        """Executa toda a carga de dados"""
        print("🌱 Iniciando carga inicial de dados...")
        print(f"📊 Ambiente: {self.env}")
        print(f"🔄 Reset: {self.reset}")
        
        if self.reset:
            self.reset_database()
            
        # Ordem de inserção (respeitando dependências)
        self.create_admin_master()
        self.create_planos()
        self.create_condominios()
        self.create_usuarios()
        self.create_unidades()
        self.create_assembleias()
        self.create_chamados()
        self.create_boletos()
        self.create_sorteios()
        self.create_funcionarios()
        self.create_conversas_ia()
        self.create_metricas()
        
        print("✅ Carga inicial concluída com sucesso!")
        self.print_summary()
        
    def reset_database(self):
        """Limpa todas as tabelas"""
        print("🗑️ Limpando banco de dados...")
        
        # Lista de tabelas em ordem de dependência (reversa)
        tables = [
            "audit_logs", "conversas_ia", "funcionarios", "sorteios", 
            "boletos", "chamados", "assembleias", "unidades", 
            "usuarios", "condominios", "planos"
        ]
        
        for table in tables:
            try:
                self.db.execute(text(f"TRUNCATE TABLE {table} RESTART IDENTITY CASCADE"))
                print(f"  ✅ Tabela {table} limpa")
            except Exception as e:
                print(f"  ⚠️ Erro ao limpar {table}: {e}")
                
        self.db.commit()
        print("✅ Banco de dados limpo")
        
    def create_admin_master(self):
        """Cria usuário Admin Master"""
        print("👑 Criando Admin Master...")
        
        password_hash = bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        admin_data = {
            "id": str(uuid.uuid4()),
            "email": "admin@movaly.com",
            "password_hash": password_hash,
            "nome": "Admin Master",
            "role": "admin_master",
            "is_active": True,
            "is_verified": True,
            "mfa_enabled": False,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        self.db.execute(text("""
            INSERT INTO usuarios (id, email, password_hash, nome, role, is_active, is_verified, mfa_enabled, created_at, updated_at)
            VALUES (:id, :email, :password_hash, :nome, :role, :is_active, :is_verified, :mfa_enabled, :created_at, :updated_at)
        """), admin_data)
        
        self.created_data["usuarios"].append(admin_data)
        print("  ✅ Admin Master criado: admin@movaly.com / admin123")
        
    def create_planos(self):
        """Cria planos de assinatura"""
        print("💰 Criando planos de assinatura...")
        
        for plano in PLANOS:
            plano_data = {
                "id": str(uuid.uuid4()),
                "nome": plano["nome"],
                "preco": plano["preco"],
                "limite_whatsapp": plano["limite_whatsapp"],
                "limite_ia": plano["limite_ia"],
                "limite_usuarios": 1000 if plano["nome"] == "Enterprise" else 500 if plano["nome"] == "Pro" else 100,
                "limite_storage_gb": 100 if plano["nome"] == "Enterprise" else 50 if plano["nome"] == "Pro" else 10,
                "suporte_prioritario": plano["nome"] in ["Pro", "Enterprise"],
                "chat_ia": plano["nome"] in ["Pro", "Enterprise"],
                "analise_contratos": plano["nome"] == "Enterprise",
                "is_active": True,
                "created_at": datetime.utcnow()
            }
            
            self.db.execute(text("""
                INSERT INTO planos (id, nome, preco, limite_whatsapp, limite_ia, limite_usuarios, 
                                  limite_storage_gb, suporte_prioritario, chat_ia, analise_contratos, 
                                  is_active, created_at)
                VALUES (:id, :nome, :preco, :limite_whatsapp, :limite_ia, :limite_usuarios,
                        :limite_storage_gb, :suporte_prioritario, :chat_ia, :analise_contratos,
                        :is_active, :created_at)
            """), plano_data)
            
            print(f"  ✅ Plano {plano['nome']} criado - R$ {plano['preco']}")
            
    def create_condominios(self):
        """Cria condomínios"""
        print("🏢 Criando condomínios...")
        
        # Buscar IDs dos planos
        planos_result = self.db.execute(text("SELECT id, nome FROM planos")).fetchall()
        planos = {row[1]: row[0] for row in planos_result}
        
        for i in range(CONFIG["condominios"]):
            # Distribuir planos
            if i < 3:
                plano_nome = "Starter"
            elif i < 7:
                plano_nome = "Pro"
            else:
                plano_nome = "Enterprise"
                
            condominio_data = {
                "id": str(uuid.uuid4()),
                "nome": f"Condomínio {fake.street_name()}",
                "cnpj": fake.cnpj(),
                "endereco": fake.street_address(),
                "cidade": fake.city(),
                "estado": fake.state_abbr(),
                "cep": fake.postcode(),
                "telefone": fake.phone_number(),
                "email": fake.email(),
                "tipo": random.choice(TIPOS_CONDOMINIO),
                "total_unidades": random.randint(50, 200),
                "area_total": random.randint(5000, 50000),
                "plano_id": planos[plano_nome],
                "status": "ativo",
                "data_fundacao": fake.date_between(start_date='-20y', end_date='-1y'),
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
            self.db.execute(text("""
                INSERT INTO condominios (id, nome, cnpj, endereco, cidade, estado, cep, telefone, 
                                       email, tipo, total_unidades, area_total, plano_id, status, 
                                       data_fundacao, created_at, updated_at)
                VALUES (:id, :nome, :cnpj, :endereco, :cidade, :estado, :cep, :telefone,
                        :email, :tipo, :total_unidades, :area_total, :plano_id, :status,
                        :data_fundacao, :created_at, :updated_at)
            """), condominio_data)
            
            self.created_data["condominios"].append(condominio_data)
            print(f"  ✅ {condominio_data['nome']} - Plano {plano_nome}")
            
    def create_usuarios(self):
        """Cria usuários para cada condomínio"""
        print("👥 Criando usuários...")
        
        for condominio in self.created_data["condominios"]:
            condominio_id = condominio["id"]
            
            # Criar síndico
            sindico = self.create_user(
                condominio_id=condominio_id,
                role="sindico",
                nome=fake.name(),
                email=f"sindico.{condominio['nome'].lower().replace(' ', '.')}@movaly.com"
            )
            
            # Criar subsíndico
            subsindico = self.create_user(
                condominio_id=condominio_id,
                role="subsindico",
                nome=fake.name(),
                email=f"subsindico.{condominio['nome'].lower().replace(' ', '.')}@movaly.com"
            )
            
            # Criar moradores
            for i in range(CONFIG["usuarios_por_condominio"] - 2):
                role = "morador" if i < CONFIG["usuarios_por_condominio"] - 5 else "tecnico"
                user = self.create_user(
                    condominio_id=condominio_id,
                    role=role,
                    nome=fake.name(),
                    email=fake.email()
                )
                
        print(f"  ✅ {len(self.created_data['usuarios'])} usuários criados")
        
    def create_user(self, condominio_id: str, role: str, nome: str, email: str):
        """Cria um usuário individual"""
        password_hash = bcrypt.hashpw("123456".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        user_data = {
            "id": str(uuid.uuid4()),
            "condominio_id": condominio_id,
            "email": email,
            "password_hash": password_hash,
            "nome": nome,
            "cpf": fake.cpf(),
            "telefone": fake.phone_number(),
            "role": role,
            "is_active": True,
            "is_verified": random.choice([True, True, True, False]),  # 75% verificados
            "mfa_enabled": random.choice([True, False]),
            "created_at": fake.date_time_between(start_date='-2y', end_date='now'),
            "updated_at": datetime.utcnow()
        }
        
        self.db.execute(text("""
            INSERT INTO usuarios (id, condominio_id, email, password_hash, nome, cpf, telefone, 
                                role, is_active, is_verified, mfa_enabled, created_at, updated_at)
            VALUES (:id, :condominio_id, :email, :password_hash, :nome, :cpf, :telefone,
                    :role, :is_active, :is_verified, :mfa_enabled, :created_at, :updated_at)
        """), user_data)
        
        self.created_data["usuarios"].append(user_data)
        return user_data
        
    def create_unidades(self):
        """Cria unidades para cada condomínio"""
        print("🏠 Criando unidades...")
        
        for condominio in self.created_data["condominios"]:
            condominio_id = condominio["id"]
            total_unidades = min(condominio["total_unidades"], CONFIG["unidades_por_condominio"])
            
            # Buscar moradores deste condomínio
            moradores = [u for u in self.created_data["usuarios"] 
                        if u["condominio_id"] == condominio_id and u["role"] == "morador"]
            
            for i in range(total_unidades):
                # Atribuir proprietário (80% das unidades têm proprietário)
                proprietario_id = None
                if i < len(moradores) and random.random() < 0.8:
                    proprietario_id = moradores[i % len(moradores)]["id"]
                
                unidade_data = {
                    "id": str(uuid.uuid4()),
                    "condominio_id": condominio_id,
                    "numero": f"{random.randint(1, 20)}{random.randint(1, 20):02d}",
                    "bloco": random.choice(["A", "B", "C", "D", ""]) if random.random() < 0.6 else "",
                    "tipo": random.choice(TIPOS_UNIDADE),
                    "area_m2": random.randint(45, 200),
                    "quartos": random.randint(1, 4),
                    "banheiros": random.randint(1, 3),
                    "vagas_garagem": random.randint(0, 3),
                    "proprietario_id": proprietario_id,
                    "valor_iptu": random.uniform(500, 3000),
                    "fracao_ideal": random.uniform(0.001, 0.01),
                    "status": random.choice(["ocupada", "ocupada", "ocupada", "vazia"]),  # 75% ocupadas
                    "created_at": datetime.utcnow()
                }
                
                self.db.execute(text("""
                    INSERT INTO unidades (id, condominio_id, numero, bloco, tipo, area_m2, quartos, 
                                        banheiros, vagas_garagem, proprietario_id, valor_iptu, 
                                        fracao_ideal, status, created_at)
                    VALUES (:id, :condominio_id, :numero, :bloco, :tipo, :area_m2, :quartos,
                            :banheiros, :vagas_garagem, :proprietario_id, :valor_iptu,
                            :fracao_ideal, :status, :created_at)
                """), unidade_data)
                
                self.created_data["unidades"].append(unidade_data)
                
        print(f"  ✅ {len(self.created_data['unidades'])} unidades criadas")
        
    def create_assembleias(self):
        """Cria assembleias para cada condomínio"""
        print("🗳️ Criando assembleias...")
        
        for condominio in self.created_data["condominios"]:
            condominio_id = condominio["id"]
            
            # Buscar síndico
            sindico = next((u for u in self.created_data["usuarios"] 
                          if u["condominio_id"] == condominio_id and u["role"] == "sindico"), None)
            
            if not sindico:
                continue
                
            for i in range(CONFIG["assembleias_por_condominio"]):
                # Assembleias passadas e futuras
                if i < 4:
                    data_assembleia = fake.date_time_between(start_date='-1y', end_date='-1m')
                    status = "realizada"
                else:
                    data_assembleia = fake.date_time_between(start_date='+1w', end_date='+6m')
                    status = "agendada"
                
                assembleia_data = {
                    "id": str(uuid.uuid4()),
                    "condominio_id": condominio_id,
                    "titulo": f"Assembleia {random.choice(TIPOS_ASSEMBLEIA)} {i+1}",
                    "descricao": fake.text(max_nb_chars=500),
                    "data_assembleia": data_assembleia,
                    "local": "Salão de Festas do Condomínio",
                    "tipo": random.choice(TIPOS_ASSEMBLEIA),
                    "status": status,
                    "quorum_minimo": random.randint(30, 60),
                    "total_participantes": random.randint(40, 80) if status == "realizada" else 0,
                    "link_publico": f"https://movaly.com/assembleia/{str(uuid.uuid4())[:8]}",
                    "criado_por": sindico["id"],
                    "created_at": data_assembleia - timedelta(days=random.randint(7, 30)),
                    "updated_at": datetime.utcnow()
                }
                
                self.db.execute(text("""
                    INSERT INTO assembleias (id, condominio_id, titulo, descricao, data_assembleia, 
                                           local, tipo, status, quorum_minimo, total_participantes, 
                                           link_publico, criado_por, created_at, updated_at)
                    VALUES (:id, :condominio_id, :titulo, :descricao, :data_assembleia,
                            :local, :tipo, :status, :quorum_minimo, :total_participantes,
                            :link_publico, :criado_por, :created_at, :updated_at)
                """), assembleia_data)
                
                self.created_data["assembleias"].append(assembleia_data)
                
        print(f"  ✅ {len(self.created_data['assembleias'])} assembleias criadas")
        
    def create_chamados(self):
        """Cria chamados para cada condomínio"""
        print("📞 Criando chamados...")
        
        for condominio in self.created_data["condominios"]:
            condominio_id = condominio["id"]
            
            # Buscar moradores e técnicos
            moradores = [u for u in self.created_data["usuarios"] 
                        if u["condominio_id"] == condominio_id and u["role"] == "morador"]
            tecnicos = [u for u in self.created_data["usuarios"] 
                       if u["role"] == "tecnico"]
            
            for i in range(CONFIG["chamados_por_condominio"]):
                morador = random.choice(moradores) if moradores else None
                tecnico = random.choice(tecnicos) if tecnicos and random.random() < 0.7 else None
                
                # Status baseado na data
                created_date = fake.date_time_between(start_date='-6m', end_date='now')
                days_old = (datetime.utcnow() - created_date).days
                
                if days_old > 30:
                    status = "fechado"
                elif days_old > 7:
                    status = random.choice(["resolvido", "fechado"])
                elif days_old > 2:
                    status = random.choice(["em_andamento", "resolvido"])
                else:
                    status = random.choice(["aberto", "em_andamento"])
                
                chamado_data = {
                    "id": str(uuid.uuid4()),
                    "condominio_id": condominio_id,
                    "numero_protocolo": f"CH{datetime.now().year}{i+1:04d}",
                    "titulo": f"{random.choice(TIPOS_CHAMADO)} - {fake.sentence(nb_words=4)}",
                    "descricao": fake.text(max_nb_chars=300),
                    "tipo": random.choice(TIPOS_CHAMADO),
                    "prioridade": random.choice(["baixa", "media", "alta", "critica"]),
                    "status": status,
                    "solicitante_id": morador["id"] if morador else None,
                    "tecnico_id": tecnico["id"] if tecnico else None,
                    "local": fake.sentence(nb_words=3),
                    "qr_code": f"https://movaly.com/chamado/{str(uuid.uuid4())[:8]}",
                    "tempo_sla": random.randint(2, 48),  # horas
                    "avaliacao": random.randint(1, 5) if status in ["resolvido", "fechado"] else None,
                    "created_at": created_date,
                    "updated_at": datetime.utcnow()
                }
                
                self.db.execute(text("""
                    INSERT INTO chamados (id, condominio_id, numero_protocolo, titulo, descricao, 
                                        tipo, prioridade, status, solicitante_id, tecnico_id, 
                                        local, qr_code, tempo_sla, avaliacao, created_at, updated_at)
                    VALUES (:id, :condominio_id, :numero_protocolo, :titulo, :descricao,
                            :tipo, :prioridade, :status, :solicitante_id, :tecnico_id,
                            :local, :qr_code, :tempo_sla, :avaliacao, :created_at, :updated_at)
                """), chamado_data)
                
                self.created_data["chamados"].append(chamado_data)
                
        print(f"  ✅ {len(self.created_data['chamados'])} chamados criados")
        
    def create_boletos(self):
        """Cria boletos para as unidades"""
        print("💳 Criando boletos...")
        
        for unidade in self.created_data["unidades"]:
            if not unidade["proprietario_id"]:
                continue
                
            # Criar boletos dos últimos 12 meses
            for mes in range(CONFIG["boletos_por_unidade"]):
                vencimento = datetime.now().replace(day=10) - timedelta(days=30 * mes)
                
                # Status baseado na data de vencimento
                days_overdue = (datetime.now() - vencimento).days
                if days_overdue < 0:
                    status = "pendente"
                elif days_overdue < 5:
                    status = random.choice(["pago", "pendente"])
                elif days_overdue < 30:
                    status = random.choice(["pago", "vencido"])
                else:
                    status = random.choice(["pago", "vencido", "cancelado"])
                
                valor_base = random.uniform(300, 1500)
                multa = valor_base * 0.02 if status == "vencido" else 0
                juros = valor_base * 0.01 * max(0, days_overdue) if status == "vencido" else 0
                
                boleto_data = {
                    "id": str(uuid.uuid4()),
                    "unidade_id": unidade["id"],
                    "numero_boleto": f"BOL{vencimento.year}{vencimento.month:02d}{random.randint(1000, 9999)}",
                    "valor_principal": valor_base,
                    "valor_multa": multa,
                    "valor_juros": juros,
                    "valor_total": valor_base + multa + juros,
                    "data_vencimento": vencimento,
                    "data_pagamento": vencimento + timedelta(days=random.randint(1, 10)) if status == "pago" else None,
                    "status": status,
                    "linha_digitavel": fake.random_number(digits=47),
                    "codigo_barras": fake.random_number(digits=44),
                    "descricao": f"Condomínio {vencimento.strftime('%m/%Y')}",
                    "created_at": vencimento - timedelta(days=15),
                    "updated_at": datetime.utcnow()
                }
                
                self.db.execute(text("""
                    INSERT INTO boletos (id, unidade_id, numero_boleto, valor_principal, valor_multa, 
                                       valor_juros, valor_total, data_vencimento, data_pagamento, 
                                       status, linha_digitavel, codigo_barras, descricao, 
                                       created_at, updated_at)
                    VALUES (:id, :unidade_id, :numero_boleto, :valor_principal, :valor_multa,
                            :valor_juros, :valor_total, :data_vencimento, :data_pagamento,
                            :status, :linha_digitavel, :codigo_barras, :descricao,
                            :created_at, :updated_at)
                """), boleto_data)
                
                self.created_data["boletos"].append(boleto_data)
                
        print(f"  ✅ {len(self.created_data['boletos'])} boletos criados")
        
    def create_sorteios(self):
        """Cria sorteios para cada condomínio"""
        print("🎁 Criando sorteios...")
        
        for condominio in self.created_data["condominios"]:
            condominio_id = condominio["id"]
            
            # Buscar síndico
            sindico = next((u for u in self.created_data["usuarios"] 
                          if u["condominio_id"] == condominio_id and u["role"] == "sindico"), None)
            
            if not sindico:
                continue
                
            for i in range(CONFIG["sorteios_por_condominio"]):
                # Sorteios passados e futuros
                if i < 2:
                    data_sorteio = fake.date_time_between(start_date='-6m', end_date='-1m')
                    status = "realizado"
                else:
                    data_sorteio = fake.date_time_between(start_date='+1w', end_date='+3m')
                    status = "agendado"
                
                sorteio_data = {
                    "id": str(uuid.uuid4()),
                    "condominio_id": condominio_id,
                    "titulo": f"Sorteio {random.choice(TIPOS_SORTEIO)}",
                    "descricao": fake.text(max_nb_chars=200),
                    "tipo": random.choice(TIPOS_SORTEIO),
                    "data_sorteio": data_sorteio,
                    "total_participantes": random.randint(20, 80) if status == "realizado" else 0,
                    "algoritmo": "random_org",
                    "seed_aleatorio": str(random.randint(100000, 999999)) if status == "realizado" else None,
                    "resultado_hash": fake.sha256() if status == "realizado" else None,
                    "link_publico": f"https://movaly.com/sorteio/{str(uuid.uuid4())[:8]}",
                    "status": status,
                    "criado_por": sindico["id"],
                    "created_at": data_sorteio - timedelta(days=random.randint(7, 30)),
                    "updated_at": datetime.utcnow()
                }
                
                self.db.execute(text("""
                    INSERT INTO sorteios (id, condominio_id, titulo, descricao, tipo, data_sorteio, 
                                        total_participantes, algoritmo, seed_aleatorio, resultado_hash, 
                                        link_publico, status, criado_por, created_at, updated_at)
                    VALUES (:id, :condominio_id, :titulo, :descricao, :tipo, :data_sorteio,
                            :total_participantes, :algoritmo, :seed_aleatorio, :resultado_hash,
                            :link_publico, :status, :criado_por, :created_at, :updated_at)
                """), sorteio_data)
                
                self.created_data["sorteios"].append(sorteio_data)
                
        print(f"  ✅ {len(self.created_data['sorteios'])} sorteios criados")
        
    def create_funcionarios(self):
        """Cria funcionários de segurança"""
        print("🔒 Criando funcionários...")
        
        for condominio in self.created_data["condominios"]:
            condominio_id = condominio["id"]
            
            for i in range(CONFIG["funcionarios_por_condominio"]):
                funcionario_data = {
                    "id": str(uuid.uuid4()),
                    "condominio_id": condominio_id,
                    "nome": fake.name(),
                    "cpf": fake.cpf(),
                    "rg": fake.rg(),
                    "telefone": fake.phone_number(),
                    "email": fake.email(),
                    "cargo": random.choice(CARGOS_FUNCIONARIO),
                    "turno": random.choice(TURNOS),
                    "salario": random.uniform(1500, 4000),
                    "data_admissao": fake.date_between(start_date='-3y', end_date='-1m'),
                    "status": random.choice(["ativo", "ativo", "ativo", "inativo"]),  # 75% ativos
                    "observacoes": fake.text(max_nb_chars=200) if random.random() < 0.3 else None,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
                
                self.db.execute(text("""
                    INSERT INTO funcionarios (id, condominio_id, nome, cpf, rg, telefone, email, 
                                            cargo, turno, salario, data_admissao, status, 
                                            observacoes, created_at, updated_at)
                    VALUES (:id, :condominio_id, :nome, :cpf, :rg, :telefone, :email,
                            :cargo, :turno, :salario, :data_admissao, :status,
                            :observacoes, :created_at, :updated_at)
                """), funcionario_data)
                
                self.created_data["funcionarios"].append(funcionario_data)
                
        print(f"  ✅ {len(self.created_data['funcionarios'])} funcionários criados")
        
    def create_conversas_ia(self):
        """Cria conversas com IA Advisor"""
        print("🤖 Criando conversas com IA...")
        
        perguntas_exemplo = [
            "Como funciona a assembleia online?",
            "Qual o prazo para pagamento do condomínio?",
            "Como abrir um chamado de manutenção?",
            "Quais são as regras para uso da piscina?",
            "Como participar do sorteio de vagas?",
            "Qual o horário de funcionamento da portaria?",
            "Como alterar meus dados no sistema?",
            "Onde encontro o regulamento interno?",
            "Como funciona o sistema de multas?",
            "Posso alugar o salão de festas?"
        ]
        
        respostas_exemplo = [
            "As assembleias online são realizadas através da plataforma Movaly...",
            "O prazo para pagamento é até o dia 10 de cada mês...",
            "Para abrir um chamado, acesse o módulo de Chamados...",
            "A piscina funciona das 6h às 22h, conforme regulamento...",
            "Os sorteios são realizados mensalmente, você pode participar...",
            "A portaria funciona 24 horas com revezamento...",
            "Você pode alterar seus dados no menu Perfil...",
            "O regulamento está disponível na seção Documentos...",
            "As multas são aplicadas conforme o regulamento interno...",
            "O salão pode ser reservado com 15 dias de antecedência..."
        ]
        
        for usuario in self.created_data["usuarios"]:
            if usuario["role"] in ["morador", "sindico", "subsindico"]:
                for i in range(CONFIG["conversas_ia_por_usuario"]):
                    pergunta = random.choice(perguntas_exemplo)
                    resposta = random.choice(respostas_exemplo)
                    
                    conversa_data = {
                        "id": str(uuid.uuid4()),
                        "usuario_id": usuario["id"],
                        "pergunta": pergunta,
                        "resposta": resposta,
                        "contexto": "chat_geral",
                        "satisfacao": random.randint(3, 5),
                        "tokens_utilizados": random.randint(50, 200),
                        "tempo_resposta": random.uniform(0.5, 3.0),
                        "created_at": fake.date_time_between(start_date='-3m', end_date='now'),
                        "updated_at": datetime.utcnow()
                    }
                    
                    self.db.execute(text("""
                        INSERT INTO conversas_ia (id, usuario_id, pergunta, resposta, contexto, 
                                                satisfacao, tokens_utilizados, tempo_resposta, 
                                                created_at, updated_at)
                        VALUES (:id, :usuario_id, :pergunta, :resposta, :contexto,
                                :satisfacao, :tokens_utilizados, :tempo_resposta,
                                :created_at, :updated_at)
                    """), conversa_data)
                    
                    self.created_data["conversas"].append(conversa_data)
                    
        print(f"  ✅ {len(self.created_data['conversas'])} conversas criadas")
        
    def create_metricas(self):
        """Cria métricas e logs de auditoria"""
        print("📊 Criando métricas e logs...")
        
        # Criar logs de auditoria para ações importantes
        actions = [
            "user.login", "user.logout", "assembleia.created", "chamado.created",
            "boleto.generated", "sorteio.created", "user.created", "data.updated"
        ]
        
        for i in range(1000):  # 1000 logs de auditoria
            usuario = random.choice(self.created_data["usuarios"])
            action = random.choice(actions)
            
            audit_data = {
                "id": str(uuid.uuid4()),
                "user_id": usuario["id"],
                "action": action,
                "resource_type": action.split(".")[0],
                "resource_id": str(uuid.uuid4()),
                "ip_address": fake.ipv4(),
                "user_agent": fake.user_agent(),
                "metadata": f'{{"action": "{action}", "success": true}}',
                "created_at": fake.date_time_between(start_date='-6m', end_date='now')
            }
            
            self.db.execute(text("""
                INSERT INTO audit_logs (id, user_id, action, resource_type, resource_id, 
                                      ip_address, user_agent, metadata, created_at)
                VALUES (:id, :user_id, :action, :resource_type, :resource_id,
                        :ip_address, :user_agent, :metadata, :created_at)
            """), audit_data)
            
        print("  ✅ 1000 logs de auditoria criados")
        
    def print_summary(self):
        """Imprime resumo dos dados criados"""
        print("\n📊 RESUMO DA CARGA INICIAL:")
        print("=" * 50)
        print(f"👑 Admin Master: 1")
        print(f"💰 Planos: {len(PLANOS)}")
        print(f"🏢 Condomínios: {len(self.created_data['condominios'])}")
        print(f"👥 Usuários: {len(self.created_data['usuarios'])}")
        print(f"🏠 Unidades: {len(self.created_data['unidades'])}")
        print(f"🗳️ Assembleias: {len(self.created_data['assembleias'])}")
        print(f"📞 Chamados: {len(self.created_data['chamados'])}")
        print(f"💳 Boletos: {len(self.created_data['boletos'])}")
        print(f"🎁 Sorteios: {len(self.created_data['sorteios'])}")
        print(f"🔒 Funcionários: {len(self.created_data['funcionarios'])}")
        print(f"🤖 Conversas IA: {len(self.created_data['conversas'])}")
        print(f"📋 Logs Auditoria: 1000")
        print("=" * 50)
        
        print("\n🔑 CREDENCIAIS DE ACESSO:")
        print("=" * 50)
        print("👑 Admin Master:")
        print("   Email: admin@movaly.com")
        print("   Senha: admin123")
        print("")
        
        # Mostrar alguns síndicos
        sindicos = [u for u in self.created_data["usuarios"] if u["role"] == "sindico"][:3]
        for sindico in sindicos:
            condominio = next((c for c in self.created_data["condominios"] 
                             if c["id"] == sindico["condominio_id"]), None)
            print(f"🏢 Síndico - {condominio['nome'] if condominio else 'N/A'}:")
            print(f"   Email: {sindico['email']}")
            print(f"   Senha: 123456")
            print("")
            
        print("💡 Todos os usuários têm senha padrão: 123456")
        print("=" * 50)

# ===============================
# FUNÇÃO PRINCIPAL
# ===============================

def main():
    """Função principal"""
    parser = argparse.ArgumentParser(description="Script de carga inicial do Sistema Movaly")
    parser.add_argument("--reset", action="store_true", help="Limpar dados antes da carga")
    parser.add_argument("--env", default="development", choices=["development", "staging", "production"],
                       help="Ambiente de execução")
    
    args = parser.parse_args()
    
    print("🌱 SISTEMA MOVALY - CARGA INICIAL DE DADOS")
    print("=" * 60)
    
    try:
        # Conectar ao banco
        db = next(get_db())
        
        # Executar carga
        seeder = DataSeeder(db, reset=args.reset, env=args.env)
        seeder.seed_all()
        
        # Commit das transações
        db.commit()
        
        print("\n✅ CARGA INICIAL CONCLUÍDA COM SUCESSO!")
        print("🚀 O Sistema Movaly está pronto para uso!")
        
    except Exception as e:
        print(f"\n❌ ERRO durante a carga inicial: {e}")
        if db:
            db.rollback()
        sys.exit(1)
        
    finally:
        if db:
            db.close()

if __name__ == "__main__":
    main()

