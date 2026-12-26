"""FastAPI backend for MEDI-BOT 2.0 clinical decision support prototype."""

from __future__ import annotations

import io
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from pypdf import PdfReader

import clinical_knowledge as ck
import database as db

app = FastAPI(
    title="MEDI-BOT 2.0 API",
    description="Educational AI Medical Intelligence & Clinical Decision Support prototype backend.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event() -> None:
    db.init_db(seed_demo=True)


# ---------------------------------------------------------------------------
# Pydantic Schemas
# ---------------------------------------------------------------------------

class ProfileUpdate(BaseModel):
    is_demo: Optional[bool] = False
    consent_accepted: Optional[bool] = True
    display_label: Optional[str] = None
    age: Optional[int] = Field(default=None, ge=0, le=125)
    biological_sex: Optional[str] = None
    pregnancy_status: Optional[str] = None
    location_country: Optional[str] = "IN"
    existing_conditions: Optional[List[str]] = None
    previous_surgeries: Optional[List[str]] = None
    current_medications: Optional[List[str]] = None
    allergies: Optional[List[str]] = None
    family_history: Optional[List[str]] = None
    lifestyle: Optional[Dict[str, Any]] = None
    previous_investigations: Optional[List[str]] = None


class ConsultRequest(BaseModel):
    mode: str = "general_physician"
    complaint: str = Field(..., min_length=2)
    onset: Optional[str] = ""
    duration: Optional[str] = ""
    frequency: Optional[str] = ""
    severity: Optional[str] = ""
    location: Optional[str] = ""
    associated_symptoms: Optional[str] = ""
    triggers: Optional[str] = ""
    recent_exposures: Optional[str] = ""


class LabParseRequest(BaseModel):
    title: str = "Lab Report"
    report_date: Optional[str] = None
    raw_text: str = Field(..., min_length=3)
    source_type: str = "paste"


class VitalCreateRequest(BaseModel):
    recorded_date: Optional[str] = None
    metric: str
    value: float
    value_secondary: Optional[float] = None
    unit: str
    source: str = "User-reported"
    notes: str = ""


class MedicationCheckRequest(BaseModel):
    medications: List[str] = Field(default_factory=list)
    include_profile_meds: bool = True


class ResetRequest(BaseModel):
    reseed_demo: bool = False


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/api/health")
def health() -> Dict[str, Any]:
    return {"status": "ok", "service": "MEDI-BOT 2.0", "version": "2.0.0"}


@app.get("/api/meta")
def get_meta() -> Dict[str, Any]:
    return {
        "modes": ck.SPECIALTY_MODES,
        "sample_labs": ck.SAMPLE_LAB_TEXTS,
        "medications_catalog": [m["generic_name"] for m in ck.MEDICATIONS_DB],
        "sources": ck.AUTHORITATIVE_SOURCES,
        "roadmap": [
            {"phase": 1, "title": "Intelligent Medical Chatbot", "status": "Active", "detail": "Symptom intake, emergency detection, differential diagnosis"},
            {"phase": 2, "title": "Medical Document Intelligence", "status": "Active", "detail": "PDF/TXT lab parsing, correlation engine, imaging report check"},
            {"phase": 3, "title": "Multispecialty Intelligence", "status": "Active", "detail": "15 specialty modes, cross-specialty reasoning, medication safety"},
            {"phase": 4, "title": "Patient Health Dashboard", "status": "Active", "detail": "Unified record, longitudinal vitals trends, doctor handoff"},
            {"phase": 5, "title": "Clinical Validation", "status": "Next Stage", "detail": "Clinician evaluation, DPDP/CDSCO regulatory & safety review"},
        ],
    }


@app.get("/api/profile")
def get_profile() -> Dict[str, Any]:
    return db.get_profile()


@app.put("/api/profile")
def put_profile(body: ProfileUpdate) -> Dict[str, Any]:
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    return db.update_profile(updates)


@app.post("/api/consult")
def post_consult(body: ConsultRequest) -> Dict[str, Any]:
    profile = db.get_profile()
    intake = {
        "onset": body.onset or "",
        "duration": body.duration or "",
        "frequency": body.frequency or "",
        "severity": body.severity or "",
        "location": body.location or "",
        "associated_symptoms": body.associated_symptoms or "",
        "triggers": body.triggers or "",
        "recent_exposures": body.recent_exposures or "",
    }
    analysis = ck.analyze_symptoms(
        mode=body.mode,
        complaint=body.complaint,
        intake=intake,
        profile=profile,
    )
    saved = db.save_consultation(
        mode=body.mode,
        complaint=body.complaint,
        intake=intake,
        urgency=analysis["urgency"],
        is_emergency=analysis["is_emergency"],
        analysis=analysis,
    )
    return saved


@app.get("/api/consultations")
def get_consultations() -> Dict[str, Any]:
    return {"items": db.list_consultations(limit=30)}


@app.post("/api/labs/parse")
def post_lab_parse(body: LabParseRequest) -> Dict[str, Any]:
    previous = db.list_lab_reports()
    parsed = ck.parse_lab_report(body.raw_text, previous_reports=previous)
    if not parsed["markers"]:
        raise HTTPException(
            status_code=422,
            detail="No recognized laboratory biomarkers found. Try format like 'Hemoglobin: 10.6 g/dL (Ref: 12.0 - 15.5)'.",
        )
    rdate = body.report_date or date.today().isoformat()
    verification = "Demo sample report" if body.source_type == "sample" else "User-pasted / parsed (unverified)"
    saved = db.save_lab_report(
        title=body.title.strip() or f"Lab Report ({rdate})",
        report_date=rdate,
        source_type=body.source_type,
        raw_text=body.raw_text,
        markers=parsed["markers"],
        correlations=parsed["correlations"],
        summary_notes=parsed["summary_notes"],
        verification_status=verification,
    )
    # Also log key numeric trends into vitals_log automatically for longitudinal view
    tracked_keys = {"hba1c", "fasting_glucose", "tsh", "hemoglobin", "ferritin"}
    for mk in parsed["markers"]:
        if mk["key"] in tracked_keys:
            db.add_vital(
                recorded_date=rdate,
                metric=mk["key"],
                value=float(mk["value"]),
                unit=mk["unit"],
                source="Parsed from report",
                notes=body.title,
            )
    return saved


@app.post("/api/labs/upload")
async def post_lab_upload(
    file: UploadFile = File(...),
    title: str = Form("Uploaded Lab Report"),
    report_date: Optional[str] = Form(None),
) -> Dict[str, Any]:
    data = await file.read()
    filename = (file.filename or "report").lower()
    raw_text = ""

    if filename.endswith(".pdf"):
        try:
            reader = PdfReader(io.BytesIO(data))
            pages = [p.extract_text() or "" for p in reader.pages[:15]]
            raw_text = "\n".join(pages)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Could not extract text from PDF: {exc}")
    elif filename.endswith((".txt", ".csv", ".md")):
        raw_text = data.decode("utf-8", errors="ignore")
    else:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format. Please upload a text-based PDF, TXT, or CSV report (or paste text directly).",
        )

    if not raw_text.strip():
        raise HTTPException(
            status_code=422,
            detail="No selectable text found (scanned/image PDF?). Paste the numeric lab lines directly for analysis.",
        )

    previous = db.list_lab_reports()
    parsed = ck.parse_lab_report(raw_text, previous_reports=previous)
    if not parsed["markers"]:
        raise HTTPException(
            status_code=422,
            detail="File text extracted, but no supported lab marker values matched. You can paste formatted lines manually.",
        )

    rdate = report_date or date.today().isoformat()
    saved = db.save_lab_report(
        title=title.strip() or file.filename or f"Uploaded Report ({rdate})",
        report_date=rdate,
        source_type="file_upload",
        raw_text=raw_text,
        markers=parsed["markers"],
        correlations=parsed["correlations"],
        summary_notes=parsed["summary_notes"],
        verification_status=f"Uploaded file '{file.filename}' (unverified extraction)",
    )
    return saved


