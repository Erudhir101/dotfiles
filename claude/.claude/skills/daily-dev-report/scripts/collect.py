#!/usr/bin/env python3
"""Coleta os dados do relatório diário de um desenvolvedor.

Fontes:
  1. Sessões do Claude Code (~/.claude/projects/**/*.jsonl): tempo ativo do agente,
     tokens, repositórios (cwd), branches e prompts.
  2. Git de cada repositório tocado: commits do dev na janela, se foram enviados
     ao remoto e se já estão na branch principal (= em produção).
  3. gh (opcional): PRs do dev e estado (aberto / mergeado).

Saída: JSON em stdout (ou --out). Não escreve nada nos repositórios.
"""
import argparse, json, os, re, subprocess, sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Limites do que vai para o JSON. Os prompts só servem para o modelo entender *qual* era a tarefa;
# guardar pouco reduz o risco de dados sensíveis (pacientes, clientes, segredos) saírem da máquina.
PROMPT_CHARS = 300      # caracteres guardados de cada prompt
PROMPTS_PER_SESSION = 8 # prompts guardados por sessão
PR_LIMIT = 30           # PRs consultados por repo


def run_full(cmd, cwd=None, timeout=30):
    """Roda um comando e devolve (código, stdout, erro). Nunca levanta exceção:
    comando ausente ou estouro de tempo viram código != 0 com o motivo em `erro`."""
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except FileNotFoundError:
        return 127, "", f"comando não encontrado: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, "", f"tempo esgotado ({timeout}s): {' '.join(cmd[:3])}"
    except Exception as ex:
        return 1, "", f"{type(ex).__name__}: {ex}"


def run(cmd, cwd=None, timeout=30):
    """Atalho para consultas em que falha e "vazio" significam a mesma coisa
    (ex.: `git rev-parse --verify` só interessa pelo código de saída)."""
    rc, out, _ = run_full(cmd, cwd, timeout)
    return rc, out


def short_err(err, limit=200):
    # só a primeira linha, curta: o JSON vai para o relatório e não deve carregar logs inteiros
    return (err.splitlines() or [""])[0][:limit]


def parse_ts(s):
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None


