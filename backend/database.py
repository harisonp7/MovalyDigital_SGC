from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Date, Text, ForeignKey, Enum, Numeric
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
import enum

# Database URL - In production, use environment variables
DATABASE_URL = "sqlite:///./movaly.db"  # Using SQLite for development

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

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

class StatusPagamento(enum.Enum):
    PENDENTE = "pendente"
    PAGO = "pago"
    VENCIDO = "vencido"
    CANCELADO = "cancelado"

class TipoTransacao(enum.Enum):
    RECEITA = "receita"
    DESPESA = "despesa"

class TipoBoleto(enum.Enum):
    CONDOMINIO = "condominio"
    MULTA = "multa"
    TAXA_EXTRA = "taxa_extra"
    FUNDO_RESERVA = "fundo_reserva"

class StatusBoleto(enum.Enum):
    GERADO = "gerado"
    ENVIADO = "enviado"
    PAGO = "pago"
    VENCIDO = "vencido"
    CANCELADO = "cancelado"

class TipoContrato(enum.Enum):
    FORNECEDOR = "fornecedor"
    SERVICO = "servico"
    MANUTENCAO = "manutencao"
    SEGURANCA = "seguranca"
    LIMPEZA = "limpeza"

class StatusChamado(enum.Enum):
    NOVO = "novo"
    EM_TRIAGEM = "em_triagem"
    EM_ATENDIMENTO = "em_atendimento"
    AGUARDANDO_MATERIAL = "aguardando_material"
    AGUARDANDO_TERCEIROS = "aguardando_terceiros"
    AGENDADO = "agendado"
    RESOLVIDO = "resolvido"
    FECHADO = "fechado"
    CANCELADO = "cancelado"

class PrioridadeChamado(enum.Enum):
    BAIXA = "baixa"
    MEDIA = "media"
    ALTA = "alta"
    CRITICA = "critica"

class TipoAnexo(enum.Enum):
    FOTO = "foto"
    AUDIO = "audio"
    VIDEO = "video"
    DOCUMENTO = "documento"

class TipoAtivo(enum.Enum):
    ELEVADOR = "elevador"
    PORTAO = "portao"
    BOMBA = "bomba"
    ILUMINACAO = "iluminacao"
    INTERFONE = "interfone"
    CAMERA = "camera"
    PISCINA = "piscina"
    PLAYGROUND = "playground"
    SALAO_FESTAS = "salao_festas"
    GARAGEM = "garagem"
    JARDIM = "jardim"
    OUTRO = "outro"

class CriticidadeAtivo(enum.Enum):
    BAIXA = "baixa"
    MEDIA = "media"
    ALTA = "alta"
    CRITICA = "critica"

class VotacaoStatus(enum.Enum):
    PENDENTE = "pendente"
    ABERTA = "aberta"
    FECHADA = "fechada"

class ProcuracaoStatus(enum.Enum):
    PENDENTE = "pendente"
    APROVADA = "aprovada"
    REJEITADA = "rejeitada"
    REVOGADA = "revogada"

class TipoMorador(enum.Enum):
    PROPRIETARIO = "proprietario"
    INQUILINO = "inquilino"
    FAMILIAR = "familiar"
    RESPONSAVEL = "responsavel"

class StatusUnidade(enum.Enum):
    OCUPADA = "ocupada"
    VAZIA = "vazia"
    EM_REFORMA = "em_reforma"
    ALUGADA = "alugada"

class TipoAreaComum(enum.Enum):
    SALAO_FESTAS = "salao_festas"
    PISCINA = "piscina"
    QUADRA = "quadra"
    ACADEMIA = "academia"
    PLAYGROUND = "playground"
    CHURRASQUEIRA = "churrasqueira"
    OUTRO = "outro"

# Models
class Usuario(Base):
    __tablename__ = "usuarios"
    
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    senha_hash = Column(String(255), nullable=False)
    perfil = Column(Enum(UserRole), nullable=False)
    status = Column(Enum(UserStatus), default=UserStatus.ATIVO)
    telefone = Column(String(20))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    condominios_administrados = relationship("Condominio", back_populates="admin_filho")
    moradores = relationship("Morador", back_populates="usuario")

