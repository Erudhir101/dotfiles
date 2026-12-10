#!/usr/bin/env node
// Chama funções internas do SITE do apLIS (`/areas/<area>/<modulo>.php?f=<funcao>`) com
// login e logout explícitos. Skill global, sem dependências (Node 18+). Ver SKILL.md.
//
// Uso:
//   node aplis.mjs <modulo> <funcao> [param=valor ...] [--get] [--saida <arquivo>]
//   node aplis.mjs --passos '<JSON>'        várias chamadas na mesma sessão
//   node aplis.mjs --catalogo [filtro]      módulos/funções conhecidos, com caminho e risco
//
// <modulo> é "area/modulo" (ex. admissao/admissao-ajax) ou só o nome, se o caminho for
// conhecido (ver CAMINHOS). <funcao> "-" chama o .php sem `f` (ex. cadastro/paciente-detail).
// O `au` da sessão entra sozinho: no corpo (POST, padrão) ou na query (--get).
//
// Resultado JSON em stdout; respostas binárias ou grandes vão para arquivo e o caminho sai
// em stdout. Erros em stderr com exit code 1.

import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const DIR_SKILL = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const ARQ_ENV = path.join(DIR_SKILL, '.env');
const ARQ_RECUSA = path.join(DIR_SKILL, '.login-recusado');
const TIMEOUT_MS = 60_000;
/** Falhas de login seguidas ativam captcha no apLIS: depois de uma recusa, espera. */
const ESPERA_APOS_RECUSA_MS = 10 * 60 * 1000;
/** Texto maior que isto vai para arquivo em vez de inundar o contexto. */
const LIMITE_TEXTO_STDOUT = 30_000;

/** Caminhos confirmados (doc ou implementação de referência). Somados aos de references/caminhos.json. */
const CAMINHOS_BASE = {
  'admissao-ajax': 'admissao',
  'paciente-ajax': 'cadastro',
  'paciente-detail': 'cadastro',
  'instituicao-ajax': 'cadastro',
  'instituicao-detail': 'cadastro',
  'faturamento-ajax': 'faturamento',
  'histo-ajax': 'histotecnica',
  'imuno-ajax': 'imuno',
  'captura-ajax': 'captura',
  'citologia-ajax': 'citologia',
  captura: 'indicador',
  grafico: 'indicador',
  logalteracao: 'recursos',
  pesquisaexame: 'recursos',
  autocomplete: 'shared',
  dadosclinicos: 'shared',
  imagem: 'shared',
  'pesquisa-ajax': 'shared',
  relatorio: 'shared',
  'radar-ajax': 'radar',
  'tarefas-ajax': 'tarefas',
};

/** Áreas confirmadas em HAR (references/caminhos.json); as daqui de cima prevalecem. */
const CAMINHOS = (() => {
  const arq = path.join(DIR_SKILL, 'references', 'caminhos.json');
  const extra = fs.existsSync(arq) ? JSON.parse(fs.readFileSync(arq, 'utf8')) : {};
  delete extra._comentario;
  return { ...extra, ...CAMINHOS_BASE };
})();

/** Infraestrutura do fornecedor, não dados do laboratório: nunca, nem com --permitir-gravacao. */
const MODULOS_PROIBIDOS = new Set(['logsistema', 'baixabackup', 'autenticar', 'logoff']);

/** Palavras (camelCase) que indicam gravação ou efeito fora do apLIS. */
const PALAVRAS_GRAVACAO = new Set([
  'salvar', 'excluir', 'inserir', 'insere', 'delete', 'deletar', 'enviar', 'envio', 'gerar',
  'cancelar', 'liberar', 'inativar', 'reativar', 'girar', 'atualizar', 'atualiza', 'desbloquear',
  'entregar', 'receber', 'unificar', 'unificarpac', 'expurgo', 'alterar', 'recalcular', 'revogar',
  'associa', 'associar', 'baixa', 'concluir', 'importar', 'solicita', 'solicitar', 'exportar',
  'imprimir', 'escanear', 'etiqueta', 'vencimento', 'jogar', 'conferir', 'ativar', 'copiar',
]);
/** Gravam (ou não se sabe) mesmo sem palavra óbvia no nome. */
const FUNCOES_GRAVACAO = new Set([
  'laudo.validar', 'ocr.extrairDadosAdmissao', 'admissao-ajax.autorizacaoPedido', 'admissao-ajax.autorizacaoVerificar',
  'faturamento-ajax.recursoGuiaInteira', 'intargos.lacenexp', 'fortes.exportardwn', 'histo-ajax.cor', 'histo-ajax.sca', 'histo-ajax.pro', 'imuno-ajax.rea',
  'tarefas-ajax.atender', 'tarefas-ajax.finalizar']);

