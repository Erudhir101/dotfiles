---
name: flowlab-identity
description: Guia de identidade visual Flow LAB para projetos React + Tailwind CSS. Use quando o usuário criar componentes, páginas, ou estilizar elementos em projetos Flow LAB, ou pedir para seguir a identidade visual do projeto, ou mencionar "Flow LAB", "guia de identidade", "padrão visual", "componente no padrão do projeto", "identidade visual".
---

# Skill: flowlab-identity

Aplica o sistema de design **Flow LAB** em componentes React + Tailwind CSS. Sempre que criar ou modificar UI em projetos Flow LAB, siga rigorosamente este guia.

---

## Paleta de Cores

### Primárias
| Classe | Hex | Uso |
|--------|-----|-----|
| `blue-900` | `#1e3a8a` | Texto principal, gradientes de destaque |
| `blue-700` | `#1d4ed8` | Gradientes, hovers |
| `blue-600` | `#2563eb` | Links, bordas ativas |
| `blue-500` | `#3b82f6` | Botões primários, navegação ativa |
| `indigo-800` | `#3730a3` | Gradientes secundários |
| `indigo-500` | `#6366f1` | Acentos |

### Fundos
| Classe | Uso |
|--------|-----|
| `slate-50` | Background de página |
| `blue-50` | Background de destaque sutil |
| `indigo-50` | Background de cards destacados |
| `gray-50` | Background de seções |
| `white` | Cards e modais |

### Estados
| Estado | Classes |
|--------|---------|
| Sucesso | `green-50`, `green-100`, `green-500`, `green-600`, `green-800` |
| Erro | `red-50`, `red-100`, `red-500`, `red-600`, `red-800` |
| Alerta | `yellow-50`, `yellow-100`, `yellow-500`, `yellow-600`, `yellow-800` |
| Info | `blue-50`, `blue-100`, `blue-500`, `blue-600`, `blue-800` |
| Neutro | `gray-400`, `gray-500`, `gray-600`, `gray-700`, `gray-800` |

### Gradientes Prontos
```css
/* Background de página/auth */
bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50

/* Botão primário */
bg-gradient-to-r from-blue-900 via-blue-700 to-indigo-800

/* Texto logo/título */
bg-gradient-to-r from-blue-900 via-blue-700 to-indigo-800 bg-clip-text text-transparent

/* Header sidebar */
bg-gradient-to-r from-blue-50 via-indigo-50 to-purple-50

/* Navegação ativa */
bg-gradient-to-r from-blue-500 to-blue-600

/* Danger */
bg-gradient-to-r from-red-600 to-red-700

/* Logout */
bg-gradient-to-r from-red-500 to-rose-500
```

---

## Tipografia

| Elemento | Classes |
|----------|---------|
| Título Principal (H1) | `text-3xl font-bold` |
| Título Secundário (H2) | `text-lg font-semibold text-gray-800` |
| Subtítulo | `text-sm font-semibold text-gray-700` |
| Texto Corpo | `text-sm text-gray-600` |
| Texto Secundário | `text-xs text-gray-500` |
| Labels | `text-sm font-medium text-slate-700` |
| Badges | `text-xs font-medium` |

**Título com gradiente:**
```jsx
<h1 className="text-3xl font-bold">
  <span className="bg-gradient-to-r from-blue-900 via-blue-700 to-indigo-800 bg-clip-text text-transparent">
    Flow LAB
  </span>
</h1>
```

---

## Border Radius (Regra Geral)

| Elemento | Classe |
|----------|--------|
| Cards | `rounded-2xl` |
| Modais | `rounded-2xl` ou `rounded-3xl` |
| Botões | `rounded-xl` |
| Inputs | `rounded-xl` |
| Badges | `rounded-full` |
| Ícones/Avatares | `rounded-xl` ou `rounded-full` |

---

## Componentes UI

### Botões

#### Primário
```jsx
<button className="px-4 py-2.5 bg-gradient-to-r from-blue-500 to-blue-600
  text-white font-medium rounded-xl shadow-md shadow-blue-500/25
  hover:from-blue-600 hover:to-blue-700 hover:shadow-lg hover:shadow-blue-500/30
  transition-all duration-200">
  Ação Principal
</button>
```

#### Secundário
```jsx
<button className="px-5 py-2.5 text-gray-700 bg-white border border-gray-200
  rounded-xl hover:bg-gray-50 hover:border-gray-300
  transition-all duration-200 font-medium">
  Cancelar
</button>
```

