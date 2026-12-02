# Modelo do relatório (.md)

Use exatamente esta estrutura. Seções sem conteúdo ficam com "—" (não remova), para o agente consolidador das 8h conseguir ler os 45 relatórios de forma uniforme.

```
# Relatório diário — {Nome do dev} — {DD/MM/AAAA}
Janela: {início} → {fim} (America/Sao_Paulo)

## Resumo
- {1 a 3 bullets: o que foi o foco do dia, em linguagem de negócio}
- Tempo de agentes: {X h Ymin} ativos em {N} sessões | Commits: {N} | Em produção: {N}

## Entregue (em produção)
- [{repo}] {o que foi entregue e por quê importa} — PR #{n} / commit {sha}

## Em andamento (enviado, ainda sem merge)
- [{repo}] {o que} — PR #{n} ({aberto/draft}) — falta: {revisão / CI / merge}

## Bloqueios e riscos
- {desafio, erro recorrente, retrabalho, dependência} — ou "—"

## Tempo por repositório
| Repo | Sessões | Tempo ativo | Commits | Status |
|------|---------|-------------|---------|--------|
```

## Mensagem curta do Slack (acompanha o .md)

```
*{Nome}* — {DD/MM} | ⏱ {X h Ymin} de agentes | ✅ {n} entregue(s) | 🔧 {n} em andamento
• Foco: {uma linha}
• Atenção: {bloqueio mais importante, ou "nada crítico"}
```
