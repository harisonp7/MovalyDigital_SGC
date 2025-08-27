import React, { useState, useEffect } from 'react';
import { 
  BarChart, Bar, LineChart, Line, PieChart, Pie, Cell, AreaChart, Area,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer 
} from 'recharts';
import {
  Building2, Users, DollarSign, TrendingUp, TrendingDown, AlertTriangle,
  Shield, Clock, Target, Zap, Activity, Eye, Settings, Filter,
  Download, RefreshCw, Search, Plus, Edit, Trash2, Lock, Unlock,
  CheckCircle, XCircle, AlertCircle, Info, Calendar, MapPin,
  Phone, Mail, Globe, Database, Server, Cpu, HardDrive,
  MessageSquare, Brain, Wifi, BarChart3, PieChart as PieChartIcon,
  FileText, Award, Star, ThumbsUp, ThumbsDown, Percent,
  ArrowUp, ArrowDown, Minus, ChevronRight, ChevronDown,
  ExternalLink, Copy, MoreVertical, Flag, Bell, Crown
} from 'lucide-react';

/**
 * AdminMasterModule - Módulo Estratégico Exclusivo para Admin Master
 * 
 * Este componente implementa o painel estratégico completo para o Admin Master,
 * fornecendo visão executiva sobre todos os tenants, métricas de negócio,
 * unit economics, KPIs operacionais e valor entregue.
 * 
 * Funcionalidades Principais:
 * - Dashboard Executivo com métricas consolidadas
 * - Gestão multi-tenant de condomínios
 * - Unit economics e análise de rentabilidade
 * - KPIs operacionais e performance
 * - ROI e valor entregue
 * - Auditoria e compliance
 * - Gestão de planos e limites
 * 
 * Segurança:
 * - Acesso exclusivo para Admin Master
 * - Dados sensíveis mascarados quando necessário
 * - Auditoria de todas as ações
 * 
 * @param {Object} props - Propriedades do componente
 * @param {Object} props.user - Usuário logado
 * @param {Function} props.onBack - Função para voltar ao dashboard
 */