#### Perigo
```jsx
<button className="px-5 py-2.5 rounded-xl transition-all duration-200 font-medium
  bg-gradient-to-r from-red-600 to-red-700 hover:from-red-700 hover:to-red-800
  text-white shadow-lg shadow-red-500/25 hover-lift">
  Excluir
</button>
```

#### Com Shimmer Effect
```jsx
<button className="relative overflow-hidden group">
  <div className="absolute inset-0 bg-gradient-to-r from-blue-900 via-blue-700 to-indigo-800
    transition-all duration-300 group-hover:scale-105"></div>
  <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-500
    bg-[linear-gradient(45deg,transparent_25%,rgba(255,255,255,0.15)_50%,transparent_75%)]
    bg-[length:250%_250%] animate-shimmer"></div>
  <span className="relative z-10 flex items-center text-white px-5 py-2.5">Enviar</span>
</button>
```

### Inputs

#### Input Padrão
```jsx
<input className="w-full px-4 py-3 border border-slate-200 rounded-xl
  focus:ring-2 focus:ring-blue-500/30 focus:border-blue-500
  transition-all duration-200 hover:border-slate-300
  bg-white/70 backdrop-blur-sm text-slate-800 placeholder:text-slate-400
  dark:bg-gray-800/80 dark:border-gray-700 dark:text-gray-100 dark:placeholder:text-gray-500" />
```

#### Select
```jsx
<select className="w-full px-4 py-3 border border-slate-200 rounded-xl
  focus:ring-2 focus:ring-blue-500/30 focus:border-blue-500
  transition-all duration-200 hover:border-slate-300
  bg-white/70 backdrop-blur-sm text-slate-800 cursor-pointer
  dark:bg-gray-800/80 dark:border-gray-700 dark:text-gray-100">
```

### Cards

#### Básico
```jsx
<div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6
  dark:bg-gray-800 dark:border-gray-700">
  {/* Conteúdo */}
</div>
```

#### Interativo
```jsx
<div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6
  card-interactive hover:shadow-lg
  dark:bg-gray-800 dark:border-gray-700">
  {/* Conteúdo */}
</div>
```

#### Glassmorphism
```jsx
<div className="bg-white/80 backdrop-blur-2xl rounded-3xl shadow-2xl
  shadow-slate-900/10 p-8 border border-slate-200/50">
  {/* Conteúdo */}
</div>
```

### Badges de Status
```jsx
{/* Ativo */}
<span className="px-2 py-1 text-xs font-medium bg-green-100 text-green-800 rounded-full">Ativo</span>

{/* Estoque Baixo */}
<span className="px-2 py-1 text-xs font-medium bg-orange-100 text-orange-800 rounded-full">Estoque Baixo</span>

{/* Vencido / Erro */}
<span className="px-2 py-1 text-xs font-medium bg-red-100 text-red-800 rounded-full">Vencido</span>

{/* Aviso */}
<span className="px-2 py-1 text-xs font-medium bg-yellow-100 text-yellow-800 rounded-full">Atenção</span>
```

### Modal
```jsx
{/* Overlay */}
<div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center
  p-4 z-50 animate-fade-in">

  {/* Container */}
  <div className="bg-white rounded-2xl shadow-2xl max-w-md w-full animate-scale-in
    dark:bg-gray-800">

    {/* Header */}
    <div className="px-6 py-5 border-b border-gray-100 dark:border-gray-700 flex items-center justify-between">
      <h2 className="text-lg font-semibold text-gray-800 dark:text-gray-100">Título</h2>
      <button className="text-gray-400 hover:text-gray-600 hover:bg-gray-100
        dark:hover:bg-gray-700 p-1.5 rounded-full transition-all duration-200 hover:rotate-90">
        <X className="w-5 h-5" />
      </button>
    </div>

    {/* Corpo */}
    <div className="px-6 py-5">
      {/* Conteúdo */}
    </div>

    {/* Footer */}
    <div className="px-6 py-4 bg-gray-50 dark:bg-gray-900/50 rounded-b-2xl flex justify-end space-x-3">
      {/* Botões */}
    </div>
  </div>
</div>
```

### Notificações
```jsx
<div className="fixed top-4 right-4 z-50 animate-slide-in-right">
  <div className="max-w-md w-full border rounded-xl shadow-lg p-4 backdrop-blur-sm
    bg-green-50 border-green-300 text-green-800 shadow-green-100">
    {/* Conteúdo */}
  </div>
</div>
```

### Sidebar — Itens de Navegação

#### Ativo
```jsx
<Link className="flex items-center px-3 py-2.5 text-sm font-medium rounded-xl
  bg-gradient-to-r from-blue-500 to-blue-600 text-white
  shadow-md shadow-blue-500/25">
  <Icon className="mr-3 h-5 w-5" />
  Nome do Item
</Link>
```

