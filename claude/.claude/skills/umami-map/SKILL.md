---
name: umami-map
description: >
  Varre o projeto e mapeia todos os eventos e payloads enviados ao Umami Analytics, gerando (ou atualizando)
  um arquivo `umami.md` estruturado para ser consumido por outra IA para gerar insights.
  Use esta skill quando o usuário quiser mapear eventos do Umami, documentar o que é rastreado, gerar
  um inventário de tracking, ou mencionar "umami.md", "mapear eventos", "mapa de analytics",
  "quais eventos o projeto envia", "documentar tracking", "insights de analytics".
  Acione também quando o usuário disser "gerar umami.md", "atualizar umami.md", ou pedir uma auditoria
  de eventos de analytics.
---

# Skill: Umami Map

Gera ou atualiza o arquivo `umami.md` na raiz do projeto com um inventário completo de todos os
eventos rastreados via Umami Analytics. O objetivo é fornecer contexto suficiente para que outra IA
possa analisar os dados de analytics e gerar insights acionáveis.

---

## Fase 1 — Descoberta do setup

Antes de buscar eventos, identifique como o Umami está configurado no projeto:

### 1.1 Localizar o script e o website ID

Procure em arquivos de layout/entry point:
- Next.js App Router: `app/layout.tsx`
- Next.js Pages Router: `pages/_document.tsx` ou `pages/_app.tsx`
- React/Vite: `index.html` ou `src/main.tsx`
- Vue: `index.html` ou `src/main.ts`

Extraia:
- `src` do script (URL da instância Umami)
- `data-website-id` (ID do website no Umami)

### 1.2 Identificar o padrão de tracking usado

Verifique se o projeto usa:
- `window.umami?.track()` diretamente
- Um hook customizado (ex: `useTrack`, `useUmami`, `useAnalytics`)
- Um wrapper utilitário

Leia os arquivos:
- `lib/useTrack.ts` / `hooks/useTrack.ts` / qualquer arquivo com "track" no nome
- `lib/umami.d.ts` / `types/umami.d.ts` / arquivos de declaração de tipos para `window.umami`

---

## Fase 2 — Varredura de eventos

Busque **todas** as chamadas de tracking no projeto:

### 2.1 Padrões a buscar (regex/grep)

```
window\.umami
useTrack
umami\.track
track\(
```

Exclua das buscas:
- `node_modules/`
- `.next/`
- `dist/`
- `build/`
- `*.d.ts` (exceto se contiver exemplos)
- `*.test.*` / `*.spec.*`

### 2.2 Para cada chamada encontrada, extraia:

| Campo | O que coletar |
|---|---|
| **evento** | String literal do nome (ex: `"csv_upload"`) |
| **payload** | Objeto de dados: chaves, tipos, valores possíveis |
| **arquivo** | Caminho relativo à raiz do projeto |
| **linha** | Número da linha |
| **contexto** | Qual função/componente/handler dispara o evento |
| **trigger** | O que causa o evento (clique, submit, navegação, etc.) |

### 2.3 Eventos dinâmicos

Se o nome do evento for uma variável (não string literal), marque como `[dynamic]` e documente
o conjunto de valores possíveis se for possível inferir (ex: via enum, array, ou ternário próximo).

---

## Fase 3 — Análise e síntese

Com todos os eventos coletados, analise:

### 3.1 Agrupamento por área funcional

Agrupe eventos pelo contexto de negócio, não pelo arquivo. Exemplos de grupos comuns:

- **Data Management** — upload, export, reset de dados
- **Filter Management** — criação, aplicação, exclusão de filtros
- **Navigation** — mudança de tabs, páginas, semanas
- **User Actions** — ações explícitas do usuário (salvar, deletar, confirmar)
- **Messaging** — envio de mensagens, notificações
- **Authentication** — login, logout, sessão (se existir)

### 3.2 Jornadas do usuário

Identifique sequências de eventos que representam um fluxo completo:

```
Exemplo de jornada "Upload e Export":
csv_upload → filter_applied → csv_exported
```

Liste pelo menos 3-5 jornadas principais com base nos eventos encontrados.

### 3.3 Lacunas de rastreamento

Identifique eventos que **provavelmente deveriam existir** mas estão ausentes:
- Se há `_created` mas não `_updated` para o mesmo recurso
- Se há `_opened` mas não `_closed` para modais/drawers
- Se há início de um fluxo mas não conclusão (ex: `checkout_start` sem `checkout_complete`)
- Se há ações destrutivas sem confirmação rastreada

### 3.4 Perguntas para insights

Liste perguntas concretas que uma IA analítica pode responder com os dados coletados:

