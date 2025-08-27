from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import enum

db = SQLAlchemy()

# Enums
class UserRole(enum.Enum):
    ADMIN_PAI = "admin_pai"
    ADMIN_FILHO = "admin_filho"
    COLABORADOR = "colaborador"
    MORADOR = "morador"

class UserStatus(enum.Enum):
    ATIVO = "ativo"
    INATIVO = "inativo"
    PENDENTE = "pendente"

class SorteioStatus(enum.Enum):
    AGENDADO = "agendado"
    EM_ANDAMENTO = "em_andamento"
    FINALIZADO = "finalizado"

class SorteioTipo(enum.Enum):
    AUTOMATICO = "automatico"
    MANUAL = "manual"

class AssembleiaStatus(enum.Enum):
    AGENDADA = "agendada"
    EM_ANDAMENTO = "em_andamento"
    FINALIZADA = "finalizada"
    CANCELADA = "cancelada"

class AssembleiaTipo(enum.Enum):
    ORDINARIA = "ordinaria"
    EXTRAORDINARIA = "extraordinaria"
    ONLINE = "online"
    HIBRIDA = "hibrida"

class PautaTipo(enum.Enum):
    INFORMATIVA = "informativa"
    VOTACAO_SIMPLES = "votacao_simples"
    VOTACAO_MULTIPLA = "votacao_multipla"
    ORCAMENTO = "orcamento"

class VotacaoStatus(enum.Enum):
    PENDENTE = "pendente"
    ABERTA = "aberta"
    FECHADA = "fechada"

class ProcuracaoStatus(enum.Enum):
    PENDENTE = "pendente"
    APROVADA = "aprovada"
    REJEITADA = "rejeitada"
    REVOGADA = "revogada"

# Models
class Usuario(db.Model):
    __tablename__ = "usuarios"
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), unique=True, index=True, nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)
    perfil = db.Column(db.Enum(UserRole), nullable=False)
    status = db.Column(db.Enum(UserStatus), default=UserStatus.ATIVO)
    telefone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    condominios_administrados = db.relationship("Condominio", back_populates="admin_filho")
    moradores = db.relationship("Morador", back_populates="usuario")

class Condominio(db.Model):
    __tablename__ = "condominios"
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(255), nullable=False)
    endereco = db.Column(db.Text)
    cep = db.Column(db.String(10))
    admin_filho_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    admin_filho = db.relationship("Usuario", back_populates="condominios_administrados")
    unidades = db.relationship("Unidade", back_populates="condominio")
    vagas = db.relationship("Vaga", back_populates="condominio")
    sorteios = db.relationship("Sorteio", back_populates="condominio")
    areas_comuns = db.relationship("AreaComum", back_populates="condominio")
    assembleias = db.relationship("Assembleia", back_populates="condominio")

class Unidade(db.Model):
    __tablename__ = "unidades"
    
    id = db.Column(db.Integer, primary_key=True)
    condominio_id = db.Column(db.Integer, db.ForeignKey("condominios.id"), nullable=False)
    torre = db.Column(db.String(50))
    numero_apartamento = db.Column(db.String(20), nullable=False)
    fracao_ideal = db.Column(db.Numeric(10, 6))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    condominio = db.relationship("Condominio", back_populates="unidades")
    moradores = db.relationship("Morador", back_populates="unidade")

class Morador(db.Model):
    __tablename__ = "moradores"
    
    id = db.Column(db.Integer, primary_key=True)
    unidade_id = db.Column(db.Integer, db.ForeignKey("unidades.id"), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=True)
    nome_completo = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255))
    telefone_whatsapp = db.Column(db.String(20))
    elegivel_sorteio = db.Column(db.Boolean, default=True)
    vagas_permitidas = db.Column(db.Integer, default=1)
    status = db.Column(db.Enum(UserStatus), default=UserStatus.ATIVO)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    unidade = db.relationship("Unidade", back_populates="moradores")
    usuario = db.relationship("Usuario", back_populates="moradores")
    participacoes_sorteio = db.relationship("ParticipanteSorteio", back_populates="morador")

