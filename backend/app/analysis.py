"""The review engine: findings, score, red lines, money, deadlines, negotiation pack, uncertainty, dependencies, evidence, and profiles."""
import re
from datetime import date, timedelta

from . import llm
from .clauses import LABELS, detect_type, split_clauses
from .dependencies import detect_dependencies, link_finding_dependencies
from .evidence import build_finding_evidence
from .facts import (build_deadlines, extract_facts, first_amount, format_curr, inr, max_days, max_months, monthly_salary, sentences)
from .negotiation import get_negotiation_guidance
from .profiles import PRESET_PROFILES, rank_and_adjust_findings, resolve_profile_weights
from .rules import FACT_META, RULES
from .uncertainty import assess_clause_uncertainty, enrich_finding_uncertainty

SEV_ORDER = {"high": 0, "medium": 1, "low": 2}


# ---------------------------------------------------------------- findings
def _finding(rule_id, sev, weight, title, why, ask, fix, clause, start, end):
    return {"rule_id": rule_id, "title": title, "severity": sev, "weight": weight, "clause_id": clause["id"],
            "start": start, "end": end, "quote": clause["text"][start:end], "why": why, "ask": ask, "fix": fix, "ai": False}


def _sentence_around(text, pos):
    for s, e in sentences(text):
        if s <= pos < e:
            return s, e
    return 0, len(text)


def scan_rules(ctype, clauses):
    out, seen = [], set()
    for r in RULES:
        if r["types"] and ctype not in r["types"]:
            continue
        for c in clauses:
            m = re.search(r["pat"], c["text"], re.I | re.S)
            if m and r["id"] not in seen:
                s, e = _sentence_around(c["text"], m.start())
                out.append(_finding(r["id"], r["sev"], r["weight"], r["title"], r["why"], r["ask"], r["fix"], c, s, e))
                seen.add(r["id"])
    return out


def _by_clause(clauses):
    return {c["id"]: c for c in clauses}


def fact_findings(ctype, facts, clauses):
    cl, out = _by_clause(clauses), []

    def add(key, sev, weight, fact, title_suffix=""):
        m = FACT_META[key]
        out.append(_finding(key, sev, weight, m["title"] + title_suffix, m["why"], m["ask"], m["fix"], cl[fact["clause_id"]], fact["start"], fact["end"]))

    if facts["notice"]:
        f = max(facts["notice"], key=lambda x: x["days"])
        if ctype == "offer" and f["days"] > 60:
            add("long_notice", "high", 12, f, f" ({f['n']} {f['unit']}s)")
        elif ctype == "offer" and f["days"] > 30:
            add("long_notice", "medium", 6, f, f" ({f['n']} {f['unit']}s)")
        elif ctype in ("rental", "freelance", "other") and f["days"] > 60:
            add("long_notice", "medium", 5, f, f" ({f['n']} {f['unit']}s)")
    if ctype == "offer" and facts["probation"]:
        f = max(facts["probation"], key=lambda x: x["days"])
        if f["days"] > 190:
            add("long_probation", "medium", 6, f, f" ({f['n']} {f['unit']}s)")
    if ctype == "rental" and facts["lock_in"]:
        f = max(facts["lock_in"], key=lambda x: x["days"])
        if f["days"] > 365:
            add("long_lock_in", "high", 10, f, f" ({f['n']} {f['unit']}s)")
        elif f["days"] > 180:
            add("long_lock_in", "medium", 6, f, f" ({f['n']} {f['unit']}s)")
    if ctype in ("freelance", "other") and facts["payment_days"]:
        f = max(facts["payment_days"], key=lambda x: x["days"])
        if f["days"] > 60:
            add("slow_payment", "high", 12, f, f" ({f['n']} {f['unit']}s)")
        elif f["days"] > 45:
            add("slow_payment", "medium", 8, f, f" ({f['n']} {f['unit']}s)")
    if ctype == "rental" and facts["vacate"]:
        f = min(facts["vacate"], key=lambda x: x["days"])
        if f["days"] <= 15:
            add("short_vacate", "high", 12, f, f" ({f['n']} {f['unit']}s)")
    return out


