from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from database import (
    UserRole, UserStatus, SorteioStatus, SorteioTipo, AssembleiaStatus, 
    AssembleiaTipo, PautaTipo, VotacaoStatus, ProcuracaoStatus,
    TipoMorador, StatusUnidade, TipoAreaComum
)

# Base schemas
class UserBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=255)
    email: EmailStr
    telefone: Optional[str] = None

class UserCreate(UserBase):
    senha: str = Field(..., min_length=6)
    perfil: UserRole

class UserResponse(UserBase):
    id: int
    perfil: UserRole
    status: UserStatus
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: EmailStr
    senha: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

# Condominio schemas
class CondominioBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=255)
    endereco: Optional[str] = None
    cep: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = None
    cnpj: Optional[str] = None
    telefone: Optional[str] = None
    email: Optional[EmailStr] = None
    total_unidades: Optional[int] = 0
    total_vagas: Optional[int] = 0
    observacoes: Optional[str] = None

class CondominioCreate(CondominioBase):
    admin_filho_id: int

class CondominioUpdate(BaseModel):
    nome: Optional[str] = None
    endereco: Optional[str] = None
    cep: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = None
    cnpj: Optional[str] = None
    telefone: Optional[str] = None
    email: Optional[EmailStr] = None
    total_unidades: Optional[int] = None
    total_vagas: Optional[int] = None
    ativo: Optional[bool] = None
    observacoes: Optional[str] = None

class CondominioResponse(CondominioBase):
    id: int
    admin_filho_id: int
    ativo: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Unidade schemas
class UnidadeBase(BaseModel):
    torre: Optional[str] = None
    andar: Optional[str] = None
    numero_apartamento: str = Field(..., min_length=1, max_length=20)
    fracao_ideal: Optional[float] = None
    area_privativa: Optional[float] = None
    quartos: Optional[int] = None
    banheiros: Optional[int] = None
    vagas_garagem: Optional[int] = 0
    valor_iptu: Optional[float] = None
    observacoes: Optional[str] = None

class UnidadeCreate(UnidadeBase):
    condominio_id: int

class UnidadeUpdate(BaseModel):
    torre: Optional[str] = None
    andar: Optional[str] = None
    numero_apartamento: Optional[str] = None
    fracao_ideal: Optional[float] = None
    area_privativa: Optional[float] = None
    quartos: Optional[int] = None
    banheiros: Optional[int] = None
    vagas_garagem: Optional[int] = None
    status: Optional[StatusUnidade] = None
    valor_iptu: Optional[float] = None
    observacoes: Optional[str] = None

class UnidadeResponse(UnidadeBase):
    id: int
    condominio_id: int
    status: StatusUnidade
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Morador schemas
class MoradorBase(BaseModel):
    nome_completo: str = Field(..., min_length=2, max_length=255)
    cpf: Optional[str] = None
    rg: Optional[str] = None
    data_nascimento: Optional[datetime] = None
    email: Optional[EmailStr] = None
    telefone: Optional[str] = None
    telefone_whatsapp: Optional[str] = None
    tipo_morador: Optional[TipoMorador] = TipoMorador.PROPRIETARIO
    data_inicio_moradia: Optional[datetime] = None
    data_fim_moradia: Optional[datetime] = None
    elegivel_sorteio: Optional[bool] = True
    vagas_permitidas: Optional[int] = 1
    observacoes: Optional[str] = None

class MoradorCreate(MoradorBase):
    unidade_id: int

class MoradorUpdate(BaseModel):
    nome_completo: Optional[str] = None
    cpf: Optional[str] = None
    rg: Optional[str] = None
    data_nascimento: Optional[datetime] = None
    email: Optional[EmailStr] = None
    telefone: Optional[str] = None
    telefone_whatsapp: Optional[str] = None
    tipo_morador: Optional[TipoMorador] = None
    data_inicio_moradia: Optional[datetime] = None
    data_fim_moradia: Optional[datetime] = None
    elegivel_sorteio: Optional[bool] = None
    vagas_permitidas: Optional[int] = None
    status: Optional[UserStatus] = None
    observacoes: Optional[str] = None

class MoradorResponse(MoradorBase):
    id: int
    unidade_id: int
    usuario_id: Optional[int] = None
    status: UserStatus
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Area Comum schemas
class AreaComumBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=255)
    tipo: Optional[TipoAreaComum] = TipoAreaComum.OUTRO
    descricao: Optional[str] = None
    capacidade_maxima: Optional[int] = None
    taxa_uso: Optional[float] = 0
    modo_reserva: Optional[str] = "direta"
    horario_funcionamento: Optional[str] = None
    regras_uso: Optional[str] = None

