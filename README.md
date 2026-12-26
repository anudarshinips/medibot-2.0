# 🩺 MEDI-BOT 2.0 — AI Medical Intelligence & Clinical Decision Support Prototype

Hi! I'm **P.S. Anu Darshini**, a **first-year engineering student** studying **CSE (Artificial Intelligence & Machine Learning)** at **St. Joseph's College of Engineering, Chennai**.

Coming from a **Bio-Maths** background, I've always been fascinated by both **human biology/medicine** and **computer science**. As I began my journey into AI and Machine Learning, I wanted to challenge myself by building something that brings both of my interests together. **MEDI-BOT 2.0** is an educational project I built with the help of AI to explore how structured clinical reasoning and modern web software can make medical knowledge clearer, safer, and easier to navigate.

---

## 💡 Why I Created MEDI-BOT 2.0

Not everyone can visit a doctor right away — whether because of **time, cost, distance, or limited access to healthcare**. Many people end up searching symptoms randomly online or staring at confusing lab reports, trying to figure out what might be going on with their health and whether they actually need to see a doctor.

I built **MEDI-BOT 2.0** to give people in that situation a calmer, smarter first step — helping them:
- **Understand what might be going on** — organize symptoms into structured, plain-language possible explanations instead of scary random search results.
- **Recognize emergencies early** — spot serious warning signs *first* so anyone who truly needs urgent medical care knows to go immediately (e.g., dialing `112` in India).
- **Make sense of lab reports** — break down blood test values and show how multiple markers connect together.
- **Stay honest & safe** — separate user-reported symptoms from lab findings, avoid fake diagnostic percentages, and clearly explain what still requires a real doctor's exam.
- **Prepare for a real visit** — generate a neat Doctor Handoff Summary so that when they *do* see a clinician, they can share everything clearly.

