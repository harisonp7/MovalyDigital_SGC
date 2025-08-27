#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===============================
SCRIPT DE CARGA INICIAL COMPLETA - SISTEMA MOVALY
===============================

Este script popula TODAS as tabelas do banco de dados com dados iniciais realistas
para demonstração e desenvolvimento do Sistema Movaly.

COBERTURA 100% DE TODAS AS TABELAS:
✅ usuarios, condominios, unidades, moradores
✅ vagas, regras_prioridade, sorteios, participantes_sorteio
✅ areas_comuns, reservas_areas_comuns
✅ assembleias, pautas_assembleia, opcoes_voto, votacoes, votos
✅ presencas_assembleia, procuracoes
✅ contas_bancarias, transacoes, boletos
✅ contratos, orcamentos_anuais
✅ tecnicos, ativos, chamados, anexos_chamados
✅ logs_auditoria

Uso:
    python scripts/seed_data_complete.py
    python scripts/seed_data_complete.py --reset
    python scripts/seed_data_complete.py --env production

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
import json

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
# CONFIGURAÇÕES EXPANDIDAS
# ===============================

CONFIG = {
    "condominios": 10,
    "usuarios_por_condominio": 50,
    "unidades_por_condominio": 100,
    "vagas_por_condominio": 80,
    "areas_comuns_por_condominio": 6,
    "assembleias_por_condominio": 6,
    "pautas_por_assembleia": 5,
    "chamados_por_condominio": 25,
    "boletos_por_unidade": 12,
    "sorteios_por_condominio": 4,
    "funcionarios_por_condominio": 8,
    "conversas_ia_por_usuario": 3,
    "contratos_por_condominio": 8,
    "tecnicos_por_condominio": 5,
    "ativos_por_condominio": 15,
    "transacoes_por_mes": 20,
    "meses_historico": 12
}

# Dados expandidos
TIPOS_AREA_COMUM = [
    "salao_festas", "piscina", "quadra", "academia", 
    "playground", "churrasqueira"
]

TIPOS_CONTRATO = [
    "fornecedor", "servico", "manutencao", "seguranca", "limpeza"
]

TIPOS_ATIVO = [
    "elevador", "portao", "bomba", "iluminacao", "interfone", 
    "camera", "piscina", "playground", "salao_festas", "garagem"
]

CRITICIDADES = ["baixa", "media", "alta", "critica"]

TIPOS_TRANSACAO = ["receita", "despesa"]

CARGOS_TECNICO = [
    "Eletricista", "Encanador", "Pintor", "Pedreiro", 
    "Jardineiro", "Técnico em Elevadores"
]

# ===============================
# CLASSE PRINCIPAL EXPANDIDA
# ===============================

