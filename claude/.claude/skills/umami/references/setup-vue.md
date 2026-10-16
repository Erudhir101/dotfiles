# Setup — Vue (Vite)

## Script no index.html

`index.html` na raiz do projeto:

```html
<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <!-- ... demais tags ... -->
    <script
      defer
      src="https://sua-instancia.com/script.js"
      data-website-id="%VITE_UMAMI_WEBSITE_ID%"
    ></script>
  </head>
  <body>
    <div id="app"></div>
    <script type="module" src="/src/main.ts"></script>
  </body>
</html>
```

## Variáveis de ambiente

`.env`:
```env
VITE_UMAMI_WEBSITE_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

## Declaração TypeScript em Vue

Se o projeto usa TypeScript, adicione ao `src/env.d.ts` (ou crie o arquivo):

```ts
/// <reference types="vite/client" />

interface Window {
  umami?: {
    track(event: string, data?: Record<string, unknown>): void;
  };
}

interface ImportMetaEnv {
  readonly VITE_UMAMI_WEBSITE_ID: string;
}
```

## Uso em componentes Vue

```vue
<script setup lang="ts">
function handleClick() {
  window.umami?.track('button_click', { label: 'cta-principal' });
}
</script>

<template>
  <button @click="handleClick">Começar</button>
</template>
```
