"""Personalized risk profiles and priority-based scoring."""

DIMENSIONS = {
    "fees": {
        "id": "fees",
        "name": "Avoiding Surprise Fees & Liabilities",
        "short": "Surprise Fees",
        "desc": "Capping liquidated damages, bonds, rent hikes, salary cuts, and deposit forfeitures.",
        "icon": "💰",
        "rules": [
            "service_bond", "deposit_forfeit", "salary_deduction", "unlimited_liability",
            "freelancer_penalty", "rent_hike", "tenant_repairs", "broad_indemnity", "slow_payment"
        ]
    },
    "cancel": {
        "id": "cancel",
        "name": "Right to Cancel & Exit Flexibility",
        "short": "Right to Cancel",
        "desc": "Fair notice periods, mutual cancellation rights, avoiding lock-ins and auto-renewals.",
        "icon": "🚪",
        "rules": [
            "unilateral_termination", "auto_renew", "long_notice", "long_lock_in",
            "short_vacate", "no_notice"
        ]
    },
    "ip": {
        "id": "ip",
        "name": "Work Ownership & Intellectual Property",
        "short": "IP Ownership",
        "desc": "Keeping rights to previous work and transferring rights only upon full payment.",
        "icon": "💡",
        "rules": ["ip_broad"]
    },
    "workload": {
        "id": "workload",
        "name": "Fair Workload & Scope Limits",
        "short": "Fair Workload",
        "desc": "Capping revision rounds, preventing unpaid overtime, and stopping subjective approval blocks.",
        "icon": "⏱️",
        "rules": [
            "unlimited_revisions", "unpaid_overtime", "pay_on_approval", "terminate_no_pay"
        ]
    },
    "mobility": {
        "id": "mobility",
        "name": "Career Mobility & Professional Freedom",
        "short": "Career Mobility",
        "desc": "No post-employment non-competes, no document retention, and freedom to take other work.",
        "icon": "🚀",
        "rules": [
            "non_compete", "doc_retention", "exclusivity", "long_probation"
        ]
    },
    "fairness": {
        "id": "fairness",
        "name": "Bilateral Terms & Privacy Rights",
        "short": "Bilateral Terms",
        "desc": "Landlord advance notice before visits, clear refund deadlines, and no unilateral changes.",
        "icon": "⚖️",
        "rules": [
            "landlord_entry", "unilateral_change", "no_payment_terms", "no_refund_terms", "discretionary_pay"
        ]
    }
}

# Mapping of rule_id to its dimension
RULE_TO_DIMENSION = {}
for dim_id, data in DIMENSIONS.items():
    for r in data["rules"]:
        RULE_TO_DIMENSION[r] = dim_id

PRESET_PROFILES = {
    "balanced": {
        "id": "balanced",
        "name": "Balanced (Default)",
        "desc": "Standard balanced risk weighting across all legal categories.",
        "icon": "⚖️",
        "weights": {"fees": 1.0, "cancel": 1.0, "ip": 1.0, "workload": 1.0, "mobility": 1.0, "fairness": 1.0}
    },
    "no_surprise_fees": {
        "id": "no_surprise_fees",
        "name": "Zero Surprise Costs",
        "desc": "Prioritizes your wallet: bonds, penalty fees, rent hikes, and deposit forfeiture.",
        "icon": "🛡️",
        "weights": {"fees": 2.2, "cancel": 1.2, "ip": 0.8, "workload": 1.0, "mobility": 1.0, "fairness": 1.0}
    },
    "exit_flexibility": {
        "id": "exit_flexibility",
        "name": "Right to Cancel & Leave",
        "desc": "Prioritizes flexibility: short notice periods, no lock-in, and bilateral termination.",
        "icon": "🏃",
        "weights": {"fees": 1.0, "cancel": 2.5, "ip": 0.8, "workload": 0.8, "mobility": 1.8, "fairness": 1.2}
    },
    "freelancer_pro": {
        "id": "freelancer_pro",
        "name": "Freelancer & Creator Guard",
        "desc": "Prioritizes payment certainty, IP retention, and capped revision rounds.",
        "icon": "🎨",
        "weights": {"fees": 1.8, "cancel": 1.0, "ip": 2.2, "workload": 2.2, "mobility": 1.2, "fairness": 1.0}
    },
    "tenant_shield": {
        "id": "tenant_shield",
        "name": "Tenant Rights & Security",
        "desc": "Prioritizes deposit return, fair notice for vacating, repair duties, and landlord entry notice.",
        "icon": "🏠",
        "weights": {"fees": 2.0, "cancel": 2.0, "ip": 0.5, "workload": 0.5, "mobility": 0.8, "fairness": 2.2}
    },
    "career_mobility": {
        "id": "career_mobility",
        "name": "Job Seeker & Employee Freedom",
        "desc": "Prioritizes no non-compete, return of original certificates, short probation, and no service bonds.",
        "icon": "💼",
        "weights": {"fees": 1.8, "cancel": 1.8, "ip": 0.8, "workload": 1.2, "mobility": 2.5, "fairness": 1.0}
    }
}


def get_dimension_for_rule(rule_id: str) -> str:
    return RULE_TO_DIMENSION.get(rule_id, "fairness")


def resolve_profile_weights(profile_key: str, custom_weights: dict = None) -> dict:
    preset = PRESET_PROFILES.get(profile_key, PRESET_PROFILES["balanced"])
    weights = dict(preset["weights"])
    if custom_weights and isinstance(custom_weights, dict):
        for k, v in custom_weights.items():
            if k in DIMENSIONS:
                try:
                    weights[k] = max(0.2, min(3.0, float(v)))
                except (ValueError, TypeError):
                    pass
    return weights


def rank_and_adjust_findings(findings: list, profile_key: str = "balanced", custom_weights: dict = None) -> list:
    """Adjusts risk weight and rank order of findings based on user's priority profile."""
    weights = resolve_profile_weights(profile_key, custom_weights)
    sev_rank = {"high": 0, "medium": 1, "low": 2}

    enriched = []
    for f in findings:
        dim = get_dimension_for_rule(f.get("rule_id", ""))
        dim_info = DIMENSIONS.get(dim, {})
        user_weight = weights.get(dim, 1.0)

        # A dimension with weight >= 1.4 is considered a top user priority
        is_priority = user_weight >= 1.4
        adjusted_weight = max(1, round(f.get("weight", 6) * user_weight))

        item = dict(f)
        item["dimension"] = dim
        item["dimension_name"] = dim_info.get("name", "General Terms")
        item["dimension_short"] = dim_info.get("short", "General")
        item["dimension_icon"] = dim_info.get("icon", "⚖️")
        item["is_priority"] = is_priority
        item["profile_weight_mult"] = user_weight
        item["adjusted_weight"] = adjusted_weight
        enriched.append(item)

    # Sort: User's priority matches first, then severity (high > medium > low), then adjusted weight
    enriched.sort(key=lambda x: (
        0 if x["is_priority"] else 1,
        sev_rank.get(x["severity"], 1),
        -x["adjusted_weight"]
    ))
    return enriched