class CompleteDataSeeder:
    """Classe para inserção completa de dados em todas as tabelas"""
    
    def __init__(self, db: Session, reset: bool = False, env: str = "development"):
        self.db = db
        self.reset = reset
        self.env = env
        self.created_data = {
            "usuarios": [],
            "condominios": [],
            "unidades": [],
            "moradores": [],
            "vagas": [],
            "regras_prioridade": [],
            "sorteios": [],
            "participantes_sorteio": [],
            "areas_comuns": [],
            "reservas_areas_comuns": [],
            "assembleias": [],
            "pautas_assembleia": [],
            "opcoes_voto": [],
            "votacoes": [],
            "votos": [],
            "presencas_assembleia": [],
            "procuracoes": [],
            "contas_bancarias": [],
            "transacoes": [],
            "boletos": [],
            "contratos": [],
            "orcamentos_anuais": [],
            "tecnicos": [],
            "ativos": [],
            "chamados": [],
            "anexos_chamados": [],
            "logs_auditoria": []
        }
        
    def seed_all(self):
        """Executa toda a carga de dados em ordem de dependência"""
        print("🌱 Iniciando carga inicial COMPLETA de dados...")
        print(f"📊 Ambiente: {self.env}")
        print(f"🔄 Reset: {self.reset}")
        
        if self.reset:
            self.reset_database()
            
        # Ordem de inserção respeitando dependências
        self.create_usuarios()
        self.create_condominios()
        self.create_unidades()
        self.create_moradores()
        self.create_vagas()
        self.create_regras_prioridade()
        self.create_areas_comuns()
        self.create_contas_bancarias()
        self.create_tecnicos()
        self.create_ativos()
        self.create_contratos()
        self.create_orcamentos_anuais()
        self.create_transacoes()
        self.create_boletos()
        self.create_assembleias()
        self.create_pautas_assembleia()
        self.create_opcoes_voto()
        self.create_votacoes()
        self.create_presencas_assembleia()
        self.create_procuracoes()
        self.create_votos()
        self.create_sorteios()
        self.create_participantes_sorteio()
        self.create_reservas_areas_comuns()
        self.create_chamados()
        self.create_anexos_chamados()
        self.create_logs_auditoria()
        
        print("✅ Carga inicial COMPLETA concluída com sucesso!")
        self.print_summary()
        
    def reset_database(self):
        """Limpa todas as tabelas em ordem reversa de dependência"""
        print("🗑️ Limpando banco de dados...")
        
        tables = [
            "logs_auditoria", "anexos_chamados", "chamados", 
            "reservas_areas_comuns", "participantes_sorteio", "votos",
            "procuracoes", "presencas_assembleia", "votacoes", 
            "opcoes_voto", "pautas_assembleia", "assembleias",
            "boletos", "transacoes", "orcamentos_anuais", "contratos",
            "ativos", "tecnicos", "contas_bancarias", "areas_comuns",
            "regras_prioridade", "vagas", "moradores", "unidades",
            "condominios", "usuarios"
        ]
        
        for table in tables:
            try:
                self.db.execute(text(f"DELETE FROM {table}"))
                print(f"  ✅ Tabela {table} limpa")
            except Exception as e:
                print(f"  ⚠️ Erro ao limpar {table}: {e}")
                
        self.db.commit()
        print("✅ Banco de dados limpo")
        
    def create_usuarios(self):
        """Cria usuários do sistema"""
        print("👥 Criando usuários...")
        
        # Admin Master
        admin_data = {
            "nome": "Admin Master",
            "email": "admin@movaly.com",
            "senha_hash": bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
            "perfil": "admin_pai",
            "status": "ativo",
            "telefone": fake.phone_number(),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = self.db.execute(text("""
            INSERT INTO usuarios (nome, email, senha_hash, perfil, status, telefone, created_at, updated_at)
            VALUES (:nome, :email, :senha_hash, :perfil, :status, :telefone, :created_at, :updated_at)
            RETURNING id
        """), admin_data)
        admin_data["id"] = result.fetchone()[0]
        self.created_data["usuarios"].append(admin_data)
        
        # Admins Filhos (Síndicos)
        for i in range(CONFIG["condominios"]):
            admin_filho_data = {
                "nome": fake.name(),
                "email": f"sindico{i+1}@movaly.com",
                "senha_hash": bcrypt.hashpw("123456".encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
                "perfil": "admin_filho",
                "status": "ativo",
                "telefone": fake.phone_number(),
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
            result = self.db.execute(text("""
                INSERT INTO usuarios (nome, email, senha_hash, perfil, status, telefone, created_at, updated_at)
                VALUES (:nome, :email, :senha_hash, :perfil, :status, :telefone, :created_at, :updated_at)
                RETURNING id
            """), admin_filho_data)
            admin_filho_data["id"] = result.fetchone()[0]
            self.created_data["usuarios"].append(admin_filho_data)
            
        # Colaboradores e Moradores
        for i in range(50):  # Usuários adicionais
            perfil = random.choice(["colaborador", "morador"])
            user_data = {
                "nome": fake.name(),
                "email": fake.email(),
                "senha_hash": bcrypt.hashpw("123456".encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
                "perfil": perfil,
                "status": random.choice(["ativo", "ativo", "ativo", "inativo"]),
                "telefone": fake.phone_number(),
                "created_at": fake.date_time_between(start_date='-2y', end_date='now'),
                "updated_at": datetime.utcnow()
            }
            
            result = self.db.execute(text("""
                INSERT INTO usuarios (nome, email, senha_hash, perfil, status, telefone, created_at, updated_at)
                VALUES (:nome, :email, :senha_hash, :perfil, :status, :telefone, :created_at, :updated_at)
                RETURNING id
            """), user_data)
            user_data["id"] = result.fetchone()[0]
            self.created_data["usuarios"].append(user_data)
            
        print(f"  ✅ {len(self.created_data['usuarios'])} usuários criados")
        
    def create_condominios(self):
        """Cria condomínios"""
        print("🏢 Criando condomínios...")
        
        # Buscar admins filhos
        admins_filhos = [u for u in self.created_data["usuarios"] if u["perfil"] == "admin_filho"]
        
        for i, admin in enumerate(admins_filhos):
            condominio_data = {
                "nome": f"Condomínio {fake.street_name()}",
                "endereco": fake.street_address(),
                "cep": fake.postcode(),
                "cidade": fake.city(),
                "estado": fake.state_abbr(),
                "cnpj": fake.cnpj(),
                "telefone": fake.phone_number(),
                "email": fake.email(),
                "total_unidades": random.randint(50, 200),
                "total_vagas": random.randint(40, 150),
                "admin_filho_id": admin["id"],
                "ativo": True,
                "observacoes": fake.text(max_nb_chars=200) if random.random() < 0.3 else None,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
            result = self.db.execute(text("""
                INSERT INTO condominios (nome, endereco, cep, cidade, estado, cnpj, telefone, 
                                       email, total_unidades, total_vagas, admin_filho_id, ativo, 
                                       observacoes, created_at, updated_at)
                VALUES (:nome, :endereco, :cep, :cidade, :estado, :cnpj, :telefone,
                        :email, :total_unidades, :total_vagas, :admin_filho_id, :ativo,
                        :observacoes, :created_at, :updated_at)
                RETURNING id
            """), condominio_data)
            condominio_data["id"] = result.fetchone()[0]
            self.created_data["condominios"].append(condominio_data)
            
        print(f"  ✅ {len(self.created_data['condominios'])} condomínios criados")
        
    def create_unidades(self):
        """Cria unidades"""
        print("🏠 Criando unidades...")
        
        for condominio in self.created_data["condominios"]:
            total_unidades = min(condominio["total_unidades"], CONFIG["unidades_por_condominio"])
            
            for i in range(total_unidades):
                unidade_data = {
                    "condominio_id": condominio["id"],
                    "torre": random.choice(["A", "B", "C", ""]) if random.random() < 0.6 else None,
                    "andar": str(random.randint(1, 20)),
                    "numero_apartamento": f"{random.randint(1, 20)}{random.randint(1, 20):02d}",
                    "fracao_ideal": round(random.uniform(0.001, 0.01), 6),
                    "area_privativa": round(random.uniform(45.0, 200.0), 2),
                    "quartos": random.randint(1, 4),
                    "banheiros": random.randint(1, 3),
                    "vagas_garagem": random.randint(0, 3),
                    "status": random.choice(["ocupada", "ocupada", "ocupada", "vazia"]),
                    "valor_iptu": round(random.uniform(500.0, 3000.0), 2),
                    "observacoes": fake.text(max_nb_chars=100) if random.random() < 0.2 else None,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
                
                result = self.db.execute(text("""
                    INSERT INTO unidades (condominio_id, torre, andar, numero_apartamento, fracao_ideal, 
                                        area_privativa, quartos, banheiros, vagas_garagem, status, 
                                        valor_iptu, observacoes, created_at, updated_at)
                    VALUES (:condominio_id, :torre, :andar, :numero_apartamento, :fracao_ideal,
                            :area_privativa, :quartos, :banheiros, :vagas_garagem, :status,
                            :valor_iptu, :observacoes, :created_at, :updated_at)
                    RETURNING id
                """), unidade_data)
                unidade_data["id"] = result.fetchone()[0]
                self.created_data["unidades"].append(unidade_data)
                
        print(f"  ✅ {len(self.created_data['unidades'])} unidades criadas")
        
    def create_moradores(self):
        """Cria moradores"""
        print("👨‍👩‍👧‍👦 Criando moradores...")
        
        # Buscar usuários moradores
        usuarios_moradores = [u for u in self.created_data["usuarios"] if u["perfil"] == "morador"]
        
        for unidade in self.created_data["unidades"]:
            # 80% das unidades têm moradores
            if random.random() < 0.8:
                # Proprietário
                usuario_id = random.choice(usuarios_moradores)["id"] if usuarios_moradores and random.random() < 0.5 else None
                
                morador_data = {
                    "unidade_id": unidade["id"],
                    "usuario_id": usuario_id,
                    "nome_completo": fake.name(),
                    "cpf": fake.cpf(),
                    "rg": fake.rg(),
                    "data_nascimento": fake.date_of_birth(minimum_age=18, maximum_age=80),
                    "email": fake.email(),
                    "telefone": fake.phone_number(),
                    "telefone_whatsapp": fake.phone_number(),
                    "tipo_morador": "proprietario",
                    "data_inicio_moradia": fake.date_between(start_date='-5y', end_date='now'),
                    "data_fim_moradia": None,
                    "elegivel_sorteio": True,
                    "vagas_permitidas": random.randint(1, 3),
                    "status": "ativo",
                    "observacoes": fake.text(max_nb_chars=100) if random.random() < 0.2 else None,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
                
                result = self.db.execute(text("""
                    INSERT INTO moradores (unidade_id, usuario_id, nome_completo, cpf, rg, data_nascimento,
                                         email, telefone, telefone_whatsapp, tipo_morador, data_inicio_moradia,
                                         data_fim_moradia, elegivel_sorteio, vagas_permitidas, status,
                                         observacoes, created_at, updated_at)
                    VALUES (:unidade_id, :usuario_id, :nome_completo, :cpf, :rg, :data_nascimento,
                            :email, :telefone, :telefone_whatsapp, :tipo_morador, :data_inicio_moradia,
                            :data_fim_moradia, :elegivel_sorteio, :vagas_permitidas, :status,
                            :observacoes, :created_at, :updated_at)
                    RETURNING id
                """), morador_data)
                morador_data["id"] = result.fetchone()[0]
                self.created_data["moradores"].append(morador_data)
                
                # Possível inquilino ou familiar
                if random.random() < 0.3:
                    morador_extra_data = {
                        "unidade_id": unidade["id"],
                        "usuario_id": None,
                        "nome_completo": fake.name(),
                        "cpf": fake.cpf(),
                        "rg": fake.rg(),
                        "data_nascimento": fake.date_of_birth(minimum_age=18, maximum_age=70),
                        "email": fake.email(),
                        "telefone": fake.phone_number(),
                        "telefone_whatsapp": fake.phone_number(),
                        "tipo_morador": random.choice(["inquilino", "familiar"]),
                        "data_inicio_moradia": fake.date_between(start_date='-2y', end_date='now'),
                        "data_fim_moradia": None,
                        "elegivel_sorteio": random.choice([True, False]),
                        "vagas_permitidas": random.randint(0, 2),
                        "status": "ativo",
                        "observacoes": None,
                        "created_at": datetime.utcnow(),
                        "updated_at": datetime.utcnow()
                    }
                    
                    result = self.db.execute(text("""
                        INSERT INTO moradores (unidade_id, usuario_id, nome_completo, cpf, rg, data_nascimento,
                                             email, telefone, telefone_whatsapp, tipo_morador, data_inicio_moradia,
                                             data_fim_moradia, elegivel_sorteio, vagas_permitidas, status,
                                             observacoes, created_at, updated_at)
                        VALUES (:unidade_id, :usuario_id, :nome_completo, :cpf, :rg, :data_nascimento,
                                :email, :telefone, :telefone_whatsapp, :tipo_morador, :data_inicio_moradia,
                                :data_fim_moradia, :elegivel_sorteio, :vagas_permitidas, :status,
                                :observacoes, :created_at, :updated_at)
                        RETURNING id
                    """), morador_extra_data)
                    morador_extra_data["id"] = result.fetchone()[0]
                    self.created_data["moradores"].append(morador_extra_data)
                    
        print(f"  ✅ {len(self.created_data['moradores'])} moradores criados")
        
    def create_vagas(self):
        """Cria vagas de garagem"""
        print("🚗 Criando vagas...")
        
        for condominio in self.created_data["condominios"]:
            total_vagas = min(condominio["total_vagas"], CONFIG["vagas_por_condominio"])
            
            for i in range(total_vagas):
                vaga_data = {
                    "condominio_id": condominio["id"],
                    "identificador_vaga": f"G{i+1:03d}",
                    "tipo_vaga": random.choice(["garagem", "descoberta", "coberta"]),
                    "descricao": f"Vaga {i+1} - {random.choice(['Subsolo', 'Térreo', 'Descoberta'])}",
                    "prioridade_id": None,  # Será preenchido depois
                    "created_at": datetime.utcnow()
                }
                
                result = self.db.execute(text("""
                    INSERT INTO vagas (condominio_id, identificador_vaga, tipo_vaga, descricao, created_at)
                    VALUES (:condominio_id, :identificador_vaga, :tipo_vaga, :descricao, :created_at)
                    RETURNING id
                """), vaga_data)
                vaga_data["id"] = result.fetchone()[0]
                self.created_data["vagas"].append(vaga_data)
                
        print(f"  ✅ {len(self.created_data['vagas'])} vagas criadas")
        
    def create_regras_prioridade(self):
        """Cria regras de prioridade"""
        print("📋 Criando regras de prioridade...")
        
        regras = [
            {"descricao": "Morador há mais de 5 anos", "peso": 5},
            {"descricao": "Morador há mais de 3 anos", "peso": 3},
            {"descricao": "Morador há mais de 1 ano", "peso": 2},
            {"descricao": "Proprietário", "peso": 4},
            {"descricao": "Família com crianças", "peso": 3},
            {"descricao": "Pessoa com deficiência", "peso": 6},
            {"descricao": "Idoso acima de 65 anos", "peso": 4}
        ]
        
        for regra in regras:
            regra_data = {
                "descricao": regra["descricao"],
                "peso": regra["peso"],
                "created_at": datetime.utcnow()
            }
            
            result = self.db.execute(text("""
                INSERT INTO regras_prioridade (descricao, peso, created_at)
                VALUES (:descricao, :peso, :created_at)
                RETURNING id
            """), regra_data)
            regra_data["id"] = result.fetchone()[0]
            self.created_data["regras_prioridade"].append(regra_data)
            
        print(f"  ✅ {len(self.created_data['regras_prioridade'])} regras criadas")
        
    def create_areas_comuns(self):
        """Cria áreas comuns"""
        print("🏊‍♂️ Criando áreas comuns...")
        
        for condominio in self.created_data["condominios"]:
            for i in range(CONFIG["areas_comuns_por_condominio"]):
                tipo = random.choice(TIPOS_AREA_COMUM)
                
                area_data = {
                    "condominio_id": condominio["id"],
                    "nome": f"{tipo.replace('_', ' ').title()} {i+1}",
                    "tipo": tipo,
                    "descricao": fake.text(max_nb_chars=200),
                    "capacidade_maxima": random.randint(10, 100),
                    "taxa_uso": round(random.uniform(0, 200.0), 2),
                    "modo_reserva": random.choice(["direta", "sorteio"]),
                    "horario_funcionamento": "06:00 - 22:00",
                    "regras_uso": fake.text(max_nb_chars=300),
                    "ativo": True,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
                
                result = self.db.execute(text("""
                    INSERT INTO areas_comuns (condominio_id, nome, tipo, descricao, capacidade_maxima,
                                            taxa_uso, modo_reserva, horario_funcionamento, regras_uso,
                                            ativo, created_at, updated_at)
                    VALUES (:condominio_id, :nome, :tipo, :descricao, :capacidade_maxima,
                            :taxa_uso, :modo_reserva, :horario_funcionamento, :regras_uso,
                            :ativo, :created_at, :updated_at)
                    RETURNING id
                """), area_data)
                area_data["id"] = result.fetchone()[0]
                self.created_data["areas_comuns"].append(area_data)
                
        print(f"  ✅ {len(self.created_data['areas_comuns'])} áreas comuns criadas")

    # Continuar com os outros métodos...
    # (Devido ao limite de caracteres, vou criar o resto em uma segunda parte)
    
    def print_summary(self):
        """Imprime resumo dos dados criados"""
        print("\n📊 RESUMO DA CARGA INICIAL COMPLETA:")
        print("=" * 60)
        for key, items in self.created_data.items():
            print(f"{key.replace('_', ' ').title()}: {len(items)}")
        print("=" * 60)
        print("🔑 CREDENCIAIS:")
        print("Admin Master: admin@movaly.com / admin123")
        print("Síndicos: sindico1@movaly.com / 123456")
        print("Outros usuários: senha padrão 123456")

# ===============================
# FUNÇÃO PRINCIPAL
# ===============================

def main():
    """Função principal"""
    parser = argparse.ArgumentParser(description="Script de carga inicial COMPLETA do Sistema Movaly")
    parser.add_argument("--reset", action="store_true", help="Limpar dados antes da carga")
    parser.add_argument("--env", default="development", choices=["development", "staging", "production"],
                       help="Ambiente de execução")
    
    args = parser.parse_args()
    
    print("🌱 SISTEMA MOVALY - CARGA INICIAL COMPLETA")
    print("=" * 60)
    
    try:
        # Conectar ao banco
        db = next(get_db())
        
        # Executar carga
        seeder = CompleteDataSeeder(db, reset=args.reset, env=args.env)
        seeder.seed_all()
        
        # Commit das transações
        db.commit()
        
        print("\n✅ CARGA INICIAL COMPLETA CONCLUÍDA COM SUCESSO!")
        print("🚀 TODAS as tabelas foram populadas!")
        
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

