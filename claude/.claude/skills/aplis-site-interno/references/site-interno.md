> Cópia de `~/projects/projeto-admissao/docs/apLIS_Site_Interno.md` (16/10/2026). A versão no repositório é a mantida — se ela for mais nova, prefira-a.

# apLIS — chamadas internas do site

Levantamento das chamadas que o **site** do apLIS (`https://lab.aplis.inf.br`) faz por
trás das telas, para uso pelo backend quando a [API de integração](apLIS_API_Integracao_v2.md)
não cobre o que é preciso. Feito em 05/10/2026 a partir de capturas HAR do navegador
e de testes somente-leitura.

> ⚠️ **Sem contrato.** Nada aqui é API documentada pelo fornecedor: pode mudar sem aviso
> e o uso deve ser combinado com o apLIS. Tudo que o backend usa daqui precisa ter
> desligamento (ver `APLIS_WEB_IMAGENS`) e tratar qualquer falha como "sem dados".

O catálogo completo (786 funções em 170 módulos, extraído dos JavaScripts do site e somado em
13/11/2026 com os de Cadastro e das demais áreas) está
em [`apLIS_Site_Endpoints.json`](apLIS_Site_Endpoints.json), no formato
`{ "<módulo>": ["<f>", ...] }` — cada função é chamada como `<módulo>.php?f=<f>`.

## Em uso no backend

| O quê | Onde |
|---|---|
| Fallback de imagens quando o S3 ainda não sincronizou | `backend/src/clients/aplisWebClient.ts`, `backend/src/clients/imagensAplisWeb.ts` |

O S3 (`lab/Arquivos/Foto/<4 dígitos>/<CodRequisicao>_<n>.<EXT>`) só recebe as fotos na
sincronização diária (~05:03 UTC). A API `requisicaoImagem` devolve **só os tipos 1
(pedido) e 5 (documento)** e ignora qualquer filtro de tipo. Pelo site vêm todas
(frasco, guia, CPF…), com conteúdo, nome e ETag (MD5) idênticos aos do S3.

Variáveis (`.env`): `APLIS_WEB_URL`, `APLIS_WEB_USUARIO`/`APLIS_WEB_SENHA` (sem elas usa
`APLIS_USUARIO`/`APLIS_SENHA` — o `api.lab` entra no site), `APLIS_WEB_IMAGENS=0` desliga.

## Sessão

### Login

1. `GET /index.php` → recebe o cookie `PHPSESSID` (mais `aplis_attempt`, `aplis_lgpd`) e
   três campos ocultos: `#ck` (chave AES, hex), `#ci` (IV, hex) e `#auth_token` (o `au`).
2. `POST /areas/shared/autenticar.php?f=prosseguir` com `Prosseguir=1` — aceite da
   política de cookies (LGPD). **Não** é aviso de sessão já aberta.
3. `POST /areas/shared/autenticar.php` (form) com:
   - `l` / `s`: login e senha cifrados como no `encriptar` do `js/index.js`
     (`CryptoJS.AES`, CBC, PKCS7, chave `ck` e IV `ci` em hex → Base64);
   - `t`: o `au`; `w`: largura da janela; `f`: código 2FA; `c`: captcha.
   - Resposta: `{"sucesso":true,"url":"…","tfa":0,"vc":false}`. `tfa` pede 2FA; `vc`
     ativa captcha (após falhas seguidas — **não repetir login recusado**).
   - `{"sucesso":false,"msg":"Origem da solicitação inválida…"}` = o `t` é de uma página
     antiga (o `au` muda a cada `GET /index.php`). Não é senha errada: recarregue o
     `index.php` e use o `au` novo (HAR de 16/10/2026).
4. Logout: `GET /areas/shared/logoff.php`.

### Regras observadas

- **O `au` sozinho não autentica**: sem o cookie `PHPSESSID` toda chamada responde
  `302` para `../../index.php`. Cada login gera um `au` novo.
- O servidor não confere `Referer` nem `X-Requested-With`.
- **Duas sessões do mesmo usuário convivem** — logar pelo backend não derruba ninguém.
- **A sessão ociosa cai em menos de 5 minutos.** O site se mantém vivo com
  `tarefas-ajax.php?f=verificar` (telas normais, a todo momento) e
  `mobile-ajax.php?f=alive` (app mobile, a cada 60 s). O backend não imita isso: refaz o
  login ao receber o `302` (~1 s).
- Sessão expirada = qualquer resposta `3xx`.

## Funções testadas

Todas recebem `au` no corpo (form) ou na query, além do cookie.

### Imagens — `/areas/shared/imagem.php`

| Função | Parâmetros | Resposta |
|---|---|---|
| `f=listarImagem&id=<IdRequisicao>&rn=<aleatório>` | corpo: `au` | `{Lista:[{IdRI, NomArquivo, Tipo, DesTipo, TipoDado, Chave, Inativo, Retificacao, Url}], Info:{CodRequisicao, NomPaciente}, Percentual}` |
| `f=downloadImagem&id=<IdRI>&nom=<NomArquivo>&au=<au>` | GET | O arquivo (`image/jpeg`, `image/png`, `application/pdf`) |

- `IdRI` = `requisicaoimagem.IdRequisicaoImagem` no banco; `IdRequisicao` vem do
  `requisicaoListar` da API.
- `Url` veio vazia em todas as imagens testadas, inclusive as já sincronizadas; quando
  preenchida, o site abre esse link em vez do `downloadImagem`.
- `Tipo`/`DesTipo` vistos: 1 Imagem do PEDIDO, 2 FRASCO, 5 Documento, 15 Guia ASSINADA,
  16 Guia AUTORIZADA, 21 CPF, 26 Elegibilidade.
- Outras do módulo: `configTelaImagem`, `permissao` (o `api.lab` só lê: `Inserir/Alterar/Excluir: 0`),
  `laminas`, `getRequisicao`, e de gravação: `salvarImagem`, `deleteImagem`, `inativarImagem`, `girarImagem`…

### Ficha da requisição — `/areas/admissao/admissao-ajax.php?f=dadosRequisicao`

Parâmetros: `au`, `codBarra` (CodRequisicao), `pesqID`. É o que a tela de admissão
carrega ao abrir a requisição. Resposta `{sucesso, msg, dados:{…}}` com ~110 campos:

| Grupo | Campos |
|---|---|
| Identificação | `IdRequisicao`, `CodRequisicao`, `IdLaboratorio`/`NomLaboratorio`, `IdUnidade`/`NomUnidade` |
| Datas | `DtaSolicitacao`, `DtaPrevista`, `DtaFinalizacao`, `DtaColeta`, `HorColeta`, `HorChegada`, `HorAtendimento` |
| Status atual | `CodEvento`/`DesEvento`, `CodEventoFatur`/`DesEventoFatur`, `StatusExame` |
| Paciente | `CodPaciente`, `NomPaciente`, `NomSocial`, `DtaNascimento`, `Idade`, `Consentimento`, `AutorizaContatoPaciente` |
| Convênio / origem | `IdConvenio`/`NomConvenio`, `MatConvenio`, `ValidadeMatricula`, `NumGuiaConvenio`, `IdPlano`/`NomPlano`, `IdLocalOrigem`/`NomLocalOrigem`, `IdLocalSetor`/`NomLocalSetor`, `IdFontePagadora`/`NomFontePagadora` |
| Médicos | `CodMedico`, `NomMedico`, `CRM`, `CRMUF`, `CodConselho`, `IdCBO`/`DesCBO`; participante em `CodMedico2`, `NomMedico2`, `CRM2`… |
| Exame e cobrança | `CodExame`/`NomExame`, `ExameTipo` (`[{ID}]` = `fatexametipo.IdExameTipo`), `TestesPatClin`, `HtmlCampoExame` |
| Campos extras | `CampoExtra` `[{Id, Vlr}]` — Ids 3, 4, 6, 8 (ver abaixo) |
| Autorização | `NumGuiaPrincipal`, `DtaAutorizacao`, `SenhaAutorizacao`, `RespAutorizacao`, `NumGuiaPrestador`, `Token` |
| Material | `QtdSaco`, `QtdFrasco`, `QtdBloco`, `QtdLamina`, `AmostraPrincipal`, `Suspeita`, `IndicacaoClinica`, `Especialidade` |
| Indicadores | `PossuiImagem`, `PossuiTarefa`, `PossuiOcorrencia`, `PossuiContato`, `PossuiTermo`, `PossuiTermoRevogado`, `PossuiAnterior`, `PossuiRevisao`, `PossuiRetirada`, `PossuiProcEsp`, `PossuiPatClin`, `PossuiColoracao`, `PossuiMaterialExterno` |
| Correlação | `CorrelacaoGrupo`, `CorrelacaoReqs` |
| Pagamento | `IdFormaPagamento`/`DesFormaPagamento`, `Pagamento` (`{Bloqueado, Particular, IdInstituicao, Lote, Tabela:{Nome, Procedimentos:[{IdCP, Codigo, Descricao, ValorTabela…}]}}`), `Recibo`, `RPS`, `FormaPagto` |
| Outros | `Lote`, `CodPrioridade`/`DesPrioridade`, `Vip1/2/3`, `ExaAlvaro`, `Tipo`, `CampoTopo`, `AbaExterna` |

