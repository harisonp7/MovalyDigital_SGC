import React, { useState, useEffect } from 'react';
import { 
  Shield, 
  Users, 
  LogIn, 
  AlertTriangle, 
  Camera, 
  Plus, 
  Search, 
  Filter,
  Eye,
  Edit,
  Trash2,
  Clock,
  MapPin,
  Phone,
  Mail,
  CheckCircle,
  XCircle,
  AlertCircle,
  TrendingUp,
  Activity,
  UserCheck,
  FileText,
  Download
} from 'lucide-react';

const SegurancaModule = ({ user, onBack }) => {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [funcionarios, setFuncionarios] = useState([]);
  const [acessos, setAcessos] = useState([]);
  const [incidentes, setIncidentes] = useState([]);
  const [cameras, setCameras] = useState([]);
  const [dashboardData, setDashboardData] = useState({});
  const [loading, setLoading] = useState(false);
  const [showModal, setShowModal] = useState(false);
  const [modalType, setModalType] = useState('');
  const [selectedItem, setSelectedItem] = useState(null);
  const [filters, setFilters] = useState({});

  // Dados mockados para demonstração
  useEffect(() => {
    loadMockData();
  }, []);

  const loadMockData = () => {
    // Funcionários de segurança
    setFuncionarios([
      {
        id: 1,
        nome: "João Silva",
        cpf: "123.456.789-00",
        cargo: "porteiro",
        telefone: "(11) 99999-9999",
        email: "joao@email.com",
        turno: "manha",
        condominio_id: 1,
        data_admissao: "2024-01-15",
        salario: 2500.00,
        ativo: true
      },
      {
        id: 2,
        nome: "Maria Santos",
        cpf: "987.654.321-00",
        cargo: "seguranca",
        telefone: "(11) 88888-8888",
        email: "maria@email.com",
        turno: "noite",
        condominio_id: 1,
        data_admissao: "2024-02-01",
        salario: 2800.00,
        ativo: true
      },
      {
        id: 3,
        nome: "Carlos Oliveira",
        cpf: "456.789.123-00",
        cargo: "zelador",
        telefone: "(11) 77777-7777",
        email: "carlos@email.com",
        turno: "tarde",
        condominio_id: 1,
        data_admissao: "2024-03-10",
        salario: 2300.00,
        ativo: false
      }
    ]);

    // Registros de acesso
    setAcessos([
      {
        id: 1,
        tipo: "entrada",
        pessoa_tipo: "morador",
        pessoa_nome: "Carlos Silva",
        pessoa_documento: "123.456.789-00",
        unidade: "101",
        data_hora: "2024-12-26T08:30:00",
        funcionario_id: 1,
        funcionario_nome: "João Silva"
      },
      {
        id: 2,
        tipo: "entrada",
        pessoa_tipo: "visitante",
        pessoa_nome: "Ana Costa",
        pessoa_documento: "987.654.321-00",
        unidade: "205",
        autorizacao: "Autorizado por telefone",
        data_hora: "2024-12-26T14:15:00",
        funcionario_id: 1,
        funcionario_nome: "João Silva"
      },
      {
        id: 3,
        tipo: "saida",
        pessoa_tipo: "prestador",
        pessoa_nome: "José Pereira",
        pessoa_documento: "456.789.123-00",
        observacoes: "Manutenção elevador",
        data_hora: "2024-12-26T16:45:00",
        funcionario_id: 2,
        funcionario_nome: "Maria Santos"
      }
    ]);

    // Incidentes
    setIncidentes([
      {
        id: 1,
        protocolo: "INC20241226001",
        titulo: "Tentativa de furto na garagem",
        descricao: "Pessoa suspeita tentando abrir veículos na garagem",
        tipo: "suspeita",
        gravidade: "alta",
        local: "Garagem - Subsolo 1",
        data_ocorrencia: "2024-12-25T23:30:00",
        funcionario_responsavel_id: 2,
        funcionario_nome: "Maria Santos",
        status: "em_andamento",
        created_at: "2024-12-25T23:35:00"
      },
      {
        id: 2,
        protocolo: "INC20241226002",
        titulo: "Vandalismo no playground",
        descricao: "Equipamentos danificados no playground infantil",
        tipo: "vandalismo",
        gravidade: "media",
        local: "Área de lazer",
        data_ocorrencia: "2024-12-26T06:00:00",
        status: "aberto",
        created_at: "2024-12-26T06:15:00"
      },
      {
        id: 3,
        protocolo: "INC20241220001",
        titulo: "Vazamento no hall",
        descricao: "Vazamento de água no hall do 3º andar",
        tipo: "acidente",
        gravidade: "baixa",
        local: "Hall - 3º andar",
        data_ocorrencia: "2024-12-20T10:00:00",
        status: "resolvido",
        created_at: "2024-12-20T10:15:00"
      }
    ]);

    // Câmeras
    setCameras([
      {
        id: 1,
        nome: "Portaria Principal",
        local: "Entrada principal",
        ip: "192.168.1.100",
        modelo: "Hikvision DS-2CD2143G0-I",
        resolucao: "4MP",
        condominio_id: 1,
        ativa: true,
        ultima_manutencao: "2024-11-15"
      },
      {
        id: 2,
        nome: "Garagem Entrada",
        local: "Garagem - Entrada",
        ip: "192.168.1.101",
        modelo: "Hikvision DS-2CD2143G0-I",
        resolucao: "4MP",
        condominio_id: 1,
        ativa: true,
        ultima_manutencao: "2024-11-15"
      },
      {
        id: 3,
        nome: "Playground",
        local: "Área de lazer",
        ip: "192.168.1.102",
        modelo: "Hikvision DS-2CD2143G0-I",
        resolucao: "4MP",
        condominio_id: 1,
        ativa: false,
        ultima_manutencao: "2024-10-20"
      },
      {
        id: 4,
        nome: "Piscina",
        local: "Área de lazer - Piscina",
        ip: "192.168.1.103",
        modelo: "Hikvision DS-2CD2143G0-I",
        resolucao: "4MP",
        condominio_id: 1,
        ativa: true,
        ultima_manutencao: "2024-11-15"
      }
    ]);

    // Dashboard data
    setDashboardData({
      kpis: {
        funcionarios_ativos: 2,
        acessos_hoje: 15,
        incidentes_abertos: 2,
        cameras_ativas: 3
      },
      alertas: [
        {
          id: 1,
          tipo: "camera_offline",
          titulo: "Câmera offline",
          descricao: "Câmera do playground está offline há 2 horas",
          gravidade: "media",
          data_hora: "2024-12-26T10:00:00"
        },
        {
          id: 2,
          tipo: "incidente_aberto",
          titulo: "Incidente em andamento",
          descricao: "Tentativa de furto na garagem ainda em investigação",
          gravidade: "alta",
          data_hora: "2024-12-25T23:35:00"
        }
      ]
    });
  };

  const openModal = (type, item = null) => {
    setModalType(type);
    setSelectedItem(item);
    setShowModal(true);
  };

  const closeModal = () => {
    setShowModal(false);
    setModalType('');
    setSelectedItem(null);
  };

  const getStatusColor = (status) => {
    const colors = {
      'aberto': 'text-red-600 bg-red-100',
      'em_andamento': 'text-yellow-600 bg-yellow-100',
      'resolvido': 'text-green-600 bg-green-100',
      'fechado': 'text-gray-600 bg-gray-100',
      'ativo': 'text-green-600 bg-green-100',
      'inativo': 'text-red-600 bg-red-100'
    };
    return colors[status] || 'text-gray-600 bg-gray-100';
  };

  const getPriorityColor = (gravidade) => {
    const colors = {
      'baixa': 'text-green-600 bg-green-100',
      'media': 'text-yellow-600 bg-yellow-100',
      'alta': 'text-red-600 bg-red-100',
      'critica': 'text-purple-600 bg-purple-100'
    };
    return colors[gravidade] || 'text-gray-600 bg-gray-100';
  };

  const formatDateTime = (dateString) => {
    return new Date(dateString).toLocaleString('pt-BR');
  };

  const renderDashboard = () => (
    <div className="space-y-6">
      {/* KPIs */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Funcionários Ativos</p>
              <p className="text-2xl font-bold text-gray-900">{dashboardData.kpis?.funcionarios_ativos || 0}</p>
            </div>
            <div className="p-3 bg-blue-100 rounded-full">
              <Users className="h-6 w-6 text-blue-600" />
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Acessos Hoje</p>
              <p className="text-2xl font-bold text-gray-900">{dashboardData.kpis?.acessos_hoje || 0}</p>
            </div>
            <div className="p-3 bg-green-100 rounded-full">
              <LogIn className="h-6 w-6 text-green-600" />
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Incidentes Abertos</p>
              <p className="text-2xl font-bold text-gray-900">{dashboardData.kpis?.incidentes_abertos || 0}</p>
            </div>
            <div className="p-3 bg-red-100 rounded-full">
              <AlertTriangle className="h-6 w-6 text-red-600" />
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Câmeras Ativas</p>
              <p className="text-2xl font-bold text-gray-900">{dashboardData.kpis?.cameras_ativas || 0}</p>
            </div>
            <div className="p-3 bg-purple-100 rounded-full">
              <Camera className="h-6 w-6 text-purple-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Alertas */}
      {dashboardData.alertas && dashboardData.alertas.length > 0 && (
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <AlertCircle className="h-5 w-5 text-red-500 mr-2" />
            Alertas de Segurança
          </h3>
          <div className="space-y-3">
            {dashboardData.alertas.map((alerta) => (
              <div key={alerta.id} className="flex items-start p-3 bg-red-50 border border-red-200 rounded-lg">
                <AlertTriangle className="h-5 w-5 text-red-500 mt-0.5 mr-3 flex-shrink-0" />
                <div className="flex-1">
                  <h4 className="font-medium text-red-900">{alerta.titulo}</h4>
                  <p className="text-sm text-red-700 mt-1">{alerta.descricao}</p>
                  <p className="text-xs text-red-600 mt-2">{formatDateTime(alerta.data_hora)}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Atividades Recentes */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <Activity className="h-5 w-5 text-blue-500 mr-2" />
            Acessos Recentes
          </h3>
          <div className="space-y-3">
            {acessos.slice(0, 5).map((acesso) => (
              <div key={acesso.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center">
                  <div className={`p-2 rounded-full mr-3 ${
                    acesso.tipo === 'entrada' ? 'bg-green-100' : 'bg-red-100'
                  }`}>
                    <LogIn className={`h-4 w-4 ${
                      acesso.tipo === 'entrada' ? 'text-green-600' : 'text-red-600 rotate-180'
                    }`} />
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">{acesso.pessoa_nome}</p>
                    <p className="text-sm text-gray-600">{acesso.pessoa_tipo} - {acesso.unidade || 'N/A'}</p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-sm text-gray-600">{formatDateTime(acesso.data_hora)}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <AlertTriangle className="h-5 w-5 text-red-500 mr-2" />
            Incidentes Recentes
          </h3>
          <div className="space-y-3">
            {incidentes.slice(0, 5).map((incidente) => (
              <div key={incidente.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center">
                  <div className={`p-2 rounded-full mr-3 ${getPriorityColor(incidente.gravidade)}`}>
                    <AlertTriangle className="h-4 w-4" />
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">{incidente.titulo}</p>
                    <p className="text-sm text-gray-600">{incidente.local}</p>
                  </div>
                </div>
                <div className="text-right">
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(incidente.status)}`}>
                    {incidente.status.replace('_', ' ')}
                  </span>
                  <p className="text-sm text-gray-600 mt-1">{formatDateTime(incidente.created_at)}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );

  const renderFuncionarios = () => (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold text-gray-900">Gestão de Funcionários</h2>
        <button
          onClick={() => openModal('funcionario')}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 flex items-center"
        >
          <Plus className="h-4 w-4 mr-2" />
          Novo Funcionário
        </button>
      </div>

      {/* Filtros */}
      <div className="bg-white p-4 rounded-lg shadow-sm border">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Cargo</label>
            <select className="w-full border border-gray-300 rounded-md px-3 py-2">
              <option value="">Todos</option>
              <option value="porteiro">Porteiro</option>
              <option value="seguranca">Segurança</option>
              <option value="zelador">Zelador</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Turno</label>
            <select className="w-full border border-gray-300 rounded-md px-3 py-2">
              <option value="">Todos</option>
              <option value="manha">Manhã</option>
              <option value="tarde">Tarde</option>
              <option value="noite">Noite</option>
              <option value="madrugada">Madrugada</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
            <select className="w-full border border-gray-300 rounded-md px-3 py-2">
              <option value="">Todos</option>
              <option value="true">Ativo</option>
              <option value="false">Inativo</option>
            </select>
          </div>
          <div className="flex items-end">
            <button className="w-full bg-gray-600 text-white px-4 py-2 rounded-md hover:bg-gray-700 flex items-center justify-center">
              <Search className="h-4 w-4 mr-2" />
              Filtrar
            </button>
          </div>
        </div>
      </div>

      {/* Lista de Funcionários */}
      <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Funcionário
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Cargo/Turno
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Contato
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Admissão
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
              {funcionarios.map((funcionario) => (
                <tr key={funcionario.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div>
                      <div className="text-sm font-medium text-gray-900">{funcionario.nome}</div>
                      <div className="text-sm text-gray-500">{funcionario.cpf}</div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div>
                      <div className="text-sm font-medium text-gray-900 capitalize">{funcionario.cargo}</div>
                      <div className="text-sm text-gray-500 capitalize">{funcionario.turno}</div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div>
                      <div className="text-sm text-gray-900 flex items-center">
                        <Phone className="h-4 w-4 mr-1" />
                        {funcionario.telefone}
                      </div>
                      <div className="text-sm text-gray-500 flex items-center">
                        <Mail className="h-4 w-4 mr-1" />
                        {funcionario.email}
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {new Date(funcionario.data_admissao).toLocaleDateString('pt-BR')}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                      funcionario.ativo ? 'text-green-800 bg-green-100' : 'text-red-800 bg-red-100'
                    }`}>
                      {funcionario.ativo ? 'Ativo' : 'Inativo'}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <div className="flex space-x-2">
                      <button
                        onClick={() => openModal('funcionario', funcionario)}
                        className="text-blue-600 hover:text-blue-900"
                      >
                        <Edit className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => openModal('view-funcionario', funcionario)}
                        className="text-gray-600 hover:text-gray-900"
                      >
                        <Eye className="h-4 w-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );

  const renderAcessos = () => (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold text-gray-900">Controle de Acesso</h2>
        <button
          onClick={() => openModal('acesso')}
          className="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 flex items-center"
        >
          <Plus className="h-4 w-4 mr-2" />
          Registrar Acesso
        </button>
      </div>

      {/* Filtros */}
      <div className="bg-white p-4 rounded-lg shadow-sm border">
        <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Tipo</label>
            <select className="w-full border border-gray-300 rounded-md px-3 py-2">
              <option value="">Todos</option>
              <option value="entrada">Entrada</option>
              <option value="saida">Saída</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Tipo de Pessoa</label>
            <select className="w-full border border-gray-300 rounded-md px-3 py-2">
              <option value="">Todos</option>
              <option value="morador">Morador</option>
              <option value="visitante">Visitante</option>
              <option value="prestador">Prestador</option>
              <option value="funcionario">Funcionário</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Unidade</label>
            <input
              type="text"
              placeholder="Ex: 101"
              className="w-full border border-gray-300 rounded-md px-3 py-2"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Data</label>
            <input
              type="date"
              className="w-full border border-gray-300 rounded-md px-3 py-2"
            />
          </div>
          <div className="flex items-end">
            <button className="w-full bg-gray-600 text-white px-4 py-2 rounded-md hover:bg-gray-700 flex items-center justify-center">
              <Search className="h-4 w-4 mr-2" />
              Filtrar
            </button>
          </div>
        </div>
      </div>

      {/* Lista de Acessos */}
      <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Tipo
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Pessoa
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Unidade
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Data/Hora
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Funcionário
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Ações
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {acessos.map((acesso) => (
                <tr key={acesso.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center">
                      <div className={`p-2 rounded-full mr-3 ${
                        acesso.tipo === 'entrada' ? 'bg-green-100' : 'bg-red-100'
                      }`}>
                        <LogIn className={`h-4 w-4 ${
                          acesso.tipo === 'entrada' ? 'text-green-600' : 'text-red-600 rotate-180'
                        }`} />
                      </div>
                      <span className="text-sm font-medium text-gray-900 capitalize">{acesso.tipo}</span>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div>
                      <div className="text-sm font-medium text-gray-900">{acesso.pessoa_nome}</div>
                      <div className="text-sm text-gray-500 capitalize">{acesso.pessoa_tipo}</div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {acesso.unidade || '-'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {formatDateTime(acesso.data_hora)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {acesso.funcionario_nome || '-'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <button
                      onClick={() => openModal('view-acesso', acesso)}
                      className="text-blue-600 hover:text-blue-900"
                    >
                      <Eye className="h-4 w-4" />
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

  const renderIncidentes = () => (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold text-gray-900">Gestão de Incidentes</h2>
        <button
          onClick={() => openModal('incidente')}
          className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700 flex items-center"
        >
          <Plus className="h-4 w-4 mr-2" />
          Novo Incidente
        </button>
      </div>

      {/* Filtros */}
      <div className="bg-white p-4 rounded-lg shadow-sm border">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
            <select className="w-full border border-gray-300 rounded-md px-3 py-2">
              <option value="">Todos</option>
              <option value="aberto">Aberto</option>
              <option value="em_andamento">Em Andamento</option>
              <option value="resolvido">Resolvido</option>
              <option value="fechado">Fechado</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Tipo</label>
            <select className="w-full border border-gray-300 rounded-md px-3 py-2">
              <option value="">Todos</option>
              <option value="furto">Furto</option>
              <option value="vandalismo">Vandalismo</option>
              <option value="acidente">Acidente</option>
              <option value="emergencia">Emergência</option>
              <option value="suspeita">Suspeita</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Gravidade</label>
            <select className="w-full border border-gray-300 rounded-md px-3 py-2">
              <option value="">Todas</option>
              <option value="baixa">Baixa</option>
              <option value="media">Média</option>
              <option value="alta">Alta</option>
              <option value="critica">Crítica</option>
            </select>
          </div>
          <div className="flex items-end">
            <button className="w-full bg-gray-600 text-white px-4 py-2 rounded-md hover:bg-gray-700 flex items-center justify-center">
              <Search className="h-4 w-4 mr-2" />
              Filtrar
            </button>
          </div>
        </div>
      </div>

      {/* Lista de Incidentes */}
      <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Protocolo
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Incidente
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Tipo/Gravidade
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Local
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Data
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Ações
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {incidentes.map((incidente) => (
                <tr key={incidente.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm font-medium text-gray-900">{incidente.protocolo}</div>
                  </td>
                  <td className="px-6 py-4">
                    <div>
                      <div className="text-sm font-medium text-gray-900">{incidente.titulo}</div>
                      <div className="text-sm text-gray-500">{incidente.descricao.substring(0, 60)}...</div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div>
                      <span className="text-sm font-medium text-gray-900 capitalize">{incidente.tipo}</span>
                      <div>
                        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getPriorityColor(incidente.gravidade)}`}>
                          {incidente.gravidade}
                        </span>
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900 flex items-center">
                      <MapPin className="h-4 w-4 mr-1" />
                      {incidente.local}
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(incidente.status)}`}>
                      {incidente.status.replace('_', ' ')}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {formatDateTime(incidente.data_ocorrencia)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <div className="flex space-x-2">
                      <button
                        onClick={() => openModal('incidente', incidente)}
                        className="text-blue-600 hover:text-blue-900"
                      >
                        <Edit className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => openModal('view-incidente', incidente)}
                        className="text-gray-600 hover:text-gray-900"
                      >
                        <Eye className="h-4 w-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );

  const renderCameras = () => (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold text-gray-900">Monitoramento de Câmeras</h2>
        <button
          onClick={() => openModal('camera')}
          className="bg-purple-600 text-white px-4 py-2 rounded-lg hover:bg-purple-700 flex items-center"
        >
          <Plus className="h-4 w-4 mr-2" />
          Nova Câmera
        </button>
      </div>

      {/* Grid de Câmeras */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {cameras.map((camera) => (
          <div key={camera.id} className="bg-white p-6 rounded-lg shadow-sm border">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center">
                <div className={`p-2 rounded-full mr-3 ${
                  camera.ativa ? 'bg-green-100' : 'bg-red-100'
                }`}>
                  <Camera className={`h-5 w-5 ${
                    camera.ativa ? 'text-green-600' : 'text-red-600'
                  }`} />
                </div>
                <div>
                  <h3 className="text-lg font-medium text-gray-900">{camera.nome}</h3>
                  <p className="text-sm text-gray-500">{camera.local}</p>
                </div>
              </div>
              <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                camera.ativa ? 'text-green-800 bg-green-100' : 'text-red-800 bg-red-100'
              }`}>
                {camera.ativa ? 'Online' : 'Offline'}
              </span>
            </div>

            <div className="space-y-2 text-sm text-gray-600">
              <div className="flex justify-between">
                <span>IP:</span>
                <span className="font-medium">{camera.ip}</span>
              </div>
              <div className="flex justify-between">
                <span>Modelo:</span>
                <span className="font-medium">{camera.modelo}</span>
              </div>
              <div className="flex justify-between">
                <span>Resolução:</span>
                <span className="font-medium">{camera.resolucao}</span>
              </div>
              <div className="flex justify-between">
                <span>Última Manutenção:</span>
                <span className="font-medium">{new Date(camera.ultima_manutencao).toLocaleDateString('pt-BR')}</span>
              </div>
            </div>

            <div className="mt-4 flex space-x-2">
              <button
                onClick={() => openModal('view-camera', camera)}
                className="flex-1 bg-gray-100 text-gray-700 px-3 py-2 rounded-md hover:bg-gray-200 flex items-center justify-center"
              >
                <Eye className="h-4 w-4 mr-1" />
                Visualizar
              </button>
              <button
                onClick={() => openModal('camera', camera)}
                className="flex-1 bg-blue-100 text-blue-700 px-3 py-2 rounded-md hover:bg-blue-200 flex items-center justify-center"
              >
                <Edit className="h-4 w-4 mr-1" />
                Editar
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );

  const renderModal = () => {
    if (!showModal) return null;

    const renderModalContent = () => {
      switch (modalType) {
        case 'funcionario':
          return (
            <div className="space-y-4">
              <h3 className="text-lg font-medium text-gray-900">
                {selectedItem ? 'Editar Funcionário' : 'Novo Funcionário'}
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Nome</label>
                  <input
                    type="text"
                    defaultValue={selectedItem?.nome || ''}
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                    placeholder="Nome completo"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">CPF</label>
                  <input
                    type="text"
                    defaultValue={selectedItem?.cpf || ''}
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                    placeholder="000.000.000-00"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Cargo</label>
                  <select
                    defaultValue={selectedItem?.cargo || ''}
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                  >
                    <option value="">Selecione</option>
                    <option value="porteiro">Porteiro</option>
                    <option value="seguranca">Segurança</option>
                    <option value="zelador">Zelador</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Turno</label>
                  <select
                    defaultValue={selectedItem?.turno || ''}
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                  >
                    <option value="">Selecione</option>
                    <option value="manha">Manhã</option>
                    <option value="tarde">Tarde</option>
                    <option value="noite">Noite</option>
                    <option value="madrugada">Madrugada</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Telefone</label>
                  <input
                    type="text"
                    defaultValue={selectedItem?.telefone || ''}
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                    placeholder="(11) 99999-9999"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
                  <input
                    type="email"
                    defaultValue={selectedItem?.email || ''}
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                    placeholder="email@exemplo.com"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Data de Admissão</label>
                  <input
                    type="date"
                    defaultValue={selectedItem?.data_admissao || ''}
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Salário</label>
                  <input
                    type="number"
                    defaultValue={selectedItem?.salario || ''}
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                    placeholder="0,00"
                    step="0.01"
                  />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Observações</label>
                <textarea
                  defaultValue={selectedItem?.observacoes || ''}
                  className="w-full border border-gray-300 rounded-md px-3 py-2"
                  rows="3"
                  placeholder="Observações adicionais..."
                />
              </div>
            </div>
          );

        case 'incidente':
          return (
            <div className="space-y-4">
              <h3 className="text-lg font-medium text-gray-900">
                {selectedItem ? 'Editar Incidente' : 'Novo Incidente'}
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="md:col-span-2">
                  <label className="block text-sm font-medium text-gray-700 mb-1">Título</label>
                  <input
                    type="text"
                    defaultValue={selectedItem?.titulo || ''}
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                    placeholder="Título do incidente"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Tipo</label>
                  <select
                    defaultValue={selectedItem?.tipo || ''}
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                  >
                    <option value="">Selecione</option>
                    <option value="furto">Furto</option>
                    <option value="vandalismo">Vandalismo</option>
                    <option value="acidente">Acidente</option>
                    <option value="emergencia">Emergência</option>
                    <option value="suspeita">Suspeita</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Gravidade</label>
                  <select
                    defaultValue={selectedItem?.gravidade || ''}
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                  >
                    <option value="">Selecione</option>
                    <option value="baixa">Baixa</option>
                    <option value="media">Média</option>
                    <option value="alta">Alta</option>
                    <option value="critica">Crítica</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Local</label>
                  <input
                    type="text"
                    defaultValue={selectedItem?.local || ''}
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                    placeholder="Local da ocorrência"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Data da Ocorrência</label>
                  <input
                    type="datetime-local"
                    defaultValue={selectedItem?.data_ocorrencia?.slice(0, 16) || ''}
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                  />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Descrição</label>
                <textarea
                  defaultValue={selectedItem?.descricao || ''}
                  className="w-full border border-gray-300 rounded-md px-3 py-2"
                  rows="4"
                  placeholder="Descrição detalhada do incidente..."
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Envolvidos</label>
                <textarea
                  defaultValue={selectedItem?.envolvidos || ''}
                  className="w-full border border-gray-300 rounded-md px-3 py-2"
                  rows="2"
                  placeholder="Pessoas envolvidas no incidente..."
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Providências Tomadas</label>
                <textarea
                  defaultValue={selectedItem?.providencias || ''}
                  className="w-full border border-gray-300 rounded-md px-3 py-2"
                  rows="3"
                  placeholder="Providências tomadas..."
                />
              </div>
            </div>
          );

        default:
          return <div>Conteúdo não encontrado</div>;
      }
    };

    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
        <div className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-y-auto">
          <div className="p-6">
            {renderModalContent()}
            <div className="flex justify-end space-x-3 mt-6">
              <button
                onClick={closeModal}
                className="px-4 py-2 text-gray-700 bg-gray-200 rounded-md hover:bg-gray-300"
              >
                Cancelar
              </button>
              <button
                onClick={closeModal}
                className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
              >
                Salvar
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  };

  const tabs = [
    { id: 'dashboard', name: 'Dashboard', icon: Shield },
    { id: 'funcionarios', name: 'Funcionários', icon: Users },
    { id: 'acessos', name: 'Controle de Acesso', icon: LogIn },
    { id: 'incidentes', name: 'Incidentes', icon: AlertTriangle },
    { id: 'cameras', name: 'Câmeras', icon: Camera }
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center">
              <button
                onClick={onBack}
                className="mr-4 p-2 text-gray-600 hover:text-gray-900"
              >
                ←
              </button>
              <div className="flex items-center">
                <Shield className="h-8 w-8 text-red-600 mr-3" />
                <div>
                  <h1 className="text-2xl font-bold text-gray-900">Módulo de Segurança</h1>
                  <p className="text-sm text-gray-600">Controle completo da segurança condominial</p>
                </div>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-sm text-gray-600">Bem-vindo, {user?.name}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <nav className="flex space-x-8">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center py-4 px-1 border-b-2 font-medium text-sm ${
                    activeTab === tab.id
                      ? 'border-red-500 text-red-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  <Icon className="h-5 w-5 mr-2" />
                  {tab.name}
                </button>
              );
            })}
          </nav>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'dashboard' && renderDashboard()}
        {activeTab === 'funcionarios' && renderFuncionarios()}
        {activeTab === 'acessos' && renderAcessos()}
        {activeTab === 'incidentes' && renderIncidentes()}
        {activeTab === 'cameras' && renderCameras()}
      </div>

      {/* Modal */}
      {renderModal()}
    </div>
  );
};

export default SegurancaModule;

