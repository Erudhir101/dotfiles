---
name: daily-dev-report
description: Gera o relatório diário individual de um desenvolvedor (o que ele trabalhou com o Claude Code e nos repositórios git, quanto tempo os agentes trabalharam, o que foi entregue em produção, o que está em andamento e o que não foi publicado) e posta no Slack. Use sempre que o usuário pedir relatório diário, daily, status do dia, resumo do que foi feito hoje, horas de agente, ou quando a rotina das 19h rodar, mesmo que ele não diga "relatório".
disable-model-invocation: true
compatibility: Requer python3 e git no PATH, Linux, macOS ou WSL (usa /tmp). gh autenticado é opcional (lista de PRs). Requer o conector do Slack para postar.
---

> Só roda quando chamada explicitamente (`/daily-dev-report` ou pela rotina das 19h), porque posta no Slack da diretoria: uma pergunta casual sobre o dia não deve virar postagem.

# Relatório diário do desenvolvedor

Cada máquina da equipe roda esta skill às 19h. O resultado alimenta um agente consolidador às 8h, que resume as ~45 pessoas para a diretoria. Por isso o relatório precisa ser **fiel ao que está nos dados** e **sempre no mesmo formato**: quem lê quer separar rapidamente o que foi entregue do que ficou no meio do caminho, e perceber quando o que se diz estar fazendo não bate com o que o git mostra.

## Passo 1 — Coletar

Rode o coletor (usa só a biblioteca padrão do Python e não altera nenhum repositório):

```bash
python3 <pasta-da-skill>/scripts/collect.py --hours 24 --out /tmp/dev-report.json
```

- Janela padrão: 24h até agora. Use `--since/--until` (ISO 8601) para reprocessar outro dia.
- Identifica o dev pelo `git config --global user.email` **e** pelo `user.email` de cada repositório (há repos com e-mail próprio). Passe `--email` mais de uma vez para incluir outros e-mails.
- Os repositórios vêm das pastas (`cwd`) das sessões do Claude Code do dia, então cobre automaticamente o que o dev realmente tocou. `--extra-repo <caminho>` inclui um repo que ele mexeu sem usar o Claude Code.
- `--no-fetch` / `--no-gh` para rodar offline.

Leia o JSON inteiro antes de escrever. Campos principais: `totals`, `repos[].commits[].status`, `repos[].prs`, `repos[].uncommitted_files`, `sessions[].prompts`.

**Confira `notes` antes de tudo.** O script não esconde falhas: `repos[].fetch_status` e `repos[].gh_status` dizem se o `git fetch` e o `gh` funcionaram. Quando algo falhou, o dado está incompleto, não vazio: `prs: []` com `gh_status` diferente de `ok` **não** quer dizer "nenhum PR", e sem fetch o status "em produção" pode estar defasado. Leve cada item de `notes` para "Bloqueios e riscos" e não gere alerta de coerência a partir de dado incompleto (ex.: "agente sem commit" num repo cujo `git log` falhou ou sem e-mail identificado).

## Passo 2 — Classificar o trabalho

O critério de "em produção" é objetivo: o commit está na branch principal do remoto (`status: em_producao`). Não promova algo a "entregue" por causa de um prompt ou da mensagem de commit.

- **Entregue**: commits `em_producao` e PRs com `mergedAt` na janela.
- **Em andamento**: commits `enviado_sem_merge`, PRs abertos ou draft.
- **Não publicado**: commits `apenas_local`, `uncommitted_files > 0`, ou sessões com muito tempo de agente e sem commit.

Os `prompts` trazem só o que o dev digitou: texto colado vira `[conteúdo colado]`, e IPs, URLs, e-mails e números longos viram `[ip]`, `[url]`, `[e-mail]`, `[número]`. Não tente reconstruir o que foi mascarado. Use os `prompts` das sessões para descobrir *o que* era o trabalho e agrupar commits em entregas com nome de negócio (ex.: "checkout com Pix") em vez de listar hashes.

## Passo 3 — Alertas de coerência

Este é o ponto de maior valor para a diretoria. Registre em "Alertas de coerência" quando:
- houve mais de ~1h de agente em um repo sem nenhum commit;
- os prompts descrevem uma tarefa e nenhum commit/PR corresponde a ela;
- o mesmo problema aparece em vários prompts (retrabalho, erro repetido);
- há muitos commits locais sem push (risco de perda).

Descreva o fato e o dado que o sustenta, sem acusar. Se não houver nada, escreva "—".

