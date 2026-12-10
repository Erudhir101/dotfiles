#!/usr/bin/env python3
# Antigravity CLI statusLine (adaptado do Claude Code statusline.py).
# Exibe modelo, diretório, branch git, contexto, custo, cota/reset e atividade.
# Cores da paleta Catppuccin Mocha (alinhada ao starship nos dotfiles).
from datetime import datetime, timezone
import json
import os
import re
import subprocess
import sys
import unicodedata


def rgb(hex_color):
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return f"\033[38;2;{r};{g};{b}m"


BLUE = rgb("89b4fa")
PEACH = rgb("fab387")
GREEN = rgb("a6e3a1")
YELLOW = rgb("f9e2af")
RED = rgb("f38ba8")
TEAL = rgb("94e2d5")
MAUVE = rgb("cba6f7")
OVERLAY0 = rgb("6c7086")
BOLD = "\033[1m"
RESET = "\033[0m"

try:
    data = json.load(sys.stdin)
except Exception:
    data = {}

model_info = data.get("model")
if isinstance(model_info, dict):
    model = model_info.get("display_name") or model_info.get("name") or model_info.get("id") or "?"
    model_match_str = f"{model_info.get('id') or ''} {model}".lower()
elif isinstance(model_info, str) and model_info:
    model = model_info
    model_match_str = model.lower()
else:
    model = "?"
    model_match_str = ""

workspace = data.get("workspace") or {}
cwd = (
    data.get("cwd")
    or workspace.get("current_dir")
    or workspace.get("root")
    or os.getcwd()
)
home = os.path.expanduser("~")
display_dir = cwd
if display_dir.startswith(home):
    display_dir = "~" + display_dir[len(home):]
dir_name = os.path.basename(display_dir.rstrip("/")) or display_dir


def git_branch(path):
    try:
        result = subprocess.run(
            ["git", "--no-optional-locks", "-C", path, "branch", "--show-current"],
            capture_output=True,
            text=True,
            timeout=0.5,
        )
        if result.returncode == 0:
            return result.stdout.strip() or None
    except Exception:
        pass
    return None


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


ANSI_RE = re.compile(r"\033\[[0-9;]*m")


def visible_len(text):
    plain = ANSI_RE.sub("", text)
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in plain)


def truncate_text(text, max_chars):
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    if max_chars == 1:
        return "…"
    return text[: max_chars - 1] + "…"


def pct_color(pct):
    if pct < 50:
        return GREEN
    elif pct < 80:
        return YELLOW
    return RED


def mini_bar(pct):
    blocks = "▁▂▃▄▅▆▇█"
    idx = max(0, min(len(blocks) - 1, round(pct / 100.0 * (len(blocks) - 1))))
    return blocks[idx]


def fmt_tokens(n):
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}".rstrip("0").rstrip(".") + "M"
    if n >= 100_000:
        return f"{round(n / 1_000)}k"
    if n >= 1_000:
        return f"{n / 1_000:.1f}".rstrip("0").rstrip(".") + "k"
    return str(int(n))


def fmt_duration(seconds):
    if not is_number(seconds) or seconds <= 0:
        return None
    total = int(seconds)
    days, rem = divmod(total, 86400)
    hours, rem = divmod(rem, 3600)
    mins = rem // 60
    if days > 0:
        return f"{days}d{hours}h" if hours > 0 else f"{days}d"
    if hours > 0:
        return f"{hours}h{mins}m" if mins > 0 else f"{hours}h"
    if mins > 0:
        return f"{mins}m"
    return "<1m"


def parse_reset_seconds(entry):
    secs = entry.get("reset_in_seconds")
    if is_number(secs) and secs > 0:
        return secs
    reset_time = entry.get("reset_time")
    if isinstance(reset_time, str) and reset_time:
        try:
            dt = datetime.fromisoformat(reset_time.replace("Z", "+00:00"))
            delta = (dt - datetime.now(timezone.utc)).total_seconds()
            if delta > 0:
                return delta
        except Exception:
            pass
    return None


def short_bucket_label(bucket_id):
    low = bucket_id.lower()
    if "5h" in low or "hour" in low or "session" in low:
        return "5h"
    if "week" in low or "7d" in low:
        return "7d"
    if "day" in low or "24h" in low or "1d" in low:
        return "1d"
    for prefix in ("gemini-", "claude-", "gpt-", "openai-"):
        if low.startswith(prefix):
            return bucket_id[len(prefix):]
    return bucket_id