def missing_findings(ctype, clauses, facts):
    """Things a safe contract should say but this one does not."""
    out, full = [], " ".join(c["text"] for c in clauses)

    def add(key, sev, weight):
        m = FACT_META[key]
        out.append({"rule_id": key, "title": m["title"], "severity": sev, "weight": weight, "clause_id": None, "start": 0, "end": 0,
                    "quote": "", "why": m["why"], "ask": m["ask"], "fix": m["fix"], "ai": False, "missing": True})

    if ctype in ("offer", "other") and not facts["notice"] and ctype == "offer":
        add("no_notice", "medium", 6)
    if ctype == "freelance" and not facts["payment_days"]:
        add("no_payment_terms", "medium", 10)
    if ctype == "rental" and re.search(r"deposit", full, re.I) and not re.search(r"refund|return", full, re.I):
        add("no_refund_terms", "medium", 8)
    return out


def _is_placeholder_bracket(inner: str) -> bool:
    s = inner.strip()
    if re.fullmatch(r"\d{4}", s):
        return False
    if re.match(r"(?i)^cin\s*:", s):
        return False
    return True


def check_placeholders(clauses):
    """Detect unexecuted templates with brackets like [Lessor Name] or underscores like _______."""
    full = " ".join(c["text"] for c in clauses)
    raw_brackets = re.finditer(r"\[([^\]\r\n]{2,80})\]", full)
    bracket_placeholders = [m for m in raw_brackets if _is_placeholder_bracket(m.group(1))]
    line_placeholders = list(re.finditer(r"_{3,}", full))
    total = len(bracket_placeholders) + len(line_placeholders)
    if total >= 2:
        target_clause = clauses[0]
        quote = ""
        for c in clauses:
            m_line = re.search(r"_{3,}", c["text"])
            m_br = None
            for bm in re.finditer(r"\[([^\]\r\n]{2,80})\]", c["text"]):
                if _is_placeholder_bracket(bm.group(1)):
                    m_br = bm
                    break
            chosen = m_br or m_line
            if chosen:
                target_clause = c
                s, e = _sentence_around(c["text"], chosen.start())
                quote = c["text"][s:e]
                break
        if not quote:
            quote = target_clause["text"][:120]
        return [{
            "rule_id": "unfilled_placeholders",
            "title": f"Unfilled blanks / template placeholders ({total} found)",
            "severity": "high",
            "weight": 45,
            "clause_id": target_clause["id"],
            "start": 0,
            "end": min(len(target_clause["text"]), 100),
            "quote": quote.strip(),
            "why": f"This document contains {total} unfilled placeholders (e.g. bracketed text like [Lessor Name] or blank lines). It is an unexecuted template, not a finalized contract, and cannot be signed as-is.",
            "ask": "Fill in all party names, addresses, dates, rent amounts, and property details before signing.",
            "fix": "All bracketed terms [ ... ] and blank lines must be replaced with final agreed details.",
            "ai": False,
            "law": {
                "status": "Void for Uncertainty under Section 29, Indian Contract Act",
                "section": "Section 29, Indian Contract Act, 1872",
                "text": "Agreements the meaning of which is not certain, or capable of being made certain, are void under Section 29. Signing an incomplete template with key terms left blank renders it legally invalid."
            }
        }]
    return []


