# Análise de lacunas de layout

Todas as rotas exigidas foram registradas. Rotas sem tela direta usam o shell e componentes da tela Stitch mais semelhante.

| Grupo/páginas exigidas | Stitch direto | Referência para complementação | Status/observação |
|---|---|---|---|
| Login | Sim | Login | Implementado com recuperação simulada e limitação de tentativas |
| Dashboard ADMIN | Sim | Dashboard RH padronizado | Implementado |
| Vagas: lista | Sim | Listagem de Vagas v2 | Implementado e conectado ao banco |
| Vagas: nova, detalhe, edição | Não | Lista de vagas + formulários das Configurações | Implementadas com shell comum |
| Candidatos: lista | Sim | Gerenciamento de Candidatos | Implementado |
| Candidato: detalhe | Não | Meu Perfil + Gerenciamento de Candidatos | Implementado |
| Processos: lista/Kanban | Sim | Processos Seletivos | Implementado |
| Processo: detalhe | Não | Processos Seletivos | Implementado |
| Questionários: lista | Sim | Questionários | Implementado |
| Questionário: novo/detalhe/editar | Não | Questionários + Configurações | Implementado |
| Relatórios | Sim | Relatórios | Implementado com ECharts |
| Usuários: lista | Sim | Usuários | Implementado |
| Usuário: novo/detalhe | Não | Usuários + Configurações | Implementado |
| Configurações ADMIN | Sim | Configurações | Implementado |
| Início FUNCIONARIO | Não | Dashboard RH adaptado + Candidaturas | Implementado |
| Perfil | Sim | Meu Perfil | Implementado |
| Vagas FUNCIONARIO | Sim | Vagas Disponíveis | Implementado e conectado ao banco |
| Detalhe da vaga | Não | Vagas Disponíveis | Implementado com candidatura real |
| Candidaturas: lista | Sim | Minhas Candidaturas | Implementado |
| Candidatura: detalhe | Não | Minhas Candidaturas | Implementado |
| Tarefas: lista | Sim | Tarefas | Implementado |
| Tarefa: detalhe | Não | Tarefas | Implementado |
| Testes: lista/detalhe/resultado | Não | Questionários + Tarefas | Implementado |
| Entrevistas: lista | Sim | Entrevistas | Implementado |
| Entrevista: detalhe | Não | Entrevistas | Implementado |
| Mensagens: lista | Sim | Mensagens | Implementado |
| Conversa: detalhe | Não | Mensagens | Implementado |
| Notificações | Não | Tarefas + header global | Implementado |
| Configurações FUNCIONARIO | Sim | Configurações do Candidato | Implementado |

Estados vazios, erro, sucesso, bloqueio, duplicidade e responsividade são fornecidos pelos componentes globais. O ranking interno e dados de terceiros nunca são expostos ao funcionário.

