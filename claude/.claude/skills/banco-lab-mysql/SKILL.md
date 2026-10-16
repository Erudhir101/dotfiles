---
name: banco-lab-mysql
description: Consulta direta e somente-leitura ao MySQL de backup do laboratório (apLIS) do usuário — o mesmo banco que, no projeto flowlab, roda por trás de api/_lib/apoio/bdLab.ts, api/_lib/faturamento/bdLab.ts e api/_lib/qualidade/bdLabQualidade.ts. Funciona de qualquer diretório (skill global, não depende de estar dentro do repositório flowlab). Use sempre que for preciso investigar, conferir ou validar dado "ao vivo" direto no banco do laboratório — checar o significado real de uma coluna/código, cruzar tabelas que a API do apLIS não relaciona (ex. lote → requisições), depurar uma divergência entre o que uma tela mostra e o que está no banco, ou responder qualquer pergunta do tipo "quantos registros existem com X", "o que tem na tabela Y", "como essa coluna se relaciona com aquela". Acione também ao ouvir "banco do lab", "banco de backup", "MySQL do apLIS", "consultar direto no banco", "conferir ao vivo", ou quando o usuário mencionar nomes de tabela do schema (requisicao, fatlote, paciente, fatrequisicaoprocedimento, etc.). NÃO use para escrever no banco — a skill é estritamente somente-leitura (ver seção de segurança).
---

# Banco MySQL do laboratório (backup do apLIS)

## O que é este banco

Um MySQL de backup/réplica do sistema apLIS do laboratório, exposto via
túnel (hoje um túnel ngrok — `DB_HOST`/`DB_PORT` mudam se o túnel cair e for
reaberto). A réplica atrasa cerca de 1 dia em relação ao apLIS ao vivo.

Ele não é só um dump histórico: **partes do projeto flowlab em produção leem
dele ao vivo** (as abas Faturamento → Faturas/Envios/Pendências e os
handlers de Qualidade em `api/_lib/qualidade/` daquele repositório), porque
a API HTTP do apLIS não expõe certas relações (ex.: lote → requisições) nem
certos campos que essas telas precisam. Trate como um sistema real em uso,
não como um sandbox descartável — mesmo consultando de fora do projeto.

Esta skill é **global**: as credenciais de conexão vivem num `.env` próprio
desta skill (`~/.claude/skills/banco-lab-mysql/.env`), separado do `.env` do
projeto flowlab. Isso permite usá-la de qualquer diretório, mas cria uma
responsabilidade: **se o túnel ngrok for reaberto e `DB_HOST`/`DB_PORT`
mudarem no `.env` do flowlab, este `.env` também precisa ser atualizado à
mão** (ou peça para o Claude sincronizar os dois). Se uma consulta falhar
com erro de conexão, meça primeiro se as duas cópias ainda batem antes de
assumir que o túnel caiu de vez.

## Segurança — leia antes de rodar qualquer coisa

A credencial (`DB_USER=root`) tem privilégios totais no servidor (SELECT,
INSERT, UPDATE, DELETE, DROP, CREATE USER, SUPER, etc.). **Esta skill é
estritamente somente-leitura por decisão do usuário**, independente do que
a credencial permitiria:

- Só rode `SELECT`, `SHOW`, `DESCRIBE`/`DESC`, `EXPLAIN` (ou `WITH ... SELECT`).
- Nunca rode `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `CREATE`,
  `TRUNCATE`, `GRANT`, etc. contra este banco. Se uma tarefa parecer exigir
  isso, pare e converse com o usuário antes — não é o escopo desta skill.
- `scripts/query.mjs` (abaixo) recusa automaticamente qualquer comando que
  não comece com um dos verbos de leitura acima, mas isso é uma rede de
  segurança, não uma licença para tentar contornar — o objetivo é nunca
  precisar do bloqueio.
- Cuidado com PII: `paciente` guarda nome, CPF, data de nascimento, nome da
  mãe. Só busque essas colunas quando a tarefa realmente precisa (ver
  `references/notas-dominio.md`).

## Como rodar uma consulta

Use o script bundlado (caminho absoluto, funciona de qualquer cwd):

```bash
node ~/.claude/skills/banco-lab-mysql/scripts/query.mjs "SELECT COUNT(*) AS n FROM requisicao"
```

Com parâmetros (bind, sempre prefira isso a concatenar valor no SQL):

```bash
node ~/.claude/skills/banco-lab-mysql/scripts/query.mjs \
  "SELECT * FROM requisicao WHERE CodRequisicao = ? LIMIT 1" \
  '["12345"]'
```

O resultado sai em JSON no stdout. Erros de conexão (túnel fora do ar,
timeout, `.env` desatualizado) ou de SQL saem em stderr com mensagem clara —
se a conexão falhar, avise o usuário (pode ser o `.env` desta skill
desatualizado em relação ao do flowlab) em vez de insistir tentando de novo
várias vezes.

## Descobrindo o schema

O dump completo (261 tabelas, formato `Tabela,Coluna,Tipo de Dado,Aceita
Nulo?,Chave`) está em `references/schema-backup-banco.csv`. Para uma tabela
específica, é mais rápido filtrar o CSV do que perguntar ao banco:

```bash
awk -F, -v t=fatlote '$1==t' ~/.claude/skills/banco-lab-mysql/references/schema-backup-banco.csv
```

Ou liste todas as tabelas para lembrar nomes:

```bash
cut -d, -f1 ~/.claude/skills/banco-lab-mysql/references/schema-backup-banco.csv | sort -u
```

Quando a dúvida é sobre o **dado real** (não a estrutura), prefira ir direto
ao banco com `DESCRIBE tabela` ou uma amostra (`SELECT * FROM tabela LIMIT
5`) via `query.mjs` — o CSV é um dump estático e pode estar levemente
desatualizado; o banco é a fonte de verdade.

## Antes de escrever a consulta: leia as notas de domínio

`references/notas-dominio.md` reúne armadilhas e relações já descobertas e
confirmadas ao vivo (ex.: por que `patologista` não é `medico.CodMedico`,
por que DECIMAL vem como string, por que datas precisam de `DATE_FORMAT` no
SQL em vez de deixar o driver converter, como lote se liga a requisição,
quais colunas de status não têm tabela de tradução conhecida). Ignorar isso
tende a reproduzir bugs que já foram corrigidos uma vez — vale ler antes de
escrever uma query em tabela que aparece lá.

Se durante a investigação você confirmar algo novo sobre o significado de
uma coluna/código (do jeito descrito na última seção de
`notas-dominio.md` — validado contra dado agregado real, não suposição),
vale adicionar a descoberta nesse arquivo para a próxima vez.

## Quando a resposta já existe em código

Se você estiver trabalhando dentro do repositório flowlab, veja antes se
`api/_lib/apoio/bdLab.ts`, `api/_lib/faturamento/bdLab.ts` ou
`api/_lib/qualidade/bdLabQualidade.ts` já tem uma função para o que é
preciso — elas já encapsulam boa parte das armadilhas de
`notas-dominio.md`. Esta skill é para investigação ad-hoc (depuração,
conferência, exploração fora daquele projeto ou de algo que ainda não tem
função pronta), não para duplicar uma função que já existe.