class AreaComumCreate(AreaComumBase):
    condominio_id: int

class AreaComumUpdate(BaseModel):
    nome: Optional[str] = None
    tipo: Optional[TipoAreaComum] = None
    descricao: Optional[str] = None
    capacidade_maxima: Optional[int] = None
    taxa_uso: Optional[float] = None
    modo_reserva: Optional[str] = None
    horario_funcionamento: Optional[str] = None
    regras_uso: Optional[str] = None
    ativo: Optional[bool] = None

class AreaComumResponse(AreaComumBase):
    id: int
    condominio_id: int
    ativo: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Unidade schemas
class UnidadeBase(BaseModel):
    torre: Optional[str] = None
    numero_apartamento: str = Field(..., min_length=1, max_length=20)
    fracao_ideal: Optional[float] = None

class UnidadeCreate(UnidadeBase):
    condominio_id: int

class UnidadeResponse(UnidadeBase):
    id: int
    condominio_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Morador schemas
class MoradorBase(BaseModel):
    nome_completo: str = Field(..., min_length=2, max_length=255)
    email: Optional[EmailStr] = None
    telefone_whatsapp: Optional[str] = None
    elegivel_sorteio: bool = True
    vagas_permitidas: int = Field(default=1, ge=0, le=10)

class MoradorCreate(MoradorBase):
    unidade_id: int

class MoradorResponse(MoradorBase):
    id: int
    unidade_id: int
    status: UserStatus
    created_at: datetime
    
    class Config:
        from_attributes = True

# Vaga schemas
class VagaBase(BaseModel):
    identificador_vaga: str = Field(..., min_length=1, max_length=50)
    tipo_vaga: str = Field(default="garagem", max_length=50)
    descricao: Optional[str] = None

class VagaCreate(VagaBase):
    condominio_id: int
    prioridade_id: Optional[int] = None

class VagaResponse(VagaBase):
    id: int
    condominio_id: int
    prioridade_id: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Sorteio schemas
class SorteioBase(BaseModel):
    titulo: str = Field(..., min_length=2, max_length=255)
    tipo_sorteio: SorteioTipo
    data_agendamento: Optional[datetime] = None

class SorteioCreate(SorteioBase):
    condominio_id: int

class SorteioResponse(SorteioBase):
    id: int
    condominio_id: int
    status: SorteioStatus
    link_publico: Optional[str] = None
    video_gravacao_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Area Comum schemas
class AreaComumBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=255)
    descricao: Optional[str] = None
    capacidade_maxima: Optional[int] = None
    taxa_uso: Optional[float] = Field(default=0, ge=0)
    modo_reserva: str = Field(default="direta", pattern="^(direta|sorteio)$")

class AreaComumCreate(AreaComumBase):
    condominio_id: int

class AreaComumResponse(AreaComumBase):
    id: int
    condominio_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Reserva schemas
class ReservaAreaComumBase(BaseModel):
    data_reserva: datetime
    observacoes: Optional[str] = None

class ReservaAreaComumCreate(ReservaAreaComumBase):
    area_id: int
    morador_id: int

class ReservaAreaComumResponse(ReservaAreaComumBase):
    id: int
    area_id: int
    morador_id: int
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Dashboard schemas
class DashboardStats(BaseModel):
    total_condominios: int
    total_moradores: int
    total_vagas: int
    sorteios_ativos: int
    reservas_mes: int

# Response schemas for lists
class CondominioListResponse(BaseModel):
    condominios: List[CondominioResponse]
    total: int

class MoradorListResponse(BaseModel):
    moradores: List[MoradorResponse]
    total: int

class VagaListResponse(BaseModel):
    vagas: List[VagaResponse]
    total: int

class SorteioListResponse(BaseModel):
    sorteios: List[SorteioResponse]
    total: int


# Assembleia schemas
class AssembleiaBase(BaseModel):
    titulo: str = Field(..., min_length=2, max_length=255)
    tipo: AssembleiaTipo
    data_agendamento: datetime
    quorum_minimo: Optional[float] = Field(default=50.0, ge=0, le=100)
    local: Optional[str] = None
    observacoes: Optional[str] = None

class AssembleiaCreate(AssembleiaBase):
    condominio_id: int

