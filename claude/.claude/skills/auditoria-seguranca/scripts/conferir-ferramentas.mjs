/**
 * Diz quais ferramentas externas da auditoria estão instaladas nesta máquina, e em que versão.
 *
 * Só chama `<ferramenta> --version`: não instala, não atualiza e não acessa a rede. Avisa quando o Trivy é de uma
 * das versões comprometidas em março de 2026 (GHSA-69fq-xp46-6x23).
 *
 * Uso: node <pasta-da-skill>/scripts/conferir-ferramentas.mjs
 */
import { spawnSync } from 'node:child_process';

const FERRAMENTAS = [
  { nome: 'trivy', comando: 'trivy --version', para: 'dependências, segredos e configuração (roda na máquina)' },
  { nome: 'nuclei', comando: 'nuclei -version', para: 'aplicação no ar (só com alvo autorizado)' },
  { nome: 'skillspector', comando: 'skillspector --version', para: 'skills e agentes de terceiros (use --no-llm)' },
  { nome: 'uv', comando: 'uv --version', para: 'instalar o SkillSpector com o Python 3.13' },
  { nome: 'docker', comando: 'docker --version', para: 'exigido pelo Strix' },
  { nome: 'strix', comando: 'strix --version', para: 'exploração ativa (manda código a um modelo externo; só com homologação e autorização)' },
  { nome: 'npm', comando: 'npm --version', para: 'npm audit (projetos Node)' },
  { nome: 'pip-audit', comando: 'pip-audit --version', para: 'dependências de projetos Python' },
];

const TRIVY_COMPROMETIDO = ['0.69.4', '0.69.5', '0.69.6'];

let aviso = false;
for (const f of FERRAMENTAS) {
  const r = spawnSync(f.comando, { shell: true, encoding: 'utf8', timeout: 15_000 }); // 15 s: um --version leva menos de 1 s; mais que isso é binário travado, e conta como ausente
  const saida = `${r.stdout ?? ''}\n${r.stderr ?? ''}`;
  const versao = r.status === 0 || /\d+\.\d+\.\d+/.test(saida) ? /\d+\.\d+\.\d+/.exec(saida)?.[0] : null;
  if (r.error || (r.status !== 0 && !versao)) {
    console.log(`AUSENTE   ${f.nome.padEnd(13)} ${f.para}`);
    continue;
  }
  console.log(`INSTALADO ${f.nome.padEnd(13)} ${versao ?? '(versão não identificada)'}  ${f.para}`);
  if (f.nome === 'trivy' && TRIVY_COMPROMETIDO.includes(versao)) {
    aviso = true;
    console.log(`ATENÇÃO   trivy ${versao} é uma das versões comprometidas (GHSA-69fq-xp46-6x23): não rode, troque o binário e rotacione o que esta máquina alcança`);
  }
}
console.log('\nFerramenta ausente não impede a auditoria: o relatório registra o que deixou de ser coberto.');
process.exitCode = aviso ? 1 : 0;