#### Inativo
```jsx
<Link className="flex items-center px-3 py-2.5 text-sm font-medium rounded-xl
  text-gray-600 hover:bg-gray-100 hover:text-gray-900
  dark:text-gray-300 dark:hover:bg-gray-700 dark:hover:text-gray-100
  transition-all duration-200">
  <Icon className="mr-3 h-5 w-5" />
  Nome do Item
</Link>
```

### Tabela
```jsx
<table className="min-w-full divide-y divide-gray-200 dark:divide-gray-700">
  <thead className="bg-gray-50 dark:bg-gray-900/50">
    <tr>
      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase">
        Coluna
      </th>
    </tr>
  </thead>
  <tbody className="bg-white dark:bg-gray-800 divide-y divide-gray-200 dark:divide-gray-700">
    <tr className="hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors">
      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 dark:text-gray-100">
        Valor
      </td>
    </tr>
  </tbody>
</table>
```

---

## Dark Mode

O projeto usa `darkMode: 'class'` no Tailwind. A classe `.dark` é gerenciada pelo `ThemeProvider` no `<html>`.

### Paleta Dark Mode

| Contexto | Light | Dark |
|----------|-------|------|
| Background de página | `bg-slate-50` / `bg-gray-50` | `dark:bg-gray-900` |
| Cards / Painéis | `bg-white` | `dark:bg-gray-800` |
| Cards secundários | `bg-gray-50` | `dark:bg-gray-900/50` |
| Bordas | `border-gray-100` / `border-gray-200` | `dark:border-gray-700` |
| Texto principal | `text-gray-900` | `dark:text-gray-100` |
| Texto secundário | `text-gray-600` | `dark:text-gray-300` |
| Texto terciário | `text-gray-500` | `dark:text-gray-400` |
| Input background | `bg-white/70` | `dark:bg-gray-800/80` |
| Input border | `border-slate-200` | `dark:border-gray-700` |
| Hover de item | `hover:bg-gray-100` | `dark:hover:bg-gray-700` |

### ThemeProvider
```tsx
// hooks/useTheme.tsx
import { ThemeProvider, useTheme } from '../hooks/useTheme';

<ThemeProvider>
  <App />
</ThemeProvider>

const { isDark, toggleTheme, theme, themePreference, setTheme } = useTheme();
// themePreference: 'light' | 'dark' | 'system'
// theme: 'light' | 'dark' (resolvido)
// localStorage key: 'flowlab-theme-preference'
```

### ThemeToggle
```tsx
<button
  onClick={toggleTheme}
  className="relative p-2 rounded-xl transition-all duration-300
    hover:bg-gray-100 dark:hover:bg-gray-700
    focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2
    dark:focus-visible:ring-offset-gray-800"
>
  <Sun className={`absolute inset-0 w-5 h-5 text-amber-500 transition-all duration-300
    ${isDark ? 'rotate-90 scale-0 opacity-0' : 'rotate-0 scale-100 opacity-100'}`} />
  <Moon className={`absolute inset-0 w-5 h-5 text-blue-400 transition-all duration-300
    ${isDark ? 'rotate-0 scale-100 opacity-100' : '-rotate-90 scale-0 opacity-0'}`} />
</button>
```

### Orbs com Dark Mode
```jsx
<div className="absolute top-1/4 -left-20 w-96 h-96
  bg-gradient-to-r from-blue-200/50 to-cyan-200/50
  dark:from-blue-500/20 dark:to-cyan-500/20
  rounded-full blur-3xl animate-blob" />
```

---

## Framer Motion

```bash
npm install framer-motion
```

### Drawer (Slide-in lateral)
```tsx
import { motion, AnimatePresence } from 'framer-motion';

<AnimatePresence>
  {isOpen && (
    <>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 bg-black/50 backdrop-blur-sm z-40"
        onClick={onClose}
      />
      <motion.div
        initial={{ x: '100%' }}
        animate={{ x: 0 }}
        exit={{ x: '100%' }}
        transition={{ type: 'spring', damping: 30, stiffness: 300 }}
        className="fixed top-0 right-0 h-full w-[760px] max-w-full
          bg-white dark:bg-gray-900 shadow-2xl z-50 flex flex-col"
      >
        {/* conteúdo */}
      </motion.div>
    </>
  )}
</AnimatePresence>
```

