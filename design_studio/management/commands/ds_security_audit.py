from __future__ import annotations

import json
import os
import re
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand

SKIP_DIRS = frozenset({
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "migrations",
    "node_modules",
    "staticfiles",
    "media",
    "tests",
    "dist",
    "build",
})

_REDIRECT_CALL_RE = re.compile(r"\b(?:redirect|HttpResponseRedirect)\s*\(([^)]+)\)")
_SAFE_REDIRECT_ARG_RE = re.compile(
    r"^\s*(?:['\"]|reverse\s*\(|request\.path\b|request\.get_full_path\s*\(|f['\"]/)"
)
_UNTRUSTED_REDIRECT_HINT_RE = re.compile(
    r"(?:request\.(?:GET|POST)\.get\(|HTTP_REFERER|\bnext_url\b|\breturn_url\b|\bredirect_to\b)"
)
_SAFE_REDIRECT_GUARD_RE = re.compile(
    r"(?:url_has_allowed_host_and_scheme|safe_redirect|is_safe_redirect_url)"
)
_CSRF_EXEMPT_RE = re.compile(r"(?:@csrf_exempt\b|\bcsrf_exempt\s*\()")
_MARK_SAFE_RE = re.compile(r"\bmark_safe\s*\(")
_FORMAT_HTML_FSTRING_RE = re.compile(r"\bformat_html\s*\(\s*f['\"]")
_EVAL_EXEC_RE = re.compile(r"(?<!\.)\b(?:eval|exec)\s*\(")
_SHELL_TRUE_RE = re.compile(r"\bshell\s*=\s*True\b")
_RAW_SQL_RE = re.compile(r"(?:\.extra\s*\(|\.raw\s*\(\s*f['\"]|cursor\.execute\s*\(\s*f['\"])")
_TEMPLATE_SAFE_RE = re.compile(r"\|\s*safe\b")

_SEVERITY_ORDER = {"HIGH": 0, "MEDIUM": 1, "INFO": 2}


def _should_skip_dir(name: str) -> bool:
    return name in SKIP_DIRS or name.endswith(".egg-info")


def scan_directory(root_path: Path) -> list[dict]:
    """Deterministically scan Python & HTML files under root_path for common Django security risks."""
    findings: list[dict] = []
    root = Path(root_path).resolve()
    if not root.exists():
        return findings

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not _should_skip_dir(d)]
        for fname in filenames:
            fpath = Path(dirpath) / fname
            suffix = fpath.suffix.lower()
            if suffix not in (".py", ".html"):
                continue
            try:
                text = fpath.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            lines = text.splitlines()
            rel = str(fpath.relative_to(root)).replace("\\", "/")

            if suffix == ".py":
                for idx, line in enumerate(lines, start=1):
                    stripped = line.strip()
                    if not stripped or stripped.startswith("#"):
                        continue
                    window = "\n".join(lines[max(0, idx - 8) : idx])

                    m_red = _REDIRECT_CALL_RE.search(line)
                    if m_red and _UNTRUSTED_REDIRECT_HINT_RE.search(window):
                        arg_expr = m_red.group(1).strip()
                        if not _SAFE_REDIRECT_ARG_RE.match(arg_expr) and not _SAFE_REDIRECT_GUARD_RE.search(window):
                            findings.append({
                                "severity": "HIGH",
                                "rule": "open_redirect",
                                "file": rel,
                                "line": idx,
                                "snippet": stripped[:140],
                            })

                    if _CSRF_EXEMPT_RE.search(line):
                        findings.append({
                            "severity": "HIGH",
                            "rule": "csrf_exempt",
                            "file": rel,
                            "line": idx,
                            "snippet": stripped[:140],
                        })

                    if _MARK_SAFE_RE.search(line):
                        findings.append({
                            "severity": "MEDIUM",
                            "rule": "mark_safe",
                            "file": rel,
                            "line": idx,
                            "snippet": stripped[:140],
                        })

                    if _FORMAT_HTML_FSTRING_RE.search(line):
                        findings.append({
                            "severity": "HIGH",
                            "rule": "format_html_fstring",
                            "file": rel,
                            "line": idx,
                            "snippet": stripped[:140],
                        })

                    if _EVAL_EXEC_RE.search(line):
                        findings.append({
                            "severity": "HIGH",
                            "rule": "eval_or_exec",
                            "file": rel,
                            "line": idx,
                            "snippet": stripped[:140],
                        })

                    if _SHELL_TRUE_RE.search(line):
                        findings.append({
                            "severity": "HIGH",
                            "rule": "subprocess_shell_true",
                            "file": rel,
                            "line": idx,
                            "snippet": stripped[:140],
                        })

                    if _RAW_SQL_RE.search(line):
                        findings.append({
                            "severity": "HIGH",
                            "rule": "raw_sql",
                            "file": rel,
                            "line": idx,
                            "snippet": stripped[:140],
                        })

            elif suffix == ".html":
                for idx, line in enumerate(lines, start=1):
                    if _TEMPLATE_SAFE_RE.search(line):
                        findings.append({
                            "severity": "MEDIUM",
                            "rule": "template_safe_filter",
                            "file": rel,
                            "line": idx,
                            "snippet": line.strip()[:140],
                        })

    findings.sort(key=lambda f: (_SEVERITY_ORDER.get(f["severity"], 9), f["file"], f["line"]))
    return findings


class Command(BaseCommand):
    help = "Statischer Security-Audit (Open-Redirect, XSS, CSRF, Injection) fuer Django-Apps und Kits."

    def add_arguments(self, parser):
        parser.add_argument(
            "--path",
            default="",
            help="Zielverzeichnis fuer den Scan (Standard: settings.BASE_DIR).",
        )
        parser.add_argument(
            "--severity",
            choices=["HIGH", "MEDIUM", "ALL"],
            default="ALL",
            help="Filter nach Mindest-Schweregrad (HIGH, MEDIUM, ALL).",
        )
        parser.add_argument(
            "--json",
            action="store_true",
            dest="as_json",
            help="Ausgabe als JSON.",
        )
        parser.add_argument(
            "--check-deploy",
            action="store_true",
            help="Zusaetzlich Djangos 'check --deploy' ausfuehren.",
        )

    def handle(self, *args, **options):
        raw_path = (options.get("path") or "").strip()
        target = Path(raw_path) if raw_path else Path(getattr(settings, "BASE_DIR", os.getcwd()))
        findings = scan_directory(target)

        sev = options.get("severity") or "ALL"
        if sev == "HIGH":
            findings = [f for f in findings if f["severity"] == "HIGH"]

        if options.get("as_json"):
            self.stdout.write(json.dumps({"path": str(target), "count": len(findings), "findings": findings}, indent=2))
        else:
            high_cnt = sum(1 for f in findings if f["severity"] == "HIGH")
            med_cnt = sum(1 for f in findings if f["severity"] == "MEDIUM")
            self.stdout.write(f"Security-Audit: {target}")
            self.stdout.write(f"Treffer: {len(findings)} gesamt ({high_cnt} HIGH, {med_cnt} MEDIUM)")
            for f in findings:
                self.stdout.write(f"[{f['severity']}] {f['rule']} | {f['file']}:{f['line']} | {f['snippet']}")

        if options.get("check_deploy"):
            self.stdout.write("\n--- Django check --deploy ---")
            call_command("check", deploy=True, stdout=self.stdout, stderr=self.stderr)