# Texto colado (logs, e-mails, saídas de comando) e blocos de sistema não dizem *qual* era a tarefa
# e são onde aparecem IPs, tokens e dados de pacientes. Fica só o que o dev digitou.
PASTED_BLOCK = re.compile(r"<(pasted_content|system-reminder|command-[a-z-]+|local-command-[a-z-]+)\b[^>]*>.*?</\1>", re.S)
PASTED_OPEN = re.compile(r"<(pasted_content|system-reminder)\b.*", re.S)  # bloco cortado sem fechamento
# Dados que identificam pessoas ou infraestrutura, mesmo digitados à mão: trocados por marcadores.
MASKS = [
    (re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"), "[e-mail]"),
    (re.compile(r"\b\w+://\S+"), "[url]"),
    (re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b"), "[ip]"),
    (re.compile(r"\b(?:[0-9a-fA-F]{1,4}:){2,7}[0-9a-fA-F]{1,4}\b"), "[ip]"),
    (re.compile(r"\b[\w-]+(?:\.[\w-]+)*\.(?:com|net|org|br|io|app|cloud)(?:\.br)?\b", re.I), "[host]"),
    (re.compile(r"\d[\d.\-/]{5,}\d"), "[número]"),  # CPF, requisição, telefone, datas longas
]
NOT_A_PROMPT = ("<", "Caveat:", "[Request interrupted", "This session is being continued")


def clean_prompt(t):
    """Devolve só o texto digitado pelo dev, com o conteúdo colado trocado por um marcador."""
    t = PASTED_BLOCK.sub(lambda m: "[conteúdo colado]" if m.group(1) == "pasted_content" else "", t)
    t = PASTED_OPEN.sub("[conteúdo colado]", t)
    t = " ".join(t.split())
    if not t or t.startswith(NOT_A_PROMPT):
        return ""
    for rx, mark in MASKS:
        t = rx.sub(mark, t)
    if t == "[conteúdo colado]":
        return ""  # só uma colagem, sem texto do dev: não diz nada sobre a tarefa
    return t


def text_of(msg):
    c = (msg or {}).get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
    return ""


def load_sessions(claude_dir, since, until, idle_gap):
    sessions = {}
    for f in Path(claude_dir).glob("*/*.jsonl"):
        if f.stat().st_mtime < since.timestamp():
            continue  # arquivo sem nenhuma escrita na janela
        try:
            lines = f.read_text(errors="ignore").splitlines()
        except Exception:
            continue
        for line in lines:
            try:
                e = json.loads(line)
            except Exception:
                continue
            ts = parse_ts(e.get("timestamp", "")) if e.get("timestamp") else None
            if not ts or not (since <= ts <= until):
                continue
            sid = e.get("sessionId") or f.stem
            s = sessions.setdefault(sid, {
                "session_id": sid, "events": [], "cwds": defaultdict(int), "branches": set(),
                "prompts": [], "tokens_in": 0, "tokens_out": 0, "assistant_msgs": 0})
            s["events"].append(ts)
            if e.get("cwd"):
                s["cwds"][e["cwd"]] += 1
            if e.get("gitBranch"):
                s["branches"].add(e["gitBranch"])
            if e.get("type") == "user" and not e.get("isMeta") and not e.get("isSidechain"):
                t = clean_prompt(text_of(e.get("message")))
                if t:
                    s["prompts"].append(t[:PROMPT_CHARS])
            if e.get("type") == "assistant":
                s["assistant_msgs"] += 1
                u = (e.get("message") or {}).get("usage") or {}
                s["tokens_in"] += u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
                s["tokens_out"] += u.get("output_tokens", 0)
    out = []
    gap = timedelta(minutes=idle_gap)
    for s in sessions.values():
        ev = sorted(s["events"])
        # tempo ativo = soma dos intervalos entre eventos, ignorando pausas maiores que idle_gap
        active = sum((b - a for a, b in zip(ev, ev[1:]) if b - a <= gap), timedelta())
        top_cwd = max(s["cwds"], key=s["cwds"].get) if s["cwds"] else None
        out.append({
            "session_id": s["session_id"], "start": ev[0].isoformat(), "end": ev[-1].isoformat(),
            "wall_minutes": round((ev[-1] - ev[0]).total_seconds() / 60, 1),
            "active_minutes": round(active.total_seconds() / 60, 1),
            "cwd": top_cwd, "branches": sorted(s["branches"]),
            "assistant_msgs": s["assistant_msgs"], "tokens_in": s["tokens_in"], "tokens_out": s["tokens_out"],
            "prompts": s["prompts"][:PROMPTS_PER_SESSION], "prompt_count": len(s["prompts"]),
        })
    return sorted(out, key=lambda x: x["start"])


def default_branch(repo):
    rc, out = run(["git", "symbolic-ref", "--short", "refs/remotes/origin/HEAD"], repo)
    if rc == 0 and out:
        return out.replace("origin/", "", 1)
    for b in ("main", "master"):
        if run(["git", "rev-parse", "--verify", f"origin/{b}"], repo)[0] == 0 or \
           run(["git", "rev-parse", "--verify", b], repo)[0] == 0:
            return b
    return "main"


def repo_report(repo, since, until, global_emails, fetch, use_gh):
    warnings = []
    # O e-mail do autor pode ser configurado por repositório (git config --local), diferente do global.
    # Usar só o global descarta todos os commits desses repos e gera um falso "agente sem commit".
    _, local_email = run(["git", "config", "--get", "user.email"], repo)
    emails = set(global_emails)
    if local_email:
        emails.add(local_email.lower())

    fetch_status = "desativado (--no-fetch)"
    if fetch:
        rc, _, err = run_full(["git", "fetch", "--quiet", "--prune"], repo, timeout=60)
        fetch_status = "ok" if rc == 0 else f"falhou: {short_err(err) or f'código {rc}'}"
        if rc != 0:
            warnings.append("git fetch falhou: o status 'em produção' pode estar defasado.")
    base = default_branch(repo)
    base_ref = f"origin/{base}" if run(["git", "rev-parse", "--verify", f"origin/{base}"], repo)[0] == 0 else base
    rc, name = run(["git", "config", "--get", "remote.origin.url"], repo)
    cmd = ["git", "log", "--all", f"--since={since.isoformat()}", f"--until={until.isoformat()}",
           "--format=%H%x1f%aI%x1f%ae%x1f%s"]
    rc, log, err = run_full(cmd, repo)
    if rc != 0:
        warnings.append(f"git log falhou ({short_err(err)}): commits deste repo não foram lidos.")
        log = ""
    if not emails:
        # Sem saber quem é o dev, contar todos os autores atribuiria a ele o trabalho dos colegas.
        warnings.append("Nenhum e-mail git do dev (global ou do repo): commits não foram contados. Use --email.")
        log = ""
    commits = []
    for line in log.splitlines():
        h, when, mail, subj = (line.split("\x1f") + ["", "", "", ""])[:4]
        if mail.lower() not in emails:
            continue
        merged = run(["git", "merge-base", "--is-ancestor", h, base_ref], repo)[0] == 0
        _, remotes = run(["git", "branch", "-r", "--contains", h], repo)
        pushed = bool(remotes.strip())
        _, locs = run(["git", "branch", "--contains", h, "--format=%(refname:short)"], repo)
        commits.append({"sha": h[:8], "when": when, "subject": subj, "branches": locs.split()[:3],
                        "status": "em_producao" if merged else ("enviado_sem_merge" if pushed else "apenas_local")})
    _, cur = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], repo)
    _, dirty = run(["git", "status", "--porcelain"], repo)
    _, ahead = run(["git", "rev-list", "--count", f"{base_ref}..HEAD"], repo)
    prs = []
    # "ok" com lista vazia = não há PRs; qualquer outro valor = não deu para saber.
    if not use_gh:
        gh_status = "desativado (--no-gh)"
    elif not name:
        gh_status = "sem remoto origin"
    else:
        # PR_LIMIT: um dev raramente mexe em mais de 30 PRs de um repo no mesmo dia
        rc, out, err = run_full(["gh", "pr", "list", "--author", "@me", "--state", "all", "--limit", str(PR_LIMIT),
                                 "--search", f"updated:>={since.date().isoformat()}",
                                 "--json", "number,title,state,isDraft,mergedAt,headRefName,url"], repo, timeout=40)
        if rc != 0:
            gh_status = f"falhou: {short_err(err) or f'código {rc}'}"
            warnings.append("gh falhou: a lista de PRs deste repo está incompleta (não é o mesmo que 'nenhum PR').")
        else:
            try:
                prs = json.loads(out) if out else []
                gh_status = "ok"
            except json.JSONDecodeError:
                gh_status = "falhou: resposta do gh não é JSON"
                warnings.append("gh devolveu uma resposta inválida: a lista de PRs deste repo está incompleta.")
    return {"repo": os.path.basename(repo), "path": repo, "remote": name, "default_branch": base,
            "current_branch": cur, "uncommitted_files": len(dirty.splitlines()),
            "commits_ahead_of_default": int(ahead or 0), "commits": commits, "prs": prs,
            "author_emails": sorted(emails), "fetch_status": fetch_status, "gh_status": gh_status,
            "warnings": warnings}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=24, help="tamanho da janela terminando agora (padrão 24h)")
    ap.add_argument("--since"); ap.add_argument("--until")
    ap.add_argument("--claude-dir", default=os.path.expanduser("~/.claude/projects"))
    ap.add_argument("--email", action="append", help="e-mail(s) git do dev; padrão: git config user.email")
    ap.add_argument("--idle-gap", type=float, default=5, help="minutos de pausa que deixam de contar como trabalho")
    ap.add_argument("--no-fetch", action="store_true"); ap.add_argument("--no-gh", action="store_true")
    ap.add_argument("--extra-repo", action="append", default=[], help="repo adicional fora das sessões")
    ap.add_argument("--out")
    a = ap.parse_args()

    until = parse_ts(a.until) if a.until else datetime.now(timezone.utc)
    since = parse_ts(a.since) if a.since else until - timedelta(hours=a.hours)
    if since.tzinfo is None: since = since.astimezone()
    if until.tzinfo is None: until = until.astimezone()

    emails = [e.lower() for e in (a.email or [])]
    if not emails:
        _, e = run(["git", "config", "--global", "user.email"])
        emails = [e.lower()] if e else []
    _, dev_name = run(["git", "config", "--global", "user.name"])
    notes = []
    if not emails:
        notes.append("Sem e-mail git global: só os repos com user.email próprio terão commits contados.")

    sessions = load_sessions(a.claude_dir, since, until, a.idle_gap)
    repos = {}
    no_repo = []
    for s in sessions:
        cwd = s["cwd"]
        top = ""
        if cwd and os.path.isdir(cwd):
            rc, top = run(["git", "rev-parse", "--show-toplevel"], cwd)
            if rc != 0: top = ""
        s["repo_root"] = top or None
        if top:
            repos.setdefault(top, []).append(s)
        else:
            no_repo.append(s)
    for extra in a.extra_repo:
        if os.path.isdir(extra): repos.setdefault(os.path.abspath(extra), [])

    result_repos = []
    for root, sess in repos.items():
        rep = repo_report(root, since, until, emails, not a.no_fetch, not a.no_gh)
        rep["sessions"] = len(sess)
        rep["active_minutes"] = round(sum(x["active_minutes"] for x in sess), 1)
        rep["tokens_out"] = sum(x["tokens_out"] for x in sess)
        result_repos.append(rep)

    total_active = round(sum(s["active_minutes"] for s in sessions), 1)
    data = {
        "developer": {"name": dev_name,
                      "emails": sorted(set(emails) | {m for r in result_repos for m in r["author_emails"]})},
        "window": {"since": since.isoformat(), "until": until.isoformat()},
        "totals": {"sessions": len(sessions), "agent_active_minutes": total_active,
                   "agent_active_hours": round(total_active / 60, 2),
                   "tokens_out": sum(s["tokens_out"] for s in sessions),
                   "repos": len(result_repos),
                   "commits": sum(len(r["commits"]) for r in result_repos),
                   "commits_em_producao": sum(1 for r in result_repos for c in r["commits"] if c["status"] == "em_producao")},
        "repos": result_repos,
        "sessions_without_repo": [{k: s[k] for k in ("cwd", "active_minutes", "prompts")} for s in no_repo],
        "sessions": sessions,
        "notes": notes + ([] if sessions else ["Nenhuma sessão do Claude Code encontrada na janela."])
                 + [f"[{r['repo']}] {w}" for r in result_repos for w in r["warnings"]],
    }
    js = json.dumps(data, ensure_ascii=False, indent=2)
    if a.out: Path(a.out).write_text(js)
    else: print(js)


if __name__ == "__main__":
    main()
