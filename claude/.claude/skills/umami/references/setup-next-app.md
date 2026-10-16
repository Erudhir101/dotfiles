# Setup — Next.js App Router

## Script no layout

Edite `app/layout.tsx` (ou `.jsx`) e adicione o componente `<Script>` do Next.js:

```tsx
import Script from 'next/script';

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-BR">
      <body>
        {children}
        <Script
          src={`${process.env.NEXT_PUBLIC_UMAMI_BASE_URL?.replace('/api', '')}/script.js`}
          data-website-id={process.env.NEXT_PUBLIC_UMAMI_WEBSITE_ID}
          strategy="afterInteractive"
        />
      </body>
    </html>
  );
}
```

> Se o usuário preferir uma URL fixa para o script (comum quando o Umami é self-hosted),
> use `src="https://sua-instancia.com/script.js"` diretamente.

## Variáveis de ambiente

```env
NEXT_PUBLIC_UMAMI_WEBSITE_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
UMAMI_BASE_URL=https://sua-instancia-umami.com/api
UMAMI_USER=admin
UMAMI_PASS=sua-senha
```

`NEXT_PUBLIC_` é obrigatório para que o Website ID fique disponível no client-side.
As demais variáveis (`UMAMI_BASE_URL`, `UMAMI_USER`, `UMAMI_PASS`) ficam apenas no servidor
e são usadas pelo cliente de API (`umami.ts`) se o projeto tiver o dashboard integrado.
