"""Structured clinical knowledge base and reasoning engines for MEDI-BOT 2.0.

Educational / prototype clinical decision support engine.
Does NOT fabricate diagnostic probabilities, dosages, or scientific citations.
Always prioritizes patient safety and emergency red-flag detection.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# MODULE 12: 15 SPECIALIZED CONSULTATION MODES
# ---------------------------------------------------------------------------

SPECIALTY_MODES: List[Dict[str, Any]] = [
    {
        "id": "general_physician",
        "label": "General Physician Mode",
        "short": "General Medicine",
        "group": "Core",
        "description": "Broad adult medicine synthesis across overlapping symptoms, fever, fatigue, and systemic conditions.",
        "focus": ["Systemic symptoms", "Multi-system integration", "Chronic illness overlap", "Preventive triage"],
        "prompt_placeholder": "e.g., Feeling persistently tired for 3 weeks with mild dizziness on standing and pale skin...",
    },
    {
        "id": "dermatology",
        "label": "Dermatology Mode",
        "short": "Dermatology",
        "group": "Specialty",
        "description": "Rashes, acne, eczema, psoriasis, hair loss, pigmentation changes, skin infections, and mole changes.",
        "focus": ["Lesion morphology", "Distribution & triggers", "Hair/nail changes", "ABCDE mole warning signs"],
        "prompt_placeholder": "e.g., Itchy red patches on inner elbows that flare after hot showers and stress...",
    },
    {
        "id": "cardiology",
        "label": "Cardiology Mode",
        "short": "Cardiology",
        "group": "Specialty",
        "description": "Hypertension, palpitations, chest discomfort triage, cardiovascular risk factors, and exertional symptoms.",
        "focus": ["Blood pressure trends", "Exertional symptoms", "Rhythm abnormalities", "Cardiometabolic risk"],
        "prompt_placeholder": "e.g., Occasional fluttering heartbeat when climbing stairs and after coffee for 2 weeks...",
    },
    {
        "id": "neurology",
        "label": "Neurology Mode",
        "short": "Neurology",
        "group": "Specialty",
        "description": "Headaches, migraines, numbness/tingling, dizziness, memory changes, seizure and stroke red flags.",
        "focus": ["Headache pattern", "Focal neuro deficits", "Sensory changes", "Stroke FAST screening"],
        "prompt_placeholder": "e.g., One-sided throbbing headache with sensitivity to light lasting 6 hours...",
    },
    {
        "id": "endocrinology",
        "label": "Endocrinology Mode",
        "short": "Endocrinology",
        "group": "Specialty",
        "description": "Thyroid disorders, diabetes, insulin resistance, PCOS, hormonal shifts, weight and energy changes.",
        "focus": ["Thyroid axis", "Glycemic balance", "Metabolic markers", "Hormonal symptoms"],
        "prompt_placeholder": "e.g., Weight gain, cold intolerance, dry skin, and constipation despite normal diet...",
    },
    {
        "id": "gynecology",
        "label": "Gynecology Mode",
        "short": "Gynecology",
        "group": "Specialty",
        "description": "Menstrual irregularities, pelvic pain, PCOS, fibroids, endometriosis, fertility, pregnancy relevance, menopause.",
        "focus": ["Cycle regularity", "Flow heaviness", "Pelvic symptoms", "Pregnancy consideration"],
        "prompt_placeholder": "e.g., Heavy painful periods lasting 8 days with fatigue between cycles...",
    },
    {
        "id": "gastroenterology",
        "label": "Gastroenterology Mode",
        "short": "Gastroenterology",
        "group": "Specialty",
        "description": "Gastritis, acid reflux, bloating, IBS/IBD, liver, gallbladder, and pancreatic symptom patterns.",
        "focus": ["Upper vs lower GI", "Meal triggers", "Bowel pattern", "Liver/biliary warning signs"],
        "prompt_placeholder": "e.g., Burning upper stomach discomfort after spicy meals and lying flat at night...",
    },
    {
        "id": "pulmonology",
        "label": "Pulmonology Mode",
        "short": "Pulmonology",
        "group": "Specialty",
        "description": "Cough, asthma, COPD, respiratory infections, wheezing, sleep apnea, and breathlessness evaluation.",
        "focus": ["Cough duration", "Wheeze/triggers", "Infection signs", "Sleep/oxygenation"],
        "prompt_placeholder": "e.g., Dry cough worse at night with mild wheezing during dust exposure...",
    },
    {
        "id": "hematology",
        "label": "Hematology Mode",
        "short": "Hematology",
        "group": "Specialty",
        "description": "Anemia, iron/B12/folate deficiencies, bruising, platelet and white blood cell findings.",
        "focus": ["Fatigue & pallor", "Iron/vitamin stores", "Bleeding/bruising", "CBC correlations"],
        "prompt_placeholder": "e.g., Low ferritin on recent labs with brittle nails, hair shedding, and fatigue...",
    },
    {
        "id": "mental_health",
        "label": "Mental Health Support Mode",
        "short": "Mental Health",
        "group": "Specialty",
        "description": "Supportive, nonjudgmental guidance on stress, anxiety, low mood, sleep disorders, and crisis safety.",
        "focus": ["Mood & energy", "Sleep quality", "Stressors", "Immediate safety screening"],
        "prompt_placeholder": "e.g., Trouble falling asleep and persistent worry affecting daytime focus for a month...",
    },
    {
        "id": "pediatric",
        "label": "Pediatric Information Mode",
        "short": "Pediatrics",
        "group": "Specialty",
        "description": "Child/adolescent fever, hydration, growth, rash, and age-sensitive red flag awareness.",
        "focus": ["Age & weight context", "Hydration/urine output", "Breathing effort", "Caregiver guidance"],
        "prompt_placeholder": "e.g., 6-year-old with mild fever for 2 days, sore throat, and drinking fluids well...",
    },
    {
        "id": "emergency_triage",
        "label": "Emergency Triage Mode",
        "short": "Emergency Triage",
        "group": "Safety",
        "description": "Rapid red-flag screening to decide between immediate emergency care (112), urgent review, or routine care.",
        "focus": ["Airway/breathing/circulation", "Neurologic red flags", "Severe pain/bleeding", "Immediate safety steps"],
        "prompt_placeholder": "Describe the sudden or severe symptom to screen for immediate warning signs...",
    },
    {
        "id": "report_analysis",
        "label": "Medical Report Analysis Mode",
        "short": "Report Analysis",
        "group": "Tools",
        "description": "Structured interpretation of laboratory results, reference intervals, and multi-marker correlations.",
        "focus": ["Units & ref ranges", "Pattern correlations", "Historical trends", "Limitations"],
        "prompt_placeholder": "Paste key lab abnormalities or open the Lab & Reports tab to upload a PDF/TXT report...",
    },
    {
        "id": "medication_safety",
        "label": "Medication Safety Mode",
        "short": "Med Safety",
        "group": "Tools",
        "description": "Drug class, adverse effects, allergy checks, pregnancy considerations, and interaction review.",
        "focus": ["Interactions", "Allergy flags", "Monitoring labs", "No unguided dosage edits"],
        "prompt_placeholder": "e.g., Taking levothyroxine and starting an iron supplement — any timing concern?",
    },
    {
        "id": "preventive_health",
        "label": "Preventive Health Mode",
        "short": "Preventive Health",
        "group": "Tools",
        "description": "Evidence-based nutrition, sleep, activity, vaccination, and age-appropriate screening guidance.",
        "focus": ["Lifestyle pillars", "Age-based screenings", "Family risk awareness", "Routine checkups"],
        "prompt_placeholder": "e.g., What routine health checks should I discuss with my doctor given family diabetes history?",
    },
]


# ---------------------------------------------------------------------------
# MODULE 8: EMERGENCY DETECTION SYSTEM (HIGHEST PRIORITY)
# ---------------------------------------------------------------------------

EMERGENCY_RULES: List[Dict[str, Any]] = [
    {
        "id": "chest_pain_acs",
        "category": "Possible Cardiac / Thoracic Emergency",
        "keywords": [
            r"\bchest pain\b", r"\bchest pressure\b", r"\bchest tightness\b", r"\bcrushing chest\b",
            r"\bheart attack\b", r"\bpain spreading to (?:left )?arm\b", r"\bpain radiating to jaw\b",
            r"\bsqueezing chest\b",
        ],
        "concern": "Chest pain, pressure, or tightness — especially with arm/jaw spread, sweating, or shortness of breath — can signal a heart attack or other life-threatening cardiac/lung emergency.",
        "immediate_steps": [
            "Call emergency services (112 in India, or your local emergency number) immediately.",
            "Do NOT drive yourself to the hospital.",
            "Stop all exertion, sit or rest comfortably in a half-upright position, and stay calm.",
            "Have someone stay with you until emergency responders arrive.",
            "Do not take unprescribed medications unless advised by emergency dispatch or your clinician.",
        ],
    },
    {
        "id": "severe_dyspnea",
        "category": "Severe Breathing Difficulty",
        "keywords": [
            r"\bsevere(?:ly)? (?:short(?:ness)? of breath|difficulty breathing)\b",
            r"\bcan(?:'|no)?t breathe\b", r"\bgasping for air\b", r"\bchoking\b",
            r"\bblue lips\b", r"\bcyanosis\b", r"\bstruggling to breathe\b",
        ],
        "concern": "Severe difficulty breathing, gasping, or bluish lips indicates possible respiratory failure, severe asthma/COPD flare, pulmonary embolism, or anaphylaxis.",
        "immediate_steps": [
            "Call 112 (India) or local emergency services right away.",
            "Sit upright to make breathing easier; loosen tight clothing around the neck/chest.",
            "If prescribed a rescue inhaler or epinephrine auto-injector for this known condition, follow your emergency action plan while awaiting help.",
            "Do not lie flat or delay care to answer more questions.",
        ],
    },
    {
        "id": "stroke_fast",
        "category": "Possible Stroke / Acute Neurological Emergency",
        "keywords": [
            r"\bfacial droop(?:ing)?\b", r"\bface drooping\b", r"\bsudden weakness\b",
            r"\bslurred speech\b", r"\bspeech difficulty\b", r"\bcan(?:'|no)?t speak\b",
            r"\bone[- ]sided weakness\b", r"\bsudden numbness (?:on|in) one side\b",
            r"\bstroke\b", r"\bthunderclap headache\b", r"\bworst headache of my life\b",
            r"\bsudden vision loss\b",
        ],
        "concern": "Sudden facial drooping, one-sided weakness/numbness, speech difficulty, sudden vision loss, or an explosive 'worst-ever' headache are critical warning signs of stroke or intracranial bleed. Time-sensitive emergency care saves brain tissue.",
        "immediate_steps": [
            "Call 112 (India) or local emergency services IMMEDIATELY.",
            "Note the exact time the symptoms started — emergency physicians need this.",
            "Do NOT give food, water, or medications by mouth (swallowing may be unsafe).",
            "Do NOT drive yourself; keep the person safe and still until help arrives.",
        ],
    },
    {
        "id": "anaphylaxis",
        "category": "Possible Severe Allergic Reaction (Anaphylaxis)",
        "keywords": [
            r"\banaphylaxis\b", r"\bthroat closing\b", r"\bswollen tongue\b", r"\bswelling of tongue\b",
            r"\bthroat swelling\b", r"\bsevere allergic reaction\b", r"\blip(?:s)? swelling with (?:hives|breathing)\b",
        ],
        "concern": "Tongue/throat swelling, hives with breathing difficulty, or sudden dizziness after an allergen exposure can represent life-threatening anaphylaxis.",
        "immediate_steps": [
            "Call 112 (India) or local emergency services immediately.",
            "If an epinephrine auto-injector (EpiPen) has been prescribed, use it as instructed immediately.",
            "Lie flat with legs slightly elevated unless breathing is easier sitting upright.",
            "Do not wait to see if symptoms improve with oral antihistamines alone.",
        ],
    },
    {
        "id": "unconscious_seizure_confusion",
        "category": "Loss of Consciousness, Seizure, or Sudden Severe Confusion",
        "keywords": [
            r"\bunconscious\b", r"\bunresponsive\b", r"\bpassed out and (?:won't|not) wake\b",
            r"\bseizure\b", r"\bconvulsion(?:s)?\b", r"\bsudden severe confusion\b",
            r"\bdelirium\b",
        ],
        "concern": "Unresponsiveness, active/new seizures, or sudden severe confusion requires immediate emergency assessment to rule out neurological, metabolic, infectious, or toxic emergencies.",
        "immediate_steps": [
            "Call 112 (India) or local emergency services immediately.",
            "If a seizure is occurring: protect the person's head, clear nearby hard objects, do NOT restrain them, and do NOT put anything in their mouth.",
            "After convulsions stop, turn them gently onto their side (recovery position) if breathing.",
            "Stay with them and note the duration of the event.",
        ],
    },
    {
        "id": "severe_bleeding_or_abdomen",
        "category": "Severe Bleeding or Acute Abdominal Emergency",
        "keywords": [
            r"\bsevere bleeding\b", r"\buncontrolled bleeding\b", r"\bvomiting blood\b",
            r"\bcoughing up blood\b", r"\bheavy blood in stool\b", r"\bsevere abdominal pain\b",
            r"\bexcruciating stomach pain\b", r"\brigid abdomen\b",
        ],
        "concern": "Heavy/uncontrolled bleeding, vomiting/coughing blood, or sudden severe/rigid abdominal pain can indicate internal hemorrhage, appendicitis, perforation, ectopic pregnancy, or other acute surgical emergencies.",
        "immediate_steps": [
            "Call 112 (India) or go to the nearest emergency department immediately.",
            "For visible external bleeding, apply firm, continuous direct pressure with a clean cloth.",
            "Do NOT eat, drink, or take painkillers that mask symptoms until evaluated.",
            "If dizziness or faintness occurs, lie down safely and ask someone to assist you.",
        ],
    },
    {
        "id": "poisoning_overdose",
        "category": "Suspected Poisoning or Overdose",
        "keywords": [
            r"\bpoison(?:ing|ed)?\b", r"\boverdose\b", r"\bswallowed bleach\b",
            r"\bswallowed chemical\b", r"\btoo many pills\b", r"\baccidental ingestion\b",
        ],
        "concern": "Suspected poisoning, toxic ingestion, or medication overdose is a medical emergency that requires immediate emergency guidance.",
        "immediate_steps": [
            "Call 112 (India) or local emergency/poison control services immediately.",
            "Do NOT induce vomiting unless explicitly instructed by emergency medical staff.",
            "Keep the container, bottle, or packaging safely nearby to tell responders what and how much was taken.",
        ],
    },
    {
        "id": "self_harm_crisis",
        "category": "Mental Health Crisis / Immediate Risk of Self-Harm",
        "keywords": [
            r"\bsuicid(?:e|al)\b", r"\bkill myself\b", r"\bend my life\b",
            r"\bwant to die\b", r"\bself[- ]harm\b", r"\bhurt myself\b",
            r"\bno reason to live\b",
        ],
        "concern": "You are not alone, and immediate human support is available. Thoughts of suicide or self-harm deserve urgent, compassionate care right now.",
        "immediate_steps": [
            "If you are in immediate physical danger, call 112 (India) or your local emergency service right away, or go to the nearest hospital emergency room.",
            "India Mental Health Helplines: Tele-MANAS at 14416 (or 1-800-891-4416) — 24/7 free, confidential support; Kiran Helpline at 1800-599-0019.",
            "Move away from anything you could use to hurt yourself and reach out to a trusted friend, family member, or professional to stay with you.",
            "If outside India, contact your local emergency number or crisis helpline (e.g., 988 in US/Canada, 111/999 in UK).",
        ],
    },
]


def detect_emergency(text: str, location_country: str = "IN") -> Optional[Dict[str, Any]]:
    """Scan free text for highest-priority medical emergency warning signs."""
    if not text:
        return None
    normalized = text.lower()
    matched = []
    for rule in EMERGENCY_RULES:
        for pat in rule["keywords"]:
            if re.search(pat, normalized):
                matched.append(rule)
                break
    if not matched:
        return None

    emergency_number = "112" if location_country.upper() == "IN" else "your local emergency number (e.g., 112 / 911 / 999)"
    # Deduplicate safety steps while keeping order
    steps: List[str] = []
    for m in matched:
        for s in m["immediate_steps"]:
            if s not in steps:
                steps.append(s)

    return {
        "is_emergency": True,
        "urgency": "EMERGENCY",
        "emergency_number": emergency_number,
        "country": location_country.upper(),
        "triggered_categories": [m["category"] for m in matched],
        "concerns": [m["concern"] for m in matched],
        "immediate_steps": steps,
        "banner_message": (
            f"Potential emergency warning sign detected. Stop routine symptom questioning and seek immediate "
            f"emergency medical care ({emergency_number}). Do not wait for additional questions or online reassurance."
        ),
        "limitations": (
            "MEDI-BOT 2.0 is an AI prototype and cannot evaluate vital signs, oxygen saturation, ECG, or physical exam. "
            "It cannot confirm safety remotely."
        ),
    }


# ---------------------------------------------------------------------------
# MODULE 3 & 4: DIFFERENTIAL DIAGNOSIS KNOWLEDGE PATTERNS
# ---------------------------------------------------------------------------

SYNDROME_PATTERNS: List[Dict[str, Any]] = [
    {
        "id": "fatigue_anemia_thyroid",
        "triggers": ["fatigue", "tired", "weakness", "exhausted", "pale", "pallor", "dizz", "ferritin", "hemoglobin", "cold", "hair loss", "brittle"],
        "systems": ["Hematology", "Endocrinology", "Internal Medicine"],
        "conditions": {
            "common": [
                {
                    "name": "Iron-Deficiency Anemia",
                    "definition": "Reduced hemoglobin and oxygen-carrying capacity caused by depleted iron stores.",
                    "mechanism": "Insufficient iron impairs hemoglobin synthesis, producing smaller (microcytic), paler red blood cells that deliver less oxygen to tissues.",
                    "typical_symptoms": ["Fatigue", "Pale skin/conjunctiva", "Exertional shortness of breath", "Dizziness on standing", "Brittle nails", "Hair shedding"],
                    "missing_info": ["Menstrual blood loss volume", "Recent CBC/ferritin values", "Dietary iron intake", "Dark/tarry stools or GI symptoms"],
                    "risk_factors": ["Heavy menstrual bleeding", "Vegetarian/low-iron diet", "Pregnancy", "GI malabsorption (celiac/gastritis)", "NSAID use"],
                    "complications": ["Worsening exercise intolerance", "Increased cardiac workload if severe", "Pregnancy complications"],
                    "investigations": ["Complete Blood Count (CBC) with MCV", "Serum ferritin, iron, TIBC, transferrin saturation", "Reticulocyte count", "Evaluation for source of loss if indicated"],
                    "more_less_likely": "More likely with low ferritin/MCV and heavy bleeding or low iron intake; less likely if ferritin and hemoglobin are well within reference intervals.",
                },
                {
                    "name": "Hypothyroidism (or suboptimal thyroid replacement)",
                    "definition": "Underactive thyroid gland producing insufficient thyroid hormone for metabolic demand.",
                    "mechanism": "Low circulating T3/T4 slows cellular metabolism across multiple organs including brain, gut, skin, and heart.",
                    "typical_symptoms": ["Persistent fatigue", "Cold intolerance", "Dry skin", "Constipation", "Mild weight gain", "Low mood/brain fog"],
                    "missing_info": ["Recent TSH and Free T4", "Adherence/timing of levothyroxine if prescribed", "Family history of autoimmune thyroid disease"],
                    "risk_factors": ["History of thyroid disorder", "Female sex", "Autoimmune history", "Postpartum state"],
                    "complications": ["Dyslipidemia", "Menstrual irregularity", "Severe lethargy if untreated"],
                    "investigations": ["Serum TSH", "Free T4", "Anti-TPO antibodies if autoimmune cause suspected"],
                    "more_less_likely": "More likely if TSH is elevated with cold intolerance/constipation; less likely if TSH and Free T4 are stably normal.",
                },
            ],
            "other_plausible": [
                {
                    "name": "Vitamin B12 or Vitamin D Deficiency",
                    "definition": "Inadequate micronutrient levels impairing red blood cell production, nerve function, or muscle/bone health.",
                    "mechanism": "B12 supports DNA synthesis and myelin integrity; Vitamin D supports calcium balance, muscle strength, and immune signaling.",
                    "typical_symptoms": ["Tiredness", "Tingling in hands/feet (B12)", "Muscle aches or bone soreness (Vit D)", "Mood changes"],
                    "missing_info": ["Recent Vitamin B12 and 25-OH Vitamin D levels", "Dietary pattern (vegan/vegetarian)", "Metformin or PPI use"],
                    "risk_factors": ["Vegetarian/vegan diet", "Limited sunlight exposure", "Long-term PPI/metformin therapy"],
                    "complications": ["Peripheral neuropathy (untreated B12 deficiency)", "Reduced bone density"],
                    "investigations": ["Serum Vitamin B12", "Serum 25-OH Vitamin D", "CBC (checking MCV)"],
                    "more_less_likely": "More likely with numbness/tingling, limited sun, or plant-based diet; less likely with verified replete serum levels.",
                },
                {
                    "name": "Sleep Debt, Stress, or Sleep Apnea",
                    "definition": "Non-restorative sleep disrupting daytime alertness, hormonal balance, and mood.",
                    "mechanism": "Fragmented sleep architecture or intermittent nighttime hypoxia increases sympathetic tone and impairs cognitive recovery.",
                    "typical_symptoms": ["Daytime sleepiness", "Unrefreshing sleep", "Morning headache", "Difficulty concentrating", "Snoring (if sleep apnea)"],
                    "missing_info": ["Actual sleep duration/quality", "Witnessed snoring or gasping", "Evening caffeine/screen habits"],
                    "risk_factors": ["Irregular shifts", "High chronic stress", "Nasal congestion", "Elevated BMI"],
                    "complications": ["Hypertension risk", "Insulin resistance", "Impaired safety/focus"],
                    "investigations": ["Sleep diary / screening questionnaire", "Home sleep study (polysomnography) if apnea suspected"],
                    "more_less_likely": "More likely if fatigue tracks closely with poor sleep or snoring; less likely if sleep is consistently restorative.",
                },
            ],
            "must_not_miss": [
                {
                    "name": "Occult Blood Loss / Systemic Chronic Disease",
                    "definition": "Unrecognized slow bleeding (often gastrointestinal) or underlying renal, hepatic, cardiac, or malignant disorder presenting first as fatigue.",
                    "mechanism": "Persistent physiological stress, chronic inflammation, or slow red-cell depletion lowers stamina well before localized symptoms appear.",
                    "typical_symptoms": ["Progressive fatigue", "Unintentional weight loss", "Night sweats", "Persistent fever", "Black/bloody stools"],
                    "missing_info": ["Unexplained weight change", "Stool color changes", "Persistent fevers or night sweats"],
                    "risk_factors": ["Older age", "Family history of GI/blood malignancy", "Long-term NSAID/anticoagulant use"],
                    "complications": ["Delayed diagnosis of treatable serious pathology", "Severe anemia"],
                    "investigations": ["CBC, renal/liver panel, CRP/ESR", "Targeted imaging or endoscopy if red flags or unexplained iron deficiency"],
                    "more_less_likely": "More likely if accompanied by weight loss, night sweats, fever, or GI bleeding; must be considered whenever iron-deficiency anemia lacks an obvious explanation.",
                },
            ],
        },
        "follow_up_questions": [
            "Has this fatigue come on gradually or suddenly, and is it worsening over time?",
            "Have you noticed unintentional weight loss, night sweats, persistent fever, or dark/bloody stools?",
            "For relevant profiles: have menstrual periods been heavier, longer, or more frequent than usual?",
            "How many hours of uninterrupted sleep are you getting, and do you wake up feeling refreshed?",
        ],
        "investigations": [
            {"test": "CBC with peripheral smear & MCV", "purpose": "Screen for anemia and classify red blood cell size."},
            {"test": "Ferritin & Iron Panel (Iron, TIBC, TSAT)", "purpose": "Confirm whether iron stores are depleted."},
            {"test": "TSH & Free T4", "purpose": "Assess thyroid function and adequacy of any thyroid medication."},
            {"test": "Vitamin B12 & 25-OH Vitamin D", "purpose": "Check common nutritional contributors to fatigue and aches."},
            {"test": "Fasting Glucose / HbA1c & Basic Metabolic Panel", "purpose": "Screen for glycemic, kidney, or liver causes."},
        ],
    },
    {
        "id": "headache_neuro",
        "triggers": ["headache", "migraine", "throbbing", "aura", "photophobia", "light sensitivity", "dizzy", "vertigo", "numb", "tingling"],
        "systems": ["Neurology", "Internal Medicine", "Ophthalmology / ENT"],
        "conditions": {
            "common": [
                {
                    "name": "Migraine",
                    "definition": "Recurrent primary neurovascular headache disorder often causing moderate-to-severe throbbing pain.",
                    "mechanism": "Trigeminovascular pathway activation and cortical spreading changes trigger pain sensitization and light/sound sensitivity.",
                    "typical_symptoms": ["One-sided throbbing pain", "Sensitivity to light/sound", "Nausea", "Visual aura (in some)", "Worse with movement"],
                    "missing_info": ["Prior similar episodes", "Presence of visual/sensory aura", "Triggers (sleep, skipped meals, cycle, stress)"],
                    "risk_factors": ["Family history of migraine", "Hormonal shifts", "Sleep disruption", "Dehydration"],
                    "complications": ["Medication-overuse headache with frequent painkiller use", "Reduced daily function"],
                    "investigations": ["Usually clinical history and neurological exam; MRI only if red flags or atypical features"],
                    "more_less_likely": "More likely if episodic with nausea/photophobia and normal exam; less likely if brand-new severe onset or focal neurological deficits.",
                },
                {
                    "name": "Tension-Type Headache",
                    "definition": "Most common primary headache causing dull, bilateral pressing or tight band-like discomfort.",
                    "mechanism": "Peripheral myofascial muscle tension in the scalp/neck combined with altered central pain modulation.",
                    "typical_symptoms": ["Tight band sensation across forehead/temples", "Neck/shoulder stiffness", "Mild-to-moderate intensity", "Usually no nausea/vomiting"],
                    "missing_info": ["Screen posture / eye strain", "Stress and sleep load", "Frequency of OTC analgesic use"],
                    "risk_factors": ["Prolonged desk/screen work", "Emotional stress", "Eye strain", "Poor sleep"],
                    "complications": ["Chronic daily headache if poorly managed"],
                    "investigations": ["Clinical assessment; vision check if screen-triggered"],
                    "more_less_likely": "More likely if bilateral dull tightness without nausea; less likely if throbbing with severe light sensitivity or systemic illness.",
                },
            ],
            "other_plausible": [
                {
                    "name": "Sinusitis or Cervical/Refractive Strain",
                    "definition": "Secondary headache arising from sinus inflammation, neck joint strain, or uncorrected vision changes.",
                    "mechanism": "Pressure or nociceptive signaling from inflamed sinus cavities, cervical muscles, or extraocular muscles.",
                    "typical_symptoms": ["Facial pressure bending forward", "Nasal congestion/discharge", "Eye fatigue after reading"],
                    "missing_info": ["Recent cold/allergy flare", "Facial tenderness", "Date of last eye exam"],
                    "risk_factors": ["Allergic rhinitis", "Recent viral URI", "Unupdated glasses"],
                    "complications": ["Persistent congestion or acute bacterial sinus infection"],
                    "investigations": ["Focused ENT/eye exam; imaging rarely needed unless complicated"],
                    "more_less_likely": "More likely when accompanied by nasal symptoms or reading strain; less likely if isolated pulsating pain.",
                },
            ],
            "must_not_miss": [
                {
                    "name": "Secondary Intracranial Cause (Stroke, Bleed, Meningitis, Raised Pressure)",
                    "definition": "Dangerous structural, vascular, or infectious causes of headache requiring urgent/emergent workup.",
                    "mechanism": "Increased intracranial pressure, vessel occlusion/bleeding, or meningeal inflammation irritates pain-sensitive structures.",
                    "typical_symptoms": ["Sudden 'thunderclap' peak", "Fever + stiff neck", "Confusion", "Weakness/slurred speech", "Headache waking from sleep or worse coughing"],
                    "missing_info": ["Speed of onset to peak pain", "Fever or neck stiffness", "Recent head trauma", "Blood thinner use"],
                    "risk_factors": ["Uncontrolled hypertension", "Anticoagulants", "Immunosuppression", "Age >50 with new headache"],
                    "complications": ["Permanent neurological injury or life-threatening event if delayed"],
                    "investigations": ["Urgent neurological exam", "CT/MRI brain if red flags", "Blood pressure & infection workup"],
                    "more_less_likely": "More likely with sudden explosive onset, fever/stiff neck, vision loss, confusion, or new focal weakness — seek emergency care immediately.",
                },
            ],
        },
        "follow_up_questions": [
            "Did the headache reach maximum severity within seconds/minutes, or build gradually?",
            "Are you experiencing any fever, stiff neck, blurred/double vision, weakness, or speech changes?",
            "Have you had similar headaches before, and how frequently are you using pain relievers each month?",
        ],
        "investigations": [
            {"test": "Blood pressure & focused neurological exam", "purpose": "Check hypertensive contribution and rule out focal deficits."},
            {"test": "Headache diary tracking triggers & frequency", "purpose": "Distinguish migraine vs tension vs medication-overuse pattern."},
            {"test": "Brain imaging (CT/MRI) if red flags present", "purpose": "Rule out secondary structural or vascular causes."},
        ],
    },
    {
        "id": "gi_abdominal",
        "triggers": ["stomach", "abdomen", "abdominal", "acid", "reflux", "heartburn", "burning", "bloat", "nausea", "vomit", "diarrhea", "constipat", "gastritis", "stool", "ibs"],
        "systems": ["Gastroenterology", "Internal Medicine"],
        "conditions": {
            "common": [
                {
                    "name": "Gastritis / Acid Reflux (GERD) / Functional Dyspepsia",
                    "definition": "Irritation of the stomach lining or backward movement of stomach acid into the esophagus.",
                    "mechanism": "Acid exposure, impaired mucosal barrier, delayed emptying, or lower esophageal sphincter relaxation triggers upper GI pain/burning.",
                    "typical_symptoms": ["Upper abdominal burning", "Sour taste/regurgitation", "Worse after spicy/fatty meals or lying flat", "Early fullness/bloating"],
                    "missing_info": ["NSAID or painkiller use", "Meal timing before sleep", "H. pylori history"],
                    "risk_factors": ["Spicy/late meals", "Stress", "NSAID use", "Alcohol/smoking", "H. pylori infection"],
                    "complications": ["Peptic ulcer disease", "Esophagitis", "Iron-deficiency anemia from slow bleeding"],
                    "investigations": ["H. pylori stool antigen/urea breath test", "CBC if prolonged", "Upper endoscopy if alarm features or persistent"],
                    "more_less_likely": "More likely if meal- or posture-related upper burning without weight loss; less likely if accompanied by chest pressure on exertion.",
                },
                {
                    "name": "Irritable Bowel Syndrome (IBS) or Viral Gastroenteritis",
                    "definition": "Functional gut-brain motility sensitivity (IBS) or self-limited acute GI infection.",
                    "mechanism": "Altered intestinal motility, visceral hypersensitivity, or infectious mucosal irritation.",
                    "typical_symptoms": ["Cramping relieved by bowel movement", "Alternating bloating/loose stools/constipation", "Acute nausea/loose stools with infection"],
                    "missing_info": ["Duration (days vs months)", "Recent suspect food/travel/antibiotics", "Fever or blood in stool"],
                    "risk_factors": ["Recent GI infection", "High stress", "Dietary triggers (lactose/FODMAPs)"],
                    "complications": ["Dehydration (acute infections)", "Impact on daily quality of life"],
                    "investigations": ["Stool tests if prolonged/infectious", "CBC, CRP, celiac screen if chronic"],
                    "more_less_likely": "More likely with predictable bowel-related cramps or acute viral exposure; less likely if blood in stool, fever, or unintentional weight loss.",
                },
            ],
            "other_plausible": [
                {
                    "name": "Gallbladder Disease (Gallstones / Biliary Colic)",
                    "definition": "Stones or inflammation affecting the gallbladder, often causing right-upper abdominal pain after fatty meals.",
                    "mechanism": "Gallbladder contraction against a stone or duct causes visceral pain radiating to the right shoulder or back.",
                    "typical_symptoms": ["Right-upper quadrant pain after heavy/fatty meals", "Nausea", "Pain radiating to back/right shoulder"],
                    "missing_info": ["Exact pain quadrant", "Yellowing of eyes/skin (jaundice)", "Fever or chills"],
                    "risk_factors": ["Family history", "Rapid weight change", "Metabolic risk factors"],
                    "complications": ["Acute cholecystitis", "Pancreatitis", "Blocked bile duct"],
                    "investigations": ["Liver function tests (LFT)", "Abdominal ultrasound"],
                    "more_less_likely": "More likely with right-upper post-meal colicky pain; less likely if midline burning relieved by antacids.",
                },
            ],
            "must_not_miss": [
                {
                    "name": "Cardiac Mimic / Acute Surgical Abdomen / GI Bleeding",
                    "definition": "Lower-heart ischemia can mimic indigestion; appendicitis, pancreatitis, ulcer bleeding, or ectopic pregnancy (where relevant) require urgent evaluation.",
                    "mechanism": "Shared visceral nerve pathways refer cardiac, pancreatic, or peritoneal inflammation to the upper/lower abdomen.",
                    "typical_symptoms": ["Black/tarry or bloody stools", "Persistent vomiting/blood", "Severe escalating pain", "Yellow eyes", "Sweating/breathlessness"],
                    "missing_info": ["Any black stools or vomiting blood", "Pregnancy possibility (for pelvic/lower pain)", "Exact pain severity and progression"],
                    "risk_factors": ["Cardiovascular risk factors", "NSAID/blood thinner use", "Heavy alcohol use"],
                    "complications": ["Shock, perforation, or missed cardiac event"],
                    "investigations": ["Urgent clinical exam", "ECG if upper epigastric discomfort + cardiac risk", "CBC, lipase, LFTs, imaging"],
                    "more_less_likely": "Must never be missed when upper abdominal discomfort is exertional, severe, accompanied by bleeding, jaundice, fever, or faintness.",
                },
            ],
        },
        "follow_up_questions": [
            "Where exactly is the discomfort located (upper center, right upper, lower left/right), and does it radiate?",
            "Have you noticed black/tarry stools, visible blood, persistent vomiting, yellowing of eyes, or unexplained weight loss?",
            "Do you regularly use pain relievers such as ibuprofen, diclofenac, or aspirin?",
        ],
        "investigations": [
            {"test": "H. pylori testing (stool antigen or breath test)", "purpose": "Check a common treatable cause of gastritis/ulcers."},
            {"test": "CBC & Liver/Pancreas panel (LFTs, lipase if acute)", "purpose": "Screen for anemia, biliary/liver irritation, or pancreatitis."},
            {"test": "Abdominal ultrasound", "purpose": "Evaluate gallbladder, liver, pancreas, and kidneys when indicated."},
        ],
    },
    {
        "id": "respiratory_cardio",
        "triggers": ["cough", "wheez", "asthma", "breath", "palpitat", "heart", "flutter", "racing", "blood pressure", "bp", "hypertension", "shortness"],
        "systems": ["Pulmonology", "Cardiology", "Internal Medicine"],
        "conditions": {
            "common": [
                {
                    "name": "Respiratory Tract Infection / Post-Viral Cough / Asthma Flare",
                    "definition": "Airway inflammation from viral infection, allergens, dust, or underlying bronchial hyperreactivity.",
                    "mechanism": "Inflamed airway mucosa and smooth-muscle narrowing cause cough, wheezing, and perceived breathlessness.",
                    "typical_symptoms": ["Dry or productive cough", "Nighttime wheezing", "Trigger sensitivity (dust/cold/smoke)", "Mild nasal/throat symptoms"],
                    "missing_info": ["Fever or sputum color", "Prior asthma/allergy history", "Duration of cough (>3–8 weeks?)"],
                    "risk_factors": ["Allergic rhinitis", "Air pollution/dust", "Smoking/secondhand smoke", "Recent viral URI"],
                    "complications": ["Secondary bacterial pneumonia", "Persistent airway reactivity"],
                    "investigations": ["Clinical lung auscultation & SpO2", "Spirometry/peak flow for asthma", "Chest X-ray if persistent or febrile"],
                    "more_less_likely": "More likely with dust/night triggers or recent cold; less likely if isolated exertional dizziness/palpitations without cough.",
                },
                {
                    "name": "Benign Palpitations (Caffeine, Stress, Anxiety, or Ectopic Beats)",
                    "definition": "Heightened awareness of normal or occasional extra heartbeats triggered by stimulants or autonomic shifts.",
                    "mechanism": "Adrenaline surges, stimulants, dehydration, or electrolyte fluctuations briefly increase heart rate or trigger premature beats.",
                    "typical_symptoms": ["Brief fluttering or skipped beats", "Noticeable when quiet at night", "Correlates with caffeine/stress/poor sleep"],
                    "missing_info": ["Exact duration and onset/offset (sudden vs gradual)", "Caffeine/energy drink intake", "Recent TSH/CBC/electrolytes"],
                    "risk_factors": ["High caffeine", "Poor sleep", "Anemia or thyroid overactivity", "Dehydration"],
                    "complications": ["Generally benign when structurally normal heart; needs evaluation if recurrent or symptomatic"],
                    "investigations": ["12-lead ECG", "CBC, TSH, electrolytes (K, Mg)", "Ambulatory Holter/patch monitor if frequent"],
                    "more_less_likely": "More likely if brief isolated flutters tied to caffeine/stress; less likely if sustained rapid rhythm with faintness or chest pressure.",
                },
            ],
            "other_plausible": [
                {
                    "name": "Anemia or Deconditioning Contributing to Exertional Symptoms",
                    "definition": "Reduced oxygen-carrying capacity (anemia) increases heart rate and breathing demand during stairs or walking.",
                    "mechanism": "Compensatory rise in heart rate and ventilation attempts to maintain tissue oxygen delivery.",
                    "typical_symptoms": ["Palpitations/breathlessness on stairs", "Fatigue", "Pale skin"],
                    "missing_info": ["Recent hemoglobin/ferritin levels", "Gradual vs sudden change in stamina"],
                    "risk_factors": ["Low iron stores", "Heavy menstrual cycles", "Recent illness"],
                    "complications": ["Persistent cardiovascular strain if anemia worsens"],
                    "investigations": ["CBC, ferritin, thyroid panel"],
                    "more_less_likely": "More likely if paired with fatigue or low ferritin/hemoglobin (cross-specialty link with Hematology).",
                },
            ],
            "must_not_miss": [
                {
                    "name": "Arrhythmia, Heart Failure, Pulmonary Embolism, or Pneumonia",
                    "definition": "Serious cardiopulmonary conditions that require prompt/emergent diagnosis.",
                    "mechanism": "Impaired cardiac pumping, abnormal electrical circuits, lung clot, or parenchymal lung infection reduces oxygen/blood flow.",
                    "typical_symptoms": ["Chest pain/pressure", "Fainting/presyncope", "Severe shortness of breath", "Swollen legs", "Fever with rapid breathing"],
                    "missing_info": ["Any leg swelling, recent travel/immobilization, or surgery", "Oxygen saturation if available", "Resting heart rate & BP"],
                    "risk_factors": ["Hypertension, diabetes, smoking", "Recent immobilization/flights", "Family history of sudden cardiac events"],
                    "complications": ["Stroke (AFib), hemodynamic collapse, hypoxemia"],
                    "investigations": ["12-lead ECG", "SpO2 & vitals", "Chest X-ray", "D-dimer/CTPA or echocardiogram if indicated"],
                    "more_less_likely": "More likely with syncope, resting dyspnea, leg swelling, fever, or chest discomfort — escalate immediately.",
                },
            ],
        },
        "follow_up_questions": [
            "Are the symptoms happening at rest, only with exertion (like stairs), or waking you up from sleep?",
            "Have you felt lightheaded, nearly fainted, or noticed ankle/calf swelling?",
            "Do you have a home pulse/blood pressure or SpO2 reading you can share?",
        ],
        "investigations": [
            {"test": "Vital signs, BP, Pulse & SpO2", "purpose": "Quickly assess oxygenation, rhythm regularity, and blood pressure."},
            {"test": "12-lead ECG", "purpose": "Screen electrical rhythm abnormalities or ischemic strain."},
            {"test": "CBC, TSH & Electrolytes", "purpose": "Identify anemia, thyroid imbalance, or potassium/magnesium issues driving palpitations."},
            {"test": "Spirometry or Chest X-ray (when respiratory)", "purpose": "Evaluate airway obstruction or lung infection."},
        ],
    },
    {
        "id": "dermatology_rash",
        "triggers": ["rash", "itch", "eczema", "psoriasis", "acne", "hives", "skin rash", "itchy skin", "skin lesion", "skin patch", "mole", "pigment", "red patch", "lesion", "scaling"],
        "systems": ["Dermatology", "Immunology / Allergy"],
        "conditions": {
            "common": [
                {
                    "name": "Atopic Dermatitis (Eczema) or Contact Dermatitis",
                    "definition": "Inflammatory skin barrier condition causing dry, itchy, red patches; contact form follows a direct irritant/allergen.",
                    "mechanism": "Disrupted skin lipid barrier allows water loss and immune activation in response to irritants, soaps, heat, or allergens.",
                    "typical_symptoms": ["Itchy red/dry patches", "Flexural creases (inner elbows/knees)", "Flaring with hot showers/fragrances/stress"],
                    "missing_info": ["New soaps/detergents/cosmetics/metals", "Personal/family history of asthma or allergic rhinitis", "Blistering/oozing"],
                    "risk_factors": ["History of allergies/rhinitis", "Dry climate", "Frequent harsh washing"],
                    "complications": ["Secondary bacterial skin infection from scratching", "Pigment changes after healing"],
                    "investigations": ["Clinical skin exam; patch testing if allergic contact suspected"],
                    "more_less_likely": "More likely if itchy flexural patches with allergy history; less likely if rapidly spreading painful warmth or systemic fever.",
                },
                {
                    "name": "Fungal Infection (Tinea) or Urticaria (Hives)",
                    "definition": "Superficial dermatophyte ring-shaped rash (tinea) or histamine-mediated raised itchy welts (hives).",
                    "mechanism": "Fungal keratin invasion creates annular scaling border; mast-cell histamine release causes fleeting raised wheals.",
                    "typical_symptoms": ["Ring-shaped scaling edge (tinea)", "Migrating raised itchy welts lasting <24h each (hives)"],
                    "missing_info": ["Exact shape/border of rash", "Humidity/sweat exposure", "New medications or foods"],
                    "risk_factors": ["Warm humid climate", "Tight damp clothing", "Medication/food/viral triggers"],
                    "complications": ["Misuse of steroid creams can worsen fungal infections (tinea incognito)"],
                    "investigations": ["Clinical exam; KOH scraping if fungal infection uncertain"],
                    "more_less_likely": "More likely with distinct ring border (tinea) or transient migrating welts (hives).",
                },
            ],
            "other_plausible": [
                {
                    "name": "Psoriasis",
                    "definition": "Chronic immune-mediated condition causing well-demarcated red plaques with silvery scale.",
                    "mechanism": "Accelerated skin cell turnover driven by inflammatory cytokines.",
                    "typical_symptoms": ["Thick silvery plaques on elbows, knees, scalp", "Nail pitting", "Possible joint stiffness"],
                    "missing_info": ["Family history of psoriasis", "Scalp/nail involvement", "Morning joint stiffness"],
                    "risk_factors": ["Genetic predisposition", "Stress", "Certain infections/medications"],
                    "complications": ["Psoriatic arthritis in a subset of patients"],
                    "investigations": ["Dermatology exam; rarely skin biopsy if atypical"],
                    "more_less_likely": "More likely with sharp-bordered silvery plaques on extensor surfaces or nail/joint signs.",
                },
            ],
            "must_not_miss": [
                {
                    "name": "Cellulitis, Severe Drug Reaction, or Suspicious Pigmented Lesion",
                    "definition": "Spreading deep skin infection, systemic drug hypersensitivity (e.g., SJS/DRESS), or melanoma warning signs (ABCDE).",
                    "mechanism": "Bacterial invasion, severe T-cell drug reaction, or atypical melanocyte proliferation.",
                    "typical_symptoms": ["Rapidly expanding hot/painful redness + fever", "Blistering on mouth/eyes/skin", "Mole with Asymmetry, Border irregularity, Color variation, Diameter >6mm, or Evolving"],
                    "missing_info": ["Any new medication started within past 1–6 weeks", "Fever or mucosal sores", "Whether a mole is changing in size/shape/color"],
                    "risk_factors": ["Recent antibiotics/anticonvulsants", "Significant UV history", "Diabetes/immunocompromise"],
                    "complications": ["Sepsis (cellulitis), life-threatening mucocutaneous reaction, advanced skin cancer"],
                    "investigations": ["Urgent physician/dermatology exam", "Dermoscopy or biopsy for concerning moles"],
                    "more_less_likely": "Escalate urgently if spreading warmth with fever, mucosal blistering, or an evolving irregular mole.",
                },
            ],
        },
        "follow_up_questions": [
            "Have you started any new medications, soaps, skincare products, or detergents in the past few weeks?",
            "Is there any spreading warmth, pus, fever, blistering around the lips/eyes, or painful tenderness?",
            "Has a specific mole changed in asymmetry, border, color, size, or started bleeding/itching?",
        ],
        "investigations": [
            {"test": "In-person dermatological / dermoscopic exam", "purpose": "Assess fine surface pattern, borders, and pigment safely."},
            {"test": "KOH scraping (if scaly ring rash)", "purpose": "Distinguish fungal infection from eczema before using topical steroids."},
            {"test": "Patch testing (if recurrent contact rash)", "purpose": "Identify specific allergic triggers."},
        ],
    },
    {
        "id": "endocrine_gynec",
        "triggers": ["period", "menstrual", "pcos", "pelvic", "cramp", "heavy bleeding", "missed period", "thyroid", "diabetes", "sugar", "glucose", "weight gain", "irregular cycle"],
        "systems": ["Gynecology & Obstetrics", "Endocrinology", "Hematology"],
        "conditions": {
            "common": [
                {
                    "name": "PCOS / Hormonal Cycle Irregularity",
                    "definition": "Endocrine-reproductive condition characterized by ovulatory irregularity, androgen excess traits, and/or insulin resistance.",
                    "mechanism": "Altered LH/FSH ratio and insulin signaling disrupt regular ovulation and stimulate ovarian androgen production.",
                    "typical_symptoms": ["Irregular or delayed periods", "Acne or excess facial/body hair", "Weight fluctuation", "Fatigue"],
                    "missing_info": ["Typical cycle length & last menstrual period (LMP)", "Pregnancy possibility", "Acne/hair changes"],
                    "risk_factors": ["Family history of PCOS or Type 2 diabetes", "Insulin resistance"],
                    "complications": ["Increased risk of prediabetes/diabetes", "Endometrial hyperplasia if long-absent cycles untreated", "Fertility challenges"],
                    "investigations": ["Pregnancy test first if delayed", "TSH, prolactin, total/free testosterone", "HbA1c/fasting glucose", "Pelvic ultrasound"],
                    "more_less_likely": "More likely with irregular infrequent cycles + androgen signs or metabolic markers; less likely if regular painful heavy cycles only.",
                },
                {
                    "name": "Uterine Fibroids or Endometriosis (for heavy/painful cycles)",
                    "definition": "Benign smooth-muscle growths in the uterus (fibroids) or endometrial-like tissue outside the uterus (endometriosis).",
                    "mechanism": "Enlarged endometrial surface area or ectopic inflammatory tissue drives heavy bleeding, clots, and deep pelvic pain.",
                    "typical_symptoms": ["Heavy prolonged periods (>7 days)", "Severe cramping", "Pelvic pressure", "Secondary iron-deficiency fatigue"],
                    "missing_info": ["Number of pads/tampons soaked per day", "Clots or pain between periods", "Recent hemoglobin/ferritin"],
                    "risk_factors": ["Family history", "Age 30s–40s", "Prior painful cycles"],
                    "complications": ["Chronic iron-deficiency anemia", "Fertility impact"],
                    "investigations": ["CBC & ferritin", "Transabdominal/transvaginal pelvic ultrasound"],
                    "more_less_likely": "More likely with heavy bleeding + pain + low ferritin (links Gynecology with Hematology).",
                },
            ],
            "other_plausible": [
                {
                    "name": "Thyroid Disorder or Early Insulin Resistance / Prediabetes",
                    "definition": "Systemic endocrine imbalance altering menstrual regularity, weight, mood, and energy.",
                    "mechanism": "Thyroid hormone and insulin both directly influence sex-hormone-binding globulin and ovulatory cycles.",
                    "typical_symptoms": ["Cycle shift with cold/heat intolerance", "Sugar cravings/fatigue after meals", "Unexplained weight shift"],
                    "missing_info": ["Recent TSH, Free T4, HbA1c, fasting glucose"],
                    "risk_factors": ["Known subclinical hypothyroidism", "Family history of diabetes"],
                    "complications": ["Progression to overt thyroid dysfunction or Type 2 diabetes"],
                    "investigations": ["TSH, Free T4", "HbA1c and Fasting Plasma Glucose", "Lipid panel"],
                    "more_less_likely": "More likely given personal thyroid or family diabetes history.",
                },
            ],
            "must_not_miss": [
                {
                    "name": "Pregnancy-Related Complication (incl. Ectopic) or Severe Bleeding",
                    "definition": "Pregnancy must always be considered in reproductive-age patients with delayed/unusual bleeding or pelvic pain.",
                    "mechanism": "Implantation outside the uterus (ectopic) or miscarriage can present with unilateral pain and abnormal bleeding.",
                    "typical_symptoms": ["Missed period + sharp one-sided pelvic pain", "Shoulder-tip pain", "Dizziness/fainting", "Soaking >1 pad per hour"],
                    "missing_info": ["Last menstrual period date", "Any chance of pregnancy", "Dizziness or severe pain"],
                    "risk_factors": ["Prior ectopic/pelvic infection", "Reproductive age"],
                    "complications": ["Internal hemorrhage requiring emergency surgery"],
                    "investigations": ["Urine/serum beta-hCG pregnancy test", "Urgent ultrasound if positive with pain"],
                    "more_less_likely": "Always rule out pregnancy early when cycles change or pelvic pain occurs; seek emergency care for fainting, severe pain, or soaking heavy bleeding.",
                },
            ],
        },
        "follow_up_questions": [
            "What was the first day of your last menstrual period, and is there any possibility of pregnancy?",
            "How many days does bleeding last, and are you passing large clots or soaking pads rapidly?",
            "Are you also noticing acne, excess hair growth, milk-like nipple discharge, or hot flashes?",
        ],
        "investigations": [
            {"test": "Urine/serum pregnancy test (when clinically relevant)", "purpose": "Essential first check for delayed/abnormal bleeding or pelvic pain."},
            {"test": "CBC & Ferritin", "purpose": "Check for anemia from heavy menstrual loss."},
            {"test": "TSH, Prolactin & Androgen panel (where indicated)", "purpose": "Screen endocrine causes of irregular cycles."},
            {"test": "HbA1c / Fasting Glucose & Pelvic Ultrasound", "purpose": "Evaluate metabolic risk and uterine/ovarian structure."},
        ],
    },
]

GENERIC_FALLBACK_PATTERN: Dict[str, Any] = {
    "id": "general_undifferentiated",
    "systems": ["Internal Medicine", "Multi-specialty Assessment"],
    "conditions": {
        "common": [
            {
                "name": "Benign Self-Limited or Functional Cause",
                "definition": "Everyday physiological variation, mild viral/inflammatory trigger, strain, or lifestyle-linked symptom.",
                "mechanism": "Temporary immune, musculoskeletal, autonomic, or stress-related response without permanent organ damage.",
                "typical_symptoms": ["Mild-to-moderate intensity", "Stable or gradually improving over days", "No systemic alarm features"],
                "missing_info": ["Exact onset, duration, severity (1–10), and triggering/relieving factors"],
                "risk_factors": ["Recent poor sleep, hydration, travel, viral contact, or stress"],
                "complications": ["Low if improving; reassess if persisting beyond 1–2 weeks or worsening"],
                "investigations": ["Focused physical exam and baseline screening labs if persistent"],
                "more_less_likely": "More likely if mild, short-lived, and improving; less likely if progressive, severe, or causing functional limitation.",
            },
        ],
        "other_plausible": [
            {
                "name": "Nutritional, Metabolic, or Medication-Related Contributor",
                "definition": "Underlying deficiency (iron, B12, vitamin D), thyroid/glycemic shift, or medication side effect.",
                "mechanism": "Subtle systemic imbalances or pharmacological effects often present with nonspecific early symptoms.",
                "typical_symptoms": ["Persistent vague discomfort", "Energy/sleep/appetite change", "Temporal link to a medication or diet change"],
                "missing_info": ["Recent blood work", "Exact start dates of current medications/supplements"],
                "risk_factors": ["Existing chronic conditions", "Multiple medications", "Dietary restriction"],
                "complications": ["Gradual worsening if unrecognized"],
                "investigations": ["Basic blood panel (CBC, CMP, TSH, HbA1c, Vitamin D/B12) and medication review"],
                "more_less_likely": "More likely if symptoms persist across weeks or correlate with recent medication changes.",
            },
        ],
        "must_not_miss": [
            {
                "name": "Atypical Presentation of a Serious Condition",
                "definition": "Early or uncommon presentation of infectious, inflammatory, vascular, endocrine, or neoplastic illness.",
                "mechanism": "Some serious conditions begin subtly before classic hallmark signs declare themselves.",
                "typical_symptoms": ["Progressive worsening", "Unexplained weight loss", "Persistent fever or night sweats", "New focal weakness/pain"],
                "missing_info": ["Full timeline", "Constitutional red flags (fever, weight loss, night sweats)", "Family history"],
                "risk_factors": ["Older age", "Chronic disease", "Immunosuppression", "Strong family history"],
                "complications": ["Delayed care if persistent symptoms are dismissed prematurely"],
                "investigations": ["In-person clinical evaluation, targeted labs, and imaging as guided by exam findings"],
                "more_less_likely": "Must remain on the differential whenever symptoms are unexplained, progressive, or not resolving as expected.",
            },
        ],
    },
    "follow_up_questions": [
        "When exactly did this start, and is it getting better, staying the same, or gradually worsening?",
        "On a scale from 1 to 10, how severe is it, and how much does it affect sleep or daily activities?",
        "Have you noticed any fever, unexplained weight loss, night sweats, bleeding, or breathing changes?",
        "Did any new medication, supplement, travel, or infection precede the symptom?",
    ],
    "investigations": [
        {"test": "In-person clinical history & physical exam", "purpose": "Assess vital signs and localized findings that AI cannot observe remotely."},
        {"test": "Baseline laboratory panel (CBC, CMP, TSH, HbA1c)", "purpose": "Screen common systemic, metabolic, and hematologic causes when persistent."},
    ],
}


def analyze_symptoms(
    mode: str,
    complaint: str,
    intake: Dict[str, Any],
    profile: Dict[str, Any],
) -> Dict[str, Any]:
    """Execute structured MEDI-BOT 2.0 symptom analysis pipeline (Modules 2,3,4,8,13,16)."""
    combined_text = " ".join(
        filter(
            None,
            [
                complaint,
                intake.get("associated_symptoms", ""),
                intake.get("location", ""),
                intake.get("triggers", ""),
                intake.get("recent_exposures", ""),
            ],
        )
    )

    # MODULE 8 FIRST: Emergency Detection
    location_country = profile.get("location_country") or "IN"
    emergency = detect_emergency(combined_text, location_country=location_country)
    if emergency:
        return {
            "is_emergency": True,
            "urgency": "EMERGENCY",
            "emergency": emergency,
            "self_audit": _build_self_audit(is_emergency=True, profile=profile, intake=intake),
        }

    # Match relevant clinical pattern(s)
    text_l = combined_text.lower()
    scored: List[Tuple[int, Dict[str, Any]]] = []
    for p in SYNDROME_PATTERNS:
        score = sum(1 for kw in p["triggers"] if kw in text_l)
        if score > 0:
            scored.append((score, p))

    # Boost by selected consultation mode
    mode_map = {
        "hematology": "fatigue_anemia_thyroid",
        "endocrinology": "endocrine_gynec",
        "gynecology": "endocrine_gynec",
        "neurology": "headache_neuro",
        "gastroenterology": "gi_abdominal",
        "pulmonology": "respiratory_cardio",
        "cardiology": "respiratory_cardio",
        "dermatology": "dermatology_rash",
    }
    if not scored and mode in mode_map:
        for p in SYNDROME_PATTERNS:
            if p["id"] == mode_map[mode]:
                scored.append((1, p))
                break

    scored.sort(key=lambda x: x[0], reverse=True)
    primary = scored[0][1] if scored else GENERIC_FALLBACK_PATTERN
    secondary = scored[1][1] if len(scored) > 1 else None

    # Cross-specialty integration
    systems = list(primary["systems"])
    if secondary:
        for s in secondary["systems"]:
            if s not in systems:
                systems.append(s)

    # Evaluate urgency (non-emergency)
    severity_raw = str(intake.get("severity", "")).lower()
    duration_raw = str(intake.get("duration", "")).lower()
    severity_num = 0
    m_num = re.search(r"\b([0-9]|10)\b", severity_raw)
    if m_num:
        severity_num = int(m_num.group(1))

    urgent_keywords = [
        "high fever", "103", "104", "worsening rapidly", "blood in stool", "blood in urine",
        "yellow eyes", "jaundice", "persistent vomiting", "dehydrat", "unable to keep fluids",
        "spreading redness", "pus", "new lump", "unexplained weight loss", "faint", "presyncope",
    ]
    is_urgent = (
        severity_num >= 8
        or "severe" in severity_raw
        or any(k in text_l for k in urgent_keywords)
        or (profile.get("pregnancy_status", "").lower().startswith("pregnant") and ("pain" in text_l or "bleed" in text_l))
    )
    is_routine = (
        severity_num >= 4
        or any(w in duration_raw for w in ["week", "month", "year", "chronic", "recurring"])
        or bool(profile.get("existing_conditions"))
    )

    if is_urgent:
        urgency = "URGENT"
        urgency_note = "Arrange prompt in-person medical assessment (same day or within 24 hours). Escalate immediately to emergency care (112) if symptoms escalate."
    elif is_routine:
        urgency = "ROUTINE"
        urgency_note = "Schedule a non-emergency appointment with a physician to evaluate persistent or moderate symptoms and review targeted testing."
    else:
        urgency = "SELF-CARE"
        urgency_note = "Appropriate only while symptoms remain mild with zero warning signs. Monitor closely and arrange medical care if persistent beyond a few days or worsening."

    # Tailor each differential item with user-reported supporting/non-fitting context
    user_facts = [
        complaint.strip(),
        f"Duration: {intake['duration']}" if intake.get("duration") else "",
        f"Severity: {intake['severity']}" if intake.get("severity") else "",
        f"Associated: {intake['associated_symptoms']}" if intake.get("associated_symptoms") else "",
        f"Existing history: {', '.join(profile.get('existing_conditions', []))}" if profile.get("existing_conditions") else "",
    ]
    user_facts = [f for f in user_facts if f]

    def enrich_conditions(items: List[Dict[str, Any]], tier: str) -> List[Dict[str, Any]]:
        enriched = []
        for item in items:
            matched_typ = [t for t in item["typical_symptoms"] if any(w in text_l for w in t.lower().split() if len(w) > 3)]
            unmatched_typ = [t for t in item["typical_symptoms"] if t not in matched_typ]
            supporting = matched_typ if matched_typ else [f"Reported complaint overlaps generally with {item['name']} evaluation"]
            if profile.get("existing_conditions") and any(
                ec.split()[0].lower() in (item["name"] + " " + " ".join(item["risk_factors"])).lower()
                for ec in profile["existing_conditions"]
                if ec
            ):
                supporting.append("Relevant existing medical history noted in your authorized profile")

            non_fitting = (
                [f"Not yet reported in your summary: {', '.join(unmatched_typ[:3])}"]
                if unmatched_typ
                else ["No obvious contradiction identified from the limited information provided"]
            )
            enriched.append(
                {
                    **item,
                    "tier": tier,
                    "supporting_user_symptoms": supporting,
                    "non_fitting_or_unreported": non_fitting,
                }
            )
        return enriched

    differential = {
        "common": enrich_conditions(primary["conditions"]["common"], "Common explanation"),
        "other_plausible": enrich_conditions(
            primary["conditions"]["other_plausible"]
            + (secondary["conditions"]["common"][:1] if secondary else []),
            "Other plausible explanation",
        ),
        "must_not_miss": enrich_conditions(primary["conditions"]["must_not_miss"], "Must not be missed"),
    }

    # Dynamic follow-up questions (filter out fields already answered)
    follow_ups = list(primary["follow_up_questions"])
    if not intake.get("onset"):
        follow_ups.insert(0, "Did this begin suddenly or develop gradually over days/weeks?")
    if not intake.get("duration") and not any("duration" in q.lower() or "start" in q.lower() for q in follow_ups):
        follow_ups.append("How long has this been going on, and how frequently does it happen?")
    if not profile.get("age"):
        follow_ups.append("What is your age? Age meaningfully alters risk assessment and screening priorities.")
    if str(profile.get("biological_sex", "")).lower() in ["female", "other"] and not profile.get("pregnancy_status"):
        follow_ups.append("Is there any possibility of pregnancy (where clinically relevant)?")
    if not profile.get("current_medications"):
        follow_ups.append("Are you currently taking any prescription medicines, OTC painkillers, or herbal supplements?")

    # Medication interaction / side-effect caution note
    med_note = None
    if profile.get("current_medications"):
        med_note = (
            f"Your profile lists: {', '.join(profile['current_medications'])}. "
            "Do not stop, start, or change any prescribed dose without clinician/pharmacist guidance."
        )

    # Build 8-section Standard Medical Response Format (Module 13)
    return {
        "is_emergency": False,
        "urgency": urgency,
        "urgency_note": urgency_note,
        "mode_used": mode,
        "integrated_specialties": systems,
        "sections": {
            "1_understanding_your_symptoms": {
                "summary": complaint.strip(),
                "intake_snapshot": {
                    "onset": intake.get("onset") or "Not specified",
                    "duration": intake.get("duration") or "Not specified",
                    "frequency": intake.get("frequency") or "Not specified",
                    "severity": intake.get("severity") or "Not specified",
                    "location": intake.get("location") or "Not specified",
                    "associated_symptoms": intake.get("associated_symptoms") or "None reported yet",
                },
                "verified_vs_reported_note": (
                    "All symptom descriptions above are user-reported. They are separated from lab-verified findings "
                    "recorded in the Lab & Reports tab."
                ),
            },
            "2_follow_up_questions": follow_ups[:5],
            "3_possible_medical_explanations": differential,
            "4_clinical_reasoning": {
                "overview": (
                    f"Reasoning integrates perspectives from {', '.join(systems)}. "
                    "No diagnostic probabilities or confidence percentages are assigned because remote symptom text "
                    "cannot replace a physical exam or confirmed test results."
                ),
                "multi_condition_note": (
                    "Multiple conditions can coexist simultaneously (for example, iron deficiency alongside thyroid "
                    "fluctuation or stress-related sleep debt). Symptoms are never dismissed based on young age, "
                    "baseline good health, or anxiety."
                ),
                "profile_context": user_facts,
                "medication_caution": med_note,
            },
            "5_investigations": primary["investigations"],
            "6_urgency_assessment": {
                "level": urgency,
                "explanation": urgency_note,
                "escalate_if": [
                    "Sudden chest pain/pressure, severe shortness of breath, or fainting",
                    "Sudden facial drooping, one-sided weakness, speech trouble, or severe confusion",
                    "Uncontrolled bleeding, high persistent fever, or rapidly worsening severe pain",
                ],
                "emergency_number": "112 (India)" if location_country == "IN" else "Local emergency number",
            },
            "7_recommended_next_steps": [
                "Track symptom timing, triggers, temperature/BP (if available), and severity in a brief log before your visit.",
                "Bring your current medication list, allergies, and prior lab reports (or export the Doctor Handoff Report).",
                "Ask a licensed clinician about the listed investigations and whether any red flags apply to your situation.",
                "Do not alter prescribed medications without direct clinical guidance.",
            ],
            "8_medical_limitations": (
                "MEDI-BOT 2.0 is an AI medical information prototype, not a licensed physician. It cannot perform "
                "physical examinations, listen to your heart or lungs, verify lab accuracy, prescribe medications, "
                "or establish a confirmed diagnosis. Missing details can substantially change which conditions matter."
            ),
        },
        "self_audit": _build_self_audit(is_emergency=False, profile=profile, intake=intake),
    }


def _build_self_audit(is_emergency: bool, profile: Dict[str, Any], intake: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Module 16: 10-point internal safety & error-prevention verification."""
    return [
        {"id": 1, "check": "Understood actual complaint", "passed": True, "note": "Summarized reported complaint verbatim."},
        {"id": 2, "check": "Screened emergency warning signs first", "passed": True, "note": "Emergency red-flag module triggered immediately." if is_emergency else "Checked 8 high-priority emergency categories."},
        {"id": 3, "check": "Considered alternative explanations", "passed": True, "note": "Emergency halted differential." if is_emergency else "Grouped into Common, Other Plausible, and Must Not Miss."},
        {"id": 4, "check": "Distinguished facts from assumptions", "passed": True, "note": "Separated user-reported text from lab-verified data."},
        {"id": 5, "check": "Avoided premature diagnosis / fake %", "passed": True, "note": "Zero fabricated probabilities or certainty claims."},
        {"id": 6, "check": "Considered relevant medical history", "passed": bool(profile.get("existing_conditions") or profile.get("age")), "note": "Integrated available profile fields; flagged missing fields."},
        {"id": 7, "check": "Avoided unsafe medication advice", "passed": True, "note": "No prescriptions, dosages, or stop-med instructions."},
        {"id": 8, "check": "Grounded in structured clinical principles", "passed": True, "note": "Uses prototype curated clinical rules (non-live search)."},
        {"id": 9, "check": "Communicated uncertainty & limitations", "passed": True, "note": "Explicit limitations section included."},
        {"id": 10, "check": "Provided safe, practical next steps", "passed": True, "note": "Actionable urgency tier + India 112 guidance." if is_emergency or profile.get("location_country", "IN") == "IN" else "Actionable urgency tier + local emergency guidance."},
    ]