## Passo 4 — Escrever o .md

Leia `references/template.md` e siga a estrutura. Regras:
- **Nome do dev = nome do perfil do Slack**, não o `developer.name` do JSON (vem do `user.name` do git, que costuma ser um apelido). Pegue com `claude.ai Slack:slack_read_user_profile` sem `user_id` (devolve o usuário conectado). Só se o Slack não estiver disponível use o nome do git, e diga isso em "Bloqueios e riscos". O mesmo nome vai no título, no nome do arquivo e na mensagem do Slack.
- Em português, bullets curtos, linguagem de negócio na frente e hash/PR entre parênteses.
- Tempo = `agent_active_minutes` (pausas maiores que 5 min não contam). Mostre em horas e minutos. Não invente tempo humano.
- Não copie prompts literais nem trechos que possam conter segredos (tokens, senhas, dados de clientes **ou de pacientes**: nomes, CPF, número de requisição, resultado de exame). Resuma pela tarefa técnica ("ajuste na conferência de laudos"), nunca pelo caso concreto.
- Salve como `/tmp/relatorio-{AAAA-MM-DD}-{nome-sem-acento}.md`.
- Dia sem sessões nem commits: gere o relatório mesmo assim, com "Sem atividade registrada", para a ausência ficar visível ao consolidador.

## Passo 5 — Postar no Slack

Canal privado `#relatorio-diario-dev` (ID `C0CNAQY4SRM`), pelo conector `claude.ai Slack`. Cada dev tem **uma thread só**: a primeira mensagem de relatório dele no canal é a raiz, e todo relatório seguinte entra como resposta nela, para o canal não virar uma pilha de mensagens soltas e o histórico de cada pessoa ficar junto.

**a. Achar a thread do dev**
1. Leia `~/.config/daily-dev-report/thread.json` (`{"channel_id": "...", "thread_ts": "..."}`). Se existir e o `channel_id` for `C0CNAQY4SRM`, use o `thread_ts` dele.
2. Sem o arquivo, procure no canal: pegue o `user_id` do dev com `claude.ai Slack:slack_read_user_profile` (sem `user_id`) e leia o histórico com `claude.ai Slack:slack_read_channel`, paginando, até achar a mensagem **mais antiga** desse usuário fora de thread que comece com `*{Nome}* —`. O `ts` dela é o `thread_ts`. Grave o arquivo.
3. Se não houver nenhuma, este é o primeiro relatório: envie a mensagem curta do final de `references/template.md` com `claude.ai Slack:slack_send_message` (`channel_id: C0CNAQY4SRM`, sem `thread_ts`), grave o `message_ts` da resposta como `thread_ts` no arquivo e vá direto para o item c (o relatório de hoje já abriu a thread).

**b. Postar o resumo do dia na thread**: `claude.ai Slack:slack_send_message` com `channel_id: C0CNAQY4SRM`, `thread_ts` = o da thread e a mensagem curta do template. Não use `reply_broadcast`: a ideia é não repetir no canal. Se der erro de thread inexistente (mensagem raiz apagada), apague o arquivo e volte ao item a.2.

**c. Anexar o `.md` na mesma thread**
- `claude.ai Slack:slack_get_file_upload_url` com `filename` e `content_length` = tamanho exato em bytes (`stat -c %s arquivo`);
- envie os bytes guardando a URL numa variável, sem reescrevê-la: `URL='<url>' && curl -sS -o /dev/null -w '%{http_code}' -X POST "$URL" -H 'Content-Type: text/markdown' --data-binary @arquivo.md` (espere `200`);
- `claude.ai Slack:slack_complete_file_upload` com `file_id`, `channel_id: C0CNAQY4SRM` e `thread_ts` = o da thread.
- Se o upload for bloqueado pela rede (erro 403/proxy), poste o conteúdo do `.md` como resposta na thread com `slack_send_message`. O consolidador das 8h lê do mesmo jeito.

Se as ferramentas do Slack não aparecerem, não perca o relatório: deixe o `.md` salvo e diga ao usuário o que falhou. Causas comuns: o conector não está ligado **na conta Claude ativa** (cada conta tem os seus conectores) ou a variável `ANTHROPIC_API_KEY` está definida, o que desliga os conectores do claude.ai.

## Passo 6 — Limpar e confirmar

Apague `/tmp/dev-report.json` (ele guarda trechos dos prompts do dia e não é mais necessário). Mantenha o `.md`.

Responda em bullets: onde foi postado (link da resposta na thread), totais do dia e alertas principais.
