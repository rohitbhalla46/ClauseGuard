"""Optional AI second opinion. Runs only if ANTHROPIC_API_KEY is set.
Every flag must quote the contract word-for-word; anything we cannot find in the text is thrown away."""
import json
import os
import re
import urllib.request

MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")
WEIGHTS = {"high": 12, "medium": 6, "low": 3}


def _norm(s):
    return re.sub(r"\s+", " ", s).strip().lower()


def locate(quote, clauses):
    """Find the quote inside a clause. Returns (clause_id, start, end) or None."""
    q = re.sub(r"\s+", r"\\s+", re.escape(quote.strip()).replace(r"\ ", " ")).replace(r"\\s+", r"\s+")
    pat = re.compile(r"\s+".join(re.escape(w) for w in quote.split()), re.I)
    if len(quote.split()) < 4:
        return None
    for c in clauses:
        m = pat.search(c["text"])
        if m:
            return c["id"], m.start(), m.end()
    return None


def verify(items, clauses, known_titles):
    out = []
    for it in items if isinstance(items, list) else []:
        try:
            loc = locate(str(it["quote"]), clauses)
            sev = str(it.get("severity", "medium")).lower()
            if not loc or sev not in WEIGHTS or str(it["title"]).lower() in known_titles:
                continue
            out.append({"rule_id": "ai", "title": str(it["title"])[:80], "severity": sev, "weight": WEIGHTS[sev],
                        "clause_id": loc[0], "start": loc[1], "end": loc[2],
                        "quote": str(it["quote"]).strip(), "why": str(it.get("why", ""))[:400],
                        "ask": str(it.get("ask", ""))[:300], "fix": str(it.get("fix", ""))[:500], "ai": True})
        except (KeyError, TypeError):
            continue
    return out


def review(ctype, clauses, findings):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        return "rules_only", []
    known = {f["title"].lower() for f in findings}
    doc = "\n".join(f"[{c['id']}] {c['title']}: {c['text']}" for c in clauses)[:30000]
    prompt = (
        f"You review a {ctype} contract for a non-lawyer in India. Find clauses that are risky or one-sided for the signer "
        f"that these already-found issues do not cover: {sorted(known)}.\n"
        "Reply with ONLY a JSON array (max 6 items). Each item: title, severity (high|medium|low), "
        "quote (copied EXACTLY, word for word, from the contract, at least 6 words), why (one plain sentence), "
        "ask (what to request), fix (a replacement clause).\n\nCONTRACT:\n" + doc)
    body = json.dumps({"model": MODEL, "max_tokens": 1500, "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", body,
                                 {"content-type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            text = "".join(b.get("text", "") for b in json.load(r)["content"])
        text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
        return "rules_and_ai", verify(json.loads(text), clauses, known)
    except Exception:
        return "ai_failed", []