def analyze(text, ctype_hint=None):
    clauses = split_clauses(text)
    ctype = ctype_hint if ctype_hint in LABELS else detect_type(text)
    facts = extract_facts(clauses)
    findings = check_placeholders(clauses) + scan_rules(ctype, clauses) + fact_findings(ctype, facts, clauses) + missing_findings(ctype, clauses, facts)
    ai_status, ai_findings = llm.review(ctype, clauses, findings)
    findings += ai_findings
    findings.sort(key=lambda f: (SEV_ORDER[f["severity"]], -f["weight"]))
    for i, f in enumerate(findings):
        f["id"] = f"f{i + 1}"

    # Novelty Features 4 & 6: Uncertainty & Dependencies
    for c in clauses:
        c["uncertainty"] = assess_clause_uncertainty(c["text"])

    dependencies = detect_dependencies(clauses)
    cl_by_id = {c["id"]: c for c in clauses}

    # Novelty Features 3, 4, 5, 6: Enrich findings with Evidence, Uncertainty, Negotiation, Dependencies
    for f in findings:
        cl = cl_by_id.get(f.get("clause_id"))
        c_text = cl["text"] if cl else ""
        f["evidence"] = build_finding_evidence(f, c_text)
        f["uncertainty"] = enrich_finding_uncertainty(f, c_text)
        f["negotiation"] = get_negotiation_guidance(f["rule_id"], f.get("ask", ""), f.get("fix", ""))
        f["dependencies"] = link_finding_dependencies(f, dependencies)

    return {
        "ctype": ctype,
        "ctype_label": LABELS[ctype],
        "clauses": clauses,
        "findings": findings,
        "facts": facts,
        "ai_status": ai_status,
        "word_count": len(text.split()),
        "dependencies": dependencies
    }


# ---------------------------------------------------------------- red lines
REDLINE_KINDS = {
    "max_notice_days": {"label": "Notice period is at most {v} days", "input": "number", "unit": "days", "default": 30},
    "no_service_bond": {"label": "No service bond or recovery of costs", "input": None},
    "no_non_compete": {"label": "No non-compete clause", "input": None},
    "no_auto_renew": {"label": "No automatic renewal", "input": None},
    "no_unilateral_termination": {"label": "Termination is not one-sided", "input": None},
    "no_doc_retention": {"label": "Company does not keep my original documents", "input": None},
    "no_unlimited_revisions": {"label": "No unlimited revisions", "input": None},
    "max_payment_days": {"label": "I am paid within {v} days", "input": "number", "unit": "days", "default": 30},
    "max_lock_in_months": {"label": "Lock-in is at most {v} months", "input": "number", "unit": "months", "default": 6},
    "max_probation_months": {"label": "Probation is at most {v} months", "input": "number", "unit": "months", "default": 3},
    "phrase_absent": {"label": "Contract must not contain \u201c{v}\u201d", "input": "text", "default": ""},
}
RULE_FOR_KIND = {"no_service_bond": "service_bond", "no_non_compete": "non_compete", "no_auto_renew": "auto_renew",
                 "no_unilateral_termination": "unilateral_termination", "no_doc_retention": "doc_retention",
                 "no_unlimited_revisions": "unlimited_revisions"}


def redline_label(kind, value):
    return REDLINE_KINDS[kind]["label"].format(v=value)


def evaluate_redlines(base, redlines):
    facts, out = base["facts"], []
    for rl in redlines:
        kind, val = rl["kind"], rl["value"]
        res = {"id": rl["id"], "label": redline_label(kind, val), "status": "pass", "detail": "", "clause_id": None, "start": 0, "end": 0}
        if kind in RULE_FOR_KIND:
            f = next((x for x in base["findings"] if x["rule_id"] == RULE_FOR_KIND[kind]), None)
            if f:
                res.update(status="breach", detail="Found in the contract.", clause_id=f["clause_id"], start=f["start"], end=f["end"])
        elif kind in ("max_notice_days", "max_payment_days"):
            fk = "notice" if kind == "max_notice_days" else "payment_days"
            if not facts[fk]:
                res.update(status="unknown", detail="The contract does not state this.")
            else:
                f = max(facts[fk], key=lambda x: x["days"])
                if f["days"] > float(val):
                    res.update(status="breach", detail=f"The contract says {f['n']} {f['unit']}s.", clause_id=f["clause_id"], start=f["start"], end=f["end"])
                else:
                    res["detail"] = f"The contract says {f['n']} {f['unit']}s."
        elif kind in ("max_lock_in_months", "max_probation_months"):
            fk = "lock_in" if kind == "max_lock_in_months" else "probation"
            if facts[fk]:
                f = max(facts[fk], key=lambda x: x["days"])
                from .facts import months_of
                if months_of(f["n"], f["unit"]) > float(val):
                    res.update(status="breach", detail=f"The contract says {f['n']} {f['unit']}s.", clause_id=f["clause_id"], start=f["start"], end=f["end"])
                else:
                    res["detail"] = f"The contract says {f['n']} {f['unit']}s."
            else:
                res["detail"] = "Not mentioned in the contract."
        elif kind == "phrase_absent" and str(val).strip():
            for c in base["clauses"]:
                m = re.search(re.escape(str(val).strip()), c["text"], re.I)
                if m:
                    s, e = _sentence_around(c["text"], m.start())
                    res.update(status="breach", detail="This phrase appears in the contract.", clause_id=c["id"], start=s, end=e)
                    break
        out.append(res)
    return out