class Condominio(Base):
    __tablename__ = "condominios"
    
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(255), nullable=False)
    endereco = Column(Text)
    cep = Column(String(10))
    cidade = Column(String(100))
    estado = Column(String(2))
    cnpj = Column(String(18))
    telefone = Column(String(20))
    email = Column(String(255))
    total_unidades = Column(Integer, default=0)
    total_vagas = Column(Integer, default=0)
    admin_filho_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    ativo = Column(Boolean, default=True)
    observacoes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    admin_filho = relationship("Usuario", back_populates="condominios_administrados")
    unidades = relationship("Unidade", back_populates="condominio")
    vagas = relationship("Vaga", back_populates="condominio")
    sorteios = relationship("Sorteio", back_populates="condominio")
    areas_comuns = relationship("AreaComum", back_populates="condominio")
    assembleias = relationship("Assembleia", back_populates="condominio")
    contas_bancarias = relationship("ContaBancaria", back_populates="condominio")
    transacoes = relationship("Transacao", back_populates="condominio")
    boletos = relationship("Boleto", back_populates="condominio")
    contratos = relationship("Contrato", back_populates="condominio")
    orcamentos = relationship("OrcamentoAnual", back_populates="condominio")
    tecnicos = relationship("Tecnico", back_populates="condominio")
    ativos = relationship("Ativo", back_populates="condominio")
    chamados = relationship("Chamado", back_populates="condominio")

class Unidade(Base):
    __tablename__ = "unidades"
    
    id = Column(Integer, primary_key=True, index=True)
    condominio_id = Column(Integer, ForeignKey("condominios.id"), nullable=False)
    torre = Column(String(50))
    andar = Column(String(10))
    numero_apartamento = Column(String(20), nullable=False)
    fracao_ideal = Column(Numeric(10, 6))
    area_privativa = Column(Numeric(10, 2))
    quartos = Column(Integer)
    banheiros = Column(Integer)
    vagas_garagem = Column(Integer, default=0)
    status = Column(Enum(StatusUnidade), default=StatusUnidade.VAZIA)
    valor_iptu = Column(Numeric(10, 2))
    observacoes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    condominio = relationship("Condominio", back_populates="unidades")
    moradores = relationship("Morador", back_populates="unidade")

class Morador(Base):
    __tablename__ = "moradores"
    
    id = Column(Integer, primary_key=True, index=True)
    unidade_id = Column(Integer, ForeignKey("unidades.id"), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)
    nome_completo = Column(String(255), nullable=False)
    cpf = Column(String(14))
    rg = Column(String(20))
    data_nascimento = Column(DateTime)
    email = Column(String(255))
    telefone = Column(String(20))
    telefone_whatsapp = Column(String(20))
    tipo_morador = Column(Enum(TipoMorador), default=TipoMorador.PROPRIETARIO)
    data_inicio_moradia = Column(DateTime)
    data_fim_moradia = Column(DateTime)
    elegivel_sorteio = Column(Boolean, default=True)
    vagas_permitidas = Column(Integer, default=1)
    status = Column(Enum(UserStatus), default=UserStatus.ATIVO)
    observacoes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    unidade = relationship("Unidade", back_populates="moradores")
    usuario = relationship("Usuario", back_populates="moradores")
    participacoes_sorteio = relationship("ParticipanteSorteio", back_populates="morador")