```
Exemplos:
- "Qual é a taxa de conversão de upload → export?"
- "Quantos usuários criam filtros vs. apenas aplicam?"
- "Qual tab do editor de filtros é mais acessada?"
```

---

## Fase 4 — Geração do `umami.md`

Gere o arquivo `umami.md` na **raiz do projeto** com a seguinte estrutura:

```markdown
# Umami Analytics Map — [Nome do Projeto]

> Gerado em: [data de hoje]
> Propósito: Inventário de eventos e payloads para análise e geração de insights por IA.

## Setup

| Campo            | Valor                          |
|------------------|--------------------------------|
| Instância Umami  | [URL da instância]             |
| Website ID       | [data-website-id]              |
| Hook de tracking | [useTrack / window.umami etc.] |
| Arquivos de tipo | [lib/umami.d.ts etc.]          |

---

## Mapa de Eventos

### [Nome da Área Funcional 1]

> [Breve descrição do que essa área representa no produto]

| Evento | Payload | Arquivo | Linha | Trigger |
|--------|---------|---------|-------|---------|
| `evento_nome` | `{ chave: tipo }` | `app/page.tsx` | L123 | Clique em "Aplicar" |

### [Nome da Área Funcional 2]
...

---

## Payloads Detalhados

### `evento_nome`

| Propriedade | Tipo     | Valores Possíveis | Descrição                        |
|-------------|----------|-------------------|----------------------------------|
| `rows`      | `number` | inteiro positivo  | Número de linhas no arquivo CSV  |
| `merged`    | `number` | inteiro ≥ 0       | Linhas mescladas por deduplicação|

...repita para cada evento com payload não-trivial...

---

## Jornadas do Usuário

### [Nome da Jornada]
> [Descrição do fluxo]

```
[evento_1] → [evento_2] → [evento_3]
```

**Métricas possíveis:**
- Taxa de conversão entre etapas
- Tempo médio entre eventos (se timestamps disponíveis)

...

---

## Lacunas de Rastreamento

| Evento Ausente (sugerido)     | Justificativa                                                  |
|-------------------------------|----------------------------------------------------------------|
| `filter_updated`              | Existe `filter_created` e `filter_deleted`, mas não atualização|
| `modal_closed`                | Existe abertura de modal mas não fechamento                    |

---

## Perguntas para Insights

Lista de perguntas que podem ser respondidas com os dados de analytics disponíveis:

1. [Pergunta concreta com base nos eventos reais]
2. [Pergunta concreta com base nos eventos reais]
...
```

---

## Regras de geração

### Idioma
- O `umami.md` **sempre em inglês** — garante compatibilidade máxima com IAs externas de análise.
- Nomes de eventos, propriedades e valores: exatamente como aparecem no código (não traduzir).

### Atualização vs. criação
- Se `umami.md` já existe: **regenere completamente** — não faça merge parcial para evitar dados desatualizados.
- Preserve a data de geração atualizada no cabeçalho.

### Precisão
- Nunca invente eventos ou propriedades que não foram encontrados no código.
- Se um valor de propriedade for dinâmico/incerto, documente como `dynamic` com nota explicativa.
- Se uma chamada de tracking estiver comentada (`// track(...)`), ignore-a.

### Completude
- Inclua **todos** os eventos encontrados, mesmo que pareçam triviais.
- Inclua eventos em código de teste/demo apenas se claramente usados em produção.

---

## Exemplo canônico

O projeto `csv-filter` serve como exemplo de referência desta skill.
Seus 13 eventos foram mapeados com esta skill e estão documentados em `umami.md` na raiz do projeto.

Eventos de referência:
- `csv_upload` `{ rows, merged, skipped }` — app/page.tsx
- `filter_applied` `{ conditions }` — app/page.tsx
- `filter_cleared` — app/page.tsx
- `filter_created` `{ name }` — app/page.tsx
- `filter_deleted` — app/page.tsx
- `reset_all` — app/page.tsx
- `csv_exported` `{ rows }` — app/page.tsx
- `filter_saved` `{ name }` — app/filters/[id]/FilterPageClient.tsx
- `csv_exported` `{ rows, filter_name }` — app/filters/[id]/FilterPageClient.tsx
- `filter_tab_changed` `{ tab }` — app/filters/[id]/FilterPageClient.tsx
- `schedule_saved` `{ week }` — app/semanas/SemanaClient.tsx
- `week_navigated` `{ direction, week }` — app/semanas/SemanaClient.tsx
- `whatsapp_message_sent` `{ count }` — app/whatsapp/page.tsx