class AssembleiaResponse(AssembleiaBase):
    id: int
    condominio_id: int
    status: AssembleiaStatus
    data_inicio: Optional[datetime] = None
    data_fim: Optional[datetime] = None
    link_publico: Optional[str] = None
    quorum_atual: Optional[float] = 0.0
    ata_gerada: bool = False
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Pauta schemas
class OpcaoVotoBase(BaseModel):
    ordem: int
    texto: str = Field(..., min_length=1, max_length=255)

class OpcaoVotoCreate(OpcaoVotoBase):
    pass

class OpcaoVotoResponse(OpcaoVotoBase):
    id: int
    pauta_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class PautaAssembleiaBase(BaseModel):
    ordem: int
    titulo: str = Field(..., min_length=2, max_length=255)
    descricao: Optional[str] = None
    tipo: PautaTipo
    requer_fracao_ideal: bool = False
    anexos: Optional[str] = None

class PautaAssembleiaCreate(PautaAssembleiaBase):
    assembleia_id: int
    opcoes_voto: Optional[List[OpcaoVotoCreate]] = []

class PautaAssembleiaResponse(PautaAssembleiaBase):
    id: int
    assembleia_id: int
    created_at: datetime
    opcoes_voto: List[OpcaoVotoResponse] = []
    
    class Config:
        from_attributes = True

# Votacao schemas
class VotacaoBase(BaseModel):
    pass

class VotacaoCreate(VotacaoBase):
    pauta_id: int

class VotacaoResponse(VotacaoBase):
    id: int
    pauta_id: int
    status: VotacaoStatus
    data_abertura: Optional[datetime] = None
    data_fechamento: Optional[datetime] = None
    total_votos: int = 0
    total_fracao_ideal: Optional[float] = 0
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Voto schemas
class VotoBase(BaseModel):
    opcao_id: int

class VotoCreate(VotoBase):
    votacao_id: int
    morador_id: int
    fracao_ideal: Optional[float] = 1.0
    via_procuracao: bool = False
    procurador_id: Optional[int] = None

class VotoResponse(VotoBase):
    id: int
    votacao_id: int
    morador_id: int
    fracao_ideal: float
    via_procuracao: bool
    procurador_id: Optional[int] = None
    timestamp: datetime
    
    class Config:
        from_attributes = True

# Presenca schemas
class PresencaAssembleiaBase(BaseModel):
    presente: bool = True
    via_procuracao: bool = False
    procurador_id: Optional[int] = None

class PresencaAssembleiaCreate(PresencaAssembleiaBase):
    assembleia_id: int
    morador_id: int

class PresencaAssembleiaResponse(PresencaAssembleiaBase):
    id: int
    assembleia_id: int
    morador_id: int
    data_checkin: datetime
    
    class Config:
        from_attributes = True

# Procuracao schemas
class ProcuracaoBase(BaseModel):
    pautas_permitidas: Optional[str] = None  # JSON string
    data_validade: Optional[datetime] = None
    documento_url: Optional[str] = None

class ProcuracaoCreate(ProcuracaoBase):
    assembleia_id: int
    outorgante_id: int
    procurador_id: int

class ProcuracaoResponse(ProcuracaoBase):
    id: int
    assembleia_id: int
    outorgante_id: int
    procurador_id: int
    status: ProcuracaoStatus
    motivo_rejeicao: Optional[str] = None
    aprovada_por: Optional[int] = None
    data_aprovacao: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Response schemas for lists
class AssembleiaListResponse(BaseModel):
    assembleias: List[AssembleiaResponse]
    total: int

class PautaListResponse(BaseModel):
    pautas: List[PautaAssembleiaResponse]
    total: int

class ProcuracaoListResponse(BaseModel):
    procuracoes: List[ProcuracaoResponse]
    total: int

# Resultado de votacao
class ResultadoVotacao(BaseModel):
    opcao_id: int
    opcao_texto: str
    total_votos: int
    total_fracao_ideal: float
    percentual_votos: float
    percentual_fracao: float

class ResultadoPauta(BaseModel):
    pauta_id: int
    pauta_titulo: str
    total_participantes: int
    resultados: List[ResultadoVotacao]

# Ata de assembleia
class AtaAssembleia(BaseModel):
    assembleia_id: int
    titulo: str
    data_realizacao: datetime
    quorum_presente: float
    total_presentes: int
    pautas_votadas: List[ResultadoPauta]
    observacoes: Optional[str] = None