Campos vistos no HAR de 09/11/2026 (requisição de teste; **valores quase todos vazios, então o
significado vem do nome, não confirmado**):

| Campo | Valor visto | Observação |
|---|---|---|
| `CRMUF2`, `CodConselho2` | `null` | Conselho/UF do médico participante (par de `CodMedico2`/`CRM2`) |
| `CodPedidoProcEsp` | `null` | Código do pedido de procedimento especial (ligado a `PossuiProcEsp`) |
| `DtaEmissaoPedido`, `DtaLiberacaoPedido` | `null` | Datas do pedido de procedimento especial |
| `NaoCompLoc`, `NaoCompMed` | `0` | Flags numéricas "não compartilhar" local/médico (hipótese) |
| `Vip2` / `Vip3` | `null` / `0` | `Vip2` pode vir `null`; `Vip3` vem numérico |
| `Pagamento.ObrigaCobrancaMicro` | `"0"` (string) | Flag de cobrança obrigatória na microscopia |
| `Pagamento.Sugestoes` | `[]` | Lista de sugestões de pagamento/procedimento; vazia na amostra |


#### Comparação com as exportações em CSV do apLIS

| | `pesquisa_exame.csv` | `patologia_molecular.csv` | `analise_faturamento.csv` | `dadosRequisicao` |
|---|---|---|---|---|
| Escopo | Muitas requisições, período fechado | idem | idem, uma linha por cobrança | Uma requisição, ao vivo |
| Foco | Laudo: diagnóstico, macro/micro, topografia, patologistas, blocos/lâminas, CID | Resultado molecular: teste, controle, resultado, conclusão | Faturamento: lote, pré-fatura, NF/RPS, valores, glosa | Admissão: status, IDs, indicadores, correlação, pagamento |
| Status | `DesEvento` | `StatusRequisicao` | código + texto | código + texto ao vivo |
| IDs de convênio/local/fonte/médico | só nomes | só nomes | ✅ | ✅ |
| CPF, RG, sexo | ✅ | sexo, endereço, telefones | — | ❌ (só `CodPaciente`) |
| Campos extras | `Campo3/4/6/8` | — | `Campo3/4/6/8` | `CampoExtra` 3/4/6/8 |
| Indicadores `Possui*` e correlação | ❌ | ❌ | ❌ | ✅ |
| Requisições do dia | ❌ | ❌ | ❌ | ✅ |

`CampoExtra`/`CampoN`, pelos valores das exportações: **3** = sítio de coleta
("24-TGI", "8-ENDO/ECTOCERVICAL"), **4** = meio de preservação ("3-Gynoprep",
"2-Cellpreserv"), **6** = uma quantidade ("1", "01", "2" — significado não confirmado),
**8** = quase sempre vazio.

### Pacientes — `/areas/shared/autocomplete.php` (testado em 06/10/2026)

`GET autocomplete.php?f=paciente&au=<au>&term=<texto>` (o site manda também `_=<timestamp>`)
→ `[{id, value, cpf, dtNasc, nomSocial}]`, no máximo **100** itens.

- `id` = `CodPaciente`; `value` = nome; `dtNasc` em dd/mm/aaaa; `nomSocial` veio `null` em todos.
- `term` com nome: busca pelo **começo do nome completo** e ignora acento ("joao" acha
  "JOÃO…"; "joao medei" acha "JOAO MEDEIROS…"; "medeiros dantas" não acha nada).
- `term` com CPF: só **dígitos** (CPF formatado não acha). Encontra o paciente mesmo sem requisição.
- A tela de admissão usa `f=pacienteinativo`; nos testes devolveu o mesmo que `f=paciente`.
  O backend deve usar `f=paciente` (só ativos).
- Para comparar: o `requisicaoListar` da API aceita, no `nomPaciente`, a mesma busca
  (começo do nome ou CPF só com dígitos), mas só acha quem já tem requisição. Os comandos
  `pacienteListar`, `pacienteBuscar` e `pacienteBuscarCPF` **não existem** na API
  ("Comando não encontrado").

Plano de uso: `.scratch/busca-paciente-aplis/spec.md`.

### Médicos — `/areas/shared/autocomplete.php` (testado em 08/10/2026)

`GET autocomplete.php?f=medico&au=<au>&term=<texto>` → `[{id, value, crm, crmuf, conselho, email, vip, IdCbo, DesCbo}]`,
no máximo **100** itens.

- `id` = `CodMedico`; `value` = nome; `crm` é texto (pode ter zero à esquerda); `conselho` é a
  sigla (`"CRM"`, `"CRO"`…).
- `term` busca por **trecho** do nome ou do número ("199" acha 14199, 19994…), então um CRM
  curto pode encher os 100 itens.
- `f=medico` **omite os inativos**; `f=medicoinativo` devolve ativos **e** inativos (CRM 24464/DF,
  inativo no backup, só aparece no segundo). O backend usa `f=medicoinativo` para conferir se o
  médico já existe antes do `medicoSalvar` (`services/cadastroMedico.ts`).

#### Salvar paciente — `/areas/cadastro/paciente-ajax.php?f=salvar` (visto em HAR, 06/10/2026)

**Gravação — não usar sem decisão explícita** (ver "Catálogo por área"). Registrado só para
referência: é o que a tela "Cadastro de Paciente" envia ao salvar.

`POST` (form) → `{"sucesso":true,"msg":"","codPaciente":"<id>","mensagemAviso":0}`.

A tela manda **o formulário inteiro, inclusive os campos vazios**: é uma regravação do
registro, como o `pacienteSalvar` da API e o objeto `paciente` do `admissaoSalvar`. Para
alterar um campo só, é preciso ler o cadastro completo antes, com o `paciente-detail.php`
(abaixo).

| Grupo | Campos |
|---|---|
| Controle | `au`, `CodPaciente`, `CPFOriginal`, `CPFUnicoObrigatorio` (0), `mensagemAviso` (0), `Inativo` (0/1), `CPFTerc` (0/1), `DePara`, `CodExtra` |
| Identificação | `NomPaciente`, `DtaNascimento` (dd/mm/aaaa), `Sexo` (numérico, 1 = M), `NumExterno`, `CPF` (formatado), `CPFAusente`, `RGNumero`, `RGOrgao`, `RGUF`, `CNS`, `NomSocial`, `IdGenero`, `Consentimento`, `NomMae`, `EstadoCivil`, `Passaporte` |
| Convênio | `IdConvenio`, `NomConvenio`, `MatConvenio`, `ValidadeMatricula` |
| Endereço e contato | `CodCep`, `EndCep`, `EndLogradouro`, `NumEndereco`, `ComEndereco`, `EndCidade`, `EndUF`, `TelFixo`, `TelCelular`, `Email`, `Observacao` |

- `CPFOriginal` é o CPF antes da edição; com `mensagemAviso` (0 no envio visto), sugere que o
  site pede confirmação ao trocar ou repetir um CPF e reenvia com `mensagemAviso=1` (não verificado).
- `Observacao` (editor rich text) e `DePara` (tabela `#tblPacienteDePara`) são montados pelo
  JS da tela (`_g_CtrlToJson`, `_g_DePara` em `/js/admissao.js`), não são `input`s simples.

#### Ler o cadastro completo — `/areas/cadastro/paciente-detail.php` (testado em 06/10/2026)

`POST` (form) `{au, id: <CodPaciente>, req: <IdRequisicao ou vazio>}` → **HTML** do formulário
"Cadastro de Paciente" já preenchido (não é JSON; ~9 KB). É o que a tela de admissão carrega
ao abrir o cadastro (`/js/admissao.js`).

- Os `input`/`select` têm os **mesmos ids** dos campos que o `paciente-ajax?f=salvar` envia
  (tabela acima), com os valores atuais: `NomPaciente`, `DtaNascimento`, `CPF`/`CPFOriginal`,
  `Sexo` (select, `1` = M), `RGNumero`/`RGOrgao`/`RGUF`, `NomMae`, `IdConvenio`/`NomConvenio`,
  `MatConvenio`/`ValidadeMatricula`, endereço, telefones, `Email`, `Inativo` (checkbox)…
- É a única leitura do cadastro completo encontrada (a API não tem nenhuma). Com ela, um
  read-modify-write pelo site seria possível — mas a gravação continua sendo do site, sem contrato.

#### Dados do paciente na admissão — `/areas/admissao/admissao-ajax.php?f=dadosPaciente` (testado em 06/10/2026)

`POST` (form) `{au, CodPaciente}` → `{DtaNasc, Idade, MatConvenio, Validade, IdConvenio,
NomConvenio, NomSocial, CodMedico, NomMedico, CRM, CRMUF, CodConselho, Vip, PossuiObservacao}`.
É o que a tela de admissão preenche ao escolher o paciente. **Não traz** CPF, sexo, RG,
endereço, telefone nem e-mail — para o cadastro completo, use o `paciente-detail.php`.

### Pesquisas e listagens (vistas em HAR)

