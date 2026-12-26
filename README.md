# 🩺 MEDI-BOT 2.0 — AI Medical Intelligence & Clinical Decision Support Prototype

Hi! I'm **P.S. Anu Darshini**, a **first-year engineering student** studying **CSE (Artificial Intelligence & Machine Learning)** at **St. Joseph's College of Engineering, Chennai**.

Coming from a **Bio-Maths** background, I've always been fascinated by both **human biology/medicine** and **computer science**. As I began my journey into AI and Machine Learning, I wanted to challenge myself by building something that brings both of my interests together. **MEDI-BOT 2.0** is an educational project I built with the help of AI to explore how structured clinical reasoning and modern web software can make medical knowledge clearer, safer, and easier to navigate.

---

## 💡 Why I Created MEDI-BOT 2.0

Many people search symptoms online or read blood test reports without understanding what the numbers mean, how different lab markers connect, or when a symptom actually needs urgent medical care.

I wanted to try building a prototype that goes beyond a simple chatbot by focusing on:
- **Patient safety first** — checking for emergency warning signs *before* doing routine symptom analysis.
- **Structured clinical thinking** — organizing possible explanations, missing details, and questions to ask a real doctor instead of jumping to one guess.
- **Clarity & honesty** — separating user-reported symptoms from lab findings, never inventing fake diagnostic percentages, and being transparent about what AI *cannot* do.
- **Connecting biology & software** — turning concepts from medicine (differential diagnosis, biomarkers, drug interactions, preventive care) into a full-stack web application.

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
| **Document 
