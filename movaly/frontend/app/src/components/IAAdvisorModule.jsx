import React, { useState, useEffect, useRef } from 'react';
import { 
  Brain, 
  MessageCircle, 
  FileText, 
  BarChart3, 
  Send, 
  Upload, 
  Download, 
  Search, 
  Filter,
  Eye,
  Edit,
  Trash2,
  Clock,
  CheckCircle,
  AlertTriangle,
  TrendingUp,
  Users,
  MessageSquare,
  FileCheck,
  Zap,
  Settings,
  Star,
  ThumbsUp,
  ThumbsDown,
  Copy,
  ExternalLink,
  Smartphone,
  Mail,
  Bell,
  Calendar,
  Target,
  Lightbulb,
  Shield,
  DollarSign
} from 'lucide-react';

const IAAdvisorModule = ({ user, onBack }) => {
  const [activeTab, setActiveTab] = useState('chat');
  const [chatMessages, setChatMessages] = useState([]);
  const [currentMessage, setCurrentMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [documentos, setDocumentos] = useState([]);
  const [broadcasts, setBroadcasts] = useState([]);
  const [alertas, setAlertas] = useState([]);
  const [dashboardData, setDashboardData] = useState({});
  const [templates, setTemplates] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showModal, setShowModal] = useState(false);
  const [modalType, setModalType] = useState('');
  const [selectedItem, setSelectedItem] = useState(null);
  const chatEndRef = useRef(null);

  // Dados mockados para demonstração
  useEffect(() => {
    loadMockData();
    loadChatHistory();
  }, []);

  // Auto-scroll do chat
  useEffect(() => {
    scrollToBottom();
  }, [chatMessages]);

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  const loadMockData = () => {
    // Documentos da base de conhecimento
    setDocumentos([
      {
        id: 1,
        nome: "Regulamento Interno 2024.pdf",
        tipo: "regulamento",
        categoria: "normas",
        status: "indexado",
        data_upload: "2024-12-01T09:00:00",
        tamanho: 2048576,
        indexado: true
      },
      {
        id: 2,
        nome: "Contrato Limpeza.pdf",
        tipo: "contrato",
        categoria: "prestadores",
        status: "indexado",
        data_upload: "2024-12-15T14:30:00",
        tamanho: 1024768,
        indexado: true
      },
      {
        id: 3,
        nome: "Lei do Condomínio.pdf",
        tipo: "lei",
        categoria: "juridico",
        status: "processando",
        data_upload: "2024-12-26T08:15:00",
        tamanho: 3072000,
        indexado: false
      },
      {
        id: 4,
        nome: "Convenção Condominial.pdf",
        tipo: "convenção",
        categoria: "normas",
        status: "indexado",
        data_upload: "2024-11-20T16:45:00",
        tamanho: 1536000,
        indexado: true
      }
    ]);

    // Broadcasts WhatsApp
    setBroadcasts([
      {
        id: 1,
        mensagem: "Manutenção do elevador amanhã das 8h às 12h. Pedimos compreensão pelo transtorno.",
        segmentacao: "todos",
        status: "enviado",
        destinatarios_total: 150,
        entregas: 145,
        leituras: 120,
        respostas: 8,
        data_envio: "2024-12-25T18:00:00",
        taxa_entrega: 96.7,
        taxa_leitura: 82.8,
        taxa_resposta: 5.5
      },
      {
        id: 2,
        mensagem: "Reunião de condomínio na próxima terça-feira às 19h no salão de festas.",
        segmentacao: "todos",
        status: "enviado",
        destinatarios_total: 150,
        entregas: 148,
        leituras: 135,
        respostas: 12,
        data_envio: "2024-12-24T10:30:00",
        taxa_entrega: 98.7,
        taxa_leitura: 91.2,
        taxa_resposta: 8.1
      },
      {
        id: 3,
        mensagem: "Comunicado sobre nova política de uso da piscina - horários atualizados.",
        segmentacao: "torre",
        status: "agendado",
        destinatarios_total: 75,
        entregas: 0,
        leituras: 0,
        respostas: 0,
        data_envio: "2024-12-27T09:00:00",
        taxa_entrega: 0,
        taxa_leitura: 0,
        taxa_resposta: 0
      }
    ]);

    // Alertas da IA
    setAlertas([
      {
        id: 1,
        tipo: "contrato_vencimento",
        titulo: "Contrato de segurança vence em 30 dias",
        descricao: "O contrato com a empresa de segurança vence em 30 dias. Recomendo iniciar processo de renovação ou licitação.",
        gravidade: "alta",
        status: "ativo",
        data_criacao: "2024-12-26T08:00:00",
        fonte: "Análise Automática de Contratos",
        recomendacoes: ["Iniciar processo de renovação", "Solicitar propostas", "Convocar assembleia se necessário"]
      },
      {
        id: 2,
        tipo: "sla_descumprido",
        titulo: "SLA de manutenção descumprido",
        descricao: "Chamado #123 ultrapassou o SLA de 24h estabelecido no contrato de manutenção.",
        gravidade: "media",
        status: "ativo",
        data_criacao: "2024-12-25T16:30:00",
        fonte: "Monitoramento de Chamados",
        recomendacoes: ["Notificar prestador", "Aplicar multa contratual", "Revisar SLA"]
      },
      {
        id: 3,
        tipo: "custo_elevado",
        titulo: "Aumento significativo nos custos de energia",
        descricao: "Custos de energia aumentaram 25% em relação ao mês anterior. Sugiro investigar causas e implementar medidas de economia.",
        gravidade: "media",
        status: "ativo",
        data_criacao: "2024-12-24T12:00:00",
        fonte: "Análise Financeira",
        recomendacoes: ["Auditoria energética", "Implementar economia", "Revisar contratos"]
      },
      {
        id: 4,
        tipo: "documento_pendente",
        titulo: "Documentos importantes não indexados",
        descricao: "Há 3 documentos enviados há mais de 7 dias que ainda não foram processados pela IA.",
        gravidade: "baixa",
        status: "ativo",
        data_criacao: "2024-12-23T14:20:00",
        fonte: "Sistema de Documentos",
        recomendacoes: ["Verificar processamento", "Reenviar documentos", "Contatar suporte"]
      }
    ]);

    // Templates
    setTemplates([
      {
        id: 1,
        nome: "Comunicado Manutenção",
        tipo: "comunicado",
        categoria: "manutencao",
        conteudo: "Prezados moradores, informamos que haverá manutenção de {equipamento} em {data} das {hora_inicio} às {hora_fim}. Pedimos compreensão pelo transtorno.",
        variaveis: ["equipamento", "data", "hora_inicio", "hora_fim"],
        uso_count: 15,
        ativo: true
      },
      {
        id: 2,
        nome: "Resposta Regulamento",
        tipo: "resposta",
        categoria: "regulamento",
        conteudo: "Conforme o regulamento interno, artigo {artigo}, {resposta_especifica}. Para mais informações, consulte o documento completo.",
        variaveis: ["artigo", "resposta_especifica"],
        uso_count: 32,
        ativo: true
      },
      {
        id: 3,
        nome: "Convocação Assembleia",
        tipo: "comunicado",
        categoria: "assembleia",
        conteudo: "Convocamos todos os condôminos para assembleia {tipo} no dia {data} às {hora} no {local}. Pauta: {pauta}",
        variaveis: ["tipo", "data", "hora", "local", "pauta"],
        uso_count: 8,
        ativo: true
      }
    ]);

    // Dashboard data
    setDashboardData({
      kpis: {
        conversas_total: 245,
        documentos_indexados: 28,
        alertas_ativos: 4,
        contratos_analisados: 12,
        broadcasts_enviados: 18,
        taxa_satisfacao: 94.2
      },
      insights: [
        {
          tipo: "tendencia",
          titulo: "Aumento de consultas sobre regulamento",
          descricao: "Houve um aumento de 35% nas consultas sobre regras de uso de áreas comuns",
          recomendacao: "Considere enviar um comunicado esclarecendo as principais regras",
          impacto: "medio"
        },
        {
          tipo: "oportunidade",
          titulo: "Contratos próximos ao vencimento",
          descricao: "3 contratos importantes vencem nos próximos 60 dias",
          recomendacao: "Inicie processo de renovação ou licitação",
          impacto: "alto"
        },
        {
          tipo: "economia",
          titulo: "Potencial economia identificada",
          descricao: "Análise de contratos indica possível economia de R$ 2.500/mês",
          recomendacao: "Renegociar contratos de fornecimento",
          impacto: "alto"
        }
      ]
    });
  };

  const loadChatHistory = () => {
    setChatMessages([
      {
        id: 1,
        tipo: "ia",
        conteudo: "Olá! Sou seu assistente de IA especializado em gestão condominial. Como posso ajudá-lo hoje?",
        timestamp: new Date().toISOString(),
        categoria: "saudacao"
      }
    ]);
  };

  const sendMessage = async () => {
    if (!currentMessage.trim()) return;

    const userMessage = {
      id: chatMessages.length + 1,
      tipo: "usuario",
      conteudo: currentMessage,
      timestamp: new Date().toISOString()
    };

    setChatMessages(prev => [...prev, userMessage]);
    setCurrentMessage('');
    setIsTyping(true);

    // Simular resposta da IA
    setTimeout(() => {
      const iaResponse = generateIAResponse(currentMessage);
      setChatMessages(prev => [...prev, iaResponse]);
      setIsTyping(false);
    }, 2000);
  };

  const generateIAResponse = (message) => {
    let response = {
      id: chatMessages.length + 2,
      tipo: "ia",
      timestamp: new Date().toISOString(),
      fontes: [],
      confianca: 0.95,
      sugestoes: []
    };

    if (message.toLowerCase().includes('regulamento') || message.toLowerCase().includes('regra')) {
      response.conteudo = "📋 Baseado no regulamento interno do condomínio, as regras para uso de áreas comuns são:\n\n• Horário de funcionamento: 6h às 22h\n• Reserva prévia obrigatória\n• Limite de 4 horas por reserva\n• Proibido consumo de bebidas alcoólicas\n\n**Fonte:** Regulamento Interno - Artigo 15";
      response.categoria = "regulamento";
      response.fontes = ["Regulamento Interno - Artigo 15", "Convenção Condominial - Seção 4.2"];
      response.sugestoes = ["Verificar disponibilidade", "Fazer reserva", "Consultar horários"];
    } else if (message.toLowerCase().includes('contrato') || message.toLowerCase().includes('prestador')) {
      response.conteudo = "📄 Analisando os contratos ativos, identifiquei:\n\n• **Contrato de Limpeza:** SLA de 24h, mas sem penalidades especificadas\n• **Contrato de Segurança:** Vence em 30 dias\n• **Contrato de Manutenção:** Valor 15% acima da média de mercado\n\n⚠️ **Recomendação:** Incluir cláusulas de multa por descumprimento de SLA\n\n**Fonte:** Análise de Contratos Ativos";
      response.categoria = "contrato";
      response.fontes = ["Contrato de Limpeza - Cláusula 8.1", "Lei 8.666/93 - Art. 77"];
      response.sugestoes = ["Revisar contratos", "Incluir penalidades", "Solicitar propostas"];
    } else if (message.toLowerCase().includes('whatsapp') || message.toLowerCase().includes('comunicado')) {
      response.conteudo = "📱 Posso ajudar você a criar e enviar comunicados via WhatsApp!\n\nPara manutenção de elevador, sugiro:\n\n*\"Prezados moradores, informamos que haverá manutenção preventiva do elevador amanhã das 8h às 12h. Pedimos compreensão pelo transtorno.\"*\n\n✅ Deseja que eu envie para todos os moradores?\n\n**Estatísticas recentes:**\n• Taxa de entrega: 96.7%\n• Taxa de leitura: 82.8%";
      response.categoria = "comunicacao";
      response.fontes = ["Template de Comunicados", "Métricas WhatsApp"];
      response.sugestoes = ["Enviar agora", "Agendar envio", "Personalizar texto"];
    } else if (message.toLowerCase().includes('financeiro') || message.toLowerCase().includes('custo')) {
      response.conteudo = "💰 **Análise Financeira Atual:**\n\n• Orçamento: 15% acima do previsto\n• Principal causa: Aumento de 25% nos custos de energia\n• Economia potencial identificada: R$ 2.500/mês\n\n📊 **Recomendações:**\n1. Auditoria energética\n2. Renegociação de contratos\n3. Implementar medidas de economia\n\n**Fonte:** Relatório Financeiro - Dezembro 2024";
      response.categoria = "financeiro";
      response.fontes = ["Relatório Financeiro", "Análise de Custos"];
      response.sugestoes = ["Ver detalhes", "Gerar relatório", "Agendar auditoria"];
    } else {
      response.conteudo = "🤖 Entendi sua consulta! Posso ajudar com:\n\n• 📋 **Regulamentos e normas**\n• 📄 **Análise de contratos**\n• 📱 **Comunicação via WhatsApp**\n• 💰 **Questões financeiras**\n• 🔧 **Gestão de chamados**\n• ⚖️ **Orientações jurídicas**\n\nPoderia ser mais específico sobre o que precisa saber?";
      response.categoria = "geral";
      response.fontes = ["Base de Conhecimento Geral"];
      response.sugestoes = ["Ver regulamento", "Analisar contratos", "Enviar comunicado"];
    }

    return response;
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

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const formatDateTime = (dateString) => {
    return new Date(dateString).toLocaleString('pt-BR');
  };

  const getStatusColor = (status) => {
    const colors = {
      'indexado': 'text-green-600 bg-green-100',
      'processando': 'text-yellow-600 bg-yellow-100',
      'erro': 'text-red-600 bg-red-100',
      'enviado': 'text-green-600 bg-green-100',
      'agendado': 'text-blue-600 bg-blue-100',
      'ativo': 'text-red-600 bg-red-100',
      'resolvido': 'text-green-600 bg-green-100'
    };
    return colors[status] || 'text-gray-600 bg-gray-100';
  };

  const getGravidadeColor = (gravidade) => {
    const colors = {
      'baixa': 'text-green-600 bg-green-100',
      'media': 'text-yellow-600 bg-yellow-100',
      'alta': 'text-red-600 bg-red-100',
      'critica': 'text-purple-600 bg-purple-100'
    };
    return colors[gravidade] || 'text-gray-600 bg-gray-100';
  };

  const renderChat = () => (
    <div className="flex flex-col h-full">
      {/* Chat Header */}
      <div className="bg-white border-b p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center">
            <div className="p-2 bg-blue-100 rounded-full mr-3">
              <Brain className="h-6 w-6 text-blue-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">Assistente IA Movaly</h3>
              <p className="text-sm text-gray-600">Especialista em gestão condominial</p>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
              <div className="w-2 h-2 bg-green-400 rounded-full mr-1"></div>
              Online
            </span>
          </div>
        </div>
      </div>

      {/* Chat Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50">
        {chatMessages.map((message) => (
          <div key={message.id} className={`flex ${message.tipo === 'usuario' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
              message.tipo === 'usuario' 
                ? 'bg-blue-600 text-white' 
                : 'bg-white text-gray-900 shadow-sm border'
            }`}>
              <div className="whitespace-pre-wrap">{message.conteudo}</div>
              
              {message.tipo === 'ia' && message.fontes && message.fontes.length > 0 && (
                <div className="mt-3 pt-3 border-t border-gray-200">
                  <p className="text-xs font-medium text-gray-600 mb-1">Fontes:</p>
                  {message.fontes.map((fonte, index) => (
                    <div key={index} className="text-xs text-gray-500 flex items-center">
                      <FileText className="h-3 w-3 mr-1" />
                      {fonte}
                    </div>
                  ))}
                </div>
              )}
              
              {message.tipo === 'ia' && message.sugestoes && message.sugestoes.length > 0 && (
                <div className="mt-3 pt-3 border-t border-gray-200">
                  <p className="text-xs font-medium text-gray-600 mb-2">Sugestões:</p>
                  <div className="flex flex-wrap gap-1">
                    {message.sugestoes.map((sugestao, index) => (
                      <button
                        key={index}
                        onClick={() => setCurrentMessage(sugestao)}
                        className="text-xs bg-gray-100 hover:bg-gray-200 text-gray-700 px-2 py-1 rounded"
                      >
                        {sugestao}
                      </button>
                    ))}
                  </div>
                </div>
              )}
              
              <div className="mt-2 text-xs opacity-70">
                {formatDateTime(message.timestamp)}
                {message.tipo === 'ia' && message.confianca && (
                  <span className="ml-2">• {Math.round(message.confianca * 100)}% confiança</span>
                )}
              </div>
            </div>
          </div>
        ))}
        
        {isTyping && (
          <div className="flex justify-start">
            <div className="bg-white text-gray-900 shadow-sm border px-4 py-2 rounded-lg">
              <div className="flex items-center space-x-1">
                <div className="flex space-x-1">
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                </div>
                <span className="text-sm text-gray-500 ml-2">IA está digitando...</span>
              </div>
            </div>
          </div>
        )}
        <div ref={chatEndRef} />
      </div>

      {/* Chat Input */}
      <div className="bg-white border-t p-4">
        <div className="flex items-center space-x-2">
          <div className="flex-1 relative">
            <input
              type="text"
              value={currentMessage}
              onChange={(e) => setCurrentMessage(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
              placeholder="Digite sua pergunta..."
              className="w-full border border-gray-300 rounded-lg px-4 py-2 pr-12 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>
          <button
            onClick={sendMessage}
            disabled={!currentMessage.trim() || isTyping}
            className="bg-blue-600 text-white p-2 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Send className="h-5 w-5" />
          </button>
        </div>
        
        {/* Quick Actions */}
        <div className="mt-3 flex flex-wrap gap-2">
          <button
            onClick={() => setCurrentMessage("Como funciona o regulamento de uso da piscina?")}
            className="text-sm bg-gray-100 hover:bg-gray-200 text-gray-700 px-3 py-1 rounded-full"
          >
            📋 Regulamento
          </button>
          <button
            onClick={() => setCurrentMessage("Analisar contratos ativos")}
            className="text-sm bg-gray-100 hover:bg-gray-200 text-gray-700 px-3 py-1 rounded-full"
          >
            📄 Contratos
          </button>
          <button
            onClick={() => setCurrentMessage("Enviar comunicado sobre manutenção")}
            className="text-sm bg-gray-100 hover:bg-gray-200 text-gray-700 px-3 py-1 rounded-full"
          >
            📱 WhatsApp
          </button>
          <button
            onClick={() => setCurrentMessage("Relatório financeiro do mês")}
            className="text-sm bg-gray-100 hover:bg-gray-200 text-gray-700 px-3 py-1 rounded-full"
          >
            💰 Financeiro
          </button>
        </div>
      </div>
    </div>
  );

  const renderDocumentos = () => (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold text-gray-900">Base de Conhecimento</h2>
        <button
          onClick={() => openModal('upload-documento')}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 flex items-center"
        >
          <Upload className="h-4 w-4 mr-2" />
          Upload Documento
        </button>
      </div>

      {/* Filtros */}
      <div className="bg-white p-4 rounded-lg shadow-sm border">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Tipo</label>
            <select className="w-full border border-gray-300 rounded-md px-3 py-2">
              <option value="">Todos</option>
              <option value="regulamento">Regulamento</option>
              <option value="contrato">Contrato</option>
              <option value="lei">Lei</option>
              <option value="convenção">Convenção</option>
              <option value="ata">Ata</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
            <select className="w-full border border-gray-300 rounded-md px-3 py-2">
              <option value="">Todos</option>
              <option value="indexado">Indexado</option>
              <option value="processando">Processando</option>
              <option value="erro">Erro</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Categoria</label>
            <select className="w-full border border-gray-300 rounded-md px-3 py-2">
              <option value="">Todas</option>
              <option value="normas">Normas</option>
              <option value="prestadores">Prestadores</option>
              <option value="juridico">Jurídico</option>
              <option value="financeiro">Financeiro</option>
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

      {/* Lista de Documentos */}
      <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Documento
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Tipo/Categoria
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Tamanho
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Data Upload
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Ações
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {documentos.map((doc) => (
                <tr key={doc.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center">
                      <div className="p-2 bg-blue-100 rounded mr-3">
                        <FileText className="h-5 w-5 text-blue-600" />
                      </div>
                      <div>
                        <div className="text-sm font-medium text-gray-900">{doc.nome}</div>
                        {doc.indexado && (
                          <div className="text-xs text-green-600 flex items-center mt-1">
                            <CheckCircle className="h-3 w-3 mr-1" />
                            Indexado pela IA
                          </div>
                        )}
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div>
                      <div className="text-sm font-medium text-gray-900 capitalize">{doc.tipo}</div>
                      <div className="text-sm text-gray-500 capitalize">{doc.categoria}</div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(doc.status)}`}>
                      {doc.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {formatFileSize(doc.tamanho)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {formatDateTime(doc.data_upload)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <div className="flex space-x-2">
                      <button
                        onClick={() => openModal('view-documento', doc)}
                        className="text-blue-600 hover:text-blue-900"
                      >
                        <Eye className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => openModal('download-documento', doc)}
                        className="text-green-600 hover:text-green-900"
                      >
                        <Download className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => openModal('delete-documento', doc)}
                        className="text-red-600 hover:text-red-900"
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
    </div>
  );

  const renderWhatsApp = () => (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold text-gray-900">Comunicação WhatsApp</h2>
        <button
          onClick={() => openModal('novo-broadcast')}
          className="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 flex items-center"
        >
          <Smartphone className="h-4 w-4 mr-2" />
          Novo Broadcast
        </button>
      </div>

      {/* Estatísticas Gerais */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Broadcasts Enviados</p>
              <p className="text-2xl font-bold text-gray-900">18</p>
            </div>
            <div className="p-3 bg-green-100 rounded-full">
              <MessageSquare className="h-6 w-6 text-green-600" />
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Taxa de Entrega</p>
              <p className="text-2xl font-bold text-gray-900">97.8%</p>
            </div>
            <div className="p-3 bg-blue-100 rounded-full">
              <CheckCircle className="h-6 w-6 text-blue-600" />
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Taxa de Leitura</p>
              <p className="text-2xl font-bold text-gray-900">87.0%</p>
            </div>
            <div className="p-3 bg-purple-100 rounded-full">
              <Eye className="h-6 w-6 text-purple-600" />
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Taxa de Resposta</p>
              <p className="text-2xl font-bold text-gray-900">6.8%</p>
            </div>
            <div className="p-3 bg-yellow-100 rounded-full">
              <MessageCircle className="h-6 w-6 text-yellow-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Lista de Broadcasts */}
      <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
        <div className="px-6 py-4 border-b">
          <h3 className="text-lg font-medium text-gray-900">Histórico de Broadcasts</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Mensagem
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Segmentação
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Métricas
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Data Envio
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Ações
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {broadcasts.map((broadcast) => (
                <tr key={broadcast.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4">
                    <div className="text-sm text-gray-900">
                      {broadcast.mensagem.substring(0, 60)}...
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900 capitalize">{broadcast.segmentacao}</div>
                    <div className="text-sm text-gray-500">{broadcast.destinatarios_total} destinatários</div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(broadcast.status)}`}>
                      {broadcast.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900">
                      <div>Entrega: {broadcast.taxa_entrega}%</div>
                      <div>Leitura: {broadcast.taxa_leitura}%</div>
                      <div>Resposta: {broadcast.taxa_resposta}%</div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {formatDateTime(broadcast.data_envio)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <div className="flex space-x-2">
                      <button
                        onClick={() => openModal('metricas-broadcast', broadcast)}
                        className="text-blue-600 hover:text-blue-900"
                      >
                        <BarChart3 className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => openModal('view-broadcast', broadcast)}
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

  const renderAlertas = () => (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold text-gray-900">Alertas Inteligentes</h2>
        <div className="flex items-center space-x-2">
          <span className="text-sm text-gray-600">{alertas.filter(a => a.status === 'ativo').length} alertas ativos</span>
        </div>
      </div>

      {/* Filtros */}
      <div className="bg-white p-4 rounded-lg shadow-sm border">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Tipo</label>
            <select className="w-full border border-gray-300 rounded-md px-3 py-2">
              <option value="">Todos</option>
              <option value="contrato_vencimento">Vencimento de Contrato</option>
              <option value="sla_descumprido">SLA Descumprido</option>
              <option value="custo_elevado">Custo Elevado</option>
              <option value="documento_pendente">Documento Pendente</option>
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
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
            <select className="w-full border border-gray-300 rounded-md px-3 py-2">
              <option value="">Todos</option>
              <option value="ativo">Ativo</option>
              <option value="resolvido">Resolvido</option>
              <option value="ignorado">Ignorado</option>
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

      {/* Lista de Alertas */}
      <div className="space-y-4">
        {alertas.map((alerta) => (
          <div key={alerta.id} className="bg-white rounded-lg shadow-sm border p-6">
            <div className="flex items-start justify-between">
              <div className="flex items-start">
                <div className={`p-2 rounded-full mr-4 ${getGravidadeColor(alerta.gravidade)}`}>
                  <AlertTriangle className="h-5 w-5" />
                </div>
                <div className="flex-1">
                  <div className="flex items-center space-x-2 mb-2">
                    <h3 className="text-lg font-medium text-gray-900">{alerta.titulo}</h3>
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getGravidadeColor(alerta.gravidade)}`}>
                      {alerta.gravidade}
                    </span>
                  </div>
                  <p className="text-gray-600 mb-3">{alerta.descricao}</p>
                  
                  {alerta.recomendacoes && alerta.recomendacoes.length > 0 && (
                    <div className="mb-3">
                      <p className="text-sm font-medium text-gray-700 mb-2">Recomendações:</p>
                      <ul className="space-y-1">
                        {alerta.recomendacoes.map((rec, index) => (
                          <li key={index} className="text-sm text-gray-600 flex items-center">
                            <Lightbulb className="h-3 w-3 text-yellow-500 mr-2" />
                            {rec}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                  
                  <div className="flex items-center text-sm text-gray-500 space-x-4">
                    <span className="flex items-center">
                      <Clock className="h-4 w-4 mr-1" />
                      {formatDateTime(alerta.data_criacao)}
                    </span>
                    <span className="flex items-center">
                      <FileText className="h-4 w-4 mr-1" />
                      {alerta.fonte}
                    </span>
                  </div>
                </div>
              </div>
              
              <div className="flex items-center space-x-2">
                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(alerta.status)}`}>
                  {alerta.status}
                </span>
                <button
                  onClick={() => openModal('resolver-alerta', alerta)}
                  className="text-green-600 hover:text-green-900"
                >
                  <CheckCircle className="h-5 w-5" />
                </button>
                <button
                  onClick={() => openModal('view-alerta', alerta)}
                  className="text-gray-600 hover:text-gray-900"
                >
                  <Eye className="h-5 w-5" />
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );

  const renderDashboard = () => (
    <div className="space-y-6">
      {/* KPIs */}
      <div className="grid grid-cols-1 md:grid-cols-6 gap-6">
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Conversas</p>
              <p className="text-2xl font-bold text-gray-900">{dashboardData.kpis?.conversas_total || 0}</p>
            </div>
            <div className="p-3 bg-blue-100 rounded-full">
              <MessageCircle className="h-6 w-6 text-blue-600" />
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Documentos</p>
              <p className="text-2xl font-bold text-gray-900">{dashboardData.kpis?.documentos_indexados || 0}</p>
            </div>
            <div className="p-3 bg-green-100 rounded-full">
              <FileText className="h-6 w-6 text-green-600" />
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Alertas</p>
              <p className="text-2xl font-bold text-gray-900">{dashboardData.kpis?.alertas_ativos || 0}</p>
            </div>
            <div className="p-3 bg-red-100 rounded-full">
              <Bell className="h-6 w-6 text-red-600" />
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Contratos</p>
              <p className="text-2xl font-bold text-gray-900">{dashboardData.kpis?.contratos_analisados || 0}</p>
            </div>
            <div className="p-3 bg-purple-100 rounded-full">
              <FileCheck className="h-6 w-6 text-purple-600" />
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Broadcasts</p>
              <p className="text-2xl font-bold text-gray-900">{dashboardData.kpis?.broadcasts_enviados || 0}</p>
            </div>
            <div className="p-3 bg-yellow-100 rounded-full">
              <Smartphone className="h-6 w-6 text-yellow-600" />
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Satisfação</p>
              <p className="text-2xl font-bold text-gray-900">{dashboardData.kpis?.taxa_satisfacao || 0}%</p>
            </div>
            <div className="p-3 bg-indigo-100 rounded-full">
              <Star className="h-6 w-6 text-indigo-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Insights da IA */}
      <div className="bg-white p-6 rounded-lg shadow-sm border">
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <Brain className="h-5 w-5 text-blue-500 mr-2" />
          Insights Inteligentes
        </h3>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {dashboardData.insights?.map((insight, index) => (
            <div key={index} className="border rounded-lg p-4">
              <div className="flex items-center mb-3">
                <div className={`p-2 rounded-full mr-3 ${
                  insight.tipo === 'tendencia' ? 'bg-blue-100' :
                  insight.tipo === 'oportunidade' ? 'bg-green-100' : 'bg-yellow-100'
                }`}>
                  {insight.tipo === 'tendencia' ? <TrendingUp className="h-4 w-4 text-blue-600" /> :
                   insight.tipo === 'oportunidade' ? <Target className="h-4 w-4 text-green-600" /> :
                   <DollarSign className="h-4 w-4 text-yellow-600" />}
                </div>
                <h4 className="font-medium text-gray-900">{insight.titulo}</h4>
              </div>
              <p className="text-sm text-gray-600 mb-3">{insight.descricao}</p>
              <div className="bg-gray-50 p-3 rounded-lg">
                <p className="text-sm font-medium text-gray-700 mb-1">Recomendação:</p>
                <p className="text-sm text-gray-600">{insight.recomendacao}</p>
              </div>
              <div className="mt-3 flex justify-between items-center">
                <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
                  insight.impacto === 'alto' ? 'bg-red-100 text-red-800' :
                  insight.impacto === 'medio' ? 'bg-yellow-100 text-yellow-800' :
                  'bg-green-100 text-green-800'
                }`}>
                  Impacto {insight.impacto}
                </span>
                <button className="text-blue-600 hover:text-blue-800 text-sm font-medium">
                  Ver detalhes →
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Alertas Recentes */}
      <div className="bg-white p-6 rounded-lg shadow-sm border">
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <AlertTriangle className="h-5 w-5 text-red-500 mr-2" />
          Alertas Recentes
        </h3>
        <div className="space-y-3">
          {alertas.slice(0, 3).map((alerta) => (
            <div key={alerta.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <div className="flex items-center">
                <div className={`p-2 rounded-full mr-3 ${getGravidadeColor(alerta.gravidade)}`}>
                  <AlertTriangle className="h-4 w-4" />
                </div>
                <div>
                  <p className="font-medium text-gray-900">{alerta.titulo}</p>
                  <p className="text-sm text-gray-600">{alerta.descricao.substring(0, 80)}...</p>
                </div>
              </div>
              <div className="text-right">
                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getGravidadeColor(alerta.gravidade)}`}>
                  {alerta.gravidade}
                </span>
                <p className="text-sm text-gray-600 mt-1">{formatDateTime(alerta.data_criacao)}</p>
              </div>
            </div>
          ))}
        </div>
        <div className="mt-4 text-center">
          <button
            onClick={() => setActiveTab('alertas')}
            className="text-blue-600 hover:text-blue-800 font-medium"
          >
            Ver todos os alertas →
          </button>
        </div>
      </div>
    </div>
  );

  const renderModal = () => {
    if (!showModal) return null;

    const renderModalContent = () => {
      switch (modalType) {
        case 'upload-documento':
          return (
            <div className="space-y-4">
              <h3 className="text-lg font-medium text-gray-900">Upload de Documento</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Arquivo</label>
                  <input
                    type="file"
                    accept=".pdf,.doc,.docx"
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Tipo</label>
                    <select className="w-full border border-gray-300 rounded-md px-3 py-2">
                      <option value="regulamento">Regulamento</option>
                      <option value="contrato">Contrato</option>
                      <option value="lei">Lei</option>
                      <option value="convenção">Convenção</option>
                      <option value="ata">Ata</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Categoria</label>
                    <select className="w-full border border-gray-300 rounded-md px-3 py-2">
                      <option value="normas">Normas</option>
                      <option value="prestadores">Prestadores</option>
                      <option value="juridico">Jurídico</option>
                      <option value="financeiro">Financeiro</option>
                    </select>
                  </div>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Descrição</label>
                  <textarea
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                    rows="3"
                    placeholder="Descrição do documento..."
                  />
                </div>
              </div>
            </div>
          );

        case 'novo-broadcast':
          return (
            <div className="space-y-4">
              <h3 className="text-lg font-medium text-gray-900">Novo Broadcast WhatsApp</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Mensagem</label>
                  <textarea
                    className="w-full border border-gray-300 rounded-md px-3 py-2"
                    rows="4"
                    placeholder="Digite sua mensagem..."
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Segmentação</label>
                    <select className="w-full border border-gray-300 rounded-md px-3 py-2">
                      <option value="todos">Todos os moradores</option>
                      <option value="torre">Por torre</option>
                      <option value="bloco">Por bloco</option>
                      <option value="unidades">Unidades específicas</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Agendamento</label>
                    <input
                      type="datetime-local"
                      className="w-full border border-gray-300 rounded-md px-3 py-2"
                    />
                  </div>
                </div>
                <div className="bg-blue-50 p-4 rounded-lg">
                  <h4 className="font-medium text-blue-900 mb-2">Preview</h4>
                  <div className="bg-white p-3 rounded-lg border">
                    <p className="text-sm text-gray-600">Sua mensagem aparecerá aqui...</p>
                  </div>
                </div>
              </div>
            </div>
          );

        default:
          return <div>Conteúdo não encontrado</div>;
      }
    };

    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
        <div className="bg-white rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto">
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
    { id: 'dashboard', name: 'Dashboard', icon: BarChart3 },
    { id: 'chat', name: 'Chat IA', icon: MessageCircle },
    { id: 'documentos', name: 'Documentos', icon: FileText },
    { id: 'whatsapp', name: 'WhatsApp', icon: Smartphone },
    { id: 'alertas', name: 'Alertas', icon: Bell }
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
                <Brain className="h-8 w-8 text-indigo-600 mr-3" />
                <div>
                  <h1 className="text-2xl font-bold text-gray-900">IA Advisor</h1>
                  <p className="text-sm text-gray-600">Assistente inteligente para gestão condominial</p>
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
                      ? 'border-indigo-500 text-indigo-600'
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
      <div className={`${activeTab === 'chat' ? 'h-[calc(100vh-140px)]' : ''}`}>
        <div className={`${activeTab === 'chat' ? 'h-full' : 'max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8'}`}>
          {activeTab === 'dashboard' && renderDashboard()}
          {activeTab === 'chat' && (
            <div className="h-full max-w-4xl mx-auto">
              {renderChat()}
            </div>
          )}
          {activeTab === 'documentos' && renderDocumentos()}
          {activeTab === 'whatsapp' && renderWhatsApp()}
          {activeTab === 'alertas' && renderAlertas()}
        </div>
      </div>

      {/* Modal */}
      {renderModal()}
    </div>
  );
};

export default IAAdvisorModule;

