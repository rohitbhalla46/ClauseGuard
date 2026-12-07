"""Contract comparison engine: Clause alignment, evidence diffs, and role-based 'What changed for me?' summaries."""
import difflib
import re

ROLE_LABELS = {
    "tenant": "Tenant",
    "freelancer": "Freelancer / Consultant",
    "employee": "Employee / Candidate",
    "vendor": "Vendor / Service Provider"
}


def _clean_str(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "")).strip().lower()


def _clause_similarity(a: dict, b: dict) -> float:
    """Returns 0.0 to 1.0 similarity between two clauses based on titles and text."""
    if a.get("number") and b.get("number") and a["number"] == b["number"]:
        base_boost = 0.3
    else:
        base_boost = 0.0

    t1, t2 = _clean_str(a.get("title", "")), _clean_str(b.get("title", ""))
    if t1 and t2 and (t1 == t2 or t1 in t2 or t2 in t1):
        title_boost = 0.35
    else:
        title_boost = 0.0

    b1, b2 = _clean_str(a.get("text", "")), _clean_str(b.get("text", ""))
    seq = difflib.SequenceMatcher(None, b1, b2).ratio()
    return min(1.0, base_boost + title_boost + (0.5 * seq))


def align_clauses(old_clauses: list, new_clauses: list) -> list:
    """Aligns clauses between old and new versions using best matching."""
    matched_new = set()
    aligned = []

    for oc in old_clauses:
        best_match = None
        best_sim = 0.0
        for nc in new_clauses:
            if nc["id"] in matched_new:
                continue
            sim = _clause_similarity(oc, nc)
            if sim > best_sim:
                best_sim = sim
                best_match = nc

        if best_match and best_sim >= 0.40:
            matched_new.add(best_match["id"])
            aligned.append({
                "status": "unchanged" if _clean_str(oc["text"]) == _clean_str(best_match["text"]) else "modified",
                "similarity": round(best_sim, 2),
                "old_clause": oc,
                "new_clause": best_match
            })
        else:
            aligned.append({
                "status": "removed",
                "similarity": 0.0,
                "old_clause": oc,
                "new_clause": None
            })

    for nc in new_clauses:
        if nc["id"] not in matched_new:
            aligned.append({
                "status": "added",
                "similarity": 0.0,
                "old_clause": None,
                "new_clause": nc
            })

    return aligned


def classify_clause_change(status: str, old_c: dict, new_c: dict, old_findings: list, new_findings: list, role: str) -> dict:
    """Classifies a change as favorable, unfavorable, or neutral with role-specific explanation."""
    if status == "unchanged":
        return {
            "impact": "neutral",
            "summary": "No change to this clause.",
            "evidence": ""
        }

    old_text = old_c.get("text", "") if old_c else ""
    new_text = new_c.get("text", "") if new_c else ""

    old_f_ids = {f["rule_id"] for f in old_findings if old_c and f.get("clause_id") == old_c["id"]}
    new_f_ids = {f["rule_id"] for f in new_findings if new_c and f.get("clause_id") == new_c["id"]}

    resolved = old_f_ids - new_f_ids
    introduced = new_f_ids - old_f_ids

    # Analyze textual indicators
    favorable_signals = []
    unfavorable_signals = []

    if resolved:
        favorable_signals.append(f"Fixed previously flagged risk(s): {', '.join(resolved)}.")
    if introduced:
        unfavorable_signals.append(f"Introduced new risk warning(s): {', '.join(introduced)}.")

    # Check for quantitative improvements (e.g. notice days, lock-in, deposit)
    # Check notice reduction
    m_old_notice = re.search(r"(\d+)\s*(?:days?|months?)\s+notice", old_text, re.I)
    m_new_notice = re.search(r"(\d+)\s*(?:days?|months?)\s+notice", new_text, re.I)
    if m_old_notice and m_new_notice:
        try:
            n_old = int(m_old_notice.group(1))
            n_new = int(m_new_notice.group(1))
            if n_new < n_old:
                favorable_signals.append(f"Notice period reduced from {n_old} to {n_new} days.")
            elif n_new > n_old:
                unfavorable_signals.append(f"Notice period increased from {n_old} to {n_new} days.")
        except ValueError:
            pass

    # Check revisions
    if re.search(r"unlimited\s+revisions", old_text, re.I) and not re.search(r"unlimited\s+revisions", new_text, re.I):
        favorable_signals.append("Unlimited revisions clause was removed.")
    elif not re.search(r"unlimited\s+revisions", old_text, re.I) and re.search(r"unlimited\s+revisions", new_text, re.I):
        unfavorable_signals.append("Unlimited revisions requirement was added.")

    # Check non-compete
    if re.search(r"non-?compete", old_text, re.I) and not re.search(r"non-?compete", new_text, re.I):
        favorable_signals.append("Non-compete restriction was removed.")
    elif not re.search(r"non-?compete", old_text, re.I) and re.search(r"non-?compete", new_text, re.I):
        unfavorable_signals.append("Non-compete restriction was newly introduced.")

    # Determine net impact
    if len(unfavorable_signals) > len(favorable_signals):
        impact = "unfavorable"
        summary = " ".join(unfavorable_signals) or "Added stricter obligations or restrictions."
    elif len(favorable_signals) > len(unfavorable_signals):
        impact = "favorable"
        summary = " ".join(favorable_signals) or "Terms improved in your favor."
    else:
        if status == "added":
            impact = "unfavorable" if introduced else "neutral"
            summary = "New clause added to the contract."
        elif status == "removed":
            impact = "favorable" if resolved else "neutral"
            summary = "Clause removed from the contract."
        else:
            impact = "neutral"
            summary = "Minor phrasing or wording updates without significant risk change."

    return {
        "impact": impact,
        "summary": summary,
        "favorable_points": favorable_signals,
        "unfavorable_points": unfavorable_signals
    }


