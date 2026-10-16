# Setup — React (Vite / CRA)

## Script no index.html

**Vite** (`index.html` na raiz):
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
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

**CRA** (`public/index.html`):
```html
<script
  defer
  src="https://sua-instancia.com/script.js"
  data-website-id="%REACT_APP_UMAMI_WEBSITE_ID%"
></script>
```

> O Vite substitui `%VITE_*%` automaticamente no HTML em build time.
> CRA faz o mesmo com `%REACT_APP_*%`.

## Variáveis de ambiente

**Vite** (`.env`):
```env
VITE_UMAMI_WEBSITE_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

**CRA** (`.env`):
```env
REACT_APP_UMAMI_WEBSITE_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

> Para projetos que só usam o tracking (sem o cliente API de dashboard),
> as variáveis `UMAMI_BASE_URL`, `UMAMI_USER` e `UMAMI_PASS` não são necessárias.