class Vaga(db.Model):
    __tablename__ = "vagas"
    
    id = db.Column(db.Integer, primary_key=True)
    condominio_id = db.Column(db.Integer, db.ForeignKey("condominios.id"), nullable=False)
    identificador_vaga = db.Column(db.String(50), nullable=False)
    tipo_vaga = db.Column(db.String(50), default="garagem")
    descricao = db.Column(db.Text)
    prioridade_id = db.Column(db.Integer, db.ForeignKey("regras_prioridade.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    condominio = db.relationship("Condominio", back_populates="vagas")
    prioridade = db.relationship("RegraPrioridade")
    participacoes_sorteio = db.relationship("ParticipanteSorteio", back_populates="vaga_escolhida")

class RegraPrioridade(db.Model):
    __tablename__ = "regras_prioridade"
    
    id = db.Column(db.Integer, primary_key=True)
    descricao = db.Column(db.String(255), nullable=False)
    peso = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Sorteio(db.Model):
    __tablename__ = "sorteios"
    
    id = db.Column(db.Integer, primary_key=True)
    condominio_id = db.Column(db.Integer, db.ForeignKey("condominios.id"), nullable=False)
    titulo = db.Column(db.String(255), nullable=False)
    tipo_sorteio = db.Column(db.Enum(SorteioTipo), nullable=False)
    data_agendamento = db.Column(db.DateTime)
    status = db.Column(db.Enum(SorteioStatus), default=SorteioStatus.AGENDADO)
    link_publico = db.Column(db.String(255), unique=True)
    video_gravacao_url = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    condominio = db.relationship("Condominio", back_populates="sorteios")
    participantes = db.relationship("ParticipanteSorteio", back_populates="sorteio")

class ParticipanteSorteio(db.Model):
    __tablename__ = "participantes_sorteio"
    
    id = db.Column(db.Integer, primary_key=True)
    sorteio_id = db.Column(db.Integer, db.ForeignKey("sorteios.id"), nullable=False)
    morador_id = db.Column(db.Integer, db.ForeignKey("moradores.id"), nullable=False)
    ordem_sorteio = db.Column(db.Integer)
    vaga_escolhida_id = db.Column(db.Integer, db.ForeignKey("vagas.id"))
    status_escolha = db.Column(db.String(50), default="pendente")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    sorteio = db.relationship("Sorteio", back_populates="participantes")
    morador = db.relationship("Morador", back_populates="participacoes_sorteio")
    vaga_escolhida = db.relationship("Vaga", back_populates="participacoes_sorteio")

class AreaComum(db.Model):
    __tablename__ = "areas_comuns"
    
    id = db.Column(db.Integer, primary_key=True)
    condominio_id = db.Column(db.Integer, db.ForeignKey("condominios.id"), nullable=False)
    nome = db.Column(db.String(255), nullable=False)
    descricao = db.Column(db.Text)
    capacidade_maxima = db.Column(db.Integer)
    taxa_uso = db.Column(db.Numeric(10, 2), default=0)
    modo_reserva = db.Column(db.String(50), default="direta")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    condominio = db.relationship("Condominio", back_populates="areas_comuns")
    reservas = db.relationship("ReservaAreaComum", back_populates="area")

class ReservaAreaComum(db.Model):
    __tablename__ = "reservas_areas_comuns"
    
    id = db.Column(db.Integer, primary_key=True)
    area_id = db.Column(db.Integer, db.ForeignKey("areas_comuns.id"), nullable=False)
    morador_id = db.Column(db.Integer, db.ForeignKey("moradores.id"), nullable=False)
    data_reserva = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(50), default="confirmada")
    observacoes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    area = db.relationship("AreaComum", back_populates="reservas")
    morador = db.relationship("Morador")

class Assembleia(db.Model):
    __tablename__ = "assembleias"
    
    id = db.Column(db.Integer, primary_key=True)
    condominio_id = db.Column(db.Integer, db.ForeignKey("condominios.id"), nullable=False)
    titulo = db.Column(db.String(255), nullable=False)
    tipo = db.Column(db.Enum(AssembleiaTipo), nullable=False)
    data_agendamento = db.Column(db.DateTime, nullable=False)
    data_inicio = db.Column(db.DateTime)
    data_fim = db.Column(db.DateTime)
    status = db.Column(db.Enum(AssembleiaStatus), default=AssembleiaStatus.AGENDADA)
    link_publico = db.Column(db.String(255), unique=True)
    quorum_minimo = db.Column(db.Numeric(5, 2), default=50.0)
    quorum_atual = db.Column(db.Numeric(5, 2), default=0.0)
    local = db.Column(db.String(255))
    observacoes = db.Column(db.Text)
    ata_gerada = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    condominio = db.relationship("Condominio", back_populates="assembleias")
    pautas = db.relationship("PautaAssembleia", back_populates="assembleia")
    presencas = db.relationship("PresencaAssembleia", back_populates="assembleia")
    procuracoes = db.relationship("Procuracao", back_populates="assembleia")

class PautaAssembleia(db.Model):
    __tablename__ = "pautas_assembleia"
    
    id = db.Column(db.Integer, primary_key=True)
    assembleia_id = db.Column(db.Integer, db.ForeignKey("assembleias.id"), nullable=False)
    ordem = db.Column(db.Integer, nullable=False)
    titulo = db.Column(db.String(255), nullable=False)
    descricao = db.Column(db.Text)
    tipo = db.Column(db.Enum(PautaTipo), nullable=False)
    anexos = db.Column(db.Text)
    requer_fracao_ideal = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    assembleia = db.relationship("Assembleia", back_populates="pautas")
    votacoes = db.relationship("Votacao", back_populates="pauta")
    opcoes_voto = db.relationship("OpcaoVoto", back_populates="pauta")

class OpcaoVoto(db.Model):
    __tablename__ = "opcoes_voto"
    
    id = db.Column(db.Integer, primary_key=True)
    pauta_id = db.Column(db.Integer, db.ForeignKey("pautas_assembleia.id"), nullable=False)
    ordem = db.Column(db.Integer, nullable=False)
    texto = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    pauta = db.relationship("PautaAssembleia", back_populates="opcoes_voto")
    votos = db.relationship("Voto", back_populates="opcao")

class Votacao(db.Model):
    __tablename__ = "votacoes"
    
    id = db.Column(db.Integer, primary_key=True)
    pauta_id = db.Column(db.Integer, db.ForeignKey("pautas_assembleia.id"), nullable=False)
    status = db.Column(db.Enum(VotacaoStatus), default=VotacaoStatus.PENDENTE)
    data_abertura = db.Column(db.DateTime)
    data_fechamento = db.Column(db.DateTime)
    total_votos = db.Column(db.Integer, default=0)
    total_fracao_ideal = db.Column(db.Numeric(10, 6), default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    pauta = db.relationship("PautaAssembleia", back_populates="votacoes")
    votos = db.relationship("Voto", back_populates="votacao")

class Voto(db.Model):
    __tablename__ = "votos"
    
    id = db.Column(db.Integer, primary_key=True)
    votacao_id = db.Column(db.Integer, db.ForeignKey("votacoes.id"), nullable=False)
    morador_id = db.Column(db.Integer, db.ForeignKey("moradores.id"), nullable=False)
    opcao_id = db.Column(db.Integer, db.ForeignKey("opcoes_voto.id"), nullable=False)
    fracao_ideal = db.Column(db.Numeric(10, 6), default=1.0)
    via_procuracao = db.Column(db.Boolean, default=False)
    procurador_id = db.Column(db.Integer, db.ForeignKey("moradores.id"))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    votacao = db.relationship("Votacao", back_populates="votos")
    morador = db.relationship("Morador", foreign_keys=[morador_id])
    procurador = db.relationship("Morador", foreign_keys=[procurador_id])
    opcao = db.relationship("OpcaoVoto", back_populates="votos")

class PresencaAssembleia(db.Model):
    __tablename__ = "presencas_assembleia"
    
    id = db.Column(db.Integer, primary_key=True)
    assembleia_id = db.Column(db.Integer, db.ForeignKey("assembleias.id"), nullable=False)
    morador_id = db.Column(db.Integer, db.ForeignKey("moradores.id"), nullable=False)
    data_checkin = db.Column(db.DateTime, default=datetime.utcnow)
    presente = db.Column(db.Boolean, default=True)
    via_procuracao = db.Column(db.Boolean, default=False)
    procurador_id = db.Column(db.Integer, db.ForeignKey("moradores.id"))
    
    # Relationships
    assembleia = db.relationship("Assembleia", back_populates="presencas")
    morador = db.relationship("Morador", foreign_keys=[morador_id])
    procurador = db.relationship("Morador", foreign_keys=[procurador_id])

class Procuracao(db.Model):
    __tablename__ = "procuracoes"
    
    id = db.Column(db.Integer, primary_key=True)
    assembleia_id = db.Column(db.Integer, db.ForeignKey("assembleias.id"), nullable=False)
    outorgante_id = db.Column(db.Integer, db.ForeignKey("moradores.id"), nullable=False)
    procurador_id = db.Column(db.Integer, db.ForeignKey("moradores.id"), nullable=False)
    status = db.Column(db.Enum(ProcuracaoStatus), default=ProcuracaoStatus.PENDENTE)
    pautas_permitidas = db.Column(db.Text)
    data_validade = db.Column(db.DateTime)
    documento_url = db.Column(db.String(500))
    motivo_rejeicao = db.Column(db.Text)
    aprovada_por = db.Column(db.Integer, db.ForeignKey("usuarios.id"))
    data_aprovacao = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    assembleia = db.relationship("Assembleia", back_populates="procuracoes")
    outorgante = db.relationship("Morador", foreign_keys=[outorgante_id])
    procurador = db.relationship("Morador", foreign_keys=[procurador_id])
    aprovador = db.relationship("Usuario", foreign_keys=[aprovada_por])

class LogAuditoria(db.Model):
    __tablename__ = "logs_auditoria"
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))
    acao_realizada = db.Column(db.String(255), nullable=False)
    detalhes = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(500))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    usuario = db.relationship("Usuario")