| Função | Parâmetros | Resposta |
|---|---|---|
| `shared/pesquisa-ajax.php?f=pesquisar` | `p`, `t` (paginação), `_pesqTipoData`, `_pesqDtaIni/Fim`, `_pesqCodPaciente`, `_pesqCodMedico`, `_pesqCodMedicoParticipante`, `_pesqIdFonte`, `_pesqIdLocal`, `_pesqIdConvenio`, `_pesqIdUnidade`, `_pesqIdLaboratorio`, `_pesqCodBarra`, `_pesqCodTipoExame`, `_pesqCodStatus`, `_pesqCodExame`, `_pesqNumGuia` (+ textos `_pesqPaciente`, `_pesqMedico`…) | `{page, count, total, data:[{IdRequisicao, CodRequisicao, IdLocalOrigem, DtaSolicitacao, DtaFinalizacao, DtaPrevista, NumExterno, CodPaciente, NomPaciente, IdExame, NomExame, DesEvento, StatusExame, CodMedico, CRM, CRMUF, CodPrioridade, Testes:[…]}]}` (50/página) |
| `recursos/logalteracao.php?f=pesquisar` | `logCodBarra`, `logLogin`, `logDescricao`, `logDtaIni`, `logHorIni`, `logDtaFim`, `logHorFim`, `logAntigo`, `Pagina` | `{QtdPaginas, Total, Lista:[{NumEvento, DtaEvento, Login, CodRequisicao, Evento, Dados, IdLog}]}` (100/página) — serve para auditar o que o `api.lab` gravou (07/12/2026: toda chamada à API aparece como `Evento` "Acesso API … DATA: <comando>", com o login que a fez — `api.lab` ou o operador cuja credencial o backend usou; o `pacienteSalvar` da API, sozinho ou dentro do `admissaoSalvar`, aparece como "[CAD] Paciente salvo com sucesso (C:<id>; N:<nome>)" do mesmo login, igual ao da tela: a diferença é o "Acesso API" no mesmo minuto. `logDescricao=C:<id>;` filtra pelo paciente. Com `logLogin` preenchido o período foi ignorado e voltou o histórico inteiro do usuário; janelas de minutos respondem rápido, a de 5 min às vezes passa de 60 s.) |
| `shared/dadosclinicos.php?f=get` | `IdRequisicao` | `{StatusExame, DadosClinicos, Observacoes}` |
| `faturamento/faturamento-ajax.php?f=listarRPS` | `DtaIni`, `DtaFim`, `Pesquisa`, `Pagina`, `Ordenar` | `{QtdPaginas, Total, Lista:[{IdRPS, NumeroRPS, DtaCriacao, ValorServicos, RazaoSocialTomador, NFeNumero, NFeCodigoVerificacao, StatusProcessamento, StatusPagamento, NomUsuario}]}` |
| `indicador/grafico.php?f=dados` | `Tipo` | `{dados:[{NomSetor, Atrasado, AtrasoSetor, NoPrazo, SemPrazo}]}` — prazos por setor |
| `histotecnica/histo-ajax.php?f=graficos` | `DtaBase`, `IdUsuario` | `{Lista:[{DtaPrevistaOrd, DtaAtual, DtaPrevistaCli, CodPrioridade, Imuno, Atraso}], Hora, Mes, Media}` |
| `imuno/imuno-ajax.php?f=graficos` | `DtaBase` | `{Lista, EquipDia, EquipMes, AnticorpoDia, AnticorpoMes}` |
| `captura`, `citologia`, `histotecnica`, `imuno` → `*-ajax.php?f=listarLote` | `Pesquisa`, `Pagina`, `Ordenar` | `{QtdPaginas, Total, Lista:[{IdLote, DtaInicio, Processo/Tipo, Responsavel, QtdReq, QtdFra/QtdBlo/QtdLam}]}` |

**`admissao/admissao-ajax.php?f=listarLote`** (HAR de 09/11/2026) — lotes de **admissão**
(recebimento de material), diferente do `listarLote` do faturamento abaixo. `POST`
`{Pesquisa, Pagina, Ordenar}` → `{QtdPaginas, Lista:[{IdLote, DtaInicio, DtaSaida,
Responsavel, RespSaida, QtdReq, QtdFra, QtdSac, QtdBlo, QtdLam, QtdAmo}]}`. Vistos:
`DtaSaida` = `DtaInicio` (mesmo minuto) nos lotes recentes; `RespSaida` = `null`;
`Responsavel` é o login do cliente/usuário que criou o lote; as `Qtd*` vêm como string
(`"3"`) exceto `QtdReq` (número). `QtdAmo` = amostras, `"0"` em todas as linhas vistas.

### Lotes de faturamento — `/areas/faturamento/faturamento-ajax.php` (HARs + teste ao vivo em 14/10/2026)

**`f=listarLote`** — lista da tela de lotes de faturamento.
`POST` (form) `{au, DtaIni, DtaFim, Pesquisa, Pagina, Ordenar}` (datas dd/mm/aaaa) →
`{QtdPaginas, Total, Lista:[{IdLote, DesStatus, DtaCriacao, DtaFechamento, DtaEnvio,
DtaCancelamento, Prestador, FontePagadora, Responsavel, IdPreFatura, NFeNumero,
NFeCodigoVerificacao, NomConvenio, QtdReq, VlrLote}]}`, **50 por página**.

- O período filtra pela **data de criação** do lote, não pela de fechamento. De 01/09 a
  14/10/2026 vieram 295 lotes, todos criados nesse período. Os 24 lotes criados antes de
  01/09 e fechados depois ficaram de fora. Para pegar "fechados desde X", busque um período
  de criação mais largo e filtre `DtaFechamento` no código.
- `Ordenar`: 1 = criação, mais novo primeiro; 2 = criação, mais antigo primeiro. 3 e 4
  ordenam por outro critério, não identificado.
- `DtaCriacao` e `DtaEnvio` vêm como `dd/mm/aaaa hh:mm`. `DtaFechamento` vem **só com a data**.
  `VlrLote` vem como texto em pt-BR (`"14.487,18"`).
- `DesStatus` é o texto do `fatlote.Status`; o código numérico não vem. Conferido contra o
  MySQL: 1 = `Em Processamento`, 2 = `Conciliação`, 3 = `Faturado`, 4 = `Recebido`,
  8 = `Prejuizo` (sem acento). Os textos de 5 (Cancelado) e 7 (Recebido parcial) não
  apareceram.
- `NFeNumero` já vem no lote (é o `fatrps.NFeNumero` do `fatlote.IdRPS`). Nos 287 lotes
  presentes nos dois lados, bateu em todos.
- `VlrLote` = `SUM(fatrequisicaoprocedimento.ValorLiquido)` das requisições do lote, como
  no MySQL. As 2 divergências do teste eram lotes alterados no próprio dia, que o backup
  ainda não tinha.
- Não traz `IdFontePagadora`. Particular só se reconhece pelo nome
  (`FontePagadora = "PARTICULAR"`, id 1102 no autocomplete `f=fonte`).
- Comparado com o backup MySQL, ele tem os dados do mesmo dia. No teste, 8 lotes criados em
  14/10 e 3 fechamentos do dia só apareciam no site.

**`f=getLote`** — `POST {au, IdLote, Carregar=1, Historico=0}` → `{sucesso, msg,
Lote:{IdLote, IdPreFatura, DtaCriacao, DtaFechamento, DtaEnvio, DtaCancelamento,
IdPrestador, Prestador, IdFontePagadora, FontePagadora, IdLogin, Responsavel, Status,
Protocolo, DesStatus, Bloqueado, PodeExcluir, PodeBaixar}, Requisicoes:[{IdRequisicao,
CodRequisicao, Convenio, DtaSolicitacao, DtaInclusao, MatConvenio, DesEvento, VlrBruto,
VlrLiquido, DesEventoFatur, …}], Total, Paginas}`. Aqui vêm `Status` numérico e
`IdFontePagadora`, mas **não** o `IdRPS` nem a NF-e.

**`f=getRPS`** — `POST {au, IdRPS}` → o RPS inteiro: `NumeroRPS`, `SerieRPS`, `NFeNumero`,
`NFeCodigoVerificacao`, `StatusProcessamento` (`CodStatusProc`), `StatusPagamento`
(`CodStatusPagto`), `DataEmissao`, `DataVencimento`, `ValorServicos`, `ValorLiquido`,
`ValorRecebido`, `DataRecebido`, dados do tomador (nome, CPF/CNPJ, endereço),
`CodReqs[]`, `IdReqs[]`, `Lotes[]`. Num RPS de particular, `Lotes` veio vazio.

**`f=listarRequisicao`** — requisições de uma fonte pagadora disponíveis para montar um lote.
`POST {au, IdPrestador, IdFontePagadora, DtaTipo=0, DtaIni, DtaFim, CodBarra, Status=0,
CodExame, IdConvenio, IdLocalOrigem, Ordenar, Pagina}` → `{sucesso, msg,
dados:{Requisicoes:[{IdRequisicao, CodRequisicao, DtaSolicitacao, DtaFinalizacao,
Convenio, DesEvento, …}], QtdPaginas, Total}}`, 100 por página.

