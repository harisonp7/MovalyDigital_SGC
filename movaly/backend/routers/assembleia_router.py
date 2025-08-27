from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from datetime import datetime, timedelta
import json
import uuid

from database import get_db, Assembleia, PautaAssembleia, OpcaoVoto, Votacao, Voto, PresencaAssembleia, Procuracao, Morador, Condominio, Usuario
from database import AssembleiaStatus, VotacaoStatus, ProcuracaoStatus, PautaTipo
from schemas import (
    AssembleiaCreate, AssembleiaResponse, AssembleiaListResponse,
    PautaAssembleiaCreate, PautaAssembleiaResponse, PautaListResponse,
    VotacaoCreate, VotacaoResponse, VotoCreate, VotoResponse,
    PresencaAssembleiaCreate, PresencaAssembleiaResponse,
    ProcuracaoCreate, ProcuracaoResponse, ProcuracaoListResponse,
    ResultadoPauta, ResultadoVotacao, AtaAssembleia
)
from auth import get_current_user

router = APIRouter(prefix="/assembleias", tags=["assembleias"])

# CRUD Assembleias
@router.post("/", response_model=AssembleiaResponse)
def criar_assembleia(
    assembleia: AssembleiaCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Criar nova assembleia"""
    # Verificar se o condomínio existe e se o usuário tem permissão
    condominio = db.query(Condominio).filter(Condominio.id == assembleia.condominio_id).first()
    if not condominio:
        raise HTTPException(status_code=404, detail="Condomínio não encontrado")
    
    if current_user.perfil.value not in ["admin_pai", "admin_filho"] or \
       (current_user.perfil.value == "admin_filho" and condominio.admin_filho_id != current_user.id):
        raise HTTPException(status_code=403, detail="Sem permissão para criar assembleia neste condomínio")
    
    # Gerar link público único
    link_publico = f"assembleia-{uuid.uuid4().hex[:8]}"
    
    db_assembleia = Assembleia(
        **assembleia.dict(),
        link_publico=link_publico
    )
    
    db.add(db_assembleia)
    db.commit()
    db.refresh(db_assembleia)
    
    return db_assembleia

@router.get("/", response_model=AssembleiaListResponse)
def listar_assembleias(
    condominio_id: Optional[int] = None,
    status: Optional[AssembleiaStatus] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Listar assembleias"""
    query = db.query(Assembleia)
    
    # Filtrar por condomínio se especificado
    if condominio_id:
        query = query.filter(Assembleia.condominio_id == condominio_id)
    
    # Filtrar por status se especificado
    if status:
        query = query.filter(Assembleia.status == status)
    
    # Se usuário é admin_filho, só pode ver assembleias dos seus condomínios
    if current_user.perfil.value == "admin_filho":
        query = query.join(Condominio).filter(Condominio.admin_filho_id == current_user.id)
    
    total = query.count()
    assembleias = query.offset(skip).limit(limit).all()
    
    return AssembleiaListResponse(assembleias=assembleias, total=total)

@router.get("/{assembleia_id}", response_model=AssembleiaResponse)
def obter_assembleia(
    assembleia_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter detalhes de uma assembleia"""
    assembleia = db.query(Assembleia).filter(Assembleia.id == assembleia_id).first()
    if not assembleia:
        raise HTTPException(status_code=404, detail="Assembleia não encontrada")
    
    return assembleia

@router.put("/{assembleia_id}/iniciar")
def iniciar_assembleia(
    assembleia_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Iniciar assembleia"""
    assembleia = db.query(Assembleia).filter(Assembleia.id == assembleia_id).first()
    if not assembleia:
        raise HTTPException(status_code=404, detail="Assembleia não encontrada")
    
    if assembleia.status != AssembleiaStatus.AGENDADA:
        raise HTTPException(status_code=400, detail="Assembleia não pode ser iniciada")
    
    assembleia.status = AssembleiaStatus.EM_ANDAMENTO
    assembleia.data_inicio = datetime.utcnow()
    
    db.commit()
    db.refresh(assembleia)
    
    return {"message": "Assembleia iniciada com sucesso", "assembleia": assembleia}

@router.put("/{assembleia_id}/finalizar")
def finalizar_assembleia(
    assembleia_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Finalizar assembleia"""
    assembleia = db.query(Assembleia).filter(Assembleia.id == assembleia_id).first()
    if not assembleia:
        raise HTTPException(status_code=404, detail="Assembleia não encontrada")
    
    if assembleia.status != AssembleiaStatus.EM_ANDAMENTO:
        raise HTTPException(status_code=400, detail="Assembleia não está em andamento")
    
    # Fechar todas as votações abertas
    votacoes_abertas = db.query(Votacao).join(PautaAssembleia).filter(
        PautaAssembleia.assembleia_id == assembleia_id,
        Votacao.status == VotacaoStatus.ABERTA
    ).all()
    
    for votacao in votacoes_abertas:
        votacao.status = VotacaoStatus.FECHADA
        votacao.data_fechamento = datetime.utcnow()
    
    assembleia.status = AssembleiaStatus.FINALIZADA
    assembleia.data_fim = datetime.utcnow()
    
    db.commit()
    db.refresh(assembleia)
    
    return {"message": "Assembleia finalizada com sucesso", "assembleia": assembleia}

# CRUD Pautas
@router.post("/{assembleia_id}/pautas", response_model=PautaAssembleiaResponse)
def criar_pauta(
    assembleia_id: int,
    pauta: PautaAssembleiaCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Criar nova pauta para assembleia"""
    assembleia = db.query(Assembleia).filter(Assembleia.id == assembleia_id).first()
    if not assembleia:
        raise HTTPException(status_code=404, detail="Assembleia não encontrada")
    
    if assembleia.status != AssembleiaStatus.AGENDADA:
        raise HTTPException(status_code=400, detail="Não é possível adicionar pautas a assembleia em andamento")
    
    # Criar pauta
    db_pauta = PautaAssembleia(
        assembleia_id=assembleia_id,
        ordem=pauta.ordem,
        titulo=pauta.titulo,
        descricao=pauta.descricao,
        tipo=pauta.tipo,
        requer_fracao_ideal=pauta.requer_fracao_ideal,
        anexos=pauta.anexos
    )
    
    db.add(db_pauta)
    db.commit()
    db.refresh(db_pauta)
    
    # Criar opções de voto se necessário
    if pauta.opcoes_voto and pauta.tipo in [PautaTipo.VOTACAO_SIMPLES, PautaTipo.VOTACAO_MULTIPLA, PautaTipo.ORCAMENTO]:
        for opcao in pauta.opcoes_voto:
            db_opcao = OpcaoVoto(
                pauta_id=db_pauta.id,
                ordem=opcao.ordem,
                texto=opcao.texto
            )
            db.add(db_opcao)
        
        db.commit()
    
    # Recarregar com opções
    db.refresh(db_pauta)
    return db_pauta

@router.get("/{assembleia_id}/pautas", response_model=PautaListResponse)
def listar_pautas(
    assembleia_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Listar pautas de uma assembleia"""
    pautas = db.query(PautaAssembleia).filter(
        PautaAssembleia.assembleia_id == assembleia_id
    ).order_by(PautaAssembleia.ordem).all()
    
    return PautaListResponse(pautas=pautas, total=len(pautas))

# Sistema de Votação
@router.post("/pautas/{pauta_id}/iniciar-votacao", response_model=VotacaoResponse)
def iniciar_votacao(
    pauta_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Iniciar votação de uma pauta"""
    pauta = db.query(PautaAssembleia).filter(PautaAssembleia.id == pauta_id).first()
    if not pauta:
        raise HTTPException(status_code=404, detail="Pauta não encontrada")
    
    # Verificar se assembleia está em andamento
    assembleia = db.query(Assembleia).filter(Assembleia.id == pauta.assembleia_id).first()
    if assembleia.status != AssembleiaStatus.EM_ANDAMENTO:
        raise HTTPException(status_code=400, detail="Assembleia não está em andamento")
    
    # Verificar se já existe votação para esta pauta
    votacao_existente = db.query(Votacao).filter(Votacao.pauta_id == pauta_id).first()
    if votacao_existente:
        raise HTTPException(status_code=400, detail="Votação já existe para esta pauta")
    
    # Criar votação
    db_votacao = Votacao(
        pauta_id=pauta_id,
        status=VotacaoStatus.ABERTA,
        data_abertura=datetime.utcnow()
    )
    
    db.add(db_votacao)
    db.commit()
    db.refresh(db_votacao)
    
    return db_votacao

@router.post("/votacoes/{votacao_id}/votar", response_model=VotoResponse)
def registrar_voto(
    votacao_id: int,
    voto: VotoCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Registrar voto em uma votação"""
    votacao = db.query(Votacao).filter(Votacao.id == votacao_id).first()
    if not votacao:
        raise HTTPException(status_code=404, detail="Votação não encontrada")
    
    if votacao.status != VotacaoStatus.ABERTA:
        raise HTTPException(status_code=400, detail="Votação não está aberta")
    
    # Verificar se morador já votou
    voto_existente = db.query(Voto).filter(
        Voto.votacao_id == votacao_id,
        Voto.morador_id == voto.morador_id
    ).first()
    
    if voto_existente:
        raise HTTPException(status_code=400, detail="Morador já votou nesta pauta")
    
    # Verificar se opção existe
    opcao = db.query(OpcaoVoto).filter(OpcaoVoto.id == voto.opcao_id).first()
    if not opcao:
        raise HTTPException(status_code=404, detail="Opção de voto não encontrada")
    
    # Obter fração ideal do morador
    morador = db.query(Morador).filter(Morador.id == voto.morador_id).first()
    if not morador:
        raise HTTPException(status_code=404, detail="Morador não encontrado")
    
    # Se requer fração ideal, usar da unidade
    fracao_ideal = voto.fracao_ideal
    pauta = db.query(PautaAssembleia).filter(PautaAssembleia.id == opcao.pauta_id).first()
    if pauta.requer_fracao_ideal and morador.unidade:
        fracao_ideal = float(morador.unidade.fracao_ideal or 1.0)
    
    # Criar voto
    db_voto = Voto(
        votacao_id=votacao_id,
        morador_id=voto.morador_id,
        opcao_id=voto.opcao_id,
        fracao_ideal=fracao_ideal,
        via_procuracao=voto.via_procuracao,
        procurador_id=voto.procurador_id
    )
    
    db.add(db_voto)
    
    # Atualizar totais da votação
    votacao.total_votos += 1
    votacao.total_fracao_ideal += fracao_ideal
    
    db.commit()
    db.refresh(db_voto)
    
    return db_voto

@router.put("/votacoes/{votacao_id}/fechar")
def fechar_votacao(
    votacao_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Fechar votação"""
    votacao = db.query(Votacao).filter(Votacao.id == votacao_id).first()
    if not votacao:
        raise HTTPException(status_code=404, detail="Votação não encontrada")
    
    if votacao.status != VotacaoStatus.ABERTA:
        raise HTTPException(status_code=400, detail="Votação não está aberta")
    
    votacao.status = VotacaoStatus.FECHADA
    votacao.data_fechamento = datetime.utcnow()
    
    db.commit()
    db.refresh(votacao)
    
    return {"message": "Votação fechada com sucesso", "votacao": votacao}

@router.get("/votacoes/{votacao_id}/resultados", response_model=ResultadoPauta)
def obter_resultados_votacao(
    votacao_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter resultados de uma votação"""
    votacao = db.query(Votacao).filter(Votacao.id == votacao_id).first()
    if not votacao:
        raise HTTPException(status_code=404, detail="Votação não encontrada")
    
    pauta = db.query(PautaAssembleia).filter(PautaAssembleia.id == votacao.pauta_id).first()
    
    # Obter resultados por opção
    resultados = []
    opcoes = db.query(OpcaoVoto).filter(OpcaoVoto.pauta_id == pauta.id).all()
    
    for opcao in opcoes:
        votos_opcao = db.query(Voto).filter(
            Voto.votacao_id == votacao_id,
            Voto.opcao_id == opcao.id
        ).all()
        
        total_votos = len(votos_opcao)
        total_fracao = sum(voto.fracao_ideal for voto in votos_opcao)
        
        percentual_votos = (total_votos / votacao.total_votos * 100) if votacao.total_votos > 0 else 0
        percentual_fracao = (total_fracao / votacao.total_fracao_ideal * 100) if votacao.total_fracao_ideal > 0 else 0
        
        resultados.append(ResultadoVotacao(
            opcao_id=opcao.id,
            opcao_texto=opcao.texto,
            total_votos=total_votos,
            total_fracao_ideal=total_fracao,
            percentual_votos=percentual_votos,
            percentual_fracao=percentual_fracao
        ))
    
    return ResultadoPauta(
        pauta_id=pauta.id,
        pauta_titulo=pauta.titulo,
        total_participantes=votacao.total_votos,
        resultados=resultados
    )

# Sistema de Presença
@router.post("/{assembleia_id}/checkin", response_model=PresencaAssembleiaResponse)
def registrar_presenca(
    assembleia_id: int,
    presenca: PresencaAssembleiaCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Registrar presença em assembleia"""
    assembleia = db.query(Assembleia).filter(Assembleia.id == assembleia_id).first()
    if not assembleia:
        raise HTTPException(status_code=404, detail="Assembleia não encontrada")
    
    # Verificar se já fez check-in
    presenca_existente = db.query(PresencaAssembleia).filter(
        PresencaAssembleia.assembleia_id == assembleia_id,
        PresencaAssembleia.morador_id == presenca.morador_id
    ).first()
    
    if presenca_existente:
        raise HTTPException(status_code=400, detail="Morador já fez check-in")
    
    db_presenca = PresencaAssembleia(
        assembleia_id=assembleia_id,
        morador_id=presenca.morador_id,
        presente=presenca.presente,
        via_procuracao=presenca.via_procuracao,
        procurador_id=presenca.procurador_id
    )
    
    db.add(db_presenca)
    
    # Atualizar quórum da assembleia
    total_presentes = db.query(PresencaAssembleia).filter(
        PresencaAssembleia.assembleia_id == assembleia_id,
        PresencaAssembleia.presente == True
    ).count() + 1
    
    total_moradores = db.query(Morador).join(Morador.unidade).filter(
        Morador.unidade.has(condominio_id=assembleia.condominio_id)
    ).count()
    
    assembleia.quorum_atual = (total_presentes / total_moradores * 100) if total_moradores > 0 else 0
    
    db.commit()
    db.refresh(db_presenca)
    
    return db_presenca

# Sistema de Procurações
@router.post("/{assembleia_id}/procuracoes", response_model=ProcuracaoResponse)
def criar_procuracao(
    assembleia_id: int,
    procuracao: ProcuracaoCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Criar procuração para assembleia"""
    assembleia = db.query(Assembleia).filter(Assembleia.id == assembleia_id).first()
    if not assembleia:
        raise HTTPException(status_code=404, detail="Assembleia não encontrada")
    
    # Verificar se outorgante e procurador existem
    outorgante = db.query(Morador).filter(Morador.id == procuracao.outorgante_id).first()
    procurador = db.query(Morador).filter(Morador.id == procuracao.procurador_id).first()
    
    if not outorgante or not procurador:
        raise HTTPException(status_code=404, detail="Morador não encontrado")
    
    if outorgante.id == procurador.id:
        raise HTTPException(status_code=400, detail="Outorgante e procurador não podem ser a mesma pessoa")
    
    # Verificar se já existe procuração
    procuracao_existente = db.query(Procuracao).filter(
        Procuracao.assembleia_id == assembleia_id,
        Procuracao.outorgante_id == procuracao.outorgante_id
    ).first()
    
    if procuracao_existente:
        raise HTTPException(status_code=400, detail="Já existe procuração para este outorgante")
    
    db_procuracao = Procuracao(
        assembleia_id=assembleia_id,
        outorgante_id=procuracao.outorgante_id,
        procurador_id=procuracao.procurador_id,
        pautas_permitidas=procuracao.pautas_permitidas,
        data_validade=procuracao.data_validade,
        documento_url=procuracao.documento_url
    )
    
    db.add(db_procuracao)
    db.commit()
    db.refresh(db_procuracao)
    
    return db_procuracao

@router.get("/{assembleia_id}/procuracoes", response_model=ProcuracaoListResponse)
def listar_procuracoes(
    assembleia_id: int,
    status: Optional[ProcuracaoStatus] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Listar procurações de uma assembleia"""
    query = db.query(Procuracao).filter(Procuracao.assembleia_id == assembleia_id)
    
    if status:
        query = query.filter(Procuracao.status == status)
    
    procuracoes = query.all()
    
    return ProcuracaoListResponse(procuracoes=procuracoes, total=len(procuracoes))

@router.put("/procuracoes/{procuracao_id}/aprovar")
def aprovar_procuracao(
    procuracao_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Aprovar procuração"""
    procuracao = db.query(Procuracao).filter(Procuracao.id == procuracao_id).first()
    if not procuracao:
        raise HTTPException(status_code=404, detail="Procuração não encontrada")
    
    if procuracao.status != ProcuracaoStatus.PENDENTE:
        raise HTTPException(status_code=400, detail="Procuração não está pendente")
    
    procuracao.status = ProcuracaoStatus.APROVADA
    procuracao.aprovada_por = current_user.id
    procuracao.data_aprovacao = datetime.utcnow()
    
    db.commit()
    db.refresh(procuracao)
    
    return {"message": "Procuração aprovada com sucesso", "procuracao": procuracao}

@router.put("/procuracoes/{procuracao_id}/rejeitar")
def rejeitar_procuracao(
    procuracao_id: int,
    motivo: str,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Rejeitar procuração"""
    procuracao = db.query(Procuracao).filter(Procuracao.id == procuracao_id).first()
    if not procuracao:
        raise HTTPException(status_code=404, detail="Procuração não encontrada")
    
    if procuracao.status != ProcuracaoStatus.PENDENTE:
        raise HTTPException(status_code=400, detail="Procuração não está pendente")
    
    procuracao.status = ProcuracaoStatus.REJEITADA
    procuracao.motivo_rejeicao = motivo
    procuracao.aprovada_por = current_user.id
    procuracao.data_aprovacao = datetime.utcnow()
    
    db.commit()
    db.refresh(procuracao)
    
    return {"message": "Procuração rejeitada com sucesso", "procuracao": procuracao}

# Relatórios e Ata
@router.get("/{assembleia_id}/ata", response_model=AtaAssembleia)
def gerar_ata_assembleia(
    assembleia_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Gerar ata da assembleia"""
    assembleia = db.query(Assembleia).filter(Assembleia.id == assembleia_id).first()
    if not assembleia:
        raise HTTPException(status_code=404, detail="Assembleia não encontrada")
    
    if assembleia.status != AssembleiaStatus.FINALIZADA:
        raise HTTPException(status_code=400, detail="Assembleia não foi finalizada")
    
    # Obter total de presentes
    total_presentes = db.query(PresencaAssembleia).filter(
        PresencaAssembleia.assembleia_id == assembleia_id,
        PresencaAssembleia.presente == True
    ).count()
    
    # Obter resultados de todas as pautas votadas
    pautas_votadas = []
    pautas = db.query(PautaAssembleia).filter(
        PautaAssembleia.assembleia_id == assembleia_id
    ).order_by(PautaAssembleia.ordem).all()
    
    for pauta in pautas:
        if pauta.tipo in [PautaTipo.VOTACAO_SIMPLES, PautaTipo.VOTACAO_MULTIPLA, PautaTipo.ORCAMENTO]:
            votacao = db.query(Votacao).filter(Votacao.pauta_id == pauta.id).first()
            if votacao:
                resultado_pauta = obter_resultados_votacao(votacao.id, db, current_user)
                pautas_votadas.append(resultado_pauta)
    
    # Marcar ata como gerada
    assembleia.ata_gerada = True
    db.commit()
    
    return AtaAssembleia(
        assembleia_id=assembleia.id,
        titulo=assembleia.titulo,
        data_realizacao=assembleia.data_inicio or assembleia.data_agendamento,
        quorum_presente=assembleia.quorum_atual,
        total_presentes=total_presentes,
        pautas_votadas=pautas_votadas,
        observacoes=assembleia.observacoes
    )

# Link público
@router.get("/publico/{link_publico}")
def visualizar_assembleia_publica(
    link_publico: str,
    db: Session = Depends(get_db)
):
    """Visualizar assembleia via link público"""
    assembleia = db.query(Assembleia).filter(Assembleia.link_publico == link_publico).first()
    if not assembleia:
        raise HTTPException(status_code=404, detail="Assembleia não encontrada")
    
    # Obter pautas
    pautas = db.query(PautaAssembleia).filter(
        PautaAssembleia.assembleia_id == assembleia.id
    ).order_by(PautaAssembleia.ordem).all()
    
    # Obter presentes
    presentes = db.query(PresencaAssembleia).filter(
        PresencaAssembleia.assembleia_id == assembleia.id,
        PresencaAssembleia.presente == True
    ).count()
    
    return {
        "assembleia": assembleia,
        "pautas": pautas,
        "total_presentes": presentes,
        "status": assembleia.status.value
    }

