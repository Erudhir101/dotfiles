# Notas de domínio — MySQL de backup do laboratório (apLIS)

Conhecimento extraído dos comentários de `api/_lib/apoio/bdLab.ts`,
`api/_lib/faturamento/bdLab.ts` e `api/_lib/qualidade/bdLabQualidade.ts` —
descobertas conferidas ao vivo contra este mesmo banco, não suposições.
Antes de escrever uma consulta nova sobre um domínio abaixo, leia a seção
correspondente: evita redescobrir (ou errar de novo) o que já foi validado.

## Armadilhas gerais do driver (mysql2)

- **DECIMAL e BIGINT voltam como `string`**, não `number`. Sempre converter
  com `Number(valor)` antes de somar/comparar.
- **Datas (`DATETIME`) são convertidas usando o fuso do processo Node**, não
  o do MySQL. Como o Vercel roda em UTC e o dev local em America/Sao_Paulo,
  o mesmo registro pode "virar" dias diferentes dependendo de onde o código
  roda. Solução usada em todo o projeto: formatar a data **dentro do SQL**
  com `DATE_FORMAT(coluna, '%Y-%m-%d')` (ou com hora quando importa:
  `'%Y-%m-%d %H:%i:%s'`), nunca deixar o driver converter para `Date` do JS.
- Strings vazias (`''`) são usadas em várias colunas do apLIS no lugar de
  `NULL`. Trate `''` como ausente ao normalizar (`s.trim() === '' ? null : s`).
