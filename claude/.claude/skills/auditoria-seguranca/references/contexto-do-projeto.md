# Descobrir o contexto do projeto

A auditoria rende quando sabe onde o projeto impõe confiança e o que já está provado. Isso muda de
um repositório para outro, então é levantado no começo, lendo, sem executar nada que toque banco
ou rede. Anote o que achar: vira o "Contexto" do relatório e evita refazer o levantamento.

## 1. Stack e forma de rodar

- Manifestos: `package.json`, `requirements.txt`/`pyproject.toml`, `go.mod`, `composer.json`,
  `Gemfile`, `pom.xml`. Dizem a linguagem, o framework e os scripts (`test`, `lint`, `audit`).
- Instruções da casa: `README`, `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`, `docs/`. Regras de
  segurança e de banco escritas ali valem mais que o padrão desta skill.
- Hospedagem e banco: `vercel.json`, `netlify.toml`, `Dockerfile`, `docker-compose*`,
  `supabase/`, `prisma/`, `migrations/`, `.github/workflows/`.

## 2. O banco do ambiente local é o de produção?

É a pergunta que decide o que pode ser executado. Olhe, sem imprimir valores:

- os **nomes** das variáveis no `.env.example` e no `.env*` (`grep -o '^[A-Z_]*=' .env*`);
- se a URL do banco local aponta para um host de nuvem ou para `localhost`/container;
- se a documentação fala em homologação ou banco de teste próprio.

Sem prova de isolamento, trate como produção: teste que grava, grava em dado real. Nesse caso
só rode o que é estático, e o que precisar de banco é pedido ao usuário dizendo o que grava.

## 3. Limites de confiança

Monte uma tabela "limite → onde é imposto no código". Pontos de partida por tipo de projeto:

| Limite | Onde costuma estar |
|---|---|
| Navegador → API | rotas (`app/api/**`, `pages/api/**`, `routes/`, `controllers/`, `views.py`), middleware de autenticação, sessão e cookies |
| Usuário A → dado do usuário B | camada de acesso a dados, consultas por id, políticas de RLS, filtros de dono/tenant |
| Chave pública → banco (Supabase, Firebase) | migrações com RLS, `grant`, funções `security definer`, regras do Firestore/Storage |
| Chave de serviço / admin | onde o cliente com privilégio total é criado e quem o importa |
| Entrada sem sessão | login, código por SMS/e-mail, troca de senha, convite, cadastro, webhooks públicos |
| Sistema parceiro → app | webhooks e integrações: assinatura, token, HMAC, janela de reenvio |
| Agendador → app | rotas de cron e o segredo que as protege |
| Arquivo enviado → servidor | upload, tipo conferido pelo conteúdo, tamanho, nome com caminho, biblioteca que decodifica |
| Texto de usuário ou documento → agente de IA | prompts montados com texto de terceiros, ferramentas que o modelo pode acionar |
| Resposta → navegador | cabeçalhos de segurança, redirecionamentos, HTML montado com conteúdo do usuário, exportações |

Confira a tabela contra o código: ela é ponto de partida, não verdade.

## 4. O que já existe

- Testes e verificações de segurança do projeto (procure `test`, `verify`, `security`, `audit` nos
  scripts e no CI). O que eles já provam não precisa ser provado de novo; rode os que são
  estáticos.
- Registro de achados ou riscos aceitos: `SECURITY.md`, `docs/security*`, relatórios anteriores,
  issues de segurança. Achado já registrado é citado, não redescoberto.
- Auditoria de dependências no CI e as exceções aprovadas, se houver.

## 5. Classes que mais rendem

Em ordem de retorno na maioria dos projetos web:

1. **Caminho que não passa pelo código.** O banco ou o storage alcançados direto pela chave
   pública, enquanto as rotas estão protegidas. Pergunte: o que um atacante alcança sem passar pela
   API?
2. **Dono do recurso.** Toda consulta por id confere o dono? Vale para leitura, escrita, download,
   exportação e URL assinada.
3. **Entrada sem sessão.** Código de acesso, senha, convite: validade, uso único, limite de
   tentativas (também em paralelo), enumeração de usuário.
4. **Migração nova.** Tabela sem RLS, política `using (true)`, `grant` amplo, função com
   privilégio sem `search_path` fixo.
5. **Dado pessoal em log, erro ou resposta.** CPF, telefone, e-mail, código, token, dado clínico.
   Com dado de saúde envolvido, é achado alto.
6. **Agente de IA.** Documento ou mensagem de terceiro é entrada não confiável que chega ao modelo.

## Notas de método

- **Um 2xx não prova escrita.** Com RLS e sem política de escrita, APIs como o PostgREST respondem
  sucesso sem alterar nada. Escrita só é provada com registro sintético criado, alterado e lido de
  volta.
- **Função chamada às cegas pode ter efeito.** Só chame função do banco com argumento sabidamente
  inerte.
- **Verde não é seguro.** Diga o que a rodada não olhou.