@app.get("/api/labs")
def get_labs() -> Dict[str, Any]:
    return {"items": db.list_lab_reports()}


@app.delete("/api/labs/{report_id}")
def remove_lab(report_id: int) -> Dict[str, Any]:
    ok = db.delete_lab_report(report_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Lab report not found")
    return {"deleted": True, "id": report_id}


@app.post("/api/imaging/assist")
async def post_imaging_assist(
    modality: str = Form("X-Ray"),
    report_text: str = Form(""),
    file: Optional[UploadFile] = File(None),
) -> Dict[str, Any]:
    file_bytes = None
    filename = ""
    if file is not None:
        file_bytes = await file.read()
        filename = file.filename or "image"
    if not file_bytes and not report_text.strip():
        raise HTTPException(status_code=400, detail="Please attach an imaging file or paste the official radiology/ECG report text.")
    assessment = ck.assess_imaging_submission(modality, filename, file_bytes, report_text)
    saved = db.save_imaging_record(
        modality=modality,
        filename=filename,
        is_readable=assessment["is_readable"],
        report_text=report_text,
        assessment=assessment,
    )
    return saved


@app.get("/api/imaging")
def get_imaging() -> Dict[str, Any]:
    return {"items": db.list_imaging_records()}


@app.post("/api/medications/check")
def post_med_check(body: MedicationCheckRequest) -> Dict[str, Any]:
    profile = db.get_profile()
    combined = list(body.medications)
    if body.include_profile_meds:
        for m in profile.get("current_medications", []):
            if m.lower() not in [x.lower() for x in combined]:
                combined.append(m)
    result = ck.check_medications(combined, profile.get("allergies", []))
    db.log_audit("MEDICATION_SAFETY_CHECK", "pharmacology", f"Checked {len(combined)} medication(s); {len(result['interactions'])} interaction(s), {len(result['allergy_flags'])} allergy flag(s)")
    return {"checked_list": combined, **result}


@app.get("/api/vitals")
def get_vitals(metric: Optional[str] = None) -> Dict[str, Any]:
    return {"items": db.list_vitals(metric=metric)}


@app.post("/api/vitals")
def post_vital(body: VitalCreateRequest) -> Dict[str, Any]:
    rdate = body.recorded_date or date.today().isoformat()
    return db.add_vital(
        recorded_date=rdate,
        metric=body.metric,
        value=body.value,
        value_secondary=body.value_secondary,
        unit=body.unit,
        source=body.source,
        notes=body.notes,
    )


@app.get("/api/preventive")
def get_preventive() -> Dict[str, Any]:
    profile = db.get_profile()
    return ck.build_preventive_plan(profile)


@app.get("/api/handoff")
def get_handoff() -> Dict[str, Any]:
    """Generate concise Doctor Handoff Report combining profile, latest consult, labs, meds & vitals."""
    profile = db.get_profile()
    consults = db.list_consultations(limit=3)
    labs = db.list_lab_reports()
    vitals = db.list_vitals()
    med_check = ck.check_medications(profile.get("current_medications", []), profile.get("allergies", []))

    latest_consult = consults[0] if consults else None
    latest_lab = labs[0] if labs else None
    abnormal_markers = [m for m in (latest_lab["markers"] if latest_lab else []) if m["status"] != "Normal"]

    # Build latest reading per vital metric
    latest_vitals: Dict[str, Dict[str, Any]] = {}
    for v in vitals:
        latest_vitals[v["metric"]] = v

    questions_for_doctor: List[str] = []
    if latest_consult and not latest_consult["is_emergency"]:
        questions_for_doctor.extend(
            [f"Could we evaluate: {inv['test']} ({inv['purpose']})?" for inv in latest_consult["analysis"]["sections"]["5_investigations"][:3]]
        )
    if latest_lab:
        for corr in latest_lab["correlations"]:
            questions_for_doctor.extend(corr.get("next_questions", [])[:2])
    if med_check["interactions"]:
        questions_for_doctor.append("Are timing adjustments or alternatives needed for my flagged medication interactions?")
    if not questions_for_doctor:
        questions_for_doctor = [
            "Which baseline preventive blood tests or screenings are most appropriate for my age and family history?",
            "What specific warning signs should prompt an earlier return visit?",
        ]

    # Build plain Markdown summary for download
    md_lines = [
        "# MEDI-BOT 2.0 — Doctor Consultation Handoff Summary",
        f"*Generated: {db.utc_now()} · AI-prepared patient brief (not a medical diagnosis)*",
        "",
        "## 1. Patient Profile (User-Reported / Editable)",
        f"- **Profile Label:** {profile.get('display_label')}",
        f"- **Age / Biological Sex:** {profile.get('age') or 'Not specified'} / {profile.get('biological_sex') or 'Not specified'}",
        f"- **Reproductive / Pregnancy Relevance:** {profile.get('pregnancy_status') or 'Not specified'}",
        f"- **Existing Conditions:** {', '.join(profile.get('existing_conditions', [])) or 'None recorded'}",
        f"- **Allergies:** {', '.join(profile.get('allergies', [])) or 'None recorded'}",
        f"- **Current Medications:** {', '.join(profile.get('current_medications', [])) or 'None recorded'}",
        f"- **Family History:** {', '.join(profile.get('family_history', [])) or 'None recorded'}",
        "",
        "## 2. Most Recent Symptom Summary",
    ]
    if latest_consult:
        md_lines.append(f"- **Urgency Tier:** {latest_consult['urgency']}")
        md_lines.append(f"- **Mode:** {latest_consult['mode']}")
        md_lines.append(f"- **Complaint:** {latest_consult['complaint']}")
        md_lines.append(f"- **Duration / Severity:** {latest_consult['intake'].get('duration') or '—'} / {latest_consult['intake'].get('severity') or '—'}")
    else:
        md_lines.append("- No symptom consultation recorded yet.")

    md_lines.extend(["", "## 3. Key Laboratory Flags & Correlated Patterns"])
    if latest_lab:
        md_lines.append(f"- **Latest Report:** {latest_lab['title']} ({latest_lab['report_date']}) — *{latest_lab['verification_status']}*")
        for mk in abnormal_markers:
            md_lines.append(f"  - **{mk['test_name']}:** {mk['value']} {mk['unit']} ({mk['status']}, ref {mk['ref_text']})")
        for c in latest_lab["correlations"]:
            md_lines.append(f"  - *Pattern:* {c['pattern']} — {c['explanation']}")
    else:
        md_lines.append("- No laboratory report uploaded yet.")

    md_lines.extend(["", "## 4. Medication Safety Notes"])
    if med_check["interactions"]:
        for i in med_check["interactions"]:
            md_lines.append(f"- **[{i['severity']}]** {' + '.join(i['drugs'])}: {i['effect']}")
    else:
        md_lines.append("- No pairwise interactions flagged among recorded active medications in the prototype database.")

    md_lines.extend(["", "## 5. Suggested Questions for Your Physician"])
    for q in questions_for_doctor[:6]:
        md_lines.append(f"- {q}")

    md_lines.extend([
        "",
        "---",
        "*Note: This handoff brief was prepared by an AI clinical decision support prototype to help structure your consultation. All clinical decisions rest with your licensed physician.*",
    ])

    db.log_audit("GENERATE_HANDOFF", "clinical", "Generated Doctor Handoff Summary report.")

    return {
        "generated_at": db.utc_now(),
        "profile": profile,
        "latest_consultation": latest_consult,
        "latest_lab": latest_lab,
        "abnormal_markers": abnormal_markers,
        "latest_vitals": list(latest_vitals.values()),
        "medication_interactions": med_check["interactions"],
        "allergy_flags": med_check["allergy_flags"],
        "questions_for_doctor": questions_for_doctor[:6],
        "markdown": "\n".join(md_lines),
    }


@app.get("/api/audit")
def get_audit() -> Dict[str, Any]:
    return {
        "logs": db.list_audit_logs(limit=60),
        "security_disclosure": {
            "storage_mode": "Local SQLite database (unencrypted prototype storage)",
            "hipaa_dpdp_certified": False,
            "clinical_device_approved": False,
            "note": (
                "Honesty notice (Module 15): This prototype runs locally in your workspace without production "
                "end-to-end encryption, authentication, or CDSCO/HIPAA certification. Do NOT upload real "
                "identifying protected health information (PHI)."
            ),
        },
    }


@app.post("/api/privacy/reset")
def post_reset(body: ResetRequest) -> Dict[str, Any]:
    db.reset_all_data(reseed_demo=body.reseed_demo)
    return {"reset": True, "reseeded_demo": body.reseed_demo}


# ---------------------------------------------------------------------------
# Serve built React frontend (SPA) so port 8000 exposes the complete app
# ---------------------------------------------------------------------------

FRONTEND_DIST = (Path(__file__).resolve().parent.parent / "frontend" / "dist").resolve()

if (FRONTEND_DIST / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="assets")


@app.get("/{full_path:path}")
def serve_frontend(full_path: str):
    if full_path == "api" or full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="API endpoint not found")
    if FRONTEND_DIST.is_dir():
        if full_path:
            candidate = (FRONTEND_DIST / full_path).resolve()
            if candidate.is_file() and candidate.is_relative_to(FRONTEND_DIST):
                return FileResponse(str(candidate))
        index_file = FRONTEND_DIST / "index.html"
        if index_file.is_file():
            return FileResponse(str(index_file))
    raise HTTPException(status_code=404, detail="Frontend build not found")

