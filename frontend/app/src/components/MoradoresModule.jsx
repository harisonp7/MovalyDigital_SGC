import React, { useState, useEffect } from 'react';
import { 
  Users, 
  Plus, 
  Search, 
  Edit, 
  Trash2, 
  Home, 
  Phone,
  Mail,
  UserCheck,
  Eye,
  CheckCircle,
  XCircle,
  Building2,
  Award
} from 'lucide-react';

const MoradoresModule = () => {
  const [moradores, setMoradores] = useState([]);
  const [condominios, setCondominios] = useState([]);
  const [unidades, setUnidades] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [modalType, setModalType] = useState('create');
  const [selectedMorador, setSelectedMorador] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filters, setFilters] = useState({
    condominio_id: '',
    tipo_morador: '',
    status: '',
    elegivel_sorteio: ''
  });
  const [formData, setFormData] = useState({
    nome_completo: '',
    cpf: '',
    rg: '',
    data_nascimento: '',
    email: '',
    telefone: '',
    telefone_whatsapp: '',
    tipo_morador: 'proprietario',
    unidade_id: '',
    data_inicio_moradia: '',
    data_fim_moradia: '',
    elegivel_sorteio: true,
    vagas_permitidas: 1,
    observacoes: ''
  });

  // Simular dados para demonstração
  useEffect(() => {
    setTimeout(() => {
      setCondominios([
        { id: 1, nome: 'Residencial Jardim das Flores' },
        { id: 2, nome: 'Condomínio Vista Verde' }
      ]);
      
      setUnidades([
        { id: 1, condominio_id: 1, torre: 'A', numero_apartamento: '101' },
        { id: 2, condominio_id: 1, torre: 'A', numero_apartamento: '102' },
        { id: 3, condominio_id: 1, torre: 'B', numero_apartamento: '201' },
        { id: 4, condominio_id: 2, torre: 'Torre 1', numero_apartamento: '301' },
        { id: 5, condominio_id: 2, torre: 'Torre 1', numero_apartamento: '302' }
      ]);
      
      setMoradores([
        {
          id: 1,
          nome_completo: 'João Silva Santos',
          cpf: '123.456.789-00',
          rg: '12.345.678-9',
          email: 'joao.silva@email.com',
          telefone: '(11) 1234-5678',
          telefone_whatsapp: '(11) 99999-9999',
          tipo_morador: 'proprietario',
          unidade_id: 1,
          unidade: { id: 1, torre: 'A', numero_apartamento: '101', condominio: { nome: 'Residencial Jardim das Flores' } },
          data_inicio_moradia: '2023-01-15',
          elegivel_sorteio: true,
          vagas_permitidas: 2,
          status: 'ativo',
          created_at: '2023-01-15T10:00:00Z'
        },
        {
          id: 2,
          nome_completo: 'Maria Oliveira Costa',
          cpf: '987.654.321-00',
          rg: '98.765.432-1',
          email: 'maria.oliveira@email.com',
          telefone: '(11) 8765-4321',
          telefone_whatsapp: '(11) 88888-8888',
          tipo_morador: 'inquilino',
          unidade_id: 2,
          unidade: { id: 2, torre: 'A', numero_apartamento: '102', condominio: { nome: 'Residencial Jardim das Flores' } },
          data_inicio_moradia: '2023-06-01',
          data_fim_moradia: '2024-06-01',
          elegivel_sorteio: true,
          vagas_permitidas: 1,
          status: 'ativo',
          created_at: '2023-06-01T14:30:00Z'
        },
        {
          id: 3,
          nome_completo: 'Carlos Roberto Lima',
          cpf: '456.789.123-00',
          rg: '45.678.912-3',
          email: 'carlos.lima@email.com',
          telefone: '(21) 5555-5555',
          telefone_whatsapp: '(21) 77777-7777',
          tipo_morador: 'proprietario',
          unidade_id: 4,
          unidade: { id: 4, torre: 'Torre 1', numero_apartamento: '301', condominio: { nome: 'Condomínio Vista Verde' } },
          data_inicio_moradia: '2022-03-10',
          elegivel_sorteio: false,
          vagas_permitidas: 1,
          status: 'ativo',
          created_at: '2022-03-10T09:15:00Z'
        }
      ]);
      setLoading(false);
    }, 1000);
  }, []);

  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleFilterChange = (e) => {
    const { name, value } = e.target;
    setFilters(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    
    if (modalType === 'create') {
      const selectedUnidade = unidades.find(u => u.id === parseInt(formData.unidade_id));
      const selectedCondominio = condominios.find(c => c.id === selectedUnidade?.condominio_id);
      
      const newMorador = {
        id: moradores.length + 1,
        ...formData,
        unidade: {
          ...selectedUnidade,
          condominio: selectedCondominio
        },
        status: 'ativo',
        created_at: new Date().toISOString()
      };
      setMoradores(prev => [...prev, newMorador]);
    } else if (modalType === 'edit') {
      setMoradores(prev => prev.map(m => 
        m.id === selectedMorador.id 
          ? { ...m, ...formData }
          : m
      ));
    }
    
    closeModal();
  };

  const openModal = (type, morador = null) => {
    setModalType(type);
    setSelectedMorador(morador);
    
    if (type === 'create') {
      setFormData({
        nome_completo: '',
        cpf: '',
        rg: '',
        data_nascimento: '',
        email: '',
        telefone: '',
        telefone_whatsapp: '',
        tipo_morador: 'proprietario',
        unidade_id: '',
        data_inicio_moradia: '',
        data_fim_moradia: '',
        elegivel_sorteio: true,
        vagas_permitidas: 1,
        observacoes: ''
      });
    } else if (morador) {
      setFormData({
        nome_completo: morador.nome_completo || '',
        cpf: morador.cpf || '',
        rg: morador.rg || '',
        data_nascimento: morador.data_nascimento || '',
        email: morador.email || '',
        telefone: morador.telefone || '',
        telefone_whatsapp: morador.telefone_whatsapp || '',
        tipo_morador: morador.tipo_morador || 'proprietario',
        unidade_id: morador.unidade_id || '',
        data_inicio_moradia: morador.data_inicio_moradia || '',
        data_fim_moradia: morador.data_fim_moradia || '',
        elegivel_sorteio: morador.elegivel_sorteio || false,
        vagas_permitidas: morador.vagas_permitidas || 1,
        observacoes: morador.observacoes || ''
      });
    }
    
    setShowModal(true);
  };

  const closeModal = () => {
    setShowModal(false);
    setSelectedMorador(null);
    setModalType('create');
  };

  const toggleStatus = (id) => {
    setMoradores(prev => prev.map(m => 
      m.id === id ? { ...m, status: m.status === 'ativo' ? 'inativo' : 'ativo' } : m
    ));
  };

  const toggleElegibilidade = (id) => {
    setMoradores(prev => prev.map(m => 
      m.id === id ? { ...m, elegivel_sorteio: !m.elegivel_sorteio } : m
    ));
  };

  const filteredMoradores = moradores.filter(morador => {
    const matchesSearch = 
      morador.nome_completo.toLowerCase().includes(searchTerm.toLowerCase()) ||
      morador.cpf?.includes(searchTerm) ||
      morador.email?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      morador.unidade?.condominio?.nome.toLowerCase().includes(searchTerm.toLowerCase());
    
    const matchesFilters = 
      (!filters.condominio_id || morador.unidade?.condominio_id === parseInt(filters.condominio_id)) &&
      (!filters.tipo_morador || morador.tipo_morador === filters.tipo_morador) &&
      (!filters.status || morador.status === filters.status) &&
      (!filters.elegivel_sorteio || morador.elegivel_sorteio.toString() === filters.elegivel_sorteio);
    
    return matchesSearch && matchesFilters;
  });

  const getTipoMoradorLabel = (tipo) => {
    const tipos = {
      'proprietario': 'Proprietário',
      'inquilino': 'Inquilino',
      'familiar': 'Familiar',
      'responsavel': 'Responsável'
    };
    return tipos[tipo] || tipo;
  };

  const getTipoMoradorColor = (tipo) => {
    const colors = {
      'proprietario': 'bg-blue-100 text-blue-800',
      'inquilino': 'bg-green-100 text-green-800',
      'familiar': 'bg-purple-100 text-purple-800',
      'responsavel': 'bg-orange-100 text-orange-800'
    };
    return colors[tipo] || 'bg-gray-100 text-gray-800';
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="p-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-4">
          <Users className="h-8 w-8 text-blue-600" />
          <h1 className="text-3xl font-bold text-gray-900">Gestão de Moradores</h1>
        </div>
        <p className="text-gray-600">
          Gerencie todos os moradores dos condomínios do sistema
        </p>
      </div>

      {/* Actions Bar */}
      <div className="flex flex-col lg:flex-row gap-4 mb-6">
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-5 w-5" />
          <input
            type="text"
            placeholder="Buscar por nome, CPF, email ou condomínio..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        </div>
        
        <div className="flex gap-2">
          <select
            name="condominio_id"
            value={filters.condominio_id}
            onChange={handleFilterChange}
            className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          >
            <option value="">Todos os condomínios</option>
            {condominios.map(c => (
              <option key={c.id} value={c.id}>{c.nome}</option>
            ))}
          </select>
          
          <select
            name="tipo_morador"
            value={filters.tipo_morador}
            onChange={handleFilterChange}
            className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          >
            <option value="">Todos os tipos</option>
            <option value="proprietario">Proprietário</option>
            <option value="inquilino">Inquilino</option>
            <option value="familiar">Familiar</option>
            <option value="responsavel">Responsável</option>
          </select>
        </div>
        
        <button
          onClick={() => openModal('create')}
          className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg flex items-center gap-2 transition-colors"
        >
          <Plus className="h-5 w-5" />
          Novo Morador
        </button>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Total de Moradores</p>
              <p className="text-2xl font-bold text-gray-900">{moradores.length}</p>
            </div>
            <Users className="h-8 w-8 text-blue-600" />
          </div>
        </div>
        
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Moradores Ativos</p>
              <p className="text-2xl font-bold text-green-600">
                {moradores.filter(m => m.status === 'ativo').length}
              </p>
            </div>
            <UserCheck className="h-8 w-8 text-green-600" />
          </div>
        </div>
        
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Elegíveis para Sorteio</p>
              <p className="text-2xl font-bold text-purple-600">
                {moradores.filter(m => m.elegivel_sorteio && m.status === 'ativo').length}
              </p>
            </div>
            <Award className="h-8 w-8 text-purple-600" />
          </div>
        </div>
        
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Proprietários</p>
              <p className="text-2xl font-bold text-orange-600">
                {moradores.filter(m => m.tipo_morador === 'proprietario').length}
              </p>
            </div>
            <Home className="h-8 w-8 text-orange-600" />
          </div>
        </div>
      </div>

      {/* Moradores List */}
      <div className="bg-white rounded-lg shadow-sm border">
        <div className="px-6 py-4 border-b border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900">
            Lista de Moradores ({filteredMoradores.length})
          </h2>
        </div>
        
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Morador
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Unidade
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Contato
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Tipo
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Sorteio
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
              {filteredMoradores.map((morador) => (
                <tr key={morador.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center">
                      <div className="h-10 w-10 rounded-full bg-blue-100 flex items-center justify-center">
                        <Users className="h-5 w-5 text-blue-600" />
                      </div>
                      <div className="ml-3">
                        <div className="text-sm font-medium text-gray-900">
                          {morador.nome_completo}
                        </div>
                        <div className="text-sm text-gray-500">
                          CPF: {morador.cpf || 'Não informado'}
                        </div>
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900">
                      <div className="flex items-center gap-1">
                        <Building2 className="h-4 w-4 text-gray-400" />
                        {morador.unidade?.condominio?.nome}
                      </div>
                      <div className="flex items-center gap-1 text-gray-500">
                        <Home className="h-4 w-4 text-gray-400" />
                        {morador.unidade?.torre} - Apt {morador.unidade?.numero_apartamento}
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900">
                      {morador.telefone_whatsapp && (
                        <div className="flex items-center gap-1">
                          <Phone className="h-4 w-4 text-gray-400" />
                          {morador.telefone_whatsapp}
                        </div>
                      )}
                      {morador.email && (
                        <div className="flex items-center gap-1">
                          <Mail className="h-4 w-4 text-gray-400" />
                          {morador.email}
                        </div>
                      )}
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getTipoMoradorColor(morador.tipo_morador)}`}>
                      {getTipoMoradorLabel(morador.tipo_morador)}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <button
                      onClick={() => toggleElegibilidade(morador.id)}
                      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                        morador.elegivel_sorteio
                          ? 'bg-green-100 text-green-800'
                          : 'bg-red-100 text-red-800'
                      }`}
                    >
                      {morador.elegivel_sorteio ? (
                        <>
                          <Award className="h-3 w-3 mr-1" />
                          Elegível ({morador.vagas_permitidas})
                        </>
                      ) : (
                        <>
                          <XCircle className="h-3 w-3 mr-1" />
                          Não elegível
                        </>
                      )}
                    </button>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <button
                      onClick={() => toggleStatus(morador.id)}
                      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                        morador.status === 'ativo'
                          ? 'bg-green-100 text-green-800'
                          : 'bg-red-100 text-red-800'
                      }`}
                    >
                      {morador.status === 'ativo' ? (
                        <>
                          <CheckCircle className="h-3 w-3 mr-1" />
                          Ativo
                        </>
                      ) : (
                        <>
                          <XCircle className="h-3 w-3 mr-1" />
                          Inativo
                        </>
                      )}
                    </button>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <div className="flex items-center gap-2">
                      <button
                        onClick={() => openModal('view', morador)}
                        className="text-blue-600 hover:text-blue-900"
                        title="Visualizar"
                      >
                        <Eye className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => openModal('edit', morador)}
                        className="text-indigo-600 hover:text-indigo-900"
                        title="Editar"
                      >
                        <Edit className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => toggleStatus(morador.id)}
                        className="text-red-600 hover:text-red-900"
                        title="Alterar Status"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-y-auto">
            <div className="px-6 py-4 border-b border-gray-200">
              <h3 className="text-lg font-semibold text-gray-900">
                {modalType === 'create' && 'Novo Morador'}
                {modalType === 'edit' && 'Editar Morador'}
                {modalType === 'view' && 'Detalhes do Morador'}
              </h3>
            </div>
            
            <form onSubmit={handleSubmit} className="p-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="md:col-span-2">
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Nome Completo *
                  </label>
                  <input
                    type="text"
                    name="nome_completo"
                    value={formData.nome_completo}
                    onChange={handleInputChange}
                    disabled={modalType === 'view'}
                    required
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    CPF
                  </label>
                  <input
                    type="text"
                    name="cpf"
                    value={formData.cpf}
                    onChange={handleInputChange}
                    disabled={modalType === 'view'}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Email
                  </label>
                  <input
                    type="email"
                    name="email"
                    value={formData.email}
                    onChange={handleInputChange}
                    disabled={modalType === 'view'}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    WhatsApp
                  </label>
                  <input
                    type="text"
                    name="telefone_whatsapp"
                    value={formData.telefone_whatsapp}
                    onChange={handleInputChange}
                    disabled={modalType === 'view'}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Tipo de Morador *
                  </label>
                  <select
                    name="tipo_morador"
                    value={formData.tipo_morador}
                    onChange={handleInputChange}
                    disabled={modalType === 'view'}
                    required
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100"
                  >
                    <option value="proprietario">Proprietário</option>
                    <option value="inquilino">Inquilino</option>
                    <option value="familiar">Familiar</option>
                    <option value="responsavel">Responsável</option>
                  </select>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Unidade *
                  </label>
                  <select
                    name="unidade_id"
                    value={formData.unidade_id}
                    onChange={handleInputChange}
                    disabled={modalType === 'view'}
                    required
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100"
                  >
                    <option value="">Selecione uma unidade</option>
                    {unidades.map(unidade => {
                      const condominio = condominios.find(c => c.id === unidade.condominio_id);
                      return (
                        <option key={unidade.id} value={unidade.id}>
                          {condominio?.nome} - {unidade.torre} - Apt {unidade.numero_apartamento}
                        </option>
                      );
                    })}
                  </select>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Vagas Permitidas
                  </label>
                  <input
                    type="number"
                    name="vagas_permitidas"
                    value={formData.vagas_permitidas}
                    onChange={handleInputChange}
                    disabled={modalType === 'view'}
                    min="0"
                    max="10"
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100"
                  />
                </div>
                
                <div className="md:col-span-2">
                  <div className="flex items-center">
                    <input
                      type="checkbox"
                      name="elegivel_sorteio"
                      checked={formData.elegivel_sorteio}
                      onChange={handleInputChange}
                      disabled={modalType === 'view'}
                      className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                    />
                    <label className="ml-2 block text-sm text-gray-900">
                      Elegível para sorteios
                    </label>
                  </div>
                </div>
              </div>
              
              <div className="flex justify-end gap-3 mt-6">
                <button
                  type="button"
                  onClick={closeModal}
                  className="px-4 py-2 text-gray-700 bg-gray-200 rounded-lg hover:bg-gray-300 transition-colors"
                >
                  {modalType === 'view' ? 'Fechar' : 'Cancelar'}
                </button>
                {modalType !== 'view' && (
                  <button
                    type="submit"
                    className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                  >
                    {modalType === 'create' ? 'Criar Morador' : 'Salvar Alterações'}
                  </button>
                )}
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default MoradoresModule;

