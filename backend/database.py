"""SQLite persistence layer for MEDI-BOT 2.0 prototype.

Stores patient profile, consultations, lab reports, biomarker history,
longitudinal vitals, medications, and privacy audit logs.
Note: Local unencrypted SQLite storage intended for prototype/educational use only.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

DB_PATH = Path(__file__).parent / "medibot.db"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(seed_demo: bool = True) -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS patient_profile (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                is_demo INTEGER NOT NULL DEFAULT 1,
                consent_accepted INTEGER NOT NULL DEFAULT 1,
                display_label TEXT NOT NULL DEFAULT 'Sample Patient (Editable)',
                age INTEGER,
                biological_sex TEXT,
                pregnancy_status TEXT,
                location_country TEXT DEFAULT 'IN',
                existing_conditions TEXT NOT NULL DEFAULT '[]',
                previous_surgeries TEXT NOT NULL DEFAULT '[]',
                current_medications TEXT NOT NULL DEFAULT '[]',
                allergies TEXT NOT NULL DEFAULT '[]',
                family_history TEXT NOT NULL DEFAULT '[]',
                lifestyle TEXT NOT NULL DEFAULT '{}',
                previous_investigations TEXT NOT NULL DEFAULT '[]',
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS consultations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mode TEXT NOT NULL,
                complaint TEXT NOT NULL,
                intake_json TEXT NOT NULL,
                urgency TEXT NOT NULL,
                is_emergency INTEGER NOT NULL DEFAULT 0,
                analysis_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS lab_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                report_date TEXT NOT NULL,
                source_type TEXT NOT NULL,
                verification_status TEXT NOT NULL DEFAULT 'User-uploaded / parsed',
                raw_text TEXT,
                markers_json TEXT NOT NULL,
                correlations_json TEXT NOT NULL,
                summary_notes TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS vitals_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recorded_date TEXT NOT NULL,
                metric TEXT NOT NULL,
                value REAL NOT NULL,
                value_secondary REAL,
                unit TEXT NOT NULL,
                source TEXT NOT NULL DEFAULT 'User-reported',
                notes TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS imaging_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                modality TEXT NOT NULL,
                filename TEXT,
                is_readable INTEGER NOT NULL DEFAULT 1,
                report_text TEXT,
                assessment_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                category TEXT NOT NULL,
                details TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        row = conn.execute("SELECT id FROM patient_profile WHERE id = 1").fetchone()
        if row is None and seed_demo:
            _seed_demo_data(conn)
        elif row is None:
            conn.execute(
                """
                INSERT INTO patient_profile (id, is_demo, consent_accepted, display_label, updated_at)
                VALUES (1, 0, 1, 'New Patient Profile', ?)
                """,
                (utc_now(),),
            )
        conn.commit()


def _seed_demo_data(conn: sqlite3.Connection) -> None:
    now = utc_now()
    conn.execute(
        """
        INSERT INTO patient_profile (
            id, is_demo, consent_accepted, display_label,
            age, biological_sex, pregnancy_status, location_country,
            existing_conditions, previous_surgeries, current_medications,
            allergies, family_history, lifestyle, previous_investigations, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            1,
            1,
            1,
            "Demo Patient Profile (Editable)",
            34,
            "Female",
            "Not pregnant (regular cycles)",
            "IN",
            json.dumps(["Subclinical hypothyroidism (under review)", "Mild seasonal allergic rhinitis"]),
            json.dumps([]),
            json.dumps(["Levothyroxine", "Vitamin D3", "Cetirizine"]),
            json.dumps(["Penicillin (mild rash reported)"]),
            json.dumps(["Type 2 diabetes (father)", "Hypertension (mother)", "Iron-deficiency anemia (sister)"]),
            json.dumps(
                {
                    "sleep_hours": 6.5,
                    "exercise": "Brisk walking 3x/week",
                    "smoking": "Never",
                    "alcohol": "Occasional",
                    "diet": "Vegetarian-leaning home cooked meals",
                    "stress": "Moderate work stress",
                }
            ),
            json.dumps(["CBC & Ferritin (Oct 2026)", "Thyroid profile (Jul 2026)", "HbA1c (Jul 2026)"]),
            now,
        ),
    )

    vitals_seed = [
        ("2026-04-12", "blood_pressure", 118, 76, "mmHg", "Clinic check", "Routine visit"),
        ("2026-07-08", "blood_pressure", 122, 78, "mmHg", "Home monitor", "Morning reading"),
        ("2026-10-15", "blood_pressure", 124, 80, "mmHg", "Home monitor", "After work"),
        ("2026-12-10", "blood_pressure", 120, 78, "mmHg", "Home monitor", "Resting"),
        ("2026-04-12", "hba1c", 5.4, None, "%", "Lab verified (sample)", "Baseline"),
        ("2026-07-08", "hba1c", 5.6, None, "%", "Lab verified (sample)", "Follow-up"),
        ("2026-10-15", "hba1c", 5.7, None, "%", "Lab verified (sample)", "Slightly trending up"),
        ("2026-04-12", "fasting_glucose", 92, None, "mg/dL", "Lab verified (sample)", ""),
        ("2026-07-08", "fasting_glucose", 98, None, "mg/dL", "Lab verified (sample)", ""),
        ("2026-10-15", "fasting_glucose", 103, None, "mg/dL", "Lab verified (sample)", "Borderline impaired fasting"),
        ("2026-04-12", "tsh", 4.9, None, "mIU/L", "Lab verified (sample)", ""),
        ("2026-07-08", "tsh", 5.8, None, "mIU/L", "Lab verified (sample)", "Pre-adjustment"),
        ("2026-10-15", "tsh", 3.9, None, "mIU/L", "Lab verified (sample)", "Improved trend"),
        ("2026-04-12", "hemoglobin", 11.4, None, "g/dL", "Lab verified (sample)", ""),
        ("2026-07-08", "hemoglobin", 10.9, None, "g/dL", "Lab verified (sample)", ""),
        ("2026-10-15", "hemoglobin", 10.6, None, "g/dL", "Lab verified (sample)", "Persistent mild drop"),
        ("2026-04-12", "ferritin", 22, None, "ng/mL", "Lab verified (sample)", ""),
        ("2026-10-15", "ferritin", 11, None, "ng/mL", "Lab verified (sample)", "Depleted iron stores"),
        ("2026-04-12", "weight", 63.2, None, "kg", "User-reported", ""),
        ("2026-07-08", "weight", 64.0, None, "kg", "User-reported", ""),
        ("2026-10-15", "weight", 64.4, None, "kg", "User-reported", ""),
        ("2026-12-10", "weight", 63.9, None, "kg", "User-reported", ""),
    ]
    conn.executemany(
        """
        INSERT INTO vitals_log (recorded_date, metric, value, value_secondary, unit, source, notes, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [(d, m, v, vs, u, s, n, now) for d, m, v, vs, u, s, n in vitals_seed],
    )

    sample_markers = [
        {
            "test_name": "Hemoglobin",
            "key": "hemoglobin",
            "value": 10.6,
            "unit": "g/dL",
            "ref_low": 12.0,
            "ref_high": 15.5,
            "ref_text": "12.0 - 15.5 g/dL",
            "ref_source": "Supplied lab range",
            "status": "Low",
            "measures": "Oxygen-carrying protein inside red blood cells.",
            "possible_causes": ["Iron deficiency", "Vitamin B12/folate deficiency", "Heavy menstrual blood loss", "Chronic inflammation"],
        },
        {
            "test_name": "MCV",
            "key": "mcv",
            "value": 74.0,
            "unit": "fL",
            "ref_low": 80.0,
            "ref_high": 100.0,
            "ref_text": "80.0 - 100.0 fL",
            "ref_source": "Supplied lab range",
            "status": "Low",
            "measures": "Average size of red blood cells (helps classify anemia).",
            "possible_causes": ["Iron-deficiency anemia", "Thalassemia trait", "Anemia of chronic disease"],
        },
        {
            "test_name": "Ferritin",
            "key": "ferritin",
            "value": 11.0,
            "unit": "ng/mL",
            "ref_low": 15.0,
            "ref_high": 150.0,
            "ref_text": "15.0 - 150.0 ng/mL",
            "ref_source": "Supplied lab range",
            "status": "Low",
            "measures": "Stored iron reserves in the body.",
            "possible_causes": ["Low dietary iron intake", "Poor absorption (e.g., celiac, gastritis)", "Ongoing blood loss"],
        },
        {
            "test_name": "TSH",
            "key": "tsh",
            "value": 3.9,
            "unit": "mIU/L",
            "ref_low": 0.4,
            "ref_high": 4.0,
            "ref_text": "0.4 - 4.0 mIU/L",
            "ref_source": "Supplied lab range",
            "status": "Normal",
            "measures": "Pituitary hormone regulating thyroid gland activity.",
            "possible_causes": ["Within supplied reference range; interpret with Free T4 and symptoms"],
        },
        {
            "test_name": "Vitamin D (25-OH)",
            "key": "vitamin_d",
            "value": 21.0,
            "unit": "ng/mL",
            "ref_low": 30.0,
            "ref_high": 100.0,
            "ref_text": "30.0 - 100.0 ng/mL",
            "ref_source": "Supplied lab range",
            "status": "Low",
            "measures": "Major circulating form of vitamin D supporting bone, muscle, and immune health.",
            "possible_causes": ["Limited sun exposure", "Dietary insufficiency", "Reduced intestinal absorption"],
        },
        {
            "test_name": "HbA1c",
            "key": "hba1c",
            "value": 5.7,
            "unit": "%",
            "ref_low": 4.0,
            "ref_high": 5.6,
            "ref_text": "4.0 - 5.6 %",
            "ref_source": "Supplied lab range",
            "status": "High",
            "measures": "Average blood glucose exposure over the past 2–3 months.",
            "possible_causes": ["Early insulin resistance / prediabetes range", "Note: iron-deficiency anemia can sometimes falsely elevate HbA1c"],
        },
    ]
    sample_correlations = [
        {
            "pattern": "Microcytic Iron-Deficiency Anemia Pattern",
            "severity": "Attention",
            "markers_involved": ["Hemoglobin (10.6 Low)", "MCV (74.0 Low)", "Ferritin (11.0 Low)"],
            "explanation": "Low hemoglobin paired with small red blood cells (low MCV) and depleted iron stores (low ferritin) strongly aligns with iron-deficiency anemia. Clinicians typically also investigate the underlying cause (diet, menstrual loss, or GI absorption/bleeding).",
            "cannot_conclude": "Cannot distinguish dietary insufficiency from occult blood loss or malabsorption from labs alone; also does not rule out coexisting thalassemia trait without further testing.",
            "next_questions": [
                "Should we check a full iron panel (serum iron, TIBC, transferrin saturation) and reticulocyte count?",
                "Could my menstrual flow, vegetarian diet, or gut absorption be contributing?",
            ],
        },
        {
            "pattern": "Potential HbA1c Artifact Caution (Iron Deficiency + HbA1c 5.7%)",
            "severity": "Info",
            "markers_involved": ["HbA1c (5.7 High)", "Hemoglobin (10.6 Low)", "Ferritin (11.0 Low)"],
            "explanation": "Iron deficiency anemia can prolong red blood cell lifespan and occasionally cause slightly higher HbA1c readings independent of true average glucose. Pairing with fasting glucose or oral glucose tolerance testing helps clarify true glycemic status.",
            "cannot_conclude": "Does not rule out prediabetes, especially given a family history of Type 2 diabetes and fasting glucose trending to 103 mg/dL.",
            "next_questions": [
                "Should HbA1c be rechecked after iron stores are addressed, alongside fasting glucose?",
            ],
        },
    ]
    conn.execute(
        """
        INSERT INTO lab_reports (
            title, report_date, source_type, verification_status, raw_text,
            markers_json, correlations_json, summary_notes, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "Sample Fatigue, Anemia & Metabolic Panel (Oct 2026)",
            "2026-10-15",
            "sample",
            "Demo lab report (for exploration)",
            "Hemoglobin: 10.6 g/dL (Ref: 12.0 - 15.5)\nMCV: 74.0 fL (Ref: 80.0 - 100.0)\nFerritin: 11.0 ng/mL (Ref: 15.0 - 150.0)\nTSH: 3.9 mIU/L (Ref: 0.4 - 4.0)\nVitamin D: 21.0 ng/mL (Ref: 30.0 - 100.0)\nHbA1c: 5.7 % (Ref: 4.0 - 5.6)",
            json.dumps(sample_markers),
            json.dumps(sample_correlations),
            "Demo baseline panel illustrating biomarker correlation between low ferritin/MCV/hemoglobin and mildly elevated HbA1c.",
            now,
        ),
    )

    conn.execute(
        "INSERT INTO audit_log (action, category, details, created_at) VALUES (?, ?, ?, ?)",
        (
            "SEED_DEMO_RECORD",
            "system",
            "Initialized editable demo patient profile, sample lab panel, and longitudinal vitals for prototype exploration.",
            now,
        ),
    )


