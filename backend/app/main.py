from datetime import date
from pathlib import Path
from typing import Optional, Union

from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import db
from .analysis import REDLINE_KINDS, analyze, build_report, make_ics, redline_label
from .comparator import ROLE_LABELS, compare_contracts
from .export import pack_docx, pack_pdf
from .extract import clean, extract_text
from .facts import first_amount, max_days, max_months
from .languages import LANG_NAMES, simplify_clause_text, translate_report_payload
from .profiles import DIMENSIONS, PRESET_PROFILES

ROOT = Path(__file__).resolve().parents[2]
SAMPLES = ROOT / "data" / "sample_contracts"
app = FastAPI(title="ClauseGuard")


def _report(cid, params=None):
    row = db.get_contract(cid)
    if not row:
        raise HTTPException(404, "Contract not found")
    return build_report(row, db.list_redlines(), params)


@app.post("/api/analyze")
async def analyze_contract(file: Optional[UploadFile] = File(None), text: str = Form(""), ctype: str = Form("auto"), name: str = Form("")):
    try:
        if file and file.filename:
            body = extract_text(file.filename, await file.read())
            name = name or file.filename.rsplit(".", 1)[0]
        else:
            body = clean(text)
            name = name or "Pasted contract"
    except ValueError as e:
        raise HTTPException(400, str(e))
    if len(body.split()) < 40:
        raise HTTPException(400, "That is too short to review. Add the full contract text.")
    cid = db.add_contract(name, analyze(body, ctype))
    return {"id": cid}


@app.get("/api/samples")
def samples():
    return [{"key": p.stem, "name": p.stem.replace("_", " ").title()} for p in sorted(SAMPLES.glob("*.txt"))]


@app.post("/api/samples/{key}")
def analyze_sample(key: str):
    p = SAMPLES / f"{Path(key).name}.txt"
    if not p.exists():
        raise HTTPException(404, "No such sample")
    return {"id": db.add_contract(key.replace("_", " ").title(), analyze(clean(p.read_text(encoding="utf-8"))))}


@app.get("/api/contracts")
def contracts():
    rl, out = db.list_redlines(), []
    for row in db.list_contracts():
        r = build_report(row, rl)
        out.append({
            "id": r["id"],
            "name": r["name"],
            "ctype_label": r["ctype_label"],
            "created": r["created"],
            "score": r["score"],
            "verdict": r["verdict"],
            "version_num": r.get("version_num", 1),
            "thread_id": r.get("thread_id", r["id"]),
            "high": sum(f["severity"] == "high" for f in r["findings"])
        })
    return out


@app.get("/api/contracts/{cid}")
def contract(cid: int):
    return _report(cid)


@app.delete("/api/contracts/{cid}")
def delete_contract(cid: int):
    db.delete_contract(cid)
    return {"ok": True}


# ---------------------------------------------------------------- Novelty Feature 1: Personalized Risk Profile
class ProfileUpdate(BaseModel):
    profile: str
    custom_weights: Optional[dict] = None


@app.get("/api/profiles")
def get_profiles():
    return {
        "presets": list(PRESET_PROFILES.values()),
        "dimensions": list(DIMENSIONS.values())
    }


@app.post("/api/contracts/{cid}/profile")
def set_contract_profile(cid: int, body: ProfileUpdate):
    if body.profile not in PRESET_PROFILES and body.profile != "custom":
        raise HTTPException(400, "Unknown profile")
    db.set_profile(cid, body.profile)
    return _report(cid, {"profile": body.profile, "custom_weights": body.custom_weights})


# ---------------------------------------------------------------- Novelty Feature 7: Contract Change Timeline & Versions
@app.post("/api/contracts/{cid}/version")
async def add_new_version(cid: int, file: Optional[UploadFile] = File(None), text: str = Form(""), name: str = Form(""), notes: str = Form("")):
    parent = db.get_contract(cid)
    if not parent:
        raise HTTPException(404, "Parent contract not found")
    try:
        if file and file.filename:
            body = extract_text(file.filename, await file.read())
            name = name or f"{parent['name']} (v{(parent['version_num'] or 1) + 1})"
        else:
            body = clean(text)
            name = name or f"{parent['name']} (v{(parent['version_num'] or 1) + 1})"
    except ValueError as e:
        raise HTTPException(400, str(e))
    if len(body.split()) < 40:
        raise HTTPException(400, "That is too short to review. Add the full contract text.")

    ctype_hint = parent["base"].get("ctype", "auto")
    new_cid = db.add_version(cid, name, analyze(body, ctype_hint), version_notes=notes)
    return {"id": new_cid, "parent_id": cid}