class Vaga(Base):
    __tablename__ = "vagas"
    
    id = Column(Integer, primary_key=True, index=True)
    condominio_id = Column(Integer, ForeignKey("condominios.id"), nullable=False)
    identificador_vaga = Column(String(50), nullable=False)
    tipo_vaga = Column(String(50), default="garagem")
    descricao = Column(Text)
    prioridade_id = Column(Integer, ForeignKey("regras_prioridade.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    condominio = relationship("Condominio", back_populates="vagas")
    prioridade = relationship("RegraPrioridade")
    participacoes_sorteio = relationship("ParticipanteSorteio", back_populates="vaga_escolhida")

class RegraPrioridade(Base):
    __tablename__ = "regras_prioridade"
    
    id = Column(Integer, primary_key=True, index=True)
    descricao = Column(String(255), nullable=False)
    peso = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Sorteio(Base):
    __tablename__ = "sorteios"
    
    id = Column(Integer, primary_key=True, index=True)
    condominio_id = Column(Integer, ForeignKey("condominios.id"), nullable=False)
    titulo = Column(String(255), nullable=False)
    tipo_sorteio = Column(Enum(SorteioTipo), nullable=False)
    data_agendamento = Column(DateTime(timezone=True))
    status = Column(Enum(SorteioStatus), default=SorteioStatus.AGENDADO)
    link_publico = Column(String(255), unique=True)
    video_gravacao_url = Column(String(500))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    condominio = relationship("Condominio", back_populates="sorteios")
    participantes = relationship("ParticipanteSorteio", back_populates="sorteio")

class ParticipanteSorteio(Base):
    __tablename__ = "participantes_sorteio"
    
    id = Column(Integer, primary_key=True, index=True)
    sorteio_id = Column(Integer, ForeignKey("sorteios.id"), nullable=False)
    morador_id = Column(Integer, ForeignKey("moradores.id"), nullable=False)
    ordem_sorteio = Column(Integer)
    vaga_escolhida_id = Column(Integer, ForeignKey("vagas.id"))
    status_escolha = Column(String(50), default="pendente")  # pendente, ausente, concluido
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    sorteio = relationship("Sorteio", back_populates="participantes")
    morador = relationship("Morador", back_populates="participacoes_sorteio")
    vaga_escolhida = relationship("Vaga", back_populates="participacoes_sorteio")

class AreaComum(Base):
    __tablename__ = "areas_comuns"
    
    id = Column(Integer, primary_key=True, index=True)
    condominio_id = Column(Integer, ForeignKey("condominios.id"), nullable=False)
    nome = Column(String(255), nullable=False)
    tipo = Column(Enum(TipoAreaComum), default=TipoAreaComum.OUTRO)
    descricao = Column(Text)
    capacidade_maxima = Column(Integer)
    taxa_uso = Column(Numeric(10, 2), default=0)
    modo_reserva = Column(String(50), default="direta")  # direta, sorteio
    horario_funcionamento = Column(String(100))
    regras_uso = Column(Text)
    ativo = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    condominio = relationship("Condominio", back_populates="areas_comuns")
    reservas = relationship("ReservaAreaComum", back_populates="area")

class ReservaAreaComum(Base):
    __tablename__ = "reservas_areas_comuns"
    
    id = Column(Integer, primary_key=True, index=True)
    area_id = Column(Integer, ForeignKey("areas_comuns.id"), nullable=False)
    morador_id = Column(Integer, ForeignKey("moradores.id"), nullable=False)
    data_reserva = Column(DateTime(timezone=True), nullable=False)
    status = Column(String(50), default="confirmada")  # confirmada, cancelada, pendente
    observacoes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    area = relationship("AreaComum", back_populates="reservas")
    morador = relationship("Morador")

class LogAuditoria(Base):
    __tablename__ = "logs_auditoria"
    
    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))
    acao_realizada = Column(String(255), nullable=False)
    detalhes = Column(Text)
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    usuario = relationship("Usuario")

class Assembleia(Base):
    __tablename__ = "assembleias"
    
    id = Column(Integer, primary_key=True, index=True)
    condominio_id = Column(Integer, ForeignKey("condominios.id"), nullable=False)
    titulo = Column(String(255), nullable=False)
    tipo = Column(Enum(AssembleiaTipo), nullable=False)
    data_agendamento = Column(DateTime(timezone=True), nullable=False)
    data_inicio = Column(DateTime(timezone=True))
    data_fim = Column(DateTime(timezone=True))
    status = Column(Enum(AssembleiaStatus), default=AssembleiaStatus.AGENDADA)
    link_publico = Column(String(255), unique=True)
    quorum_minimo = Column(Numeric(5, 2), default=50.0)  # Percentual
    quorum_atual = Column(Numeric(5, 2), default=0.0)
    local = Column(String(255))
    observacoes = Column(Text)
    ata_gerada = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    condominio = relationship("Condominio", back_populates="assembleias")
    pautas = relationship("PautaAssembleia", back_populates="assembleia")
    presencas = relationship("PresencaAssembleia", back_populates="assembleia")
    procuracoes = relationship("Procuracao", back_populates="assembleia")

