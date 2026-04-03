import json
import re
from typing import Iterable

from app.core.config import settings
from app.models.schemas import AnalysisFinding, AnalysisResult, Severity

# patterns for offline / no-api-key mode
RULES: list[tuple[str, re.Pattern, Severity, str]] = [
    (
        "Possible SQL injection",
        re.compile(r"(execute|cursor\.execute)\([^)]*\+[^)]*\)", re.I),
        Severity.critical,
        "Use parameterized queries instead of string concat.",
    ),
    (
        "Hardcoded secret",
        re.compile(r"(password|api_key|secret)\s*=\s*['\"][^'\"]+['\"]", re.I),
        Severity.critical,
        "Move secrets to env vars or a vault.",
    ),
    (
        "Missing auth on route",
        re.compile(r"@app\.(get|post|put|delete)\([^)]+\)\s*\ndef\s+\w+", re.M),
        Severity.warning,
        "Check if this endpoint needs auth middleware.",
    ),
    (
        "N+1 query smell",
        re.compile(r"for\s+\w+\s+in\s+\w+:[\s\S]{0,120}\.(query|filter|get)\(", re.M),
        Severity.warning,
        "Consider eager loading or batch fetch.",
    ),
    (
        "Broad except",
        re.compile(r"except\s*:\s*$|except Exception:", re.M),
        Severity.info,
        "Catch specific exceptions so failures are visible.",
    ),
]


def _rule_scan(source: str, filename: str = "upload") -> list[AnalysisFinding]:
    findings: list[AnalysisFinding] = []
    for title, pattern, severity, suggestion in RULES:
        if pattern.search(source):
            findings.append(
                AnalysisFinding(
                    title=title,
                    detail=f"Matched in {filename}",
                    severity=severity,
                    file=filename,
                    suggestion=suggestion,
                )
            )
    return findings


def _llm_analyze(source: str, filename: str) -> list[AnalysisFinding]:
    if not settings.openai_api_key:
        return []

    try:
        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key)
        prompt = (
            "Review this code snippet. Return JSON array with objects: "
            "title, detail, severity (info|warning|critical), suggestion. "
            "Max 5 findings. Code:\n\n"
            f"{source[:8000]}"
        )
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        raw = resp.choices[0].message.content or "[]"
        start, end = raw.find("["), raw.rfind("]") + 1
        items = json.loads(raw[start:end] if start >= 0 and end > start else "[]")
        out: list[AnalysisFinding] = []
        for item in items:
            sev = item.get("severity", "info")
            if sev not in ("info", "warning", "critical"):
                sev = "info"
            out.append(
                AnalysisFinding(
                    title=item.get("title", "Finding"),
                    detail=item.get("detail", ""),
                    severity=Severity(sev),
                    file=filename,
                    suggestion=item.get("suggestion"),
                )
            )
        return out
    except Exception:
        return []


def analyze_source(source: str, filename: str = "upload") -> AnalysisResult:
    findings = _rule_scan(source, filename)
    llm_findings = _llm_analyze(source, filename)

    # dedupe by title
    seen: set[str] = set()
    merged: list[AnalysisFinding] = []
    for f in findings + llm_findings:
        if f.title not in seen:
            seen.add(f.title)
            merged.append(f)

    if not merged:
        summary = "No obvious issues from static rules. LLM pass skipped or clean."
    elif any(f.severity == Severity.critical for f in merged):
        summary = f"{len(merged)} findings — at least one critical."
    else:
        summary = f"{len(merged)} findings — mostly warnings."

    return AnalysisResult(repo_id=0, summary=summary, findings=merged)


def analyze_files(files: Iterable[tuple[str, str]]) -> AnalysisResult:
    all_findings: list[AnalysisFinding] = []
    for name, content in files:
        result = analyze_source(content, name)
        all_findings.extend(result.findings)

    if not all_findings:
        return AnalysisResult(repo_id=0, summary="Looks clean from heuristics.", findings=[])

    critical = sum(1 for f in all_findings if f.severity == Severity.critical)
    summary = f"Scanned files — {len(all_findings)} findings ({critical} critical)."
    return AnalysisResult(repo_id=0, summary=summary, findings=all_findings)