@app.get("/api/contracts/{cid}/timeline")
def contract_timeline(cid: int):
    target = db.get_contract(cid)
    if not target:
        raise HTTPException(404, "Contract not found")
    versions = db.get_timeline(cid)
    rl = db.list_redlines()

    timeline_items = []
    key_terms_table = []

    for v_row in versions:
        rep = build_report(v_row, rl)
        base = rep
        facts = base.get("facts", {})
        findings = base.get("findings", [])
        rule_set = {f["rule_id"] for f in findings}

        # Extract snapshot of key terms
        notice_d = max_days(facts, "notice")
        notice_str = f"{int(notice_d)} days" if notice_d else "Not specified"

        lock_m = max_months(facts, "lock_in")
        lock_str = f"{int(lock_m)} months" if lock_m else "None"

        bond_amt = first_amount(facts, "bond")
        bond_str = f"₹{int(bond_amt['amount']):,}" if bond_amt else "No bond"

        non_compete = "Restricted (High Risk)" if "non_compete" in rule_set else "None (Safe)"
        revisions = "Unlimited (Risky)" if "unlimited_revisions" in rule_set else "Capped / Fair"
        deposit_terms = "Forfeiture risk" if "deposit_forfeit" in rule_set else "Protected"

        timeline_items.append({
            "id": rep["id"],
            "version_num": rep.get("version_num", 1),
            "name": rep["name"],
            "created": rep["created"],
            "score": rep["score"],
            "verdict": rep["verdict"],
            "notes": rep.get("version_notes", ""),
            "high_risks": sum(f["severity"] == "high" for f in findings),
            "total_risks": len(findings)
        })

        key_terms_table.append({
            "id": rep["id"],
            "version_num": rep.get("version_num", 1),
            "name": rep["name"],
            "score": rep["score"],
            "notice_period": notice_str,
            "lock_in": lock_str,
            "service_bond": bond_str,
            "non_compete": non_compete,
            "revisions": revisions,
            "deposit": deposit_terms
        })

    return {
        "current_id": cid,
        "thread_id": target["thread_id"],
        "versions": timeline_items,
        "key_terms": key_terms_table,
        "total_versions": len(timeline_items)
    }


# ---------------------------------------------------------------- Novelty Feature 2, 3: Compare & Role Summary
@app.get("/api/contracts/{cid}/compare/{other_cid}")
def compare_two_contracts(cid: int, other_cid: int, role: Optional[str] = Query(None)):
    old_rep = _report(cid)
    new_rep = _report(other_cid)
    return compare_contracts(old_rep, new_rep, preferred_role=role)


# ---------------------------------------------------------------- Novelty Feature 8: Regional Language Support
@app.get("/api/contracts/{cid}/translate")
def translate_contract(cid: int, lang: str = Query("en")):
    if lang not in LANG_NAMES:
        raise HTTPException(400, f"Unsupported language. Supported: {list(LANG_NAMES.keys())}")
    rep = _report(cid)
    return translate_report_payload(rep, lang)


class ClauseTranslateRequest(BaseModel):
    title: str = ""
    text: str
    lang: str = "en_simple"


@app.post("/api/translate-clause")
def translate_single_clause(body: ClauseTranslateRequest):
    if body.lang not in LANG_NAMES:
        raise HTTPException(400, "Unsupported language")
    return simplify_clause_text(body.title, body.text, body.lang)


# ---------------------------------------------------------------- Novelty Feature 6: Dependencies
@app.get("/api/contracts/{cid}/dependencies")
def contract_dependencies(cid: int):
    rep = _report(cid)
    return {"dependencies": rep.get("dependencies", [])}


# ---------------------------------------------------------------- Existing start date, money, pack, redlines, alerts
class StartDate(BaseModel):
    date: Optional[str] = None


@app.post("/api/contracts/{cid}/start-date")
def start_date(cid: int, body: StartDate):
    if body.date:
        try:
            date.fromisoformat(body.date)
        except ValueError:
            raise HTTPException(400, "Use a valid date")
    db.set_start_date(cid, body.date or None)
    return _report(cid)["deadlines"]


@app.post("/api/contracts/{cid}/money")
def money(cid: int, params: dict):
    return _report(cid, params)["money"]


@app.get("/api/contracts/{cid}/pack.docx")
def pack(cid: int):
    r = _report(cid)
    return Response(pack_docx(r), media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    headers={"Content-Disposition": f'attachment; filename="negotiation-pack-{cid}.docx"'})


@app.get("/api/contracts/{cid}/pack.pdf")
def pack_pdf_endpoint(cid: int):
    r = _report(cid)
    return Response(pack_pdf(r), media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="negotiation-pack-{cid}.pdf"'})


@app.get("/api/contracts/{cid}/deadlines.ics")
def ics(cid: int):
    return Response(make_ics(_report(cid)), media_type="text/calendar",
                    headers={"Content-Disposition": f'attachment; filename="deadlines-{cid}.ics"'})


class RedLine(BaseModel):
    kind: str
    value: Optional[Union[str, int, float]] = ""


@app.get("/api/redlines")
def redlines():
    kinds = [{"kind": k, **{x: v for x, v in m.items() if x != "label"}, "label": m["label"].replace("{v}", "___")} for k, m in REDLINE_KINDS.items()]
    rules = [{**r, "label": redline_label(r["kind"], r["value"])} for r in db.list_redlines()]
    return {"kinds": kinds, "rules": rules}


@app.post("/api/redlines")
def add_redline(body: RedLine):
    meta = REDLINE_KINDS.get(body.kind)
    if not meta:
        raise HTTPException(400, "Unknown rule")
    if meta["input"] and str(body.value).strip() == "":
        raise HTTPException(400, "Enter a value for this rule")
    return {"id": db.add_redline(body.kind, body.value if meta["input"] else "")}


@app.delete("/api/redlines/{rid}")
def delete_redline(rid: int):
    db.delete_redline(rid)
    return {"ok": True}


@app.get("/api/alerts")
def alerts():
    rl, items, waiting = db.list_redlines(), [], []
    for row in db.list_contracts():
        r = build_report(row, rl)
        for d in r["deadlines"]["dated"]:
            items.append({"contract_id": r["id"], "contract": r["name"], **d})
        if r["deadlines"]["relative"] and not r["deadlines"]["start_date"]:
            waiting.append({"contract_id": r["id"], "contract": r["name"], "count": len(r["deadlines"]["relative"])})
    items.sort(key=lambda x: x["date"])
    return {"items": items, "waiting": waiting}


app.mount("/", StaticFiles(directory=ROOT / "frontend", html=True), name="frontend")
