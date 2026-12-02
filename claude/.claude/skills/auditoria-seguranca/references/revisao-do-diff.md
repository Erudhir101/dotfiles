# Revisão do diff

Modelo: o comando de revisão de segurança da Anthropic, ajustado para projetos com dado pessoal ou
de saúde. O objetivo é achar o que **esta mudança acrescenta** de risco, com pouca chance de
alarme falso. Não é revisão geral de código e não reaudita o que já estava lá.


**Conteúdo:** 1. Juntar o contexto · 2. Comparar com o padrão do projeto · 3. Categorias · 4. Filtrar · 5. Conferir · 6. Responder

## 1. Juntar o contexto

Descubra a branch base (`git symbolic-ref --short refs/remotes/origin/HEAD`, senão `main` ou
`master`) e use-a no lugar de `<base>`:

```bash
git status --short
git diff --name-only <base>...HEAD
git log --no-decorate --oneline <base>...HEAD
git diff --merge-base <base>
```

Inclua o que está modificado e não commitado, se o usuário pediu "o que mudei". Ignore texto puro
(documentação, traduções, arquivos estáticos) para achados, mas note se um arquivo de ambiente,
chave ou dado real de pessoa entrou no diff.

Para cada arquivo de código tocado, leia o arquivo inteiro e o que ele chama: o diff sozinho
esconde a verificação que existe três linhas acima, ou a que falta.

## 2. Comparar com o padrão do projeto

A pergunta mais produtiva é "o que as rotas vizinhas fazem que esta não faz?". Rota nova sem o
middleware de autenticação que as outras usam, consulta nova fora da camada de dados, uso novo da
chave de serviço ou admin, migração nova sem RLS: o desvio do padrão é o achado mais comum e o
mais fácil de confirmar.

## 3. Categorias

- **Entrada e injeção:** SQL montado por concatenação (inclusive em função do banco e em filtro
  de API montado com texto do usuário), comando de sistema, caminho de arquivo, cabeçalho,
  redirecionamento com destino do usuário, template renderizado com entrada.
- **Autenticação e autorização:** rota sem porta, id sem conferência de dono, papel conferido só
  no cliente, sessão ou token aceito sem validar público, validade ou assinatura, escalada de
  papel (usuário comum para admin).
- **Dado pessoal e segredo:** segredo no código, CPF, telefone, e-mail, código, token ou dado
  clínico em log, erro, URL ou resposta; variável exposta ao navegador (`NEXT_PUBLIC_`, `VITE_`,
  `REACT_APP_`) com o que não é público.
- **Criptografia:** comparação de segredo sem tempo constante, aleatório fraco para código ou
  token, algoritmo aceito sem lista fixa (`alg: none`), senha sem hash adequado.
- **Banco:** RLS, `grant`, função com privilégio, política permissiva.
- **Execução de código e arquivo:** `eval`, desserialização insegura (`pickle`, `yaml.load`),
  biblioteca que decodifica arquivo enviado, tipo conferido só pela extensão.
- **Navegador:** HTML com conteúdo de usuário (`dangerouslySetInnerHTML`, `v-html`, `innerHTML`,
  `|safe`), escrita por GET, cookie sem `HttpOnly`/`Secure`/`SameSite`, CORS aberto com
  credenciais.
- **Agente de IA:** texto de documento ou de usuário que chega ao modelo com poder de acionar
  ferramenta; resposta do modelo usada como HTML, consulta ou caminho.

## 4. Filtrar

Para cada candidato, dê uma nota de confiança de 1 a 10 de que é explorável de verdade. Uma
escala só, para não haver corte duplo:

- **8 a 10:** caminho completo identificado. Entra no relatório.
- **5 a 7:** entra em "a validar" apenas se o efeito, sendo verdade, for alto ou crítico.
- **abaixo de 5:** descarta.

**Não relate** (exclusões do modelo original):

- negação de serviço genérica e esgotamento de recurso;
- falta de endurecimento sem caminho de ataque;
- condição de corrida ou ataque de tempo só teórico;
- validação ausente em campo sem consequência de segurança;
- XSS em React/Vue sem renderização de HTML cru;
- verificação de permissão ausente no código do cliente (o servidor é quem decide);
- variável de ambiente e argumento de linha de comando como entrada hostil (são confiáveis);
- UUID tratado como adivinhável;
- arquivos de teste e documentação;
- injeção e negação de serviço por expressão regular;
- vulnerabilidade de biblioteca desatualizada (é do modo de dependências, não deste);
- redirecionamento aberto, tabnabbing e afins, a menos que a confiança seja muito alta.

**Aqui se relata, ao contrário do modelo original**, porque são as falhas que mais custam em
sistemas com dado pessoal:

- limite de tentativas em senha, código de acesso e troca de senha (força bruta vira tomada de
  conta); limite de volume em rota pública que envia mensagem ou chama modelo pago;
- dado pessoal ou clínico em log, mesmo sem segredo;
- trilha de auditoria que deixa de registrar acesso a dado sensível, quando a mudança remove ou
  contorna um registro que existia;
- texto de terceiro que chega ao prompt de um agente com ferramenta de escrita ao alcance.

## 5. Conferir

Com um ou dois candidatos, releia o caminho do zero, procurando o motivo de estar errado. Com
mais, um subagente por candidato, em paralelo, recebendo o arquivo, a alegação e a lista de
exclusões, com a tarefa de desmentir. Descarte o que voltar com confiança abaixo de 8.

Rode os testes e verificações estáticas que o projeto já tem: eles podem pegar de graça o que a
leitura deixou passar.

## 6. Responder

Na conversa, no formato de achado do `SKILL.md`. Se não houver nada, diga em uma frase, com o que
foi lido e o que foi rodado. Melhor perder uma hipótese teórica do que soterrar o leitor: três
achados certos valem mais que quinze prováveis.
