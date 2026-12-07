"""Negotiation suggestions: Diplomatic questions, rationale talking points, and tiered compromise clauses."""

PLAYBOOK = {
    "unlimited_liability": {
        "question": "Could we align the liability cap with standard commercial norms, capped at the fees paid in the past 12 months?",
        "rationale": [
            "Unlimited liability creates uninsurable risk disproportionate to contract value.",
            "Standard business contracts across industries cap mutual liability at 1x to 2x contract value.",
            "A mutual cap protects both parties equally against catastrophic open-ended claims."
        ],
        "primary_fix": "Each party's total liability under this agreement shall not exceed the total amount paid or payable in the preceding twelve (12) months.",
        "fallback_fix": "Each party's total aggregate liability shall not exceed two times (2x) the total fees paid under this agreement, excluding gross negligence or willful misconduct."
    },
    "broad_indemnity": {
        "question": "Could we clarify the indemnity clause so it applies strictly to third-party claims arising from proven direct breaches or negligence?",
        "rationale": [
            "Broad indemnity forces one party to defend claims they did not cause or control.",
            "Direct contractual damages are already covered under breach of contract provisions.",
            "Mutual indemnity for third-party IP or statutory claims is fair and standard."
        ],
        "primary_fix": "Each party shall indemnify the other only for third-party claims arising directly from its own proven material breach of this agreement or gross negligence.",
        "fallback_fix": "The indemnity shall be limited to direct third-party losses, subject to the overall limitation of liability cap set forth in this agreement."
    },
    "auto_renew": {
        "question": "Could we either make renewal require written consent, or ensure a written reminder is sent 30 days before the renewal date?",
        "rationale": [
            "Automatic renewal can trap parties into another term inadvertently due to a missed administrative calendar date.",
            "Requiring written agreement encourages an annual check-in to confirm both parties remain satisfied."
        ],
        "primary_fix": "This agreement shall renew only upon the mutual written agreement of both parties prior to the expiration date.",
        "fallback_fix": "If this agreement auto-renews, the counterparty shall deliver a written reminder notice at least thirty (30) days prior to the renewal deadline."
    },
    "unilateral_termination": {
        "question": "Could we make the right to terminate mutual, with the same notice period applying to both parties?",
        "rationale": [
            "One-sided termination leaves the signer vulnerable to sudden loss of livelihood or premises without notice.",
            "Mutual termination is a bedrock principle of good-faith contracting."
        ],
        "primary_fix": "Either party may terminate this agreement at any time by giving thirty (30) days' prior written notice to the other party.",
        "fallback_fix": "Either party may terminate this agreement upon thirty (30) days' written notice, or immediately in the event of an uncured material breach after fourteen (14) days' cure period."
    },
    "unilateral_change": {
        "question": "Could we ensure that any amendment to this agreement requires written consent signed by both parties?",
        "rationale": [
            "Allowing one party to unilaterally alter terms undermines the agreed budget, scope, and commitments.",
            "Written change orders protect both parties from misunderstandings."
        ],
        "primary_fix": "No change, amendment, or variation to this agreement shall be valid unless agreed in writing and signed by authorized representatives of both parties.",
        "fallback_fix": "Any operational changes proposed shall require at least thirty (30) days' advance written notice, and either party may terminate without penalty if they do not accept the changes."
    },
    "non_compete": {
        "question": "Could we limit the non-compete restriction strictly to the duration of our engagement, and remove post-termination restrictions?",
        "rationale": [
            "Under Section 27 of the Indian Contract Act, 1872, post-employment non-compete covenants are generally void as restraint of trade.",
            "Legitimate business interests (confidentiality, IP, and non-solicitation) can be fully safeguarded without barring livelihood."
        ],
        "primary_fix": "The restriction on working for competitors shall apply only during the active term of this agreement and shall terminate upon separation.",
        "fallback_fix": "Post-termination restrictions shall be limited to 3 months, restricted strictly to direct named competitors in the same city, and subject to payment of 50% monthly stipend during the restriction period."
    },
    "service_bond": {
        "question": "Could we remove the service bond, or adjust it so any reimbursement is strictly pro-rata for actual, documented third-party training costs?",
        "rationale": [
            "Fixed lump-sum bonds operate as penal liquidated damages under Indian labor jurisprudence if not tied to actual expense.",
            "A pro-rata reduction fairly reflects the value the company has already received from completed months of service."
        ],
        "primary_fix": "Any recovery of specialized training costs shall be limited to actual, documented external training expenditures and reduced pro-rata for each completed month of service.",
        "fallback_fix": "If the employee separates within twelve (12) months, training cost reimbursement shall be capped at ₹50,000, reducing by 1/12th for each completed month of service."
    },
    "doc_retention": {
        "question": "Would it be acceptable if the company inspects and verifies original certificates on the joining date and retains only attested photocopies?",
        "rationale": [
            "Original educational documents are personal property and retaining them is discouraged by educational and labor authorities.",
            "Attested photocopies or DigiLocker digital verification provide complete legal verification without physical retention risks."
        ],
        "primary_fix": "The Company shall inspect original educational certificates for verification on the date of joining and return them the same day. Only photocopies shall be retained in HR files.",
        "fallback_fix": "The Company shall verify documents digitally or return all originals within three (3) working days of joining against an acknowledgment receipt."
    },
    "deposit_forfeit": {
        "question": "Could we specify that the security deposit will be refunded in full within 15 days of vacating, less only verified unpaid utility bills or structural damage beyond normal wear and tear?",
        "rationale": [
            "A security deposit is meant to secure legitimate dues, not serve as a penalty.",
            "Fair tenancy practice requires an itemized deduction statement and a strict return deadline."
        ],
        "primary_fix": "The security deposit shall be refunded in full within fifteen (15) days of vacating the premises, subject only to deductions for documented unpaid utilities and physical damages beyond ordinary wear and tear.",
        "fallback_fix": "The security deposit shall be returned within thirty (30) days of vacating, accompanied by written receipts for any repair deductions."
    },
    "landlord_entry": {
        "question": "Could we include a clause requiring 24 hours' prior notice before property visits or inspections, except in case of emergencies?",
        "rationale": [
            "The tenant pays rent for peaceful, quiet possession and privacy.",
            "24 hours' notice gives the tenant reasonable opportunity to be present."
        ],
        "primary_fix": "The Landlord may enter the premises for necessary inspection only after giving at least twenty-four (24) hours' advance notice, at mutually convenient times, except in genuine emergencies.",
        "fallback_fix": "Inspections shall occur no more than once per quarter, with at least 48 hours' prior written notice."
    },
    "rent_hike": {
        "question": "Could we cap the annual rent escalation at 5% to 7% upon renewal, rather than leaving it open-ended?",
        "rationale": [
            "Predictable escalation allows the tenant to plan finances responsibly.",
            "Standard residential rental market escalation across Indian cities is 5% to 8% annually."
        ],
        "primary_fix": "In the event the agreement is renewed for an additional term, the monthly rent shall increase by no more than five percent (5%) of the then-current rent.",
        "fallback_fix": "Rent increases upon renewal shall be capped at seven percent (7%) annually, mutually agreed sixty (60) days prior to lease expiry."
    },
    "tenant_repairs": {
        "question": "Could we clarify that the tenant is responsible for day-to-day minor maintenance (e.g. fuses, tap washers), while structural, plumbing, and seepage repairs remain with the landlord?",
        "rationale": [
            "Tenants do not own the asset and should not bear capital expenditure or structural repairs.",
            "A monetary threshold (e.g., repairs up to ₹1,000) prevents ambiguity."
        ],
        "primary_fix": "The Tenant shall be responsible for routine minor maintenance costing under ₹1,000. All major, structural, electrical, and plumbing repairs shall remain the Landlord's responsibility.",
        "fallback_fix": "Costs of repairs arising from normal ageing and structural elements shall be borne by the Landlord."
    },
    "pay_on_approval": {
        "question": "Could we add a deemed acceptance clause stating that deliverables are accepted if no written revisions are requested within 7 business days of delivery?",
        "rationale": [
            "Subjective approval delays freeze freelancer cash flow indefinitely.",
            "A deemed acceptance window ensures prompt review and timely milestone completion."
        ],
        "primary_fix": "Deliverables shall be deemed approved and accepted if the Client does not provide written, specific feedback within seven (7) business days of submission.",
        "fallback_fix": "Milestone reviews shall be completed within ten (10) business days, following which payment for that milestone shall be processed automatically."
    },
    "unlimited_revisions": {
        "question": "Could we define the project scope to include up to two rounds of revisions, with additional scope changes billed at an agreed hourly rate?",
        "rationale": [
            "Unlimited revisions cause scope creep and project delivery delays for both parties.",
            "Capping rounds incentivizes clear, consolidated feedback."
        ],
        "primary_fix": "The agreed fee includes two (2) consolidated rounds of feedback and revisions. Any additional changes or scope expansions shall be billed at ₹[rate]/hour.",
        "fallback_fix": "Up to three (3) rounds of minor adjustments are included within thirty (30) days of initial draft submission; subsequent alterations require a separate change order."
    },
    "terminate_no_pay": {
        "question": "Could we ensure that in the event of termination, the client pays pro-rata for all work completed and milestones achieved up to the termination date?",
        "rationale": [
            "A freelancer or vendor invests irreversible time and resources into the project.",
            "Payment for work done protects against sudden client cancellation."
        ],
        "primary_fix": "Upon termination of this agreement for any reason, the Client shall promptly pay the Freelancer for all hours worked and deliverables completed up to the date of termination.",
        "fallback_fix": "If the project is cancelled before completion, the Freelancer shall retain any advance deposit and receive a pro-rated payment for completed milestones."
    },
    "long_notice": {
        "question": "Could we align the notice period to a standard 30 days for both parties?",
        "rationale": [
            "A 60 to 90-day notice period hinders career mobility and increases transition frictions.",
            "30 days provides ample time for knowledge transfer and handover."
        ],
        "primary_fix": "Either party may terminate employment by giving thirty (30) days' prior written notice to the other party.",
        "fallback_fix": "Notice shall be thirty (30) days during probation and sixty (60) days post-confirmation, with the option for buyout by mutual consent."
    },
    "long_lock_in": {
        "question": "Could we shorten the lock-in period to 6 months, after which either party may terminate with 1 month notice?",
        "rationale": [
            "A multi-year lock-in poses immense hardship if circumstances or job locations change unexpectedly.",
            "6 months provides the landlord stability while preserving reasonable tenant flexibility."
        ],
        "primary_fix": "The lock-in period shall be six (6) months from the commencement date. Following expiry of the lock-in, either party may terminate upon one (1) month's written notice.",
        "fallback_fix": "If vacating during the lock-in due to unforeseen relocation or job transfer, tenant liability shall be limited to forfeiting one month's rent rather than the remaining lease term."
    },
    "slow_payment": {
        "question": "Could we agree on payment terms of 15 to 30 days from invoice date, with 30% to 50% payable upfront?",
        "rationale": [
            "Waiting 45 to 90 days creates cash flow strain for independent contractors.",
            "An advance deposit secures scheduled time on the calendar."
        ],
        "primary_fix": "Invoices shall be payable within fifteen (15) days of receipt. Thirty percent (30%) of the total project fee shall be paid in advance upon signing.",
        "fallback_fix": "Invoices shall be paid within thirty (30) days of receipt, with a 1.5% monthly late fee on amounts overdue by more than fourteen (14) days."
    }
}


def get_negotiation_guidance(rule_id: str, default_ask: str = "", default_fix: str = "") -> dict:
    """Returns detailed negotiation guidance including question to raise, rationale talking points, and alternative wording."""
    entry = PLAYBOOK.get(rule_id)
    if entry:
        return {
            "question_to_ask": entry["question"],
            "rationale_points": entry["rationale"],
            "primary_counter_wording": entry["primary_fix"],
            "fallback_counter_wording": entry["fallback_fix"]
        }
    else:
        # Generate clean fallback for custom or unlisted rules
        return {
            "question_to_ask": f"Could we revisit this clause to ensure the terms are mutual and balanced? Specifically: {default_ask}",
            "rationale_points": [
                "Balanced contractual terms ensure a predictable and cooperative working relationship.",
                "Customizing this clause aligns the agreement with standard commercial expectations."
            ],
            "primary_counter_wording": default_fix or "Both parties agree to act in good faith and provide reasonable written notice before enforcing this provision.",
            "fallback_counter_wording": default_fix or "The parties shall resolve any dispute under this clause through mutual consultation within fourteen (14) business days."
        }
