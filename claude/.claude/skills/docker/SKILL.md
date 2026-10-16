---
name: docker
description: Use quando o usuário estiver trabalhando com Docker — criando Dockerfiles, docker-compose, gerenciando containers, imagens, volumes, redes, variáveis de ambiente, multi-stage builds, healthchecks ou publicando no Docker Hub. Acione esta skill sempre que o usuário mencionar "docker", "dockerfile", "docker-compose", "container", "docker run", "docker build", "imagem docker", "subir container", "dockerizar", "conteinerizar" ou pedir para empacotar/rodar uma aplicação com Docker, mesmo que não use essas palavras exatas.
---

# Skill: Docker

Guia de referência para trabalhar com Docker — Dockerfiles, Compose, CLI, volumes, redes e boas práticas.

---

## 1. Dockerfile

### Estrutura básica

```dockerfile
# Sempre especifique versão concreta da imagem — evite :latest em produção
FROM node:20-alpine

WORKDIR /app

# Copie manifesto antes do código para aproveitar cache de layers
COPY package*.json ./
RUN npm ci --only=production

COPY . .

EXPOSE 3000
CMD ["node", "src/index.js"]
```

### Instruções essenciais

| Instrução | Uso |
|-----------|-----|
| `FROM` | Imagem base |
| `WORKDIR` | Diretório de trabalho (cria se não existir) |
| `COPY` | Copia arquivos do host para a imagem |
| `ADD` | Como COPY, mas descomprime tarballs e aceita URLs — prefira COPY quando não precisar dessas features |
| `RUN` | Executa comando durante o build |
| `ENV` | Variável de ambiente persistente na imagem |
| `ARG` | Variável disponível **apenas** no build |
| `EXPOSE` | Documenta a porta (não publica automaticamente) |
| `CMD` | Comando padrão ao iniciar o container (sobrescrito por `docker run <cmd>`) |
| `ENTRYPOINT` | Ponto de entrada fixo — `CMD` vira argumentos |
| `HEALTHCHECK` | Define como verificar a saúde do container |
| `USER` | Define usuário para rodar o processo (evite root) |
| `VOLUME` | Marca diretório como ponto de montagem |

### Multi-stage build

Reduz o tamanho final da imagem separando a etapa de build do runtime:

```dockerfile
# --- Stage 1: build ---
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# --- Stage 2: runtime ---
FROM node:20-alpine AS runtime
WORKDIR /app
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/node_modules ./node_modules
EXPOSE 3000
USER node
CMD ["node", "dist/index.js"]
```

### .dockerignore

Evite copiar arquivos desnecessários para o contexto de build:

```
node_modules
.git
.env
dist
*.log
```

---

## 2. docker-compose

### Estrutura básica (v3.x)

```yaml
services:
  app:
    build: .                        # ou image: minha-imagem:tag
    ports:
      - "3000:3000"                 # host:container
    environment:
      - NODE_ENV=production
      - DATABASE_URL=postgres://postgres:senha@db:5432/mydb
    depends_on:
      db:
        condition: service_healthy  # aguarda healthcheck passar
    volumes:
      - ./src:/app/src              # bind mount (dev)
      - uploads:/app/uploads        # named volume (persistência)
    restart: unless-stopped

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_PASSWORD: senha
      POSTGRES_DB: mydb
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      timeout: 5s
      retries: 5

volumes:
  pgdata:
  uploads:
```

### Variáveis de ambiente com arquivo .env

```yaml
# docker-compose.yml
services:
  app:
    env_file:
      - .env
```

```bash
# .env
NODE_ENV=production
DATABASE_URL=postgres://...
```

### Comandos Compose essenciais

```bash
docker compose up -d              # sobe em background
docker compose up --build         # rebuild das imagens antes de subir
docker compose down               # para e remove containers
docker compose down -v            # também remove volumes
docker compose logs -f app        # logs em tempo real do serviço "app"
docker compose exec app sh        # shell interativo no container
docker compose ps                 # lista containers do projeto
docker compose restart app        # reinicia serviço
docker compose pull               # atualiza imagens
```

