import React, { useState } from 'react';
import { 
  ChevronDown, 
  ChevronUp, 
  Search, 
  Building, 
  Users, 
  Vote, 
  Phone, 
  DollarSign, 
  Gift, 
  Shield, 
  Brain, 
  Crown,
  HelpCircle,
  BookOpen,
  MessageCircle,
  Star
} from 'lucide-react';

/**
 * Página completa de FAQ do Sistema Movaly
 * 
 * Funcionalidades:
 * - FAQ organizado por módulos
 * - Busca em tempo real
 * - Expansão/colapso de seções
 * - Navegação por categorias
 * - Interface responsiva
 * - Avaliação de utilidade
 * 
 * @param {Object} props - Propriedades do componente
 * @param {Function} props.onBack - Função para voltar
 */
const FAQPage = ({ onBack }) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [expandedSections, setExpandedSections] = useState({});
  const [expandedQuestions, setExpandedQuestions] = useState({});
  const [selectedCategory, setSelectedCategory] = useState('all');

  // Base de conhecimento completa do FAQ
  const faqData = {
    condominios: {
      title: "🏢 Condomínios",
      icon: Building,
      color: "blue",
      questions: [
        {
          id: "cond_001",
          question: "Como cadastrar um novo condomínio no sistema?",
          answer: "Para cadastrar um novo condomínio: 1) Acesse o módulo Condomínios, 2) Clique em 'Novo Condomínio', 3) Preencha os dados obrigatórios (nome, CNPJ, endereço), 4) Configure o plano de assinatura, 5) Defina o síndico responsável, 6) Salve as informações. O sistema validará automaticamente o CNPJ e CEP.",
          tags: ["cadastro", "novo", "criação"]
        },
        {
          id: "cond_002", 
          question: "Quais são os diferentes tipos de condomínio suportados?",
          answer: "O sistema suporta: Residencial (apartamentos e casas), Comercial (salas e lojas), Misto (residencial + comercial), Condomínio Clube (com áreas de lazer), e Loteamento (casas em lotes). Cada tipo tem configurações específicas para unidades e áreas comuns.",
          tags: ["tipos", "categorias"]
        },
        {
          id: "cond_003",
          question: "Como alterar o plano de assinatura do condomínio?",
          answer: "Apenas o Admin Master pode alterar planos. Acesse Admin Master > Gestão de Tenants > selecione o condomínio > Alterar Plano. Os planos disponíveis são: Starter (R$ 299,90), Pro (R$ 599,90) e Enterprise (R$ 1.299,90). A alteração é efetivada no próximo ciclo de cobrança.",
          tags: ["plano", "assinatura", "upgrade"]
        },
        {
          id: "cond_004",
          question: "Como configurar as áreas comuns do condomínio?",
          answer: "No módulo Condomínios, acesse 'Áreas Comuns': 1) Clique em 'Nova Área', 2) Defina o tipo (piscina, salão, quadra, etc.), 3) Configure capacidade máxima, 4) Defina taxa de uso (se houver), 5) Estabeleça regras de reserva, 6) Configure horários de funcionamento. Cada área pode ter modo de reserva direto ou por sorteio.",
          tags: ["áreas comuns", "configuração", "reserva"]
        },
        {
          id: "cond_005",
          question: "Como funciona a gestão de unidades?",
          answer: "Cada unidade possui: número/identificação, torre/bloco, área privativa, número de quartos/banheiros, vagas de garagem, fração ideal, valor IPTU. O status pode ser: ocupada, vazia, em reforma ou alugada. As unidades são vinculadas aos proprietários/moradores automaticamente.",
          tags: ["unidades", "gestão", "propriedades"]
        },
        {
          id: "cond_006",
          question: "Como gerar relatórios do condomínio?",
          answer: "Acesse 'Relatórios' no módulo: Relatório de Unidades (ocupação, proprietários), Relatório Financeiro (receitas, despesas, inadimplência), Relatório de Assembleias (participação, votações), Relatório de Chamados (SLA, satisfação). Todos podem ser exportados em PDF ou Excel com filtros por período.",
          tags: ["relatórios", "exportar", "dados"]
        }
      ]
    },
    moradores: {
      title: "👥 Moradores", 
      icon: Users,
      color: "green",
      questions: [
        {
          id: "mor_001",
          question: "Como cadastrar um novo morador?",
          answer: "No módulo Moradores: 1) Clique em 'Novo Morador', 2) Selecione a unidade, 3) Preencha dados pessoais (nome, CPF, RG, telefone), 4) Defina o tipo (proprietário, inquilino, familiar), 5) Configure elegibilidade para sorteios, 6) Defina número de vagas permitidas. O sistema valida CPF automaticamente.",
          tags: ["cadastro", "novo morador", "dados"]
        },
        {
          id: "mor_002",
          question: "Quais são os tipos de morador disponíveis?",
          answer: "Tipos disponíveis: Proprietário (dono da unidade), Inquilino (aluga a unidade), Familiar (parente do proprietário), Responsável (responsável legal). Cada tipo tem permissões diferentes para votações, sorteios e uso de áreas comuns.",
          tags: ["tipos", "categorias", "permissões"]
        },
        {
          id: "mor_003", 
          question: "Como funciona a elegibilidade para sorteios?",
          answer: "A elegibilidade é configurada por morador e considera: 1) Status ativo no condomínio, 2) Adimplência com taxas condominiais, 3) Cumprimento do regulamento interno, 4) Tempo mínimo de moradia (configurável), 5) Tipo de morador (proprietários têm prioridade). O sistema calcula automaticamente a elegibilidade.",
          tags: ["sorteios", "elegibilidade", "critérios"]
        },
        {
          id: "mor_004",
          question: "Como gerenciar múltiplos moradores por unidade?",
          answer: "Uma unidade pode ter vários moradores: 1) Proprietário principal, 2) Cônjuge/companheiro, 3) Filhos maiores de idade, 4) Inquilinos. Cada um tem registro individual com CPF único. O proprietário principal tem autoridade sobre decisões da unidade.",
          tags: ["múltiplos", "família", "hierarquia"]
        },
        {
          id: "mor_005",
          question: "Como funciona o controle de vagas de garagem?",
          answer: "Cada morador pode ter direito a um número específico de vagas baseado em: 1) Fração ideal da unidade, 2) Regulamento do condomínio, 3) Vagas adquiridas separadamente. O sistema controla automaticamente a disponibilidade e pode gerar sorteios para vagas extras.",
          tags: ["vagas", "garagem", "direitos"]
        },
        {
          id: "mor_006",
          question: "Como atualizar dados de contato dos moradores?",
          answer: "Os próprios moradores podem atualizar: telefone, email, WhatsApp através do app/portal. Dados como CPF, RG e nome completo só podem ser alterados pelo síndico com documentação comprobatória. O sistema mantém histórico de todas as alterações para auditoria.",
          tags: ["atualização", "contato", "dados pessoais"]
        }
      ]
    },
    assembleias: {
      title: "🗳️ Assembleias",
      icon: Vote, 
      color: "purple",
      questions: [
        {
          id: "ass_001",
          question: "Como agendar uma nova assembleia?",
          answer: "No módulo Assembleias: 1) Clique em 'Nova Assembleia', 2) Defina tipo (ordinária, extraordinária), 3) Configure data, horário e local, 4) Defina quórum mínimo, 5) Adicione pautas de votação, 6) Configure link público para transparência, 7) Envie convocação automática por email/WhatsApp.",
          tags: ["agendar", "nova", "convocação"]
        },
        {
          id: "ass_002",
          question: "Quais são os tipos de assembleia disponíveis?",
          answer: "Tipos suportados: Ordinária (anual obrigatória), Extraordinária (demandas específicas), Online (100% virtual), Híbrida (presencial + online). Cada tipo tem regras específicas de quórum, convocação e validade das decisões conforme legislação vigente.",
          tags: ["tipos", "modalidades", "regras"]
        },
        {
          id: "ass_003",
          question: "Como funciona o sistema de votação online?",
          answer: "Votação segura com: 1) Autenticação por CPF + senha, 2) Voto ponderado por fração ideal, 3) Criptografia end-to-end, 4) Auditoria completa (quem votou quando), 5) Impossibilidade de alteração após confirmação, 6) Apuração automática em tempo real, 7) Ata digital assinada.",
          tags: ["votação", "online", "segurança"]
        },
        {
          id: "ass_004", 
          question: "Como gerenciar procurações para assembleias?",
          answer: "Sistema de procurações digitais: 1) Outorgante solicita procuração via app, 2) Indica o procurador (deve ser morador), 3) Sistema valida elegibilidade, 4) Procurador aceita digitalmente, 5) Procuração fica válida para a assembleia específica, 6) Voto é registrado em nome do outorgante.",
          tags: ["procuração", "representação", "delegação"]
        },
        {
          id: "ass_005",
          question: "Como funciona o controle de quórum?",
          answer: "Quórum calculado automaticamente: 1) Baseado em frações ideais dos presentes, 2) Atualização em tempo real conforme check-ins, 3) Considera procurações válidas, 4) Alerta quando quórum mínimo é atingido, 5) Bloqueio de votações sem quórum, 6) Relatório detalhado de participação.",
          tags: ["quórum", "participação", "controle"]
        },
        {
          id: "ass_006",
          question: "Como gerar a ata da assembleia?",
          answer: "Ata gerada automaticamente com: 1) Lista de presentes e procurações, 2) Todas as pautas discutidas, 3) Resultados detalhados das votações, 4) Horários de início e fim, 5) Assinatura digital do síndico, 6) Hash de integridade, 7) Disponibilização no link público para transparência total.",
          tags: ["ata", "documentação", "transparência"]
        }
      ]
    },
    chamados: {
      title: "📞 Chamados",
      icon: Phone,
      color: "orange", 
      questions: [
        {
          id: "cha_001",
          question: "Como abrir um chamado de manutenção?",
          answer: "Abertura de chamado: 1) Acesse o módulo Chamados ou escaneie QR Code do local, 2) Selecione o tipo (elétrica, hidráulica, limpeza, etc.), 3) Descreva o problema detalhadamente, 4) Anexe fotos/vídeos, 5) Defina prioridade, 6) Confirme abertura. Você receberá um protocolo único para acompanhamento.",
          tags: ["abrir", "manutenção", "protocolo"]
        },
        {
          id: "cha_002",
          question: "Como funciona o sistema de QR Codes?",
          answer: "Cada área/equipamento tem QR Code único que: 1) Identifica automaticamente o local, 2) Pré-preenche dados do chamado, 3) Permite abertura rápida via celular, 4) Funciona offline (dados salvos localmente), 5) Gera estatísticas por local, 6) Facilita manutenção preventiva.",
          tags: ["qr code", "identificação", "mobile"]
        },
        {
          id: "cha_003",
          question: "Como acompanhar o status do meu chamado?",
          answer: "Acompanhamento em tempo real: 1) Consulte pelo número do protocolo, 2) Receba notificações automáticas por WhatsApp/email, 3) Veja timeline completa de atualizações, 4) Converse diretamente com o técnico, 5) Acompanhe SLA de atendimento, 6) Avalie o serviço após conclusão.",
          tags: ["acompanhar", "status", "notificações"]
        },
        {
          id: "cha_004",
          question: "Quais são os níveis de prioridade dos chamados?",
          answer: "Prioridades definidas: Crítica (emergência, 2h SLA), Alta (urgente, 8h SLA), Média (importante, 24h SLA), Baixa (rotina, 72h SLA). O sistema calcula automaticamente baseado no tipo de problema e pode escalar prioridade conforme tempo de resposta.",
          tags: ["prioridade", "sla", "emergência"]
        },
        {
          id: "cha_005", 
          question: "Como funciona a atribuição de técnicos?",
          answer: "Atribuição inteligente: 1) Sistema identifica técnicos qualificados por tipo de serviço, 2) Considera disponibilidade e localização, 3) Distribui carga de trabalho equilibradamente, 4) Permite atribuição manual pelo síndico, 5) Técnico recebe notificação instantânea, 6) Pode rejeitar se indisponível.",
          tags: ["técnicos", "atribuição", "distribuição"]
        },
        {
          id: "cha_006",
          question: "Como avaliar o atendimento recebido?",
          answer: "Sistema de avaliação: 1) Após conclusão, receba link de avaliação, 2) Note de 1 a 5 estrelas, 3) Comente sobre qualidade, pontualidade e cortesia, 4) Avaliações ficam no histórico do técnico, 5) Influenciam futuras atribuições, 6) Geram relatórios de satisfação para o síndico.",
          tags: ["avaliação", "satisfação", "feedback"]
        }
      ]
    },
    financeiro: {
      title: "💰 Financeiro",
      icon: DollarSign,
      color: "emerald",
      questions: [
        {
          id: "fin_001",
          question: "Como gerar boletos de condomínio?",
          answer: "Geração automática de boletos: 1) Configure valores por unidade, 2) Defina data de vencimento (ex: dia 10), 3) Sistema gera automaticamente todo mês, 4) Inclui multa e juros por atraso, 5) Envia por email/WhatsApp, 6) Disponibiliza 2ª via no app, 7) Integra com bancos para confirmação de pagamento.",
          tags: ["boletos", "geração", "automático"]
        },
        {
          id: "fin_002",
          question: "Como funciona o controle de inadimplência?",
          answer: "Controle automático: 1) Identifica boletos vencidos diariamente, 2) Aplica multa e juros conforme configuração, 3) Envia lembretes automáticos, 4) Bloqueia acesso a áreas comuns (opcional), 5) Gera relatórios de inadimplência, 6) Permite negociação de parcelamento, 7) Integra com serviços de proteção ao crédito.",
          tags: ["inadimplência", "cobrança", "controle"]
        },
        {
          id: "fin_003",
          question: "Como configurar diferentes tipos de cobrança?",
          answer: "Tipos de cobrança: Condomínio ordinário (mensal fixo), Taxa extraordinária (obras, reformas), Multas (infrações), Fundo de reserva (emergências), Taxas de uso (áreas comuns). Cada tipo tem configuração específica de valor, vencimento e regras de cobrança.",
          tags: ["tipos", "cobrança", "configuração"]
        },
        {
          id: "fin_004",
          question: "Como acompanhar o fluxo de caixa?",
          answer: "Dashboard financeiro em tempo real: 1) Receitas vs despesas mensais, 2) Projeção de fluxo de caixa, 3) Taxa de inadimplência, 4) Reservas disponíveis, 5) Gráficos de tendências, 6) Alertas de baixo caixa, 7) Relatórios contábeis (DRE, Balanço) para prestação de contas.",
          tags: ["fluxo de caixa", "dashboard", "relatórios"]
        },
        {
          id: "fin_005",
          question: "Como fazer a prestação de contas?",
          answer: "Prestação de contas transparente: 1) Relatórios mensais automáticos, 2) Demonstrativo de receitas e despesas, 3) Comprovantes de todos os gastos, 4) Saldo de contas bancárias, 5) Investimentos do fundo de reserva, 6) Comparativo orçado vs realizado, 7) Disponibilização pública no portal.",
          tags: ["prestação", "contas", "transparência"]
        },
        {
          id: "fin_006",
          question: "Como integrar com bancos?",
          answer: "Integração bancária via Open Banking: 1) Conecte contas do condomínio, 2) Importação automática de extratos, 3) Conciliação automática de pagamentos, 4) Geração de boletos registrados, 5) Confirmação de recebimentos em tempo real, 6) Relatórios de movimentação bancária.",
          tags: ["bancos", "integração", "open banking"]
        }
      ]
    },
    sorteios: {
      title: "🎁 Sorteios",
      icon: Gift,
      color: "pink",
      questions: [
        {
          id: "sor_001", 
          question: "Como criar um novo sorteio?",
          answer: "Criação de sorteio: 1) Acesse módulo Sorteios, 2) Clique 'Novo Sorteio', 3) Defina o que será sorteado (vagas, áreas, brindes), 4) Configure critérios de elegibilidade, 5) Defina data e horário, 6) Ative inscrições, 7) Sistema gera link público para transparência total.",
          tags: ["criar", "novo", "configurar"]
        },
        {
          id: "sor_002",
          question: "Como funciona o algoritmo de sorteio?",
          answer: "Algoritmo transparente e auditável: 1) Usa Random.org para números verdadeiramente aleatórios, 2) Gera seed único baseado em timestamp, 3) Aplica regras de prioridade (idosos, deficientes), 4) Grava vídeo do sorteio, 5) Gera hash de integridade, 6) Disponibiliza código-fonte para auditoria.",
          tags: ["algoritmo", "transparência", "auditoria"]
        },
        {
          id: "sor_003",
          question: "Quais são os critérios de elegibilidade?",
          answer: "Critérios configuráveis: 1) Adimplência com condomínio, 2) Tempo mínimo de moradia, 3) Tipo de morador (proprietário/inquilino), 4) Não ter sido contemplado recentemente, 5) Cumprimento do regulamento, 6) Critérios especiais (família, idade). Sistema valida automaticamente.",
          tags: ["elegibilidade", "critérios", "validação"]
        },
        {
          id: "sor_004",
          question: "Como acompanhar um sorteio em andamento?",
          answer: "Acompanhamento em tempo real: 1) Link público para todos assistirem, 2) Lista de inscritos (sem identificação), 3) Transmissão ao vivo do sorteio, 4) Resultado imediato, 5) Gravação disponível permanentemente, 6) Ata digital assinada, 7) Notificação automática aos contemplados.",
          tags: ["acompanhar", "tempo real", "transmissão"]
        },
        {
          id: "sor_005",
          question: "Como funciona a escolha após ser contemplado?",
          answer: "Processo de escolha: 1) Contemplado recebe notificação, 2) Tem prazo para escolher (configurável), 3) Vê opções disponíveis em ordem de sorteio, 4) Confirma escolha no sistema, 5) Se não escolher no prazo, passa para próximo, 6) Sistema registra toda a sequência para auditoria.",
          tags: ["escolha", "contemplado", "prazo"]
        },
        {
          id: "sor_006",
          question: "Como garantir a transparência do sorteio?",
          answer: "Transparência total: 1) Link público acessível a todos, 2) Código-fonte do algoritmo disponível, 3) Gravação completa do processo, 4) Hash de integridade verificável, 5) Ata digital assinada, 6) Histórico imutável, 7) Possibilidade de auditoria externa independente.",
          tags: ["transparência", "auditoria", "verificação"]
        }
      ]
    },
    seguranca: {
      title: "🔒 Segurança",
      icon: Shield,
      color: "red",
      questions: [
        {
          id: "seg_001",
          question: "Como funciona o controle de acesso?",
          answer: "Sistema completo de controle: 1) Cadastro de funcionários (porteiros, seguranças), 2) Registro de entrada/saída de moradores e visitantes, 3) Controle por turnos, 4) Relatórios de movimentação, 5) Alertas de segurança, 6) Integração com câmeras, 7) Backup automático de dados.",
          tags: ["controle", "acesso", "funcionários"]
        },
        {
          id: "seg_002",
          question: "Como cadastrar funcionários de segurança?",
          answer: "Cadastro completo: 1) Dados pessoais (nome, CPF, RG), 2) Cargo (porteiro, segurança, zelador), 3) Turno de trabalho, 4) Contatos de emergência, 5) Documentos digitalizados, 6) Treinamentos realizados, 7) Histórico de ocorrências, 8) Avaliações de desempenho.",
          tags: ["funcionários", "cadastro", "dados"]
        },
        {
          id: "seg_003",
          question: "Como registrar visitantes?",
          answer: "Registro de visitantes: 1) Identificação na portaria, 2) Dados básicos (nome, documento), 3) Unidade a visitar, 4) Autorização do morador, 5) Foto para identificação, 6) Horário de entrada/saída, 7) Motivo da visita, 8) Relatórios de frequência.",
          tags: ["visitantes", "registro", "autorização"]
        },
        {
          id: "seg_004",
          question: "Como funciona o sistema de incidentes?",
          answer: "Gestão de incidentes: 1) Registro imediato de ocorrências, 2) Classificação por gravidade, 3) Fotos e evidências, 4) Notificação automática ao síndico, 5) Acompanhamento de resolução, 6) Relatórios estatísticos, 7) Integração com autoridades quando necessário.",
          tags: ["incidentes", "ocorrências", "segurança"]
        },
        {
          id: "seg_005",
          question: "Como integrar com câmeras de segurança?",
          answer: "Integração com CCTV: 1) Conexão com sistema de câmeras, 2) Gravação automática de eventos, 3) Alertas de movimento, 4) Backup em nuvem, 5) Acesso remoto autorizado, 6) Retenção configurável, 7) Relatórios de funcionamento das câmeras.",
          tags: ["câmeras", "cctv", "monitoramento"]
        },
        {
          id: "seg_006",
          question: "Como gerar relatórios de segurança?",
          answer: "Relatórios abrangentes: 1) Movimentação diária/mensal, 2) Incidentes por período, 3) Performance dos funcionários, 4) Estatísticas de visitantes, 5) Tempo de resposta a ocorrências, 6) Análise de padrões, 7) Recomendações de melhoria.",
          tags: ["relatórios", "estatísticas", "análise"]
        }
      ]
    },
    ia_advisor: {
      title: "🤖 IA Advisor",
      icon: Brain,
      color: "indigo",
      questions: [
        {
          id: "ia_001",
          question: "Como funciona o chat com IA?",
          answer: "Chat inteligente 24/7: 1) Acesse o módulo IA Advisor, 2) Digite sua pergunta em linguagem natural, 3) IA analisa contexto do seu condomínio, 4) Responde baseada em regulamentos e leis, 5) Cita fontes e documentos, 6) Sugere ações práticas, 7) Aprende com interações para melhorar.",
          tags: ["chat", "inteligência", "24/7"]
        },
        {
          id: "ia_002",
          question: "Que tipos de pergunta posso fazer à IA?",
          answer: "Perguntas suportadas: Regulamento interno, Legislação condominial, Procedimentos administrativos, Dúvidas financeiras, Questões de assembleia, Manutenção e chamados, Uso de áreas comuns, Direitos e deveres, Resolução de conflitos, Melhores práticas de gestão.",
          tags: ["perguntas", "tipos", "suporte"]
        },
        {
          id: "ia_003",
          question: "Como a IA analisa contratos?",
          answer: "Análise inteligente de contratos: 1) Upload do documento, 2) OCR para extração de texto, 3) Identificação de cláusulas importantes, 4) Verificação de conformidade legal, 5) Detecção de riscos e problemas, 6) Sugestões de melhorias, 7) Relatório detalhado com recomendações.",
          tags: ["contratos", "análise", "conformidade"]
        },
        {
          id: "ia_004",
          question: "Como funciona a comunicação via WhatsApp?",
          answer: "WhatsApp Business integrado: 1) Envio de comunicados em massa, 2) Atendimento automatizado 24/7, 3) Respostas a dúvidas comuns, 4) Notificações de boletos e assembleias, 5) Agendamento de mensagens, 6) Relatórios de entrega e leitura, 7) Escalação para atendimento humano.",
          tags: ["whatsapp", "comunicação", "automação"]
        },
        {
          id: "ia_005",
          question: "Como a IA gera insights para o síndico?",
          answer: "Insights inteligentes: 1) Análise de padrões de uso, 2) Previsão de inadimplência, 3) Otimização de custos, 4) Identificação de problemas recorrentes, 5) Sugestões de melhorias, 6) Benchmarking com outros condomínios, 7) Relatórios executivos automáticos.",
          tags: ["insights", "análise", "otimização"]
        },
        {
          id: "ia_006",
          question: "Como avaliar a qualidade das respostas da IA?",
          answer: "Sistema de avaliação: 1) Note cada resposta de 1 a 5 estrelas, 2) Comente sobre utilidade e precisão, 3) Reporte respostas incorretas, 4) IA aprende com feedback, 5) Métricas de satisfação por categoria, 6) Melhoria contínua do modelo, 7) Transparência sobre limitações.",
          tags: ["avaliação", "qualidade", "feedback"]
        }
      ]
    },
    admin_master: {
      title: "👑 Admin Master",
      icon: Crown,
      color: "yellow",
      questions: [
        {
          id: "adm_001",
          question: "O que é o módulo Admin Master?",
          answer: "Módulo estratégico exclusivo para administração global: 1) Gestão de todos os condomínios, 2) Controle de planos e limites, 3) Métricas financeiras consolidadas, 4) Unit economics detalhadas, 5) ROI por tenant, 6) Auditoria completa, 7) Visão executiva do negócio.",
          tags: ["admin", "estratégico", "gestão"]
        },
        {
          id: "adm_002",
          question: "Como acessar as métricas financeiras?",
          answer: "Dashboard executivo com: 1) MRR/ARR consolidado, 2) Churn rate por período, 3) CAC e LTV por tenant, 4) Margem de contribuição, 5) Custos por categoria (IA, WhatsApp, infraestrutura), 6) Projeções de crescimento, 7) Benchmarks de mercado.",
          tags: ["métricas", "financeiro", "dashboard"]
        },
        {
          id: "adm_003",
          question: "Como gerenciar planos e limites?",
          answer: "Gestão completa de planos: 1) Criar/editar planos de assinatura, 2) Definir limites por recurso, 3) Configurar features por plano, 4) Monitorar uso vs limites, 5) Alertas de overconsumption, 6) Upgrade/downgrade automático, 7) Histórico de mudanças.",
          tags: ["planos", "limites", "recursos"]
        },
        {
          id: "adm_004",
          question: "Como analisar o ROI por condomínio?",
          answer: "Análise detalhada de ROI: 1) Receita vs custos por tenant, 2) Valor entregue vs investimento, 3) Economia gerada para o cliente, 4) Satisfação e NPS, 5) Tempo de payback, 6) Lifetime value, 7) Oportunidades de upsell.",
          tags: ["roi", "análise", "valor"]
        },
        {
          id: "adm_005",
          question: "Como funciona a auditoria completa?",
          answer: "Sistema de auditoria enterprise: 1) Logs de todas as ações, 2) Rastreamento por usuário, 3) Histórico de mudanças, 4) Compliance LGPD/SOX, 5) Relatórios forenses, 6) Alertas de atividade suspeita, 7) Retenção configurável de dados.",
          tags: ["auditoria", "compliance", "logs"]
        },
        {
          id: "adm_006",
          question: "Como interpretar as unit economics?",
          answer: "Unit economics detalhadas: 1) Custo por transação, 2) Margem por módulo, 3) Eficiência operacional, 4) Escalabilidade por recurso, 5) Break-even por tenant, 6) Projeções de crescimento, 7) Otimizações recomendadas para maximizar rentabilidade.",
          tags: ["unit economics", "custos", "margem"]
        }
      ]
    }
  };

  // Filtrar perguntas baseado na busca e categoria
  const filteredFAQ = Object.entries(faqData).reduce((acc, [key, section]) => {
    if (selectedCategory !== 'all' && selectedCategory !== key) {
      return acc;
    }

    const filteredQuestions = section.questions.filter(q => 
      q.question.toLowerCase().includes(searchTerm.toLowerCase()) ||
      q.answer.toLowerCase().includes(searchTerm.toLowerCase()) ||
      q.tags.some(tag => tag.toLowerCase().includes(searchTerm.toLowerCase()))
    );

    if (filteredQuestions.length > 0) {
      acc[key] = { ...section, questions: filteredQuestions };
    }

    return acc;
  }, {});

  const toggleSection = (sectionKey) => {
    setExpandedSections(prev => ({
      ...prev,
      [sectionKey]: !prev[sectionKey]
    }));
  };

  const toggleQuestion = (questionId) => {
    setExpandedQuestions(prev => ({
      ...prev,
      [questionId]: !prev[questionId]
    }));
  };

  const handleQuestionRating = (questionId, rating) => {
    // Aqui você implementaria a lógica para salvar a avaliação
    console.log(`Pergunta ${questionId} avaliada com ${rating} estrelas`);
  };

  const categories = [
    { key: 'all', label: 'Todos os Módulos', icon: BookOpen },
    { key: 'condominios', label: 'Condomínios', icon: Building },
    { key: 'moradores', label: 'Moradores', icon: Users },
    { key: 'assembleias', label: 'Assembleias', icon: Vote },
    { key: 'chamados', label: 'Chamados', icon: Phone },
    { key: 'financeiro', label: 'Financeiro', icon: DollarSign },
    { key: 'sorteios', label: 'Sorteios', icon: Gift },
    { key: 'seguranca', label: 'Segurança', icon: Shield },
    { key: 'ia_advisor', label: 'IA Advisor', icon: Brain },
    { key: 'admin_master', label: 'Admin Master', icon: Crown }
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center space-x-4">
              <button
                onClick={onBack}
                className="text-gray-600 hover:text-gray-900 transition-colors"
              >
                ← Voltar
              </button>
              <div className="flex items-center space-x-2">
                <HelpCircle className="h-6 w-6 text-blue-600" />
                <h1 className="text-xl font-semibold text-gray-900">
                  FAQ - Perguntas Frequentes
                </h1>
              </div>
            </div>
            <div className="flex items-center space-x-2 text-sm text-gray-500">
              <MessageCircle className="h-4 w-4" />
              <span>Central de Ajuda Movaly</span>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Busca e Filtros */}
        <div className="mb-8">
          <div className="relative mb-6">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
            <input
              type="text"
              placeholder="Buscar perguntas, respostas ou palavras-chave..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Categorias */}
          <div className="flex flex-wrap gap-2">
            {categories.map(category => {
              const Icon = category.icon;
              return (
                <button
                  key={category.key}
                  onClick={() => setSelectedCategory(category.key)}
                  className={`flex items-center space-x-2 px-4 py-2 rounded-lg border transition-colors ${
                    selectedCategory === category.key
                      ? 'bg-blue-600 text-white border-blue-600'
                      : 'bg-white text-gray-700 border-gray-300 hover:bg-gray-50'
                  }`}
                >
                  <Icon className="h-4 w-4" />
                  <span className="text-sm font-medium">{category.label}</span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Resultados */}
        <div className="space-y-6">
          {Object.keys(filteredFAQ).length === 0 ? (
            <div className="text-center py-12">
              <HelpCircle className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                Nenhuma pergunta encontrada
              </h3>
              <p className="text-gray-600">
                Tente ajustar sua busca ou selecionar uma categoria diferente.
              </p>
            </div>
          ) : (
            Object.entries(filteredFAQ).map(([sectionKey, section]) => {
              const Icon = section.icon;
              const isExpanded = expandedSections[sectionKey];

              return (
                <div key={sectionKey} className="bg-white rounded-lg shadow-sm border">
                  {/* Cabeçalho da Seção */}
                  <button
                    onClick={() => toggleSection(sectionKey)}
                    className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50 transition-colors"
                  >
                    <div className="flex items-center space-x-3">
                      <Icon className={`h-6 w-6 text-${section.color}-600`} />
                      <h2 className="text-lg font-semibold text-gray-900">
                        {section.title}
                      </h2>
                      <span className="bg-gray-100 text-gray-600 px-2 py-1 rounded-full text-sm">
                        {section.questions.length} pergunta{section.questions.length !== 1 ? 's' : ''}
                      </span>
                    </div>
                    {isExpanded ? (
                      <ChevronUp className="h-5 w-5 text-gray-400" />
                    ) : (
                      <ChevronDown className="h-5 w-5 text-gray-400" />
                    )}
                  </button>

                  {/* Perguntas da Seção */}
                  {isExpanded && (
                    <div className="border-t border-gray-200">
                      {section.questions.map((question, index) => {
                        const isQuestionExpanded = expandedQuestions[question.id];

                        return (
                          <div key={question.id} className="border-b border-gray-100 last:border-b-0">
                            <button
                              onClick={() => toggleQuestion(question.id)}
                              className="w-full px-6 py-4 text-left hover:bg-gray-50 transition-colors"
                            >
                              <div className="flex items-center justify-between">
                                <h3 className="text-md font-medium text-gray-900 pr-4">
                                  {question.question}
                                </h3>
                                {isQuestionExpanded ? (
                                  <ChevronUp className="h-4 w-4 text-gray-400 flex-shrink-0" />
                                ) : (
                                  <ChevronDown className="h-4 w-4 text-gray-400 flex-shrink-0" />
                                )}
                              </div>
                            </button>

                            {isQuestionExpanded && (
                              <div className="px-6 pb-4">
                                <div className="bg-gray-50 rounded-lg p-4 mb-4">
                                  <p className="text-gray-700 leading-relaxed">
                                    {question.answer}
                                  </p>
                                </div>

                                {/* Tags */}
                                <div className="flex flex-wrap gap-2 mb-4">
                                  {question.tags.map(tag => (
                                    <span
                                      key={tag}
                                      className="bg-blue-100 text-blue-800 px-2 py-1 rounded text-xs"
                                    >
                                      {tag}
                                    </span>
                                  ))}
                                </div>

                                {/* Avaliação */}
                                <div className="flex items-center space-x-2 text-sm text-gray-600">
                                  <span>Esta resposta foi útil?</span>
                                  <div className="flex space-x-1">
                                    {[1, 2, 3, 4, 5].map(rating => (
                                      <button
                                        key={rating}
                                        onClick={() => handleQuestionRating(question.id, rating)}
                                        className="text-gray-400 hover:text-yellow-500 transition-colors"
                                      >
                                        <Star className="h-4 w-4" />
                                      </button>
                                    ))}
                                  </div>
                                </div>
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              );
            })
          )}
        </div>

        {/* Footer de Ajuda */}
        <div className="mt-12 bg-blue-50 rounded-lg p-6 text-center">
          <h3 className="text-lg font-semibold text-blue-900 mb-2">
            Não encontrou o que procurava?
          </h3>
          <p className="text-blue-700 mb-4">
            Entre em contato conosco ou use o chat com IA para obter ajuda personalizada.
          </p>
          <div className="flex justify-center space-x-4">
            <button className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 transition-colors">
              Chat com IA
            </button>
            <button className="bg-white text-blue-600 px-6 py-2 rounded-lg border border-blue-600 hover:bg-blue-50 transition-colors">
              Contatar Suporte
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default FAQPage;

