# MEDI-BOT 2.0 — Full-Stack Clinical Decision Support Prototype

An educational, safety-first **Artificial Intelligence Medical Intelligence & Clinical Decision Support System** built with **React + Vite + Tailwind CSS + Recharts** and **Python FastAPI + SQLite**.

> **Important Disclaimer:** This is a **prototype educational application**, NOT a licensed physician or certified medical device. It must NOT be used for real diagnosis, prescribing, emergency triage replacement, or storing sensitive identifiable PHI without production encryption, clinician oversight, and regulatory review (e.g., CDSCO requirements in India).

## Features Implemented

- **Module 8 — Emergency Detection System (Highest Priority):** Screens every symptom submission for high-priority warning signs (chest pain/pressure, severe breathing difficulty, stroke FAST signs, anaphylaxis, unconsciousness/seizures, severe bleeding/acute abdomen, poisoning/overdose, self-harm crisis). Halts routine questioning and shows immediate safety instructions plus **India 112** and **Tele-MANAS 14416 / Kiran 1800-599-0019**.
- **Modules 2, 3, 4, 12, 13 & 16 — 15 Consultation Modes & 8-Section Standard Response:** Dynamic intake linked to the patient profile, cross-specialty integration, differential diagnosis organized into *Common / Other Plausible / Must Not Miss* (zero fabricated probabilities), unanswered follow-up questions, urgency classification (`EMERGENCY`, `URGENT`, `ROUTINE`, `SELF-CARE`), and 10-point internal self-audit verification.
- **Differential Diagnosis Comparison Matrix:** Side-by-side table comparing definitions, mechanisms, supporting reported info, non-fitting details, missing info, risk factors, and investigations.
- **Module 5 + Biomarker Correlation Engine:** Upload text-based **PDF/TXT/CSV** reports (parsed via `pypdf` on FastAPI) or paste lab lines. Extracts 25+ biomarkers, respects supplied reference intervals, visualizes value position on reference-range bars, compares against prior stored results, and detects multi-marker clinical patterns (e.g., microcytic iron-deficiency anemia, HbA1c artifact caution with iron deficiency, hypothyroid axis, cardiometabolic cluster, renal filtration, systemic inflammation, liver enzyme elevation).
- **Module 6 — Medical Imaging Assistance:** Honest file readability check + official radiology/ECG report keyword review — explicitly does NOT claim unvalidated tumor/fracture/cancer pixel detection.
- **Module 7 — Medication & Pharmacology Safety:** Lookup cards, active-record allergy cross-checks (e.g., penicillin allergy vs amoxicillin), and pairwise drug/supplement interaction detection.
- **Module 9 — Unified Patient Health Record & Longitudinal Tracking:** Editable profile (conditions, surgeries, medications, allergies, family history, reproductive relevance) and interactive Recharts longitudinal trend charts for Blood Pressure, Hemoglobin, Ferritin, TSH, HbA1c, Fasting Glucose, and Weight.
- **Modules 10 & 11 — Preventive Health & Authoritative Evidence Bodies:** Personalized screenings, lifestyle pillars, and direct reference links to WHO, ICMR, NIH/MedlinePlus, CDC, NHS, and FDA/EMA.
- **Doctor Handoff Report:** Printable / Export-Markdown consultation summary ready to bring to an actual physician.
- **Module 15 — Privacy & Audit Log:** Honest local-prototype security disclosure, live audit log, demo reload, and full Delete All Data action.

## Architecture

```text
medibot/
├── backend/
│   ├── main.py                # FastAPI REST API (/api/*)
│   ├── database.py            # SQLite persistence + demo seed + audit log
│   ├── clinical_knowledge.py  # Safety rules, 15 modes, differential, lab & med engines
│   └── requirements.txt
└── frontend/
    ├── vite.config.js         # Proxies /api → http://127.0.0.1:8000 (relative browser URLs)
    └── src/
        ├── App.jsx
        ├── api.js
        └── components/        # Dashboard, Consult, Differential, Labs/Imaging, Meds, Record, Preventive, Handoff, Privacy
```

## Running Locally

**Backend (FastAPI on port 8000):**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

**Frontend (Vite on port 5173):**
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.