function nomeModulo(modulo) {
  return modulo.split('/').pop().replace(/\.php$/, '');
}

function ehGravacao(modulo, funcao) {
  if (!funcao) return false;
  const chave = `${nomeModulo(modulo)}.${funcao}`;
  if (FUNCOES_GRAVACAO.has(chave)) return true;
  if (/^(rea|cor|sca|pro)[A-Z]/.test(funcao)) return true;
  if (/(Salvar|Excluir)/.test(funcao) || /^salvar|^excluir/.test(funcao)) return true;
  const palavras = funcao.split(/(?=[A-Z])/).map((p) => p.toLowerCase());
  return palavras.some((p) => PALAVRAS_GRAVACAO.has(p));
}

function resolverCaminho(modulo) {
  const limpo = modulo.replace(/^\/?(areas\/)?/, '').replace(/\.php$/, '');
  if (limpo.includes('/')) return `/areas/${limpo}.php`;
  const area = CAMINHOS[limpo];
  if (!area) {
    throw new Error(
      `Caminho de "${limpo}" desconhecido. Passe "area/${limpo}" (áreas vistas: admissao, ajuda, arquivo, ` +
        'atendimento, cadastro, captura, citologia, estoque, expedicao, faturamento, histotecnica, imuno, ' +
        'indicador, insights, macroscopia, microscopia, mobile, ocorrencia, radar, recursos, rede, shared, ' +
        'tarefas, triagem). "movimento" e "questionario" existem em duas áreas: passe a área. ' +
        'HTTP 404 = área errada.',
    );
  }
  return `/areas/${area}/${limpo}.php`;
}