### Dropdown com Motion
```tsx
<AnimatePresence>
  {isOpen && (
    <motion.div
      initial={{ opacity: 0, y: -6, scale: 0.97 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      exit={{ opacity: 0, y: -6, scale: 0.97 }}
      transition={{ duration: 0.13, ease: 'easeOut' }}
      className="absolute top-[calc(100%+4px)] left-0 w-full min-w-max z-[100]
                 bg-white dark:bg-slate-800
                 border border-slate-200 dark:border-slate-700
                 rounded-xl shadow-xl py-1"
    >
      {/* opções */}
    </motion.div>
  )}
</AnimatePresence>
```

### Rotação de Ícone
```tsx
<motion.div
  animate={{ rotate: isOpen ? 180 : 0 }}
  transition={{ duration: 0.2 }}
>
  <ChevronDown className="w-4 h-4" />
</motion.div>
```

### Transição de Formulário (login/cadastro)
```tsx
const variants = {
  enter: (dir: number) => ({ x: dir > 0 ? 40 : -40, opacity: 0 }),
  center: { x: 0, opacity: 1 },
  exit:  (dir: number) => ({ x: dir > 0 ? -40 : 40, opacity: 0 }),
};

<AnimatePresence mode="wait" custom={slideDirection}>
  <motion.div
    key={mode}
    custom={slideDirection}
    variants={variants}
    initial="enter"
    animate="center"
    exit="exit"
    transition={{ duration: 0.2, ease: 'easeInOut' }}
  >
    {/* formulário */}
  </motion.div>
</AnimatePresence>
```

### Reorder (drag-and-drop)
```tsx
import { Reorder } from 'framer-motion';

<Reorder.Group axis="y" values={items} onReorder={setItems}>
  {items.map((item) => (
    <Reorder.Item key={item.id} value={item}>
      {/* conteúdo */}
    </Reorder.Item>
  ))}
</Reorder.Group>
```

---

## Componentes Avançados

### Drawer com Resize
```tsx
<div className="fixed top-0 right-0 h-full z-50 flex">
  {/* Handle de resize */}
  <div
    onMouseDown={handleResizeMouseDown}
    className="w-1 h-full cursor-col-resize hover:bg-blue-400/50 transition-colors flex-shrink-0"
  />
  <div
    className="flex flex-col h-full bg-white dark:bg-gray-900 shadow-2xl overflow-hidden"
    style={{ width: drawerWidth }}
  >
    <div className="flex items-center justify-between p-5 border-b border-gray-100 dark:border-gray-800">
      <h2 className="font-semibold text-gray-900 dark:text-gray-100">Título</h2>
      <button onClick={onClose} className="p-2 rounded-xl hover:bg-gray-100 dark:hover:bg-gray-700">
        <X className="w-5 h-5" />
      </button>
    </div>
    <div className="flex-1 overflow-y-auto p-6 space-y-6">
      {/* conteúdo */}
    </div>
  </div>
</div>
```

### EditableField (edição in-place)
```tsx
<EditableField
  value={task.title}
  onSave={(val) => saveField('title', val)}
  placeholder="Sem título"
  displayClassName="text-lg font-semibold text-gray-900 dark:text-gray-100"
/>

<EditableField
  value={task.description}
  onSave={(val) => saveField('description', val)}
  multiline
  placeholder="Sem descrição"
/>
```

Input em modo edição:
```
bg-gray-50/80 dark:bg-gray-800/80 border border-violet-400 dark:border-violet-500
rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-violet-500/30
```

### AttributeRow (linha label/valor)
```tsx
<AttributeRow label="Prioridade">
  <CustomDropdown value={task.priority} options={priorityOptions} onChange={...} />
</AttributeRow>
```

```jsx
<div className="relative flex items-start gap-3 py-3 border-b border-slate-200/60 dark:border-slate-700/40 last:border-0">
  <span className="text-[11px] font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider w-1/3 min-w-[90px] flex-shrink-0 pt-1">
    {label}
  </span>
  <div className="flex-1 min-w-0">{children}</div>
</div>
```

### CustomDropdown (select premium)
```tsx
<CustomDropdown
  value={selectedValue}
  options={[
    { value: 'alta',  label: 'Alta',  icon: AlertTriangle, color: 'text-red-500',    dot: 'bg-red-400' },
    { value: 'media', label: 'Média', icon: Clock,         color: 'text-yellow-500', dot: 'bg-yellow-400' },
    { value: 'baixa', label: 'Baixa', icon: ArrowDown,     color: 'text-green-500',  dot: 'bg-green-400' },
  ]}
  onChange={setValue}
  placeholder="Selecionar..."
/>
```