def log_audit(action: str, category: str, details: str) -> None:
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO audit_log (action, category, details, created_at) VALUES (?, ?, ?, ?)",
            (action, category, details, utc_now()),
        )
        conn.commit()


def get_profile() -> Dict[str, Any]:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM patient_profile WHERE id = 1").fetchone()
        if not row:
            init_db(seed_demo=False)
            row = conn.execute("SELECT * FROM patient_profile WHERE id = 1").fetchone()
        return {
            "is_demo": bool(row["is_demo"]),
            "consent_accepted": bool(row["consent_accepted"]),
            "display_label": row["display_label"],
            "age": row["age"],
            "biological_sex": row["biological_sex"],
            "pregnancy_status": row["pregnancy_status"],
            "location_country": row["location_country"] or "IN",
            "existing_conditions": json.loads(row["existing_conditions"]),
            "previous_surgeries": json.loads(row["previous_surgeries"]),
            "current_medications": json.loads(row["current_medications"]),
            "allergies": json.loads(row["allergies"]),
            "family_history": json.loads(row["family_history"]),
            "lifestyle": json.loads(row["lifestyle"]),
            "previous_investigations": json.loads(row["previous_investigations"]),
            "updated_at": row["updated_at"],
        }


def update_profile(payload: Dict[str, Any]) -> Dict[str, Any]:
    now = utc_now()
    current = get_profile()
    merged = {**current, **payload}
    with get_conn() as conn:
        conn.execute(
            """
            UPDATE patient_profile
            SET is_demo = ?, consent_accepted = ?, display_label = ?,
                age = ?, biological_sex = ?, pregnancy_status = ?, location_country = ?,
                existing_conditions = ?, previous_surgeries = ?, current_medications = ?,
                allergies = ?, family_history = ?, lifestyle = ?, previous_investigations = ?,
                updated_at = ?
            WHERE id = 1
            """,
            (
                int(merged.get("is_demo", 0)),
                int(merged.get("consent_accepted", True)),
                merged.get("display_label") or "Patient Profile",
                merged.get("age"),
                merged.get("biological_sex"),
                merged.get("pregnancy_status"),
                merged.get("location_country") or "IN",
                json.dumps(merged.get("existing_conditions", [])),
                json.dumps(merged.get("previous_surgeries", [])),
                json.dumps(merged.get("current_medications", [])),
                json.dumps(merged.get("allergies", [])),
                json.dumps(merged.get("family_history", [])),
                json.dumps(merged.get("lifestyle", {})),
                json.dumps(merged.get("previous_investigations", [])),
                now,
            ),
        )
        conn.commit()
    log_audit("UPDATE_PROFILE", "privacy", "Updated authorized patient health profile.")
    return get_profile()