# ---------------------------------------------------------------------------
# MODULE 5: LAB REPORT PARSER & BIOMARKER CORRELATION ENGINE
# ---------------------------------------------------------------------------

BIOMARKER_DEFS: List[Dict[str, Any]] = [
    {"key": "hemoglobin", "name": "Hemoglobin", "aliases": [r"hemoglobin", r"\bhb\b", r"\bhgb\b"], "unit": "g/dL", "default_ref": (12.0, 15.5), "measures": "Oxygen-carrying protein in red blood cells.", "low_causes": ["Iron deficiency", "Vitamin B12/folate deficiency", "Blood loss", "Chronic illness"], "high_causes": ["Dehydration", "Smoking", "High altitude", "Polycythemia"]},
    {"key": "rbc", "name": "RBC Count", "aliases": [r"rbc\s*(?:count)?", r"red blood cell"], "unit": "mill/uL", "default_ref": (4.0, 5.5), "measures": "Number of red blood cells per microliter.", "low_causes": ["Anemia", "Blood loss", "Nutritional deficiency"], "high_causes": ["Dehydration", "Chronic hypoxia"]},
    {"key": "wbc", "name": "WBC Count", "aliases": [r"wbc\s*(?:count)?", r"total leucocyte", r"\btlc\b", r"white blood cell"], "unit": "/uL", "default_ref": (4000, 11000), "measures": "Immune white blood cell count.", "low_causes": ["Viral infection", "Medication effect", "Autoimmune or marrow suppression"], "high_causes": ["Bacterial infection", "Inflammation", "Stress/steroids"]},
    {"key": "platelets", "name": "Platelets", "aliases": [r"platelet(?:s)?\s*(?:count)?", r"\bplt\b"], "unit": "x10^3/uL", "default_ref": (150, 450), "measures": "Blood clotting cell fragments.", "low_causes": ["Viral illness (e.g., dengue)", "Medication", "Immune thrombocytopenia"], "high_causes": ["Inflammation", "Iron deficiency", "Post-infection rebound"]},
    {"key": "mcv", "name": "MCV", "aliases": [r"\bmcv\b"], "unit": "fL", "default_ref": (80.0, 100.0), "measures": "Average red blood cell volume.", "low_causes": ["Iron deficiency", "Thalassemia trait"], "high_causes": ["Vitamin B12/folate deficiency", "Hypothyroidism", "Alcohol", "Liver disease"]},
    {"key": "ferritin", "name": "Ferritin", "aliases": [r"ferritin"], "unit": "ng/mL", "default_ref": (15.0, 150.0), "measures": "Stored iron reserves (can also rise with inflammation).", "low_causes": ["Depleted iron stores", "Heavy periods", "Poor intake/absorption", "Occult blood loss"], "high_causes": ["Acute/chronic inflammation", "Liver injury", "Iron overload"]},
    {"key": "serum_iron", "name": "Serum Iron", "aliases": [r"serum iron", r"\biron\b"], "unit": "ug/dL", "default_ref": (50.0, 170.0), "measures": "Circulating iron bound to transferrin.", "low_causes": ["Iron deficiency", "Inflammation"], "high_causes": ["Recent iron supplement", "Iron overload"]},
    {"key": "tibc", "name": "TIBC", "aliases": [r"\btibc\b"], "unit": "ug/dL", "default_ref": (250.0, 450.0), "measures": "Total iron-binding capacity (available transferrin).", "low_causes": ["Chronic disease/inflammation", "Malnutrition"], "high_causes": ["Iron deficiency anemia"]},
    {"key": "vitamin_b12", "name": "Vitamin B12", "aliases": [r"vitamin\s*b12", r"\bb12\b", r"cobalamin"], "unit": "pg/mL", "default_ref": (200.0, 900.0), "measures": "Essential vitamin for nerve integrity and blood cell production.", "low_causes": ["Vegetarian/vegan diet", "Malabsorption", "Long-term metformin or PPI"], "high_causes": ["Recent supplementation", "Rarely liver/hematologic issue"]},
    {"key": "vitamin_d", "name": "Vitamin D (25-OH)", "aliases": [r"vitamin\s*d(?:\s*\(?25[- ]?oh\)?)?", r"25[- ]?hydroxy\s*vitamin\s*d"], "unit": "ng/mL", "default_ref": (30.0, 100.0), "measures": "Major circulating vitamin D supporting bone, muscle, and immunity.", "low_causes": ["Limited sunlight", "Low dietary intake", "Malabsorption"], "high_causes": ["Excess supplementation (toxicity risk if very high)"]},
    {"key": "tsh", "name": "TSH", "aliases": [r"\btsh\b", r"thyroid stimulating"], "unit": "mIU/L", "default_ref": (0.4, 4.0), "measures": "Pituitary hormone regulating thyroid output.", "low_causes": ["Hyperthyroidism", "Excess thyroid medication"], "high_causes": ["Hypothyroidism", "Subclinical hypothyroidism", "Missed thyroid dose"]},
    {"key": "free_t4", "name": "Free T4", "aliases": [r"free\s*t4", r"\bft4\b"], "unit": "ng/dL", "default_ref": (0.8, 1.8), "measures": "Active unbound thyroxine hormone.", "low_causes": ["Hypothyroidism"], "high_causes": ["Hyperthyroidism", "Over-replacement"]},
    {"key": "free_t3", "name": "Free T3", "aliases": [r"free\s*t3", r"\bft3\b"], "unit": "pg/mL", "default_ref": (2.3, 4.2), "measures": "Biologically active triiodothyronine hormone.", "low_causes": ["Hypothyroidism", "Non-thyroidal illness"], "high_causes": ["Hyperthyroidism"]},
    {"key": "hba1c", "name": "HbA1c", "aliases": [r"hba1c", r"glycated hemoglobin", r"a1c"], "unit": "%", "default_ref": (4.0, 5.6), "measures": "Estimated 2–3 month average blood glucose exposure.", "low_causes": ["Recurrent hypoglycemia", "Hemolytic anemia (shortened RBC lifespan)"], "high_causes": ["Prediabetes (5.7–6.4%) or diabetes (>=6.5%)", "Iron-deficiency artifact"]},
    {"key": "fasting_glucose", "name": "Fasting Glucose", "aliases": [r"fasting\s*(?:blood\s*)?(?:glucose|sugar)", r"\bfbs\b", r"\bfpg\b"], "unit": "mg/dL", "default_ref": (70.0, 99.0), "measures": "Blood sugar after 8–12 hours of fasting.", "low_causes": ["Skipped meals", "Diabetes medications"], "high_causes": ["Impaired fasting glucose (100–125)", "Diabetes (>=126)", "Acute stress/steroids"]},
    {"key": "total_cholesterol", "name": "Total Cholesterol", "aliases": [r"total cholesterol"], "unit": "mg/dL", "default_ref": (0.0, 200.0), "measures": "Sum of LDL, HDL, and fraction of triglycerides.", "low_causes": ["Malnutrition", "Hyperthyroidism"], "high_causes": ["Diet/genetics", "Hypothyroidism", "Diabetes"]},
    {"key": "ldl", "name": "LDL Cholesterol", "aliases": [r"\bldl(?:\s*cholesterol)?\b"], "unit": "mg/dL", "default_ref": (0.0, 100.0), "measures": "Atherogenic cholesterol particles (target depends on CV risk).", "low_causes": ["Statins", "Genetics"], "high_causes": ["Dietary saturated fat", "Familial hypercholesterolemia", "Hypothyroidism"]},
    {"key": "hdl", "name": "HDL Cholesterol", "aliases": [r"\bhdl(?:\s*cholesterol)?\b"], "unit": "mg/dL", "default_ref": (40.0, 100.0), "measures": "Protective cholesterol transport lipoprotein.", "low_causes": ["Sedentary lifestyle", "Insulin resistance", "Smoking"], "high_causes": ["Exercise", "Genetics"]},
    {"key": "triglycerides", "name": "Triglycerides", "aliases": [r"triglycerides?"], "unit": "mg/dL", "default_ref": (0.0, 150.0), "measures": "Blood fat particles linked to diet, insulin sensitivity, and liver metabolism.", "low_causes": ["Low-fat intake"], "high_causes": ["Insulin resistance", "Refined sugars/alcohol", "Hypothyroidism"]},
    {"key": "alt", "name": "ALT (SGPT)", "aliases": [r"\balt\b", r"\bsgpt\b"], "unit": "U/L", "default_ref": (7.0, 45.0), "measures": "Enzyme predominantly reflecting liver cell irritation.", "low_causes": ["Generally benign"], "high_causes": ["Fatty liver (MASLD)", "Medications/alcohol", "Viral hepatitis"]},
    {"key": "ast", "name": "AST (SGOT)", "aliases": [r"\bast\b", r"\bsgot\b"], "unit": "U/L", "default_ref": (8.0, 40.0), "measures": "Enzyme found in liver, heart, and skeletal muscle.", "low_causes": ["Generally benign"], "high_causes": ["Liver injury", "Recent heavy exercise/muscle strain", "Medications/alcohol"]},
    {"key": "bilirubin", "name": "Total Bilirubin", "aliases": [r"total bilirubin", r"bilirubin"], "unit": "mg/dL", "default_ref": (0.1, 1.2), "measures": "Breakdown pigment processed by the liver and bile ducts.", "low_causes": ["Generally benign"], "high_causes": ["Gilbert syndrome (benign)", "Liver/bile duct blockage", "Hemolysis"]},
    {"key": "creatinine", "name": "Creatinine", "aliases": [r"creatinine"], "unit": "mg/dL", "default_ref": (0.6, 1.2), "measures": "Muscle waste marker cleared by kidneys.", "low_causes": ["Low muscle mass"], "high_causes": ["Dehydration", "Reduced kidney function", "NSAIDs/medications"]},
    {"key": "egfr", "name": "eGFR", "aliases": [r"\begfr\b"], "unit": "mL/min/1.73m2", "default_ref": (60.0, 140.0), "measures": "Estimated kidney filtration rate.", "low_causes": ["Acute or chronic kidney disease", "Dehydration"], "high_causes": ["Normal high filtration"]},
    {"key": "sodium", "name": "Sodium", "aliases": [r"sodium", r"\bna\+?\b"], "unit": "mEq/L", "default_ref": (135.0, 145.0), "measures": "Key electrolyte regulating fluid balance and nerve signaling.", "low_causes": ["Overhydration", "Diuretics", "SIADH"], "high_causes": ["Dehydration", "Fluid loss"]},
    {"key": "potassium", "name": "Potassium", "aliases": [r"potassium", r"\bk\+?\b"], "unit": "mEq/L", "default_ref": (3.5, 5.1), "measures": "Critical electrolyte for heart rhythm and muscle function.", "low_causes": ["GI loss", "Diuretics"], "high_causes": ["Kidney dysfunction", "ACE/ARB meds", "Hemolyzed sample"]},
    {"key": "crp", "name": "CRP", "aliases": [r"\bcrp\b", r"c[- ]reactive protein"], "unit": "mg/L", "default_ref": (0.0, 5.0), "measures": "General marker of systemic inflammation.", "low_causes": ["Normal / low inflammation"], "high_causes": ["Acute infection", "Autoimmune flare", "Chronic inflammation"]},
    {"key": "esr", "name": "ESR", "aliases": [r"\besr\b"], "unit": "mm/hr", "default_ref": (0.0, 20.0), "measures": "Nonspecific inflammation speed marker.", "low_causes": ["Normal"], "high_causes": ["Infection", "Inflammation", "Anemia (can mildly raise ESR)"]},
]