- `LIMIT`/`OFFSET` não podem ser bind params (`?`) em algumas versões — o
  mysql2 manda como string e o MySQL recusa ("Incorrect arguments to
  mysqld_stmt_execute"). Quando precisar, valide o número (`Math.trunc`) e
  interpole diretamente no texto do SQL — nunca com texto vindo do usuário.
- `IN (...)` vazio não é SQL válido para o MySQL. Se a lista de valores pode
  vir vazia, use `1 = 0` como condição em vez de gerar `IN ()`.
- O banco atrasa a réplica em ~1 dia em relação ao apLIS ao vivo — não
  espere ver, por exemplo, lotes de faturamento abertos hoje.
- Não é réplica (`SHOW REPLICA STATUS` vazio): é um dump completo restaurado
  por cron às 04:00 (Brasília). O arquivo `lab_AAAAMMDD.7z` chega ao S3 por
  volta das 02:55 e traz os dados até a NOITE ANTERIOR. Se o do dia atrasa, a
  carga pega o de ontem e o banco fica 2 dias atrás sem alerta (a trava de
  idade é de 36h). Caso de 18/11/2026: `lab_20261118` chegou às 12:38 e o
  banco ficou com dado só até 16/11. Para saber até quando vai o dado, use o
  MAX de colunas de data (`requisicao.DtaSolicitacao`), não o horário da carga.
- `information_schema.TABLES.CREATE_TIME` aparece ~3h adiantado (servidor com
  `system_time_zone` UTC e `time_zone` -03:00): carga real às 04:04 aparece
  como 10:04. Não leia isso como "recarga no meio do dia".

## Tabelas centrais e como elas se conectam

- `requisicao` é o centro do domínio (uma "requisição" = um pedido de
  exame). Chave: `IdRequisicao` (interna) / `CodRequisicao` (código visível
  ao usuário, aparece nas telas).
- `requisicao.Lote` liga a requisição a `fatlote.IdLote` — é o elo entre
  faturamento (lotes) e o conteúdo clínico (requisições/procedimentos). A
  API do apLIS não expõe esse elo; só existe consultando o banco direto.
- Procedimentos cobrados: `fatrequisicaoprocedimento` (por requisição).
  `ValorLiquido` é o valor que sempre está preenchido; `ValorCobrado`/
  `ValorRecebido` são esparsos (só depois do retorno da operadora).
- Autorizações/guias: `fatrequisicaoautorizacao` (`IdRequisicao` →
  `CodProcedimento`/`NumGuia`). Cuidado: `IdRequisicaoProcedimento` nessa
  tabela é nulável e não-único — pode haver N autorizações por procedimento,
  então nunca faça `LEFT JOIN` direto nela para pegar "a guia": use uma
  subconsulta com `ORDER BY ... LIMIT 1` (ver `SQL_DETALHE` no código-fonte).
- Descrição de procedimento: o caminho é
  `fatrequisicaoprocedimento → fatconvenioprocedimento → fattabelaprocedimento`
  — a descrição do MESMO código varia por convênio (tabela de preço), então
  não dá pra ler `fattabelaprocedimento` isolada por `Codigo`.
- Nota fiscal/RPS: `fatrps`, ligada por `fatlote.IdRPS` (não o contrário —
  `fatrps.IdLote` costuma vir nulo).
- Fonte pagadora / prestador: `fatinstituicao` (`FontePagadora = 1` separa
  convênios de laboratórios de apoio e do próprio prestador, que dividem a
  mesma tabela).
- **Patologista** (`requisicao.IdPatologista`) é `autusuario.IdUsuario`
  (usuário interno do sistema), **NÃO** `medico.CodMedico` — as duas tabelas
  têm sequências de auto-incremento independentes que colidem por
  coincidência. Um `JOIN` com `medico` "acerta" um nome plausível, mas às
  vezes de pessoa errada.
- Cortesias: `requisicaoautorizacao` (`ra.Autorizado = 1` filtra só as
  concedidas — sem esse filtro entram também rejeitadas e sem decisão).
  `ra.IdAutorizador` (via `autusuario`) é quem de fato autorizou;
  `ra.Solicitante` é só quem digitou o pedido (qualquer atendente).
- Diagnóstico/Câncer: `requisicaodiagnostico.Positivo = 1` marca laudo
  positivo; liga a `diagnostico` (CID) e, via `requisicaopeca`, a
  `topografia`. Uma requisição pode ter mais de uma linha positiva — ao
  agregar por requisição, escolha a mais completa (laudo + topografia
  presentes), não "a que o MySQL devolveu por último".
- Histórico de eventos do fluxo: `requisicaohistorico` (`IdRequisicao`,
  `CodEvento`, `DtaEvento`) — tabela grande (~2M linhas). Sempre filtre por
  `IdRequisicao` ou por um período já aplicado em `requisicao`; nunca
  agregue a tabela inteira sem filtro (uma consulta assim mediu ~40s contra
  ~1s filtrando por requisição já filtrada por período).
- Blocos/lâminas: `blocorequisicao`/`bloco` e `laminarequisicao`/`lamina`.
- Consenso (segunda opinião): `consenso` + `consensodetalhe`
  (`cd.DtaResposta IS NULL` = pendente).

## PII (dados pessoais sensíveis)

`paciente` guarda `NomPaciente`, `CPF`, `NomMae`, `DtaNascimento`, `Sexo`.
São dados sensíveis de saúde — busque só quando a tarefa realmente precisa
(ex.: exportação para RHC, conferência de um caso específico), nunca faça
`SELECT *` exploratório em `paciente` "para ver o que tem". Não hardcode ou
persista PII em arquivos do repositório.

## Colunas sem tabela de tradução conhecida (cuidado ao inferir significado)

- `ocorrencia.Status`: sem tabela de tradução no schema. Só 3 códigos têm
  leitura confirmada (1 = decidir sobre RNC, 9 = concluído com eficácia,
  11 = concluído sem RNC) — os demais não têm significado confirmado, não
  invente rótulo para eles.
- `ocorrencia.Origem`: não existe tabela de descrição identificada (não é
  `tabelacodigoitem`).
- Não existe sinal de "cancelamento" para requisições de IHQ no schema — só
  dá pra distinguir concluído (`DtaFinalizacao` preenchida) de em andamento.

## Como validar uma hipótese nova sobre um significado de coluna/código

O padrão usado neste projeto (ver comentários "conferido ao vivo em..." nos
arquivos citados no topo) é: rodar uma consulta agregada real contra este
banco (`GROUP BY`, `COUNT(*)`, cruzar com colunas de workflow já entendidas)
e comparar contra o que aparece na tela do apLIS ou contra uma amostra
conhecida, antes de assumir o significado de um código numérico. Não confie
só no nome da coluna.

## Exame, cobrança e testes de uma requisição (conferido em 2026-09-23)

- **Exame** da requisição = `requisicao.CodExame` → `exame.CodExame`
  (ex.: 22 CAPTURA HÍBRIDA, 24 COLPOCITOLOGIA EM MEIO LÍQUIDO, 49 MEDICINA
  LABORATORIAL, 51 PCR, 52 PCR EM TEMPO REAL DE HPV).
- **Cobrança** ("Cobrança(s) Convênio" na tela do apLIS; `examesConvenio` no
  `admissaoSalvar`) = `fatexametipo.IdExameTipo`, e **não** `exame.CodExame`.
  Os dois catálogos têm sequências independentes que às vezes colidem: 22 é
  exame CAPTURA HÍBRIDA e também a cobrança BIOLOGIA MOLECULAR (inativa). Só
  as com `Inativo = 0` aparecem na tela. Ativas: 1, 2, 3, 6, 8, 13, 15, 19
  CAPTURA HIBRIDA, 23 CITOLOGIA EM MEIO LÍQUIDO, 25, 28 MEDICINA
  LABORATORIAL, 30 PCR, 31.
- **Cobranças gravadas** numa requisição = `fatrequisicaoexametipo`
  (`IdRequisicao`, `IdExameTipo`).
- **Vínculo exame → cobrança** = `fatexameexametipo` (`CodExame`,
  `IdExameTipo`). Ex.: 24 → 23 (e 26, inativa); 49 → 28; 51 → 30. Exames 22 e
  52 não têm vínculo.
- **Testes de um exame** = `pattesteexame` (`IdExame`, `IdTeste`) →
  `patteste`. **Cobrança → testes** = testes dos exames ligados à cobrança em
  `fatexameexametipo`, **com a exceção 19 → exame 22**: o banco liga 19 aos
  exames 29 (REDE - PAT. CLINICA) e 32 (FAT. EXT. CAPTURA), ambos sem testes,
  mas o histórico mostra Captura Híbrida sempre gravada como exame 22 +
  cobrança 19 + testes do exame 22.
- **Testes gravados** numa requisição = `requisicaocaptura.IdTeste`.
- **CBO** = `tisscbo` (`IdCbo`, `CodCbo`, `DesCbo`, `IdVersaoTISS`). O mesmo
  `CodCbo` se repete em cada versão TISS (ex.: 225325 tem 32 linhas). Para
  listar, deduplique por `CodCbo`. `medico.IdCbo` é o CBO padrão do médico.
- As admissões pela API aparecem em `requisicaohistorico` com
  `IdUsuario = 172` ("Automação Lab"), `CodEvento = 1`. O histórico registra
  eventos, não mudança de campo: não diz quem gravou uma cobrança ou um teste.
- Conferido ao vivo pelo `admissaoSalvar` (`ver:2`) em 2026-09-23: exame 51 +
  cobrança 30 e exame 22 + cobrança 19 gravam os testes em `requisicaocaptura`.
  O exame 49 (MEDICINA LABORATORIAL) aceita o envio mas não grava o teste,
  mesmo com a cobrança certa (28).

## Vencimento do RPS (`fatrps.DataVencimento`) — conferido em 2026-09-28

- `fatrps` mistura RPS de particular (por requisição, `IdRequisicao`) com RPS
  de lote de convênio (ligado por `fatlote.IdRPS`). Nos de particular o
  `DataVencimento` é quase sempre igual ao `DataEmissao` (pago na hora) —
  filtre por `IdRPS IN (SELECT IdRPS FROM fatlote)` antes de medir qualquer
  coisa de convênio.
- Nos RPS de lote, `DataVencimento` **não é uma boa previsão de pagamento**.
  Medido contra `DataRecebido` em 141 RPS de lote emitidos em 2026 e já pagos:
  erro absoluto mediano de 42 dias (contra 12 da regra contratual da
  operadora em `operadoras.regra_prazo_*` do FlowLab), e 87 dos 141 foram
  pagos mais de 7 dias ANTES do vencimento do RPS.
- Nos convênios públicos/autogestão (TRT, CASSI, BRB, ASSEFAZ, STJ, Câmara,
  Postal, CBMDF, TRE, FUSEX, INAS…) o `DataVencimento` cai quase sempre no dia
  30/31, ~2 meses após a emissão, e o pagamento chega 40–75 dias antes dele —
  parece prazo-limite, não vencimento.
- Nos planos privados (Bradesco, Sul América, Amil) o `DataVencimento` fica
  perto do pagamento real (±5 dias), mas muitas vezes é igual à emissão.
- `DataVencimentoBoleto` está vazio em todos os RPS de 2026.
- Ressalva: `DataRecebido` é quando a baixa foi registrada no apLIS, que pode
  ser alguns dias depois do crédito bancário.

## Imagens da requisição (conferido em 2026-10-05)

- `requisicaoimagem` (`IdRequisicaoImagem`, `IdRequisicao`, `NomArquivo`
  = `<CodRequisicao>_<n>`, `ExtArquivo`, `Tipo`). A coluna `Img` vem `NULL`:
  o arquivo não fica no MySQL, e sim no S3 (`lab/Arquivos/Foto/<4 primeiros
  dígitos>/<NomArquivo>.<Ext>`), sincronizado 1x/dia (~05:03 UTC).
- `Tipo` = pasta na árvore "Fotos da Requisição" do apLIS. Rótulos vistos
  na tela: 1 Imagem do PEDIDO, 2 FRASCO, 5 Documento, 15 Guia ASSINADA,
  21 CPF. (16 e 26 existem nos dados, mas o rótulo ainda não foi visto.)
- `IdRequisicaoImagem` é o `idri` da árvore e o `id` de
  `shared/imagem.php?f=downloadImagem` na web do apLIS.
- A API `requisicaoImagem` devolve **só os tipos 1 e 5** e ignora qualquer
  filtro de tipo (testado com `tipo`, `tipos` e `todas`).

## Status de lote e de faturamento (conferido em 2026-10-07)

- `fatlote.Status` é traduzido pela tabela STLOT: `tabelacodigoitem` com
  `CodTabela = 'STLOT'` (`Codigo` vem como texto). Os códigos são
  1 Em Processamento, 2 Conciliação, 3 Faturado, 4 Recebido, 5 Cancelado,
  6 Exportado TOTVS, 7 "Recebido - parcial " (com espaço no fim), 8 Prejuizo,
  e, criados em out/2026 (conferido em 2026-10-30): 9 Glosado, 10 Devolvido,
  11 Cobrado, 12 NFe Emitida, 13 Aguardando Laudo, 14 Aguardando Data para Envio.
  O flowlab mantém a lista fixa em `STLOT_LABELS` (bdLab.ts e types/index.ts):
  código novo no apLIS precisa ser incluído lá.
  `tabelacodigoitem` também guarda outras tabelas de código do apLIS
  (procure pelo `CodTabela`).
- O `statusFaturamento` do `requisicaoResultado` (API) é exatamente essa
  descrição, a do lote da requisição. Fora de lote, vem `null`.
- `requisicao.CodEventoFatur` → `eventofatur.CodEvento`/`DesEvento`
  (ex.: 4 CORTESIA - FINALIZADO, 28 FATURADO - COBRANÇA ENVIADA, 31 PREJUIZO).
  Esse evento não aparece na API.
- `fatlote.IdPreFatura` só está preenchido em 173 lotes, todos de 2021.
- Senha/data de autorização: a `guiaPrincipal` do `requisicaoResultado` sai
  de `requisicao.SenhaAutorizacao`/`DtaAutorizacao` (quase sempre vazios: 12
  de 9.501 requisições em lote desde 08/2026). A senha que o laboratório usa
  de fato fica por procedimento, em `fatrequisicaoautorizacao`, e vem em
  `procedimentosCobrados[].senha`.

## Laudo visualizado / impresso (conferido em 2026-10-13)

- `usuariologacesso` (`IdRequisicao`, `Evento` texto livre, `DtaEvento`,
  `IdUsuarioRef`) é o log de acesso. `IdUsuarioRef` →
  `autusuarioreferencia.IdUsuarioReferencia`, e o tipo de quem acessou sai de
  qual coluna está preenchida lá: `CodMedico` (médico), `IdInstituicao`/
  `IdInstituicaoSetor`/`IdInstituicaoContato` (clínica), `CodPaciente`
  (paciente), `IdUsuario` (equipe interna). Essa tabela tem hash de senha:
  nunca faça `SELECT *` nela.
- `Evento = 'Visualização de laudo'` mistura equipe interna (~55% em 30 dias)
  com acessos externos. Para "o cliente viu", filtre `ur.IdUsuario IS NULL`.
- `requisicaohistorico.CodEvento = 43` ("Laudo Visualizado na Web") bate 1:1
  com as visualizações externas acima (1480 de 1480 requisições finalizadas em
  30 dias), mas não diz quem viu nem se foi médico ou paciente.
- Impressão: `CodEvento = 13` ("Laudo Impresso") e o log
  `'[REC] Impressão de laudo'` são impressões da equipe interna (recepção).
  Não existe registro de impressão feita pelo cliente no portal.
- `'Laudo visualizado em exame anterior'` (log) é só da equipe interna, ao
  abrir o histórico do paciente. Não conta como entrega.
- Coluna `Visualizado` (0/1) dos CSVs do apLIS, conferida em 2026-10-13 contra
  o export de 2026-10-02 (12.511 requisições da Pesquisa de Exames e 1.244
  do Indicador Pat. Molecular):
  - **Pesquisa de Exames:** `Visualizado = 1` ⇔ existe `CodEvento = 43`
    **ou** `CodEvento = 7` (Entrega Eletrônica). Bate em todas as linhas. As
    13 diferenças são visualizações feitas depois da geração do arquivo
    (2026-10-02 entre 09:19 e 11:19). Sem o evento 7 sobram 215 linhas com
    `Visualizado = 1` e nenhuma visualização.
  - **Molecular:** `Visualizado = 1` ⇔ existe `CodEvento = 43` (o evento 7
    não conta). As 3 diferenças também são de horário.
  - Ou seja, na Pesquisa de Exames `1` pode significar só "entregue
    eletronicamente", sem ninguém ter aberto. A coluna também não diz quem viu.

## Tarefas 34 e 37/44: protocolo de envio de guias ao Faturamento (conferido em 2026-11-12)

- `tarefa.CodTarefaTipo = 34` ("Envio de autorização") é o **envio da guia ao
  Faturamento**, e a 37 ("Recebido no Faturamento") / 44 ("… sem protocolo")
  é o recebimento. As duas começaram juntas (34 em 19/08/2026, 37 em
  20/08/2026), então antes disso não há esses marcos.
- Conferido de set a nov/2026, na primeira 34 e na primeira 37 de cada
  requisição (7.963 pares):
  - em 99,3% dos pares, quem cria a 37 é o `IdDestinatario` da 34;
  - em 99,9% dos pares, a 37 vem depois da 34 (1,9 dia em média);
  - em 81% dos pares, a 34 é concluída até 5 minutos depois da criação da 37
    (receber fecha o envio);
  - 92% das requisições com 34 têm 37 ou 44.
- Nenhum evento cria a 34 automaticamente (`evento.TarCodTipo`): ela é
  lançada à mão. Os textos mais comuns são "ENVIADO", "Enviada" e "Segue a
  guia".
- `autusuario.CodSetor` quase nunca vem preenchido, então não dá para
  identificar o setor do remetente pelo usuário.
- `fatrequisicaostatus.DtaRecebido` preenchida com `VlrRecebido = 0` não é
  pagamento. Desde jun/2026 são ~280 casos: 2/3 ainda "GLOSADO ainda SEM
  RECURSO" (CodEventoFatur 6), alguns em recurso (7) e poucos "GLOSA TOTAL"
  (27). Ou seja, é a data do retorno da operadora glosando tudo.