Estilos chave:
```jsx
// Trigger
"w-full flex items-center justify-between gap-2
 bg-white/60 dark:bg-slate-800/60
 border border-slate-200 dark:border-slate-700
 hover:border-violet-400 dark:hover:border-violet-500
 rounded-xl px-3 py-2 text-sm"

// Opção selecionada
"bg-violet-50 dark:bg-violet-900/30 text-violet-700 dark:text-violet-300"

// Opção hover
"hover:bg-slate-50 dark:hover:bg-slate-700/50"
```

### Badge Pulse (notificações)
```jsx
<div className="relative">
  <Bell className="w-5 h-5" />
  <span className="absolute -top-1 -right-1 w-4 h-4 text-xs
    bg-red-500 text-white rounded-full flex items-center justify-center
    badge-pulse">
    {count}
  </span>
</div>
```

### Skeleton Avançado
```tsx
import {
  SkeletonCard,
  SkeletonListItem,
  SkeletonTableRow,
  SkeletonFilters,
  RequestManagementSkeleton,
} from '../components/PageLoadingSkeleton';

{isLoading ? <RequestManagementSkeleton /> : <RequestList data={data} />}
```

```jsx
<div className="bg-white dark:bg-gray-800 rounded-xl p-4
  border border-gray-100 dark:border-gray-700 shadow-sm animate-pulse">
  <div className="w-11 h-11 bg-gray-200 dark:bg-gray-700 rounded-xl" />
  <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-24" />
</div>
```

### Tooltip de Sidebar (collapsed)
```jsx
<div className="relative group/tip">
  <Link href="..."><Icon className="w-5 h-5" /></Link>
  <div className="absolute left-full top-1/2 -translate-y-1/2 ml-3
    px-3 py-1.5 bg-gray-900 dark:bg-gray-700 text-white text-xs font-medium
    rounded-lg shadow-lg opacity-0 group-hover/tip:opacity-100
    pointer-events-none transition-opacity duration-200 whitespace-nowrap z-[60]">
    {label}
    <div className="absolute right-full top-1/2 -translate-y-1/2
      border-4 border-transparent border-r-gray-900 dark:border-r-gray-700" />
  </div>
</div>
```

---

## Animações e Transições

### Classes Customizadas (requerem setup no `index.css`)
| Classe | Uso |
|--------|-----|
| `animate-fade-in` | Entrada padrão de elementos |
| `animate-fade-in-up` | Cards/listas com stagger |
| `animate-fade-in-down` | Dropdowns |
| `animate-scale-in` | Modais |
| `animate-slide-in-right` | Notificações |
| `animate-slide-in-left` | Painéis laterais |
| `animate-slide-up` | Bottom sheets |
| `animate-bounce-in` | Elementos de destaque |
| `animate-pulse-soft` | Indicadores de status |
| `animate-shimmer` | Loading/skeleton |
| `animate-blob` | Orbs decorativos de fundo |
| `animate-spin-slow` | Bordas rotativas (logo) |
| `animate-shake` | Feedback de erro em formulários |

### Stagger (para listas)
```jsx
<div className="animate-fade-in-up stagger-1">Item 1</div>
<div className="animate-fade-in-up stagger-2">Item 2</div>
<div className="animate-fade-in-up stagger-3">Item 3</div>
```

### Transições Padrão
```jsx
transition-all duration-200          /* padrão universal */
transition-all duration-300 ease-out /* com easing */
transition-colors duration-200       /* apenas cores */
transition-transform duration-300    /* apenas transform */
transition-smooth                    /* cubic-bezier(0.4, 0, 0.2, 1) */
```

### Hover Effects
```jsx
hover-lift        /* eleva 2px com sombra */
hover-glow        /* glow azul */
hover:rotate-90   /* ícone de fechar */
hover:scale-105   /* zoom suave */
hover:scale-110   /* zoom médio */
hover:translate-x-1 /* desloca levemente */
```

---

## Efeitos Especiais

### Glassmorphism
```jsx
bg-white/70 backdrop-blur-sm                              /* básico */
bg-white/80 backdrop-blur-2xl                             /* forte */
bg-white/80 backdrop-blur-2xl border border-slate-200/50  /* com borda */
```

### Sombras
```jsx
shadow-sm                          /* sutil */
shadow-md shadow-blue-500/25       /* botão primário */
shadow-lg shadow-red-500/25        /* botão perigo */
shadow-2xl shadow-slate-900/10     /* modal/login card */
```

### Glow atrás de card
```jsx
<div className="absolute -inset-1 bg-gradient-to-r from-blue-500/10 via-indigo-500/10 to-slate-500/10 rounded-3xl blur-xl -z-10"></div>
```