**`f=listarBaixa`** — lista da tela de Baixa, uma linha por requisição (HAR de 14/10/2026).
`POST {au, Filtro[DtaIni], Filtro[DtaFim], Filtro[StatusFat], Filtro[Lote],
Filtro[IdPrestador], Filtro[IdFontePagadora], Filtro[IdLocalOrigem], Filtro[IdConvenio],
Filtro[Paciente], Filtro[CodBarra], Filtro[Guia], Filtro[IdGlosa], Filtro[CodEvento],
Ordenar, Pagina}` → `{sucesso, msg, dados:{Requisicoes:[{IdRequisicao, CodRequisicao,
NomPaciente, NomExame, StatusFat, Lote, DtaLote, FontePagadora, Convenio, MatConvenio,
NumGuiaConvenio, DtaSolicitacao, DtaVencimento, VlrLiquido, DtaRecebido, VlrRecebido,
VlrSaldo, LocalOrigem, Setor, Medico}], QtdPaginas, Total}}`.

- `StatusFat` é o evento de faturamento da requisição (`"RECEBIDO"`…), não o status do lote.
- `DtaRecebido`/`VlrRecebido` correspondem a `fatrequisicaoprocedimento.DtaRecebido`/`ValorRecebido`
  do MySQL, somados por requisição. Conferido no lote 6329: 3 requisições recebidas em
  22/09/2026 somam R$ 2.034,81, o mesmo valor do banco.
- O período **não** filtra pela data de recebimento (testado ao vivo em 18/11/2026): de
  01/11 a 18/11 vieram 2.252 requisições, quase todas sem recebimento, e o lote 6912
  (recebido em 13/11) não apareceu. Parece ser a data da requisição. Não há função que
  liste baixas por data de recebimento ou de lançamento; para o recebido de um lote, use
  `Filtro[Lote]` com as datas vazias.
- Com `Filtro[Lote]`: ~65 ms por chamada numa sessão só (20 lotes em ~2 s com login e
  logout, 18/11/2026). O flowlab usa isso no retrato de recebidos
  (`api/_lib/faturamento/recebidosAplisSite.ts`). O script da skill recusa a função pelo
  nome ("Baixa"), mas ela só lista.
- Traz nome do paciente: busque só o necessário.

**Fontes pagadoras** — `GET shared/autocomplete.php?f=fonte&au=<au>&term=<texto>` →
`[{id, value, razao}]` (`id` = `IdFontePagadora`; `razao` traz razão social e CNPJ).

### Tarefas — `/areas/tarefas/tarefas-ajax.php` (HAR de 16/10/2026)

Tela Tarefas (`tarefas/inicio.php`): mensagens entre usuários ou setores, quase sempre
ligadas a uma requisição. Parâmetros tirados do HAR e do `js/tarefas.js`. `listarSetor`,
`listarTipo` e `getDadosDialog` também foram testados ao vivo pela skill.

**Leitura**

- `f=verificar` (`&at=0` quando é polling) — `{CodTarefa, IdEstacao}` →
  `{Tarefa, Quantidade:{NaoLida, Total}}`. A tela chama a todo momento e isso mantém a
  sessão viva (ver "Regras observadas").
- `f=listarSetor` — `{}` → `{IdUsuario, NomUsuario, setores:[…]}`: o usuário logado e a
  árvore de setores do painel da esquerda.
- `f=listarTarefa` (`&at=0` no refresh automático de 90 s) — `{CodSetor, IdUsuario,
  Pesquisa, Pagina, Exibir, Ordenar, FiltroTipo}` → `{QtdPaginas, Total, Lista:[{CodTarefa,
  CodPrioridade, Remetente, Destinatario, DtaInclusao, DesTarefaTipo, CodRequisicao,
  NomPaciente, NomExame, MsgLido, Atendimento, Concluido}], Quantidade:{NaoLida, Total}}`.
  - Passe `CodSetor` **ou** `IdUsuario` (o nó escolhido na árvore).
  - `Exibir`: 1 Tudo, 2 Em aberto (o padrão), 3 Em atendimento, 4 Concluído, 5 Urgente,
    6 Enviado. Com 6, a lista mostra o `Destinatario`; nos outros, o `Remetente`.
  - `Ordenar`: 1 Data, 2 Tipo, 3 Remetente.
  - `FiltroTipo` é o `CodTarefaTipo`. Vem do autocomplete `shared/autocomplete.php?f=tipotarefa`.
  - `CodPrioridade`: 2 = Alta, 3 = VIP.
- `f=getTarefa` — `{CodTarefa, AtualizaLido}` → `{IdRequisicao, CodRequisicao, NomPaciente,
  NomExame, DesTarefaTipo, Prioridade, Remetente, Destinatario, DtaInclusao, MsgTarefa,
  DtaConclusao, IdUsuario, ObsConclusao, Coloracoes[], ProcEsp[], Autorizacao, Anexos:[{IdAnexo,
  Nome}]}`. ⚠️ **`AtualizaLido=1` (o padrão da tela) marca a tarefa como lida.** Leia sempre
  com `AtualizaLido=0`, como a própria tela faz na aba "Enviado". O script já força isso.
  - `Autorizacao`: `"cor"` (cortesia) ou `"glo"` (glosa) = a tarefa pede aprovação.
    Vazio = não pede.
- `f=getDadosDialog` — `{cmd:"nova", codigo, tipo}` → os dados do diálogo de nova tarefa:
  `listaColaborador:[{IdUsuario, NomUsuario, Online}]` (todos os usuários),
  `listaSetor:[{CodSetor, NomSetor}]`, `listaClassifica:[{Codigo, Descricao}]` (motivos de
  patologia: amostragem inadequada, cortes seriados…) e os padrões `dtaLimite` (hoje) e
  `prioridade` (1).
- `f=listarTipo` — `{IdDestinatario, CodSetor, LabRede}` → `[{CodTarefaTipo,
  DesTarefaTipo, TarClassifica}]`. São os tipos permitidos para aquele destinatário, e a
  lista **depende do destinatário**: veio vazia para alguns usuários e com 13 tipos para
  outros. `TarClassifica=1` exige `CodTarefaClassifica`.
- `f=anxDownload&id=<IdAnexo>&au=<au>` (GET) — baixa um anexo.

**Gravação** (o script recusa sem `--permitir-gravacao`)

- `f=salvar` — `{cmd:"nova", CodTarefa, IdRequisicao, CodRequisicao, DtaLimite (dd/mm/aaaa),
  Prioridade, IdDestinatario, CodSetor, LabRede, UsrRede, CodTarefaTipo, CodTarefaClassifica,
  MsgTarefa, Anexos}` → `{sucesso, msg, codTarefa}`.
  - Basta o `CodRequisicao`, sem `IdRequisicao`.
  - Destinatário: `IdDestinatario` (um usuário) ou `CodSetor` (um setor).
  - Sem tipo, a resposta é `"Selecione o tipo da tarefa"`.
  - `Prioridade`: valores vistos 0 e 1 (1 é o padrão do diálogo). Não se sabe como eles
    viram o `CodPrioridade` da lista (2 Alta, 3 VIP).
  - Responder e encaminhar usam o mesmo diálogo, com outro `cmd`. Esses valores não
    foram capturados.
- `f=atender` — `{CodTarefa:[…]}`: assume as tarefas.
- `f=finalizar` — `{CodTarefa:[…], ObsConclusao}`: conclui as tarefas.
- `f=salvarAprovacao` — `{CodTarefa, Aprovado: 1|0}`: aprova ou rejeita cortesia ou glosa.
- `anxSalvar` / `anxExcluir` — anexos.

### Painel do faturamento — `/areas/faturamento/faturamento-ajax.php` (HAR de 16/10/2026)

Aba Painel do `faturamento/inicio.php`. É o que a tela carrega logo depois do login.

- `f=getCronograma` — `{somenteUsuario: 0|1, start, end}`. Datas em **aaaa-mm-dd**, porque
  é o feed do FullCalendar. Responde um array de eventos, que veio vazio no HAR.
- `f=indicadoresFat` — `{Tipo, SomenteUsuario: 0|1}` → um array com as linhas do quadro:
  | `Tipo` | Quadro | Campos |
  |---|---|---|
  | 2 | Laudos concluídos e não processados | `NomFantasia`/`NomConvenio`, `Qtd` |
  | 3 | Pré-faturas não geradas | `IdLote`, `DtaFechamento` |
  | 4 | Pré-faturas em negociação | `IdLote`, `IdPreFatura`, `DataVencimento`, `ValorServicos` |
  | 5 | Notas fiscais não geradas | `IdLote`, `DtaFechamento` |
  | 6 | Notas fiscais não recebidas | `NFeNumero`, `DataVencimento` |
  | 7 | Lotes pendentes de baixa | `IdLote`, `DtaFechamento`, `QtdReq`, `VlrSaldo` |
  | 10 | NF solicitadas (aguardando prefeitura) | `RazaoSocialTomador`, `NumeroRPS` |
  | 11 | NF não autorizadas | `RazaoSocialTomador`, `NumeroRPS` |

  Com `SomenteUsuario=1`, `Tipo=2` veio `[]`. O `Tipo=NaN` → `null` é a tela pedindo o
  refresh antes de saber o tipo. Os campos de cada quadro vêm do JS e ainda não foram
  conferidos ao vivo.
- `radar/radar-ajax.php?f=listarEstacoesUsuario` — `{}` → `{sucesso, Ativo, Estacoes, Itens,
  Locais}`: estações do Radar do usuário. Veio vazio.