function lerEnv() {
  const env = {};
  if (fs.existsSync(ARQ_ENV)) {
    for (const linha of fs.readFileSync(ARQ_ENV, 'utf8').split(/\r?\n/)) {
      const m = /^\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$/.exec(linha);
      if (m) env[m[1]] = m[2].replace(/^(['"])(.*)\1$/, '$2');
    }
  }
  const valor = (k) => (process.env[k] ?? env[k] ?? '').trim() || undefined;
  return {
    url: (valor('APLIS_WEB_URL') ?? 'https://lab.aplis.inf.br').replace(/\/+$/, ''),
    usuario: valor('APLIS_WEB_USUARIO') ?? valor('APLIS_USUARIO'),
    senha: valor('APLIS_WEB_SENHA') ?? valor('APLIS_SENHA'),
  };
}

/** Igual ao `encriptar` do js/index.js do apLIS: CryptoJS.AES (CBC, PKCS7), chave e IV em hex. */
function encriptar(texto, chaveHex, ivHex) {
  const chave = Buffer.from(chaveHex, 'hex');
  const cifra = crypto.createCipheriv(`aes-${chave.length * 8}-cbc`, chave, Buffer.from(ivHex, 'hex'));
  return Buffer.concat([cifra.update(texto, 'utf8'), cifra.final()]).toString('base64');
}

class Sessao {
  constructor(cfg) {
    this.cfg = cfg;
    this.cookies = new Map();
    this.au = null;
  }

  async http(caminho, { form, query } = {}) {
    const url = new URL(this.cfg.url + caminho);
    for (const [k, v] of Object.entries(query ?? {})) url.searchParams.set(k, String(v));
    const resp = await fetch(url, {
      method: form ? 'POST' : 'GET',
      body: form ? new URLSearchParams(Object.entries(form).map(([k, v]) => [k, String(v)])).toString() : undefined,
      headers: {
        Cookie: [...this.cookies].map(([k, v]) => `${k}=${v}`).join('; '),
        ...(form ? { 'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8' } : {}),
      },
      redirect: 'manual',
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    for (const sc of resp.headers.getSetCookie?.() ?? []) {
      const [par] = sc.split(';');
      const i = par.indexOf('=');
      if (i > 0) this.cookies.set(par.slice(0, i).trim(), par.slice(i + 1).trim());
    }
    return resp;
  }

  async login() {
    if (fs.existsSync(ARQ_RECUSA)) {
      const quando = Number(fs.readFileSync(ARQ_RECUSA, 'utf8'));
      const falta = quando + ESPERA_APOS_RECUSA_MS - Date.now();
      if (falta > 0) {
        throw new Error(
          `Login recusado há pouco — nova tentativa liberada em ${Math.ceil(falta / 60000)} min ` +
            `(recusas seguidas ativam captcha). Confira as credenciais em ${ARQ_ENV}.`,
        );
      }
    }
    const { usuario, senha } = this.cfg;
    if (!usuario || !senha) throw new Error(`Credenciais ausentes: preencha APLIS_WEB_USUARIO e APLIS_WEB_SENHA em ${ARQ_ENV}.`);

    const html = await (await this.http('/index.php')).text();
    const campo = (id) => {
      const m = new RegExp(`id="${id}"\\s+value="([^"]*)"`).exec(html);
      if (!m) throw new Error(`Campo #${id} ausente na página de login — o site mudou?`);
      return m[1];
    };
    const ck = campo('ck');
    const ci = campo('ci');
    const au = campo('auth_token');

    // Aceite da política de cookies (LGPD) que o site envia antes do login.
    await this.http('/areas/shared/autenticar.php', { query: { f: 'prosseguir' }, form: { Prosseguir: 1 } });

    const resp = await this.http('/areas/shared/autenticar.php', {
      form: { l: encriptar(usuario, ck, ci), s: encriptar(senha, ck, ci), t: au, w: 1280, f: '', c: '' },
    });
    const corpo = jsonOuNull(await resp.text());
    if (!corpo?.sucesso) {
      fs.writeFileSync(ARQ_RECUSA, String(Date.now()));
      const motivo = corpo?.tfa ? 'pede 2FA' : corpo?.vc ? 'captcha ativado' : corpo?.msg || `HTTP ${resp.status}`;
      throw new Error(`Login recusado (${motivo}). Não repita sem conferir as credenciais.`);
    }
    fs.rmSync(ARQ_RECUSA, { force: true });
    this.au = au;
  }

  async logout() {
    if (!this.au) return;
    await this.http('/areas/shared/logoff.php').catch(() => undefined);
    this.au = null;
  }

  async chamar({ modulo, funcao, params = {}, get = false }) {
    const caminho = resolverCaminho(modulo);
    const query = { ...(funcao ? { f: funcao } : {}), ...(get ? { ...params, au: this.au } : {}) };
    const resp = await this.http(caminho, get ? { query } : { query, form: { au: this.au, ...params } });
    if (resp.status >= 300 && resp.status < 400) throw new Error(`${caminho}: HTTP ${resp.status} (sessão recusada)`);
    if (resp.status !== 200) throw new Error(`${caminho}${funcao ? `?f=${funcao}` : ''}: HTTP ${resp.status}${resp.status === 404 ? ' — área/módulo errado?' : ''}`);
    return resp;
  }
}

function jsonOuNull(texto) {
  try {
    return JSON.parse(texto);
  } catch {
    return null;
  }
}

function nomeArquivoResposta(resp, padrao) {
  const cd = resp.headers.get('content-disposition') ?? '';
  const m = /filename\*?=(?:UTF-8'')?"?([^";]+)"?/i.exec(cd);
  return m ? decodeURIComponent(m[1]) : padrao;
}

function dirSaida() {
  const d = path.join(os.tmpdir(), 'aplis-site-interno');
  fs.mkdirSync(d, { recursive: true });
  return d;
}

/** Converte a resposta em { json } ou { arquivo } (binário, texto grande ou --saida). */
async function interpretar(resp, passo) {
  const tipo = (resp.headers.get('content-type') ?? '').split(';')[0].trim();
  const texto = tipo.startsWith('text/') || tipo.includes('json') || tipo === '';
  const buf = Buffer.from(await resp.arrayBuffer());
  if (texto && !passo.saida) {
    const str = buf.toString('utf8');
    const json = jsonOuNull(str);
    if (json !== null) return { json };
    if (str.length <= LIMITE_TEXTO_STDOUT) return { texto: str };
  }
  const destino =
    passo.saida ??
    path.join(dirSaida(), nomeArquivoResposta(resp, `${nomeModulo(passo.modulo)}_${passo.funcao ?? 'pagina'}_${Date.now()}${texto ? '.html' : ''}`));
  fs.mkdirSync(path.dirname(path.resolve(destino)), { recursive: true });
  fs.writeFileSync(destino, buf);
  return { arquivo: path.resolve(destino), tipo, bytes: buf.length };
}

/** "{{0.arquivo}}" → campo do resultado JSON do passo 0. */
function substituir(valor, resultados) {
  if (typeof valor !== 'string') return valor;
  return valor.replace(/\{\{(\d+)\.([\w.]+)\}\}/g, (_, i, campo) => {
    let v = resultados[Number(i)]?.json;
    for (const k of campo.split('.')) v = v?.[k];
    if (v === undefined) throw new Error(`{{${i}.${campo}}} não existe no resultado do passo ${i}`);
    return String(v);
  });
}

function catalogo(filtro) {
  const j = JSON.parse(fs.readFileSync(path.join(DIR_SKILL, 'references', 'endpoints.json'), 'utf8'));
  const linhas = [];
  for (const [mod, funcoes] of Object.entries(j)) {
    const area = CAMINHOS[mod] ? `${CAMINHOS[mod]}/${mod}` : `?/${mod}`;
    for (const f of funcoes) {
      const linha = `${area}\t${f}\t${MODULOS_PROIBIDOS.has(mod) ? 'PROIBIDO' : ehGravacao(mod, f) ? 'gravação' : 'leitura'}`;
      if (!filtro || linha.toLowerCase().includes(filtro.toLowerCase())) linhas.push(linha);
    }
  }
  console.log(linhas.join('\n'));
  console.error(`\n(${linhas.length} função(ões); "?" = área não confirmada)`);
}

function lerArgs(argv) {
  const opcoes = { get: false, permitirGravacao: false };
  const posicionais = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--get') opcoes.get = true;
    else if (a === '--permitir-gravacao') opcoes.permitirGravacao = true;
    else if (a === '--saida') opcoes.saida = argv[++i];
    else if (a === '--passos') opcoes.passos = argv[++i];
    else if (a === '--catalogo') opcoes.catalogo = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : '';
    else posicionais.push(a);
  }
  return { opcoes, posicionais };
}

async function main() {
  const { opcoes, posicionais } = lerArgs(process.argv.slice(2));
  if (opcoes.catalogo !== undefined) return catalogo(opcoes.catalogo);

  let passos;
  if (opcoes.passos) {
    passos = JSON.parse(opcoes.passos);
    if (!Array.isArray(passos)) throw new Error('--passos espera um array JSON');
  } else {
    const [modulo, funcao, ...pares] = posicionais;
    if (!modulo || !funcao) {
      throw new Error('Uso: node aplis.mjs <modulo> <funcao|-> [param=valor ...] [--get] [--saida arq]  |  --passos \'[...]\'  |  --catalogo [filtro]');
    }
    const params = {};
    for (const par of pares) {
      const i = par.indexOf('=');
      if (i <= 0) throw new Error(`Parâmetro "${par}" sem "=" (use nome=valor; vazio: nome=)`);
      params[par.slice(0, i)] = par.slice(i + 1);
    }
    passos = [{ modulo, funcao, params, get: opcoes.get, saida: opcoes.saida }];
  }

  // Confere tudo antes de abrir a sessão.
  for (const p of passos) {
    if (p.funcao === '-') p.funcao = undefined;
    const mod = nomeModulo(p.modulo ?? '');
    if (MODULOS_PROIBIDOS.has(mod)) throw new Error(`RECUSADO: "${mod}" é infraestrutura do fornecedor (logs/backup/sessão) — fora do escopo.`);
    // getTarefa com AtualizaLido=1 (o padrão da tela) marca a tarefa como lida para o destinatário.
    if (mod === 'tarefas-ajax' && p.funcao === 'getTarefa') {
      p.params = { AtualizaLido: '0', ...p.params };
      if (String(p.params.AtualizaLido) !== '0' && !opcoes.permitirGravacao) {
        throw new Error('RECUSADO: getTarefa com AtualizaLido≠0 marca a tarefa como lida. Use AtualizaLido=0.');
      }
    }
    if (ehGravacao(p.modulo, p.funcao) && !opcoes.permitirGravacao) {
      throw new Error(
        `RECUSADO: ${mod}.${p.funcao} parece gravar (ou ter efeito fora do apLIS). Gravação pelo site passa por fora ` +
          'das validações da API e o log registra o usuário da skill, não o operador. Só com autorização explícita ' +
          'do usuário para esta chamada, e então com --permitir-gravacao.',
      );
    }
    resolverCaminho(p.modulo);
  }

  const sessao = new Sessao(lerEnv());
  const resultados = [];
  try {
    await sessao.login();
    for (const p of passos) {
      const params = Object.fromEntries(Object.entries(p.params ?? {}).map(([k, v]) => [k, substituir(v, resultados)]));
      const resp = await sessao.chamar({ ...p, params });
      resultados.push(await interpretar(resp, p));
    }
  } finally {
    await sessao.logout();
  }

  const saida = resultados.map((r) => r.json ?? r.texto ?? { arquivo: r.arquivo, tipo: r.tipo, bytes: r.bytes });
  console.log(JSON.stringify(passos.length === 1 ? saida[0] : saida, null, 2));
}

main().catch((e) => {
  console.error(e.message);
  process.exit(1);
});
