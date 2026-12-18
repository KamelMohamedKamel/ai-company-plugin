"""Token report: what a Claude Code session and its workers used, measured from local logs.

Usage:
  python token_report.py [--project DIR] [--session ID_OR_FILE] [--since ISO_TIME]
                         [--budget M] [--lead-limit K] [--worker-limit K] [--log LABEL]

  --project DIR     the client's project (default: current folder)
  --session         a session id or a .jsonl file (default: the running session, else the newest)
  --since           count only calls after this time, e.g. the end time of the last gate
  --budget M        budget for this period, in million weighted tokens
  --lead-limit K    largest healthy lead context, in thousand tokens (default 150)
  --worker-limit K  largest healthy worker context, in thousand tokens (default 100)
  --log LABEL       append one line to DIR/.company/ledger.md

Weighted tokens estimate relative cost: re-read context x0.1, new context x1.25 (x2 when
cached for an hour), other input x1, output x5. They ignore price differences between
models. The plan's own usage limit is not in the logs and cannot be shown.
Exit code: 0 within limits, 1 no log found, 2 a limit or the budget is passed.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class Call:
    when: str
    model: str
    reread: int
    new: int
    plain: int
    output: int
    weighted: float

    @property
    def context(self) -> int:
        return self.reread + self.new + self.plain


@dataclass
class Log:
    name: str
    calls: list[Call] = field(default_factory=list)
    chars: Counter[str] = field(default_factory=Counter)
    uses: Counter[str] = field(default_factory=Counter)
    images: int = 0
    compactions: int = 0

    @property
    def weighted(self) -> float:
        return sum(call.weighted for call in self.calls)

    @property
    def peak(self) -> int:
        return max((call.context for call in self.calls), default=0)


def parse_time(text: str) -> datetime:
    value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    return value if value.tzinfo else value.astimezone()


def to_call(when: str, model: str, usage: dict[str, Any]) -> Call:
    reread = int(usage.get("cache_read_input_tokens") or 0)
    new = int(usage.get("cache_creation_input_tokens") or 0)
    plain = int(usage.get("input_tokens") or 0)
    output = int(usage.get("output_tokens") or 0)
    hour = int((usage.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0)
    hour = min(hour, new)
    weighted = reread * 0.1 + (new - hour) * 1.25 + hour * 2 + plain + output * 5
    return Call(when, model, reread, new, plain, output, weighted)


def measure(content: Any) -> tuple[int, int]:
    """Characters and images in one tool result."""
    if isinstance(content, str):
        return len(content), 0
    parts = [part for part in content or [] if isinstance(part, dict)]
    chars = sum(len(part.get("text") or "") for part in parts)
    return chars, sum(part.get("type") == "image" for part in parts)


def read_log(path: Path, since: datetime | None) -> Log:
    """Read one log. A reply can fill several lines, and lines can repeat: count each id once."""
    log = Log(path.stem)
    calls: dict[str, Call] = {}
    names: dict[str, str] = {}
    results: dict[str, tuple[int, int]] = {}
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if not isinstance(entry, dict):
                continue
            when = str(entry.get("timestamp") or "")
            if since and (not when or parse_time(when) < since):
                continue
            log.compactions += entry.get("subtype") == "compact_boundary"
            message = entry.get("message")
            if not isinstance(message, dict):
                continue
            model = str(message.get("model") or "")
            if message.get("usage") and message.get("id") and model != "<synthetic>":
                calls[message["id"]] = to_call(when, model, message["usage"])
            content = message.get("content")
            for part in content if isinstance(content, list) else []:
                if not isinstance(part, dict):
                    continue
                if part.get("type") == "tool_use":
                    names[part["id"]] = part["name"]
                elif part.get("type") == "tool_result":
                    results[part["tool_use_id"]] = measure(part.get("content"))
    log.calls = sorted(calls.values(), key=lambda call: call.when)
    for use_id, (chars, images) in results.items():
        name = names.get(use_id, "other")
        log.chars[name] += chars
        log.uses[name] += 1
        log.images += images
    return log


def find_session(project: Path, wanted: str | None) -> Path | None:
    if wanted and Path(wanted).is_file():
        return Path(wanted)
    root = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
    wanted = wanted or os.environ.get("CLAUDE_CODE_SESSION_ID")
    if wanted:
        found = next(iter(root.glob(f"*/{wanted}.jsonl")), None)
        if found:
            return found
    newest: list[Path] = []
    for folder in (project, *project.parents):
        slug = re.sub(r"[^A-Za-z0-9]", "-", str(folder)).lower()
        for logs in root.glob("*"):
            if logs.name.lower() == slug:
                newest += logs.glob("*.jsonl")
        if newest:
            return max(newest, key=lambda path: path.stat().st_mtime)
    return None


def row(log: Log, label: str) -> str:
    count = len(log.calls)
    average = sum(call.context for call in log.calls) // count
    models = "+".join(sorted({call.model.removeprefix("claude-") for call in log.calls}))
    return (
        f"{label:<26}{count:>6}{average / 1000:>8.0f}k{log.peak / 1000:>7.0f}k"
        f"{sum(call.reread for call in log.calls) / 1e6:>9.2f}M"
        f"{sum(call.new + call.plain for call in log.calls) / 1e6:>7.2f}M"
        f"{sum(call.output for call in log.calls) / 1e6:>7.2f}M{log.weighted / 1e6:>9.2f}M  {models}"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--session")
    parser.add_argument("--since", type=parse_time)
    parser.add_argument("--budget", type=float)
    parser.add_argument("--lead-limit", type=float, default=150)
    parser.add_argument("--worker-limit", type=float, default=100)
    parser.add_argument("--log", metavar="LABEL")
    args = parser.parse_args(argv)

    project = args.project.resolve()
    path = find_session(project, args.session)
    if path is None:
        print("No Claude Code session log found. Pass --session with the .jsonl file.")
        return 1
    lead = read_log(path, args.since)
    workers = [read_log(file, args.since) for file in path.with_suffix("").rglob("*.jsonl")]
    workers = sorted((log for log in workers if log.calls), key=lambda log: -log.weighted)
    logs = ([lead] if lead.calls else []) + workers
    if not logs:
        print("No model calls in this period.")
        return 1

    print(f"{'who':<26}{'calls':>6}{'avg ctx':>9}{'peak':>8}{'re-read':>10}{'new':>8}{'output':>8}{'weighted':>10}")
    for log in logs:
        print(row(log, "lead" if log is lead else log.name[:25]))
    total = sum(log.weighted for log in logs) / 1e6
    last = max((call.when for log in logs for call in log.calls), default="")
    now_context = lead.calls[-1].context if lead.calls else 0
    print(f"\nTotal: {total:.2f}M weighted. Lead context now: {now_context / 1000:.0f}k. "
          f"Compactions: {lead.compactions}. Images read by the lead: {lead.images}.")
    top = ", ".join(
        f"{name} {chars / 1000:.0f}k in {lead.uses[name]}" for name, chars in lead.chars.most_common(4)
    )
    if top:
        print(f"Tool output into the lead's context (characters, calls): {top}")
    print(f"Counted up to {last}. Use it as --since at the next gate.")

    warnings: list[str] = []
    if now_context > args.lead_limit * 1000:
        warnings.append(f"lead context is {now_context / 1000:.0f}k (limit {args.lead_limit:.0f}k): "
                        "finish the step, write the hand-over, start a new session")
    for log in workers:
        if log.peak > args.worker_limit * 1000:
            warnings.append(f"{log.name[:25]} reached {log.peak / 1000:.0f}k (limit "
                            f"{args.worker_limit:.0f}k): do not resume it; make the next task smaller")
    if args.budget is not None and total > args.budget:
        warnings.append(f"{total:.2f}M weighted is over the budget of {args.budget:.2f}M: tell the client")
    for warning in warnings:
        print(f"WARNING: {warning}")

    if args.log:
        ledger = project / ".company" / "ledger.md"
        if not ledger.is_file():
            print(f"Not logged: {ledger} does not exist. Run company.py init first.")
            return 1
        budget = f" of {args.budget:.2f}M budget" if args.budget is not None else ""
        worker_peak = max((log.peak for log in workers), default=0) / 1000
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        with ledger.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(
                f"Tokens {args.log} ({stamp}): {total:.2f}M weighted{budget}; lead {len(lead.calls)} calls, "
                f"peak {lead.peak / 1000:.0f}k; {len(workers)} workers, peak {worker_peak:.0f}k; "
                f"until {last}\n"
            )
        print(f"Logged in {ledger}")
    return 2 if warnings else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