---

## 3. CLI Docker

### Imagens

```bash
docker build -t minha-app:1.0 .          # build com tag
docker build --no-cache -t app .         # ignora cache
docker images                            # listar imagens locais
docker rmi minha-app:1.0                 # remover imagem
docker image prune                       # limpar imagens dangling
docker pull nginx:alpine                 # baixar imagem
docker tag minha-app:1.0 user/app:1.0   # renomear/taguear para push
docker push user/app:1.0                 # publicar no Docker Hub
```

### Containers

```bash
docker run -d -p 3000:3000 --name app minha-app:1.0   # rodar em background
docker run -it --rm ubuntu bash                        # interativo, remove ao sair
docker run -e NODE_ENV=prod -v $(pwd):/app app         # env + bind mount
docker ps                                              # containers rodando
docker ps -a                                           # todos (inclusive parados)
docker stop app                                        # parar gracefully
docker start app                                       # iniciar container parado
docker restart app                                     # reiniciar
docker rm app                                          # remover (deve estar parado)
docker rm -f app                                       # forçar remoção
docker exec -it app sh                                 # shell no container rodando
docker logs app                                        # logs do container
docker logs -f app                                     # logs em tempo real
docker inspect app                                     # detalhes em JSON
docker stats                                           # monitoramento de recursos
```

### Volumes e redes

```bash
docker volume create meu-volume
docker volume ls
docker volume rm meu-volume
docker volume prune               # remove volumes não usados

docker network create minha-rede
docker network ls
docker network connect minha-rede container1
docker network inspect minha-rede
```

### Limpeza geral

```bash
docker system prune               # remove containers parados, redes e imagens dangling
docker system prune -a            # inclui todas as imagens não usadas
docker system prune -a --volumes  # inclui volumes também (cuidado: apaga dados)
```

---

## 4. Healthcheck

```dockerfile
# Exemplo com curl
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
  CMD curl -f http://localhost:3000/health || exit 1

# Exemplo com wget (para imagens alpine sem curl)
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
  CMD wget -qO- http://localhost:3000/health || exit 1
```

No Compose, use `condition: service_healthy` no `depends_on` para garantir que dependências estejam prontas.

---

## 5. Boas práticas

- **Use imagens alpine** para runtime quando possível — muito menores
- **Não rode como root** — adicione `USER node` (ou outro usuário não-root) no Dockerfile
- **Use multi-stage builds** para separar dependências de build do runtime
- **Ordene instruções do Dockerfile** do menos para o mais alterado — maximize cache
- **Combine RUNs** em uma única instrução com `&&` para reduzir layers
- **Use .dockerignore** — evita vazar `.env`, `node_modules` e arquivos desnecessários no contexto
- **Nunca coloque segredos em ARG/ENV** no Dockerfile — use Docker secrets ou variáveis em runtime
- **Tague imagens com versão** — evite `:latest` em produção para garantir reprodutibilidade
- **Defina HEALTHCHECK** em serviços críticos — permite orquestradores detectar falhas

---

## 6. Padrões comuns

### App Node.js + PostgreSQL

```dockerfile
# Dockerfile
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:20-alpine
WORKDIR /app
ENV NODE_ENV=production
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/node_modules ./node_modules
USER node
EXPOSE 3000
HEALTHCHECK --interval=30s CMD wget -qO- http://localhost:3000/health || exit 1
CMD ["node", "dist/index.js"]
```

### App Python (FastAPI/Flask)

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
USER nobody
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### App Go (binário estático)

```dockerfile
FROM golang:1.22-alpine AS builder
WORKDIR /app
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -o server .

FROM scratch
COPY --from=builder /app/server /server
EXPOSE 8080
ENTRYPOINT ["/server"]
```