### Orbs Animados (fundo de página)
```jsx
<div className="absolute top-1/4 -left-20 w-96 h-96 bg-gradient-to-r from-blue-200/50 to-cyan-200/50 dark:from-blue-500/20 dark:to-cyan-500/20 rounded-full blur-3xl animate-blob"></div>
<div className="absolute bottom-1/4 -right-20 w-96 h-96 bg-gradient-to-r from-indigo-200/50 to-blue-200/50 dark:from-indigo-500/20 dark:to-blue-500/20 rounded-full blur-3xl animate-blob animation-delay-2000"></div>
```

### Grid Pattern Overlay
```jsx
<div className="absolute inset-0 bg-[linear-gradient(rgba(30,58,138,0.03)_1px,transparent_1px),linear-gradient(90deg,rgba(30,58,138,0.03)_1px,transparent_1px)] bg-[size:64px_64px]"></div>
```

### Skeleton Loading
```jsx
<div className="skeleton h-4 w-24"></div>
<div className="skeleton h-4 w-40 mt-2"></div>
```

### Borda Rotativa (Logo)
```jsx
<div className="absolute w-28 h-28 rounded-full border-2 border-transparent animate-spin-slow"
  style={{
    background: 'linear-gradient(white, white) padding-box, linear-gradient(to right, #1e3a8a, #3b82f6, #1e40af) border-box',
    animationDuration: '8s'
  }}>
</div>
```

---

## Acessibilidade

### Skip Link
```html
<a href="#main-content" class="skip-link">Ir para o conteúdo</a>
```

```css
.skip-link {
  position: absolute; top: -40px; left: 0;
  padding: 8px 16px; background: #3b82f6; color: white;
  z-index: 100; border-radius: 0 0 8px 0; transition: top 0.2s;
}
.skip-link:focus { top: 0; }
```

### Focus Visible Ring
```css
:focus-visible { outline: 2px solid rgb(59,130,246); outline-offset: 2px; }
.dark :focus-visible { outline-color: rgb(96,165,250); }
```

### Reduced Motion
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

---

## Notas Técnicas (Crítico)

### DnD e `transition: all`

`transition: all` em botões **quebra o `@hello-pangea/dnd`** — o `transform` do clone `position: fixed` cria um novo Containing Block, deslocando o card.

```css
/* CORRETO — propriedades específicas */
button {
  transition: background-color 0.15s ease, color 0.15s ease,
              opacity 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
}

/* PROIBIDO dentro de contextos DnD */
button { transition: all 0.15s ease; }

/* Dentro de listas DnD, remover scale do active */
[data-rfd-droppable-id] button:active { transform: none; }
```

### `.fixed` e `transform: translateZ(0)`

A regra `.fixed { transform: translateZ(0) }` foi **removida globalmente** — causa o mesmo problema de Containing Block com DnD. Use `will-change: transform` apenas em elementos específicos que não sejam ancestrais de droppables.

### Dark Mode com `class` Strategy

`tailwind.config.js` deve ter `darkMode: 'class'`. O `ThemeProvider` adiciona/remove `.dark` no `<html>` e persiste preferência em `localStorage` com a chave `flowlab-theme-preference`.

---

## Grid Responsivo

```jsx
/* Cards de dashboard */
grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-6

/* Lista de produtos */
grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 sm:gap-6

/* Container de página */
py-4 px-4 sm:px-6 lg:px-8

/* Sidebar responsiva */
{/* Mobile */} <div className="fixed inset-0 z-50 lg:hidden">
{/* Desktop */} <div className="hidden lg:fixed lg:inset-y-0 lg:flex lg:w-64">
```

---

## Setup do Projeto

> Copie o bloco abaixo para o `index.css` do novo projeto.

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