### Orçamento e tabela de preço — `/areas/admissao/admissao-ajax.php` (HAR de 09/11/2026)

Tela de orçamento da admissão. Todas são `POST`, só leitura (listam opções e preços).

**Cascata do orçamento** — cada passo recebe os valores escolhidos nos anteriores e devolve
`[{Id, Des}]` (um item `{Id:0, Des:""}` = "sem opção", seguir com `0`):

| Ordem | Função | Parâmetros acumulados |
|---|---|---|
| 1 | `orcamentoConvenio` | `Fon` (id da fonte) |
| 2 | `orcamentoLaboratorio` | `Fon`, `Con` |
| 3 | `orcamentoLocal` | `Fon`, `Con`, `Lab` |
| 4 | `orcamentoMedico` | `Fon`, `Con`, `Lab`, `Loc` |
| 5 | `orcamentoTabela` | `Fon`, `Con`, `Lab`, `Loc`, `Med` |
| 6 | `orcamentoProcedimento` | `Fon`, `Con`, `Lab`, `Loc`, `Med`, `Tab` |

O passo 6 devolve `{Nome, Procedimentos:[{IdCP, Codigo, Apelido, Descricao, Valor,
ValorFixo, ValorTabela, Porte, IdTeste, ValorUnitario}]}`. `Valor` vem como `"190.000"` e
`ValorUnitario` como `"190,00"` (formato BR); `Valor:null` = procedimento sem preço na
tabela. Exemplo observado: `Fon=1375` → convênios de campanha (Outubro Rosa/Novembro Azul) →
`Tab=33` "TABELA DE CAMPANHAS"; `Fon=1102` → tabela `22` "PARTICULAR". A resposta pode passar
de 50 KB (tabela "Patologia Clínica").

- `tabelaPreco` — `{IdRequisicao}` → mesmo formato `{Nome, Procedimentos}`, com a tabela de
  preços aplicável àquela requisição (a tela chama várias vezes seguidas; o resultado é igual).
- `rpsListar` — `{IdReq}` → lista de RPS emitidos para a requisição (`[]` quando não há).
- `/areas/admissao/cortesia.php` (sem `f`) — `{IdRequisicao}` → **HTML** do diálogo de
  pedido de cortesia (campos `corSolicitante`, `corMotivo`, `corAutorizador`; `corMsg` avisa
  quando não cabe, ex.: "só pode ser realizada em exames particulares"). Só abre o formulário;
  o pedido em si é outra chamada (gravação — não usar). Chamar com `node $A admissao/cortesia - IdRequisicao=<id>`.
- `tarefas-ajax.php?f=verificar&at=0` — confirmado de novo no HAR (polling a cada tela):
  `{CodTarefa, IdEstacao}` → `{Tarefa:null, Quantidade:{NaoLida, Total}}`.

### Cadastro da instituição e senha do Laudo Web — `/areas/cadastro/instituicao-*.php` (HAR de 11/11/2026)

Tela Cadastro → Instituição (clínica/fonte pagadora). A troca de senha do usuário do
**Laudo Web** de uma clínica não tem função própria: ela vai junto no salvamento do
cadastro inteiro.

- `instituicao-detail.php` (sem `f`, POST) — `{id}` (id da instituição) → **HTML** do
  formulário (~37 KB). Leitura. Chamar com `node $A cadastro/instituicao-detail - id=<id>`.
  Os campos vêm como `<input id="...">` com os mesmos nomes do `salvar` (`NomFantasia`,
  `CNPJ`, `FontePagadora`, `Tiss*`…). Permissões da tela em `per_ins/per_web/per_exp/per_neg/per_fat/per_cep`.
  Os usuários do Laudo Web ficam em `#tblLaudoWeb tbody tr`, com atributos
  `idU` (id do usuário web), `idS` (setor), `cpf`, `cpfOriginal`, `justificativaCPF` e
  `pwd=""` (a senha atual **nunca** vem); as colunas são Setor, Usuário, Solic., Liberado
  (`✔`), Tab. Preço, Últ. Login, Resultados, Tela Inicial, Pesq. Exames, Fale Com Esp.,
  Versão Faturamento.
- `instituicao-ajax.php?f=salvar` (POST, **gravação**) — recebe o formulário inteiro
  (113 campos no HAR), em grupos com notação de array:
  `Instituicao[...]` (dados gerais, `Regras` como `C1^0^|C2^0^0|…`, `Setores`, `Contatos`,
  `DePara`), `Instituicao[LaudoWeb][<i>][...]`, `Expedicao[...]`, `Negociacao[...]`,
  `Faturamento[...]` e `Vencimento`. Resposta `{sucesso, msg, idInstituicao}`.
  - Cada usuário do Laudo Web: `Id` (`-1` = usuário novo; existente = o `idU` da tabela),
    `IdSetor`, `Usu`, `Pwd`, `CPF`, `JustificativaCPF` e as flags `0/1` `Sol` (solicitante),
    `Lib` (liberado), `Tab` (tabela de preço), `Res` (resultados), `Por` (tela inicial/portal),
    `Pes` (pesquisa de exames), `Esp` (fale com especialista), `Fat` (versão faturamento).
  - Regra de senha validada pelo servidor: **mínimo 8 caracteres, com pelo menos uma letra
    e um número**. Fora disso: `{sucesso:false, msg:"Laudo Web -1Senha deve conter pelo
    menos 8 caracteres, uma letra e um número", idInstituicao:null}`. O `-1` vem fixo — aparece
    igual com `Id=<idU>` de um usuário existente (teste de 11/11/2026), não identifica a linha.
  - No HAR, a única diferença entre a tentativa recusada e a aceita era o `Pwd`; a aceita
    devolveu `{sucesso:true, msg:"", idInstituicao:<id>}`.
  - **Testado ao vivo em 11/11/2026** na clínica de teste (id 1389, "Teste Clínica TI",
    usuário `TESTE.TI`, `idU=35844`), reenviando o corpo inteiro com os valores atuais:
    - `Id=<idU>` + `Pwd` novo válido → `{sucesso:true}`: é assim que se **troca a senha**
      de um usuário existente. O `instituicao-detail` seguinte saiu byte a byte igual (a senha
      não aparece na tela, e nada mais foi alterado).
    - `Id=<idU>` + `Pwd=""` → `{sucesso:true}` sem cair na regra de senha, e cadastro
      inalterado: vazio = não mexer na senha (é o que a tela manda ao salvar sem trocá-la).
    - `Id=<idU>` + `Pwd` fora da regra → recusado, nada gravado.
    - **Confirmado:** o login no Laudo Web com a senha nova funcionou (feito pelo usuário).
      Pelo site não dá para conferir: o `logalteracao.pesquisar` não registra alterações
      de instituição (Total 0 no dia).
    - **Login do Laudo Web = o mesmo do site**: `index.php` → `areas/shared/autenticar.php`
      com `l`/`s` cifrados (mesmo fluxo do usuário de serviço), usando o `Usu` da clínica e a
      senha. Dá para conferir a senha nova entrando uma vez e saindo (`logoff.php`); o acesso
      atualiza o "Últ. Login" da linha no `instituicao-detail`. Não repita em caso de recusa
      (captcha). Testado em 11/11/2026 pelo flowlab na clínica 1389: reset + releitura
      idêntica + login de conferência `sucesso:true`, em ~1,6 s.
  - ⚠️ É um salvamento do cadastro **inteiro**: campo omitido ou vazio provavelmente apaga o
    valor (inclusive outros usuários do Laudo Web, setores, contatos e dados de faturamento
    TISS/RPS). Não monte esse corpo à mão: use o mapeamento abaixo, partindo do
    `instituicao-detail` atual, e só com autorização explícita do usuário.

**Como a tela monta o corpo do `salvar`** (função `salvar()`, JS inline de
`/areas/cadastro/instituicao.php` — a página da lista, GET; lido em 11/11/2026). São 112 campos
mais o `au` (= os 113 do HAR na clínica de teste); clínicas com mais linhas nas tabelas têm mais.
Serializa como o `$.param` do jQuery: `Instituicao[LaudoWeb][0][Id]=…`, e lista vazia vai como
`Instituicao[Setores]=` (string vazia).

- Inputs de texto/hidden: `value` do `<input id>`. Checkbox/radio: `1` se `checked`, senão `0`.
  Nomes que mudam: `EndNumero`→`EndNum`, `EndComplemento`→`EndCom`, `WebInstExame`→`InstituicaoExame`,
  `SubstTribut`→`SubstTributario`, radios `LaudoNomFantasia1`, `radAutorizaContatoPaciente1`
  (→`AutorizaContatoPaciente`) e `IndicaCodOperadora1`.
- `<select>` simples: a `<option selected>` (sem ela, a primeira). Os `multiple` `LocalOrigem`,
  `WebInstExame` e `ExamesComAutorizacao` (plugin `pesquisaItem('valores', 1)` de `/js/comum.js`):
  os `value` de **todas** as `<option>`, unidos por vírgula.
