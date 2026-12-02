# Auditoria completa

Modelo: as seis fases da skill de auditoria da Cloudflare, com a separação entre validar,
classificar e corrigir do Codex Security e a exigência de prova do Strix. É trabalho de fonte
primeiro: lê-se o código, e só se executa o que é local e inofensivo.

Só comece este modo com pedido explícito de auditoria, pentest ou revisão completa. Na dúvida
entre este e a revisão do diff, pergunte uma vez.


**Conteúdo:** Perfil e custo · Fase 1 · Reconhecimento · Fase 2 · Caça por unidade · Fase 3 · Validação · Fase 4 · Classificar · Fase 5 · Conferir o registro · Fase 6 · Relatório · O que estraga uma auditoria

## Perfil e custo

O perfil muda a largura da busca, nunca a exigência de prova. Diga qual escolheu.

| Perfil | Quando | Subagentes |
|---|---|---|
| Rápido | uma área (uma pasta, um fluxo) | nenhum ou até 3; conferência na conversa |
| Padrão | o app, uma rodada | até 6 caçadores e 1 verificador por candidato, teto de 12 |
| Profundo | a pedido, antes de publicação grande | combinar o teto com o usuário antes |

Reserve os verificadores antes de gastar com caçadores. Se o teto acabar, registre o que ficou
sem cobrir em vez de estourar em silêncio.

## Fase 1 · Reconhecimento

Saída: `arquitetura.md` (curto) e `cobertura.json` na pasta da rodada (ver "Relatório" no
`SKILL.md`).

1. Faça o levantamento completo de `contexto-do-projeto.md` e leia a última rodada, se houver.
   Achado confirmado antes só é carregado se o código não mudou (`git log` no arquivo); rejeitado
   antes só suprime a mesma alegação.
2. Monte o mapa: atores (anônimo, usuário comum, papéis com mais poder, sistemas parceiros,
   agendador), entradas, limites de confiança e onde cada um é imposto.
3. Divida em **unidades de cobertura**: uma por limite ou por grupo de rotas, pequena o bastante
   para um agente ler inteira. A lista de rotas e a de migrações costumam dar as unidades de graça.

```json
{ "unidades": [
  { "id": "U-03", "nome": "rotas de arquivos", "caminhos": ["src/api/files/**", "src/lib/upload.ts"],
    "limite": "usuário A → arquivo do usuário B", "estado": "pendente", "candidatos": [] }
] }
```

4. Rode os testes e verificações estáticas do projeto e a auditoria de dependências. O que elas
   já provam não precisa de caçador.

## Fase 2 · Caça por unidade

Cada caçador recebe **uma** unidade, os caminhos, o limite a atacar, as classes prováveis e a
definição de candidato. Não recebe hipótese pronta: agente que recebe a conclusão tende a
devolvê-la confirmada.

Peça de volta, por candidato: ator, entrada controlada, o controle que deveria barrar, o caminho
com arquivo e linha, o efeito, e o que tentou para desmentir. Peça também a lista do que leu, para
marcar a unidade como coberta, parcial ou não coberta.

Classes a distribuir (as do `revisao-do-diff.md`, mais as que só aparecem no todo):

- isolamento entre contas em toda leitura, escrita, exportação e URL assinada;
- o banco pelo caminho do atacante: RLS, `grant`, funções expostas, regras de storage;
- entrada sem sessão: código, senha, convite, enumeração, limite;
- integrações: assinatura, reenvio dentro e fora da janela, falha fechada quando falta segredo;
- arquivo hostil: tipo, tamanho, nome com caminho, decodificador;
- agente de IA: injeção por documento, ferramenta, mistura de contexto entre contas;
- ciclo de vida do dado: exclusão de conta, expurgo, exportação, o que sobra no storage;
- cadeia de suprimentos: lockfile, scripts de instalação, ações do CI fixadas por commit;
- configuração: cabeçalhos, arquivos da hospedagem, variáveis expostas ao navegador, rotas ou
  flags de desenvolvimento (login de teste, seed) que não podem existir em produção.

Depois da primeira leva, um crítico de cobertura olha o `cobertura.json` e aponta unidade sem
dono ou classe que ninguém tentou. Nenhuma passada é completa; duas rodadas acham coisas
diferentes.

## Fase 3 · Validação

Junte candidatos repetidos. Cada candidato único vai a um verificador novo, que não viu a caça,
com a tarefa de **desmentir**. Ele responde uma de quatro disposições:

| Disposição | Vira |
|---|---|
| relatável: caminho completo e efeito sustentado pelo código | confirmado |
| insuficiente: falta um fato | a validar, com o fato exato |
| não se aplica: o controle existe em outro ponto | rejeitado |
| suprimido: é exclusão, risco aceito ou já registrado | rejeitado ou "já registrado" |

**Prova.** Para confirmar, prefira nesta ordem: teste ou verificação existente que já demonstra;
teste novo com dado sintético; leitura do código sem outra interpretação possível. Pare no menor
efeito que prova (um retorno errado, um registro sintético lido por quem não devia). Prova que
precisa do banco é pedida ao usuário, dizendo o que grava; prova que precisa do sistema no ar
segue as regras de teste dinâmico do `SKILL.md`. Sem como provar com segurança, o veredito é "a
validar", com o plano de validação.

## Fase 4 · Classificar

Severidade só para confirmados, pelas âncoras do `SKILL.md`. Para achado na fronteira entre dois
níveis, peça a classificação a três leituras independentes e fique com a mais votada; no empate,
a mais alta.

## Fase 5 · Conferir o registro

Antes de escrever o relatório, um agente novo confere cada achado confirmado contra o código:
arquivo e linha existem, o trecho diz o que o achado diz, a prova roda. Texto e dados não podem
discordar.

## Fase 6 · Relatório

Na pasta da rodada (fora do git):

- `RELATORIO.md`: resumo para decidir, achados confirmados no formato do `SKILL.md`, a validar,
  rejeitados, o que não foi coberto;
- `achados.json`: os mesmos achados, um objeto por achado (`id`, `veredito`, `severidade`,
  `arquivo`, `linha`, `ator`, `efeito`, `prova`, `correcao`, `ja_registrado`);
- `cobertura.json` e `arquitetura.md` da Fase 1, atualizados.

A rodada termina em um de dois estados: relatório escrito e conferido, ou "incompleta", com o
motivo exato. Não há terceiro.

## O que estraga uma auditoria

- lista de boas práticas apresentada como vulnerabilidade;
- severidade em achado "a validar";
- comportamento da hospedagem, do banco ou de um parceiro adivinhado em vez de conferido;
- relatório escrito antes da conferência;
- teste no ar onde a prova local bastava;
- achado antigo reapresentado como novo.