const AdminMasterModule = ({ user, onBack }) => {
  // ===============================
  // ESTADOS DO COMPONENTE
  // ===============================
  
  const [activeTab, setActiveTab] = useState('dashboard');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  
  // Estados dos dados
  const [dashboardData, setDashboardData] = useState(null);
  const [tenants, setTenants] = useState([]);
  const [planos, setPlanos] = useState([]);
  const [selectedTenant, setSelectedTenant] = useState(null);
  const [auditLogs, setAuditLogs] = useState([]);
  
  // Estados de filtros
  const [filters, setFilters] = useState({
    status: '',
    plano: '',
    search: '',
    dateRange: '30d'
  });
  
  // Estados de modais
  const [showTenantModal, setShowTenantModal] = useState(false);
  const [showPlanoModal, setShowPlanoModal] = useState(false);
  const [showActionModal, setShowActionModal] = useState(false);
  const [actionData, setActionData] = useState(null);
  
  // ===============================
  // DADOS SIMULADOS
  // ===============================
  
  const mockDashboardData = {
    periodo: new Date().toISOString().split('T')[0],
    mrr_total: 45750.00,
    arr_total: 549000.00,
    churn_rate: 2.5,
    nrr_percent: 115.0,
    cac: 450.00,
    ltv: 8500.00,
    tenants_ativos: 8,
    usuarios_ativos_total: 1247,
    uptime_global: 99.7,
    tickets_abertos_total: 23,
    novos_tenants_mes: 2,
    expansion_revenue: 6862.50,
    upgrade_rate: 8.5,
    downgrade_rate: 2.1,
    ia_tokens_total: 2847500,
    wa_msgs_total: 15420,
    storage_total_gb: 847.3,
    api_requests_total: 1254780,
    economia_total_estimada: 125400.00,
    roi_medio: 185.5,
    nps_medio: 8.2,
    csat_medio: 4.6
  };
  
  const mockTenants = [
    {
      id: 'tenant_001',
      nome: 'Residencial Jardim das Flores',
      cnpj: '12.345.678/0001-10',
      numero_unidades: 120,
      status: 'active',
      plano_nome: 'Enterprise',
      mrr: 1899.00,
      margem_mensal: 1245.50,
      usuarios_ativos: 84,
      chamados_abertos: 3,
      uptime_percent: 99.8,
      economia_estimada: 15600.00,
      nps_score: 8.5,
      csat_score: 4.7,
      criado_em: '2024-01-15T10:30:00Z'
    },
    {
      id: 'tenant_002',
      nome: 'Condomínio Vista Verde',
      cnpj: '12.345.678/0002-11',
      numero_unidades: 80,
      status: 'active',
      plano_nome: 'Pro',
      mrr: 919.00,
      margem_mensal: 567.80,
      usuarios_ativos: 56,
      chamados_abertos: 2,
      uptime_percent: 99.6,
      economia_estimada: 9800.00,
      nps_score: 7.8,
      csat_score: 4.4,
      criado_em: '2024-02-20T14:15:00Z'
    },
    {
      id: 'tenant_003',
      nome: 'Edifício Central Park',
      cnpj: '12.345.678/0003-12',
      numero_unidades: 200,
      status: 'active',
      plano_nome: 'Enterprise',
      mrr: 2899.00,
      margem_mensal: 1987.30,
      usuarios_ativos: 140,
      chamados_abertos: 5,
      uptime_percent: 99.9,
      economia_estimada: 24500.00,
      nps_score: 8.9,
      csat_score: 4.8,
      criado_em: '2023-11-10T09:45:00Z'
    },
    {
      id: 'tenant_004',
      nome: 'Residencial Boa Vista',
      cnpj: '12.345.678/0004-13',
      numero_unidades: 45,
      status: 'past_due',
      plano_nome: 'Starter',
      mrr: 389.00,
      margem_mensal: 198.50,
      usuarios_ativos: 31,
      chamados_abertos: 1,
      uptime_percent: 99.4,
      economia_estimada: 4200.00,
      nps_score: 7.2,
      csat_score: 4.1,
      criado_em: '2024-03-05T16:20:00Z'
    }
  ];
  
  const mockPlanos = [
    {
      id: 'plano_starter',
      nome: 'Starter',
      tipo: 'starter',
      preco_mensal: 299.00,
      tenants_count: 2,
      limites: {
        wa_msgs_mes: 1000,
        ia_tokens_mes: 50000,
        storage_gb: 5,
        usuarios_max: 50
      },
      features: {
        chat_ia: true,
        whatsapp_broadcast: false,
        analise_contratos: false,
        relatorios_avancados: false
      }
    },
    {
      id: 'plano_pro',
      nome: 'Professional',
      tipo: 'pro',
      preco_mensal: 599.00,
      tenants_count: 4,
      limites: {
        wa_msgs_mes: 5000,
        ia_tokens_mes: 200000,
        storage_gb: 20,
        usuarios_max: 200
      },
      features: {
        chat_ia: true,
        whatsapp_broadcast: true,
        analise_contratos: false,
        relatorios_avancados: true
      }
    },
    {
      id: 'plano_enterprise',
      nome: 'Enterprise',
      tipo: 'enterprise',
      preco_mensal: 1299.00,
      tenants_count: 4,
      limites: {
        wa_msgs_mes: 20000,
        ia_tokens_mes: 1000000,
        storage_gb: 100,
        usuarios_max: 1000
      },
      features: {
        chat_ia: true,
        whatsapp_broadcast: true,
        analise_contratos: true,
        relatorios_avancados: true
      }
    }
  ];
  
  // Dados para gráficos
  const revenueData = [
    { mes: 'Jul', mrr: 38500, custos: 22100, margem: 16400 },
    { mes: 'Ago', mrr: 41200, custos: 23800, margem: 17400 },
    { mes: 'Set', mrr: 43100, custos: 24500, margem: 18600 },
    { mes: 'Out', mrr: 44800, custos: 25200, margem: 19600 },
    { mes: 'Nov', mrr: 45200, custos: 25800, margem: 19400 },
    { mes: 'Dez', mrr: 45750, custos: 26100, margem: 19650 }
  ];
  
  const tenantsByPlan = [
    { name: 'Starter', value: 2, color: '#8b5cf6' },
    { name: 'Pro', value: 4, color: '#06b6d4' },
    { name: 'Enterprise', value: 4, color: '#10b981' }
  ];
  
  const usageData = [
    { categoria: 'IA Tokens', usado: 2847500, limite: 4000000, percent: 71.2 },
    { categoria: 'WhatsApp', usado: 15420, limite: 25000, percent: 61.7 },
    { categoria: 'Storage', usado: 847.3, limite: 1200, percent: 70.6 },
    { categoria: 'API Calls', usado: 1254780, limite: 2000000, percent: 62.7 }
  ];
  
  const kpiTrends = [
    { mes: 'Jul', mttr: 8.5, csat: 4.2, nps: 7.8, uptime: 99.4 },
    { mes: 'Ago', mttr: 7.8, csat: 4.3, nps: 8.0, uptime: 99.5 },
    { mes: 'Set', mttr: 7.2, csat: 4.4, nps: 8.1, uptime: 99.6 },
    { mes: 'Out', mttr: 6.8, csat: 4.5, nps: 8.2, uptime: 99.7 },
    { mes: 'Nov', mttr: 6.5, csat: 4.5, nps: 8.1, uptime: 99.6 },
    { mes: 'Dez', mttr: 6.2, csat: 4.6, nps: 8.2, uptime: 99.7 }
  ];
  
  // ===============================
  // EFEITOS
  // ===============================
  
  useEffect(() => {
    loadDashboardData();
    loadTenants();
    loadPlanos();
  }, []);
  
  // ===============================
  // FUNÇÕES DE CARREGAMENTO
  // ===============================
  
  const loadDashboardData = async () => {
    try {
      setLoading(true);
      // Simular chamada à API
      await new Promise(resolve => setTimeout(resolve, 1000));
      setDashboardData(mockDashboardData);
    } catch (error) {
      setError('Erro ao carregar dashboard');
      console.error('Erro:', error);
    } finally {
      setLoading(false);
    }
  };
  
  const loadTenants = async () => {
    try {
      // Simular chamada à API
      await new Promise(resolve => setTimeout(resolve, 500));
      setTenants(mockTenants);
    } catch (error) {
      setError('Erro ao carregar tenants');
      console.error('Erro:', error);
    }
  };
  
  const loadPlanos = async () => {
    try {
      // Simular chamada à API
      await new Promise(resolve => setTimeout(resolve, 300));
      setPlanos(mockPlanos);
    } catch (error) {
      setError('Erro ao carregar planos');
      console.error('Erro:', error);
    }
  };
  
  // ===============================
  // FUNÇÕES UTILITÁRIAS
  // ===============================
  
  const formatCurrency = (value) => {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL'
    }).format(value);
  };
  
  const formatNumber = (value) => {
    return new Intl.NumberFormat('pt-BR').format(value);
  };
  
  const formatPercent = (value) => {
    return `${value.toFixed(1)}%`;
  };
  
  const getStatusColor = (status) => {
    const colors = {
      active: 'text-green-600 bg-green-100',
      trial: 'text-blue-600 bg-blue-100',
      past_due: 'text-yellow-600 bg-yellow-100',
      delinquent: 'text-red-600 bg-red-100',
      suspended: 'text-gray-600 bg-gray-100',
      canceled: 'text-red-800 bg-red-200'
    };
    return colors[status] || 'text-gray-600 bg-gray-100';
  };
  
  const getStatusLabel = (status) => {
    const labels = {
      active: 'Ativo',
      trial: 'Trial',
      past_due: 'Em Atraso',
      delinquent: 'Inadimplente',
      suspended: 'Suspenso',
      canceled: 'Cancelado'
    };
    return labels[status] || status;
  };
  
  const getTrendIcon = (current, previous) => {
    if (current > previous) return <ArrowUp className=\"w-4 h-4 text-green-500\" />;
    if (current < previous) return <ArrowDown className=\"w-4 h-4 text-red-500\" />;
    return <Minus className=\"w-4 h-4 text-gray-500\" />;
  };
  
  // ===============================
  // COMPONENTES DE CARDS
  // ===============================
  
  const MetricCard = ({ title, value, subtitle, icon: Icon, trend, color = 'blue' }) => {
    const colorClasses = {
      blue: 'bg-blue-50 text-blue-600',
      green: 'bg-green-50 text-green-600',
      yellow: 'bg-yellow-50 text-yellow-600',
      red: 'bg-red-50 text-red-600',
      purple: 'bg-purple-50 text-purple-600',
      indigo: 'bg-indigo-50 text-indigo-600'
    };
    
    return (
      <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-6\">
        <div className=\"flex items-center justify-between\">
          <div className=\"flex-1\">
            <p className=\"text-sm font-medium text-gray-600\">{title}</p>
            <p className=\"text-2xl font-bold text-gray-900 mt-1\">{value}</p>
            {subtitle && (
              <p className=\"text-sm text-gray-500 mt-1\">{subtitle}</p>
            )}
          </div>
          <div className={`p-3 rounded-lg ${colorClasses[color]}`}>
            <Icon className=\"w-6 h-6\" />
          </div>
        </div>
        {trend && (
          <div className=\"flex items-center mt-4 text-sm\">
            {trend.icon}
            <span className={`ml-1 ${trend.positive ? 'text-green-600' : 'text-red-600'}`}>
              {trend.value}
            </span>
            <span className=\"text-gray-500 ml-1\">vs mês anterior</span>
          </div>
        )}
      </div>
    );
  };
  
  // ===============================
  // COMPONENTE DASHBOARD EXECUTIVO
  // ===============================
  
  const DashboardExecutivo = () => {
    if (!dashboardData) return <div>Carregando...</div>;
    
    return (
      <div className=\"space-y-6\">
        {/* Header */}
        <div className=\"flex items-center justify-between\">
          <div>
            <h2 className=\"text-2xl font-bold text-gray-900\">Dashboard Executivo</h2>
            <p className=\"text-gray-600\">Visão estratégica consolidada - {new Date().toLocaleDateString('pt-BR')}</p>
          </div>
          <div className=\"flex space-x-3\">
            <button className=\"flex items-center px-4 py-2 bg-white border border-gray-300 rounded-lg hover:bg-gray-50\">
              <Download className=\"w-4 h-4 mr-2\" />
              Exportar
            </button>
            <button 
              onClick={loadDashboardData}
              className=\"flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700\"
            >
              <RefreshCw className=\"w-4 h-4 mr-2\" />
              Atualizar
            </button>
          </div>
        </div>
        
        {/* Métricas Principais */}
        <div className=\"grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6\">
          <MetricCard
            title=\"MRR Total\"
            value={formatCurrency(dashboardData.mrr_total)}
            subtitle={`ARR: ${formatCurrency(dashboardData.arr_total)}`}
            icon={DollarSign}
            color=\"green\"
            trend={{
              icon: <ArrowUp className=\"w-4 h-4 text-green-500\" />,
              value: \"+8.2%\",
              positive: true
            }}
          />
          <MetricCard
            title=\"Tenants Ativos\"
            value={dashboardData.tenants_ativos}
            subtitle={`${dashboardData.usuarios_ativos_total} usuários`}
            icon={Building2}
            color=\"blue\"
            trend={{
              icon: <ArrowUp className=\"w-4 h-4 text-green-500\" />,
              value: \"+2 novos\",
              positive: true
            }}
          />
          <MetricCard
            title=\"Churn Rate\"
            value={formatPercent(dashboardData.churn_rate)}
            subtitle={`NRR: ${formatPercent(dashboardData.nrr_percent)}`}
            icon={TrendingDown}
            color=\"yellow\"
            trend={{
              icon: <ArrowDown className=\"w-4 h-4 text-green-500\" />,
              value: \"-0.3%\",
              positive: true
            }}
          />
          <MetricCard
            title=\"Uptime Global\"
            value={formatPercent(dashboardData.uptime_global)}
            subtitle={`${dashboardData.tickets_abertos_total} tickets abertos`}
            icon={Activity}
            color=\"green\"
            trend={{
              icon: <ArrowUp className=\"w-4 h-4 text-green-500\" />,
              value: \"+0.1%\",
              positive: true
            }}
          />
        </div>
        
        {/* Métricas Financeiras */}
        <div className=\"grid grid-cols-1 lg:grid-cols-3 gap-6\">
          <MetricCard
            title=\"CAC\"
            value={formatCurrency(dashboardData.cac)}
            subtitle=\"Customer Acquisition Cost\"
            icon={Target}
            color=\"purple\"
          />
          <MetricCard
            title=\"LTV\"
            value={formatCurrency(dashboardData.ltv)}
            subtitle={`Ratio: ${(dashboardData.ltv / dashboardData.cac).toFixed(1)}x`}
            icon={TrendingUp}
            color=\"indigo\"
          />
          <MetricCard
            title=\"Expansion Revenue\"
            value={formatCurrency(dashboardData.expansion_revenue)}
            subtitle={`${formatPercent(dashboardData.upgrade_rate)} upgrade rate`}
            icon={Zap}
            color=\"green\"
          />
        </div>
        
        {/* Gráficos */}
        <div className=\"grid grid-cols-1 lg:grid-cols-2 gap-6\">
          {/* Receita vs Custos */}
          <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-6\">
            <h3 className=\"text-lg font-semibold text-gray-900 mb-4\">Receita vs Custos</h3>
            <ResponsiveContainer width=\"100%\" height={300}>
              <AreaChart data={revenueData}>
                <CartesianGrid strokeDasharray=\"3 3\" />
                <XAxis dataKey=\"mes\" />
                <YAxis />
                <Tooltip formatter={(value) => formatCurrency(value)} />
                <Legend />
                <Area type=\"monotone\" dataKey=\"mrr\" stackId=\"1\" stroke=\"#10b981\" fill=\"#10b981\" fillOpacity={0.6} name=\"MRR\" />
                <Area type=\"monotone\" dataKey=\"custos\" stackId=\"2\" stroke=\"#ef4444\" fill=\"#ef4444\" fillOpacity={0.6} name=\"Custos\" />
                <Line type=\"monotone\" dataKey=\"margem\" stroke=\"#3b82f6\" strokeWidth={3} name=\"Margem\" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
          
          {/* Distribuição por Plano */}
          <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-6\">
            <h3 className=\"text-lg font-semibold text-gray-900 mb-4\">Tenants por Plano</h3>
            <ResponsiveContainer width=\"100%\" height={300}>
              <PieChart>
                <Pie
                  data={tenantsByPlan}
                  cx=\"50%\"
                  cy=\"50%\"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill=\"#8884d8\"
                  dataKey=\"value\"
                >
                  {tenantsByPlan.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
        
        {/* Uso de Recursos */}
        <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-6\">
          <h3 className=\"text-lg font-semibold text-gray-900 mb-4\">Uso de Recursos Consolidado</h3>
          <div className=\"grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4\">
            {usageData.map((item, index) => (
              <div key={index} className=\"p-4 border border-gray-200 rounded-lg\">
                <div className=\"flex items-center justify-between mb-2\">
                  <span className=\"text-sm font-medium text-gray-600\">{item.categoria}</span>
                  <span className=\"text-sm text-gray-500\">{formatPercent(item.percent)}</span>
                </div>
                <div className=\"w-full bg-gray-200 rounded-full h-2 mb-2\">
                  <div 
                    className=\"bg-blue-600 h-2 rounded-full\" 
                    style={{ width: `${item.percent}%` }}
                  ></div>
                </div>
                <div className=\"text-xs text-gray-500\">
                  {formatNumber(item.usado)} / {formatNumber(item.limite)}
                </div>
              </div>
            ))}
          </div>
        </div>
        
        {/* KPIs Operacionais */}
        <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-6\">
          <h3 className=\"text-lg font-semibold text-gray-900 mb-4\">Tendências de KPIs</h3>
          <ResponsiveContainer width=\"100%\" height={300}>
            <LineChart data={kpiTrends}>
              <CartesianGrid strokeDasharray=\"3 3\" />
              <XAxis dataKey=\"mes\" />
              <YAxis yAxisId=\"left\" />
              <YAxis yAxisId=\"right\" orientation=\"right\" />
              <Tooltip />
              <Legend />
              <Line yAxisId=\"left\" type=\"monotone\" dataKey=\"mttr\" stroke=\"#ef4444\" strokeWidth={2} name=\"MTTR (horas)\" />
              <Line yAxisId=\"right\" type=\"monotone\" dataKey=\"csat\" stroke=\"#10b981\" strokeWidth={2} name=\"CSAT\" />
              <Line yAxisId=\"right\" type=\"monotone\" dataKey=\"nps\" stroke=\"#3b82f6\" strokeWidth={2} name=\"NPS\" />
              <Line yAxisId=\"right\" type=\"monotone\" dataKey=\"uptime\" stroke=\"#8b5cf6\" strokeWidth={2} name=\"Uptime (%)\" />
            </LineChart>
          </ResponsiveContainer>
        </div>
        
        {/* Métricas de Valor */}
        <div className=\"grid grid-cols-1 md:grid-cols-3 gap-6\">
          <MetricCard
            title=\"Economia Total\"
            value={formatCurrency(dashboardData.economia_total_estimada)}
            subtitle=\"Valor entregue aos clientes\"
            icon={Award}
            color=\"green\"
          />
          <MetricCard
            title=\"ROI Médio\"
            value={formatPercent(dashboardData.roi_medio)}
            subtitle=\"Retorno sobre investimento\"
            icon={TrendingUp}
            color=\"blue\"
          />
          <MetricCard
            title=\"Satisfação\"
            value={`NPS: ${dashboardData.nps_medio} | CSAT: ${dashboardData.csat_medio}`}
            subtitle=\"Índices de satisfação\"
            icon={Star}
            color=\"yellow\"
          />
        </div>
      </div>
    );
  };
  
  // ===============================
  // COMPONENTE GESTÃO DE TENANTS
  // ===============================
  
  const GestaoTenants = () => {
    const [filteredTenants, setFilteredTenants] = useState(tenants);
    
    useEffect(() => {
      let filtered = tenants;
      
      if (filters.status) {
        filtered = filtered.filter(t => t.status === filters.status);
      }
      
      if (filters.plano) {
        filtered = filtered.filter(t => t.plano_nome.toLowerCase().includes(filters.plano.toLowerCase()));
      }
      
      if (filters.search) {
        const search = filters.search.toLowerCase();
        filtered = filtered.filter(t => 
          t.nome.toLowerCase().includes(search) ||
          t.cnpj.includes(search)
        );
      }
      
      setFilteredTenants(filtered);
    }, [filters, tenants]);
    
    const handleTenantAction = (tenant, action) => {
      setActionData({ tenant, action });
      setShowActionModal(true);
    };
    
    return (
      <div className=\"space-y-6\">
        {/* Header */}
        <div className=\"flex items-center justify-between\">
          <div>
            <h2 className=\"text-2xl font-bold text-gray-900\">Gestão de Tenants</h2>
            <p className=\"text-gray-600\">Gerenciar condomínios e suas configurações</p>
          </div>
          <button className=\"flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700\">
            <Plus className=\"w-4 h-4 mr-2\" />
            Novo Tenant
          </button>
        </div>
        
        {/* Filtros */}
        <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-4\">
          <div className=\"grid grid-cols-1 md:grid-cols-4 gap-4\">
            <div>
              <label className=\"block text-sm font-medium text-gray-700 mb-1\">Status</label>
              <select 
                value={filters.status}
                onChange={(e) => setFilters({...filters, status: e.target.value})}
                className=\"w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500\"
              >
                <option value=\"\">Todos</option>
                <option value=\"active\">Ativo</option>
                <option value=\"trial\">Trial</option>
                <option value=\"past_due\">Em Atraso</option>
                <option value=\"suspended\">Suspenso</option>
              </select>
            </div>
            <div>
              <label className=\"block text-sm font-medium text-gray-700 mb-1\">Plano</label>
              <select 
                value={filters.plano}
                onChange={(e) => setFilters({...filters, plano: e.target.value})}
                className=\"w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500\"
              >
                <option value=\"\">Todos</option>
                <option value=\"starter\">Starter</option>
                <option value=\"pro\">Pro</option>
                <option value=\"enterprise\">Enterprise</option>
              </select>
            </div>
            <div>
              <label className=\"block text-sm font-medium text-gray-700 mb-1\">Buscar</label>
              <div className=\"relative\">
                <Search className=\"absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4\" />
                <input
                  type=\"text\"
                  placeholder=\"Nome ou CNPJ...\"
                  value={filters.search}
                  onChange={(e) => setFilters({...filters, search: e.target.value})}
                  className=\"w-full pl-10 pr-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500\"
                />
              </div>
            </div>
            <div className=\"flex items-end\">
              <button 
                onClick={() => setFilters({ status: '', plano: '', search: '', dateRange: '30d' })}
                className=\"w-full px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200\"
              >
                Limpar Filtros
              </button>
            </div>
          </div>
        </div>
        
        {/* Lista de Tenants */}
        <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden\">
          <div className=\"overflow-x-auto\">
            <table className=\"min-w-full divide-y divide-gray-200\">
              <thead className=\"bg-gray-50\">
                <tr>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">
                    Condomínio
                  </th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">
                    Status
                  </th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">
                    Plano
                  </th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">
                    MRR
                  </th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">
                    Usuários
                  </th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">
                    Uptime
                  </th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">
                    NPS
                  </th>
                  <th className=\"px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider\">
                    Ações
                  </th>
                </tr>
              </thead>
              <tbody className=\"bg-white divide-y divide-gray-200\">
                {filteredTenants.map((tenant) => (
                  <tr key={tenant.id} className=\"hover:bg-gray-50\">
                    <td className=\"px-6 py-4 whitespace-nowrap\">
                      <div>
                        <div className=\"text-sm font-medium text-gray-900\">{tenant.nome}</div>
                        <div className=\"text-sm text-gray-500\">{tenant.cnpj}</div>
                        <div className=\"text-xs text-gray-400\">{tenant.numero_unidades} unidades</div>
                      </div>
                    </td>
                    <td className=\"px-6 py-4 whitespace-nowrap\">
                      <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getStatusColor(tenant.status)}`}>
                        {getStatusLabel(tenant.status)}
                      </span>
                    </td>
                    <td className=\"px-6 py-4 whitespace-nowrap text-sm text-gray-900\">
                      {tenant.plano_nome}
                    </td>
                    <td className=\"px-6 py-4 whitespace-nowrap\">
                      <div className=\"text-sm font-medium text-gray-900\">{formatCurrency(tenant.mrr)}</div>
                      <div className=\"text-xs text-gray-500\">Margem: {formatCurrency(tenant.margem_mensal)}</div>
                    </td>
                    <td className=\"px-6 py-4 whitespace-nowrap\">
                      <div className=\"text-sm text-gray-900\">{tenant.usuarios_ativos}</div>
                      <div className=\"text-xs text-gray-500\">{tenant.chamados_abertos} chamados</div>
                    </td>
                    <td className=\"px-6 py-4 whitespace-nowrap\">
                      <div className=\"flex items-center\">
                        <div className={`w-2 h-2 rounded-full mr-2 ${tenant.uptime_percent >= 99.5 ? 'bg-green-400' : tenant.uptime_percent >= 99 ? 'bg-yellow-400' : 'bg-red-400'}`}></div>
                        <span className=\"text-sm text-gray-900\">{formatPercent(tenant.uptime_percent)}</span>
                      </div>
                    </td>
                    <td className=\"px-6 py-4 whitespace-nowrap\">
                      <div className=\"flex items-center\">
                        <Star className=\"w-4 h-4 text-yellow-400 mr-1\" />
                        <span className=\"text-sm text-gray-900\">{tenant.nps_score}</span>
                      </div>
                    </td>
                    <td className=\"px-6 py-4 whitespace-nowrap text-right text-sm font-medium\">
                      <div className=\"flex items-center justify-end space-x-2\">
                        <button 
                          onClick={() => setSelectedTenant(tenant)}
                          className=\"text-blue-600 hover:text-blue-900\"
                        >
                          <Eye className=\"w-4 h-4\" />
                        </button>
                        <button className=\"text-gray-600 hover:text-gray-900\">
                          <Edit className=\"w-4 h-4\" />
                        </button>
                        {tenant.status === 'active' ? (
                          <button 
                            onClick={() => handleTenantAction(tenant, 'suspend')}
                            className=\"text-yellow-600 hover:text-yellow-900\"
                          >
                            <Lock className=\"w-4 h-4\" />
                          </button>
                        ) : (
                          <button 
                            onClick={() => handleTenantAction(tenant, 'activate')}
                            className=\"text-green-600 hover:text-green-900\"
                          >
                            <Unlock className=\"w-4 h-4\" />
                          </button>
                        )}
                        <button className=\"text-gray-600 hover:text-gray-900\">
                          <MoreVertical className=\"w-4 h-4\" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        
        {/* Estatísticas Resumidas */}
        <div className=\"grid grid-cols-1 md:grid-cols-4 gap-4\">
          <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-4\">
            <div className=\"flex items-center\">
              <Building2 className=\"w-8 h-8 text-blue-600\" />
              <div className=\"ml-3\">
                <p className=\"text-sm font-medium text-gray-600\">Total Tenants</p>
                <p className=\"text-lg font-bold text-gray-900\">{filteredTenants.length}</p>
              </div>
            </div>
          </div>
          <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-4\">
            <div className=\"flex items-center\">
              <DollarSign className=\"w-8 h-8 text-green-600\" />
              <div className=\"ml-3\">
                <p className=\"text-sm font-medium text-gray-600\">MRR Total</p>
                <p className=\"text-lg font-bold text-gray-900\">
                  {formatCurrency(filteredTenants.reduce((sum, t) => sum + t.mrr, 0))}
                </p>
              </div>
            </div>
          </div>
          <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-4\">
            <div className=\"flex items-center\">
              <Users className=\"w-8 h-8 text-purple-600\" />
              <div className=\"ml-3\">
                <p className=\"text-sm font-medium text-gray-600\">Usuários Ativos</p>
                <p className=\"text-lg font-bold text-gray-900\">
                  {filteredTenants.reduce((sum, t) => sum + t.usuarios_ativos, 0)}
                </p>
              </div>
            </div>
          </div>
          <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-4\">
            <div className=\"flex items-center\">
              <Activity className=\"w-8 h-8 text-indigo-600\" />
              <div className=\"ml-3\">
                <p className=\"text-sm font-medium text-gray-600\">Uptime Médio</p>
                <p className=\"text-lg font-bold text-gray-900\">
                  {formatPercent(filteredTenants.reduce((sum, t) => sum + t.uptime_percent, 0) / filteredTenants.length || 0)}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  };
  
  // ===============================
  // COMPONENTE GESTÃO DE PLANOS
  // ===============================
  
  const GestaoPlanos = () => {
    return (
      <div className=\"space-y-6\">
        {/* Header */}
        <div className=\"flex items-center justify-between\">
          <div>
            <h2 className=\"text-2xl font-bold text-gray-900\">Gestão de Planos</h2>
            <p className=\"text-gray-600\">Configurar planos, limites e features</p>
          </div>
          <button 
            onClick={() => setShowPlanoModal(true)}
            className=\"flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700\"
          >
            <Plus className=\"w-4 h-4 mr-2\" />
            Novo Plano
          </button>
        </div>
        
        {/* Lista de Planos */}
        <div className=\"grid grid-cols-1 lg:grid-cols-3 gap-6\">
          {planos.map((plano) => (
            <div key={plano.id} className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-6\">
              <div className=\"flex items-center justify-between mb-4\">
                <h3 className=\"text-lg font-semibold text-gray-900\">{plano.nome}</h3>
                <div className=\"flex space-x-2\">
                  <button className=\"text-gray-600 hover:text-gray-900\">
                    <Edit className=\"w-4 h-4\" />
                  </button>
                  <button className=\"text-gray-600 hover:text-gray-900\">
                    <MoreVertical className=\"w-4 h-4\" />
                  </button>
                </div>
              </div>
              
              <div className=\"mb-4\">
                <div className=\"text-2xl font-bold text-gray-900\">{formatCurrency(plano.preco_mensal)}</div>
                <div className=\"text-sm text-gray-500\">por mês</div>
              </div>
              
              <div className=\"mb-4\">
                <div className=\"flex items-center justify-between text-sm\">
                  <span className=\"text-gray-600\">Tenants usando</span>
                  <span className=\"font-medium text-gray-900\">{plano.tenants_count}</span>
                </div>
              </div>
              
              <div className=\"space-y-3 mb-4\">
                <h4 className=\"text-sm font-medium text-gray-900\">Limites</h4>
                <div className=\"space-y-2 text-sm\">
                  <div className=\"flex justify-between\">
                    <span className=\"text-gray-600\">WhatsApp msgs/mês</span>
                    <span className=\"text-gray-900\">{formatNumber(plano.limites.wa_msgs_mes)}</span>
                  </div>
                  <div className=\"flex justify-between\">
                    <span className=\"text-gray-600\">IA tokens/mês</span>
                    <span className=\"text-gray-900\">{formatNumber(plano.limites.ia_tokens_mes)}</span>
                  </div>
                  <div className=\"flex justify-between\">
                    <span className=\"text-gray-600\">Storage</span>
                    <span className=\"text-gray-900\">{plano.limites.storage_gb} GB</span>
                  </div>
                  <div className=\"flex justify-between\">
                    <span className=\"text-gray-600\">Usuários máx</span>
                    <span className=\"text-gray-900\">{plano.limites.usuarios_max}</span>
                  </div>
                </div>
              </div>
              
              <div className=\"space-y-3\">
                <h4 className=\"text-sm font-medium text-gray-900\">Features</h4>
                <div className=\"space-y-2\">
                  {Object.entries(plano.features).map(([feature, enabled]) => (
                    <div key={feature} className=\"flex items-center justify-between text-sm\">
                      <span className=\"text-gray-600 capitalize\">{feature.replace('_', ' ')}</span>
                      {enabled ? (
                        <CheckCircle className=\"w-4 h-4 text-green-500\" />
                      ) : (
                        <XCircle className=\"w-4 h-4 text-gray-300\" />
                      )}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  };
  
  // ===============================
  // COMPONENTE UNIT ECONOMICS
  // ===============================
  
  const UnitEconomics = () => {
    const [selectedPeriod, setSelectedPeriod] = useState('6m');
    
    // Dados simulados de unit economics
    const unitEconomicsData = [
      { mes: 'Jul', receita: 38500, custo_ia: 8200, custo_wa: 3100, custo_storage: 1800, custo_compute: 6500, custo_db: 2500, margem: 16400 },
      { mes: 'Ago', receita: 41200, custo_ia: 8800, custo_wa: 3300, custo_storage: 1900, custo_compute: 6900, custo_db: 2700, margem: 17600 },
      { mes: 'Set', receita: 43100, custo_ia: 9200, custo_wa: 3500, custo_storage: 2000, custo_compute: 7200, custo_db: 2800, margem: 18400 },
      { mes: 'Out', receita: 44800, custo_ia: 9600, custo_wa: 3700, custo_storage: 2100, custo_compute: 7500, custo_db: 2900, margem: 19000 },
      { mes: 'Nov', receita: 45200, custo_ia: 9800, custo_wa: 3800, custo_storage: 2200, custo_compute: 7600, custo_db: 3000, margem: 18800 },
      { mes: 'Dez', receita: 45750, custo_ia: 9900, custo_wa: 3900, custo_storage: 2300, custo_compute: 7700, custo_db: 3100, margem: 18850 }
    ];
    
    const costBreakdown = [
      { categoria: 'IA & ML', valor: 9900, percent: 38.1, color: '#3b82f6' },
      { categoria: 'Compute', valor: 7700, percent: 29.6, color: '#10b981' },
      { categoria: 'WhatsApp', valor: 3900, percent: 15.0, color: '#f59e0b' },
      { categoria: 'Database', valor: 3100, percent: 11.9, color: '#ef4444' },
      { categoria: 'Storage', valor: 2300, percent: 8.8, color: '#8b5cf6' }
    ];
    
    return (
      <div className=\"space-y-6\">
        {/* Header */}
        <div className=\"flex items-center justify-between\">
          <div>
            <h2 className=\"text-2xl font-bold text-gray-900\">Unit Economics</h2>
            <p className=\"text-gray-600\">Análise detalhada de custos e rentabilidade</p>
          </div>
          <div className=\"flex space-x-3\">
            <select 
              value={selectedPeriod}
              onChange={(e) => setSelectedPeriod(e.target.value)}
              className=\"px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500\"
            >
              <option value=\"3m\">Últimos 3 meses</option>
              <option value=\"6m\">Últimos 6 meses</option>
              <option value=\"12m\">Últimos 12 meses</option>
            </select>
            <button className=\"flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700\">
              <Download className=\"w-4 h-4 mr-2\" />
              Exportar
            </button>
          </div>
        </div>
        
        {/* Métricas Principais */}
        <div className=\"grid grid-cols-1 md:grid-cols-4 gap-6\">
          <MetricCard
            title=\"Margem Bruta\"
            value={formatCurrency(18850)}
            subtitle=\"41.2% da receita\"
            icon={TrendingUp}
            color=\"green\"
          />
          <MetricCard
            title=\"Custo por Tenant\"
            value={formatCurrency(3256)}
            subtitle=\"Média mensal\"
            icon={Target}
            color=\"blue\"
          />
          <MetricCard
            title=\"LTV/CAC Ratio\"
            value=\"18.9x\"
            subtitle=\"Excelente eficiência\"
            icon={Zap}
            color=\"purple\"
          />
          <MetricCard
            title=\"Payback Period\"
            value=\"2.4 meses\"
            subtitle=\"Recuperação do CAC\"
            icon={Clock}
            color=\"indigo\"
          />
        </div>
        
        {/* Gráfico de Receita vs Custos */}
        <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-6\">
          <h3 className=\"text-lg font-semibold text-gray-900 mb-4\">Evolução de Receita vs Custos</h3>
          <ResponsiveContainer width=\"100%\" height={400}>
            <AreaChart data={unitEconomicsData}>
              <CartesianGrid strokeDasharray=\"3 3\" />
              <XAxis dataKey=\"mes\" />
              <YAxis />
              <Tooltip formatter={(value) => formatCurrency(value)} />
              <Legend />
              <Area type=\"monotone\" dataKey=\"receita\" stackId=\"1\" stroke=\"#10b981\" fill=\"#10b981\" fillOpacity={0.8} name=\"Receita\" />
              <Area type=\"monotone\" dataKey=\"custo_ia\" stackId=\"2\" stroke=\"#3b82f6\" fill=\"#3b82f6\" fillOpacity={0.8} name=\"Custo IA\" />
              <Area type=\"monotone\" dataKey=\"custo_compute\" stackId=\"2\" stroke=\"#10b981\" fill=\"#10b981\" fillOpacity={0.8} name=\"Custo Compute\" />
              <Area type=\"monotone\" dataKey=\"custo_wa\" stackId=\"2\" stroke=\"#f59e0b\" fill=\"#f59e0b\" fillOpacity={0.8} name=\"Custo WhatsApp\" />
              <Area type=\"monotone\" dataKey=\"custo_db\" stackId=\"2\" stroke=\"#ef4444\" fill=\"#ef4444\" fillOpacity={0.8} name=\"Custo DB\" />
              <Area type=\"monotone\" dataKey=\"custo_storage\" stackId=\"2\" stroke=\"#8b5cf6\" fill=\"#8b5cf6\" fillOpacity={0.8} name=\"Custo Storage\" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
        
        {/* Breakdown de Custos */}
        <div className=\"grid grid-cols-1 lg:grid-cols-2 gap-6\">
          {/* Gráfico de Pizza */}
          <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-6\">
            <h3 className=\"text-lg font-semibold text-gray-900 mb-4\">Distribuição de Custos</h3>
            <ResponsiveContainer width=\"100%\" height={300}>
              <PieChart>
                <Pie
                  data={costBreakdown}
                  cx=\"50%\"
                  cy=\"50%\"
                  labelLine={false}
                  label={({ categoria, percent }) => `${categoria} ${percent}%`}
                  outerRadius={80}
                  fill=\"#8884d8\"
                  dataKey=\"valor\"
                >
                  {costBreakdown.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => formatCurrency(value)} />
              </PieChart>
            </ResponsiveContainer>
          </div>
          
          {/* Detalhamento */}
          <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-6\">
            <h3 className=\"text-lg font-semibold text-gray-900 mb-4\">Detalhamento de Custos</h3>
            <div className=\"space-y-4\">
              {costBreakdown.map((item, index) => (
                <div key={index} className=\"flex items-center justify-between p-3 border border-gray-200 rounded-lg\">
                  <div className=\"flex items-center\">
                    <div 
                      className=\"w-4 h-4 rounded-full mr-3\"
                      style={{ backgroundColor: item.color }}
                    ></div>
                    <span className=\"font-medium text-gray-900\">{item.categoria}</span>
                  </div>
                  <div className=\"text-right\">
                    <div className=\"font-semibold text-gray-900\">{formatCurrency(item.valor)}</div>
                    <div className=\"text-sm text-gray-500\">{item.percent}%</div>
                  </div>
                </div>
              ))}
            </div>
            
            <div className=\"mt-6 pt-4 border-t border-gray-200\">
              <div className=\"flex justify-between items-center\">
                <span className=\"font-semibold text-gray-900\">Total</span>
                <span className=\"font-bold text-lg text-gray-900\">
                  {formatCurrency(costBreakdown.reduce((sum, item) => sum + item.valor, 0))}
                </span>
              </div>
            </div>
          </div>
        </div>
        
        {/* Métricas por Tenant */}
        <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-6\">
          <h3 className=\"text-lg font-semibold text-gray-900 mb-4\">Unit Economics por Tenant</h3>
          <div className=\"overflow-x-auto\">
            <table className=\"min-w-full divide-y divide-gray-200\">
              <thead className=\"bg-gray-50\">
                <tr>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">Tenant</th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">MRR</th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">Custos</th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">Margem</th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">Margem %</th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">LTV</th>
                </tr>
              </thead>
              <tbody className=\"bg-white divide-y divide-gray-200\">
                {tenants.slice(0, 4).map((tenant) => {
                  const custos = tenant.mrr * 0.58; // 58% de custos
                  const margem = tenant.mrr - custos;
                  const margemPercent = (margem / tenant.mrr) * 100;
                  const ltv = tenant.mrr * 24; // 24 meses de LTV médio
                  
                  return (
                    <tr key={tenant.id} className=\"hover:bg-gray-50\">
                      <td className=\"px-6 py-4 whitespace-nowrap\">
                        <div className=\"text-sm font-medium text-gray-900\">{tenant.nome}</div>
                        <div className=\"text-sm text-gray-500\">{tenant.plano_nome}</div>
                      </td>
                      <td className=\"px-6 py-4 whitespace-nowrap text-sm text-gray-900\">
                        {formatCurrency(tenant.mrr)}
                      </td>
                      <td className=\"px-6 py-4 whitespace-nowrap text-sm text-gray-900\">
                        {formatCurrency(custos)}
                      </td>
                      <td className=\"px-6 py-4 whitespace-nowrap text-sm text-gray-900\">
                        {formatCurrency(margem)}
                      </td>
                      <td className=\"px-6 py-4 whitespace-nowrap\">
                        <span className={`text-sm font-medium ${margemPercent >= 40 ? 'text-green-600' : margemPercent >= 30 ? 'text-yellow-600' : 'text-red-600'}`}>
                          {formatPercent(margemPercent)}
                        </span>
                      </td>
                      <td className=\"px-6 py-4 whitespace-nowrap text-sm text-gray-900\">
                        {formatCurrency(ltv)}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    );
  };
  
  // ===============================
  // COMPONENTE ROI E VALOR
  // ===============================
  
  const ROIValor = () => {
    // Dados simulados de ROI
    const roiData = [
      { mes: 'Jul', economia: 98500, investimento: 38500, roi: 155.8 },
      { mes: 'Ago', economia: 105200, investimento: 41200, roi: 155.3 },
      { mes: 'Set', economia: 112100, investimento: 43100, roi: 160.1 },
      { mes: 'Out', economia: 118800, investimento: 44800, roi: 165.2 },
      { mes: 'Nov', economia: 122400, investimento: 45200, roi: 170.8 },
      { mes: 'Dez', economia: 125400, investimento: 45750, roi: 174.2 }
    ];
    
    const valorEntregue = [
      { categoria: 'Economia Contratos', valor: 45600, percent: 36.4 },
      { categoria: 'Redução MTTR', valor: 32800, percent: 26.2 },
      { categoria: 'Economia Energia', valor: 28500, percent: 22.7 },
      { categoria: 'Melhoria Comunicação', valor: 18500, percent: 14.7 }
    ];
    
    return (
      <div className=\"space-y-6\">
        {/* Header */}
        <div className=\"flex items-center justify-between\">
          <div>
            <h2 className=\"text-2xl font-bold text-gray-900\">ROI e Valor Entregue</h2>
            <p className=\"text-gray-600\">Análise do retorno sobre investimento e valor gerado</p>
          </div>
          <button className=\"flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700\">
            <FileText className=\"w-4 h-4 mr-2\" />
            Relatório Executivo
          </button>
        </div>
        
        {/* Métricas Principais */}
        <div className=\"grid grid-cols-1 md:grid-cols-4 gap-6\">
          <MetricCard
            title=\"ROI Médio\"
            value=\"174.2%\"
            subtitle=\"Retorno sobre investimento\"
            icon={TrendingUp}
            color=\"green\"
            trend={{
              icon: <ArrowUp className=\"w-4 h-4 text-green-500\" />,
              value: \"+18.4%\",
              positive: true
            }}
          />
          <MetricCard
            title=\"Economia Total\"
            value={formatCurrency(125400)}
            subtitle=\"Valor entregue aos clientes\"
            icon={Award}
            color=\"blue\"
          />
          <MetricCard
            title=\"Payback Médio\"
            value=\"2.4 meses\"
            subtitle=\"Tempo de retorno\"
            icon={Clock}
            color=\"purple\"
          />
          <MetricCard
            title=\"NPS Médio\"
            value=\"8.2\"
            subtitle=\"Satisfação dos clientes\"
            icon={Star}
            color=\"yellow\"
          />
        </div>
        
        {/* Gráfico de ROI */}
        <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-6\">
          <h3 className=\"text-lg font-semibold text-gray-900 mb-4\">Evolução do ROI</h3>
          <ResponsiveContainer width=\"100%\" height={300}>
            <LineChart data={roiData}>
              <CartesianGrid strokeDasharray=\"3 3\" />
              <XAxis dataKey=\"mes\" />
              <YAxis yAxisId=\"left\" />
              <YAxis yAxisId=\"right\" orientation=\"right\" />
              <Tooltip />
              <Legend />
              <Bar yAxisId=\"left\" dataKey=\"economia\" fill=\"#10b981\" name=\"Economia (R$)\" />
              <Bar yAxisId=\"left\" dataKey=\"investimento\" fill=\"#3b82f6\" name=\"Investimento (R$)\" />
              <Line yAxisId=\"right\" type=\"monotone\" dataKey=\"roi\" stroke=\"#ef4444\" strokeWidth={3} name=\"ROI (%)\" />
            </LineChart>
          </ResponsiveContainer>
        </div>
        
        {/* Valor Entregue */}
        <div className=\"grid grid-cols-1 lg:grid-cols-2 gap-6\">
          {/* Breakdown do Valor */}
          <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-6\">
            <h3 className=\"text-lg font-semibold text-gray-900 mb-4\">Breakdown do Valor Entregue</h3>
            <div className=\"space-y-4\">
              {valorEntregue.map((item, index) => (
                <div key={index} className=\"p-4 border border-gray-200 rounded-lg\">
                  <div className=\"flex items-center justify-between mb-2\">
                    <span className=\"font-medium text-gray-900\">{item.categoria}</span>
                    <span className=\"text-sm text-gray-500\">{item.percent}%</span>
                  </div>
                  <div className=\"w-full bg-gray-200 rounded-full h-2 mb-2\">
                    <div 
                      className=\"bg-blue-600 h-2 rounded-full\" 
                      style={{ width: `${item.percent}%` }}
                    ></div>
                  </div>
                  <div className=\"text-lg font-semibold text-gray-900\">
                    {formatCurrency(item.valor)}
                  </div>
                </div>
              ))}
            </div>
          </div>
          
          {/* KPIs de Valor */}
          <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-6\">
            <h3 className=\"text-lg font-semibold text-gray-900 mb-4\">KPIs de Valor</h3>
            <div className=\"space-y-4\">
              <div className=\"flex items-center justify-between p-3 border border-gray-200 rounded-lg\">
                <div className=\"flex items-center\">
                  <Clock className=\"w-5 h-5 text-blue-600 mr-3\" />
                  <span className=\"text-gray-900\">Redução MTTR</span>
                </div>
                <span className=\"font-semibold text-green-600\">-32%</span>
              </div>
              
              <div className=\"flex items-center justify-between p-3 border border-gray-200 rounded-lg\">
                <div className=\"flex items-center\">
                  <RefreshCw className=\"w-5 h-5 text-green-600 mr-3\" />
                  <span className=\"text-gray-900\">Redução Reincidência</span>
                </div>
                <span className=\"font-semibold text-green-600\">-28%</span>
              </div>
              
              <div className=\"flex items-center justify-between p-3 border border-gray-200 rounded-lg\">
                <div className=\"flex items-center\">
                  <MessageSquare className=\"w-5 h-5 text-purple-600 mr-3\" />
                  <span className=\"text-gray-900\">Melhoria Comunicação</span>
                </div>
                <span className=\"font-semibold text-green-600\">+45%</span>
              </div>
              
              <div className=\"flex items-center justify-between p-3 border border-gray-200 rounded-lg\">
                <div className=\"flex items-center\">
                  <ThumbsUp className=\"w-5 h-5 text-yellow-600 mr-3\" />
                  <span className=\"text-gray-900\">Aumento Satisfação</span>
                </div>
                <span className=\"font-semibold text-green-600\">+38%</span>
              </div>
              
              <div className=\"flex items-center justify-between p-3 border border-gray-200 rounded-lg\">
                <div className=\"flex items-center\">
                  <Eye className=\"w-5 h-5 text-indigo-600 mr-3\" />
                  <span className=\"text-gray-900\">Transparência</span>
                </div>
                <span className=\"font-semibold text-green-600\">+52%</span>
              </div>
            </div>
          </div>
        </div>
        
        {/* ROI por Tenant */}
        <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-6\">
          <h3 className=\"text-lg font-semibold text-gray-900 mb-4\">ROI por Tenant</h3>
          <div className=\"overflow-x-auto\">
            <table className=\"min-w-full divide-y divide-gray-200\">
              <thead className=\"bg-gray-50\">
                <tr>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">Tenant</th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">Investimento</th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">Economia</th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">ROI</th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">Payback</th>
                  <th className=\"px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider\">NPS</th>
                </tr>
              </thead>
              <tbody className=\"bg-white divide-y divide-gray-200\">
                {tenants.slice(0, 4).map((tenant) => {
                  const economia = tenant.economia_estimada;
                  const investimento = tenant.mrr;
                  const roi = (economia / investimento) * 100;
                  const payback = 12 / (roi / 100);
                  
                  return (
                    <tr key={tenant.id} className=\"hover:bg-gray-50\">
                      <td className=\"px-6 py-4 whitespace-nowrap\">
                        <div className=\"text-sm font-medium text-gray-900\">{tenant.nome}</div>
                        <div className=\"text-sm text-gray-500\">{tenant.numero_unidades} unidades</div>
                      </td>
                      <td className=\"px-6 py-4 whitespace-nowrap text-sm text-gray-900\">
                        {formatCurrency(investimento)}
                      </td>
                      <td className=\"px-6 py-4 whitespace-nowrap text-sm text-gray-900\">
                        {formatCurrency(economia)}
                      </td>
                      <td className=\"px-6 py-4 whitespace-nowrap\">
                        <span className={`text-sm font-medium ${roi >= 150 ? 'text-green-600' : roi >= 100 ? 'text-yellow-600' : 'text-red-600'}`}>
                          {formatPercent(roi)}
                        </span>
                      </td>
                      <td className=\"px-6 py-4 whitespace-nowrap text-sm text-gray-900\">
                        {payback.toFixed(1)} meses
                      </td>
                      <td className=\"px-6 py-4 whitespace-nowrap\">
                        <div className=\"flex items-center\">
                          <Star className=\"w-4 h-4 text-yellow-400 mr-1\" />
                          <span className=\"text-sm text-gray-900\">{tenant.nps_score}</span>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    );
  };
  
  // ===============================
  // COMPONENTE AUDITORIA
  // ===============================
  
  const Auditoria = () => {
    const [auditFilters, setAuditFilters] = useState({
      tenant: '',
      action: '',
      dateFrom: '',
      dateTo: ''
    });
    
    // Dados simulados de auditoria
    const mockAuditLogs = [
      {
        id: 'audit_001',
        timestamp: new Date(Date.now() - 1000 * 60 * 30).toISOString(),
        actor: 'admin_master',
        action: 'tenant_updated',
        tenant_id: 'tenant_001',
        tenant_name: 'Residencial Jardim das Flores',
        details: 'Status alterado de active para suspended',
        ip_address: '192.168.1.100',
        severity: 'warning'
      },
      {
        id: 'audit_002',
        timestamp: new Date(Date.now() - 1000 * 60 * 60 * 2).toISOString(),
        actor: 'admin_comercial',
        action: 'plan_changed',
        tenant_id: 'tenant_002',
        tenant_name: 'Condomínio Vista Verde',
        details: 'Plano alterado de Starter para Pro',
        ip_address: '192.168.1.101',
        severity: 'info'
      },
      {
        id: 'audit_003',
        timestamp: new Date(Date.now() - 1000 * 60 * 60 * 4).toISOString(),
        actor: 'admin_master',
        action: 'plan_created',
        tenant_id: null,
        tenant_name: null,
        details: 'Novo plano Enterprise Plus criado',
        ip_address: '192.168.1.100',
        severity: 'info'
      },
      {
        id: 'audit_004',
        timestamp: new Date(Date.now() - 1000 * 60 * 60 * 6).toISOString(),
        actor: 'admin_financeiro',
        action: 'billing_updated',
        tenant_id: 'tenant_003',
        tenant_name: 'Edifício Central Park',
        details: 'Fatura processada com sucesso',
        ip_address: '192.168.1.102',
        severity: 'info'
      },
      {
        id: 'audit_005',
        timestamp: new Date(Date.now() - 1000 * 60 * 60 * 8).toISOString(),
        actor: 'admin_master',
        action: 'tenant_suspended',
        tenant_id: 'tenant_004',
        tenant_name: 'Residencial Boa Vista',
        details: 'Tenant suspenso por inadimplência',
        ip_address: '192.168.1.100',
        severity: 'error'
      }
    ];
    
    const getSeverityColor = (severity) => {
      const colors = {
        info: 'text-blue-600 bg-blue-100',
        warning: 'text-yellow-600 bg-yellow-100',
        error: 'text-red-600 bg-red-100',
        success: 'text-green-600 bg-green-100'
      };
      return colors[severity] || 'text-gray-600 bg-gray-100';
    };
    
    const getSeverityIcon = (severity) => {
      const icons = {
        info: Info,
        warning: AlertTriangle,
        error: XCircle,
        success: CheckCircle
      };
      const Icon = icons[severity] || Info;
      return <Icon className=\"w-4 h-4\" />;
    };
    
    return (
      <div className=\"space-y-6\">
        {/* Header */}
        <div className=\"flex items-center justify-between\">
          <div>
            <h2 className=\"text-2xl font-bold text-gray-900\">Auditoria e Compliance</h2>
            <p className=\"text-gray-600\">Logs de auditoria e trilha de ações administrativas</p>
          </div>
          <div className=\"flex space-x-3\">
            <button className=\"flex items-center px-4 py-2 bg-white border border-gray-300 rounded-lg hover:bg-gray-50\">
              <Download className=\"w-4 h-4 mr-2\" />
              Exportar Logs
            </button>
            <button className=\"flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700\">
              <RefreshCw className=\"w-4 h-4 mr-2\" />
              Atualizar
            </button>
          </div>
        </div>
        
        {/* Filtros */}
        <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-4\">
          <div className=\"grid grid-cols-1 md:grid-cols-4 gap-4\">
            <div>
              <label className=\"block text-sm font-medium text-gray-700 mb-1\">Tenant</label>
              <select 
                value={auditFilters.tenant}
                onChange={(e) => setAuditFilters({...auditFilters, tenant: e.target.value})}
                className=\"w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500\"
              >
                <option value=\"\">Todos</option>
                {tenants.map(tenant => (
                  <option key={tenant.id} value={tenant.id}>{tenant.nome}</option>
                ))}
              </select>
            </div>
            <div>
              <label className=\"block text-sm font-medium text-gray-700 mb-1\">Ação</label>
              <select 
                value={auditFilters.action}
                onChange={(e) => setAuditFilters({...auditFilters, action: e.target.value})}
                className=\"w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500\"
              >
                <option value=\"\">Todas</option>
                <option value=\"tenant_updated\">Tenant Atualizado</option>
                <option value=\"plan_changed\">Plano Alterado</option>
                <option value=\"tenant_suspended\">Tenant Suspenso</option>
                <option value=\"billing_updated\">Faturamento</option>
              </select>
            </div>
            <div>
              <label className=\"block text-sm font-medium text-gray-700 mb-1\">Data Inicial</label>
              <input
                type=\"date\"
                value={auditFilters.dateFrom}
                onChange={(e) => setAuditFilters({...auditFilters, dateFrom: e.target.value})}
                className=\"w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500\"
              />
            </div>
            <div>
              <label className=\"block text-sm font-medium text-gray-700 mb-1\">Data Final</label>
              <input
                type=\"date\"
                value={auditFilters.dateTo}
                onChange={(e) => setAuditFilters({...auditFilters, dateTo: e.target.value})}
                className=\"w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500\"
              />
            </div>
          </div>
        </div>
        
        {/* Timeline de Auditoria */}
        <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-6\">
          <h3 className=\"text-lg font-semibold text-gray-900 mb-4\">Timeline de Ações</h3>
          <div className=\"space-y-4\">
            {mockAuditLogs.map((log, index) => (
              <div key={log.id} className=\"flex items-start space-x-4 p-4 border border-gray-200 rounded-lg hover:bg-gray-50\">
                <div className={`p-2 rounded-full ${getSeverityColor(log.severity)}`}>
                  {getSeverityIcon(log.severity)}
                </div>
                <div className=\"flex-1 min-w-0\">
                  <div className=\"flex items-center justify-between\">
                    <div className=\"flex items-center space-x-2\">
                      <span className=\"text-sm font-medium text-gray-900\">{log.actor}</span>
                      <span className=\"text-sm text-gray-500\">•</span>
                      <span className=\"text-sm text-gray-500\">{log.action}</span>
                      {log.tenant_name && (
                        <>
                          <span className=\"text-sm text-gray-500\">•</span>
                          <span className=\"text-sm text-blue-600\">{log.tenant_name}</span>
                        </>
                      )}
                    </div>
                    <span className=\"text-xs text-gray-500\">
                      {new Date(log.timestamp).toLocaleString('pt-BR')}
                    </span>
                  </div>
                  <p className=\"text-sm text-gray-600 mt-1\">{log.details}</p>
                  <div className=\"flex items-center space-x-4 mt-2 text-xs text-gray-500\">
                    <span>IP: {log.ip_address}</span>
                    <span>ID: {log.id}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
        
        {/* Estatísticas de Auditoria */}
        <div className=\"grid grid-cols-1 md:grid-cols-4 gap-6\">
          <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-4\">
            <div className=\"flex items-center\">
              <FileText className=\"w-8 h-8 text-blue-600\" />
              <div className=\"ml-3\">
                <p className=\"text-sm font-medium text-gray-600\">Total de Logs</p>
                <p className=\"text-lg font-bold text-gray-900\">1,247</p>
              </div>
            </div>
          </div>
          <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-4\">
            <div className=\"flex items-center\">
              <AlertTriangle className=\"w-8 h-8 text-yellow-600\" />
              <div className=\"ml-3\">
                <p className=\"text-sm font-medium text-gray-600\">Alertas</p>
                <p className=\"text-lg font-bold text-gray-900\">23</p>
              </div>
            </div>
          </div>
          <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-4\">
            <div className=\"flex items-center\">
              <XCircle className=\"w-8 h-8 text-red-600\" />
              <div className=\"ml-3\">
                <p className=\"text-sm font-medium text-gray-600\">Erros</p>
                <p className=\"text-lg font-bold text-gray-900\">5</p>
              </div>
            </div>
          </div>
          <div className=\"bg-white rounded-lg shadow-sm border border-gray-200 p-4\">
            <div className=\"flex items-center\">
              <Shield className=\"w-8 h-8 text-green-600\" />
              <div className=\"ml-3\">
                <p className=\"text-sm font-medium text-gray-600\">Compliance</p>
                <p className=\"text-lg font-bold text-gray-900\">98.5%</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  };
  
  // ===============================
  // RENDERIZAÇÃO PRINCIPAL
  // ===============================
  
  const renderContent = () => {
    switch (activeTab) {
      case 'dashboard':
        return <DashboardExecutivo />;
      case 'tenants':
        return <GestaoTenants />;
      case 'planos':
        return <GestaoPlanos />;
      case 'economics':
        return <UnitEconomics />;
      case 'roi':
        return <ROIValor />;
      case 'auditoria':
        return <Auditoria />;
      default:
        return <DashboardExecutivo />;
    }
  };
  
  if (loading) {
    return (
      <div className=\"flex items-center justify-center h-64\">
        <div className=\"animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600\"></div>
      </div>
    );
  }
  
  if (error) {
    return (
      <div className=\"bg-red-50 border border-red-200 rounded-lg p-4\">
        <div className=\"flex\">
          <XCircle className=\"h-5 w-5 text-red-400\" />
          <div className=\"ml-3\">
            <h3 className=\"text-sm font-medium text-red-800\">Erro</h3>
            <div className=\"mt-2 text-sm text-red-700\">{error}</div>
          </div>
        </div>
      </div>
    );
  }
  
  return (
    <div className=\"min-h-screen bg-gray-50\">
      {/* Header */}
      <div className=\"bg-white shadow-sm border-b border-gray-200\">
        <div className=\"max-w-7xl mx-auto px-4 sm:px-6 lg:px-8\">
          <div className=\"flex items-center justify-between h-16\">
            <div className=\"flex items-center\">
              <button
                onClick={onBack}
                className=\"flex items-center text-gray-600 hover:text-gray-900 mr-4\"
              >
                <ChevronRight className=\"w-5 h-5 transform rotate-180\" />
                <span className=\"ml-1\">Voltar</span>
              </button>
              <div className=\"flex items-center\">
                <Crown className=\"w-8 h-8 text-yellow-600 mr-3\" />
                <div>
                  <h1 className=\"text-xl font-bold text-gray-900\">Admin Master</h1>
                  <p className=\"text-sm text-gray-500\">Painel Estratégico Executivo</p>
                </div>
              </div>
            </div>
            <div className=\"flex items-center space-x-4\">
              <div className=\"text-right\">
                <p className=\"text-sm font-medium text-gray-900\">{user?.name || 'Admin Master'}</p>
                <p className=\"text-xs text-gray-500\">Acesso Total</p>
              </div>
              <div className=\"w-8 h-8 bg-yellow-600 rounded-full flex items-center justify-center\">
                <Crown className=\"w-5 h-5 text-white\" />
              </div>
            </div>
          </div>
        </div>
      </div>
      
      {/* Navigation Tabs */}
      <div className=\"bg-white border-b border-gray-200\">
        <div className=\"max-w-7xl mx-auto px-4 sm:px-6 lg:px-8\">
          <nav className=\"flex space-x-8\" aria-label=\"Tabs\">
            {[
              { id: 'dashboard', name: 'Dashboard', icon: BarChart3 },
              { id: 'tenants', name: 'Tenants', icon: Building2 },
              { id: 'planos', name: 'Planos', icon: Settings },
              { id: 'economics', name: 'Unit Economics', icon: DollarSign },
              { id: 'roi', name: 'ROI & Valor', icon: TrendingUp },
              { id: 'auditoria', name: 'Auditoria', icon: Shield }
            ].map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`${
                    activeTab === tab.id
                      ? 'border-blue-500 text-blue-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  } whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm flex items-center`}
                >
                  <Icon className=\"w-4 h-4 mr-2\" />
                  {tab.name}
                </button>
              );
            })}
          </nav>
        </div>
      </div>
      
      {/* Content */}
      <div className=\"max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8\">
        {renderContent()}
      </div>
    </div>
  );
};

export default AdminMasterModule;

