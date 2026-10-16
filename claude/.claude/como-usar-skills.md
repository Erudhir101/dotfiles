# Como Usar Skills no Claude Code

Skills são prompts especializados que expandem as capacidades do Claude Code para tarefas específicas. Elas podem ser invocadas diretamente no chat.

## Invocando uma Skill

Use a sintaxe de slash command no chat:

```
/nome-da-skill
```

Ou com argumentos:

```
/nome-da-skill argumento aqui
```

## Skills Disponíveis

| Skill | Descrição | Exemplo de uso |
|-------|-----------|---------------|
| `/commit` | Cria commits no formato Conventional Commits | `/commit` |
| `/simplify` | Revisa e simplifica código alterado | `/simplify` |
| `/loop` | Executa um comando em intervalos recorrentes | `/loop 5m /commit` |
| `/schedule` | Agenda agentes remotos com cron | `/schedule` |
| `/claude-api` | Auxilia no uso da API Anthropic/Claude SDK | `/claude-api` |
| `/update-config` | Configura o Claude Code via settings.json | `/update-config` |
| `/keybindings-help` | Personaliza atalhos de teclado | `/keybindings-help` |
| `/skill-creator` | Cria ou melhora skills existentes | `/skill-creator` |

## Quando as Skills São Ativadas

Algumas skills são ativadas **automaticamente** quando o Claude detecta o contexto certo. Por exemplo:

- Importar `anthropic` no código → ativa `/claude-api`
- Pedir para commitar → ativa `/commit`
- Criar componentes em projeto Flow LAB → ativa `/flowlab-identity`

Você também pode invocá-las **manualmente** a qualquer momento.

## Criando uma Nova Skill

Use a skill `/skill-creator` para criar skills personalizadas:

```
/skill-creator criar uma skill para revisar PRs automaticamente
```

O skill-creator irá:
1. Definir o prompt base da skill
2. Configurar os gatilhos (quando ela deve ser ativada)
3. Escrever a descrição para aparecer na lista de skills disponíveis

## Configurando Comportamentos Automáticos com Hooks

Para comportamentos que devem rodar automaticamente (ex: "sempre que Claude parar, mostrar X"), use `/update-config` para configurar hooks no `settings.json`. Memória e preferências **não** conseguem automatizar ações — apenas hooks fazem isso.

```
/update-config adicionar hook que executa testes antes de commitar
```

## Dicas

- Skills persistem entre sessões — uma vez configuradas, ficam disponíveis sempre.
- Você pode combinar skills: `/loop 10m /simplify` para revisar código a cada 10 minutos.
- Para ver detalhes de uma skill, basta perguntar: *"como funciona a skill /commit?"*