- `Regras`: `C1^<RegNumCarteira>^<RegTamanhoCarteira>|C2^<RegValCarteira>^0|C3^<RegGuiaConv>^<RegTamanhoGuiaConv>|C4^<DtaAutorizacao>^0|C5^<RegSenhaAut>^<RegTamanhoSenhaAut>|C6^<RegValSenha>^0|C7^<RegNumGuia>^<RegTamanhoGuia>|C8^<RegIndClinica>^0`.
- `DePara` (`_g_DePara` de `/js/comum.js`): só os `input:text` de `#tblDePara` com valor → `{Tip: attr tipo, Ext: valor}`.
- Linhas de tabela (`tbody tr`; `tdN` = N-ésima `<td>`, a partir de 0, `.text()`):
  `#tblSetor`→`Instituicao[Setores]` `{Id:idS, CodCep:codCep, DesSetor:td2, Numero:td4, Complemento:td5}`;
  `#tblContato`→`Instituicao[Contatos]` `{Id:idC, IdSetor:idS, Cargo:idCargo, NomContato:td2, Telefone:td4, Celular:td5, Email:td6}`;
  `#tblLaudoWeb`→`Instituicao[LaudoWeb]` `{Id:idU, IdSetor:idS, Pwd:pwd, CPF:cpf, JustificativaCPF, Usu:td2, Sol:td3, Lib:td4, Tab:td5, Res:td7, Por:td8, Pes:td9, Esp:td10, Fat:td11}` (flags = `td == "✔"`);
  `#tblExpedicao`→`Expedicao[Setores]` `{Seq:seq, IdSetor:idS, CodCep:codCep, EndNum:td3, EndCom:td4}`;
  `#tblPrazoExame`→`Negociacao[PrazoExame]` `{Id:idNPE, CodExame:codExame, IdConvenio:idConvenio, Quantidade:td3}`;
  `#tblLimiteExame`→`Negociacao[LimiteExame]` `{Id:idNLE, CodExame, IdConvenio, Tipo:idTipo, Quantidade:td3, Grupo:td5, SenhaObrigatoria: senhaObr==1}`;
  `#tblTeste`→`Negociacao[Teste]` `{Id:idNT, IdTeste:idTeste}`;
  `#tblVencimento`→`Vencimento` (fora dos grupos) `{Id:idV, Tipo:tipo, VencTipo:vencTipo, DiaIni:td2, DiaFim:td3, DiaUtil: td4≠"", VencDia:td5, VencDiaUtil: td6≠""}`.
- `Negociacao[Observacao]`: texto do `<textarea id="Observacao">` (HTML do TinyMCE, vem escapado).
- O que a tela muda ao abrir (`detail_init`) e entra no corpo: `priceFormat()` em `PercRetencao`,
  `PercRepasse` e `AliquotaNF` reformata valor não vazio (só dígitos, sem zeros à esquerda,
  2 casas com `,` e milhar com `.` — `"5"`→`"0,05"`, `"2,00"`→`"2,00"`); e sem `FontePagadora`
  o `Particular` vai `0`.
- Com algum `per_*` = `0` partes do formulário não vêm, e o salvar apagaria dados: não grave.

Implementação de referência, com testes: `api/_lib/aplisSite/instituicaoForm.ts` no flowlab
(aba Atendimento → Resetar senha clínica). Ela relê o cadastro depois de gravar e compara o
corpo inteiro com o de antes.

**Buscar a clínica** — `GET shared/autocomplete.php?f=instituicao&au=<au>&term=<texto>` →
`[{id, value (nome fantasia), razao}]` (86 resultados para "clinica" em 11/11/2026). Leitura.

### Relatórios e exportações em CSV

Os CSVs que o laboratório exporta saem de duas formas.

**Exportação direta em ZIP** — Análise de Faturamento (confirmada pelo backend em 05/10/2026):

1. `POST faturamento/faturamento-ajax.php?f=validaIntervalo` — `Ini`, `Fim` (dd/mm/aaaa) → `{sucesso, msg}`.
2. `POST faturamento/faturamento-ajax.php?f=analiseFatZip` — `PeriodoIni`, `PeriodoFim`,
   `PeriodoTip` (1 = solicitação), `Cobranca` (1 = com cobranças) →
   `{sucesso, msg, arquivo: "analise_fat_<n>_<aaaammddhhmmss>_<n>"}`.
3. `GET faturamento/faturamento-ajax.php?f=analiseFatDownload&au=<au>&z=<arquivo>` →
   `analise_faturamento.zip` com `analise_faturamento.csv` (UTF-8 com BOM, `;`, 88 colunas
   — as mesmas do export manual; uma linha por cobrança; já inclui as requisições do dia).
   Demais parâmetros do `analiseFatZip` (vazios = todos): `Segmento`, `ExameTipo`,
   `Laboratorios`, `Unidades`, `Fontes`, `Convenios`, `Locais`, `Medicos`, `Exames`,
   `ExamesFat`, `Status`, `StatusFat`, `Patologistas`.

**Pesquisa de Exames** (confirmada pelo backend em 05/10/2026):

1. `POST recursos/pesquisaexame.php?f=validar` → `{sucesso, msg}`.
2. `POST recursos/pesquisaexame.php?f=zip` (mesmos parâmetros) →
   `{sucesso, msg, arquivo: "pesquisa_exame_<n>_<aaaammddhhmmss>_<n>"}`.
3. `GET recursos/pesquisaexame.php?f=download&au=<au>&z=<arquivo>` → `pesquisa_exame.zip`
   com `pesquisa_exame.csv` (UTF-8 com BOM, `;`, **69 colunas, idênticas ao export manual**;
   uma linha por peça/procedimento, então o mesmo `CodRequisicao` pode repetir).

Parâmetros (form, todos enviados mesmo vazios): `dat_PeriodoAdmIni/Fim` e
`dat_PeriodoFinIni/Fim` (dd/mm/aaaa), `int_Grupo1..3` (`01`, `0`, `0`), `bln_ExibirDetalhe`,
`bln_ExibirTopo`, os `Filtro<X>` (texto exibido, `_blank` quando vazio) com os valores em
`<X>` (`Unidade`, `Laboratorio`, `FontePagadora`, `LocalOrigem`, `Convenio`, `Medico`,
`ExameTipo`, `Exame`, `Evento`, `PatologistaResp`, `PatologistaDiag`, `Citotecnico`,
`Macroscopista`, `Especialidade`, `Diagnostico`, `Procedimento`, `Topografia`,
`TopografiaGrupo`, `Anticorpo`, `Coloracao`), `Palavra{Micro,Macro,DadosCli}[Exc]`,
`Paciente`, `IdadeIni/Fim`, `Sexo`, `bln_Consentimento`, `bln_ExameAtrasado`, `bln_Critico`,
`bln_Destaque`, `Interpretacao`, `dap_Par`, `das_Par`, `usr_Id` (`0`). Sem limite de linhas
(5 dias = 415 linhas em ~2 s) e já inclui as requisições admitidas no dia.

**Patologia molecular / captura** (confirmada pelo backend em 05/10/2026, tela Indicador → Captura):

1. `POST indicador/captura.php?f=zip` — `Tipo` (data do período: 1 = admissão, 2 = finalização),
   `PeriodoIni`, `PeriodoFim`, `Conclusao` (resultado do teste: vazio = todos, 0 = Negativo,
   1 = Positivo, 2 = Inconclusivo; `-1`, que o relatório PDF usa, devolve CSV vazio aqui),
   `Origem` (1 = Interno, 2 = Externo), `Local`, `Medico`, `MedicoParticipante`
   (Responsáveis na tela), `Patologista`, `Exame`, `Teste` → (o Re-teste, o "Agrupar por" e o
   "Exibir Detalhes" da tela só valem para o relatório `rptIndicadorCaptura`, não para o CSV) `{sucesso, msg, arquivo: "pat_molecular_<n>_<aaaammddhhmmss>_<n>"}`.
2. `GET indicador/captura.php?f=download&au=<au>&z=<arquivo>` → `patologia_clinica.zip` com
   `patologia_molecular.csv` (UTF-8 com BOM, `;`, **35 colunas, idênticas ao export manual**).
   Admissão de 05/09 a 05/10/2026, Interno: Positivo = 463 linhas, Negativo = 27.626,
   Inconclusivo = 14, todos = 28.490 (as ~390 linhas a mais não caem em nenhuma das três conclusões — provavelmente testes ainda sem resultado, não verificado).

Nas três exportações o `<n>` do nome do arquivo é o mesmo (172) — provavelmente o id do usuário.

O mesmo padrão `…Zip` → `…Download&z=` aparece em outras telas (não testadas):
faturamento (`relatorioFatLoteZip`, `susZip`, `siscanZip`, `sespaZip`, `ipeZip`, `downloadPesq`),
indicadores (`tatZip`, `slaZip`, `zipCap`, `zipPos`, `zipCit`, `zipCnc`, `zipCcd`, `zipKap`,
`zipDig`, `zipRet`, `zipRla`, `produtividadeCsv`, `npsCsv`, `arquivoCsv`).

**Gerador de relatórios** `POST shared/relatorio.php` (Crystal Reports): `rpt` (nome do
`.rpt`), `fmt`, `dwn` e os filtros com prefixo `p_`. Com `fmt=0` responde só o nome de um
PDF de pré-visualização, baixado em `GET /tmp/<nome>.pdf`. Formatos da tela: 1 Excel,
2 Excel só dados, 3 Word, 4 RTF, 5 CSV, 6 PDF — na exportação a resposta é o próprio
arquivo, e o site detecta o fim pelo cookie `aplis_rel_dwn_<dwn>` (só `fmt=0` foi visto).

