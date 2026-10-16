#!/usr/bin/env node
// Executor de consulta somente-leitura contra o MySQL de backup do laboratório
// (apLIS). Skill global — funciona de qualquer diretório de trabalho, não só
// de dentro do repositório flowlab. Ver SKILL.md para o contexto completo.
//
// Uso:
//   node query.mjs "SELECT * FROM requisicao WHERE CodRequisicao = ? LIMIT 1" '["12345"]'
//   node query.mjs "SHOW TABLES"
//   node query.mjs "DESCRIBE fatlote"
//
// Sempre imprime o resultado como JSON em stdout. Erros (túnel fora do ar,
// tabela inexistente, etc.) saem em stderr com exit code 1.

import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { config } from 'dotenv';
import mysql from 'mysql2/promise';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

// .env vive ao lado deste script, um nível acima (skill-dir/.env) — não no
// projeto de onde a skill foi chamada. Fonte de verdade separada da do
// repositório flowlab; ver nota de sincronização no SKILL.md.
config({ path: path.join(__dirname, '..', '.env'), quiet: true });

const READ_ONLY_PREFIXES = ['select', 'show', 'describe', 'desc', 'explain', 'with'];

function ehSomenteLeitura(sql) {
  const normalizado = sql.trim().toLowerCase();
  return READ_ONLY_PREFIXES.some((p) => normalizado.startsWith(p));
}

async function main() {
  const [sqlArg, paramsArg] = process.argv.slice(2);
  if (!sqlArg) {
    console.error('Uso: node query.mjs "<SQL>" [\'["param1","param2"]\']');
    process.exit(1);
  }

  if (!ehSomenteLeitura(sqlArg)) {
    console.error(
      'RECUSADO: esta ferramenta só executa SELECT/SHOW/DESCRIBE/EXPLAIN/WITH.\n' +
        'Este banco é o backup ao vivo que alimenta as abas Faturamento e Qualidade do FlowLab em produção — ' +
        'nenhuma escrita (INSERT/UPDATE/DELETE/DDL) deve passar por aqui.',
    );
    process.exit(1);
  }

  let params = [];
  if (paramsArg) {
    try {
      params = JSON.parse(paramsArg);
      if (!Array.isArray(params)) throw new Error('não é um array');
    } catch (e) {
      console.error(`Parâmetros inválidos (esperado um array JSON): ${e.message}`);
      process.exit(1);
    }
  }

  const host = (process.env.DB_HOST ?? '').trim();
  const user = (process.env.DB_USER ?? '').trim();
  if (!host || !user) {
    console.error(
      `DB_HOST/DB_USER não configurados. Verifique ${path.join(__dirname, '..', '.env')} ` +
        '(se o túnel do banco mudou de endereço, sincronize com o .env do projeto flowlab).',
    );
    process.exit(1);
  }

  let conn;
  try {
    conn = await mysql.createConnection({
      host,
      port: Number((process.env.DB_PORT ?? '3306').trim()),
      user,
      password: (process.env.DB_PASSWORD ?? '').trim(),
      database: (process.env.DB_NAME ?? 'lab').trim(),
      charset: 'utf8mb4',
      // O túnel (ngrok) pode estar fora do ar — falha rápido em vez de travar.
      connectTimeout: 8_000,
    });
  } catch (e) {
    console.error(`Não foi possível conectar ao banco (túnel fora do ar ou credenciais desatualizadas?): ${e.message}`);
    process.exit(1);
  }

  try {
    const [linhas] = await conn.query(sqlArg, params);
    const resultado = Array.isArray(linhas) ? linhas : { affectedInfo: linhas };
    console.log(JSON.stringify(resultado, null, 2));
    if (Array.isArray(linhas)) {
      console.error(`\n(${linhas.length} linha(s))`);
    }
  } catch (e) {
    console.error(`Erro na consulta: ${e.message}`);
    process.exit(1);
  } finally {
    await conn.end().catch(() => undefined);
  }
}

main();