def generate_role_summary(diff_items: list, old_report: dict, new_report: dict, role: str) -> dict:
    """Generates the 'What changed for me?' executive summary tailored to a specific role."""
    favorable = []
    unfavorable = []
    neutral = []

    for item in diff_items:
        cls = item["classification"]
        title = (item["new_clause"] or item["old_clause"] or {}).get("title") or f"Clause {item.get('display_num', '')}"
        entry = {
            "clause_title": title,
            "status": item["status"],
            "summary": cls["summary"],
            "old_text": (item["old_clause"] or {}).get("text", ""),
            "new_text": (item["new_clause"] or {}).get("text", "")
        }
        if cls["impact"] == "favorable":
            favorable.append(entry)
        elif cls["impact"] == "unfavorable":
            unfavorable.append(entry)
        else:
            if item["status"] != "unchanged":
                neutral.append(entry)

    score_diff = new_report["score"] - old_report["score"]
    role_name = ROLE_LABELS.get(role, "Signer")

    # Construct executive bottom line
    if score_diff > 10:
        overall_takeaway = f"As a {role_name}, this draft is significantly safer for you (+{score_diff} safe-to-sign points). Key risks were successfully mitigated or removed."
    elif score_diff < -10:
        overall_takeaway = f"Caution: As a {role_name}, this draft is considerably riskier than the previous version ({score_diff} points). Several protective terms were weakened or new restrictions were added."
    elif favorable and not unfavorable:
        overall_takeaway = f"As a {role_name}, all changes in this revision are in your favor."
    elif unfavorable and not favorable:
        overall_takeaway = f"As a {role_name}, the changes in this version favor the other party. We recommend pushing back on the flagged items."
    elif favorable and unfavorable:
        overall_takeaway = f"As a {role_name}, this is a mixed revision. You gained improvements in {len(favorable)} area(s), but {len(unfavorable)} clause(s) introduce new or increased commitments."
    else:
        overall_takeaway = f"As a {role_name}, the legal effect is essentially unchanged between these two versions."

    return {
        "role": role,
        "role_label": role_name,
        "executive_takeaway": overall_takeaway,
        "score_delta": score_diff,
        "favorable": favorable,
        "unfavorable": unfavorable,
        "neutral": neutral,
        "counts": {
            "favorable": len(favorable),
            "unfavorable": len(unfavorable),
            "neutral": len(neutral)
        }
    }


def compare_contracts(old_report: dict, new_report: dict, preferred_role: str = None) -> dict:
    """Full side-by-side comparison with evidence diffs and role-based summary."""
    old_base = old_report
    new_base = new_report

    # Determine default role based on contract type
    ctype = new_base.get("ctype", old_base.get("ctype", "other"))
    default_role = "tenant" if ctype == "rental" else "freelancer" if ctype == "freelance" else "employee" if ctype == "offer" else "vendor"
    active_role = preferred_role if preferred_role in ROLE_LABELS else default_role

    aligned = align_clauses(old_base.get("clauses", []), new_base.get("clauses", []))

    diff_items = []
    for i, al in enumerate(aligned):
        oc = al["old_clause"]
        nc = al["new_clause"]
        cls = classify_clause_change(al["status"], oc, nc, old_base.get("findings", []), new_base.get("findings", []), active_role)

        diff_items.append({
            "id": f"diff-{i + 1}",
            "display_num": (nc or oc or {}).get("number", str(i + 1)),
            "status": al["status"],
            "similarity": al["similarity"],
            "old_clause": oc,
            "new_clause": nc,
            "classification": cls
        })

    # Track resolved and introduced findings
    old_rule_ids = {f["rule_id"]: f for f in old_base.get("findings", [])}
    new_rule_ids = {f["rule_id"]: f for f in new_base.get("findings", [])}

    resolved_findings = [old_rule_ids[rid] for rid in (set(old_rule_ids.keys()) - set(new_rule_ids.keys()))]
    introduced_findings = [new_rule_ids[rid] for rid in (set(new_rule_ids.keys()) - set(old_rule_ids.keys()))]
    persisting_findings = [new_rule_ids[rid] for rid in (set(old_rule_ids.keys()) & set(new_rule_ids.keys()))]

    # Generate role summaries for all roles so UI can switch instantly
    role_summaries = {}
    for r_key in ROLE_LABELS.keys():
        role_summaries[r_key] = generate_role_summary(diff_items, old_base, new_base, r_key)

    return {
        "old_id": old_base.get("id"),
        "old_name": old_base.get("name"),
        "old_score": old_base.get("score"),
        "old_verdict": old_base.get("verdict"),
        "new_id": new_base.get("id"),
        "new_name": new_base.get("name"),
        "new_score": new_base.get("score"),
        "new_verdict": new_base.get("verdict"),
        "score_delta": new_base.get("score", 0) - old_base.get("score", 0),
        "active_role": active_role,
        "role_summary": role_summaries[active_role],
        "all_role_summaries": role_summaries,
        "diff_items": diff_items,
        "resolved_findings": resolved_findings,
        "introduced_findings": introduced_findings,
        "persisting_findings": persisting_findings,
        "stats": {
            "modified": sum(1 for d in diff_items if d["status"] == "modified"),
            "added": sum(1 for d in diff_items if d["status"] == "added"),
            "removed": sum(1 for d in diff_items if d["status"] == "removed"),
            "unchanged": sum(1 for d in diff_items if d["status"] == "unchanged"),
            "resolved_risks_count": len(resolved_findings),
            "new_risks_count": len(introduced_findings)
        }
    }