# ---------------------------------------------------------------- score
def verdict_for(score):
    if score >= 75:
        return "Looks reasonably safe"
    if score >= 50:
        return "Negotiate before you sign"
    if score >= 30:
        return "Risky. Do not sign as it is"
    return "Do not sign this"


def score_report(base, redline_results, profile_findings=None):
    findings_to_use = profile_findings if profile_findings is not None else base["findings"]
    ledger = []
    for f in findings_to_use:
        sev = f.get("severity", "medium").lower()
        default_pts = 20 if sev == "high" else 10 if sev == "medium" else 4
        pts = f.get("adjusted_weight") or f.get("weight") or default_pts
        if sev == "high":
            pts = max(18, min(25, pts))
        elif sev == "medium":
            pts = max(9, min(12, pts))
        else:
            pts = max(3, min(6, pts))
        lbl = f["title"]
        if f.get("is_priority"):
            lbl += f" (Priority: {f.get('dimension_short', 'High')})"
        ledger.append({"label": lbl, "points": pts})

    breaches = [r for r in redline_results if r["status"] == "breach"]
    for r in breaches:
        ledger.append({"label": "Breaks your red line: " + r["label"], "points": 10})
    total = sum(x["points"] for x in ledger)
    score = max(0, min(100, 100 - total))
    return {"score": score, "verdict": verdict_for(score), "ledger": ledger, "deducted": total}


# ---------------------------------------------------------------- money
def _line(label, amount, note="", curr="INR"):
    return {"label": label, "amount": amount, "display": format_curr(amount, curr) if amount is not None else "", "note": note}


