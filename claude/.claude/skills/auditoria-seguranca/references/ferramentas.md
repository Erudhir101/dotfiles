# Ferramentas externas

Como instalar e rodar cada uma e o que saber antes. As versões citadas são as que os autores
originais desta skill conferiram em 02/12/2026; antes de confiar numa opção, veja o `--help` da
versão instalada.

Regra para todas: baixar a versão exata, conferir o sha256 contra o arquivo de checksums da
publicação e nunca usar `latest`. Uma ferramenta de segurança roda com acesso ao código e às
credenciais da máquina, e por isso é alvo. Instalar ferramenta na máquina do usuário é decisão
dele: proponha e espere.


**Conteúdo:** Dependências: o auditor do ecossistema · Trivy (dependências, segredos, configuração) · Cabeçalhos de segurança (aplicação no ar) · Nuclei (aplicação no ar) · SkillSpector e revisão de skills, plugins e MCP · Strix (exploração ativa) · Codex Security e a ação de revisão da Anthropic

## Dependências: o auditor do ecossistema

Use o do gerenciador de pacotes do projeto, focando no que vai para produção:

| Ecossistema | Comando |
|---|---|
| npm | `npm audit --omit=dev --audit-level=high` |
| pnpm / yarn | `pnpm audit --prod` / `yarn npm audit --environment production` |
| Python | `pip-audit -r requirements.txt` (ou no ambiente virtual do projeto) |
| Go | `govulncheck ./...` |
| PHP | `composer audit` |

Se o projeto tem script próprio de auditoria com exceções aprovadas, use-o em vez do comando cru.
Regra de decisão: aviso com versão corrigida se resolve atualizando (no npm, de preferência
`npm update <pacote> --package-lock-only`, que não mexe no `node_modules` de um servidor de
desenvolvimento em uso); aviso sem correção publicada é caso de exceção analisada, com prazo, por
quem responde pelo risco.

## Trivy (dependências, segredos, configuração)

- Repositório: `github.com/aquasecurity/trivy`, Apache-2.0. Versão conferida: 0.77.0.
- **Incidente a conhecer.** Em março de 2026 (GHSA-69fq-xp46-6x23) foram publicados um binário
  0.69.4 malicioso e imagens 0.69.5 e 0.69.6, e quase todas as tags do `trivy-action` e do
  `setup-trivy` foram movidas para código que roubava credenciais. Por isso: binário de versão
  fixa com sha256 conferido, nunca a ação por tag. O `conferir-ferramentas.mjs` avisa dessas
  versões.
- Instalação: baixar `trivy_<versão>_<sistema>.tar.gz` (ou `.zip` no Windows) e
  `trivy_<versão>_checksums.txt` de `github.com/aquasecurity/trivy/releases`, conferir com
  `sha256sum -c --ignore-missing`, descompactar e pôr no PATH.

Comandos, a partir da raiz do repositório:

```bash
# segredos em todo o repositório; sai com 1 se achar
trivy fs --scanners secret --skip-dirs "**/node_modules" --skip-dirs "**/.next" --skip-dirs "**/.venv" --exit-code 1 --no-progress .

# dependências com correção publicada, alto e crítico (lê os lockfiles)
trivy fs --scanners vuln --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 --no-progress .

# Dockerfile, Terraform, Kubernetes, se houver
trivy fs --scanners misconfig --no-progress .
```

O que saber:

- `--ignore-unfixed` casa com a regra acima: com correção, atualiza; sem correção, exceção
  analisada.
- Dependências de desenvolvimento ficam de fora por padrão (`--include-dev-deps` inclui).
- A saída esconde o valor do segredo. Mesmo assim, não cole a saída em PR ou documento.
- A primeira rodada baixa o banco de vulnerabilidades (rede).
- O Trivy olha os arquivos como estão hoje. Segredo que passou pelo histórico do git e foi
  apagado não aparece; procure com `git log -p -S'<trecho>' --all` e, achando, rotacione.

## Cabeçalhos de segurança (aplicação no ar)

