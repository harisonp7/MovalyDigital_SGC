import React, { useState, useEffect } from 'react';
import { 
  Phone, Users, Settings, QrCode, Plus, Search, Filter, 
  Clock, AlertTriangle, CheckCircle, XCircle, Eye, Edit,
  MessageSquare, Paperclip, Calendar, BarChart3, Download,
  Wrench, Building, MapPin, Star, Bell, FileText, Camera,
  Mic, Upload, Send, ArrowLeft, RefreshCw, Trash2
} from 'lucide-react';

const ChamadosModule = ({ user, onBack }) => {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [chamados, setChamados] = useState([]);
  const [tecnicos, setTecnicos] = useState([]);
  const [ativos, setAtivos] = useState([]);
  const [kpis, setKpis] = useState({});
  const [loading, setLoading] = useState(false);
  const [selectedChamado, setSelectedChamado] = useState(null);
  const [showModal, setShowModal] = useState(false);
  const [modalType, setModalType] = useState('');
  const [formData, setFormData] = useState({});
  const [filters, setFilters] = useState({
    status: '',
    tecnico: '',
    ativo: '',
    prioridade: ''
  });

  // Dados mockados para demonstração
  const mockKpis = {
    total_chamados: 156,
    chamados_abertos: 23,
    sla_cumprimento: 87.5,
    chamados_por_status: [
      { status: 'novo', total: 8 },
      { status: 'em_atendimento', total: 15 },
      { status: 'resolvido', total: 98 },
      { status: 'fechado', total: 35 }
    ],
    chamados_por_ativo: [
      { ativo: 'Elevador A', tipo: 'elevador', total: 12 },
      { ativo: 'Portão Principal', tipo: 'portao', total: 8 },
      { ativo: 'Bomba Piscina', tipo: 'bomba', total: 6 }
    ]
  };

  const mockChamados = [
    {
      id: 1,
      protocolo: 'CH-2025-A1B2C3',
      ativo: { nome: 'Elevador A', tipo: 'elevador', localizacao: 'Bloco A - Térreo' },
      tecnico: { nome: 'João Silva', empresa: 'TecElevadores' },
      status: 'em_atendimento',
      prioridade: 'alta',
      descricao: 'Elevador travado entre 4º e 5º andar',
      morador_nome: 'Ana Santos',
      morador_unidade: 'A-502',
      created_at: '2025-08-26T10:30:00',
      iniciado_em: '2025-08-26T11:00:00'
    },
    {
      id: 2,
      protocolo: 'CH-2025-D4E5F6',
      ativo: { nome: 'Portão Principal', tipo: 'portao', localizacao: 'Entrada Principal' },
      tecnico: { nome: 'Carlos Lima', empresa: 'AutoPortões' },
      status: 'novo',
      prioridade: 'media',
      descricao: 'Portão não abre com controle remoto',
      morador_nome: 'Pedro Costa',
      morador_unidade: 'B-301',
      created_at: '2025-08-26T14:15:00'
    }
  ];

  const mockTecnicos = [
    {
      id: 1,
      nome: 'João Silva',
      empresa: 'TecElevadores',
      especialidades: ['elevador', 'escada_rolante'],
      email: 'joao@tecelevadores.com',
      whatsapp: '+5511999999999',
      ativo: true,
      sla_base_minutos: 240
    },
    {
      id: 2,
      nome: 'Carlos Lima',
      empresa: 'AutoPortões',
      especialidades: ['portao', 'interfone'],
      email: 'carlos@autoportoes.com',
      whatsapp: '+5511888888888',
      ativo: true,
      sla_base_minutos: 180
    }
  ];

  const mockAtivos = [
    {
      id: 1,
      nome: 'Elevador A',
      tipo: 'elevador',
      localizacao: 'Bloco A - Térreo',
      criticidade: 'alta',
      qr_slug: 'residencial-sol/elevador/EV-A-01',
      ativo: true
    },
    {
      id: 2,
      nome: 'Portão Principal',
      tipo: 'portao',
      localizacao: 'Entrada Principal',
      criticidade: 'media',
      qr_slug: 'residencial-sol/portao/PT-01',
      ativo: true
    }
  ];

  useEffect(() => {
    loadData();
  }, [activeTab]);

  const loadData = async () => {
    setLoading(true);
    try {
      // Simular carregamento de dados
      await new Promise(resolve => setTimeout(resolve, 500));
      
      setKpis(mockKpis);
      setChamados(mockChamados);
      setTecnicos(mockTecnicos);
      setAtivos(mockAtivos);
    } catch (error) {
      console.error('Erro ao carregar dados:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      'novo': 'bg-blue-100 text-blue-800',
      'em_triagem': 'bg-yellow-100 text-yellow-800',
      'em_atendimento': 'bg-orange-100 text-orange-800',
      'aguardando_material': 'bg-purple-100 text-purple-800',
      'agendado': 'bg-indigo-100 text-indigo-800',
      'resolvido': 'bg-green-100 text-green-800',
      'fechado': 'bg-gray-100 text-gray-800',
      'cancelado': 'bg-red-100 text-red-800'
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  const getPriorityColor = (prioridade) => {
    const colors = {
      'baixa': 'text-green-600',
      'media': 'text-yellow-600',
      'alta': 'text-orange-600',
      'critica': 'text-red-600'
    };
    return colors[prioridade] || 'text-gray-600';
  };

  const openModal = (type, data = {}) => {
    setModalType(type);
    setFormData(data);
    setShowModal(true);
  };

  const closeModal = () => {
    setShowModal(false);
    setModalType('');
    setFormData({});
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      // Simular envio
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      closeModal();
      loadData();
      
      // Mostrar sucesso
      alert('Operação realizada com sucesso!');
    } catch (error) {
      alert('Erro ao realizar operação');
    } finally {
      setLoading(false);
    }
  };

  const renderDashboard = () => (
    <div className="space-y-6">
      {/* KPIs */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <Phone className="h-8 w-8 text-blue-600" />
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total de Chamados</p>
              <p className="text-2xl font-bold text-gray-900">{kpis.total_chamados || 0}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <Clock className="h-8 w-8 text-orange-600" />
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Chamados Abertos</p>
              <p className="text-2xl font-bold text-gray-900">{kpis.chamados_abertos || 0}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <CheckCircle className="h-8 w-8 text-green-600" />
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">SLA Cumprimento</p>
              <p className="text-2xl font-bold text-gray-900">{kpis.sla_cumprimento || 0}%</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <BarChart3 className="h-8 w-8 text-purple-600" />
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Média Resolução</p>
              <p className="text-2xl font-bold text-gray-900">3.2h</p>
            </div>
          </div>
        </div>
      </div>

      {/* Filtros */}
      <div className="bg-white p-4 rounded-lg shadow">
        <div className="flex flex-wrap gap-4">
          <select 
            value={filters.status} 
            onChange={(e) => setFilters({...filters, status: e.target.value})}
            className="border rounded-md px-3 py-2"
          >
            <option value="">Todos os Status</option>
            <option value="novo">Novo</option>
            <option value="em_atendimento">Em Atendimento</option>
            <option value="resolvido">Resolvido</option>
            <option value="fechado">Fechado</option>
          </select>

          <select 
            value={filters.prioridade} 
            onChange={(e) => setFilters({...filters, prioridade: e.target.value})}
            className="border rounded-md px-3 py-2"
          >
            <option value="">Todas as Prioridades</option>
            <option value="baixa">Baixa</option>
            <option value="media">Média</option>
            <option value="alta">Alta</option>
            <option value="critica">Crítica</option>
          </select>

          <button
            onClick={loadData}
            className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 flex items-center"
          >
            <RefreshCw className="h-4 w-4 mr-2" />
            Atualizar
          </button>
        </div>
      </div>

      {/* Lista de Chamados */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Chamados Recentes</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Protocolo
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Ativo
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Prioridade
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Técnico
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Criado em
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Ações
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {chamados.map((chamado) => (
                <tr key={chamado.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    {chamado.protocolo}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div>
                      <div className="text-sm font-medium text-gray-900">{chamado.ativo.nome}</div>
                      <div className="text-sm text-gray-500">{chamado.ativo.localizacao}</div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getStatusColor(chamado.status)}`}>
                      {chamado.status.replace('_', ' ')}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`text-sm font-medium ${getPriorityColor(chamado.prioridade)}`}>
                      {chamado.prioridade}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900">{chamado.tecnico?.nome || 'Não atribuído'}</div>
                    <div className="text-sm text-gray-500">{chamado.tecnico?.empresa}</div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {new Date(chamado.created_at).toLocaleString('pt-BR')}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <button
                      onClick={() => setSelectedChamado(chamado)}
                      className="text-blue-600 hover:text-blue-900 mr-3"
                    >
                      <Eye className="h-4 w-4" />
                    </button>
                    <button
                      onClick={() => openModal('editChamado', chamado)}
                      className="text-green-600 hover:text-green-900"
                    >
                      <Edit className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );

  const renderTecnicos = () => (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h3 className="text-lg font-medium text-gray-900">Gestão de Técnicos</h3>
        <button
          onClick={() => openModal('createTecnico')}
          className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 flex items-center"
        >
          <Plus className="h-4 w-4 mr-2" />
          Novo Técnico
        </button>
      </div>

      <div className="bg-white rounded-lg shadow">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Nome
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Empresa
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Especialidades
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Contato
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  SLA Base
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Ações
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {tecnicos.map((tecnico) => (
                <tr key={tecnico.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    {tecnico.nome}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {tecnico.empresa}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex flex-wrap gap-1">
                      {tecnico.especialidades.map((esp, index) => (
                        <span key={index} className="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800">
                          {esp}
                        </span>
                      ))}
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900">{tecnico.email}</div>
                    <div className="text-sm text-gray-500">{tecnico.whatsapp}</div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {Math.floor(tecnico.sla_base_minutos / 60)}h
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                      tecnico.ativo ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                    }`}>
                      {tecnico.ativo ? 'Ativo' : 'Inativo'}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <button
                      onClick={() => openModal('editTecnico', tecnico)}
                      className="text-blue-600 hover:text-blue-900 mr-3"
                    >
                      <Edit className="h-4 w-4" />
                    </button>
                    <button
                      onClick={() => openModal('deleteTecnico', tecnico)}
                      className="text-red-600 hover:text-red-900"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );

  const renderAtivos = () => (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h3 className="text-lg font-medium text-gray-900">Gestão de Ativos</h3>
        <button
          onClick={() => openModal('createAtivo')}
          className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 flex items-center"
        >
          <Plus className="h-4 w-4 mr-2" />
          Novo Ativo
        </button>
      </div>

      <div className="bg-white rounded-lg shadow">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Nome
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Tipo
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Localização
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Criticidade
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  QR Code
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Ações
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {ativos.map((ativo) => (
                <tr key={ativo.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    {ativo.nome}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-gray-100 text-gray-800">
                      {ativo.tipo}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {ativo.localizacao}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`text-sm font-medium ${getPriorityColor(ativo.criticidade)}`}>
                      {ativo.criticidade}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <button
                      onClick={() => openModal('qrCode', ativo)}
                      className="text-blue-600 hover:text-blue-900 flex items-center"
                    >
                      <QrCode className="h-4 w-4 mr-1" />
                      Ver QR
                    </button>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                      ativo.ativo ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                    }`}>
                      {ativo.ativo ? 'Ativo' : 'Inativo'}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <button
                      onClick={() => openModal('editAtivo', ativo)}
                      className="text-blue-600 hover:text-blue-900 mr-3"
                    >
                      <Edit className="h-4 w-4" />
                    </button>
                    <button
                      onClick={() => openModal('deleteAtivo', ativo)}
                      className="text-red-600 hover:text-red-900"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );

  const renderModal = () => {
    if (!showModal) return null;

    return (
      <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
        <div className="relative top-20 mx-auto p-5 border w-11/12 md:w-3/4 lg:w-1/2 shadow-lg rounded-md bg-white">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-lg font-medium text-gray-900">
              {modalType === 'createTecnico' && 'Novo Técnico'}
              {modalType === 'editTecnico' && 'Editar Técnico'}
              {modalType === 'createAtivo' && 'Novo Ativo'}
              {modalType === 'editAtivo' && 'Editar Ativo'}
              {modalType === 'qrCode' && 'QR Code do Ativo'}
            </h3>
            <button onClick={closeModal} className="text-gray-400 hover:text-gray-600">
              <XCircle className="h-6 w-6" />
            </button>
          </div>

          {modalType === 'qrCode' ? (
            <div className="text-center space-y-4">
              <div className="bg-gray-100 p-8 rounded-lg">
                <QrCode className="h-32 w-32 mx-auto text-gray-400" />
                <p className="mt-4 text-sm text-gray-600">QR Code para {formData.nome}</p>
              </div>
              <div className="space-y-2">
                <p className="text-sm"><strong>Slug:</strong> {formData.qr_slug}</p>
                <p className="text-sm"><strong>URL:</strong> https://movaly.com/public/chamados/{formData.qr_slug}</p>
              </div>
              <div className="flex justify-center space-x-4">
                <button className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 flex items-center">
                  <Download className="h-4 w-4 mr-2" />
                  Baixar PNG
                </button>
                <button className="bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700 flex items-center">
                  <FileText className="h-4 w-4 mr-2" />
                  Baixar PDF
                </button>
              </div>
            </div>
          ) : (
            <form onSubmit={handleSubmit} className="space-y-4">
              {(modalType === 'createTecnico' || modalType === 'editTecnico') && (
                <>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Nome</label>
                    <input
                      type="text"
                      value={formData.nome || ''}
                      onChange={(e) => setFormData({...formData, nome: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Empresa</label>
                    <input
                      type="text"
                      value={formData.empresa || ''}
                      onChange={(e) => setFormData({...formData, empresa: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Email</label>
                    <input
                      type="email"
                      value={formData.email || ''}
                      onChange={(e) => setFormData({...formData, email: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">WhatsApp</label>
                    <input
                      type="text"
                      value={formData.whatsapp || ''}
                      onChange={(e) => setFormData({...formData, whatsapp: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"
                    />
                  </div>
                </>
              )}

              {(modalType === 'createAtivo' || modalType === 'editAtivo') && (
                <>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Nome</label>
                    <input
                      type="text"
                      value={formData.nome || ''}
                      onChange={(e) => setFormData({...formData, nome: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Tipo</label>
                    <select
                      value={formData.tipo || ''}
                      onChange={(e) => setFormData({...formData, tipo: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"
                      required
                    >
                      <option value="">Selecione o tipo</option>
                      <option value="elevador">Elevador</option>
                      <option value="portao">Portão</option>
                      <option value="bomba">Bomba</option>
                      <option value="iluminacao">Iluminação</option>
                      <option value="interfone">Interfone</option>
                      <option value="camera">Câmera</option>
                      <option value="piscina">Piscina</option>
                      <option value="playground">Playground</option>
                      <option value="outro">Outro</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Localização</label>
                    <input
                      type="text"
                      value={formData.localizacao || ''}
                      onChange={(e) => setFormData({...formData, localizacao: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Criticidade</label>
                    <select
                      value={formData.criticidade || ''}
                      onChange={(e) => setFormData({...formData, criticidade: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"
                      required
                    >
                      <option value="">Selecione a criticidade</option>
                      <option value="baixa">Baixa</option>
                      <option value="media">Média</option>
                      <option value="alta">Alta</option>
                      <option value="critica">Crítica</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Instruções</label>
                    <textarea
                      value={formData.instrucoes || ''}
                      onChange={(e) => setFormData({...formData, instrucoes: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"
                      rows="3"
                    />
                  </div>
                </>
              )}

              <div className="flex justify-end space-x-4 pt-4">
                <button
                  type="button"
                  onClick={closeModal}
                  className="bg-gray-300 text-gray-700 px-4 py-2 rounded-md hover:bg-gray-400"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={loading}
                  className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 disabled:opacity-50"
                >
                  {loading ? 'Salvando...' : 'Salvar'}
                </button>
              </div>
            </form>
          )}
        </div>
      </div>
    );
  };

  const renderChamadoDetail = () => {
    if (!selectedChamado) return null;

    return (
      <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
        <div className="relative top-10 mx-auto p-5 border w-11/12 md:w-4/5 lg:w-3/4 shadow-lg rounded-md bg-white">
          <div className="flex justify-between items-center mb-6">
            <h3 className="text-xl font-medium text-gray-900">
              Chamado {selectedChamado.protocolo}
            </h3>
            <button 
              onClick={() => setSelectedChamado(null)} 
              className="text-gray-400 hover:text-gray-600"
            >
              <XCircle className="h-6 w-6" />
            </button>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Informações Principais */}
            <div className="lg:col-span-2 space-y-6">
              <div className="bg-gray-50 p-4 rounded-lg">
                <h4 className="font-medium text-gray-900 mb-3">Informações do Chamado</h4>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <span className="text-gray-600">Status:</span>
                    <span className={`ml-2 px-2 py-1 rounded-full text-xs ${getStatusColor(selectedChamado.status)}`}>
                      {selectedChamado.status.replace('_', ' ')}
                    </span>
                  </div>
                  <div>
                    <span className="text-gray-600">Prioridade:</span>
                    <span className={`ml-2 font-medium ${getPriorityColor(selectedChamado.prioridade)}`}>
                      {selectedChamado.prioridade}
                    </span>
                  </div>
                  <div>
                    <span className="text-gray-600">Ativo:</span>
                    <span className="ml-2 text-gray-900">{selectedChamado.ativo.nome}</span>
                  </div>
                  <div>
                    <span className="text-gray-600">Localização:</span>
                    <span className="ml-2 text-gray-900">{selectedChamado.ativo.localizacao}</span>
                  </div>
                  <div>
                    <span className="text-gray-600">Morador:</span>
                    <span className="ml-2 text-gray-900">{selectedChamado.morador_nome}</span>
                  </div>
                  <div>
                    <span className="text-gray-600">Unidade:</span>
                    <span className="ml-2 text-gray-900">{selectedChamado.morador_unidade}</span>
                  </div>
                </div>
              </div>

              <div className="bg-white border rounded-lg p-4">
                <h4 className="font-medium text-gray-900 mb-3">Descrição do Problema</h4>
                <p className="text-gray-700">{selectedChamado.descricao}</p>
              </div>

              <div className="bg-white border rounded-lg p-4">
                <h4 className="font-medium text-gray-900 mb-3">Timeline</h4>
                <div className="space-y-3">
                  <div className="flex items-start space-x-3">
                    <div className="flex-shrink-0 w-2 h-2 bg-blue-600 rounded-full mt-2"></div>
                    <div>
                      <p className="text-sm text-gray-900">Chamado criado</p>
                      <p className="text-xs text-gray-500">
                        {new Date(selectedChamado.created_at).toLocaleString('pt-BR')}
                      </p>
                    </div>
                  </div>
                  {selectedChamado.iniciado_em && (
                    <div className="flex items-start space-x-3">
                      <div className="flex-shrink-0 w-2 h-2 bg-orange-600 rounded-full mt-2"></div>
                      <div>
                        <p className="text-sm text-gray-900">Atendimento iniciado</p>
                        <p className="text-xs text-gray-500">
                          {new Date(selectedChamado.iniciado_em).toLocaleString('pt-BR')}
                        </p>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Sidebar */}
            <div className="space-y-6">
              <div className="bg-white border rounded-lg p-4">
                <h4 className="font-medium text-gray-900 mb-3">Técnico Responsável</h4>
                {selectedChamado.tecnico ? (
                  <div className="space-y-2">
                    <p className="text-sm text-gray-900">{selectedChamado.tecnico.nome}</p>
                    <p className="text-xs text-gray-500">{selectedChamado.tecnico.empresa}</p>
                  </div>
                ) : (
                  <p className="text-sm text-gray-500">Não atribuído</p>
                )}
              </div>

              <div className="bg-white border rounded-lg p-4">
                <h4 className="font-medium text-gray-900 mb-3">Ações</h4>
                <div className="space-y-2">
                  <button className="w-full bg-blue-600 text-white px-3 py-2 rounded-md text-sm hover:bg-blue-700">
                    Atualizar Status
                  </button>
                  <button className="w-full bg-green-600 text-white px-3 py-2 rounded-md text-sm hover:bg-green-700">
                    Adicionar Comentário
                  </button>
                  <button className="w-full bg-purple-600 text-white px-3 py-2 rounded-md text-sm hover:bg-purple-700">
                    Reatribuir Técnico
                  </button>
                </div>
              </div>

              <div className="bg-white border rounded-lg p-4">
                <h4 className="font-medium text-gray-900 mb-3">Anexos</h4>
                <div className="space-y-2">
                  <div className="flex items-center space-x-2 text-sm">
                    <Camera className="h-4 w-4 text-gray-400" />
                    <span className="text-gray-600">foto_problema.jpg</span>
                  </div>
                  <div className="flex items-center space-x-2 text-sm">
                    <Mic className="h-4 w-4 text-gray-400" />
                    <span className="text-gray-600">audio_descricao.mp3</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Gestão de Chamados</h2>
          <p className="text-gray-600">Sistema completo de manutenção por QR Code</p>
        </div>
        <button
          onClick={onBack}
          className="bg-gray-600 text-white px-4 py-2 rounded-md hover:bg-gray-700 flex items-center"
        >
          <ArrowLeft className="h-4 w-4 mr-2" />
          Voltar
        </button>
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          <button
            onClick={() => setActiveTab('dashboard')}
            className={`py-2 px-1 border-b-2 font-medium text-sm ${
              activeTab === 'dashboard'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            <BarChart3 className="h-4 w-4 inline mr-2" />
            Dashboard
          </button>
          <button
            onClick={() => setActiveTab('tecnicos')}
            className={`py-2 px-1 border-b-2 font-medium text-sm ${
              activeTab === 'tecnicos'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            <Users className="h-4 w-4 inline mr-2" />
            Técnicos
          </button>
          <button
            onClick={() => setActiveTab('ativos')}
            className={`py-2 px-1 border-b-2 font-medium text-sm ${
              activeTab === 'ativos'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            <Settings className="h-4 w-4 inline mr-2" />
            Ativos
          </button>
        </nav>
      </div>

      {/* Content */}
      {loading ? (
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        </div>
      ) : (
        <>
          {activeTab === 'dashboard' && renderDashboard()}
          {activeTab === 'tecnicos' && renderTecnicos()}
          {activeTab === 'ativos' && renderAtivos()}
        </>
      )}

      {/* Modals */}
      {renderModal()}
      {renderChamadoDetail()}
    </div>
  );
};

export default ChamadosModule;