def money_model(base, params=None):
    p = params or {}
    ctype, facts, ids = base["ctype"], base["facts"], {f["rule_id"] for f in base["findings"]}
    lines, inputs, summary = [], [], ""
    num = lambda k, d: float(p[k]) if p.get(k) not in (None, "") else d

    curr = "INR"
    for m in facts.get("money", []):
        if m.get("currency"):
            curr = m["currency"]
            break

    if ctype == "offer":
        monthly = num("monthly_salary", round(monthly_salary(facts) or 0))
        worked = num("months_worked", 6)
        serve = bool(p.get("serve_notice", False))
        curr_sym = "₹" if curr == "INR" else f"{curr} "
        inputs = [{"key": "monthly_salary", "label": f"Your monthly pay ({curr_sym})", "value": monthly, "type": "number"},
                  {"key": "months_worked", "label": "Months you would work before leaving", "value": worked, "type": "number"},
                  {"key": "serve_notice", "label": "I will serve the full notice period", "value": serve, "type": "bool"}]
        bond, bperiod = first_amount(facts, "bond"), max_months(facts, "bond_period")
        owed = 0
        if bond:
            if bperiod and worked >= bperiod:
                owed, note = 0, f"You would have completed the {bperiod:.0f}-month bond."
            elif bperiod and facts["flags"]["prorata"]:
                owed, note = bond["amount"] * (bperiod - worked) / bperiod, "Pro-rata for the months left."
            else:
                owed, note = bond["amount"], "Full amount. The contract does not reduce it for time served."
            lines.append(_line("Service bond you would owe", owed, note, curr))
        nd = max_days(facts, "notice")
        if nd and monthly and not serve:
            lines.append(_line("Pay in place of notice", monthly * nd / 30, f"{nd:.0f} days of notice you would skip.", curr))
        total = sum(l["amount"] for l in lines)
        if lines and monthly and total == 0:
            summary = f"Nothing extra would be owed if you leave after {worked:.0f} months."
        elif lines and monthly:
            summary = f"Leaving after {worked:.0f} months could cost about {format_curr(total, curr)}, which is {total / monthly:.1f} months of your pay."
        elif not lines:
            summary = "No bond or notice cost could be worked out from this contract."

        ctc = (first_amount(facts, "ctc") or {}).get("amount") or (monthly * 12 if monthly else 0)
        bond_amt = bond["amount"] if bond else 0
        at_risk_pct = round(bond_amt / ctc * 100) if ctc and bond_amt else (round(owed / (monthly * max(1, worked)) * 100) if monthly and owed else 0)
        financials = {
            "currency": curr,
            "total_value": ctc or (monthly * 12 if monthly else 0),
            "at_risk_percentage": min(100, at_risk_pct),
            "liability_cap_client": None,
            "liability_cap_provider": bond_amt or None,
            "risk_summary": summary
        }
        return {"inputs": inputs, "lines": lines, "summary": summary, "financials": financials}

    elif ctype == "rental":
        rent = num("monthly_rent", (first_amount(facts, "rent") or {}).get("amount", 0))
        dep = (first_amount(facts, "deposit") or {}).get("amount", 0)
        stay = num("months_stay", 6)
        serve = bool(p.get("serve_notice", False))
        curr_sym = "₹" if curr == "INR" else f"{curr} "
        inputs = [{"key": "monthly_rent", "label": f"Monthly rent ({curr_sym})", "value": rent, "type": "number"},
                  {"key": "months_stay", "label": "Months you would stay", "value": stay, "type": "number"},
                  {"key": "serve_notice", "label": "I will give full notice", "value": serve, "type": "bool"}]
        lock = max_months(facts, "lock_in")
        if lock and rent and stay < lock:
            lines.append(_line("Rent for the rest of the lock-in", rent * (lock - stay), f"{lock - stay:.0f} months left of {lock:.0f}.", curr))
        if dep and "deposit_forfeit" in ids and (not lock or stay < max(lock, 12)):
            lines.append(_line("Deposit you could lose", dep, "The contract allows the landlord to keep it.", curr))
        nd = max_days(facts, "notice")
        if nd and rent and not serve:
            lines.append(_line("Rent in place of notice", rent * nd / 30, f"{nd:.0f} days of notice you would skip.", curr))
        total = sum(l["amount"] for l in lines)
        summary = (f"Moving out after {stay:.0f} months could cost about {format_curr(total, curr)}." if lines else "No exit cost could be worked out from this contract.")

        term_months = max_months(facts, "term") or 11
        total_lease_val = (rent * term_months) + dep
        at_risk_pct = round(dep / total_lease_val * 100) if total_lease_val and dep and "deposit_forfeit" in ids else (round(dep / (rent * 12) * 100) if rent and dep else 0)
        financials = {
            "currency": curr,
            "total_value": total_lease_val or (rent * 11 + dep),
            "at_risk_percentage": at_risk_pct,
            "liability_cap_client": None,
            "liability_cap_provider": None,
            "risk_summary": summary
        }
        return {"inputs": inputs, "lines": lines, "summary": summary, "financials": financials}

    elif ctype == "freelance":
        fee_default = (first_amount(facts, "fee") or {}).get("amount", 0)
        fee = num("project_fee", fee_default)
        hrs = num("extra_revision_hours", 10)
        rate = num("hourly_rate", round(fee_default / 40) if fee_default else 500)
        curr_sym = "₹" if curr == "INR" else f"{curr} "
        inputs = [{"key": "project_fee", "label": f"Project fee ({curr_sym})", "value": fee, "type": "number"},
                  {"key": "hourly_rate", "label": f"Your hourly rate ({curr_sym})", "value": rate, "type": "number"},
                  {"key": "extra_revision_hours", "label": "Extra revision hours you might be pushed into", "value": hrs, "type": "number"}]

        l_cap = first_amount(facts, "liability_cap")
        client_cap = l_cap["amount"] if l_cap else None

        at_risk_amount = round(fee * 0.5) if fee else 0
        at_risk_pct = 50
        for m in facts.get("money", []):
            if m.get("label") == "other" and 0 < m.get("amount", 0) < fee:
                if "70%" in m.get("quote", "") or "final delivery" in m.get("quote", "").lower():
                    at_risk_amount = m["amount"]
                    at_risk_pct = round(at_risk_amount / fee * 100) if fee else 70
                    break
                elif "50%" in m.get("quote", "") or "milestone" in m.get("quote", "").lower():
                    at_risk_amount = m["amount"]
                    at_risk_pct = round(at_risk_amount / fee * 100) if fee else 50
                    break

        has_subjective_withhold = any("dissatisfied" in f.get("why", "").lower() or "withhold" in f.get("why", "").lower() or "subjective" in f.get("title", "").lower() for f in base.get("findings", [])) or "terminate_no_pay" in ids or "pay_on_approval" in ids or any("withhold" in c.get("text", "").lower() and "dissatisfied" in c.get("text", "").lower() for c in base.get("clauses", []))

        if fee:
            lines.append(_line("Total project fee", fee, "Agreed contract value for deliverables.", curr))

        if has_subjective_withhold and at_risk_amount:
            lines.append(_line(f"Fee at risk ({at_risk_pct}% subjective withholding)", at_risk_amount, f"{at_risk_pct}% of the fee can be withheld based on subjective satisfaction.", curr))

        if client_cap is not None:
            lines.append(_line("Client maximum liability to you", client_cap, "Client liability is strictly capped even for willful breach.", curr))
            lines.append(_line("Your liability to client", None, "Uncapped (Unlimited). No financial limit protects you.", curr))

        pd = max_days(facts, "payment_days")
        if pd:
            lines.append(_line("How long you may wait for payment", None, f"Up to {pd:.0f} days, about {pd / 7:.0f} weeks, after invoicing.", curr))
        if "unlimited_revisions" in ids and rate:
            lines.append(_line("Unpaid revision work", hrs * rate, f"{hrs:.0f} hours at your rate. The contract sets no limit.", curr))

        total = sum(l["amount"] or 0 for l in lines if "Total" not in l["label"] and "liability" not in l["label"].lower())
        if has_subjective_withhold and at_risk_amount:
            summary = f"{at_risk_pct}% of the fee ({format_curr(at_risk_amount, curr)}) can be withheld based on subjective satisfaction."
        elif total:
            summary = f"Money you could lose or work for free: about {format_curr(total, curr)}."
        else:
            summary = "No direct money risk could be worked out from this contract."

        financials = {
            "currency": curr,
            "total_value": fee,
            "at_risk_percentage": at_risk_pct if has_subjective_withhold else 0,
            "liability_cap_client": client_cap,
            "liability_cap_provider": None,
            "risk_summary": summary
        }
        return {"inputs": inputs, "lines": lines, "summary": summary, "financials": financials}
    else:
        seen = [(m["label"], m["amount"]) for m in facts["money"]][:6]
        lines = [_line(f"Amount found ({lbl})", amt, "", curr) for lbl, amt in seen]
        total_val = max([m["amount"] for m in facts["money"]], default=0)
        summary = "Amounts found in the contract. Pick the contract type for a full calculation." if lines else "No amounts found."
        financials = {
            "currency": curr,
            "total_value": total_val,
            "at_risk_percentage": 0,
            "liability_cap_client": None,
            "liability_cap_provider": None,
            "risk_summary": summary
        }
        return {"inputs": inputs, "lines": lines, "summary": summary, "financials": financials}


