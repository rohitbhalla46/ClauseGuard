"""Split a contract into clauses, tag them, and detect the contract type."""
import re

LABELS = {"offer": "Offer letter", "rental": "Rental agreement", "freelance": "Freelance contract", "other": "Contract"}

SIGNALS = {
    "offer": r"offer of employment|offer letter|date of joining|joining date|\bctc\b|probation|designation|employee|employer|appointment",
    "rental": r"landlord|lessor|lessee|tenant|premises|security deposit|lock-?in|tenancy|licensor|licensee",
    "freelance": r"freelanc|independent contractor|consultant|deliverable|scope of work|statement of work|invoice|service provider",
}

TAGS = {
    "Termination": r"terminat|resign|cancel",
    "Notice period": r"\bnotice\b",
    "Payment": r"\bpay\w*|invoice|salary|ctc|remunerat|\bfees?\b|stipend|\brent\b",
    "Bond and recovery": r"\bbond\b|liquidated|recover|reimburs",
    "Non-compete": r"non-?\s?compete|competitor",
    "Confidentiality": r"confidential|non-?\s?disclosure",
    "Liability": r"liabilit|indemnif",
    "Renewal": r"renew|extend",
    "Probation": r"probation",
    "Deposit": r"deposit",
    "Lock-in": r"lock-?\s?in",
    "Intellectual property": r"intellectual property|copyright|work product|ownership",
    "Disputes": r"arbitrat|jurisdiction|governing law|court",
    "Working hours": r"working hours|overtime|\bleave\b|holiday",
    "Scope of work": r"scope|deliverable|milestone|revision",
}

NUM_HEAD = re.compile(r"^\s*(?:#+\s*)?(?:(?:clause|article|section|paragraph)\s+)?([ivxlcdm]+|\d{1,2}(?:\.\d{1,2}){0,2}|\d{1,2}[.):]|\([a-z0-9]{1,3}\))\s*[:\-–.]?\s+(\S.*)$", re.I)
NUM_ALONE = re.compile(r"^\s*(?:#+\s*)?(?:(?:clause|article|section|paragraph)\s+)?([ivxlcdm]+|\d{1,2}(?:\.\d{1,2}){0,2}|\d{1,2}[.):])\s*$", re.I)
CAPS_HEAD = re.compile(r"^[A-Z][A-Z0-9 &/,'\-]{3,70}$")


def detect_type(text: str) -> str:
    scores = {k: len(re.findall(p, text, re.I)) for k, p in SIGNALS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] >= 3 else "other"


def _tag(title: str, body: str):
    scored = []
    for name, pat in TAGS.items():
        s = len(re.findall(pat, body, re.I)) + 3 * len(re.findall(pat, title or "", re.I))
        if s:
            scored.append((s, name))
    scored.sort(reverse=True)
    return [n for _, n in scored[:3]]


def _nice(s: str) -> str:
    small = {"of", "and", "the", "in", "for", "to", "a", "an", "on"}
    words = s.lower().split()
    out = [w if (i and w in small) else w.capitalize() for i, w in enumerate(words)]
    return " ".join(out).replace("Llp", "LLP")


def split_clauses(text: str):
    lines = text.split("\n")
    processed_lines = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m_alone = NUM_ALONE.match(line.strip())
        if m_alone:
            num = m_alone.group(1).rstrip(".):")
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines):
                next_line = lines[j].strip()
                if len(next_line) <= 70 and not next_line.endswith((".", ";", ",")):
                    processed_lines.append(f"{num}. {next_line}")
                    i = j + 1
                    continue
        processed_lines.append(line)
        i += 1

    raw = []  # [number, title, [body lines]]
    cur = None
    first_numbered_seen = False

    for line in processed_lines:
        sline = line.strip()
        if not sline:
            if cur:
                cur[2].append("")
            continue
        m = NUM_HEAD.match(line)
        if m and not m.group(1).startswith("("):
            first_numbered_seen = True
            num, rest = m.group(1).rstrip(".):"), m.group(2).strip()
            if len(rest) <= 60 and not rest.endswith((".", ",", ";", ":")) or (rest.endswith(":") and len(rest) <= 60):
                cur = [num, rest.rstrip(":"), []]
            else:
                cur = [num, "", [rest]]
            raw.append(cur)
        elif not first_numbered_seen:
            # Everything before the first numbered clause belongs to the Opening/Preamble
            if cur is None:
                cur = ["", "Opening", []]
                raw.append(cur)
            cur[2].append(sline)
        elif CAPS_HEAD.match(sline) and len(sline.split()) <= 8:
            cur = ["", _nice(sline), []]
            raw.append(cur)
        else:
            if cur is None:
                cur = ["", "Opening", []]
                raw.append(cur)
            cur[2].append(sline)

    clauses = []
    for num, title, lines in raw:
        body = re.sub(r"\n{2,}", "\n", "\n".join(lines)).strip()
        if not body and not title:
            continue
        if not body and title:
            continue
        clauses.append({"number": num, "title": title, "text": body})
    if len([c for c in clauses if c["text"]]) < 3:  # no numbering found: fall back to paragraphs
        paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
        clauses = [{"number": "", "title": "", "text": p} for p in paras]
    out = []
    for i, c in enumerate(clauses):
        if not c["text"] and c["title"]:
            c["text"] = c["title"]
        out.append({"id": i, **c, "tags": _tag(c["title"], c["text"])})
    return out
