---
name: aplis-site-interno
description: Acessa ao vivo os módulos internos do SITE do apLIS (https://lab.aplis.inf.br, `/areas/<area>/<modulo>.php?f=<funcao>`) — as chamadas que as telas fazem por trás, com login, sessão e logout já resolvidos por um script. Cobre 786 funções em 170 módulos (admissao-ajax, faturamento-ajax, tarefas-ajax, autocomplete, imagem, pesquisa-ajax, logalteracao, pesquisaexame, captura, histo/imuno/citologia, triagem, expedição, arquivo, estoque, microscopia, ocorrências, indicadores e os 44 cadastros…). Use sempre que for preciso um dado do apLIS que a API de integração não entrega ou que o backup MySQL ainda não tem (requisições, pacientes, médicos ou lotes de faturamento de hoje): ficha completa da requisição (dadosRequisicao), imagens de todos os tipos, cadastro do paciente, autocompletes (paciente, médico, convênio, CBO…), log de alterações, prazos por setor, lotes de faturamento (listarLote/getLote, com NF-e e status) e RPS, indicadores do painel do faturamento, tarefas entre usuários/setores (listarTarefa/getTarefa), lotes de bancada, triagem, expedição e arquivo, as listas de todos os cadastros (exame, convênio, fonte pagadora, tabela de preço, diagnóstico, topografia, setor, evento…), cadastro da instituição (clínica) com os usuários e a senha do Laudo Web (instituicao-detail/instituicao-ajax.salvar), e as exportações CSV/ZIP (análise de faturamento, pesquisa de exames, patologia molecular). Acione também ao ouvir "site do apLIS", "tela do apLIS", "chamada interna", "endpoint do site", "módulo do apLIS", "admissao-ajax", "faturamento-ajax", "tarefas do apLIS", "tarefas-ajax", "instituicao-ajax", "senha do laudo web", "o que a tela mostra", "exportar CSV do apLIS", "ao vivo no apLIS", ou nomes de função do catálogo. Somente leitura por padrão — gravação só com autorização explícita do usuário.
---

# Módulos internos do site do apLIS

O site do apLIS chama `<modulo>.php?f=<funcao>` por trás de cada tela. Nada disso é API
documentada: pode mudar sem aviso. Serve quando a API de integração não cobre o que é preciso
ou quando o backup MySQL (skill `banco-lab-mysql`, ~1 dia de atraso) ainda não tem o dado.

Escolha a fonte certa antes:

| Precisa de… | Use |
|---|---|
| Muitas linhas, cruzar tabelas, histórico | `banco-lab-mysql` |
| Dado de hoje, ou o que uma tela específica mostra | **esta skill** |
| Fluxo de produção num sistema | a API de integração (contrato do fornecedor) |

## Como chamar

Script sem dependências (Node 18+). Cada execução faz login, as chamadas e logout (~1 s):

```bash
A=~/.claude/skills/aplis-site-interno/scripts/aplis.mjs

# POST (padrão) — o `au` da sessão entra sozinho no corpo
node $A admissao-ajax dadosRequisicao codBarra=0123456 pesqID=

# GET — parâmetros e `au` na query (autocompletes, downloads)
node $A autocomplete medicoinativo term=24464 --get

# Módulo de caminho não mapeado: "area/modulo"; sem `f`: use "-"
node $A cadastro/paciente-detail - id=12345 req=

# Binário (imagem, PDF, ZIP) vai para arquivo; o caminho sai no JSON
node $A imagem downloadImagem id=987 nom=0123456_1.JPG --get --saida /tmp/x.jpg
```

Várias chamadas na **mesma sessão** (obrigatório em fluxos zip → download, porque o arquivo
gerado é baixado com o `au` da sessão). `{{N.campo}}` usa o JSON do passo N:

```bash
node $A --passos '[
  {"modulo":"pesquisaexame","funcao":"zip","params":{ ... }},
  {"modulo":"pesquisaexame","funcao":"download","get":true,"params":{"z":"{{0.arquivo}}"},"saida":"/tmp/pesquisa_exame.zip"}
]'
```

Para descobrir o que existe:

```bash
node $A --catalogo                 # todas: caminho \t função \t leitura|gravação|PROIBIDO
node $A --catalogo faturamento     # filtra por texto
```

A área de cada módulo vem de `references/caminhos.json` (248 módulos, confirmados em HAR).
`?/modulo` no catálogo = área não confirmada: passe `area/modulo`; HTTP 404 = área errada.
`movimento` e `questionario` existem em duas áreas (estoque/indicador, cadastro/indicador):
sempre com a área. Quando acertar uma área nova, acrescente-a em `caminhos.json`.

## Parâmetros: leia a referência antes de chutar

`references/site-interno.md` tem os parâmetros e respostas **testados** — login, imagens,
`dadosRequisicao` (~110 campos, por grupo), autocompletes de paciente/médico (regras de busca
e o limite de 100), `dadosPaciente`, `paciente-detail`, `pesquisar`, `logalteracao`, `listarRPS`,
lotes de faturamento (`listarLote`, `getLote`, `getRPS`, `listarRequisicao`, `listarBaixa` — inclusive
o mapa `DesStatus` ↔ `fatlote.Status` e onde o site diverge do MySQL), indicadores do painel do
faturamento (`indicadoresFat` por `Tipo`), tarefas (`listarTarefa`, `getTarefa`, `listarTipo`, `salvar`), as 44 listas de Cadastro (`<cadastro>-ajax.listar`, contrato comum `{pesquisa, p, t, oc, oa}` → `{page, count, total, data}`) com os campos de cada uma, as listas de triagem/expedição/arquivo/estoque e os painéis de microscopia, ocorrências e rede, cadastro da instituição e senha do Laudo Web (`instituicao-detail`, `instituicao-ajax.salvar` — salva o cadastro inteiro; o mapeamento campo a campo do corpo e a busca `autocomplete.instituicao` estão lá), lotes de bancada e os três fluxos de exportação CSV com todos os campos do formulário. Procure
a função lá (`grep -n '<funcao>' references/site-interno.md`) antes de montar a chamada.

Funções que não estão na referência só têm nome (de `references/endpoints.json`, extraído dos
JavaScripts do site). Para elas, os parâmetros vêm do JS da tela (procure `f=<funcao>` nele —
o caminho do JS não está mapeado; o usuário acha no DevTools → Sources) ou de um HAR da tela
que o usuário capture (ver "Como estender" na referência). Não descubra parâmetros por
tentativa e erro em massa.

Convenções observadas: datas em `dd/mm/aaaa`; listas paginadas (`Pagina`, 50 ou 100 por página,
com `QtdPaginas`/`Total`); respostas `{sucesso, msg, ...}` — `sucesso:false` com HTTP 200 é erro
de negócio, leia o `msg`.

## Segurança

**Somente leitura por padrão.** O script recusa funções cujo nome indica gravação ou efeito
externo (`salvar*`, `excluir*`, `enviar*`, `gerar*`, `cancelar*`, `liberar`, `imprimir*`,
`exportar*`, `autorizacao*` junto ao convênio, `laudo.validar`, tarefas `atender`/`finalizar`…) e
força `AtualizaLido=0` no `tarefas-ajax.getTarefa`. Com 1, a tarefa fica marcada como lida para o destinatário. O usuário configurado **tem**
permissão de gravar no site (`imagem.permissao` → `Inserir/Alterar/Excluir: 1`), então o
bloqueio é o que impede um acidente.

- Gravar pelo site passa por fora das validações da API, e o log do apLIS registra o usuário
  da skill, não o operador. Só use `--permitir-gravacao` depois que o usuário autorizar
  **aquela chamada específica** nesta conversa, mostrando antes o que será enviado. Se uma
  função liberada como "leitura" pelo script parecer ter efeito colateral, trate-a como gravação.
- `logsistema` e `baixabackup` (logs e backups do servidor do fornecedor) são recusados sempre.
- Respostas trazem dados de pacientes (nome, CPF, nascimento). Busque só o necessário, não
  despeje listas inteiras na conversa e apague arquivos baixados que não forem mais úteis
  (o padrão é `$TMPDIR/aplis-site-interno/`).
- **Login recusado: não repita.** Recusas seguidas ativam captcha para todos que usam esse
  usuário (inclusive o backend do projeto-admissao). O script trava novas tentativas por 10 min
  e avisa; confira o `.env` com o usuário.

## Credenciais

`~/.claude/skills/aplis-site-interno/.env` (`APLIS_WEB_URL`, `APLIS_WEB_USUARIO`,
`APLIS_WEB_SENHA`), copiado de `~/projects/projeto-admissao/.env` (`APLIS_USUARIO`/`APLIS_SENHA`).
Variáveis de ambiente com esses nomes têm prioridade. Se o login falhar por senha, a senha
pode ter mudado lá — sincronize, não insista.

## Quando o site mudar

Campo `#ck`/`#ci`/`#auth_token` ausente, 404 num caminho que funcionava ou JSON com outro
formato = o apLIS mudou a tela. Avise o usuário em vez de contornar. Descobertas novas e
confirmadas (função testada, parâmetro, significado de campo) valem uma linha em
`references/site-interno.md` — e no `docs/apLIS_Site_Interno.md` do projeto-admissao, que é a
versão mantida.