# ---------------------------------------------------------------- negotiation pack
def negotiation_pack(base, name):
    items = [f for f in base["findings"] if f["severity"] in ("high", "medium")]
    pts = "\n".join(f"{i + 1}. {f['title']}: {f.get('negotiation', {}).get('question_to_ask') or f['ask']}" for i, f in enumerate(items))
    email = (f"Subject: A few points to agree before I sign\n\nHi [Name],\n\nThank you for sending the {base['ctype_label'].lower()}. "
             f"I would like to go ahead, and I have a few points I would like to clear first:\n\n{pts}\n\n"
             "I can suggest exact wording for each if that helps. Could we talk this week?\n\nRegards,\n[Your name]") if items else ""
    return {
        "items": [
            {
                "title": f["title"],
                "severity": f["severity"],
                "quote": f["quote"],
                "why": f["why"],
                "ask": f["ask"],
                "fix": f["fix"],
                "negotiation": f.get("negotiation", {}),
                "evidence": f.get("evidence", {}),
                "uncertainty": f.get("uncertainty", {})
            }
            for f in items
        ],
        "email": email
    }


# ---------------------------------------------------------------- full report
def build_report(row, redlines, params=None):
    base = dict(row["base"])
    p = params or {}
    profile_key = p.get("profile") or row.get("profile") or "balanced"
    custom_weights = p.get("custom_weights")

    # Novelty Feature 1: Personalized Risk Profile ranking & weights
    ranked_findings = rank_and_adjust_findings(base["findings"], profile_key, custom_weights)
    base_with_profile = dict(base, findings=ranked_findings)

    rl = evaluate_redlines(base_with_profile, redlines)
    sc = score_report(base_with_profile, rl, ranked_findings)
    start = date.fromisoformat(row["start_date"]) if row.get("start_date") else None

    # Novelty Feature 4: Uncertainty Overview
    clauses = base.get("clauses", [])
    ambiguous_clauses = [c for c in clauses if c.get("uncertainty", {}).get("is_ambiguous")]
    uncertainty_overview = {
        "total_clauses": len(clauses),
        "ambiguous_count": len(ambiguous_clauses),
        "uncertain_findings_count": sum(1 for f in ranked_findings if f.get("uncertainty", {}).get("confidence") == "uncertain"),
        "confidence_score": round(sum(c.get("uncertainty", {}).get("score", 95) for c in clauses) / max(1, len(clauses)))
    }

    preset = PRESET_PROFILES.get(profile_key, PRESET_PROFILES["balanced"])

    return {
        "id": row["id"],
        "name": row["name"],
        "created": row["created"],
        "thread_id": row.get("thread_id", row["id"]),
        "version_num": row.get("version_num", 1),
        "version_notes": row.get("version_notes", ""),
        "profile": profile_key,
        "profile_name": preset["name"],
        "profile_desc": preset["desc"],
        "profile_weights": resolve_profile_weights(profile_key, custom_weights),
        **base_with_profile,
        "redlines": rl,
        **sc,
        "deadlines": build_deadlines(base["facts"], start),
        "money": money_model(base_with_profile, params),
        "pack": negotiation_pack(base_with_profile, row["name"]),
        "dependencies": base.get("dependencies", []),
        "uncertainty_overview": uncertainty_overview
    }


def make_ics(report):
    def esc(s):
        return re.sub(r"([,;])", r"\\\1", s.replace("\n", " "))[:200]
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//ClauseGuard//EN"]
    for i, d in enumerate(report["deadlines"]["dated"]):
        day = d["date"].replace("-", "")
        nxt = (date.fromisoformat(d["date"]) + timedelta(days=1)).strftime("%Y%m%d")
        lines += ["BEGIN:VEVENT", f"UID:cg-{report['id']}-{i}@clauseguard", f"DTSTAMP:{date.today().strftime('%Y%m%d')}T000000Z",
                  f"DTSTART;VALUE=DATE:{day}", f"DTEND;VALUE=DATE:{nxt}", f"SUMMARY:{esc(d['label'] + ' - ' + report['name'])}",
                  f"DESCRIPTION:{esc(d['source'])}", "BEGIN:VALARM", "ACTION:DISPLAY", "TRIGGER:-P7D", "DESCRIPTION:Coming up in 7 days", "END:VALARM", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines)