class PautaAssembleia(Base):
    __tablename__ = "pautas_assembleia"
    
    id = Column(Integer, primary_key=True, index=True)
    assembleia_id = Column(Integer, ForeignKey("assembleias.id"), nullable=False)
    ordem = Column(Integer, nullable=False)
    titulo = Column(String(255), nullable=False)
    descricao = Column(Text)
    tipo = Column(Enum(PautaTipo), nullable=False)
    anexos = Column(Text)  # JSON com URLs dos anexos
    requer_fracao_ideal = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    assembleia = relationship("Assembleia", back_populates="pautas")
    votacoes = relationship("Votacao", back_populates="pauta")
    opcoes_voto = relationship("OpcaoVoto", back_populates="pauta")

class OpcaoVoto(Base):
    __tablename__ = "opcoes_voto"
    
    id = Column(Integer, primary_key=True, index=True)
    pauta_id = Column(Integer, ForeignKey("pautas_assembleia.id"), nullable=False)
    ordem = Column(Integer, nullable=False)
    texto = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    pauta = relationship("PautaAssembleia", back_populates="opcoes_voto")
    votos = relationship("Voto", back_populates="opcao")

class Votacao(Base):
    __tablename__ = "votacoes"
    
    id = Column(Integer, primary_key=True, index=True)
    pauta_id = Column(Integer, ForeignKey("pautas_assembleia.id"), nullable=False)
    status = Column(Enum(VotacaoStatus), default=VotacaoStatus.PENDENTE)
    data_abertura = Column(DateTime(timezone=True))
    data_fechamento = Column(DateTime(timezone=True))
    total_votos = Column(Integer, default=0)
    total_fracao_ideal = Column(Numeric(10, 6), default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    pauta = relationship("PautaAssembleia", back_populates="votacoes")
    votos = relationship("Voto", back_populates="votacao")

class Voto(Base):
    __tablename__ = "votos"
    
    id = Column(Integer, primary_key=True, index=True)
    votacao_id = Column(Integer, ForeignKey("votacoes.id"), nullable=False)
    morador_id = Column(Integer, ForeignKey("moradores.id"), nullable=False)
    opcao_id = Column(Integer, ForeignKey("opcoes_voto.id"), nullable=False)
    fracao_ideal = Column(Numeric(10, 6), default=1.0)
    via_procuracao = Column(Boolean, default=False)
    procurador_id = Column(Integer, ForeignKey("moradores.id"))
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    votacao = relationship("Votacao", back_populates="votos")
    morador = relationship("Morador", foreign_keys=[morador_id])
    procurador = relationship("Morador", foreign_keys=[procurador_id])
    opcao = relationship("OpcaoVoto", back_populates="votos")

class PresencaAssembleia(Base):
    __tablename__ = "presencas_assembleia"
    
    id = Column(Integer, primary_key=True, index=True)
    assembleia_id = Column(Integer, ForeignKey("assembleias.id"), nullable=False)
    morador_id = Column(Integer, ForeignKey("moradores.id"), nullable=False)
    data_checkin = Column(DateTime(timezone=True), server_default=func.now())
    presente = Column(Boolean, default=True)
    via_procuracao = Column(Boolean, default=False)
    procurador_id = Column(Integer, ForeignKey("moradores.id"))
    
    # Relationships
    assembleia = relationship("Assembleia", back_populates="presencas")
    morador = relationship("Morador", foreign_keys=[morador_id])
    procurador = relationship("Morador", foreign_keys=[procurador_id])

class Procuracao(Base):
    __tablename__ = "procuracoes"
    
    id = Column(Integer, primary_key=True, index=True)
    assembleia_id = Column(Integer, ForeignKey("assembleias.id"), nullable=False)
    outorgante_id = Column(Integer, ForeignKey("moradores.id"), nullable=False)
    procurador_id = Column(Integer, ForeignKey("moradores.id"), nullable=False)
    status = Column(Enum(ProcuracaoStatus), default=ProcuracaoStatus.PENDENTE)
    pautas_permitidas = Column(Text)  # JSON com IDs das pautas permitidas
    data_validade = Column(DateTime(timezone=True))
    documento_url = Column(String(500))
    motivo_rejeicao = Column(Text)
    aprovada_por = Column(Integer, ForeignKey("usuarios.id"))
    data_aprovacao = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    assembleia = relationship("Assembleia", back_populates="procuracoes")
    outorgante = relationship("Morador", foreign_keys=[outorgante_id])
    procurador = relationship("Morador", foreign_keys=[procurador_id])
    aprovador = relationship("Usuario", foreign_keys=[aprovada_por])

# Modelos Financeiros
class ContaBancaria(Base):
    __tablename__ = "contas_bancarias"
    
    id = Column(Integer, primary_key=True, index=True)
    condominio_id = Column(Integer, ForeignKey("condominios.id"), nullable=False)
    banco = Column(String(100), nullable=False)
    agencia = Column(String(20), nullable=False)
    conta = Column(String(30), nullable=False)
    tipo_conta = Column(String(50), default="corrente")
    saldo_atual = Column(Numeric(15, 2), default=0.0)
    ativa = Column(Boolean, default=True)
    observacoes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    condominio = relationship("Condominio", back_populates="contas_bancarias")
    transacoes = relationship("Transacao", back_populates="conta_bancaria")

class Transacao(Base):
    __tablename__ = "transacoes"
    
    id = Column(Integer, primary_key=True, index=True)
    condominio_id = Column(Integer, ForeignKey("condominios.id"), nullable=False)
    conta_bancaria_id = Column(Integer, ForeignKey("contas_bancarias.id"))
    tipo = Column(Enum(TipoTransacao), nullable=False)
    categoria = Column(String(100), nullable=False)
    descricao = Column(String(500), nullable=False)
    valor = Column(Numeric(15, 2), nullable=False)
    data_transacao = Column(Date, nullable=False)
    data_vencimento = Column(Date)
    status_pagamento = Column(Enum(StatusPagamento), default=StatusPagamento.PENDENTE)
    documento_fiscal = Column(String(100))
    observacoes = Column(Text)
    created_by = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    condominio = relationship("Condominio", back_populates="transacoes")
    conta_bancaria = relationship("ContaBancaria", back_populates="transacoes")
    criador = relationship("Usuario")

class Boleto(Base):
    __tablename__ = "boletos"
    
    id = Column(Integer, primary_key=True, index=True)
    condominio_id = Column(Integer, ForeignKey("condominios.id"), nullable=False)
    morador_id = Column(Integer, ForeignKey("moradores.id"))
    unidade_id = Column(Integer, ForeignKey("unidades.id"))
    tipo = Column(Enum(TipoBoleto), nullable=False)
    numero_boleto = Column(String(100), unique=True, nullable=False)
    valor = Column(Numeric(15, 2), nullable=False)
    data_vencimento = Column(Date, nullable=False)
    data_pagamento = Column(Date)
    status = Column(Enum(StatusBoleto), default=StatusBoleto.GERADO)
    descricao = Column(String(500), nullable=False)
    observacoes = Column(Text)
    codigo_barras = Column(String(200))
    linha_digitavel = Column(String(200))
    multa_atraso = Column(Numeric(5, 2), default=2.0)  # Percentual
    juros_diario = Column(Numeric(5, 4), default=0.033)  # Percentual diário
    created_by = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    condominio = relationship("Condominio", back_populates="boletos")
    morador = relationship("Morador", back_populates="boletos")
    unidade = relationship("Unidade", back_populates="boletos")
    criador = relationship("Usuario")

class Contrato(Base):
    __tablename__ = "contratos"
    
    id = Column(Integer, primary_key=True, index=True)
    condominio_id = Column(Integer, ForeignKey("condominios.id"), nullable=False)
    tipo = Column(Enum(TipoContrato), nullable=False)
    fornecedor = Column(String(200), nullable=False)
    cnpj_fornecedor = Column(String(20))
    descricao = Column(String(500), nullable=False)
    valor_mensal = Column(Numeric(15, 2))
    valor_total = Column(Numeric(15, 2))
    data_inicio = Column(Date, nullable=False)
    data_fim = Column(Date)
    ativo = Column(Boolean, default=True)
    observacoes = Column(Text)
    documento_url = Column(String(500))
    created_by = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    condominio = relationship("Condominio", back_populates="contratos")
    criador = relationship("Usuario")

class OrcamentoAnual(Base):
    __tablename__ = "orcamentos_anuais"
    
    id = Column(Integer, primary_key=True, index=True)
    condominio_id = Column(Integer, ForeignKey("condominios.id"), nullable=False)
    ano = Column(Integer, nullable=False)
    receita_prevista = Column(Numeric(15, 2), nullable=False)
    despesa_prevista = Column(Numeric(15, 2), nullable=False)
    fundo_reserva_previsto = Column(Numeric(15, 2), default=0.0)
    aprovado = Column(Boolean, default=False)
    data_aprovacao = Column(Date)
    assembleia_id = Column(Integer, ForeignKey("assembleias.id"))
    observacoes = Column(Text)
    created_by = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    condominio = relationship("Condominio", back_populates="orcamentos")
    assembleia = relationship("Assembleia")
    criador = relationship("Usuario")

# Atualizando relacionamentos nos modelos existentes
# Adicionar aos modelos Condominio, Morador e Unidade:
# contas_bancarias = relationship("ContaBancaria", back_populates="condominio")
# transacoes = relationship("Transacao", back_populates="condominio")
# boletos = relationship("Boleto", back_populates="condominio")
# contratos = relationship("Contrato", back_populates="condominio")
# orcamentos = relationship("OrcamentoAnual", back_populates="condominio")

# Modelos para Gestão de Chamados
class Tecnico(Base):
    __tablename__ = "tecnicos"
    
    id = Column(Integer, primary_key=True, index=True)
    condominio_id = Column(Integer, ForeignKey("condominios.id"), nullable=False)
    nome = Column(String(200), nullable=False)
    empresa = Column(String(200))
    especialidades = Column(Text)  # JSON array
    email = Column(String(100))
    whatsapp = Column(String(20))
    telefone = Column(String(20))
    ativo = Column(Boolean, default=True)
    janelas_atendimento = Column(Text)  # JSON com horários
    sla_base_minutos = Column(Integer, default=240)  # 4 horas padrão
    observacoes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    condominio = relationship("Condominio", back_populates="tecnicos")
    vinculos = relationship("VinculoTecnicoAtivo", back_populates="tecnico")
    chamados = relationship("Chamado", back_populates="tecnico_atual")

class Ativo(Base):
    __tablename__ = "ativos"
    
    id = Column(Integer, primary_key=True, index=True)
    condominio_id = Column(Integer, ForeignKey("condominios.id"), nullable=False)
    nome = Column(String(200), nullable=False)
    tipo = Column(Enum(TipoAtivo), nullable=False)
    localizacao = Column(String(200), nullable=False)  # Ex: "Bloco A - Térreo"
    criticidade = Column(Enum(CriticidadeAtivo), default=CriticidadeAtivo.MEDIA)
    instrucoes = Column(Text)
    qr_slug = Column(String(100), unique=True, nullable=False)
    qr_url = Column(String(500))
    ativo = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    condominio = relationship("Condominio", back_populates="ativos")
    vinculos = relationship("VinculoTecnicoAtivo", back_populates="ativo")
    chamados = relationship("Chamado", back_populates="ativo")

class VinculoTecnicoAtivo(Base):
    __tablename__ = "vinculos_tecnico_ativo"
    
    id = Column(Integer, primary_key=True, index=True)
    tecnico_id = Column(Integer, ForeignKey("tecnicos.id"), nullable=False)
    ativo_id = Column(Integer, ForeignKey("ativos.id"), nullable=False)
    prioridade = Column(Integer, default=1)  # 1 = principal, 2 = backup, etc.
    janela_atendimento = Column(Text)  # JSON específico para este vínculo
    ativo = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    tecnico = relationship("Tecnico", back_populates="vinculos")
    ativo = relationship("Ativo", back_populates="vinculos")

class Chamado(Base):
    __tablename__ = "chamados"
    
    id = Column(Integer, primary_key=True, index=True)
    protocolo = Column(String(50), unique=True, nullable=False)
    condominio_id = Column(Integer, ForeignKey("condominios.id"), nullable=False)
    ativo_id = Column(Integer, ForeignKey("ativos.id"), nullable=False)
    tecnico_atual_id = Column(Integer, ForeignKey("tecnicos.id"))
    sindico_id = Column(Integer, ForeignKey("usuarios.id"))
    
    # Status e prioridade
    status = Column(Enum(StatusChamado), default=StatusChamado.NOVO)
    prioridade = Column(Enum(PrioridadeChamado), default=PrioridadeChamado.MEDIA)
    criticidade = Column(Enum(CriticidadeAtivo))
    
    # Dados do problema
    descricao = Column(Text, nullable=False)
    origem_qr_slug = Column(String(100))
    
    # Dados do morador (opcionais)
    morador_nome = Column(String(200))
    morador_unidade = Column(String(50))
    morador_email = Column(String(100))
    morador_whatsapp = Column(String(20))
    morador_consentimento = Column(Boolean, default=False)
    
    # Solução e fechamento
    solucao_descricao = Column(Text)
    pecas_trocadas = Column(Text)
    tempo_gasto_minutos = Column(Integer)
    custo_estimado = Column(Numeric(10, 2))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    iniciado_em = Column(DateTime(timezone=True))
    agendado_para = Column(DateTime(timezone=True))
    resolvido_em = Column(DateTime(timezone=True))
    fechado_em = Column(DateTime(timezone=True))
    
    # Relationships
    condominio = relationship("Condominio", back_populates="chamados")
    ativo = relationship("Ativo", back_populates="chamados")
    tecnico_atual = relationship("Tecnico", back_populates="chamados")
    sindico = relationship("Usuario")
    anexos = relationship("AnexoChamado", back_populates="chamado")
    comentarios = relationship("ComentarioChamado", back_populates="chamado")
    sla_registros = relationship("SLARegistro", back_populates="chamado")

class AnexoChamado(Base):
    __tablename__ = "anexos_chamado"
    
    id = Column(Integer, primary_key=True, index=True)
    chamado_id = Column(Integer, ForeignKey("chamados.id"), nullable=False)
    tipo = Column(Enum(TipoAnexo), nullable=False)
    nome_arquivo = Column(String(255), nullable=False)
    url_storage = Column(String(500), nullable=False)
    tamanho_bytes = Column(Integer)
    duracao_segundos = Column(Integer)  # Para áudio/vídeo
    hash_arquivo = Column(String(64))
    transcricao_texto = Column(Text)
    transcricao_confianca = Column(Numeric(3, 2))  # 0.00 a 1.00
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    chamado = relationship("Chamado", back_populates="anexos")

class ComentarioChamado(Base):
    __tablename__ = "comentarios_chamado"
    
    id = Column(Integer, primary_key=True, index=True)
    chamado_id = Column(Integer, ForeignKey("chamados.id"), nullable=False)
    autor_id = Column(Integer, ForeignKey("usuarios.id"))
    autor_tecnico_id = Column(Integer, ForeignKey("tecnicos.id"))
    autor_tipo = Column(String(20), nullable=False)  # 'sindico', 'tecnico', 'sistema'
    texto = Column(Text, nullable=False)
    interno = Column(Boolean, default=False)  # Se true, não visível para morador
    mencoes = Column(Text)  # JSON array de IDs mencionados
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    chamado = relationship("Chamado", back_populates="comentarios")
    autor_usuario = relationship("Usuario", foreign_keys=[autor_id])
    autor_tecnico = relationship("Tecnico", foreign_keys=[autor_tecnico_id])

class SLARegistro(Base):
    __tablename__ = "sla_registros"
    
    id = Column(Integer, primary_key=True, index=True)
    chamado_id = Column(Integer, ForeignKey("chamados.id"), nullable=False)
    tipo_sla = Column(String(50), nullable=False)  # 'resposta', 'resolucao'
    meta_minutos = Column(Integer, nullable=False)
    iniciou_em = Column(DateTime(timezone=True), nullable=False)
    pausado_em = Column(DateTime(timezone=True))
    retomado_em = Column(DateTime(timezone=True))
    cumpriu_em = Column(DateTime(timezone=True))
    violado_em = Column(DateTime(timezone=True))
    tempo_pausado_minutos = Column(Integer, default=0)
    motivo_pausa = Column(String(200))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    chamado = relationship("Chamado", back_populates="sla_registros")

class NotificacaoChamado(Base):
    __tablename__ = "notificacoes_chamado"
    
    id = Column(Integer, primary_key=True, index=True)
    chamado_id = Column(Integer, ForeignKey("chamados.id"), nullable=False)
    canal = Column(String(20), nullable=False)  # 'email', 'whatsapp', 'push'
    destinatario = Column(String(200), nullable=False)
    assunto = Column(String(200))
    mensagem = Column(Text, nullable=False)
    status = Column(String(20), default='pendente')  # 'pendente', 'enviado', 'erro'
    tentativas = Column(Integer, default=0)
    erro_detalhes = Column(Text)
    enviado_em = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

# Create all tables
def create_tables():
    Base.metadata.create_all(bind=engine)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

