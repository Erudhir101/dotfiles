---
name: auditoria-seguranca
description: Audita a segurança de qualquer projeto de software. Cobre a revisão do diff (o que a mudança acrescenta de risco), a auditoria completa do código, dependências, segredos e configuração (npm audit, pip-audit, Trivy), a aplicação no ar (cabeçalhos, Nuclei), a checagem de skills, plugins e servidores MCP de terceiros, e a correção com prova. Use sempre que o pedido envolver segurança, vulnerabilidade, pentest, IDOR, RLS, controle de acesso, vazamento, dado pessoal ou de saúde (LGPD), segredo exposto, CVE, auditoria de dependência, "isso está seguro?", revisão de rota de API, de migração ou de autenticação, ou instalação de skill ou servidor MCP de terceiros, mesmo que a palavra "auditoria" não apareça.
compatibility: Funciona só com leitura do código e git. O script de conferência pede Node.js. Ferramentas opcionais, usadas quando instaladas - npm/pnpm/yarn audit, pip-audit, govulncheck, Trivy, Nuclei, SkillSpector.
---

# Auditoria de segurança

Encontrar falhas que atravessam um limite de confiança de verdade, provar cada uma com evidência
local e entregar ao dono a menor correção que resolve. Um achado sem ator, sem recurso atingido e
sem resultado concreto não é achado: é suspeita, e vai para a lista "a validar".

Vale para qualquer linguagem e framework. O que muda de um projeto para outro (onde estão os
limites de confiança, se o ambiente local aponta para produção, que testes já existem) é
descoberto no começo, e não suposto.

O método junta sete ferramentas. Nenhuma é obrigatória: o que vem delas é o jeito de fazer, e
três (Trivy, Nuclei, SkillSpector) entram como executáveis quando estão instaladas.

| De onde vem | O que a skill aproveita |
|---|---|
| Claude Code Security Review (Anthropic) | revisão só do que o diff acrescenta, lista de exclusões, corte por confiança |
| Security Audit Skill (Cloudflare) | fases da auditoria completa, três vereditos, verificador independente, severidade só para o confirmado |
| Codex Security (OpenAI) | validar, classificar e corrigir como etapas separadas; correção conferida |
| Strix | todo achado com prova que roda, não com "poderia" |
| Trivy | dependências, segredos e configuração pelo lockfile e pelos arquivos |
| Nuclei | falhas conhecidas na aplicação no ar, com modelos passivos |
| SkillSpector (NVIDIA) | instruções escondidas e vazamento em skills e agentes |

## Antes de qualquer modo

1. **Descubra o contexto do projeto** seguindo `references/contexto-do-projeto.md`: stack, onde
   ficam os limites de confiança, se o ambiente local ou o de teste fala com o banco de produção,
   que verificações de segurança já existem e se há um registro de achados. Na revisão do diff
   basta a parte que a mudança toca; na auditoria completa, tudo.
2. Quando o modo usar ferramenta externa, rode `node <pasta-da-skill>/scripts/conferir-ferramentas.mjs`
   (a pasta da skill é a indicada quando ela é carregada). Ele diz o que está instalado e avisa de
   versão comprometida.