def extract_quota_items(quota_map, model_str):
    if not isinstance(quota_map, dict):
        return [], []
    entries = []
    for bucket_id, entry in quota_map.items():
        if not isinstance(entry, dict) or entry.get("disabled"):
            continue
        rem_frac = entry.get("remaining_fraction")
        rem_amt = entry.get("remaining_amount")
        used_pct = max(0, min(100, round((1.0 - rem_frac) * 100))) if is_number(rem_frac) else None
        rem_num = rem_amt if is_number(rem_amt) else None
        if used_pct is None and rem_num is None:
            continue
        reset_str = fmt_duration(parse_reset_seconds(entry))
        entries.append((bucket_id, used_pct, rem_num, reset_str))

    if len(entries) > 1 and model_str:
        for family in ("gemini", "claude", "gpt", "openai"):
            if family in model_str:
                matched = [e for e in entries if family in e[0].lower()]
                if matched:
                    entries = matched
                break
        if len(entries) > 1:
            for tier in ("flash", "pro"):
                if tier in model_str:
                    matched = [e for e in entries if tier in e[0].lower()]
                    if matched:
                        entries = matched
                    break

    full_items = []
    compact_items = []
    single = len(entries) == 1
    for bucket_id, used_pct, rem_num, reset_str in entries:
        reset_part = f" {OVERLAY0}({reset_str}){RESET}" if reset_str else ""
        if used_pct is not None:
            color = pct_color(used_pct)
            if single:
                base = f"{color}{mini_bar(used_pct)} {used_pct}%{RESET}"
            else:
                label = short_bucket_label(bucket_id)
                base = f"{color}{label}:{used_pct}%{RESET}"
        else:
            amt_str = f"{rem_num:g}"
            if single:
                base = f"{TEAL}quota:{amt_str}{RESET}"
            else:
                label = short_bucket_label(bucket_id)
                base = f"{TEAL}{label}:{amt_str}{RESET}"
        full_items.append(f"{base}{reset_part}")
        compact_items.append(base)
    return full_items, compact_items


vcs = data.get("vcs") if isinstance(data.get("vcs"), dict) else {}
branch = vcs.get("branch") or workspace.get("active_branch") or git_branch(cwd)
dirty = bool(vcs.get("dirty"))

ctx = data.get("context_window") if isinstance(data.get("context_window"), dict) else {}
total_input = ctx.get("total_input_tokens") if is_number(ctx.get("total_input_tokens")) else None
total_output = ctx.get("total_output_tokens") if is_number(ctx.get("total_output_tokens")) else None
used_tokens = ctx.get("used_tokens") if is_number(ctx.get("used_tokens")) else None
total_limit = ctx.get("total_limit") or ctx.get("context_window_size")
total_limit = total_limit if is_number(total_limit) and total_limit > 0 else None
used_pct = ctx.get("used_percentage")
if not is_number(used_pct):
    used_pct = ctx.get("percentage") if is_number(ctx.get("percentage")) else None
if used_pct is None and used_tokens is not None and total_limit:
    used_pct = (used_tokens / total_limit) * 100.0

if used_tokens is None:
    if used_pct is not None and total_limit:
        used_tokens = round(total_limit * used_pct / 100.0)
    elif isinstance(ctx.get("current_usage"), dict):
        cu = ctx["current_usage"]
        parts = [
            cu.get(k)
            for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
            if is_number(cu.get(k))
        ]
        if parts:
            used_tokens = sum(parts)

cost = data.get("cost") if isinstance(data.get("cost"), dict) else {}
cost_usd = cost.get("total_usd")
if not is_number(cost_usd):
    cost_usd = cost.get("total_cost_usd") if is_number(cost.get("total_cost_usd")) else None
cost_estimated = bool(cost.get("estimated"))

quota_items, quota_compact_items = extract_quota_items(data.get("quota"), model_match_str)

# Fallback para schema Claude Code (rate_limits) quando quota não vier preenchido
rate_limits = data.get("rate_limits") if isinstance(data.get("rate_limits"), dict) else {}
five_hour_pct = (rate_limits.get("five_hour") or {}).get("used_percentage")
seven_day_pct = (rate_limits.get("seven_day") or {}).get("used_percentage")

subagents = data.get("subagents")
if isinstance(subagents, list):
    subagent_count = sum(
        1
        for s in subagents
        if not isinstance(s, dict) or s.get("status") in (None, "running", "waiting")
    )
elif isinstance(subagents, int) and not isinstance(subagents, bool):
    subagent_count = subagents
else:
    subagent_count = 0

task_count = data.get("task_count") if isinstance(data.get("task_count"), int) and not isinstance(data.get("task_count"), bool) else 0
pending_input_count = (
    data.get("pending_input_count")
    if isinstance(data.get("pending_input_count"), int) and not isinstance(data.get("pending_input_count"), bool)
    else 0
)
tool_confirmation_pending = bool(data.get("tool_confirmation_pending"))
vim = data.get("vim") if isinstance(data.get("vim"), dict) else {}

