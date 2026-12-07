"""Comprehensive unit and integration tests for all 8 novelty features."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.analysis import analyze, build_report  # noqa: E402
from app.comparator import compare_contracts  # noqa: E402
from app.db import add_contract, add_version, get_timeline  # noqa: E402
from app.dependencies import detect_dependencies  # noqa: E402
from app.evidence import build_finding_evidence  # noqa: E402
from app.extract import clean  # noqa: E402
from app.languages import simplify_clause_text, translate_finding, translate_report_payload  # noqa: E402
from app.negotiation import get_negotiation_guidance  # noqa: E402
from app.profiles import DIMENSIONS, PRESET_PROFILES, rank_and_adjust_findings  # noqa: E402
from app.uncertainty import assess_clause_uncertainty, enrich_finding_uncertainty  # noqa: E402


def test_feature_1_personalized_risk_profile():
    print("\n--- Testing Feature 1: Personalized Risk Profile ---")
    acme_text = clean((ROOT / "data" / "sample_contracts" / "offer_letter_acme.txt").read_text(encoding="utf-8"))
    base = analyze(acme_text)
    findings = base["findings"]
    assert len(findings) > 0

    # 1. Test balanced profile
    balanced = rank_and_adjust_findings(findings, "balanced")
    assert len(balanced) == len(findings)

    # 2. Test 'no_surprise_fees' profile (fees dimension boosted)
    fee_prioritized = rank_and_adjust_findings(findings, "no_surprise_fees")
    # Finding with 'service_bond' belongs to fees and should have is_priority True
    bond_finding = next(f for f in fee_prioritized if f["rule_id"] == "service_bond")
    assert bond_finding["is_priority"] is True
    assert bond_finding["dimension"] == "fees"
    assert bond_finding["adjusted_weight"] > bond_finding["weight"]

    # 3. Test 'career_mobility' profile (mobility dimension boosted)
    mobility_prioritized = rank_and_adjust_findings(findings, "career_mobility")
    nc_finding = next(f for f in mobility_prioritized if f["rule_id"] == "non_compete")
    assert nc_finding["is_priority"] is True
    assert nc_finding["dimension"] == "mobility"
    print("✓ Personalized risk profiles correctly adjust weights and prioritize findings.")


def test_feature_2_and_3_what_changed_and_evidence():
    print("\n--- Testing Feature 2: 'What changed for me?' Summary & Feature 3: Evidence ---")
    acme_v1 = clean((ROOT / "data" / "sample_contracts" / "offer_letter_acme.txt").read_text(encoding="utf-8"))
    # Create revised version v2 where non-compete is removed and notice is reduced to 30 days
    acme_v2 = acme_v1.replace("90 days notice", "30 days notice").replace(
        "For a period of 2 years post-separation, you shall not join or work for any competitor.",
        "You agree to maintain confidentiality of company information after separation."
    )

    base_v1 = analyze(acme_v1)
    base_v2 = analyze(acme_v2)

    cid_v1 = add_contract("Acme Offer v1", base_v1)
    cid_v2 = add_version(cid_v1, "Acme Offer v2", base_v2, version_notes="Removed non-compete, reduced notice")

    rep_v1 = build_report({"id": cid_v1, "name": "Acme v1", "created": "2026-11-22", "start_date": None, "base": base_v1, "profile": "balanced"}, [])
    rep_v2 = build_report({"id": cid_v2, "name": "Acme v2", "created": "2026-11-22", "start_date": None, "base": base_v2, "profile": "balanced"}, [])

    cmp = compare_contracts(rep_v1, rep_v2, preferred_role="employee")

    # Score should improve in v2
    assert cmp["new_score"] > cmp["old_score"], f"Expected score increase, got {cmp['old_score']} -> {cmp['new_score']}"
    assert cmp["score_delta"] > 0

    # Role summary should highlight favorable improvements
    role_sum = cmp["role_summary"]
    assert role_sum["role"] == "employee"
    assert len(role_sum["favorable"]) > 0
    assert any("Notice period reduced" in f["summary"] or "non-compete" in f["summary"].lower() for f in role_sum["favorable"])
    assert "Employee" in role_sum["executive_takeaway"]

    # Evidence verification: check that diff items contain exact old_text and new_text
    modified_items = [d for d in cmp["diff_items"] if d["status"] == "modified"]
    assert len(modified_items) > 0
    for mod in modified_items:
        assert mod["old_clause"]["text"] != mod["new_clause"]["text"]

    # Check evidence benchmarks in findings
    for f in rep_v1["findings"]:
        ev = f.get("evidence", {})
        assert "exact_quote" in ev
        assert "benchmark" in ev
        assert len(ev["benchmark"]) > 0

    print("✓ Role-based 'What changed for me?' and evidence diffs generated correctly.")


def test_feature_4_uncertainty_indicators():
    print("\n--- Testing Feature 4: Uncertainty Indicators ---")
    ambiguous_clause = "The Company reserves the right to modify compensation and duties from time to time at its sole and absolute discretion."
    unc = assess_clause_uncertainty(ambiguous_clause)
    assert unc["is_ambiguous"] is True
    assert unc["confidence"] in ("medium", "uncertain")
    assert len(unc["issues"]) >= 2
    assert any("discretion" in iss["label"].lower() for iss in unc["issues"])

    clear_clause = "Either party may terminate this agreement by giving thirty (30) days' written notice."
    unc_clear = assess_clause_uncertainty(clear_clause)
    assert unc_clear["is_ambiguous"] is False
    assert unc_clear["confidence"] == "high"
    print("✓ Uncertainty indicators detect ambiguous legalese and assign confidence accurately.")


def test_feature_5_negotiation_suggestions():
    print("\n--- Testing Feature 5: Negotiation Suggestions ---")
    guidance = get_negotiation_guidance("non_compete")
    assert "question_to_ask" in guidance
    assert "Section 27" in " ".join(guidance["rationale_points"])
    assert "primary_counter_wording" in guidance
    assert "fallback_counter_wording" in guidance
    assert len(guidance["primary_counter_wording"]) > 20
    assert len(guidance["fallback_counter_wording"]) > 20
    print("✓ Negotiation guidance provides diplomatic questions, rationale, and tiered counter-wording.")


def test_feature_6_clause_dependencies():
    print("\n--- Testing Feature 6: Clause Dependency Alerts ---")
    rental_text = clean((ROOT / "data" / "sample_contracts" / "rental_agreement_verma.txt").read_text(encoding="utf-8"))
    base = analyze(rental_text)
    deps = base.get("dependencies", [])
    assert len(deps) > 0

    # In rental agreement, Lock-in and Deposit interact
    dep_types = {d["rule_id"] for d in deps}
    assert "lockin_deposit" in dep_types or "term_renewal" in dep_types
    print(f"✓ Detected {len(deps)} cross-clause dependencies in rental contract.")


def test_feature_7_contract_timeline():
    print("\n--- Testing Feature 7: Contract Change Timeline ---")
    text_v1 = "Clause 1. Term: The tenancy shall be for 11 months with a lock-in period of 6 months.\n\nClause 2. Notice: Either party may give 30 days notice."
    base_v1 = analyze(text_v1, "rental")
    cid_v1 = add_contract("Verma Flat Lease (v1)", base_v1)

    text_v2 = "Clause 1. Term: The tenancy shall be for 11 months with no lock-in period.\n\nClause 2. Notice: Either party may give 30 days notice."
    base_v2 = analyze(text_v2, "rental")
    cid_v2 = add_version(cid_v1, "Verma Flat Lease (v2)", base_v2, version_notes="Removed lock-in")

    timeline = get_timeline(cid_v2)
    assert len(timeline) >= 2
    assert timeline[0]["version_num"] == 1
    assert timeline[1]["version_num"] == 2
    assert timeline[1]["thread_id"] == timeline[0]["thread_id"]
    print(f"✓ Version timeline tracks progression: {len(timeline)} versions linked in thread {timeline[0]['thread_id']}.")


def test_feature_8_regional_languages():
    print("\n--- Testing Feature 8: Regional Language Support (Hindi, Punjabi, Simpler English) ---")
    mock_finding = {
        "rule_id": "service_bond",
        "title": "Service bond or recovery of costs",
        "why": "If you leave early you must pay the company a fixed amount.",
        "ask": "Remove the bond.",
        "fix": "Any recovery shall be limited to actual expenses."
    }

    # Hindi
    hi_f = translate_finding(mock_finding, "hi")
    assert "सेवा बॉन्ड" in hi_f["title"]
    assert "नौकरी" in hi_f["why"]

    # Punjabi
    pa_f = translate_finding(mock_finding, "pa")
    assert "ਸੇਵਾ ਬਾਂਡ" in pa_f["title"]
    assert "ਨੌਕਰੀ" in pa_f["why"]

    # Simpler English
    en_simple_f = translate_finding(mock_finding, "en_simple")
    assert "bond" in en_simple_f["title"].lower()

    # Clause simplification
    sample_legalese = "Notwithstanding anything contained herein, the Tenant shall forthwith indemnify and hold harmless the Landlord."
    simplified = simplify_clause_text("Indemnity", sample_legalese, "en_simple")
    assert "regardless of what else is written here" in simplified["simplified_text"].lower()

    hi_clause = simplify_clause_text("Termination", "Either party may terminate with notice", "hi")
    assert "समाप्ति" in hi_clause["topic"]

    pa_clause = simplify_clause_text("Termination", "Either party may terminate with notice", "pa")
    assert "ਸਮਝੌਤਾ ਖ਼ਤਮ" in pa_clause["topic"]

    print("✓ Regional language translation and plain English simplification verified.")


if __name__ == "__main__":
    test_feature_1_personalized_risk_profile()
    test_feature_2_and_3_what_changed_and_evidence()
    test_feature_4_uncertainty_indicators()
    test_feature_5_negotiation_suggestions()
    test_feature_6_clause_dependencies()
    test_feature_7_contract_timeline()
    test_feature_8_regional_languages()
    print("\n==========================================")
    print("ALL 8 NOVELTY FEATURE TESTS PASSED 100%!")
    print("==========================================")