| Relatório | Tela | CSV correspondente | Filtros vistos |
|---|---|---|---|
| `rptFaturamentoAnalise.rpt` | Faturamento → Gerenciamento | `analise_faturamento.csv` (exportado via `analiseFatZip`) | `p_dat_PeriodoIni/Fim`, `p_int_PeriodoTip`, `p_bln_Detalhes`, `p_bln_Cobrancas`, `p_int_Grupo1..3`, `p_Laboratorio`, `p_Unidade`, `p_CodFontePagadora`, `p_CodConvenio`, `p_CodLocalOrigem`, `p_CodMedico`, `p_CodExame`, `p_CodEvento`, `p_CodPatologista`… |
| `rptPesquisaExame.rpt` | Recursos → Pesquisa de Exames | `pesquisa_exame.csv` (exportado via `pesquisaexame?f=zip`) | `p_dat_PeriodoAdmIni/Fim`, `p_dat_PeriodoFinIni/Fim`, `p_bln_ExibirDetalhe`, `p_bln_ExibirTopo`, `p_Filtro*` (unidade, convênio, médico, exame, evento, patologistas, topografia, diagnóstico…) |
| `rptIndicadorCaptura.rpt` | Indicador → Captura | `patologia_molecular.csv` (exportado via `captura.php?f=zip`) | `p_dat_PeriodoIni/Fim`, `p_bln_ExibirRequisicao`, `p_int_Tipo`, `p_int_Conclusao` (-1 = todas), `p_int_Origem`, `p_Teste`, `p_Reteste`, `p_Patologista`… |

Chamadas vistas no código (não testadas) que interessam à admissão:
`admissao-ajax?f=listarCorrelaciona` (`CodPac`), `pesquisa-ajax?f=examesAnteriores`
(`IdRequisicao`, `CodPaciente`), `pesquisa-ajax?f=historico*`,
`ocr?f=extrairDadosAdmissao` (`IdReq` — OCR do próprio apLIS; confirmar que não grava),
`autocomplete?f=<medico|convenio|plano|local|cbo|procedimento|paciente|cep…>` (fonte
dos autocompletes, ao vivo), `captura-ajax?f=frascoGetStatus` / `dadosFrasco`.

### Cadastros — `/areas/cadastro/<cadastro>-ajax.php` (HAR de 13/11/2026)

Cada item do menu Cadastro é uma página `cadastro/<nome>.php` (HTML, sem `f`) cuja lista vem
de `cadastro/<nome>-ajax.php?f=listar`. As 44 listas usam o mesmo componente
(`tabelaPaginacao` do `comum.js`):

- `POST` `{pesquisa, p, t, oc, oa}` — `pesquisa` = texto da caixa de busca, `p` = página
  (1…), `t` = linhas por página (a tela usa 25), `oc` = coluna de ordenação (o atributo
  `ord` do `<th>` da página, ex. `S1.NomSetor`; vazio = padrão), `oa` = `true` crescente.
  Use só valores de `oc` que a página traz.
- Resposta `{page, count, total, data:[…]}` — **`count` é o número de páginas**, não de
  linhas (setor: `total` 36, `t` 25 → `count` 2). `Inativo` e as flags vêm `0`/`1`.
- Filtros a mais: `exame-ajax` `exameTipo`; `obspadrao-ajax` `obsTipo`;
  `instituicao-ajax` `inativo` (`0` = só ativas).
- **`feriado-ajax.listar` é diferente**: `{start, end}` em `aaaa-mm-dd` → lista de eventos de
  calendário `[{id, start, title}]`, sem paginação.

| Cadastro (`<nome>-ajax`) | Campos de `data` | Total visto |
|---|---|---|
| `anticorpo` | `CodAnticorpo, NomAnticorpo, Apelido, Clone, DesTipoPainel, Inativo` | 289 |
| `bairro` | `CodBairro, NomBairro` | 620 |
| `campo` (campos extras das telas) | `IdCampo, NomCampo, Descricao, DesTela, DesTipo, Obrigatorio, Protegido, Inativo` | 8 |
| `cep` | `CodCep, Cep, DesEndereco, NomCidade, CodEstado` | 7411 |
| `checklist` | `IdChecklist, NomChecklist, DesChecklist, Inativo` | 3 |
| `cidade` | `CodCidade, NomCidade, CodEstado, CodIBGE` | 190 |
| `coloracao` | `CodColoracao, DesColoracao, Pesquisa, Corte, Reserva, Inativo` | 78 |
| `contatotipo` (tipos de manifestação) | `CodManifestacaoTipo, DesManifestacaoTipo, Inativo, QtdPerfil` | 23 |
| `convenio` | `IdConvenio, NomConvenio, Inativo, QtdPlano` | 153 |
| `depara` | `IdDePara, Descricao, IdAplis, IdExterno` | 28 |
| `deparauhg` | (vazio no lab) | 0 |
| `diagnostico` | `CodDiagnostico, CodInternacional, DesDiagnostico, Inativo, DesTopografia` | 5295 |
| `distribuicao` (distribuição de casos por patologista) | `IdUsuario, NomUsuario, QtdExa, QtdMed, QtdIns, QtdEsp` | 14 |
| `evento` (status da requisição) | `CodEvento, DesEvento, NomSetor, IndicaCassete, AlteraEventoRequisicao, Excecao, StatusExame, LiberadoCliente, Inativo` | 118 |
| `eventofat` (status do faturamento) | `CodEvento, DesEvento, Bloquear, Inativo` | 45 |
| `exame` | `CodExame, NomExame, NomExameTipo, Inativo` | 46 |
| `examecap` (exame × equipamento da captura) | `IdExameCaptura, Teste, Equipamento, NomExame` | 44 |
| `exametipo` | `CodExameTipo, NomExameTipo, QtdExame, Inativo` | 16 |
| `fatexametipo` (tipos de exame do faturamento) | `IdExameTipo, NomExameTipo, QtdExame, Inativo` | 22 |
| `fluxo` (fluxo de eventos por exame/origem) | `IdFluxo, ExameTipo, Exame, Laboratorio, Unidade, LocalOrigem, FontePagadora, Inativo, Ord` | 35 |
| `fontepagadora` | `IdInstituicao, NomFantasia, Inativo` | 129 |
| `formapagto` | `IdFormaPagamento, Sigla, DesFormaPagamento, Parcelas, ValorDe, ValorAte, Cheque, Cartao` | 8 |
| `instituicao` | `IdInstituicao, NomFantasia, RazaoSocial, CNPJ, Segmento, FontePagadora, Local, Inativo` | 305 |
| `interpretacao` | `Codigo, Descricao, Inativo` | 2 |
| `justifica` | `IdJustifica, DesJustifica, Inativo` | 29 |
| `kit` | `IdPatKit, NomPatKit, DesPatKit` | 5 |
| `mapeamento` (SNOMED) | `IdMapeamento, CodSnomed, DesMapeamento, Inativo` | 301 |
| `material` (insumos) | `CodMaterial, DesMaterial, Tipo, Unidade, VlrDepreciacao, Inativo` | 112 |
| `motivoglosa` | `IdMotivoGlosa, Codigo, Descricao, Customizavel` | 717 |
| `obspadrao` | `CodObsPadrao, DesObsPadrao, Inativo, TxtObsPadrao, Tipo, DesTopografia` | 1155 |
| `problema` / `problemaorigem` | `CodProblema, DesProblema, Origem` / `CodProblemaOrigem, DesProblemaOrigem, NomUsuario, QtdProblema` | 59 / 19 |
| `procedimento` (SNOMED) | `CodProcedimento, CodSnomed, DesProcedimento, Inativo` | 214 |
| `questionario` | `IdQuestionario, Titulo, Observacao, DtaCriacao, Inativo` | 1 |
| `redelab` (laboratórios da rede) | `IdLaboratorio, NomLaboratorio, Macro, Histo, Micro, Cito, IHQ, Coloracao, PatClin, UrlAplis, Inativo, IdConvenio, IdLocal, IdFonte, IdMedico` | 14 |
| `setor` | `CodSetor, NomSetor, NomResponsavel, NomSetorSuperior, Inativo` | 36 |
| `sigla` (siglas de laudo) | `IdSigla, SiglaLaudo, CodDiagnostico, DesDiagnostico, CodObsPadrao, Inativo, DesObsPadrao, TxtObsPadrao, DtaCriacao, NomUsuario` | 382 |
| `tabelapreco` | `IdTabelaPreco, DesTabelaPreco, Moeda, CBHPM, Inativo` | 16 |
| `tarefatipo` | `CodTarefaTipo, DesTarefaTipo, NumDiaLimite, HorSLA, TarClassifica, Inativo, QtdSetor` | 57 |
| `terceirista` | `CodTerceirista, NomTerceirista, EndCidade, Inativo, QtdAnticorpo` | 1 |
| `termo` | (vazio no lab) | 0 |
| `teste` | `IdTeste, NomTeste, Grupo, Inativo, QtdExame` | 34 |
| `topografia` | `CodTopografia, CodInternacional, DesTopografia, Lateralidade, Inativo` | 5825 |

