"""Comprehensive end-to-end integration tests using httpx AsyncClient."""
import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.extract import clean  # noqa: E402
from app.main import app  # noqa: E402
import httpx


async def test_e2e_endpoints():
    print("\n--- Running End-to-End API Integration Tests ---")
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        # 1. Test Static frontend serving
        res = await client.get("/")
        assert res.status_code == 200
        assert "ClauseGuard" in res.text
        print("✓ Frontend index.html served properly.")

        # 2. Test Samples
        res = await client.get("/api/samples")
        assert res.status_code == 200
        samples = res.json()
        assert len(samples) > 0
        sample_key = samples[0]["key"]
        print(f"✓ Samples endpoint returned {len(samples)} samples. Using sample '{sample_key}'.")

        # 3. Analyze sample contract
        res = await client.post(f"/api/samples/{sample_key}")
        assert res.status_code == 200
        cid = res.json()["id"]
        print(f"✓ Contract created with ID {cid}.")

        # 4. Get report
        res = await client.get(f"/api/contracts/{cid}")
        assert res.status_code == 200
        rep = res.json()
        assert "findings" in rep
        assert "uncertainty_overview" in rep
        assert "dependencies" in rep
        print(f"✓ Contract report fetched. Safe-to-sign score: {rep['score']}. Found {len(rep['findings'])} findings.")

        # 5. Feature 1: Personalized Risk Profiles
        res = await client.get("/api/profiles")
        assert res.status_code == 200
        profiles_data = res.json()
        assert len(profiles_data["presets"]) >= 5
        assert len(profiles_data["dimensions"]) >= 6

        # Update profile to 'no_surprise_fees'
        res = await client.post(f"/api/contracts/{cid}/profile", json={"profile": "no_surprise_fees"})
        assert res.status_code == 200
        updated_rep = res.json()
        assert updated_rep["profile"] == "no_surprise_fees"
        assert "Zero Surprise Costs" in updated_rep["profile_name"]
        print("✓ Feature 1 (Personalized Risk Profile) successfully applied via API.")

        # 6. Feature 6: Dependencies
        res = await client.get(f"/api/contracts/{cid}/dependencies")
        assert res.status_code == 200
        deps = res.json()
        assert "dependencies" in deps
        print(f"✓ Feature 6 (Dependencies) API returned {len(deps['dependencies'])} links.")

        # 7. Feature 7: Add a new version (Timeline)
        counter_draft_text = clean((ROOT / "data" / "sample_contracts" / f"{sample_key}.txt").read_text(encoding="utf-8"))
        counter_draft_text += "\n\nClause 99. Termination: Either party may terminate with 30 days notice."

        res = await client.post(
            f"/api/contracts/{cid}/version",
            data={"text": counter_draft_text, "name": f"{rep['name']} Revised Draft", "notes": "Negotiated counter-proposal"}
        )
        assert res.status_code == 200
        v2_id = res.json()["id"]
        print(f"✓ Feature 7 (Add Version) created Version 2 with ID {v2_id}.")

        # Get timeline
        res = await client.get(f"/api/contracts/{cid}/timeline")
        assert res.status_code == 200
        timeline = res.json()
        assert timeline["total_versions"] >= 2
        assert len(timeline["key_terms"]) >= 2
        print(f"✓ Feature 7 (Timeline) tracks {timeline['total_versions']} versions and key terms evolution.")

        # 8. Features 2 & 3: Compare versions & 'What changed for me?'
        res = await client.get(f"/api/contracts/{cid}/compare/{v2_id}")
        assert res.status_code == 200
        cmp = res.json()
        assert "role_summary" in cmp
        assert "all_role_summaries" in cmp
        assert "diff_items" in cmp
        assert cmp["role_summary"]["role_label"] in ["Tenant", "Freelancer / Consultant", "Employee / Candidate", "Vendor / Service Provider"]
        print(f"✓ Features 2 & 3 (What Changed For Me & Evidence Diff) verified for role {cmp['role_summary']['role_label']}.")

        # 9. Feature 8: Regional Language Translation API
        res = await client.get(f"/api/contracts/{cid}/translate?lang=hi")
        assert res.status_code == 200
        hi_rep = res.json()
        assert hi_rep["lang"] == "hi"

        res = await client.get(f"/api/contracts/{cid}/translate?lang=pa")
        assert res.status_code == 200
        pa_rep = res.json()
        assert pa_rep["lang"] == "pa"

        res = await client.post("/api/translate-clause", json={"title": "Termination", "text": "Notice of termination", "lang": "hi"})
        assert res.status_code == 200
        assert "समाप्ति" in res.json()["topic"]
        print("✓ Feature 8 (Regional Language Support) verified for Hindi and Punjabi.")

        # 10. Negotiation word pack
        res = await client.get(f"/api/contracts/{cid}/pack.docx")
        assert res.status_code == 200
        assert len(res.content) > 1000
        print("✓ Word document negotiation pack export generated successfully.")

        print("\n==============================================")
        print("ALL API END-TO-END TESTS COMPLETED SUCCESSFULLY!")
        print("==============================================")


if __name__ == "__main__":
    asyncio.run(test_e2e_endpoints())
