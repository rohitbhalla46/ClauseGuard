"""Evidence-backed explanations: Exact snippet evidence, statutory benchmarks, and diff triggers."""

BENCHMARKS = {
    "non_compete": "Indian Contract Act 1872, Section 27 declares agreements in restraint of trade, profession, or business void. While employers often include them to deter departures, post-employment non-competes are unenforceable against employees under settled Supreme Court precedent (Niranjan Shankar Golikari v. Century Spg & Mfg).",
    "service_bond": "Under Indian Contract Act Section 74, liquidated damages or bond amounts are only enforceable if they represent genuine pre-estimates of actual damage, not in terrorem penalties. Courts require employers to prove documented training expenditure and enforce only pro-rata recovery.",
    "doc_retention": "Retention of original academic certificates violates labor laws and directives from UGC and AICTE. Employers have no legal lien over an employee's personal qualification records.",
    "deposit_forfeit": "Model Tenancy Act and standard state tenancy norms stipulate security deposits must be refunded within a maximum of 30 days after tenant handover, less only documented damages beyond normal wear and tear.",
    "landlord_entry": "Common law right to quiet enjoyment and Model Tenancy Act provisions require landlords to give at least 24 hours' prior written notice before inspecting rented premises, except in emergencies.",
    "unilateral_termination": "The principle of mutuality in contract law requires that cancellation rights and notice periods be reciprocal, especially in contracts of adhesion (standard-form contracts).",
    "unlimited_liability": "Commercial best practices and standard limitation of liability standards establish liability caps (typically 100% to 200% of aggregate annual contract fees) to maintain an insurable, proportionate risk profile.",
    "auto_renew": "Consumer protection and modern commercial contract guidelines require opt-in renewal or mandatory advance written notice (30 to 60 days) before an agreement automatically locks in for another full term.",
    "unlimited_revisions": "Freelancing and consulting norms establish fixed deliverable specifications with 2-3 structured revision rounds. Uncapped revisions constitute uncompensated scope expansion.",
    "pay_on_approval": "Under sales of goods and service delivery jurisprudence, acceptance cannot be unreasonably delayed. Standard contracts specify a 'deemed acceptance' window (typically 7-14 business days).",
    "ip_broad": "Copyright Act 1957 provides that ownership in commissioned works transfers according to the contract. In independent contractor relationships, moral rights and pre-existing IP remain with the creator, and deliverables transfer only upon full payment."
}


def build_finding_evidence(finding: dict, clause_text: str = "") -> dict:
    """Builds evidence-backed context and statutory/market benchmarks for a finding."""
    rule_id = finding.get("rule_id", "")
    quote = finding.get("quote", "").strip()
    benchmark = BENCHMARKS.get(rule_id, "Standard commercial contracting norms require mutual, reciprocal terms with reasonable notice periods.")

    # Contextual sentence excerpt
    context = quote
    if clause_text and quote and quote in clause_text:
        idx = clause_text.find(quote)
        start = max(0, idx - 80)
        end = min(len(clause_text), idx + len(quote) + 80)
        prefix = "..." if start > 0 else ""
        suffix = "..." if end < len(clause_text) else ""
        context = f"{prefix}{clause_text[start:end].strip()}{suffix}"

    return {
        "exact_quote": quote,
        "context_snippet": context,
        "benchmark": benchmark,
        "evidence_summary": f"Flagged based on exact wording in the contract text: \"{quote[:100]}{'...' if len(quote) > 100 else ''}\"",
        "legal_basis": benchmark
    }