@layer utilities {
  .animate-fade-in { animation: fadeIn 0.3s ease-out forwards; }
  .animate-fade-in-up { animation: fadeInUp 0.4s ease-out forwards; }
  .animate-fade-in-down { animation: fadeInDown 0.3s ease-out forwards; }
  .animate-scale-in { animation: scaleIn 0.2s ease-out forwards; }
  .animate-slide-in-right { animation: slideInRight 0.3s ease-out forwards; }
  .animate-slide-in-left { animation: slideInLeft 0.3s ease-out forwards; }
  .animate-slide-up { animation: slideUp 0.3s ease-out forwards; }
  .animate-bounce-in { animation: bounceIn 0.5s cubic-bezier(0.68, -0.55, 0.265, 1.55) forwards; }
  .animate-pulse-soft { animation: pulseSoft 2s ease-in-out infinite; }
  .animate-shimmer {
    background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
    background-size: 200% 100%;
    animation: shimmer 1.5s infinite;
  }
  .animate-blob { animation: blob 7s infinite ease-in-out; }
  .animate-spin-slow { animation: spin 8s linear infinite; }
  .animate-shake { animation: shake 0.5s ease-in-out; }

  .hover-lift { transition: transform 0.2s ease, box-shadow 0.2s ease; }
  .hover-lift:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px -5px rgba(0,0,0,0.1), 0 4px 10px -5px rgba(0,0,0,0.04);
  }
  .hover-glow:hover { box-shadow: 0 0 20px rgba(59,130,246,0.3); }

  .glass {
    background: rgba(255,255,255,0.7);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
  }

  .card-interactive { transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease; }
  .card-interactive:hover {
    transform: translateY(-1px);
    box-shadow: 0 10px 40px -10px rgba(0,0,0,0.1);
    border-color: rgba(59,130,246,0.3);
  }

  .focus-ring { outline: none; }
  .focus-ring:focus-visible {
    outline: 2px solid rgba(59,130,246,0.5);
    outline-offset: 2px;
    box-shadow: 0 0 0 3px rgba(59,130,246,0.2);
  }

  .text-gradient {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }

  .skeleton {
    background: linear-gradient(90deg, #e2e8f0 25%, #f1f5f9 50%, #e2e8f0 75%);
    background-size: 200% 100%;
    animation: shimmer 1.5s infinite;
    border-radius: 0.375rem;
  }

  .stagger-1 { animation-delay: 0.05s; }
  .stagger-2 { animation-delay: 0.1s; }
  .stagger-3 { animation-delay: 0.15s; }
  .stagger-4 { animation-delay: 0.2s; }
  .stagger-5 { animation-delay: 0.25s; }
  .animation-delay-2000 { animation-delay: 2s; }
  .animation-delay-4000 { animation-delay: 4s; }

  .no-select {
    -webkit-user-select: none;
    user-select: none;
    -webkit-touch-callout: none;
  }

  .btn-ripple { position: relative; overflow: hidden; }
  .btn-ripple::after {
    content: '';
    position: absolute;
    inset: 0;
    background: radial-gradient(circle, rgba(255,255,255,0.3) 0%, transparent 70%);
    transform: scale(0);
    opacity: 0;
    transition: transform 0.5s, opacity 0.3s;
  }
  .btn-ripple:active::after {
    transform: scale(2.5);
    opacity: 1;
    transition: transform 0s, opacity 0s;
  }

  .transition-smooth { transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1); }

  .badge-pulse { position: relative; }
  .badge-pulse::before {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: inherit;
    background: inherit;
    animation: badgePulse 2s ease-in-out infinite;
  }
}

@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
@keyframes fadeInUp { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
@keyframes fadeInDown { from { opacity: 0; transform: translateY(-10px); } to { opacity: 1; transform: translateY(0); } }
@keyframes scaleIn { from { opacity: 0; transform: scale(0.95); } to { opacity: 1; transform: scale(1); } }
@keyframes slideInRight { from { opacity: 0; transform: translateX(20px); } to { opacity: 1; transform: translateX(0); } }
@keyframes slideInLeft { from { opacity: 0; transform: translateX(-20px); } to { opacity: 1; transform: translateX(0); } }
@keyframes slideUp { from { opacity: 0; transform: translateY(100%); } to { opacity: 1; transform: translateY(0); } }
@keyframes bounceIn {
  0% { opacity: 0; transform: scale(0.3); }
  50% { transform: scale(1.05); }
  70% { transform: scale(0.9); }
  100% { opacity: 1; transform: scale(1); }
}
@keyframes shimmer { 0% { background-position: -200% 0; } 100% { background-position: 200% 0; } }
@keyframes pulseSoft { 0%, 100% { opacity: 1; } 50% { opacity: 0.7; } }
@keyframes badgePulse {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.5); opacity: 0; }
}
@keyframes blob {
  0%, 100% { transform: translate(0,0) scale(1); }
  25% { transform: translate(20px,-30px) scale(1.1); }
  50% { transform: translate(-20px,20px) scale(0.9); }
  75% { transform: translate(30px,10px) scale(1.05); }
}
@keyframes shake {
  0%, 100% { transform: translateX(0); }
  10%, 30%, 50%, 70%, 90% { transform: translateX(-4px); }
  20%, 40%, 60%, 80% { transform: translateX(4px); }
}
@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }

/* Scrollbar */
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: #f1f5f9; border-radius: 4px; }
::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: #94a3b8; }
.dark ::-webkit-scrollbar-track { background: #1f2937; }
.dark ::-webkit-scrollbar-thumb { background: #4b5563; }
.dark ::-webkit-scrollbar-thumb:hover { background: #6b7280; }

/* Theme transition */
html.theme-transition,
html.theme-transition *,
html.theme-transition *::before,
html.theme-transition *::after {
  transition: background-color 0.3s ease, border-color 0.3s ease, color 0.3s ease !important;
  transition-delay: 0s !important;
}

::selection { background: rgba(59,130,246,0.2); color: inherit; }
html { scroll-behavior: smooth; }
* { -webkit-tap-highlight-color: transparent; }

input, select, textarea {
  transition: border-color 0.2s ease, box-shadow 0.2s ease, background-color 0.2s ease;
}
input:focus, select:focus, textarea:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59,130,246,0.1);
}

button {
  transition: background-color 0.15s ease, color 0.15s ease,
              opacity 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
}
button:active:not(:disabled) { transform: scale(0.98); }
[data-rfd-droppable-id] button:active { transform: none; }

a { transition: color 0.2s ease; }
tr { transition: background-color 0.15s ease; }
.loading { pointer-events: none; opacity: 0.7; }
:disabled, .disabled { opacity: 0.5; cursor: not-allowed; }

/* Skip Link */
.skip-link {
  position: absolute; top: -40px; left: 0;
  padding: 8px 16px; background: #3b82f6; color: white;
  z-index: 100; border-radius: 0 0 8px 0; transition: top 0.2s;
}
.skip-link:focus { top: 0; }

:focus-visible { outline: 2px solid rgb(59,130,246); outline-offset: 2px; }
.dark :focus-visible { outline-color: rgb(96,165,250); }

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}

@supports (height: 100dvh) {
  .min-h-screen { min-height: 100dvh; }
  .h-screen { height: 100dvh; }
}

@supports (padding-top: env(safe-area-inset-top)) {
  .safe-area-top { padding-top: env(safe-area-inset-top); }
  .safe-area-bottom { padding-bottom: env(safe-area-inset-bottom); }
  .safe-area-left { padding-left: env(safe-area-inset-left); }
  .safe-area-right { padding-right: env(safe-area-inset-right); }
}

html, body { overscroll-behavior: none; }

@media (pointer: coarse) {
  button, a, [role="button"] { min-height: 44px; min-width: 44px; }
}
```

---

## Checklist de Consistência

Antes de finalizar um componente, verifique:

- [ ] Cards usam `rounded-2xl` (não `rounded-lg` ou `rounded`)
- [ ] Botões usam `rounded-xl` com `transition` de propriedades específicas (não `transition-all` em contextos DnD)
- [ ] Inputs têm `focus:ring-2 focus:ring-blue-500/30 focus:border-blue-500`
- [ ] Elementos que entram na tela têm `animate-fade-in` ou `animate-scale-in` (modais)
- [ ] Notificações usam `animate-slide-in-right`
- [ ] Sombras coloridas em botões com gradiente: `shadow-md shadow-blue-500/25`
- [ ] Hover em botões primários: `hover:from-blue-600 hover:to-blue-700`
- [ ] Modais têm overlay com `bg-black/60 backdrop-blur-sm`
- [ ] Ícones Lucide React (não heroicons ou outros)
- [ ] Cards, bordas e textos têm variantes `dark:` correspondentes
- [ ] `tailwind.config.js` tem `darkMode: 'class'`
- [ ] Drawers e dropdowns complexos usam `framer-motion` (`AnimatePresence`)
- [ ] **NUNCA** usar `.fixed { transform: translateZ(0) }` globalmente

---

## Dependências

```bash
npm install lucide-react framer-motion
# tailwindcss já deve estar configurado
```

```json
{
  "dependencies": {
    "react": "^18.x",
    "react-router-dom": "^6.x",
    "lucide-react": "^0.x",
    "tailwindcss": "^3.x",
    "framer-motion": "^11.x"
  }
}
```

**tailwind.config.js:**
```js
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: { extend: {} },
  plugins: [],
};
```

**Ícones mais usados:**
`Package` `Plus` `Minus` `Edit` `Trash2` `Save` `X` `Search` `Filter` `ArrowUpDown` `AlertTriangle` `CheckCircle` `XCircle` `Info` `ChevronDown` `ChevronRight` `LogIn` `LogOut` `User` `Users` `Shield` `Menu` `LayoutDashboard` `Eye` `EyeOff` `Loader2` `Moon` `Sun` `Bell` `GripVertical` `Clock` `Calendar`
