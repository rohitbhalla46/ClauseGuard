"""Uncertainty indicators: Detect ambiguous wording, vague discretion, or missing definitions."""
import re

VAGUE_PATTERNS = [
    (r"sole\s+(?:and\s+absolute\s+)?discretion|absolute\s+discretion",
     "One-sided discretion",
     "The contract grants one party sole discretion without requiring objective justification or fair reason.",
     "Ask to add objective criteria (e.g. 'acting reasonably and with written justification')."),

    (r"from\s+time\s+to\s+time|periodically\s+amended|revised\s+from\s+time\s+to\s+time",
     "Variable future terms",
     "Rules or obligations can shift over time without explicit re-signing by both parties.",
     "Request that any operational changes require mutual written consent."),

    (r"reasonable\s+satisfaction|to\s+(?:the\s+)?satisfaction\s+of",
     "Subjective standard",
     "Approval depends on subjective personal opinion rather than documented acceptance criteria.",
     "Define concrete deliverables and acceptance checklists with deemed acceptance after 7 days."),

    (r"without\s+undue\s+delay|reasonable\s+time|as\s+soon\s+as\s+practicable|promptly",
     "Undefined timeline",
     "A key obligation lacks a concrete number of days or definite deadline.",
     "Replace vague words like 'reasonable time' with an explicit deadline (e.g., 'within 14 business days')."),

    (r"(?:company|employee)\s+handbook|code\s+of\s+conduct|company\s+policies|internal\s+guidelines|hr\s+manual",
     "Unattached external policy",
     "The clause binds you to external policies or manuals that may not be attached to this contract.",
     "Request a copy of the referenced policy before signing, or specify that only existing written policies apply."),

    (r"as\s+specified\s+in\s+schedule|annexure\s+[a-z0-9]|exhibit\s+[a-z0-9]",
     "Referenced schedule",
     "Important commercial or technical terms are deferred to an annexure or schedule.",
     "Confirm that all annexures and schedules are attached and signed together."),

    (r"best\s+(?:efforts|endeavors)|commercially\s+reasonable\s+efforts",
     "Ambiguous effort standard",
     "The degree of effort expected is open to dispute and legal argument.",
     "Specify the exact actions and milestones required instead of generic 'best efforts'."),

    (r"mutually\s+agreed\s+(?:upon)?(?!\s+in\s+writing\s+prior)",
     "Agreement to agree",
     "States that parties will agree later, which can cause total deadlock if there is a disagreement.",
     "Include a default fallback term if the parties cannot reach mutual agreement within 14 days.")
]


def assess_clause_uncertainty(text: str) -> dict:
    """Evaluates a clause text for ambiguity and uncertainty."""
    issues = []
    for pat, label, reason, advice in VAGUE_PATTERNS:
        m = re.search(pat, text, re.I)
        if m:
            issues.append({
                "label": label,
                "trigger": m.group(0),
                "reason": reason,
                "advice": advice
            })

    if not issues:
        return {
            "confidence": "high",
            "score": 95,
            "badge": "High Confidence",
            "is_ambiguous": False,
            "issues": []
        }
    elif len(issues) == 1:
        return {
            "confidence": "medium",
            "score": 75,
            "badge": "Moderate - Subjective phrasing",
            "is_ambiguous": True,
            "issues": issues,
            "summary": f"{issues[0]['label']} detected: {issues[0]['reason']}",
            "closer_look": issues[0]["advice"]
        }
    else:
        return {
            "confidence": "uncertain",
            "score": 50,
            "badge": "Uncertain - Needs Closer Look",
            "is_ambiguous": True,
            "issues": issues,
            "summary": f"Multiple ambiguous terms detected ({len(issues)} items).",
            "closer_look": "Review this clause carefully with the other party or a lawyer before signing."
        }


def enrich_finding_uncertainty(finding: dict, clause_text: str = "") -> dict:
    """Enriches a risk finding with uncertainty indicators and verification checklist."""
    finding_quote = finding.get("quote", "")
    target_text = finding_quote if len(finding_quote) > 20 else clause_text
    unc = assess_clause_uncertainty(target_text)

    # Missing clauses by definition have uncertainty about what the implied standard is
    if finding.get("missing"):
        unc = {
            "confidence": "uncertain",
            "score": 55,
            "badge": "Needs Written Clarification",
            "is_ambiguous": True,
            "issues": [{
                "label": "Clause Absent",
                "trigger": "Missing from document",
                "reason": "Because this protective term is omitted, default unwritten rules or disputes may arise.",
                "advice": finding.get("ask", "Add explicit written terms to avoid assumptions.")
            }],
            "summary": "Omitted clause leaves rights undefined.",
            "closer_look": finding.get("ask", "Request clear written language on this topic.")
        }

    return {
        "confidence": unc["confidence"],
        "confidence_score": unc["score"],
        "uncertainty_badge": unc["badge"],
        "is_ambiguous": unc["is_ambiguous"],
        "uncertainty_issues": unc.get("issues", []),
        "closer_look": unc.get("closer_look", "")
    }
