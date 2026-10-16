# Setup — Next.js Pages Router

## Script no _document

Edite (ou crie) `pages/_document.tsx`:

```tsx
import { Html, Head, Main, NextScript } from 'next/document';

export default function Document() {
  return (
    <Html lang="pt-BR">
      <Head>
        <script
          defer
          src="https://sua-instancia.com/script.js"
          data-website-id={process.env.NEXT_PUBLIC_UMAMI_WEBSITE_ID}
        />
      </Head>
      <body>
        <Main />
        <NextScript />
      </body>
    </Html>
  );
}
```

> No Pages Router, o componente `next/script` também funciona — pode ser adicionado
> em `pages/_app.tsx` com `strategy="afterInteractive"` se preferir.

## Variáveis de ambiente

```env
NEXT_PUBLIC_UMAMI_WEBSITE_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
UMAMI_BASE_URL=https://sua-instancia-umami.com/api
UMAMI_USER=admin
UMAMI_PASS=sua-senha
```