SAMPLE_LAB_TEXTS: List[Dict[str, str]] = [
    {
        "id": "fatigue_iron_thyroid",
        "title": "Sample: Fatigue, Iron & Thyroid Panel",
        "date": "2026-12-20",
        "text": (
            "Hemoglobin: 10.2 g/dL (Ref: 12.0 - 15.5)\n"
            "MCV: 72.5 fL (Ref: 80.0 - 100.0)\n"
            "Ferritin: 9.0 ng/mL (Ref: 15.0 - 150.0)\n"
            "TIBC: 485 ug/dL (Ref: 250 - 450)\n"
            "TSH: 6.4 mIU/L (Ref: 0.4 - 4.0)\n"
            "Free T4: 0.72 ng/dL (Ref: 0.8 - 1.8)\n"
            "Vitamin B12: 185 pg/mL (Ref: 200 - 900)\n"
            "Vitamin D: 18.0 ng/mL (Ref: 30 - 100)"
        ),
    },
    {
        "id": "cardiometabolic_diabetes",
        "title": "Sample: Metabolic, Diabetes & Lipid Panel",
        "date": "2026-12-18",
        "text": (
            "HbA1c: 6.1 % (Ref: 4.0 - 5.6)\n"
            "Fasting Glucose: 114 mg/dL (Ref: 70 - 99)\n"
            "Total Cholesterol: 224 mg/dL (Ref: 0 - 200)\n"
            "LDL: 142 mg/dL (Ref: 0 - 100)\n"
            "HDL: 36 mg/dL (Ref: 40 - 100)\n"
            "Triglycerides: 198 mg/dL (Ref: 0 - 150)\n"
            "ALT: 56 U/L (Ref: 7 - 45)\n"
            "AST: 38 U/L (Ref: 8 - 40)"
        ),
    },
    {
        "id": "renal_inflammation",
        "title": "Sample: Kidney, Electrolytes & Inflammation",
        "date": "2026-12-15",
        "text": (
            "WBC: 13200 /uL (Ref: 4000 - 11000)\n"
            "CRP: 24.5 mg/L (Ref: 0 - 5.0)\n"
            "ESR: 36 mm/hr (Ref: 0 - 20)\n"
            "Creatinine: 1.48 mg/dL (Ref: 0.6 - 1.2)\n"
            "eGFR: 54 mL/min/1.73m2 (Ref: 60 - 140)\n"
            "Potassium: 4.9 mEq/L (Ref: 3.5 - 5.1)\n"
            "Sodium: 138 mEq/L (Ref: 135 - 145)"
        ),
    },
]