*(And for me personally, it was also a way to bridge what I love from my Bio-Maths background with what I'm now learning in CSE – AI & Machine Learning.)*

---

## ⚠️ Important Safety Disclaimer

> **MEDI-BOT 2.0 is a student educational prototype built for learning and demonstration purposes.**
> - It is **NOT** a licensed physician, medical device, or diagnostic tool.
> - It uses structured local clinical rules (no live doctor verification) and **unencrypted local SQLite storage** — **do not enter real identifying patient health information (PHI)**.
> - If you experience a medical emergency in India, **call `112` immediately** (or your local emergency number). For 24/7 free mental health crisis support in India, contact **Tele-MANAS (`14416` / `1-800-891-4416`)** or **Kiran (`1800-599-0019`)**.
> - Before any real-world clinical deployment in India, projects like this require clinician oversight, encryption, prospective validation, and applicable **CDSCO / DPDP** regulatory compliance.

---

## ✨ Features of MEDI-BOT 2.0

### 1. 🚨 Emergency Detection System *(Highest Priority)*
Automatically scans symptom descriptions for critical warning signs before routine reasoning — including chest pain/pressure, severe breathing difficulty, stroke warning signs (facial drooping, weakness, slurred speech), anaphylaxis, seizures/unconsciousness, severe bleeding/acute abdomen, poisoning/overdose, and self-harm risk. Immediately pauses routine questioning, shows safety instructions, and surfaces **India `112`** and mental health helplines.

### 2. 🧠 15 Specialized Consultation Modes & 8-Section Response
Supports focused knowledge assistance modes (General Physician, Dermatology, Cardiology, Neurology, Endocrinology, Gynecology, Gastroenterology, Pulmonology, Hematology, Mental Health Support, Pediatrics, Emergency Triage, Medical Report Analysis, Medication Safety, and Preventive Health). Every non-emergency assessment produces:
1. Understanding Your Symptoms
2. Dynamic Follow-Up Questions (only unanswered details)
3. Possible Medical Explanations (*Common*, *Other Plausible*, *Must Not Miss*)
4. Clinical Reasoning & Cross-Specialty Integration
5. Investigations a Clinician May Consider
6. Urgency Assessment (`EMERGENCY`, `URGENT`, `ROUTINE`, `SELF-CARE`)
7. Recommended Next Steps
8. Medical Limitations + a **10-Point Internal Self-Audit Checklist**

### 3. ⚖️ Differential Diagnosis Comparison Matrix
Compares candidate conditions side by side — showing medical definitions, underlying mechanisms, supporting user-reported details, unreported/non-fitting clues, missing information, risk factors, and typical clinical workup — with **zero fabricated probabilities**.

### 4. 🧪 Lab Report Parser & Biomarker Correlation Engine
- Upload text-based **PDF, TXT, or CSV** reports (extracted via `pypdf` on FastAPI), paste raw lab lines, or explore 3 built-in sample panels.
- Extracts 25+ biomarkers, respects supplied lab reference ranges, plots each value along a visual range bar, and compares against prior stored results.
- Identifies **multi-marker patterns** instead of reading numbers in isolation — such as microcytic iron-deficiency anemia, HbA1c interpretation caution with iron deficiency, hypothyroid patterns, cardiometabolic clusters, inflammatory responses, kidney filtration signals, and liver enzyme patterns.

### 5. 🖼️ Medical Imaging Report Assistance *(Honest Boundaries)*
Checks file readability and highlights key terms from official radiology or ECG report text — while explicitly refusing to fabricate tumor, fracture, or cancer diagnoses from raw image pixels.

### 6. 💊 Medication & Pharmacology Safety
Provides structured drug cards (class, purpose, mechanism, common/serious effects, contraindications, pregnancy/breastfeeding notes, monitoring), **pairwise interaction checks**, and **allergy cross-checks** against the patient's Health Record (e.g., demo alerts for Levothyroxine + Iron spacing and Penicillin allergy vs. Amoxicillin).

### 7. 📋 Unified Patient Health Record & Longitudinal Tracking
Editable profile storing age, biological sex, reproductive/pregnancy relevance, conditions, surgeries, medications, allergies, and family history — paired with interactive **Recharts** trend charts for Blood Pressure, Hemoglobin, Ferritin, TSH, HbA1c, Fasting Glucose, and Weight.

### 8. 🛡️ Preventive Health & Authoritative Evidence Bodies
Age-, sex-, and history-aware screening checklists and everyday lifestyle pillars, linking directly to trusted public-health authorities: **WHO, ICMR, NIH/MedlinePlus, CDC, NHS, and FDA/EMA**.

### 9. 📄 Doctor Handoff Report
Generates a concise, consultation-ready summary combining profile, active symptoms, urgency status, abnormal labs, correlated patterns, medication flags, and questions to ask a doctor — with **Export Markdown** and **Print / Save PDF**.

### 10. 🔒 Privacy & Audit Log
Includes an honest local-prototype security disclosure, live activity audit log, **Reload Demo Data**, and **Delete All My Local Data** controls.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 18, Vite, Tailwind CSS, Lucide Icons, Recharts |
| **Backend** | Python, FastAPI, Uvicorn, Pydantic |
| **Database** | SQLite *(local prototype persistence)* |
| **Document Parsing** | `pypdf` *(text extraction for PDF lab reports)* |

---

## 📁 Project Structure

```text
medibot-2.0/
├── .gitignore
├── README.md
├── backend/
│   ├── main.py                # FastAPI REST API + SPA static hosting (port 8000)
│   ├── database.py            # SQLite schema, demo seed profile & audit log
│   ├── clinical_knowledge.py  # Safety rules, 15 modes, differential, lab & med engines
│   └── requirements.txt
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js         # Dev proxy (/api -> 127.0.0.1:8000)
    └── src/
        ├── App.jsx
        ├── api.js
        └── components/        # Dashboard, Consult, Differential, Labs/Imaging,
                               # Meds, Record, Preventive, Handoff & Privacy views
```

---

## 🚀 How to Run Locally

```bash
# 1. Clone this repository
git clone https://github.com/YOUR-USERNAME/YOUR-REPO-NAME.git
cd YOUR-REPO-NAME

# 2. Build the React frontend
cd frontend
npm install
npm run build

# 3. Install Python dependencies & start the full-stack server on port 8000
cd ../backend
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

Open **`http://localhost:8000`** in your browser. FastAPI serves both the built React dashboard and all `/api/*` endpoints (and initializes an editable demo profile automatically).

For live frontend hot-reload during development, run `uvicorn main:app --host 127.0.0.1 --port 8000 --reload` in terminal 1, and `cd frontend && npm run dev` in terminal 2 (`http://localhost:5173`).

---

## 🗺️ Future Roadmap

- [x] **Phase 1:** Symptom intake, emergency detection & differential diagnosis
- [x] **Phase 2:** PDF/TXT lab parsing, biomarker correlation & imaging report review
- [x] **Phase 3:** 15 specialty modes, cross-specialty reasoning & medication safety
- [x] **Phase 4:** Unified health record, longitudinal vitals charts & doctor handoff
- [ ] **Phase 5:** Real AI/LLM integration, encrypted PostgreSQL backend, authentication, clinician review & regulatory/safety validation

---

## 🙋‍♀️ About the Author

**P.S. Anu Darshini**  
1st Year Engineering Student — B.E. CSE (AI & Machine Learning)  
**St. Joseph's College of Engineering, Chennai**  
*Background: Bio-Maths · Exploring the intersection of Healthcare, AI & Machine Learning*

*Built with AI assistance as a learning & exploration project. Feedback, suggestions, and collaborations are always welcome!*
