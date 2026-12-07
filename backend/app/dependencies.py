"""Clause dependency analysis: Map and detect interactions between interconnected contract provisions."""
import re

DEPENDENCY_RULES = [
    {
        "id": "term_renewal",
        "tag_a": "Termination",
        "tag_b": "Renewal",
        "title": "Termination Notice interacts with Auto-Renewal Window",
        "explanation": "Changing your termination notice period alters your effective deadline to stop auto-renewal. If your agreement auto-renews unless notice is given 30 days prior, and your general notice is 60 days, you must serve non-renewal notice at least 60 days before lease/contract end.",
        "risk_tip": "Check that the notice deadline in the renewal clause aligns with the notice period in the termination clause."
    },
    {
        "id": "lockin_deposit",
        "tag_a": "Lock-in",
        "tag_b": "Deposit",
        "title": "Lock-In Clause directly controls Security Deposit Refund",
        "explanation": "If you vacate or terminate during the lock-in period, the landlord or client will invoke the deposit forfeiture clause to withhold your entire security deposit.",
        "risk_tip": "Negotiate an exception to lock-in penalties for unavoidable relocation or job transfer."
    },
    {
        "id": "payment_ip",
        "tag_a": "Payment",
        "tag_b": "Intellectual property",
        "title": "Payment Terms interact with Intellectual Property Ownership",
        "explanation": "If copyright or work product transfers 'upon creation' rather than 'upon receipt of full payment', the other party legally owns your work even if they default or terminate without paying your invoice.",
        "risk_tip": "Ensure the IP clause explicitly states that ownership transfers only after full payment of all invoiced amounts."
    },
    {
        "id": "probation_notice",
        "tag_a": "Probation",
        "tag_b": "Notice period",
        "title": "Probation Terms interact with Notice Period Obligations",
        "explanation": "Employment contracts often establish a long 60-90 day notice period in the termination clause. If the probation clause does not provide a separate, shorter notice period (e.g. 7-15 days), the employer may demand the full 90 days even if you resign within your first month.",
        "risk_tip": "Explicitly state that a reduced notice period (such as 7 to 15 days) applies during the probation period."
    },
    {
        "id": "indemnity_liability",
        "tag_a": "Liability",
        "tag_b": "Liability",  # indemnity and liability cap
        "title": "Indemnity Clauses frequently bypass the Liability Cap",
        "explanation": "Even if the agreement has a clause capping maximum liability to 12 months fees, broad indemnity language usually carves itself out or operates without limit unless specifically harmonized.",
        "risk_tip": "Ensure the limitation of liability cap expressly encompasses any indemnification obligations."
    },
    {
        "id": "notice_bond",
        "tag_a": "Notice period",
        "tag_b": "Bond and recovery",
        "title": "Notice Period Shortfall triggers Salary Recovery & Bond Deductions",
        "explanation": "If you cannot or do not serve the complete notice period, the bond or recovery clause authorizes deductions from your final settlement or files damages claims for notice-in-lieu.",
        "risk_tip": "Ensure the contract allows a buyout option at the employee's discretion at basic salary rate."
    },
    {
        "id": "scope_revision",
        "tag_a": "Scope of work",
        "tag_b": "Payment",
        "title": "Scope Definitions control Revision and Extra Work Billing",
        "explanation": "Vague scope definitions make it easy for the client to claim that new feature requests or redesigns are 'minor revisions' included in the flat fee rather than billable add-ons.",
        "risk_tip": "Tie revision limits directly to an itemized deliverable specification."
    }
]


def detect_dependencies(clauses: list) -> list:
    """Finds cross-clause dependencies in the contract based on clause tags and text signals."""
    results = []
    by_tag = {}
    for c in clauses:
        for t in c.get("tags", []):
            by_tag.setdefault(t, []).append(c)

    seen_pairs = set()

    for rule in DEPENDENCY_RULES:
        tag_a = rule["tag_a"]
        tag_b = rule["tag_b"]

        # Special check for indemnity vs liability cap inside Liability tag
        if tag_a == "Liability" and tag_b == "Liability":
            indem_clauses = [c for c in clauses if re.search(r"indemnif", c["text"], re.I)]
            cap_clauses = [c for c in clauses if re.search(r"cap|limit(?:ation)?\s+of\s+liability|aggregate\s+liability", c["text"], re.I)]
            for ca in indem_clauses:
                for cb in cap_clauses:
                    if ca["id"] != cb["id"]:
                        pair = tuple(sorted([ca["id"], cb["id"]]))
                        if pair not in seen_pairs:
                            seen_pairs.add(pair)
                            results.append({
                                "rule_id": rule["id"],
                                "title": rule["title"],
                                "clause_a_id": ca["id"],
                                "clause_a_title": ca["title"] or f"Clause {ca.get('number', ca['id'] + 1)}",
                                "clause_b_id": cb["id"],
                                "clause_b_title": cb["title"] or f"Clause {cb.get('number', cb['id'] + 1)}",
                                "explanation": rule["explanation"],
                                "risk_tip": rule["risk_tip"]
                            })
            continue

        clauses_a = by_tag.get(tag_a, [])
        clauses_b = by_tag.get(tag_b, [])

        for ca in clauses_a:
            for cb in clauses_b:
                if ca["id"] != cb["id"]:
                    pair = tuple(sorted([ca["id"], cb["id"]]))
                    if pair not in seen_pairs:
                        seen_pairs.add(pair)
                        results.append({
                            "rule_id": rule["id"],
                            "title": rule["title"],
                            "clause_a_id": ca["id"],
                            "clause_a_title": ca["title"] or f"Clause {ca.get('number', ca['id'] + 1)}",
                            "clause_b_id": cb["id"],
                            "clause_b_title": cb["title"] or f"Clause {cb.get('number', cb['id'] + 1)}",
                            "explanation": rule["explanation"],
                            "risk_tip": rule["risk_tip"]
                        })

    return results


def link_finding_dependencies(finding: dict, dependencies: list) -> list:
    """Returns any dependencies that involve this finding's clause."""
    cid = finding.get("clause_id")
    if cid is None:
        return []
    linked = []
    for d in dependencies:
        if d["clause_a_id"] == cid or d["clause_b_id"] == cid:
            other_id = d["clause_b_id"] if d["clause_a_id"] == cid else d["clause_a_id"]
            other_title = d["clause_b_title"] if d["clause_a_id"] == cid else d["clause_a_title"]
            linked.append({
                "dependency_id": d["rule_id"],
                "title": d["title"],
                "other_clause_id": other_id,
                "other_clause_title": other_title,
                "explanation": d["explanation"],
                "risk_tip": d["risk_tip"]
            })
    return linked
