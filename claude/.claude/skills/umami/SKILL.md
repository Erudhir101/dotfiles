---
name: umami
description: >
  Integra e configura o Umami Analytics em qualquer projeto (Next.js App Router, Pages Router, React/Vite, Vue).
  Use esta skill sempre que o usuário mencionar Umami, quiser adicionar analytics, rastrear eventos, instrumentar
  cliques/formulários/interações, ou perguntar como adicionar tracking a um projeto.
  A skill cobre: instalação do script, criação do .env, declaração TypeScript e instrumentação de código com
  window.umami.track() seguindo a convenção objeto_ação do usuário.
---

## O que esta skill faz

1. **Setup** — adiciona o script do Umami ao projeto e cria o `.env` com as variáveis necessárias
2. **Instrumentação** — insere `window.umami.track()` nos pontos que o usuário indicar
3. **TypeScript** — adiciona a declaração de tipo para `window.umami` quando o projeto usa TS

---

## Passo 1 — Detectar o framework

Antes de qualquer coisa, identifique o framework pelo `package.json` ou pela estrutura de arquivos:

| Sinal | Framework |
|---|---|
| `"next"` em dependencies + pasta `app/` | Next.js App Router |
| `"next"` em dependencies + pasta `pages/` | Next.js Pages Router |
| `"vite"` ou `"react-scripts"` (sem next) | React puro |
| `"vue"` em dependencies | Vue |

Consulte `references/setup-<framework>.md` para as instruções específicas de instalação.

- Next.js App Router → `references/setup-next-app.md`
- Next.js Pages Router → `references/setup-next-pages.md`
- React (Vite / CRA) → `references/setup-react.md`
- Vue → `references/setup-vue.md`

---

## Passo 2 — Criar o .env

Sempre crie ou atualize o `.env` (e `.env.example` se existir) com as variáveis do Umami.
O nome da variável do Website ID muda por framework — veja a referência correta.

Template base:
```env
# Umami Analytics
<WEBSITE_ID_VAR>=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
UMAMI_BASE_URL=https://sua-instancia-umami.com/api
UMAMI_USER=admin
UMAMI_PASS=sua-senha
```

Variável do Website ID por framework:
- Next.js → `NEXT_PUBLIC_UMAMI_WEBSITE_ID`
- Vite (React ou Vue) → `VITE_UMAMI_WEBSITE_ID`
- CRA → `REACT_APP_UMAMI_WEBSITE_ID`

Avise o usuário para preencher os valores reais após a criação do arquivo.

---

## Passo 3 — Declaração TypeScript (se o projeto usar TS)

Se o projeto tiver `tsconfig.json`, crie ou adicione ao arquivo de tipos adequado
(`env.d.ts`, `src/types/global.d.ts`, `src/vite-env.d.ts`, etc.):

```ts
interface Window {
  umami?: {
    track(event: string, data?: Record<string, unknown>): void;
  };
}
```

Isso evita erros de tipo ao chamar `window.umami?.track()`.

---

## Passo 4 — Instrumentar eventos

Quando o usuário mostrar código e indicar o que quer rastrear, adicione as chamadas
`window.umami?.track()` nos pontos corretos.

### Convenção de nomenclatura: `objeto_ação`

O padrão do usuário é **substantivo + verbo em snake_case**.

```
button_click      form_submit       modal_open
modal_close       link_click        menu_toggle
video_play        video_pause       search_start
checkout_start    checkout_complete signup_start
signup_complete   file_upload       tab_change
```

**Regra prática:**
- Primeiro o *objeto* (o quê): `button`, `form`, `modal`, `link`, `menu`
- Depois a *ação* (o que aconteceu): `click`, `submit`, `open`, `close`, `toggle`
- Snake_case, tudo em minúsculas, sem espaços

### Como instrumentar

**Elemento simples (React/Vue):**
```tsx
<button onClick={() => window.umami?.track('button_click', { label: 'assinar' })}>
  Assinar
</button>
```

**Form submit:**
```tsx
const handleSubmit = (e: React.FormEvent) => {
  e.preventDefault();
  window.umami?.track('form_submit', { form: 'contato' });
  // restante da lógica...
};
```

**Evento programático (sem elemento direto):**
```ts
// Após uma ação assíncrona completar
await criarConta(dados);
window.umami?.track('signup_complete', { plano: 'gratuito' });
```

**Propriedades extras (data):** use o segundo argumento para contexto útil.
Evite dados sensíveis (emails, senhas, CPF). Prefira categorias, IDs internos, labels.

### Onde colocar

- Em event handlers (`onClick`, `onSubmit`, `onChange`) — logo no início, antes da lógica
- Em hooks depois de ações assíncronas concluídas (`useEffect` pós-fetch, callbacks)
- Nunca dentro de loops que disparam muitas vezes por segundo

---

## Checklist de entrega

Após configurar, confirme ao usuário:

- [ ] Script do Umami adicionado ao layout/HTML
- [ ] `.env` criado com as variáveis (lembrar de preencher os valores reais)
- [ ] Declaração `Window.umami` adicionada (se TS)
- [ ] Eventos instrumentados nos pontos indicados
- [ ] Nenhum dado sensível passado como propriedade de evento