def save_consultation(
    mode: str,
    complaint: str,
    intake: Dict[str, Any],
    urgency: str,
    is_emergency: bool,
    analysis: Dict[str, Any],
) -> Dict[str, Any]:
    now = utc_now()
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO consultations (mode, complaint, intake_json, urgency, is_emergency, analysis_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (mode, complaint, json.dumps(intake), urgency, int(is_emergency), json.dumps(analysis), now),
        )
        cid = cur.lastrowid
        conn.commit()
    log_audit(
        "EMERGENCY_TRIAGE" if is_emergency else "SYMPTOM_CONSULTATION",
        "clinical",
        f"Mode={mode}, Urgency={urgency}, Emergency={is_emergency}",
    )
    return {
        "id": cid,
        "mode": mode,
        "complaint": complaint,
        "intake": intake,
        "urgency": urgency,
        "is_emergency": is_emergency,
        "analysis": analysis,
        "created_at": now,
    }


def list_consultations(limit: int = 25) -> List[Dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM consultations ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [
            {
                "id": r["id"],
                "mode": r["mode"],
                "complaint": r["complaint"],
                "intake": json.loads(r["intake_json"]),
                "urgency": r["urgency"],
                "is_emergency": bool(r["is_emergency"]),
                "analysis": json.loads(r["analysis_json"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]


def save_lab_report(
    title: str,
    report_date: str,
    source_type: str,
    raw_text: str,
    markers: List[Dict[str, Any]],
    correlations: List[Dict[str, Any]],
    summary_notes: str = "",
    verification_status: str = "User-uploaded / parsed (unverified)",
) -> Dict[str, Any]:
    now = utc_now()
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO lab_reports (
                title, report_date, source_type, verification_status,
                raw_text, markers_json, correlations_json, summary_notes, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                report_date,
                source_type,
                verification_status,
                raw_text[:20000],
                json.dumps(markers),
                json.dumps(correlations),
                summary_notes,
                now,
            ),
        )
        rid = cur.lastrowid
        conn.commit()
    log_audit("LAB_REPORT_PARSED", "diagnostics", f"Parsed '{title}' ({len(markers)} markers, {len(correlations)} patterns)")
    return {
        "id": rid,
        "title": title,
        "report_date": report_date,
        "source_type": source_type,
        "verification_status": verification_status,
        "markers": markers,
        "correlations": correlations,
        "summary_notes": summary_notes,
        "created_at": now,
    }


def list_lab_reports() -> List[Dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM lab_reports ORDER BY report_date DESC, id DESC").fetchall()
        return [
            {
                "id": r["id"],
                "title": r["title"],
                "report_date": r["report_date"],
                "source_type": r["source_type"],
                "verification_status": r["verification_status"],
                "raw_text": r["raw_text"],
                "markers": json.loads(r["markers_json"]),
                "correlations": json.loads(r["correlations_json"]),
                "summary_notes": r["summary_notes"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]


def delete_lab_report(report_id: int) -> bool:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM lab_reports WHERE id = ?", (report_id,))
        conn.commit()
    if cur.rowcount > 0:
        log_audit("DELETE_LAB_REPORT", "privacy", f"Deleted lab report id={report_id}")
        return True
    return False


def add_vital(
    recorded_date: str,
    metric: str,
    value: float,
    unit: str,
    value_secondary: Optional[float] = None,
    source: str = "User-reported",
    notes: str = "",
) -> Dict[str, Any]:
    now = utc_now()
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO vitals_log (recorded_date, metric, value, value_secondary, unit, source, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (recorded_date, metric, value, value_secondary, unit, source, notes, now),
        )
        vid = cur.lastrowid
        conn.commit()
    log_audit("ADD_VITAL", "tracking", f"Logged {metric}={value} {unit}")
    return {
        "id": vid,
        "recorded_date": recorded_date,
        "metric": metric,
        "value": value,
        "value_secondary": value_secondary,
        "unit": unit,
        "source": source,
        "notes": notes,
        "created_at": now,
    }


def list_vitals(metric: Optional[str] = None) -> List[Dict[str, Any]]:
    with get_conn() as conn:
        if metric:
            rows = conn.execute(
                "SELECT * FROM vitals_log WHERE metric = ? ORDER BY recorded_date ASC, id ASC",
                (metric,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM vitals_log ORDER BY recorded_date ASC, id ASC"
            ).fetchall()
        return [dict(r) for r in rows]


def save_imaging_record(
    modality: str,
    filename: str,
    is_readable: bool,
    report_text: str,
    assessment: Dict[str, Any],
) -> Dict[str, Any]:
    now = utc_now()
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO imaging_records (modality, filename, is_readable, report_text, assessment_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (modality, filename, int(is_readable), report_text[:10000], json.dumps(assessment), now),
        )
        iid = cur.lastrowid
        conn.commit()
    log_audit("IMAGING_ASSIST", "diagnostics", f"Reviewed {modality} submission ({filename or 'text report'})")
    return {
        "id": iid,
        "modality": modality,
        "filename": filename,
        "is_readable": is_readable,
        "report_text": report_text,
        "assessment": assessment,
        "created_at": now,
    }


def list_imaging_records() -> List[Dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM imaging_records ORDER BY id DESC LIMIT 15").fetchall()
        return [
            {
                "id": r["id"],
                "modality": r["modality"],
                "filename": r["filename"],
                "is_readable": bool(r["is_readable"]),
                "report_text": r["report_text"],
                "assessment": json.loads(r["assessment_json"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]


def list_audit_logs(limit: int = 50) -> List[Dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]


def reset_all_data(reseed_demo: bool = False) -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            DELETE FROM consultations;
            DELETE FROM lab_reports;
            DELETE FROM vitals_log;
            DELETE FROM imaging_records;
            DELETE FROM audit_log;
            DELETE FROM patient_profile;
            """
        )
        if reseed_demo:
            _seed_demo_data(conn)
        else:
            now = utc_now()
            conn.execute(
                """
                INSERT INTO patient_profile (id, is_demo, consent_accepted, display_label, location_country, updated_at)
                VALUES (1, 0, 1, 'New Patient Profile', 'IN', ?)
                """,
                (now,),
            )
            conn.execute(
                "INSERT INTO audit_log (action, category, details, created_at) VALUES (?, ?, ?, ?)",
                ("RESET_DATA", "privacy", "User deleted all stored health records and history.", now),
            )
        conn.commit()
