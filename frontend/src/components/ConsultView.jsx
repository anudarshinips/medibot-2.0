import React, { useEffect, useState } from 'react';
import {
  CheckCircle2,
  ClipboardCheck,
  Loader2,
  Send,
  Stethoscope,
  History,
  AlertCircle,
  GitCompare,
  FileText,
} from 'lucide-react';
import { EmergencyTakeoverCard } from './EmergencyModal';
import { UrgencyBadge } from './UrgencyBadge';

export function ConsultView({
  modes,
  initialMode,
  initialComplaint,
  consultations,
  activeResult,
  onRunConsult,
  onSelectConsult,
  onNavigate,
  loading,
}) {
  const [mode, setMode] = useState(initialMode || 'general_physician');
  const [complaint, setComplaint] = useState(initialComplaint || '');
  const [onset, setOnset] = useState('');
  const [duration, setDuration] = useState('');
  const [frequency, setFrequency] = useState('');
  const [severity, setSeverity] = useState('');
  const [location, setLocation] = useState('');
  const [associated, setAssociated] = useState('');
  const [triggers, setTriggers] = useState('');
  const [exposures, setExposures] = useState('');
  const [showAudit, setShowAudit] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (initialMode) setMode(initialMode);
  }, [initialMode]);

  useEffect(() => {
    if (initialComplaint) setComplaint(initialComplaint);
  }, [initialComplaint]);

  const currentModeObj = modes.find((m) => m.id === mode) || modes[0];

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (!complaint.trim() || complaint.trim().length < 3) {
      setError('Please describe your main symptom or health concern.');
      return;
    }
    try {
      await onRunConsult({
        mode,
        complaint: complaint.trim(),
        onset,
        duration,
        frequency,
        severity,
        location,
        associated_symptoms: associated,
        triggers,
        recent_exposures: exposures,
      });
    } catch (err) {
      setError(err.message);
    }
  };

  const analysis = activeResult?.analysis;
  const sections = analysis?.sections;

  return (
    <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
      {/* Left Intake Studio */}
      <div className="space-y-4 xl:col-span-5">
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center gap-2">
            <Stethoscope className="h-5 w-5 text-teal-700" />
            <div>
              <h1 className="text-base font-bold text-slate-900">Clinical Intake & Triage Studio</h1>
              <p className="text-xs text-slate-500">Module 2, 3, 8 & 12 — Emergency red flags are screened first.</p>
            </div>
          </div>

          <div className="mt-4">
            <label className="text-xs font-semibold text-slate-700">Specialized Assistance Mode (15 modes)</label>
            <select
              value={mode}
              onChange={(e) => setMode(e.target.value)}
              className="mt-1.5 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm font-medium text-slate-900 focus:border-teal-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-teal-500/20"
            >
              {modes.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.label} ({m.group})
                </option>
              ))}
            </select>
            {currentModeObj && (
              <p className="mt-1.5 text-[11px] text-slate-500">
                {currentModeObj.description} <em>(Knowledge mode, not a licensed specialist.)</em>
              </p>
            )}
          </div>

          <form onSubmit={handleSubmit} className="mt-4 space-y-3.5">
            <div>
              <label className="text-xs font-semibold text-slate-700">Main Complaint / Symptom Description *</label>
              <textarea
                rows={3}
                value={complaint}
                onChange={(e) => setComplaint(e.target.value)}
                placeholder={currentModeObj?.prompt_placeholder || 'Describe what you are experiencing...'}
                className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50/70 p-3 text-sm text-slate-900 placeholder:text-slate-400 focus:border-teal-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-teal-500/20"
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <InputField label="Onset" value={onset} onChange={setOnset} placeholder="Sudden / Gradual" />
              <InputField label="Duration" value={duration} onChange={setDuration} placeholder="e.g., 3 weeks" />
              <InputField label="Frequency" value={frequency} onChange={setFrequency} placeholder="Daily / Intermittent" />
              <InputField label="Severity (1–10)" value={severity} onChange={setSeverity} placeholder="e.g., 5/10 moderate" />
              <InputField label="Location" value={location} onChange={setLocation} placeholder="e.g., Right temple" />
              <InputField label="Triggers / Relief" value={triggers} onChange={setTriggers} placeholder="e.g., After meals" />
            </div>

            <InputField
              label="Associated Symptoms"
              value={associated}
              onChange={setAssociated}
              placeholder="e.g., mild dizziness, light sensitivity, nausea, fever..."
            />
            <InputField
              label="Recent Infections, Travel, or Exposures"
              value={exposures}
              onChange={setExposures}
              placeholder="Optional — e.g., viral cold last week, new soap, travel"
            />

            {error && (
              <div className="flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-700">
                <AlertCircle className="h-4 w-4 shrink-0" />
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-teal-700 py-3 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:opacity-60"
            >
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
              Analyze Symptoms (Safety-First Pipeline)
            </button>
          </form>

          <p className="mt-3 text-[11px] text-slate-400">
            Patient age, sex, conditions, allergies & active medications are read automatically from your Unified Patient Record so you don’t have to repeat them.
          </p>
        </div>

        {/* Consultation History */}
        <div className="rounded-2xl border border-slate-200 bg-white p-4">
          <h2 className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
            <History className="h-3.5 w-3.5" />
            Recent Consultations ({consultations.length})
          </h2>
          <div className="mt-2.5 max-h-64 space-y-2 overflow-y-auto pr-1">
            {consultations.length === 0 ? (
              <p className="py-3 text-xs text-slate-400">No consultations yet.</p>
            ) : (
              consultations.map((c) => (
                <button
                  key={c.id}
                  onClick={() => onSelectConsult(c)}
                  className={`w-full rounded-xl border p-3 text-left transition ${
                    activeResult?.id === c.id
                      ? 'border-teal-400 bg-teal-50/50'
                      : 'border-slate-100 bg-slate-50 hover:border-slate-300'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <UrgencyBadge level={c.urgency} size="sm" />
                    <span className="text-[10px] text-slate-400">{c.created_at.slice(0, 16).replace('T', ' ')}</span>
                  </div>
                  <p className="mt-1.5 line-clamp-2 text-xs font-medium text-slate-800">{c.complaint}</p>
                </button>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Right Structured Medical Response Output */}
      <div className="space-y-4 xl:col-span-7">
        {!analysis ? (
          <div className="flex min-h-[420px] flex-col items-center justify-center rounded-2xl border border-dashed border-slate-300 bg-white p-8 text-center">
            <div className="rounded-2xl bg-teal-50 p-4 text-teal-700">
              <Stethoscope className="h-8 w-8" />
            </div>
            <h2 className="mt-4 text-base font-semibold text-slate-900">Ready for Structured Clinical Reasoning</h2>
            <p className="mt-1.5 max-w-md text-xs text-slate-500">
              Submit a symptom description on the left to generate the full 8-section MEDI-BOT 2.0 response, cross-specialty differential diagnosis, dynamic follow-up questions, urgency classification, and 10-point safety audit.
            </p>
            <div className="mt-5 flex flex-wrap justify-center gap-2 text-[11px]">
              <button
                onClick={() => {
                  setMode('hematology');
                  setComplaint('Persistent fatigue for 3 weeks with pale skin, brittle nails, and mild dizziness on standing');
                  setDuration('3 weeks');
                  setSeverity('5/10');
                  setOnset('Gradual');
                }}
                className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 font-medium text-slate-700 hover:border-teal-300 hover:text-teal-700"
              >
                Load Anemia/Thyroid Example
              </button>
              <button
                onClick={() => {
                  setMode('gastroenterology');
                  setComplaint('Burning upper stomach discomfort after spicy meals and lying down at night');
                  setDuration('10 days');
                  setSeverity('4/10');
                }}
                className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 font-medium text-slate-700 hover:border-teal-300 hover:text-teal-700"
              >
                Load Acid Reflux Example
              </button>
              <button
                onClick={() => {
                  setMode('emergency_triage');
                  setComplaint('Sudden facial drooping, slurred speech, and weakness in my right arm');
                }}
                className="rounded-full border border-red-200 bg-red-50 px-3 py-1 font-medium text-red-700 hover:bg-red-100"
              >
                Test Stroke Emergency Alert
              </button>
            </div>
          </div>
        ) : analysis.is_emergency ? (
          <div className="space-y-4">
            <EmergencyTakeoverCard emergency={analysis.emergency} />
            <SelfAuditPanel audit={analysis.self_audit} open={showAudit} onToggle={() => setShowAudit((v) => !v)} />
          </div>
        ) : (
          <div className="space-y-4">
            {/* Header & Urgency Banner */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-3">
                  <UrgencyBadge level={analysis.urgency} />
                  <div className="flex flex-wrap gap-1.5">
                    {analysis.integrated_specialties.map((sp) => (
                      <span key={sp} className="rounded-md bg-teal-50 px-2 py-0.5 text-[11px] font-medium text-teal-800 border border-teal-100">
                        {sp}
                      </span>
                    ))}
                  </div>
                </div>
                <div className="flex gap-2">
                  <button
                    onClick={() => onNavigate('differential')}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                  >
                    <GitCompare className="h-3.5 w-3.5 text-teal-700" />
                    Side-by-Side Matrix
                  </button>
                  <button
                    onClick={() => onNavigate('handoff')}
                    className="inline-flex items-center gap-1.5 rounded-lg bg-slate-900 px-2.5 py-1.5 text-xs font-semibold text-white hover:bg-slate-800"
                  >
                    <FileText className="h-3.5 w-3.5" />
                    Handoff
                  </button>
                </div>
              </div>
              <p className="mt-3 text-sm text-slate-700">{sections['6_urgency_assessment'].explanation}</p>
            </div>

            {/* 1. Understanding Your Symptoms */}
            <SectionCard num="1" title="Understanding Your Symptoms">
              <p className="text-sm font-medium text-slate-800">{sections['1_understanding_your_symptoms'].summary}</p>
              <div className="mt-3 grid grid-cols-2 gap-2 text-xs sm:grid-cols-3">
                {Object.entries(sections['1_understanding_your_symptoms'].intake_snapshot).map(([k, v]) => (
                  <div key={k} className="rounded-lg bg-slate-50 px-2.5 py-1.5">
                    <div className="text-[10px] uppercase tracking-wide text-slate-400">{k.replace('_', ' ')}</div>
                    <div className="font-medium text-slate-700">{v}</div>
                  </div>
                ))}
              </div>
              <p className="mt-2.5 text-[11px] italic text-slate-500">{sections['1_understanding_your_symptoms'].verified_vs_reported_note}</p>
            </SectionCard>

            {/* 2. Important Follow-Up Questions */}
            <SectionCard num="2" title="Important Follow-Up Questions (Unanswered)">
              <ul className="space-y-1.5 text-sm text-slate-700">
                {sections['2_follow_up_questions'].map((q) => (
                  <li key={q} className="flex items-start gap-2">
                    <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-teal-600" />
                    <span>{q}</span>
                  </li>
                ))}
              </ul>
            </SectionCard>

            {/* 3. Possible Medical Explanations */}
            <SectionCard num="3" title="Possible Medical Explanations (No Invented Probabilities)">
              <div className="space-y-4">
                <TierBlock title="A. Common Explanations" badgeCls="bg-blue-50 text-blue-700 border-blue-200" items={sections['3_possible_medical_explanations'].common} />
                <TierBlock title="B. Other Plausible Explanations" badgeCls="bg-slate-100 text-slate-700 border-slate-200" items={sections['3_possible_medical_explanations'].other_plausible} />
                <TierBlock title="C. Important Conditions That Must Not Be Missed" badgeCls="bg-red-50 text-red-700 border-red-200" items={sections['3_possible_medical_explanations'].must_not_miss} />
              </div>
            </SectionCard>

            {/* 4. Clinical Reasoning */}
            <SectionCard num="4" title="Clinical Reasoning & Cross-Specialty Integration">
              <p className="text-sm text-slate-700">{sections['4_clinical_reasoning'].overview}</p>
              <p className="mt-2 text-xs text-slate-600">{sections['4_clinical_reasoning'].multi_condition_note}</p>
              {sections['4_clinical_reasoning'].medication_caution && (
                <div className="mt-3 rounded-lg border border-amber-200 bg-amber-50/70 p-2.5 text-xs text-amber-900">
                  <strong>Medication Context:</strong> {sections['4_clinical_reasoning'].medication_caution}
                </div>
              )}
            </SectionCard>

            {/* 5. Investigations */}
            <SectionCard num="5" title="Investigations a Clinician May Consider">
              <div className="grid gap-2 sm:grid-cols-2">
                {sections['5_investigations'].map((inv) => (
                  <div key={inv.test} className="rounded-xl border border-slate-100 bg-slate-50 p-3">
                    <div className="text-xs font-semibold text-slate-900">{inv.test}</div>
                    <div className="mt-0.5 text-[11px] text-slate-600">{inv.purpose}</div>
                  </div>
                ))}
              </div>
            </SectionCard>

            {/* 6. Urgency Escalation Rules */}
            <SectionCard num="6" title={`Urgency Assessment — ${analysis.urgency}`}>
              <p className="text-sm text-slate-700">{sections['6_urgency_assessment'].explanation}</p>
              <div className="mt-2.5 rounded-xl border border-red-100 bg-red-50/50 p-3">
                <div className="text-[11px] font-semibold uppercase tracking-wide text-red-700">
                  Escalate Immediately ({sections['6_urgency_assessment'].emergency_number}) If:
                </div>
                <ul className="mt-1 space-y-1 text-xs text-red-900">
                  {sections['6_urgency_assessment'].escalate_if.map((x) => (
                    <li key={x}>• {x}</li>
                  ))}
                </ul>
              </div>
            </SectionCard>

            {/* 7. Recommended Next Steps */}
            <SectionCard num="7" title="Recommended Next Steps">
              <ol className="list-decimal space-y-1.5 pl-4 text-sm text-slate-700">
                {sections['7_recommended_next_steps'].map((s) => (
                  <li key={s}>{s}</li>
                ))}
              </ol>
            </SectionCard>

            {/* 8. Medical Limitations */}
            <SectionCard num="8" title="Medical Limitations & Transparency">
              <p className="text-xs leading-relaxed text-slate-600">{sections['8_medical_limitations']}</p>
            </SectionCard>

            {/* Module 16: 10-Point Self Audit */}
            <SelfAuditPanel audit={analysis.self_audit} open={showAudit} onToggle={() => setShowAudit((v) => !v)} />
          </div>
        )}
      </div>
    </div>
  );
}

function InputField({ label, value, onChange, placeholder }) {
  return (
    <div>
      <label className="text-xs font-medium text-slate-600">{label}</label>
      <input
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        className="mt-1 w-full rounded-lg border border-slate-200 bg-slate-50/70 px-3 py-2 text-xs text-slate-900 placeholder:text-slate-400 focus:border-teal-500 focus:bg-white focus:outline-none"
      />
    </div>
  );
}

function SectionCard({ num, title, children }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5">
      <div className="mb-3 flex items-center gap-2.5">
        <span className="flex h-6 w-6 items-center justify-center rounded-full bg-teal-50 text-xs font-bold text-teal-800 border border-teal-200">
          {num}
        </span>
        <h3 className="text-sm font-semibold text-slate-900">{title}</h3>
      </div>
      {children}
    </div>
  );
}

function TierBlock({ title, badgeCls, items }) {
  if (!items || items.length === 0) return null;
  return (
    <div>
      <span className={`inline-block rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${badgeCls}`}>{title}</span>
      <div className="mt-2 space-y-2.5">
        {items.map((item) => (
          <div key={item.name} className="rounded-xl border border-slate-200 bg-slate-50/60 p-3.5 text-xs">
            <div className="font-semibold text-slate-900">{item.name}</div>
            <p className="mt-1 text-slate-600">{item.definition}</p>
            <div className="mt-2 grid gap-2 sm:grid-cols-2">
              <div>
                <span className="font-semibold text-emerald-800">Supporting reported info:</span>
                <ul className="mt-0.5 list-disc pl-4 text-slate-600">
                  {item.supporting_user_symptoms.map((s) => <li key={s}>{s}</li>)}
                </ul>
              </div>
              <div>
                <span className="font-semibold text-amber-800">Missing / clarifying info:</span>
                <ul className="mt-0.5 list-disc pl-4 text-slate-600">
                  {item.missing_info.slice(0, 3).map((s) => <li key={s}>{s}</li>)}
                </ul>
              </div>
            </div>
            <p className="mt-2 text-[11px] text-slate-500"><strong>More / less likely:</strong> {item.more_less_likely}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

function SelfAuditPanel({ audit, open, onToggle }) {
  if (!audit) return null;
  return (
    <div className="rounded-2xl border border-slate-200 bg-slate-50/80 p-4">
      <button onClick={onToggle} className="flex w-full items-center justify-between text-left">
        <span className="flex items-center gap-2 text-xs font-semibold text-slate-800">
          <ClipboardCheck className="h-4 w-4 text-teal-700" />
          Module 16 — 10-Point Internal Safety & Self-Audit Verification
        </span>
        <span className="text-[11px] font-medium text-teal-700">{open ? 'Hide' : 'Show'}</span>
      </button>
      {open && (
        <div className="mt-3 grid gap-2 sm:grid-cols-2">
          {audit.map((a) => (
            <div key={a.id} className="flex items-start gap-2 rounded-lg border border-slate-200 bg-white px-2.5 py-2 text-[11px]">
              <CheckCircle2 className={`mt-0.5 h-3.5 w-3.5 shrink-0 ${a.passed ? 'text-emerald-600' : 'text-amber-500'}`} />
              <div>
                <div className="font-semibold text-slate-800">{a.id}. {a.check}</div>
                <div className="text-slate-500">{a.note}</div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