3. Escolha o modo pela tabela abaixo. Se o pedido couber em dois (por exemplo "revisa a
   segurança" numa branch com poucas mudanças), comece pelo mais barato e diga qual foi.

## Modos

| Pedido | Modo | Leia |
|---|---|---|
| "revisa a segurança deste PR / desta branch / do que mudei" | Revisão do diff | `references/revisao-do-diff.md` |
| "audita o projeto", "pentest", "procura vulnerabilidades em X" | Auditoria completa | `references/auditoria-completa.md` |
| "tem dependência vulnerável?", "o CI reprovou a auditoria", segredo no repositório | Dependências e configuração | `references/ferramentas.md` (auditoria de pacotes, Trivy) |
| "confere o site no ar", cabeçalhos, exposição pública | Aplicação no ar | `references/ferramentas.md` (cabeçalhos, Nuclei) e a seção de testes dinâmicos abaixo |
| instalar ou revisar skill, plugin, servidor MCP, prompt de agente | Skills e agentes | `references/ferramentas.md` (SkillSpector e revisão à mão) |
| "corrige o achado X" | Corrigir com prova | seção própria abaixo |
| pergunta pontual ("essa rota precisa de limite?") | Orientação | responda direto, sem criar arquivo nem rodar ferramenta |

Commit, push, PR, merge e deploy não são desta skill: seguem as regras do projeto e do usuário.
Aqui se acha e se prova a falha.

## O que vale em todos os modos

**Ler é livre, executar tem limite.** Inspecionar código, migrações, configuração e histórico do
git não precisa de autorização. Rodar o que toca banco, rede ou um sistema no ar precisa. Se não
ficou provado que o banco local é isolado, trate-o como o de produção: em muitos projetos o
`.env` aponta direto para ele.

**Três vereditos, nunca dois.**

- **Confirmado**: há o caminho completo no código, da entrada controlada pelo ator até o efeito, e
  um resultado observado em prova local (teste, verificação, leitura do código que não admite
  outra interpretação). Só o confirmado recebe severidade.
- **A validar**: falta um fato exato, e o texto diz qual. Controles que não estão no repositório
  (configuração da hospedagem, políticas no painel do banco, o que um serviço parceiro faz do lado
  dele) são reais: sem vê-los, o achado fica aqui, com o passo seguro para conferir.
- **Rejeitado**: o candidato foi desmentido. Fica registrado em uma linha, para não voltar na
  próxima rodada.

**Quem confere não é quem achou.** Na auditoria completa, cada candidato vai a um subagente novo
que recebe o código e a alegação e tenta desmenti-la. Na revisão do diff, com poucos candidatos, a
conferência pode ser feita na própria conversa, relendo o caminho do zero.

**Severidade pelo resultado demonstrado.**

| Nível | Âncora |
|---|---|
| Crítico | sem autenticação: execução de código, acesso total ao banco, tomada de qualquer conta |
| Alto | um controle explícito é derrotado por inteiro: entrar sem credencial, ler ou gravar dado de outro usuário (paciente, cliente, empresa), script armazenado que roda para outro usuário, dado pessoal ou de saúde ou identificador (CPF, telefone, código, token) em log ou resposta |
| Médio | limite atravessado com alcance pequeno, pré-condição incomum ou efeito restrito |
| Baixo | exposição de detalhe interno que não é segredo; esforço grande para ganho mínimo |

A pergunta que separa alto de médio: o resultado derrota o controle ou só o enfraquece?

**Não é achado:** desvio de boa prática sem limite atravessado, defesa em profundidade que
falta sem caminho alcançável, comportamento adivinhado de infraestrutura, falha que só atinge o
próprio ator. Podem ir, em uma linha cada, para "endurecimento", fora da contagem.

**Antes de chamar de novo, procure o registro.** Se o projeto tem um registro de achados ou de
riscos aceitos (`SECURITY.md`, `docs/security*`, issues com etiqueta de segurança, relatórios de
rodadas anteriores), achado que já existe é citado pelo identificador dele, não reapresentado como
descoberta. Risco que o responsável aceitou continua fora.

**Segredo nunca aparece.** Em relatório, comando ou saída, um segredo é citado pelo nome da
variável e pelo arquivo e linha, nunca pelo valor. Ao encontrar um segredo válido versionado, o
primeiro passo recomendado é rotacionar no fornecedor, não apagar do histórico: o valor já saiu.

**Código para fora só com autorização.** Trivy, Nuclei e o SkillSpector com `--no-llm` rodam na
máquina. Strix, Codex Security e o modo com modelo do SkillSpector mandam código-fonte a um
fornecedor de IA externo. Com dado pessoal, de saúde ou contrato de sigilo envolvidos, isso é
decisão do responsável pelo projeto, pedida a cada vez.

## Testes dinâmicos

Qualquer coisa que faça requisição a um servidor (Nuclei, conferência de cabeçalhos, Strix,
sondagem manual) segue estas regras, porque um teste mal apontado altera dado real:

- O alvo é dito pelo usuário na conversa, com o endereço exato. Autorização de uma rodada não
  vale para a seguinte.
- Só alvos do próprio projeto. Nunca o provedor do banco, APIs de parceiros, serviços de
  terceiros ou a infraestrutura da hospedagem.
- Só leitura: nada de envio de formulário, criação de conta, disparo de código de acesso, envio
  de mensagem (e-mail, SMS, WhatsApp) ou rota que chame modelo de IA pago.
- Taxa baixa e sem modelos de negação de serviço, fuzzing ou força bruta.
- Exploração ativa só contra ambiente isolado, com banco próprio e dado sintético, e com
  autorização explícita. Sem esse ambiente, a prova de um achado é um teste local com dado
  sintético.

## Corrigir com prova

Só quando o usuário pedir a correção. A auditoria, sozinha, não altera código.

1. **Prova que falha.** Escreva o teste que demonstra a falha, no framework de testes do projeto,
   com dado sintético (nada de CPF, telefone ou nome real). Rode e veja falhar pelo motivo certo.
2. **Menor correção.** Diga qual invariante estava sem dono e aplique a mudança mais estreita que
   o impõe no último ponto de decisão confiável (o middleware de autenticação da rota, a camada de
   acesso a dados, a política da migração). Sem refatorar em volta.
3. **Conferir.** A prova passa; os testes e verificações que o projeto já tem passam. O resultado
   da correção é um de três: conferida, sem mudança necessária, ou bloqueada (com o motivo).
4. **Variantes.** Procure o mesmo padrão em outros pontos: uma rota sem verificação de dono
   costuma ter irmãs.
5. **Registrar e parar.** Mostre arquivos e mudanças. Commit, push e migração aplicada seguem as
   regras do projeto e do usuário.

## Relatório

Revisão do diff e orientação respondem na conversa. A auditoria completa grava fora do git (o
relatório é um mapa das fraquezas): em `~/.local/share/auditoria-seguranca/<nome-do-repo>/AAAA-MM-DD/`,
ou na pasta que o projeto já usa para isso, se ela estiver no `.gitignore`. Resuma na conversa.

Comece pelo que o leitor precisa decidir: quantos confirmados por severidade e se algum bloqueia a
publicação. Depois, um bloco por achado:

```markdown
### S-01 · Alto · Leitura de relatório de outro usuário
- **Onde:** `src/api/reports/[id]/route.ts:42`
- **Veredito:** confirmado (confiança 9/10)
- **Quem e o quê:** usuário autenticado lê o relatório de qualquer outro trocando o id
- **Caminho:** id da URL → `buscarRelatorio(id)` sem filtro de dono → resposta
- **Prova:** `tests/relatorio-dono.test.ts`, caso "id de outro usuário" (falha hoje)
- **Correção:** filtrar pelo dono da sessão na consulta em `src/db/reports.ts`
- **Já registrado:** não
```

Feche com três listas curtas: **a validar** (o fato que falta e como conferir com segurança),
**rejeitados** (uma linha cada) e **o que não foi coberto** (ferramenta ausente, verificação com
banco não rodada, área não lida). "Verde não é seguro": uma verificação só prova o que ela olha,
e o relatório diz o que ninguém olhou.

Use `S-NN` para os achados da rodada. Se o projeto tiver registro próprio, o identificador
definitivo é dado quando o achado entra nele, a pedido do usuário.
