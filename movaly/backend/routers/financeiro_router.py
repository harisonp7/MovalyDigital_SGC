from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, extract
from typing import List, Optional
from datetime import date, datetime, timedelta
from decimal import Decimal

from database import get_db, ContaBancaria, Transacao, Boleto, Contrato, OrcamentoAnual
from database import TipoTransacao, StatusPagamento, TipoBoleto, StatusBoleto, TipoContrato
from schemas import (
    ContaBancariaCreate, ContaBancariaUpdate, ContaBancariaResponse,
    TransacaoCreate, TransacaoUpdate, TransacaoResponse,
    BoletoCreate, BoletoUpdate, BoletoResponse,
    ContratoCreate, ContratoUpdate, ContratoResponse,
    OrcamentoAnualCreate, OrcamentoAnualUpdate, OrcamentoAnualResponse,
    RelatorioFinanceiroResponse, DashboardFinanceiroResponse
)
from auth import get_current_user

router = APIRouter(prefix="/financeiro", tags=["Financeiro"])

# ==================== CONTAS BANCÁRIAS ====================

@router.post("/contas-bancarias", response_model=ContaBancariaResponse)
async def criar_conta_bancaria(
    conta: ContaBancariaCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Criar nova conta bancária"""
    db_conta = ContaBancaria(**conta.dict())
    db.add(db_conta)
    db.commit()
    db.refresh(db_conta)
    return db_conta

@router.get("/contas-bancarias", response_model=List[ContaBancariaResponse])
async def listar_contas_bancarias(
    condominio_id: Optional[int] = None,
    ativa: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Listar contas bancárias com filtros"""
    query = db.query(ContaBancaria)
    
    if condominio_id:
        query = query.filter(ContaBancaria.condominio_id == condominio_id)
    if ativa is not None:
        query = query.filter(ContaBancaria.ativa == ativa)
    
    return query.offset(skip).limit(limit).all()

@router.get("/contas-bancarias/{conta_id}", response_model=ContaBancariaResponse)
async def obter_conta_bancaria(
    conta_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Obter conta bancária por ID"""
    conta = db.query(ContaBancaria).filter(ContaBancaria.id == conta_id).first()
    if not conta:
        raise HTTPException(status_code=404, detail="Conta bancária não encontrada")
    return conta

@router.put("/contas-bancarias/{conta_id}", response_model=ContaBancariaResponse)
async def atualizar_conta_bancaria(
    conta_id: int,
    conta_update: ContaBancariaUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Atualizar conta bancária"""
    conta = db.query(ContaBancaria).filter(ContaBancaria.id == conta_id).first()
    if not conta:
        raise HTTPException(status_code=404, detail="Conta bancária não encontrada")
    
    for field, value in conta_update.dict(exclude_unset=True).items():
        setattr(conta, field, value)
    
    db.commit()
    db.refresh(conta)
    return conta

# ==================== TRANSAÇÕES ====================

@router.post("/transacoes", response_model=TransacaoResponse)
async def criar_transacao(
    transacao: TransacaoCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Criar nova transação financeira"""
    transacao_data = transacao.dict()
    transacao_data["created_by"] = current_user.id
    
    db_transacao = Transacao(**transacao_data)
    db.add(db_transacao)
    db.commit()
    db.refresh(db_transacao)
    return db_transacao

@router.get("/transacoes", response_model=List[TransacaoResponse])
async def listar_transacoes(
    condominio_id: Optional[int] = None,
    tipo: Optional[TipoTransacao] = None,
    categoria: Optional[str] = None,
    status_pagamento: Optional[StatusPagamento] = None,
    data_inicio: Optional[date] = None,
    data_fim: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Listar transações com filtros"""
    query = db.query(Transacao)
    
    if condominio_id:
        query = query.filter(Transacao.condominio_id == condominio_id)
    if tipo:
        query = query.filter(Transacao.tipo == tipo)
    if categoria:
        query = query.filter(Transacao.categoria.ilike(f"%{categoria}%"))
    if status_pagamento:
        query = query.filter(Transacao.status_pagamento == status_pagamento)
    if data_inicio:
        query = query.filter(Transacao.data_transacao >= data_inicio)
    if data_fim:
        query = query.filter(Transacao.data_transacao <= data_fim)
    
    return query.order_by(Transacao.data_transacao.desc()).offset(skip).limit(limit).all()

@router.get("/transacoes/{transacao_id}", response_model=TransacaoResponse)
async def obter_transacao(
    transacao_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Obter transação por ID"""
    transacao = db.query(Transacao).filter(Transacao.id == transacao_id).first()
    if not transacao:
        raise HTTPException(status_code=404, detail="Transação não encontrada")
    return transacao

@router.put("/transacoes/{transacao_id}", response_model=TransacaoResponse)
async def atualizar_transacao(
    transacao_id: int,
    transacao_update: TransacaoUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Atualizar transação"""
    transacao = db.query(Transacao).filter(Transacao.id == transacao_id).first()
    if not transacao:
        raise HTTPException(status_code=404, detail="Transação não encontrada")
    
    for field, value in transacao_update.dict(exclude_unset=True).items():
        setattr(transacao, field, value)
    
    db.commit()
    db.refresh(transacao)
    return transacao

# ==================== BOLETOS ====================

@router.post("/boletos", response_model=BoletoResponse)
async def criar_boleto(
    boleto: BoletoCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Criar novo boleto"""
    boleto_data = boleto.dict()
    boleto_data["created_by"] = current_user.id
    
    # Gerar número único do boleto
    ultimo_boleto = db.query(Boleto).order_by(Boleto.id.desc()).first()
    numero_sequencial = (ultimo_boleto.id + 1) if ultimo_boleto else 1
    boleto_data["numero_boleto"] = f"BOL{numero_sequencial:08d}"
    
    db_boleto = Boleto(**boleto_data)
    db.add(db_boleto)
    db.commit()
    db.refresh(db_boleto)
    return db_boleto

@router.get("/boletos", response_model=List[BoletoResponse])
async def listar_boletos(
    condominio_id: Optional[int] = None,
    morador_id: Optional[int] = None,
    unidade_id: Optional[int] = None,
    tipo: Optional[TipoBoleto] = None,
    status: Optional[StatusBoleto] = None,
    vencimento_inicio: Optional[date] = None,
    vencimento_fim: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Listar boletos com filtros"""
    query = db.query(Boleto)
    
    if condominio_id:
        query = query.filter(Boleto.condominio_id == condominio_id)
    if morador_id:
        query = query.filter(Boleto.morador_id == morador_id)
    if unidade_id:
        query = query.filter(Boleto.unidade_id == unidade_id)
    if tipo:
        query = query.filter(Boleto.tipo == tipo)
    if status:
        query = query.filter(Boleto.status == status)
    if vencimento_inicio:
        query = query.filter(Boleto.data_vencimento >= vencimento_inicio)
    if vencimento_fim:
        query = query.filter(Boleto.data_vencimento <= vencimento_fim)
    
    return query.order_by(Boleto.data_vencimento.desc()).offset(skip).limit(limit).all()

@router.get("/boletos/{boleto_id}", response_model=BoletoResponse)
async def obter_boleto(
    boleto_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Obter boleto por ID"""
    boleto = db.query(Boleto).filter(Boleto.id == boleto_id).first()
    if not boleto:
        raise HTTPException(status_code=404, detail="Boleto não encontrado")
    return boleto

@router.put("/boletos/{boleto_id}", response_model=BoletoResponse)
async def atualizar_boleto(
    boleto_id: int,
    boleto_update: BoletoUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Atualizar boleto"""
    boleto = db.query(Boleto).filter(Boleto.id == boleto_id).first()
    if not boleto:
        raise HTTPException(status_code=404, detail="Boleto não encontrado")
    
    for field, value in boleto_update.dict(exclude_unset=True).items():
        setattr(boleto, field, value)
    
    db.commit()
    db.refresh(boleto)
    return boleto

@router.post("/boletos/{boleto_id}/marcar-pago")
async def marcar_boleto_pago(
    boleto_id: int,
    data_pagamento: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Marcar boleto como pago"""
    boleto = db.query(Boleto).filter(Boleto.id == boleto_id).first()
    if not boleto:
        raise HTTPException(status_code=404, detail="Boleto não encontrado")
    
    boleto.status = StatusBoleto.PAGO
    boleto.data_pagamento = data_pagamento or date.today()
    
    db.commit()
    return {"message": "Boleto marcado como pago"}

# ==================== CONTRATOS ====================

@router.post("/contratos", response_model=ContratoResponse)
async def criar_contrato(
    contrato: ContratoCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Criar novo contrato"""
    contrato_data = contrato.dict()
    contrato_data["created_by"] = current_user.id
    
    db_contrato = Contrato(**contrato_data)
    db.add(db_contrato)
    db.commit()
    db.refresh(db_contrato)
    return db_contrato

@router.get("/contratos", response_model=List[ContratoResponse])
async def listar_contratos(
    condominio_id: Optional[int] = None,
    tipo: Optional[TipoContrato] = None,
    ativo: Optional[bool] = None,
    fornecedor: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Listar contratos com filtros"""
    query = db.query(Contrato)
    
    if condominio_id:
        query = query.filter(Contrato.condominio_id == condominio_id)
    if tipo:
        query = query.filter(Contrato.tipo == tipo)
    if ativo is not None:
        query = query.filter(Contrato.ativo == ativo)
    if fornecedor:
        query = query.filter(Contrato.fornecedor.ilike(f"%{fornecedor}%"))
    
    return query.order_by(Contrato.data_inicio.desc()).offset(skip).limit(limit).all()

@router.get("/contratos/{contrato_id}", response_model=ContratoResponse)
async def obter_contrato(
    contrato_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Obter contrato por ID"""
    contrato = db.query(Contrato).filter(Contrato.id == contrato_id).first()
    if not contrato:
        raise HTTPException(status_code=404, detail="Contrato não encontrado")
    return contrato

@router.put("/contratos/{contrato_id}", response_model=ContratoResponse)
async def atualizar_contrato(
    contrato_id: int,
    contrato_update: ContratoUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Atualizar contrato"""
    contrato = db.query(Contrato).filter(Contrato.id == contrato_id).first()
    if not contrato:
        raise HTTPException(status_code=404, detail="Contrato não encontrado")
    
    for field, value in contrato_update.dict(exclude_unset=True).items():
        setattr(contrato, field, value)
    
    db.commit()
    db.refresh(contrato)
    return contrato

# ==================== ORÇAMENTOS ANUAIS ====================

@router.post("/orcamentos", response_model=OrcamentoAnualResponse)
async def criar_orcamento(
    orcamento: OrcamentoAnualCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Criar novo orçamento anual"""
    # Verificar se já existe orçamento para o ano
    orcamento_existente = db.query(OrcamentoAnual).filter(
        and_(
            OrcamentoAnual.condominio_id == orcamento.condominio_id,
            OrcamentoAnual.ano == orcamento.ano
        )
    ).first()
    
    if orcamento_existente:
        raise HTTPException(
            status_code=400, 
            detail=f"Já existe orçamento para o ano {orcamento.ano}"
        )
    
    orcamento_data = orcamento.dict()
    orcamento_data["created_by"] = current_user.id
    
    db_orcamento = OrcamentoAnual(**orcamento_data)
    db.add(db_orcamento)
    db.commit()
    db.refresh(db_orcamento)
    return db_orcamento

@router.get("/orcamentos", response_model=List[OrcamentoAnualResponse])
async def listar_orcamentos(
    condominio_id: Optional[int] = None,
    ano: Optional[int] = None,
    aprovado: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Listar orçamentos anuais com filtros"""
    query = db.query(OrcamentoAnual)
    
    if condominio_id:
        query = query.filter(OrcamentoAnual.condominio_id == condominio_id)
    if ano:
        query = query.filter(OrcamentoAnual.ano == ano)
    if aprovado is not None:
        query = query.filter(OrcamentoAnual.aprovado == aprovado)
    
    return query.order_by(OrcamentoAnual.ano.desc()).offset(skip).limit(limit).all()

# ==================== RELATÓRIOS E DASHBOARD ====================

@router.get("/dashboard/{condominio_id}", response_model=DashboardFinanceiroResponse)
async def dashboard_financeiro(
    condominio_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Dashboard financeiro do condomínio"""
    hoje = date.today()
    inicio_mes = hoje.replace(day=1)
    
    # Saldo total das contas
    saldo_total = db.query(func.sum(ContaBancaria.saldo_atual)).filter(
        and_(
            ContaBancaria.condominio_id == condominio_id,
            ContaBancaria.ativa == True
        )
    ).scalar() or 0
    
    # Receitas do mês
    receitas_mes = db.query(func.sum(Transacao.valor)).filter(
        and_(
            Transacao.condominio_id == condominio_id,
            Transacao.tipo == TipoTransacao.RECEITA,
            Transacao.data_transacao >= inicio_mes,
            Transacao.status_pagamento == StatusPagamento.PAGO
        )
    ).scalar() or 0
    
    # Despesas do mês
    despesas_mes = db.query(func.sum(Transacao.valor)).filter(
        and_(
            Transacao.condominio_id == condominio_id,
            Transacao.tipo == TipoTransacao.DESPESA,
            Transacao.data_transacao >= inicio_mes,
            Transacao.status_pagamento == StatusPagamento.PAGO
        )
    ).scalar() or 0
    
    # Boletos vencidos
    boletos_vencidos = db.query(func.count(Boleto.id)).filter(
        and_(
            Boleto.condominio_id == condominio_id,
            Boleto.data_vencimento < hoje,
            Boleto.status.in_([StatusBoleto.GERADO, StatusBoleto.ENVIADO])
        )
    ).scalar() or 0
    
    # Valor em atraso
    valor_atraso = db.query(func.sum(Boleto.valor)).filter(
        and_(
            Boleto.condominio_id == condominio_id,
            Boleto.data_vencimento < hoje,
            Boleto.status.in_([StatusBoleto.GERADO, StatusBoleto.ENVIADO])
        )
    ).scalar() or 0
    
    # Contratos ativos
    contratos_ativos = db.query(func.count(Contrato.id)).filter(
        and_(
            Contrato.condominio_id == condominio_id,
            Contrato.ativo == True
        )
    ).scalar() or 0
    
    return {
        "saldo_total": float(saldo_total),
        "receitas_mes": float(receitas_mes),
        "despesas_mes": float(despesas_mes),
        "resultado_mes": float(receitas_mes - despesas_mes),
        "boletos_vencidos": boletos_vencidos,
        "valor_atraso": float(valor_atraso),
        "contratos_ativos": contratos_ativos
    }

@router.get("/relatorio/{condominio_id}")
async def relatorio_financeiro(
    condominio_id: int,
    data_inicio: date,
    data_fim: date,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Relatório financeiro detalhado por período"""
    
    # Receitas por categoria
    receitas = db.query(
        Transacao.categoria,
        func.sum(Transacao.valor).label("total")
    ).filter(
        and_(
            Transacao.condominio_id == condominio_id,
            Transacao.tipo == TipoTransacao.RECEITA,
            Transacao.data_transacao >= data_inicio,
            Transacao.data_transacao <= data_fim,
            Transacao.status_pagamento == StatusPagamento.PAGO
        )
    ).group_by(Transacao.categoria).all()
    
    # Despesas por categoria
    despesas = db.query(
        Transacao.categoria,
        func.sum(Transacao.valor).label("total")
    ).filter(
        and_(
            Transacao.condominio_id == condominio_id,
            Transacao.tipo == TipoTransacao.DESPESA,
            Transacao.data_transacao >= data_inicio,
            Transacao.data_transacao <= data_fim,
            Transacao.status_pagamento == StatusPagamento.PAGO
        )
    ).group_by(Transacao.categoria).all()
    
    # Boletos por status
    boletos_status = db.query(
        Boleto.status,
        func.count(Boleto.id).label("quantidade"),
        func.sum(Boleto.valor).label("valor_total")
    ).filter(
        and_(
            Boleto.condominio_id == condominio_id,
            Boleto.data_vencimento >= data_inicio,
            Boleto.data_vencimento <= data_fim
        )
    ).group_by(Boleto.status).all()
    
    return {
        "periodo": {
            "inicio": data_inicio,
            "fim": data_fim
        },
        "receitas_por_categoria": [
            {"categoria": r.categoria, "valor": float(r.total)} 
            for r in receitas
        ],
        "despesas_por_categoria": [
            {"categoria": d.categoria, "valor": float(d.total)} 
            for d in despesas
        ],
        "boletos_por_status": [
            {
                "status": b.status.value,
                "quantidade": b.quantidade,
                "valor_total": float(b.valor_total or 0)
            }
            for b in boletos_status
        ],
        "total_receitas": sum(float(r.total) for r in receitas),
        "total_despesas": sum(float(d.total) for d in despesas)
    }

