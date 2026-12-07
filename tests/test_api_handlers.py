"""Direct unit tests for all FastAPI router functions in app.main."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.main import (  # noqa: E402
    ClauseTranslateRequest,
    ProfileUpdate,
    analyze_sample,
    compare_two_contracts,
    contract,
    contract_dependencies,
    contract_timeline,
    contracts,
    get_profiles,
    samples,
    set_contract_profile,
    translate_contract,
    translate_single_clause,
)


def run_api_handler_tests():
    print("--- Running Direct API Handler Tests ---")

    # 1. Test samples()
    s_list = samples()
    assert len(s_list) > 0
    key = s_list[0]["key"]
    print(f"✓ samples() returned {len(s_list)} samples. First: {key}")

    # 2. Test analyze_sample()
    res = analyze_sample(key)
    assert "id" in res
    cid = res["id"]
    print(f"✓ analyze_sample('{key}') created contract id {cid}")

    # 3. Test contract() report
    rep = contract(cid)
    assert rep["id"] == cid
    assert "score" in rep
    assert "findings" in rep
    assert "dependencies" in rep
    assert "uncertainty_overview" in rep
    print(f"✓ contract({cid}) returned report with score={rep['score']}, findings={len(rep['findings'])}")

    # 4. Test get_profiles()
    p_data = get_profiles()
    assert len(p_data["presets"]) >= 5
    assert len(p_data["dimensions"]) >= 6
    print(f"✓ get_profiles() returned {len(p_data['presets'])} presets, {len(p_data['dimensions'])} dimensions")

    # 5. Test set_contract_profile()
    up_rep = set_contract_profile(cid, ProfileUpdate(profile="no_surprise_fees"))
    assert up_rep["profile"] == "no_surprise_fees"
    assert "Zero Surprise Costs" in up_rep["profile_name"]
    print(f"✓ set_contract_profile() successfully updated profile to: {up_rep['profile_name']}")

    # 6. Test contract_timeline()
    timeline = contract_timeline(cid)
    assert "versions" in timeline
    assert len(timeline["versions"]) >= 1
    assert "key_terms" in timeline
    print(f"✓ contract_timeline() returned {len(timeline['versions'])} version(s) in thread")

    # 7. Test contract_dependencies()
    deps = contract_dependencies(cid)
    assert "dependencies" in deps
    print(f"✓ contract_dependencies() returned {len(deps['dependencies'])} links")

    # 8. Test translate_contract()
    hi_rep = translate_contract(cid, lang="hi")
    assert hi_rep["lang"] == "hi"
    pa_rep = translate_contract(cid, lang="pa")
    assert pa_rep["lang"] == "pa"
    en_simple_rep = translate_contract(cid, lang="en_simple")
    assert en_simple_rep["lang"] == "en_simple"
    print("✓ translate_contract() succeeded for Hindi, Punjabi, and Simpler English")

    # 9. Test translate_single_clause()
    cl_trans = translate_single_clause(ClauseTranslateRequest(title="Termination Clause", text="Notice period shall be 30 days.", lang="hi"))
    assert "समाप्ति" in cl_trans["topic"]
    print("✓ translate_single_clause() translated clause to Hindi successfully")

    # 10. Test contracts() list
    c_list = contracts()
    assert len(c_list) > 0
    print(f"✓ contracts() list returned {len(c_list)} items")

    print("\n==============================================")
    print("ALL API HANDLER TESTS PASSED WITH 100% SUCCESS!")
    print("==============================================")


if __name__ == "__main__":
    run_api_handler_tests()