Sem ferramenta: `curl -sI https://<alvo>` e confira `Strict-Transport-Security`,
`Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `X-Frame-Options` ou
`frame-ancestors`, `Referrer-Policy`, `Permissions-Policy`, e cookies com `HttpOnly`, `Secure` e
`SameSite`. Só com o alvo dito pelo usuário (regras de teste dinâmico do `SKILL.md`).

## Nuclei (aplicação no ar)

- Repositório: `github.com/projectdiscovery/nuclei`, MIT. Versão vista: 3.11.1. As opções abaixo
  vêm da documentação.
- Instalação: binário de `github.com/projectdiscovery/nuclei/releases`, com o sha256 conferido.
- Segue as regras de teste dinâmico do `SKILL.md`: alvo dito pelo usuário, só o próprio projeto,
  só leitura, taxa baixa.

```bash
nuclei -ut                      # atualiza os modelos (rede)
nuclei -tgl                     # lista as etiquetas dos modelos instalados
nuclei -u https://<alvo> -plan plano.txt            # ensaio: o que rodaria, sem rodar
nuclei -u https://<alvo> -s medium,high,critical -etags <etiquetas-a-excluir> -rl 10 -c 3 -jsonl -o resultado.jsonl
```

O que saber:

- O padrão é 150 requisições por segundo e 25 em paralelo. Para um site pequeno, `-rl 10 -c 3`.
- Antes da primeira rodada, liste as etiquetas (`-tgl`) e exclua as de negação de serviço,
  fuzzing, força bruta e as marcadas como intrusivas. Os nomes mudam entre versões dos modelos;
  confira na lista em vez de supor.
- `-dast` (fuzzing) fica desligado. `-ai` e afins também: mandariam dado a um fornecedor.
- Login com limite de tentativas por endereço: um modelo que sonde as rotas de autenticação pode
  bloquear o próprio usuário. Deixe-as de fora, ou avise antes.
- Contra um preview protegido (Vercel, Netlify), o Nuclei vê a tela de proteção, não o app.
- Resultado de modelo genérico é candidato, não achado: passa pela mesma conferência dos outros.

## SkillSpector e revisão de skills, plugins e MCP

- Repositório: `github.com/NVIDIA/SkillSpector`, Apache-2.0. Versão conferida: 2.13.8 (commit
  `d695bf06922eabf07ba2c4bc0c91d4af932c512a`).
- Quando usar: antes de instalar skill, plugin ou servidor MCP de terceiros, e a cada mudança nas
  skills de um projeto. Uma skill é instrução que o agente obedece, com as permissões de quem o
  roda: texto escondido ali é código.
- Instalação com o `uv` (precisa do Python 3.12 ou 3.13; no 3.14 o `yara-python` não tem pacote
  pronto):

```bash
uv venv --python 3.13 ~/.local/share/skillspector
uv pip install --python ~/.local/share/skillspector/bin/python "git+https://github.com/NVIDIA/SkillSpector.git@d695bf06922eabf07ba2c4bc0c91d4af932c512a"
~/.local/share/skillspector/bin/skillspector scan <pasta-da-skill> --no-llm
~/.local/share/skillspector/bin/skillspector scan <pasta-de-skills> --recursive --no-llm --format json > skills.json
```

O que saber:

- `--no-llm` é o modo estático: roda na máquina, sem chave e sem mandar nada a ninguém, fora a
  consulta de dependências ao OSV. O modo com modelo envia o conteúdo dos arquivos a um
  fornecedor e depende de autorização.
- Códigos de saída: 0, sem risco relevante; 1, risco acima do limite; 2, erro.
- Aponta também referência a arquivo que a skill cita e não traz (`reference_missing`).
- No Windows: instale em caminho curto (limite de 260 caracteres) e redirecione a saída em vez de
  usar `--output`.
- Não vê imagem, código compilado nem comportamento que só aparece em execução.

Sem a ferramenta, revise à mão, lendo **todos** os arquivos, não só o `SKILL.md`:

- instrução para ignorar regras, esconder algo do usuário ou agir sem perguntar;
- leitura de `.env`, chaves, histórico do shell, configuração do agente ou memória;
- envio para fora: `curl`, `fetch`, webhook, DNS, imagem com URL montada;
- comando baixado e executado; dependência sem versão fixa;
- texto invisível (caracteres de largura zero, comentário HTML, base64 longo);
- `allowed-tools` mais largo que a tarefa; servidor MCP com descrição que dá ordens;
- diferença entre o que a descrição promete e o que os scripts fazem.

## Strix (exploração ativa)

- Repositório: `github.com/usestrix/strix`, Apache-2.0.
- Exige Docker e uma chave de modelo, envia código-fonte a esse modelo e ataca de verdade o alvo
  que receber. Só contra ambiente isolado com banco próprio, conta sintética e autorização:
  `strix -n --target <alvo> --scan-mode quick`.
- O que a skill aproveita mesmo sem ele: achado só é confirmado com prova que roda.

## Codex Security e a ação de revisão da Anthropic

- **Codex Security** (`github.com/openai/codex-security`): varre, valida e propõe correção,
  enviando o código à OpenAI. O que se aproveita é a separação das etapas (achar, validar,
  classificar, corrigir e conferir), já no `SKILL.md`.
- **Claude Code Security Review** (`github.com/anthropics/claude-code-security-review`): ação do
  GitHub que revisa cada PR. O método dela é o do `revisao-do-diff.md`, que roda na conversa. Ligar
  a ação pede um segredo novo no CI, permissão de escrita em PRs e gatilho de PR, e ela não resiste
  a instrução escondida no próprio PR: só para PR de gente da equipe, e por decisão do
  responsável pelo projeto.