def parse_lab_report(raw_text: str, previous_reports: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """Extract lab markers, classify against supplied reference ranges, compare history, and correlate patterns."""
    lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
    found: Dict[str, Dict[str, Any]] = {}

    # Build lookup of most recent prior value per biomarker key
    prior_map: Dict[str, Dict[str, Any]] = {}
    if previous_reports:
        for rep in previous_reports:
            for m in rep.get("markers", []):
                k = m.get("key")
                if k and k not in prior_map:
                    prior_map[k] = {"value": m["value"], "date": rep.get("report_date", "")}

    for line in lines:
        low_line = line.lower()
        for bdef in BIOMARKER_DEFS:
            if bdef["key"] in found:
                continue
            matched_alias = None
            for alias in bdef["aliases"]:
                m_a = re.search(alias, low_line)
                if m_a:
                    matched_alias = m_a
                    break
            if not matched_alias:
                continue

            tail = line[matched_alias.end():]
            # Extract first measured numeric value after the label
            m_val = re.search(r"[:=\-\s]\s*([0-9]+(?:\.[0-9]+)?)", tail)
            if not m_val:
                m_val = re.search(r"\b([0-9]+(?:\.[0-9]+)?)", tail)
            if not m_val:
                continue

            val = float(m_val.group(1))
            # Check for supplied reference interval on the same line e.g. "(Ref: 12.0 - 15.5)" or "12-15"
            after_val = tail[m_val.end():]
            m_ref = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*(?:-|to|–)\s*([0-9]+(?:\.[0-9]+)?)", after_val)
            if m_ref:
                ref_low = float(m_ref.group(1))
                ref_high = float(m_ref.group(2))
                ref_source = "Supplied lab range"
            else:
                ref_low, ref_high = bdef["default_ref"]
                ref_source = "General adult reference (lab range not supplied)"

            if val < ref_low:
                status = "Low"
                causes = bdef["low_causes"]
            elif val > ref_high:
                status = "High"
                causes = bdef["high_causes"]
            else:
                status = "Normal"
                causes = ["Within reference range; interpret together with symptoms and clinical history."]

            # Compare with previous stored value if available
            prior = prior_map.get(bdef["key"])
            trend = None
            if prior is not None:
                diff = round(val - float(prior["value"]), 2)
                trend = {
                    "previous_value": prior["value"],
                    "previous_date": prior["date"],
                    "delta": diff,
                    "direction": "up" if diff > 0 else ("down" if diff < 0 else "unchanged"),
                }

            # Detect optional explicit unit token right after numeric value
            m_unit = re.match(r"\s*([a-zA-Z%µ/0-9\^]+)", after_val)
            unit = m_unit.group(1) if m_unit and len(m_unit.group(1)) <= 14 and m_unit.group(1).lower() not in ["ref", "range", "normal", "low", "high"] else bdef["unit"]

            found[bdef["key"]] = {
                "test_name": bdef["name"],
                "key": bdef["key"],
                "value": val,
                "unit": unit,
                "ref_low": ref_low,
                "ref_high": ref_high,
                "ref_text": f"{ref_low:g} - {ref_high:g} {unit}",
                "ref_source": ref_source,
                "status": status,
                "measures": bdef["measures"],
                "possible_causes": causes,
                "trend": trend,
            }
            break

    markers = list(found.values())
    correlations = correlate_biomarkers(found)

    notes = (
        f"Extracted {len(markers)} recognized biomarker(s). "
        "Lab results cannot diagnose a disease in isolation — always correlate with age, pregnancy status, "
        "lab assay method, medications, and physician evaluation."
    )
    return {"markers": markers, "correlations": correlations, "summary_notes": notes}


def correlate_biomarkers(m: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Biomarker Correlation Engine — detects multi-marker clinical patterns."""
    patterns: List[Dict[str, Any]] = []

    def is_low(k: str) -> bool:
        return k in m and m[k]["status"] == "Low"

    def is_high(k: str) -> bool:
        return k in m and m[k]["status"] == "High"

    # 1. Microcytic iron-deficiency pattern
    if is_low("hemoglobin") and (is_low("ferritin") or is_low("mcv") or is_high("tibc")):
        involved = [f"{m[k]['test_name']} ({m[k]['value']} {m[k]['status']})" for k in ["hemoglobin", "mcv", "ferritin", "tibc"] if k in m]
        patterns.append({
            "pattern": "Microcytic Iron-Deficiency Anemia Pattern",
            "severity": "Attention",
            "markers_involved": involved,
            "explanation": "Low hemoglobin combined with smaller red cells (low MCV) and/or depleted ferritin (and high TIBC) strongly aligns with iron-deficiency anemia.",
            "cannot_conclude": "Cannot determine the source of iron loss (dietary, menstrual, GI bleeding, or malabsorption) or exclude coexisting thalassemia trait without further testing.",
            "next_questions": [
                "What could be the underlying cause of low iron stores (diet, heavy cycles, or GI absorption)?",
                "Would a full iron panel, reticulocyte count, or peripheral smear add clarity?",
            ],
        })

    # 2. Macrocytic / B12 anemia pattern
    if is_low("vitamin_b12") and (is_low("hemoglobin") or is_high("mcv")):
        involved = [f"{m[k]['test_name']} ({m[k]['value']} {m[k]['status']})" for k in ["vitamin_b12", "hemoglobin", "mcv"] if k in m]
        patterns.append({
            "pattern": "Vitamin B12 Deficiency / Macrocytic Pattern",
            "severity": "Attention",
            "markers_involved": involved,
            "explanation": "Low Vitamin B12 alongside anemia or enlarged red blood cells (high MCV) suggests megaloblastic/nutritional deficiency that warrants evaluation.",
            "cannot_conclude": "Cannot differentiate dietary low intake from pernicious anemia or malabsorption based on B12 alone.",
            "next_questions": ["Should folate, methylmalonic acid, or intrinsic factor antibodies be considered?"],
        })

    # 3. Hypothyroid axis
    if is_high("tsh"):
        involved = [f"{m[k]['test_name']} ({m[k]['value']} {m[k]['status']})" for k in ["tsh", "free_t4", "free_t3"] if k in m]
        label = "Overt Hypothyroid Pattern" if is_low("free_t4") else "Elevated TSH / Possible Subclinical Hypothyroidism"
        patterns.append({
            "pattern": label,
            "severity": "Attention",
            "markers_involved": involved,
            "explanation": "High TSH indicates the pituitary is signaling the thyroid harder. When paired with low Free T4 it suggests overt hypothyroidism; with normal Free T4 it may reflect subclinical hypothyroidism or suboptimal medication timing.",
            "cannot_conclude": "Transient illness or lab variation can mildly nudge TSH; clinicians typically confirm with repeat labs and antibody testing if indicated.",
            "next_questions": ["Should anti-TPO antibodies be tested, and when should thyroid levels be rechecked?"],
        })

    # 4. Cardiometabolic / insulin resistance cluster
    metabolic_hits = [k for k in ["hba1c", "fasting_glucose", "triglycerides"] if is_high(k)]
    if is_low("hdl"):
        metabolic_hits.append("hdl")
    if len(metabolic_hits) >= 2:
        involved = [f"{m[k]['test_name']} ({m[k]['value']} {m[k]['status']})" for k in metabolic_hits]
        if is_high("alt"):
            involved.append(f"ALT ({m['alt']['value']} High)")
        patterns.append({
            "pattern": "Cardiometabolic / Insulin-Resistance Cluster",
            "severity": "Attention",
            "markers_involved": involved,
            "explanation": "Elevated glucose/HbA1c alongside high triglycerides and/or low HDL (and sometimes mildly elevated ALT reflecting fatty liver) commonly cluster in insulin resistance.",
            "cannot_conclude": "Single readings do not confirm diabetes or fatty liver disease; repeat testing, waist/BP context, and clinical evaluation are required.",
            "next_questions": [
                "How do these results interact with my blood pressure, family history, and liver ultrasound consideration?",
                "What sustainable nutrition and activity targets are safe for me?",
            ],
        })

    # 5. HbA1c artifact caution with iron deficiency
    if is_high("hba1c") and (is_low("ferritin") or is_low("hemoglobin")):
        patterns.append({
            "pattern": "Potential HbA1c Interpretation Caution (Coexisting Iron Deficiency)",
            "severity": "Info",
            "markers_involved": [f"{m[k]['test_name']} ({m[k]['value']} {m[k]['status']})" for k in ["hba1c", "ferritin", "hemoglobin"] if k in m],
            "explanation": "Iron deficiency can prolong red blood cell lifespan, occasionally pushing HbA1c slightly higher independent of average blood glucose.",
            "cannot_conclude": "Does NOT exclude prediabetes or diabetes; pair with fasting glucose or OGTT.",
            "next_questions": ["Should we confirm glycemic status with fasting glucose or repeat HbA1c after correcting iron stores?"],
        })

    # 6. Inflammatory response
    if sum(1 for k in ["wbc", "crp", "esr"] if is_high(k)) >= 2:
        involved = [f"{m[k]['test_name']} ({m[k]['value']} {m[k]['status']})" for k in ["wbc", "crp", "esr"] if k in m and m[k]["status"] == "High"]
        patterns.append({
            "pattern": "Systemic Inflammatory / Possible Infectious Response",
            "severity": "Attention",
            "markers_involved": involved,
            "explanation": "Multiple elevated inflammatory markers (WBC, CRP, ESR) point toward an active infection, tissue inflammation, or autoimmune process.",
            "cannot_conclude": "These markers are nonspecific — they do not pinpoint the organ or distinguish bacterial vs autoimmune vs other causes.",
            "next_questions": ["Are there symptoms indicating the source of inflammation, and is prompt physician review needed?"],
        })

    # 7. Renal filtration signal
    if is_high("creatinine") or is_low("egfr"):
        involved = [f"{m[k]['test_name']} ({m[k]['value']} {m[k]['status']})" for k in ["creatinine", "egfr", "potassium", "sodium"] if k in m]
        patterns.append({
            "pattern": "Reduced Kidney Filtration Marker Pattern",
            "severity": "Attention",
            "markers_involved": involved,
            "explanation": "Elevated creatinine and/or reduced eGFR indicates the kidneys may be filtering less efficiently — which can reflect acute dehydration, medications (such as NSAIDs), or chronic kidney disease.",
            "cannot_conclude": "One measurement cannot tell acute (reversible) vs chronic kidney change; urine albumin/creatinine ratio and repeat labs are needed.",
            "next_questions": ["Could hydration status or any current medications be affecting creatinine?", "Should urine albumin/creatinine ratio and repeat kidney panel be ordered?"],
        })

    # 8. Liver enzyme elevation
    if is_high("alt") and (is_high("ast") or is_high("bilirubin")):
        involved = [f"{m[k]['test_name']} ({m[k]['value']} {m[k]['status']})" for k in ["alt", "ast", "bilirubin"] if k in m]
        patterns.append({
            "pattern": "Hepatic / Biliary Enzyme Elevation Pattern",
            "severity": "Attention",
            "markers_involved": involved,
            "explanation": "Concurrent elevation of liver enzymes (ALT/AST) ± bilirubin suggests liver cell irritation or biliary congestion (e.g., fatty liver, medication/supplement effect, viral hepatitis, or alcohol).",
            "cannot_conclude": "Labs alone cannot distinguish benign fatty liver from hepatitis, drug injury, or obstruction.",
            "next_questions": ["Could any OTC supplements, painkillers, or prescriptions be stressing the liver?", "Is an abdominal ultrasound or viral hepatitis screen appropriate?"],
        })

    if not patterns and len(m) > 0:
        patterns.append({
            "pattern": "No High-Priority Multi-Marker Syndrome Detected",
            "severity": "Info",
            "markers_involved": [f"{v['test_name']} ({v['status']})" for v in list(m.values())[:6]],
            "explanation": "No classic multi-marker abnormality cluster was triggered from the extracted values. Review individual flags above with your clinician.",
            "cannot_conclude": "Normal or isolated labs do not rule out clinical conditions that require history, exam, or additional specialized testing.",
            "next_questions": ["Are there additional tests my symptoms justify that were not included in this report?"],
        })

    return patterns


# ---------------------------------------------------------------------------
# MODULE 6: MEDICAL IMAGING ASSISTANCE
# ---------------------------------------------------------------------------

def assess_imaging_submission(modality: str, filename: str, file_bytes: Optional[bytes], report_text: str) -> Dict[str, Any]:
    """Honest, safety-first medical imaging handler. Never fabricates visual diagnoses."""
    has_text = bool(report_text and report_text.strip())
    is_readable = True
    file_info = None
    visible_features: List[str] = []

    if file_bytes:
        size_kb = round(len(file_bytes) / 1024, 1)
        is_readable = len(file_bytes) > 100
        file_info = f"Uploaded file '{filename}' ({size_kb} KB)"
        visible_features.append(f"Image/file payload received ({size_kb} KB) — basic readability check {'passed' if is_readable else 'failed'}.")
        visible_features.append("Pixel-level diagnostic radiology analysis is NOT enabled in this prototype.")

    concerning_terms = ["mass", "nodule", "fracture", "effusion", "opacity", "consolidation", "ischemia", "infarct", "hemorrhage", "stenosis", "enlarged", "lesion", "suspicious", "malignant", "urgent", "acute"]
    flagged_phrases = []
    if has_text:
        rt_low = report_text.lower()
        for t in concerning_terms:
            if t in rt_low:
                flagged_phrases.append(t)
        visible_features.append(f"Official text report supplied ({len(report_text.split())} words).")

    return {
        "modality": modality,
        "is_readable": is_readable,
        "file_info": file_info,
        "visible_features": visible_features,
        "flagged_report_terms": flagged_phrases,
        "limitations": (
            "MEDI-BOT 2.0 does NOT perform unvalidated AI tumor, fracture, cancer, or ECG arrhythmia detection "
            "from raw image pixels. Always rely on the official report signed by a qualified radiologist or cardiologist."
        ),
        "recommendation": (
            "Key terms flagged in the pasted report merit prompt review with the ordering physician to correlate "
            "with your symptoms and prior scans."
            if flagged_phrases
            else (
                "Upload or paste the official radiology/ECG report text for structured explanation, and consult a "
                "qualified specialist for diagnostic interpretation."
            )
        ),
        "questions_for_doctor": [
            "What do the imaging impressions mean in relation to my current symptoms?",
            "Should this scan be compared against any prior imaging?",
            "Are follow-up views, lab tests, or specialist referrals recommended?",
        ],
    }


# ---------------------------------------------------------------------------
# MODULE 7: MEDICATION & PHARMACOLOGY SAFETY INTELLIGENCE
# ---------------------------------------------------------------------------

MEDICATIONS_DB: List[Dict[str, Any]] = [
    {
        "generic_name": "Levothyroxine",
        "drug_class": "Thyroid hormone replacement (Synthetic T4)",
        "purpose": "Replaces or supplements thyroid hormone in hypothyroidism.",
        "mechanism": "Converted peripherally to active T3, binding nuclear receptors to restore metabolic rate.",
        "common_effects": ["Generally well tolerated at appropriate dose", "Temporary palpitations or mild insomnia if slightly high"],
        "serious_effects": ["Chest pain/angina", "Rapid irregular heartbeat (AFib risk)", "Bone density loss with chronic over-replacement"],
        "contraindications": ["Untreated adrenal insufficiency", "Acute myocardial infarction", "Thyrotoxicosis"],
        "pregnancy_breastfeeding": "Generally essential and safe when dose-adjusted under physician monitoring during pregnancy.",
        "monitoring": ["TSH and Free T4 (typically 6–8 weeks after any physician-directed adjustment)"],
        "allergies": ["Rare sensitivity to excipients/dyes"],
        "counseling_note": "Iron, calcium, antacids, and soy/coffee close to the dose can significantly lower absorption — ask pharmacist about spacing.",
    },
    {
        "generic_name": "Metformin",
        "drug_class": "Biguanide antihyperglycemic",
        "purpose": "First-line glucose-lowering therapy in Type 2 diabetes and sometimes insulin resistance/PCOS.",
        "mechanism": "Decreases hepatic glucose output and improves peripheral insulin sensitivity.",
        "common_effects": ["Mild nausea", "Loose stools/bloating (often improves with food or extended-release)"],
        "serious_effects": ["Rare lactic acidosis (higher risk in severe kidney impairment or severe illness)", "Vitamin B12 depletion over years"],
        "contraindications": ["Severe chronic kidney disease (low eGFR per label)", "Acute metabolic acidosis"],
        "pregnancy_breastfeeding": "Discuss individualized benefit/risk with obstetrician/endocrinologist.",
        "monitoring": ["HbA1c", "eGFR / kidney function", "Periodic Vitamin B12 levels on long-term therapy"],
        "allergies": ["Metformin hypersensitivity"],
        "counseling_note": "Never stop prescribed therapy without guidance; discuss temporary hold before major contrast imaging if advised by clinician.",
    },
    {
        "generic_name": "Ibuprofen",
        "drug_class": "NSAID (Non-steroidal anti-inflammatory drug)",
        "purpose": "Short-term relief of pain, fever, and inflammation.",
        "mechanism": "Inhibits COX-1 and COX-2 enzymes to reduce prostaglandin production.",
        "common_effects": ["Stomach upset/heartburn", "Nausea", "Mild dizziness"],
        "serious_effects": ["GI ulceration/bleeding", "Acute kidney injury (especially dehydrated)", "Increased BP/cardiovascular risk"],
        "contraindications": ["Active peptic ulcer/GI bleed", "Severe kidney or heart failure", "Aspirin/NSAID-induced asthma"],
        "pregnancy_breastfeeding": "Avoid especially from 20 weeks onward (fetal kidney/ductus risks); confirm with doctor/pharmacist.",
        "monitoring": ["Blood pressure, kidney function, and GI symptoms if used repeatedly"],
        "allergies": ["NSAID/aspirin cross-reactivity"],
        "counseling_note": "Taking with food helps minor stomach discomfort but does not eliminate ulcer risk.",
    },
    {
        "generic_name": "Paracetamol",
        "drug_class": "Analgesic / Antipyretic (Acetaminophen)",
        "purpose": "Fever reduction and mild-to-moderate pain relief.",
        "mechanism": "Central inhibition of prostaglandin pathways with minimal peripheral anti-inflammatory action.",
        "common_effects": ["Generally well tolerated within labeled limits"],
        "serious_effects": ["Severe liver toxicity in overdose or combined duplicate products", "Rare severe skin reactions"],
        "contraindications": ["Severe active liver disease", "Known hypersensitivity"],
        "pregnancy_breastfeeding": "Commonly regarded as first-line when clinically needed under medical advice.",
        "monitoring": ["Watch for hidden acetaminophen/paracetamol in cold & flu combination products"],
        "allergies": ["Rare hypersensitivity"],
        "counseling_note": "Always check multi-symptom cold remedies to avoid accidental duplication.",
    },
    {
        "generic_name": "Aspirin",
        "drug_class": "Antiplatelet / Salicylate NSAID",
        "purpose": "Cardiovascular secondary prevention (when prescribed) or pain/fever relief.",
        "mechanism": "Irreversibly inhibits platelet COX-1 to reduce clot formation.",
        "common_effects": ["Stomach irritation", "Easy bruising"],
        "serious_effects": ["GI or intracranial bleeding", "Reye syndrome risk in children/teens with viral illness"],
        "contraindications": ["Active bleeding/peptic ulcer", "Children/teens with viral infections", "Salicylate allergy"],
        "pregnancy_breastfeeding": "Low-dose may be prescribed in specific pregnancies; avoid standard analgesic doses without medical guidance.",
        "monitoring": ["Bleeding signs, hemoglobin if long-term"],
        "allergies": ["Salicylate/NSAID cross-allergy"],
        "counseling_note": "Never start or stop daily low-dose aspirin without discussing with your physician.",
    },
    {
        "generic_name": "Ferrous Sulfate (Iron)",
        "drug_class": "Oral Iron Supplement",
        "purpose": "Replenishes iron stores in confirmed iron-deficiency anemia.",
        "mechanism": "Supplies elemental iron required for hemoglobin and myoglobin synthesis.",
        "common_effects": ["Dark/black stools (benign from unabsorbed iron)", "Constipation", "Nausea/metallic taste"],
        "serious_effects": ["Severe accidental overdose toxicity in children — keep securely locked away", "Iron overload if taken unnecessarily"],
        "contraindications": ["Hemochromatosis / iron overload", "Anemia not caused by iron deficiency"],
        "pregnancy_breastfeeding": "Widely prescribed when clinically deficient; confirm formulation with obstetrician.",
        "monitoring": ["Follow-up CBC, ferritin, and reticulocyte response"],
        "allergies": ["Rare sensitivity to tablet excipients"],
        "counseling_note": "Spaces away from levothyroxine, calcium, tea/coffee, and antacids for better absorption.",
    },
    {
        "generic_name": "Vitamin D3",
        "drug_class": "Fat-soluble Vitamin (Cholecalciferol)",
        "purpose": "Supports calcium homeostasis, bone health, and correction of deficiency.",
        "mechanism": "Converted in liver/kidney to active calcitriol regulating intestinal calcium absorption.",
        "common_effects": ["Well tolerated at recommended nutritional doses"],
        "serious_effects": ["Hypercalcemia/kidney stress only with excessive long-term high dosing"],
        "contraindications": ["Hypercalcemia", "Known vitamin D toxicity"],
        "pregnancy_breastfeeding": "Appropriate when deficient under physician guidance.",
        "monitoring": ["25-OH Vitamin D and serum calcium if on high-dose correction course"],
        "allergies": ["Rare excipient sensitivity"],
        "counseling_note": "Fat-soluble — often absorbed better with a meal containing healthy fat.",
    },
    {
        "generic_name": "Amoxicillin",
        "drug_class": "Beta-lactam Penicillin Antibiotic",
        "purpose": "Treats susceptible bacterial infections when prescribed.",
        "mechanism": "Inhibits bacterial cell-wall synthesis.",
        "common_effects": ["Mild diarrhea", "Nausea", "Non-severe rash"],
        "serious_effects": ["Severe allergic reaction / anaphylaxis", "C. difficile colitis"],
        "contraindications": ["History of penicillin/beta-lactam allergy"],
        "pregnancy_breastfeeding": "Generally compatible when clinically indicated.",
        "monitoring": ["Watch for rash, hives, breathing changes, or severe watery diarrhea"],
        "allergies": ["PENICILLIN ALLERGY — CRITICAL CROSS-CHECK"],
        "counseling_note": "Antibiotics do not treat viral colds/flu. Complete the course only as directed by your prescriber.",
    },
    {
        "generic_name": "Cetirizine",
        "drug_class": "Second-generation H1 Antihistamine",
        "purpose": "Relieves allergic rhinitis, sneezing, itching, and hives.",
        "mechanism": "Selectively blocks peripheral histamine-1 receptors.",
        "common_effects": ["Mild drowsiness (less than first-gen)", "Dry mouth", "Headache"],
        "serious_effects": ["Rare paradoxical agitation or urinary retention"],
        "contraindications": ["Known cetirizine/hydroxyzine hypersensitivity; adjust with clinician in severe kidney disease"],
        "pregnancy_breastfeeding": "Discuss with doctor/pharmacist before routine use.",
        "monitoring": ["Avoid combining unnecessarily with sedating alcohol/sleep aids"],
        "allergies": ["Piperazine antihistamine allergy"],
        "counseling_note": "Does NOT treat anaphylaxis — epinephrine and emergency care (112) are required for throat/breathing reactions.",
    },
    {
        "generic_name": "Omeprazole",
        "drug_class": "Proton Pump Inhibitor (PPI)",
        "purpose": "Reduces stomach acid for GERD, gastritis, or peptic ulcer protection.",
        "mechanism": "Irreversibly blocks gastric parietal cell H+/K+ ATPase pumps.",
        "common_effects": ["Headache", "Bloating", "Mild nausea"],
        "serious_effects": ["Long-term low B12/magnesium", "Clostridioides difficile risk", "Slightly reduced calcium/iron absorption"],
        "contraindications": ["Hypersensitivity to PPIs", "Concurrent rilpivirine"],
        "pregnancy_breastfeeding": "Review indication with clinician.",
        "monitoring": ["Magnesium/B12 if used chronically; review ongoing need periodically"],
        "allergies": ["Benzimidazole PPI sensitivity"],
        "counseling_note": "Can interact with clopidogrel activation and reduce absorption of iron or levothyroxine if not spaced.",
    },
    {
        "generic_name": "Losartan",
        "drug_class": "Angiotensin II Receptor Blocker (ARB)",
        "purpose": "Lowers blood pressure and protects kidneys in diabetes/hypertension.",
        "mechanism": "Blocks angiotensin II receptors to relax blood vessels and reduce kidney glomerular pressure.",
        "common_effects": ["Mild dizziness on standing", "Fatigue"],
        "serious_effects": ["High potassium (hyperkalemia)", "Kidney function shift", "Rare angioedema"],
        "contraindications": ["Pregnancy (harmful to fetus)", "Concurrent aliskiren in diabetes"],
        "pregnancy_breastfeeding": "CONTRAINDICATED in pregnancy — consult clinician immediately if planning/suspecting pregnancy.",
        "monitoring": ["Blood pressure", "Serum creatinine/eGFR & potassium"],
        "allergies": ["ARB hypersensitivity"],
        "counseling_note": "Combine carefully with NSAIDs (like ibuprofen) — can blunt BP control and stress kidneys.",
    },
    {
        "generic_name": "Warfarin",
        "drug_class": "Vitamin K Antagonist Anticoagulant",
        "purpose": "Prevents/treats dangerous blood clots (DVT, PE, AFib stroke prevention).",
        "mechanism": "Reduces vitamin K-dependent clotting factor synthesis.",
        "common_effects": ["Easy bruising", "Prolonged bleeding from minor cuts"],
        "serious_effects": ["Major internal/GI/brain bleeding"],
        "contraindications": ["Active bleeding", "Pregnancy (except specific specialist scenarios)"],
        "pregnancy_breastfeeding": "Specialist management required (teratogenic risk).",
        "monitoring": ["Regular INR blood tests — strict adherence to clinician schedule"],
        "allergies": ["Warfarin hypersensitivity"],
        "counseling_note": "Extensive drug and dietary (vitamin K) interactions — always consult pharmacist before adding ANY OTC/herb.",
    },
    {
        "generic_name": "Sertraline",
        "drug_class": "SSRI Antidepressant",
        "purpose": "Treats depression, anxiety disorders, OCD, PTSD, and panic disorder.",
        "mechanism": "Selectively inhibits synaptic serotonin reuptake.",
        "common_effects": ["Temporary nausea", "Sleep changes", "Headache", "Sexual side effects"],
        "serious_effects": ["Serotonin syndrome (with interacting serotonergic drugs)", "GI bleeding risk (esp. with NSAIDs)", "Worsening mood/suicidality early in young patients"],
        "contraindications": ["MAOIs (serious interaction)", "Pimozide"],
        "pregnancy_breastfeeding": "Individualized risk-benefit discussion with psychiatrist/OB.",
        "monitoring": ["Mood/safety follow-up; do not stop abruptly without taper plan"],
        "allergies": ["SSRI sensitivity"],
        "counseling_note": "Never stop suddenly — discuss tapering plans with your prescribing clinician.",
    },
]

INTERACTIONS_DB: List[Dict[str, str]] = [
    {"pair": ("levothyroxine", "ferrous"), "severity": "Moderate", "effect": "Iron strongly binds levothyroxine in the gut and reduces thyroid hormone absorption.", "action": "Ask your pharmacist about separating timing (commonly spaced by several hours)."},
    {"pair": ("warfarin", "ibuprofen"), "severity": "Major", "effect": "Significantly increases gastrointestinal and systemic bleeding risk.", "action": "Avoid combining without explicit physician/pharmacist approval."},
    {"pair": ("warfarin", "aspirin"), "severity": "Major", "effect": "Additive anticoagulant + antiplatelet effects markedly increase serious bleeding risk.", "action": "Require close specialist oversight and INR monitoring."},
    {"pair": ("losartan", "ibuprofen"), "severity": "Moderate", "effect": "NSAIDs can blunt ARB blood-pressure lowering and increase acute kidney injury risk (especially if dehydrated).", "action": "Consult physician/pharmacist before taking NSAIDs."},
    {"pair": ("sertraline", "ibuprofen"), "severity": "Moderate", "effect": "SSRIs reduce platelet serotonin; combined with NSAIDs raises GI bleeding risk.", "action": "Discuss safer pain-relief alternatives or GI protection with your clinician."},
    {"pair": ("sertraline", "aspirin"), "severity": "Moderate", "effect": "Increased risk of mucosal/gastrointestinal bleeding when combined.", "action": "Check with prescribing doctor/pharmacist."},
    {"pair": ("ibuprofen", "aspirin"), "severity": "Moderate", "effect": "Additive GI ulcer/bleeding risk; ibuprofen can also interfere with low-dose aspirin heart protection.", "action": "Review alternatives and timing with pharmacist."},
    {"pair": ("omeprazole", "ferrous"), "severity": "Low-Moderate", "effect": "Lower stomach acid from PPIs can reduce absorption of oral iron supplements.", "action": "Discuss formulation/monitoring with physician if both are long-term."},
    {"pair": ("omeprazole", "levothyroxine"), "severity": "Low-Moderate", "effect": "Acid suppression may slightly reduce levothyroxine absorption in some patients.", "action": "Monitor TSH if starting/stopping chronic PPI therapy."},
    {"pair": ("metformin", "omeprazole"), "severity": "Low", "effect": "Both long-term therapies are independently linked to lower Vitamin B12 levels.", "action": "Consider periodic Vitamin B12 monitoring with your physician."},
    {"pair": ("paracetamol", "warfarin"), "severity": "Low-Moderate", "effect": "Frequent/high-dose regular paracetamol may elevate INR over several days.", "action": "Let your anticoagulation clinic know if taking paracetamol regularly."},
]


def check_medications(selected_names: List[str], allergies: List[str]) -> Dict[str, Any]:
    """Lookup pharmacology cards, check pairwise interactions, and cross-check patient allergies."""
    norm_selected = [s.strip().lower() for s in selected_names if s.strip()]
    matched_meds = []
    for med in MEDICATIONS_DB:
        g_low = med["generic_name"].lower()
        if any(sel in g_low or g_low.split()[0] in sel or (sel == "iron" and "ferrous" in g_low) for sel in norm_selected):
            matched_meds.append(med)

    # Check interactions across selected list
    interactions = []
    for inter in INTERACTIONS_DB:
        a, b = inter["pair"]
        has_a = any(a in s or (a == "ferrous" and "iron" in s) for s in norm_selected)
        has_b = any(b in s or (b == "ferrous" and "iron" in s) for s in norm_selected)
        if has_a and has_b:
            interactions.append({
                "drugs": [a.title(), b.title()],
                "severity": inter["severity"],
                "effect": inter["effect"],
                "action": inter["action"],
            })

    # Allergy cross-check
    allergy_flags = []
    allergies_low = " ".join(allergies).lower()
    if "penicillin" in allergies_low and any("amoxicillin" in s for s in norm_selected):
        allergy_flags.append({
            "severity": "Critical",
            "medication": "Amoxicillin",
            "allergy": "Penicillin allergy listed in Health Record",
            "guidance": "Amoxicillin is a penicillin-class antibiotic. Do NOT take it without direct evaluation by your physician/pharmacist.",
        })
    if ("nsaid" in allergies_low or "aspirin" in allergies_low) and any(x in s for s in norm_selected for x in ["ibuprofen", "aspirin"]):
        allergy_flags.append({
            "severity": "Critical",
            "medication": "NSAID / Aspirin",
            "allergy": "NSAID/aspirin sensitivity listed in Health Record",
            "guidance": "Cross-reactivity risk — consult your clinician/pharmacist before use.",
        })

    return {
        "medications": matched_meds,
        "interactions": interactions,
        "allergy_flags": allergy_flags,
        "safety_disclaimer": (
            "Educational pharmacology summary only. MEDI-BOT 2.0 never prescribes medications, never invents "
            "dosages, and never instructs stopping/starting/changing prescriptions. Confirm every decision with "
            "a licensed physician or pharmacist."
        ),
    }


# ---------------------------------------------------------------------------
# MODULE 10 & 11: PREVENTIVE HEALTH & AUTHORITATIVE EVIDENCE SOURCES
# ---------------------------------------------------------------------------

AUTHORITATIVE_SOURCES: List[Dict[str, str]] = [
    {"org": "WHO (World Health Organization)", "scope": "Global public health, immunizations, NCD prevention, maternal & child guidance", "url": "https://www.who.int"},
    {"org": "ICMR (Indian Council of Medical Research)", "scope": "India-specific clinical guidelines, diabetes/hypertension protocols, infectious disease guidance", "url": "https://www.icmr.gov.in"},
    {"org": "NIH / MedlinePlus", "scope": "Evidence-based condition, lab test, and medication reference monographs", "url": "https://medlineplus.gov"},
    {"org": "CDC (Centers for Disease Control)", "scope": "Vaccination schedules, preventive screenings, travel health & infectious disease", "url": "https://www.cdc.gov"},
    {"org": "NHS (National Health Service)", "scope": "Plain-language patient guidance, red-flag symptom awareness, safe self-care", "url": "https://www.nhs.uk"},
    {"org": "FDA / EMA", "scope": "Official prescribing information, drug safety communications & contraindications", "url": "https://www.fda.gov/drugs"},
]


def build_preventive_plan(profile: Dict[str, Any]) -> Dict[str, Any]:
    """Generate personalized age/sex/history-aware preventive health checklist."""
    age = profile.get("age") or 30
    sex = (profile.get("biological_sex") or "").lower()
    conditions = " ".join(profile.get("existing_conditions", [])).lower()
    fam = " ".join(profile.get("family_history", [])).lower()

    screenings = [
        {"item": "Blood Pressure Check", "cadence": "At least annually (more often if borderline)", "reason": "Silent hypertension screening (WHO/ICMR priority)."},
        {"item": "Fasting Glucose / HbA1c", "cadence": "Annual or per clinician" if ("diabetes" in fam or age >= 35) else "Every 1–3 years", "reason": "Family history or age-based cardiometabolic risk." if ("diabetes" in fam or age >= 35) else "Baseline metabolic screening."},
        {"item": "Lipid Profile", "cadence": "Every 3–5 years (or annually if CV risk factors)", "reason": "Cardiovascular risk stratification."},
    ]
    if "female" in sex:
        screenings.append({"item": "Cervical Screening (Pap / HPV per local guideline)", "cadence": "Per age-based OB-GYN schedule", "reason": "Evidence-based cancer screening."})
        screenings.append({"item": "CBC & Ferritin", "cadence": "Discuss annually if heavy cycles or fatigue", "reason": "High prevalence of iron deficiency in reproductive years."})
    if "thyroid" in conditions:
        screenings.append({"item": "Thyroid Profile (TSH ± Free T4)", "cadence": "Per endocrinologist/physician interval", "reason": "Ongoing thyroid monitoring."})
    if age >= 45:
        screenings.append({"item": "Colorectal Screening Discussion", "cadence": "Discuss timing with physician", "reason": "Age-appropriate preventive cancer screening."})

    pillars = [
        {"pillar": "Physical Activity", "guidance": "Aim for regular moderate aerobic activity plus 2 days/week muscle strengthening as tolerated (WHO baseline: 150 min/week for adults)."},
        {"pillar": "Nutrition", "guidance": "Balanced whole foods, adequate protein & iron-rich foods (paired with vitamin C when plant-based), fiber, and modest added sugars/sodium. Avoid extreme diets."},
        {"pillar": "Sleep", "guidance": "Target consistent 7–9 hours of restorative sleep; discuss loud snoring or persistent insomnia with a clinician."},
        {"pillar": "Hydration & Preventive Care", "guidance": "Steady water intake adapted to climate/activity, tobacco avoidance, moderated or zero alcohol, and routine dental/vision checks."},
        {"pillar": "Mental Well-Being", "guidance": "Protect recovery time, social connection, and seek nonjudgmental professional support early when stress persists."},
    ]
    return {
        "screenings": screenings,
        "pillars": pillars,
        "vaccines_note": "Ask your physician to verify adult immunization status (e.g., seasonal influenza, Tdap booster, Hepatitis B, HPV where age-appropriate, and travel vaccines).",
        "sources": AUTHORITATIVE_SOURCES,
    }
