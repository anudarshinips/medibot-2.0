import React, { useEffect, useState } from 'react';
import { FileText, Printer, Download, RefreshCw, AlertTriangle } from 'lucide-react';
import { api } from '../api';
import { LabStatusBadge, UrgencyBadge } from './UrgencyBadge';

export function HandoffView() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.getHandoff();
      setData(res);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const downloadMd = () => {
    if (!data?.markdown) return;
    const blob = new Blob([data.markdown], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `medibot-doctor-handoff-${new Date().toISOString().slice(0, 10)}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-5">
      <div className="no-print flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white p-5">
        <div>
          <h1 className="flex items-center gap-2 text-lg font-bold text-slate-900">
            <FileText className="h-5 w-5 text-teal-700" />
            Doctor Handoff Report
          </h1>
          <p className="text-xs text-slate-500">
            Concise, consultation-ready medical summary combining symptoms, timeline, allergies, medications, abnormal labs & questions.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={load}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-100"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} /> Refresh
          </button>
          <button
            onClick={downloadMd}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            <Download className="h-3.5 w-3.5 text-teal-700" /> Export Markdown
          </button>
          <button
            onClick={() => window.print()}
            className="inline-flex items-center gap-1.5 rounded-xl bg-teal-700 px-3.5 py-2 text-xs font-semibold text-white hover:bg-teal-800"
          >
            <Printer className="h-3.5 w-3.5" /> Print / Save PDF
          </button>
        </div>
      </div>

      {data && (
        <div className="print-full mx-auto max-w-4xl space-y-5 rounded-2xl border border-slate-200 bg-white p-7 shadow-xs">
          <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-200 pb-4">
            <div>
              <div className="text-xs font-bold uppercase tracking-wider text-teal-700">MEDI-BOT 2.0 · Patient Consultation Brief</div>
              <h2 className="mt-1 text-xl font-bold text-slate-900">Clinical Handoff Summary</h2>
              <p className="text-xs text-slate-500">Generated {data.generated_at.replace('T', ' ')} UTC · AI-prepared brief (NOT a confirmed diagnosis)</p>
            </div>
            {data.latest_consultation && <UrgencyBadge level={data.latest_consultation.urgency} />}
          </div>

          {/* Profile */}
          <section className="grid grid-cols-1 gap-4 md:grid-cols-2 text-xs">
            <div className="rounded-xl border border-slate-100 bg-slate-50 p-4 space-y-1.5">
              <h3 className="text-xs font-bold uppercase tracking-wide text-slate-500">1. Patient Background (User-Reported)</h3>
              <div><strong>Label:</strong> {data.profile.display_label}</div>
              <div><strong>Age / Biological Sex:</strong> {data.profile.age ?? '—'} yrs / {data.profile.biological_sex || 'Not set'}</div>
              <div><strong>Reproductive / Pregnancy Status:</strong> {data.profile.pregnancy_status || 'Not specified'}</div>
              <div><strong>Existing Conditions:</strong> {data.profile.existing_conditions?.join(', ') || 'None recorded'}</div>
              <div><strong>Family History:</strong> {data.profile.family_history?.join(', ') || 'None recorded'}</div>
            </div>
            <div className="rounded-xl border border-slate-100 bg-slate-50 p-4 space-y-1.5">
              <h3 className="text-xs font-bold uppercase tracking-wide text-slate-500">Allergies & Active Medications</h3>
              <div>
                <strong>Allergies:</strong>{' '}
                <span className={data.profile.allergies?.length ? 'font-semibold text-red-700' : ''}>
                  {data.profile.allergies?.join(', ') || 'None recorded'}
                </span>
              </div>
              <div><strong>Active Medications:</strong> {data.profile.current_medications?.join(', ') || 'None recorded'}</div>
              {data.medication_interactions?.length > 0 && (
                <div className="mt-2 rounded-lg border border-amber-200 bg-amber-50 p-2 text-[11px] text-amber-900">
                  <strong>Flagged Interactions:</strong>
                  <ul className="mt-0.5 list-disc pl-4">
                    {data.medication_interactions.map((i, idx) => (
                      <li key={idx}>[{i.severity}] {i.drugs.join(' + ')}: {i.effect}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </section>

          {/* Latest Symptoms */}
          <section className="space-y-2 text-xs">
            <h3 className="text-xs font-bold uppercase tracking-wide text-slate-500">2. Most Recent Symptom Summary</h3>
            {data.latest_consultation ? (
              <div className="rounded-xl border border-slate-200 p-4 space-y-1.5">
                <div className="text-sm font-semibold text-slate-900">{data.latest_consultation.complaint}</div>
                <div className="text-slate-600">
                  Mode: <strong>{data.latest_consultation.mode}</strong> · Onset: {data.latest_consultation.intake?.onset || '—'} · Duration: {data.latest_consultation.intake?.duration || '—'} · Severity: {data.latest_consultation.intake?.severity || '—'}
                </div>
              </div>
            ) : (
              <p className="text-slate-500">No symptom consultation recorded yet.</p>
            )}
          </section>

          {/* Lab Flags */}
          <section className="space-y-2 text-xs">
            <h3 className="text-xs font-bold uppercase tracking-wide text-slate-500">3. Laboratory Flags & Correlated Patterns</h3>
            {data.latest_lab ? (
              <div className="space-y-3">
                <div className="text-slate-600">
                  <strong>{data.latest_lab.title}</strong> ({data.latest_lab.report_date}) · <em>{data.latest_lab.verification_status}</em>
                </div>
                <div className="grid gap-2 sm:grid-cols-2">
                  {data.abnormal_markers.map((mk) => (
                    <div key={mk.key} className="flex items-center justify-between rounded-lg border border-slate-200 px-3 py-2">
                      <div>
                        <div className="font-semibold text-slate-900">{mk.test_name}</div>
                        <div className="text-[10px] text-slate-400">Ref: {mk.ref_text}</div>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="font-bold text-slate-900">{mk.value} {mk.unit}</span>
                        <LabStatusBadge status={mk.status} />
                      </div>
                    </div>
                  ))}
                </div>
                {data.latest_lab.correlations?.map((c, idx) => (
                  <div key={idx} className="flex items-start gap-2 rounded-lg border border-amber-200 bg-amber-50/70 p-3 text-[11px] text-amber-900">
                    <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                    <div>
                      <strong>{c.pattern}:</strong> {c.explanation}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-slate-500">No lab report analyzed yet.</p>
            )}
          </section>

          {/* Questions */}
          <section className="space-y-2 text-xs">
            <h3 className="text-xs font-bold uppercase tracking-wide text-slate-500">4. Suggested Questions for Your Physician</h3>
            <ul className="list-decimal space-y-1 pl-5 text-slate-800">
              {data.questions_for_doctor.map((q) => (
                <li key={q}>{q}</li>
              ))}
            </ul>
          </section>

          <p className="border-t border-slate-100 pt-3 text-[11px] text-slate-400">
            Disclaimer: Prepared by an AI clinical decision support prototype to organize patient-reported history and parsed reports. All diagnostic and treatment decisions belong strictly to your licensed physician.
          </p>
        </div>
      )}
    </div>
  );
}
