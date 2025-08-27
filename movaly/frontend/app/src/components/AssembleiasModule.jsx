import React, { useState, useEffect } from 'react';
import { Calendar, Users, Vote, FileText, Clock, CheckCircle, XCircle, AlertCircle, Plus, Eye, Play, Square, UserCheck, FileCheck, Settings } from 'lucide-react';

const AssembleiasModule = () => {
  const [assembleias, setAssembleias] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('lista');
  const [selectedAssembleia, setSelectedAssembleia] = useState(null);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showPautaModal, setShowPautaModal] = useState(false);
  const [procuracoes, setProcuracoes] = useState([]);

  // Estados para formulários
  const [novaAssembleia, setNovaAssembleia] = useState({
    titulo: '',
    tipo: 'ordinaria',
    data_agendamento: '',
    quorum_minimo: 50,
    local: '',
    observacoes: '',
    condominio_id: 1 // Assumindo condomínio padrão
  });

  const [novaPauta, setNovaPauta] = useState({
    ordem: 1,
    titulo: '',
    descricao: '',
    tipo: 'informativa',
    requer_fracao_ideal: false,
    opcoes_voto: []
  });

  useEffect(() => {
    carregarAssembleias();
  }, []);

  const carregarAssembleias = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/assembleias/', {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      
      if (response.ok) {
        const data = await response.json();
        setAssembleias(data.assembleias || []);
      }
    } catch (error) {
      console.error('Erro ao carregar assembleias:', error);
    } finally {
      setLoading(false);
    }
  };

  const criarAssembleia = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/assembleias/', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(novaAssembleia)
      });
      
      if (response.ok) {
        await carregarAssembleias();
        setShowCreateModal(false);
        setNovaAssembleia({
          titulo: '',
          tipo: 'ordinaria',
          data_agendamento: '',
          quorum_minimo: 50,
          local: '',
          observacoes: '',
          condominio_id: 1
        });
      }
    } catch (error) {
      console.error('Erro ao criar assembleia:', error);
    }
  };

  const iniciarAssembleia = async (id) => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`http://localhost:8000/assembleias/${id}/iniciar`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      
      if (response.ok) {
        await carregarAssembleias();
      }
    } catch (error) {
      console.error('Erro ao iniciar assembleia:', error);
    }
  };

  const finalizarAssembleia = async (id) => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`http://localhost:8000/assembleias/${id}/finalizar`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      
      if (response.ok) {
        await carregarAssembleias();
      }
    } catch (error) {
      console.error('Erro ao finalizar assembleia:', error);
    }
  };

  const carregarProcuracoes = async (assembleiaId) => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`http://localhost:8000/assembleias/${assembleiaId}/procuracoes`, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      
      if (response.ok) {
        const data = await response.json();
        setProcuracoes(data.procuracoes || []);
      }
    } catch (error) {
      console.error('Erro ao carregar procurações:', error);
    }
  };

  const aprovarProcuracao = async (procuracaoId) => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`http://localhost:8000/assembleias/procuracoes/${procuracaoId}/aprovar`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      
      if (response.ok && selectedAssembleia) {
        await carregarProcuracoes(selectedAssembleia.id);
      }
    } catch (error) {
      console.error('Erro ao aprovar procuração:', error);
    }
  };

  const rejeitarProcuracao = async (procuracaoId, motivo) => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`http://localhost:8000/assembleias/procuracoes/${procuracaoId}/rejeitar?motivo=${encodeURIComponent(motivo)}`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      
      if (response.ok && selectedAssembleia) {
        await carregarProcuracoes(selectedAssembleia.id);
      }
    } catch (error) {
      console.error('Erro ao rejeitar procuração:', error);
    }
  };

  const adicionarOpcaoVoto = () => {
    setNovaPauta(prev => ({
      ...prev,
      opcoes_voto: [...prev.opcoes_voto, { ordem: prev.opcoes_voto.length + 1, texto: '' }]
    }));
  };

  const removerOpcaoVoto = (index) => {
    setNovaPauta(prev => ({
      ...prev,
      opcoes_voto: prev.opcoes_voto.filter((_, i) => i !== index)
    }));
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'agendada':
        return <Clock className="w-4 h-4 text-blue-500" />;
      case 'em_andamento':
        return <Play className="w-4 h-4 text-green-500" />;
      case 'finalizada':
        return <CheckCircle className="w-4 h-4 text-gray-500" />;
      case 'cancelada':
        return <XCircle className="w-4 h-4 text-red-500" />;
      default:
        return <AlertCircle className="w-4 h-4 text-yellow-500" />;
    }
  };

  const getStatusText = (status) => {
    const statusMap = {
      'agendada': 'Agendada',
      'em_andamento': 'Em Andamento',
      'finalizada': 'Finalizada',
      'cancelada': 'Cancelada'
    };
    return statusMap[status] || status;
  };

  const getTipoText = (tipo) => {
    const tipoMap = {
      'ordinaria': 'Ordinária',
      'extraordinaria': 'Extraordinária',
      'online': 'Online',
      'hibrida': 'Híbrida'
    };
    return tipoMap[tipo] || tipo;
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Assembleias</h1>
          <p className="text-gray-600">Gestão completa de assembleias e votações</p>
        </div>
        <button
          onClick={() => setShowCreateModal(true)}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 flex items-center gap-2"
        >
          <Plus className="w-4 h-4" />
          Nova Assembleia
        </button>
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          <button
            onClick={() => setActiveTab('lista')}
            className={`py-2 px-1 border-b-2 font-medium text-sm ${
              activeTab === 'lista'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            Assembleias
          </button>
          {selectedAssembleia && (
            <>
              <button
                onClick={() => setActiveTab('detalhes')}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeTab === 'detalhes'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                Detalhes
              </button>
              <button
                onClick={() => {
                  setActiveTab('procuracoes');
                  carregarProcuracoes(selectedAssembleia.id);
                }}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeTab === 'procuracoes'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                Procurações
              </button>
            </>
          )}
        </nav>
      </div>

      {/* Conteúdo das Tabs */}
      {activeTab === 'lista' && (
        <div className="space-y-4">
          {assembleias.length === 0 ? (
            <div className="text-center py-12">
              <Calendar className="mx-auto h-12 w-12 text-gray-400" />
              <h3 className="mt-2 text-sm font-medium text-gray-900">Nenhuma assembleia encontrada</h3>
              <p className="mt-1 text-sm text-gray-500">Comece criando sua primeira assembleia</p>
              <div className="mt-6">
                <button
                  onClick={() => setShowCreateModal(true)}
                  className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 flex items-center gap-2 mx-auto"
                >
                  <Plus className="w-4 h-4" />
                  Criar Primeira Assembleia
                </button>
              </div>
            </div>
          ) : (
            <div className="grid gap-4">
              {assembleias.map((assembleia) => (
                <div key={assembleia.id} className="bg-white p-6 rounded-lg border border-gray-200 hover:shadow-md transition-shadow">
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        {getStatusIcon(assembleia.status)}
                        <h3 className="text-lg font-semibold text-gray-900">{assembleia.titulo}</h3>
                        <span className="px-2 py-1 text-xs font-medium bg-gray-100 text-gray-800 rounded-full">
                          {getTipoText(assembleia.tipo)}
                        </span>
                      </div>
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm text-gray-600">
                        <div className="flex items-center gap-2">
                          <Calendar className="w-4 h-4" />
                          {new Date(assembleia.data_agendamento).toLocaleDateString('pt-BR')}
                        </div>
                        <div className="flex items-center gap-2">
                          <Users className="w-4 h-4" />
                          Quórum: {assembleia.quorum_atual?.toFixed(1) || 0}%
                        </div>
                        <div className="flex items-center gap-2">
                          <AlertCircle className="w-4 h-4" />
                          Status: {getStatusText(assembleia.status)}
                        </div>
                        {assembleia.local && (
                          <div className="flex items-center gap-2">
                            <Settings className="w-4 h-4" />
                            {assembleia.local}
                          </div>
                        )}
                      </div>
                    </div>
                    <div className="flex gap-2">
                      <button
                        onClick={() => {
                          setSelectedAssembleia(assembleia);
                          setActiveTab('detalhes');
                        }}
                        className="p-2 text-gray-600 hover:text-blue-600 hover:bg-blue-50 rounded-lg"
                        title="Ver detalhes"
                      >
                        <Eye className="w-4 h-4" />
                      </button>
                      {assembleia.status === 'agendada' && (
                        <button
                          onClick={() => iniciarAssembleia(assembleia.id)}
                          className="p-2 text-green-600 hover:text-green-700 hover:bg-green-50 rounded-lg"
                          title="Iniciar assembleia"
                        >
                          <Play className="w-4 h-4" />
                        </button>
                      )}
                      {assembleia.status === 'em_andamento' && (
                        <button
                          onClick={() => finalizarAssembleia(assembleia.id)}
                          className="p-2 text-red-600 hover:text-red-700 hover:bg-red-50 rounded-lg"
                          title="Finalizar assembleia"
                        >
                          <Square className="w-4 h-4" />
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {activeTab === 'detalhes' && selectedAssembleia && (
        <div className="bg-white p-6 rounded-lg border border-gray-200">
          <div className="flex justify-between items-start mb-6">
            <div>
              <h2 className="text-xl font-bold text-gray-900">{selectedAssembleia.titulo}</h2>
              <p className="text-gray-600">{getTipoText(selectedAssembleia.tipo)}</p>
            </div>
            <div className="flex items-center gap-2">
              {getStatusIcon(selectedAssembleia.status)}
              <span className="font-medium">{getStatusText(selectedAssembleia.status)}</span>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h3 className="font-semibold text-gray-900 mb-3">Informações Gerais</h3>
              <div className="space-y-2 text-sm">
                <div><strong>Data:</strong> {new Date(selectedAssembleia.data_agendamento).toLocaleString('pt-BR')}</div>
                <div><strong>Quórum Mínimo:</strong> {selectedAssembleia.quorum_minimo}%</div>
                <div><strong>Quórum Atual:</strong> {selectedAssembleia.quorum_atual?.toFixed(1) || 0}%</div>
                {selectedAssembleia.local && <div><strong>Local:</strong> {selectedAssembleia.local}</div>}
                {selectedAssembleia.link_publico && (
                  <div><strong>Link Público:</strong> 
                    <a href={`/assembleia/${selectedAssembleia.link_publico}`} className="text-blue-600 hover:underline ml-1">
                      Ver página pública
                    </a>
                  </div>
                )}
              </div>
            </div>

            <div>
              <h3 className="font-semibold text-gray-900 mb-3">Cronologia</h3>
              <div className="space-y-2 text-sm">
                <div><strong>Criada em:</strong> {new Date(selectedAssembleia.created_at).toLocaleString('pt-BR')}</div>
                {selectedAssembleia.data_inicio && (
                  <div><strong>Iniciada em:</strong> {new Date(selectedAssembleia.data_inicio).toLocaleString('pt-BR')}</div>
                )}
                {selectedAssembleia.data_fim && (
                  <div><strong>Finalizada em:</strong> {new Date(selectedAssembleia.data_fim).toLocaleString('pt-BR')}</div>
                )}
                <div><strong>Ata Gerada:</strong> {selectedAssembleia.ata_gerada ? 'Sim' : 'Não'}</div>
              </div>
            </div>
          </div>

          {selectedAssembleia.observacoes && (
            <div className="mt-6">
              <h3 className="font-semibold text-gray-900 mb-3">Observações</h3>
              <p className="text-sm text-gray-600">{selectedAssembleia.observacoes}</p>
            </div>
          )}
        </div>
      )}

      {activeTab === 'procuracoes' && selectedAssembleia && (
        <div className="bg-white p-6 rounded-lg border border-gray-200">
          <h2 className="text-xl font-bold text-gray-900 mb-6">Procurações</h2>
          
          {procuracoes.length === 0 ? (
            <div className="text-center py-8">
              <FileCheck className="mx-auto h-12 w-12 text-gray-400" />
              <h3 className="mt-2 text-sm font-medium text-gray-900">Nenhuma procuração encontrada</h3>
              <p className="mt-1 text-sm text-gray-500">As procurações aparecerão aqui quando forem cadastradas</p>
            </div>
          ) : (
            <div className="space-y-4">
              {procuracoes.map((procuracao) => (
                <div key={procuracao.id} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <UserCheck className="w-4 h-4 text-blue-500" />
                        <span className="font-medium">Procuração #{procuracao.id}</span>
                        <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                          procuracao.status === 'aprovada' ? 'bg-green-100 text-green-800' :
                          procuracao.status === 'rejeitada' ? 'bg-red-100 text-red-800' :
                          'bg-yellow-100 text-yellow-800'
                        }`}>
                          {procuracao.status === 'aprovada' ? 'Aprovada' :
                           procuracao.status === 'rejeitada' ? 'Rejeitada' : 'Pendente'}
                        </span>
                      </div>
                      <div className="text-sm text-gray-600 space-y-1">
                        <div><strong>Outorgante:</strong> Morador ID {procuracao.outorgante_id}</div>
                        <div><strong>Procurador:</strong> Morador ID {procuracao.procurador_id}</div>
                        {procuracao.data_validade && (
                          <div><strong>Válida até:</strong> {new Date(procuracao.data_validade).toLocaleString('pt-BR')}</div>
                        )}
                        {procuracao.motivo_rejeicao && (
                          <div><strong>Motivo da rejeição:</strong> {procuracao.motivo_rejeicao}</div>
                        )}
                      </div>
                    </div>
                    {procuracao.status === 'pendente' && (
                      <div className="flex gap-2">
                        <button
                          onClick={() => aprovarProcuracao(procuracao.id)}
                          className="px-3 py-1 text-sm bg-green-600 text-white rounded hover:bg-green-700"
                        >
                          Aprovar
                        </button>
                        <button
                          onClick={() => {
                            const motivo = prompt('Motivo da rejeição:');
                            if (motivo) rejeitarProcuracao(procuracao.id, motivo);
                          }}
                          className="px-3 py-1 text-sm bg-red-600 text-white rounded hover:bg-red-700"
                        >
                          Rejeitar
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Modal Criar Assembleia */}
      {showCreateModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white p-6 rounded-lg w-full max-w-md max-h-[90vh] overflow-y-auto">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Nova Assembleia</h2>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Título</label>
                <input
                  type="text"
                  value={novaAssembleia.titulo}
                  onChange={(e) => setNovaAssembleia(prev => ({ ...prev, titulo: e.target.value }))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  placeholder="Ex: Assembleia Geral Ordinária 2025"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Tipo</label>
                <select
                  value={novaAssembleia.tipo}
                  onChange={(e) => setNovaAssembleia(prev => ({ ...prev, tipo: e.target.value }))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                >
                  <option value="ordinaria">Ordinária</option>
                  <option value="extraordinaria">Extraordinária</option>
                  <option value="online">Online</option>
                  <option value="hibrida">Híbrida</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Data e Hora</label>
                <input
                  type="datetime-local"
                  value={novaAssembleia.data_agendamento}
                  onChange={(e) => setNovaAssembleia(prev => ({ ...prev, data_agendamento: e.target.value }))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Quórum Mínimo (%)</label>
                <input
                  type="number"
                  min="1"
                  max="100"
                  value={novaAssembleia.quorum_minimo}
                  onChange={(e) => setNovaAssembleia(prev => ({ ...prev, quorum_minimo: parseInt(e.target.value) }))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Local (opcional)</label>
                <input
                  type="text"
                  value={novaAssembleia.local}
                  onChange={(e) => setNovaAssembleia(prev => ({ ...prev, local: e.target.value }))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  placeholder="Ex: Salão de Festas do Condomínio"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Observações (opcional)</label>
                <textarea
                  value={novaAssembleia.observacoes}
                  onChange={(e) => setNovaAssembleia(prev => ({ ...prev, observacoes: e.target.value }))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  rows="3"
                  placeholder="Informações adicionais sobre a assembleia"
                />
              </div>
            </div>

            <div className="flex gap-3 mt-6">
              <button
                onClick={() => setShowCreateModal(false)}
                className="flex-1 px-4 py-2 text-gray-700 bg-gray-100 rounded-lg hover:bg-gray-200"
              >
                Cancelar
              </button>
              <button
                onClick={criarAssembleia}
                className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
              >
                Criar Assembleia
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AssembleiasModule;