Outras leituras desses módulos, tiradas do JS das páginas (não testadas ao vivo):
`checklist-ajax.getItems {IdChecklist}` → `{dados:[itens da árvore]}`;
`fontepagadora-ajax.getTab {IdTab}` → procedimentos da tabela negociada (`[{IdTP, Codigo, …}]`);
`fluxo-ajax.selecionar {id}` → eventos do fluxo (`[{IdFluxoEvento, …}]`);
`examecap-ajax.selecionar {id}` → `{IdEquipamento, CodExame, NomExame, IdPatKit, …}`;
`kit-ajax.verificaKitUtilizado {IdPatKitLote}`; `obspadrao-ajax.get`.
Os autocompletes que essas telas usam somam `bairro`, `evento`, `exameTipo`, `fatExame`,
`tabelapreco` e `terceirista` ao `shared/autocomplete.php`.

**Gravação** (o script recusa): `salvar*`, `excluir*`, `inserirPro`, `alterarPro`,
`ativar`/`inativar` (recebem `arrId` da seleção da lista), `copiarNeg` (copia a negociação da
fonte pagadora), `exportar`/`exportarZip`.

### Outras listas e painéis (HAR de 13/11/2026)

Datas em `dd/mm/aaaa`. Todas `POST`.

| Função | Parâmetros | Resposta |
|---|---|---|
| `triagem/triagem-ajax.php?f=listarLote` | `Pesquisa, Pagina, Ordenar` | `{QtdPaginas, Total, Lista:[{IdLote, DtaInicio, Responsavel, QtdReq, QtdFra, QtdSac, QtdBlo, QtdLam, QtdAmo}]}` (50/página) |
| `expedicao/expedicao-ajax.php?f=listarLote` | `Pesquisa, Pagina, Ordenar, Tipo` (a tela abre com `2`) | `Lista:[{IdLote, DtFechto, DtaSaida, DtaEntrega, Responsavel, RespSaida, RespEntrega, Destino, QtdReq, QtdBlo, QtdLam, QtdAmo}]` (50/página) |
| `arquivo/arquivo-ajax.php?f=listarLote` | `Pesquisa, Pagina, Ordenar` | mesmo formato (vazio no lab) |
| `arquivo/arquivo-ajax.php?f=pedido` | `Pesquisa, Status, Motivo, AtendidoPor, PeriodoIni, PeriodoFim, Pagina, Ordenar, at` (`0`) | pedidos de desarquivamento: `Lista:[{IdPedidoArquivo, IdRequisicao, CodRequisicao, DtaPedido, CriadoPor, DtaAtendimento, AtendidoPor, DtaFinalizacao, FinalizadoPor, Motivo, IdStatus, Status, Observacao, QtdBloco, QtdLamina, CodPrioridade, OrdPrioridade, DesPrioridade, HtmlBloco, HtmlBlocoCompleto, CaixaBloco, CaixaLamina}]` |
| `captura/captura-ajax.php?f=listarLoteArq` | `Pesquisa, Pagina, Ordenar` | `Lista:[{IdLote, DtaInicio, DtaTermino, Responsavel, QtdReq, QtdFra}]` — lotes de arquivamento de frascos |
| `estoque/balanco.php?f=listar` | `DtaIni, DtaFim, IdUsuario, Status, Pagina, Ordenar` | `{Lista, QtdPaginas, Total}` |
| `estoque/movimento.php?f=listar` | `DtaIni, DtaFim, IdUsuario, Tipo, Pagina, Ordenar` | `{Lista, QtdPaginas, Total}` (não confundir com a página `indicador/movimento.php`) |
| `microscopia/micro-ajax.php?f=listaTrabalho` | `IdUsuario, Ordenar` | casos na fila do patologista (lista) |
| `microscopia/micro-ajax.php?f=examesLiberados` | `DtaBase, IdUsuario` | `{NoDia, NoMes:{Atrasado, NoPrazo, Total, QtdTopo, QtdLam}, Diario:{Media, Lista}, TatDia, TatMes:{DiaT1…DiaT17}}` — produtividade e TAT do patologista |
| `ocorrencia/ocorrencia-ajax.php?f=graficos` | `DtaBase, DtaIni, DtaFim` | `{EmAberto:{…Qtd/…Atraso por etapa}, OcoMes, OcoPro, OcoOri, OcoSet, RncMes, RncPro}` — painel de ocorrências/RNC |
| `rede/rede-ajax.php?f=graficos` | `Dta` | `{Total, Enviado, Recebido, Mes}` — casos trocados com a rede |
| `recursos/informacaoexame.php?f=pesquisar` | `idInstituicao, pesquisa` | lista; `f=contexto` → `{Instituicoes:[…]}` |
| `shared/autocomplete.php?f=procedimento` | `term` (vazio traz todos — 212) | `[{id, value, complex, cbhpm, macro, tmp}]` |
| `faturamento/faturamento-ajax.php?f=getCronograma` | `start, end` (`aaaa-mm-dd`), `somenteUsuario` | eventos do calendário do faturamento |
| `tarefas/tarefas-ajax.php?f=verificar` | `CodTarefa, IdEstacao, at` | `{Tarefa, Quantidade:{NaoLida, Total}}` — o “keep-alive” das telas |

`f=contexto` (sem parâmetros) abre as telas em React (`/frontend/dist/*.html`): `ajuda-ajax`,
`insumos-ajax`, `recursos-ajax`, `resultados-ajax`, `insights`, `pedidomaterial`,
`pesquisaexame`, `logalteracao`. Devolvem permissões, menus e listas de apoio — útil para
saber o que o usuário da skill pode fazer (ex. `insumos-ajax` → `permissoes.balanco_I…`).

As páginas de Indicador (`indicador/<nome>.php`, sem `f`) só devolvem o formulário; os dados
vêm de um CSV/ZIP gerado depois. Funções de exportação achadas no JS (não testadas):
`atrasado.atrasadoCsv`, `consumo.consumoCsv`, `tarefa.tarefaCsv` (cada uma com
`baixarArquivo`), `laudos-validados.zipLva`/`download`, `minsaude.zip`/`download`.

## Catálogo por área

Áreas mapeadas: Admissão, Ajuda, Arquivo, Atendimento, Cadastro (todos os cadastros do menu),
Captura, Citologia, Estoque, Expedição, Faturamento, Histotécnica, Imuno, Indicador, Insights,
Macroscopia, Microscopia (só `micro-ajax`), Mobile, Ocorrência, Radar, Recursos, Rede, Tarefas,
Triagem e o código compartilhado (`comum.js`). A área de cada módulo fica em `caminhos.json`
(skill) — 248 módulos. **Faltam**: Técnica e as telas internas de Macroscopia/Microscopia
(laudo, diagnóstico), que só carregam com uma requisição aberta.

| Categoria | Módulos |
|---|---|
| Leitura útil | `pesquisa-ajax`, `autocomplete`, `dadosclinicos`, `logalteracao`, `imagem` (listar/baixar), `audio` (listar/baixar), `laudo` (baixar), `grafico`, `volexame`, `painel` |
| Bancada (lotes, frascos, lâminas, blocos, reações) | `captura-ajax`, `citologia-ajax`, `histo-ajax`, `imuno-ajax`, `laminas-ajax`, `frascos-ajax`, `cassete`, `bandeja` |
| Relatórios para download (CSV/ZIP) | `turnaround`, `slaentrega`, `produtividade`, `relatorio-nps`, `concordancia`, `concordancia-diagnostica`, `positivo`, `retificacao`, `retorno-laudo`, `kappa`, `digital`, `pesquisaexame` |
| Integrações com terceiros (enviam/importam laudos e pedidos) | `tasy`, `dasa`, `labalvaro`, `matrix`, `hapvida`, `unimedrs`, `pixeon`, `pathai`, `salux`, `ipog`, `siscolo`, `omie`, `fortes`, `prevent`, `sjc`, `sishosp`, `hsvp`, `genesis`, `noraybanks`, `pathoctrl`, `syngoo`, `esw`, `intargos` |
| Gravação em geral | Qualquer `salvar*`, `excluir*`, `inserir*`, `gerarNF`, `enviar*`, `liberar`, `unificarpac`, `expurgo`… — **não usar sem decisão explícita**: passa por fora das validações da API e o log do apLIS registra o `api.lab`, não o operador |
| **Não tocar** | `logsistema` (logs PHP/SQL do servidor), `baixabackup` (download de backups do banco) — infraestrutura do fornecedor, não dados do laboratório |

## Como estender este levantamento

1. No navegador, DevTools → Network com **Preserve log**, navegar pelas telas desejadas
   e exportar **Save all as HAR** para fora do repositório.
2. Extrair do HAR as chamadas `<módulo>.php?f=<função>` (dos JS e das requisições
   gravadas) e somar ao `apLIS_Site_Endpoints.json`.
3. Testar só leitura, com login e logout explícitos, ocultando dados de pacientes.
4. **Apagar o HAR** e fazer logout: ele contém o cookie de sessão, o login cifrado (que
   pode ser decifrado com a chave da página) e dados de pacientes.