terminal_width = data.get("terminal_width")
max_width = (
    max(20, terminal_width - 2)
    if isinstance(terminal_width, int) and not isinstance(terminal_width, bool) and terminal_width > 0
    else None
)

sep = f"{OVERLAY0} | {RESET}"

ORDER = ["model", "dir", "branch", "ctx", "cost", "quota", "activity", "alert", "vim"]
segments = {}
compact_segments = {}

segments["model"] = f"{BLUE}{model}{RESET}"
segments["dir"] = f"{TEAL}{dir_name}{RESET}"

if branch:
    dirty_mark = f"{YELLOW}*{RESET}" if dirty else ""
    segments["branch"] = f"{MAUVE} {branch}{RESET}{dirty_mark}"
    if len(branch) > 18:
        compact_segments["branch"] = f"{MAUVE} {truncate_text(branch, 18)}{RESET}{dirty_mark}"

if used_tokens is not None and total_limit:
    ctx_text = f"{PEACH}ctx {fmt_tokens(used_tokens)}/{fmt_tokens(total_limit)}{RESET}"
    if used_pct is not None:
        pct = round(used_pct)
        ctx_text += f" {pct_color(pct)}({pct}%){RESET}"
        compact_segments["ctx"] = f"{pct_color(pct)}ctx {pct}%{RESET}"
    segments["ctx"] = ctx_text
elif used_pct is not None:
    pct = round(used_pct)
    segments["ctx"] = f"{pct_color(pct)}ctx: {pct}%{RESET}"
elif total_input is not None and total_output is not None:
    segments["ctx"] = f"{PEACH}tok: {fmt_tokens(total_input)}in/{fmt_tokens(total_output)}out{RESET}"

if cost_usd is not None:
    prefix = "~" if cost_estimated else ""
    segments["cost"] = f"{GREEN}{prefix}${cost_usd:.4f}{RESET}"

if quota_items:
    segments["quota"] = " ".join(quota_items)
    compact_text = " ".join(quota_compact_items)
    if compact_text != segments["quota"]:
        compact_segments["quota"] = compact_text
elif is_number(five_hour_pct) or is_number(seven_day_pct):
    limits = []
    if is_number(five_hour_pct):
        p = round(five_hour_pct)
        limits.append(f"{pct_color(p)}5h:{p}%{RESET}")
    if is_number(seven_day_pct):
        p = round(seven_day_pct)
        limits.append(f"{pct_color(p)}7d:{p}%{RESET}")
    segments["quota"] = " ".join(limits)

activity = []
if subagent_count > 0:
    activity.append(f"{PEACH}agents:{subagent_count}{RESET}")
if task_count > 0:
    activity.append(f"{PEACH}tasks:{task_count}{RESET}")
if pending_input_count > 0:
    activity.append(f"{BLUE}queue:{pending_input_count}{RESET}")
if activity:
    segments["activity"] = " ".join(activity)

if tool_confirmation_pending:
    segments["alert"] = f"{BOLD}{YELLOW}⚠ aprovar{RESET}"

if vim.get("mode"):
    segments["vim"] = f"{YELLOW}{vim['mode']}{RESET}"


def render_bar(active):
    return sep.join(active[k] for k in ORDER if k in active)


active = dict(segments)
out = render_bar(active)

if max_width is not None and visible_len(out) > max_width:
    # Passo 1: compactar segmentos antes de remover qualquer informação
    for key in ("branch", "ctx", "quota"):
        if key in active and key in compact_segments:
            active[key] = compact_segments[key]
            out = render_bar(active)
            if visible_len(out) <= max_width:
                break

if max_width is not None and visible_len(out) > max_width:
    # Passo 2: remover segmentos menos prioritários mantendo modelo e alerta
    for key in ("cost", "branch", "dir", "vim", "activity", "quota", "ctx"):
        if key in active:
            del active[key]
            out = render_bar(active)
            if visible_len(out) <= max_width:
                break

if max_width is not None and visible_len(out) > max_width and "model" in active:
    # Passo 3: fallback em terminais muito estreitos — truncar o nome do modelo
    others = {k: v for k, v in active.items() if k != "model"}
    other_len = visible_len(render_bar(others)) + (3 if others else 0)
    avail = max_width - other_len
    if avail >= 4:
        active["model"] = f"{BLUE}{truncate_text(model, avail)}{RESET}"
    elif others:
        del active["model"]
    else:
        active["model"] = f"{BLUE}{truncate_text(model, max_width)}{RESET}"
    out = render_bar(active)

print(out)
