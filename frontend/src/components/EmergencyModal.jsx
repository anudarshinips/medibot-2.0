import React from 'react';
import { PhoneCall, AlertTriangle, X, ShieldAlert, HeartPulse } from 'lucide-react';

export function EmergencyModal({ open, onClose }) {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4 backdrop-blur-xs">
      <div className="w-full max-w-lg overflow-hidden rounded-2xl border border-red-200 bg-white shadow-2xl">
        <div className="flex items-center justify-between bg-red-600 px-5 py-4 text-white">
          <div className="flex items-center gap-2.5">
            <AlertTriangle className="h-5 w-5" />
            <h2 className="text-base font-semibold">Emergency Medical Warning & Helplines</h2>
          </div>
          <button onClick={onClose} className="rounded-lg p-1 hover:bg-red-700" aria-label="Close">
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="space-y-4 p-5 text-sm text-slate-700">
          <div className="flex items-center justify-between rounded-xl border border-red-200 bg-red-50 p-4">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-red-700">India Emergency Services</p>
              <p className="text-2xl font-bold text-red-700">Dial 112</p>
              <p className="text-xs text-red-600">Ambulance · Medical · Fire · Police (24/7 national number)</p>
            </div>
            <PhoneCall className="h-8 w-8 text-red-600" />
          </div>

          <div className="rounded-xl border border-teal-200 bg-teal-50/70 p-3.5">
            <p className="text-xs font-semibold text-teal-800">Mental Health Crisis Support (India, 24/7 Free)</p>
            <p className="mt-1 text-xs text-teal-900">
              <strong>Tele-MANAS:</strong> 14416 or 1-800-891-4416 &nbsp;·&nbsp; <strong>Kiran:</strong> 1800-599-0019
            </p>
            <p className="mt-1 text-[11px] text-teal-700">Outside India: contact your local emergency number (e.g., 911 US/Canada, 999 UK, 000 Australia) or crisis line (e.g., 988).</p>
          </div>

          <div>
            <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">Seek Immediate Care For:</p>
            <ul className="grid grid-cols-1 gap-1.5 text-xs text-slate-700 sm:grid-cols-2">
              {[
                'Chest pain, pressure, or tightness',
                'Severe difficulty breathing or blue lips',
                'Sudden face droop, weakness, or slurred speech',
                'Severe allergic reaction / throat swelling',
                'Unconsciousness or new seizures',
                'Severe uncontrolled bleeding',
                'Sudden severe abdominal pain',
                'Suspected poisoning or overdose',
                'Sudden severe confusion',
                'Thoughts of suicide or self-harm',
              ].map((item) => (
                <li key={item} className="flex items-start gap-1.5">
                  <HeartPulse className="mt-0.5 h-3.5 w-3.5 shrink-0 text-red-500" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </div>

          <p className="rounded-lg bg-slate-50 px-3 py-2 text-[11px] text-slate-500">
            Do not drive yourself during a suspected cardiac, stroke, or breathing emergency. Do not delay care to ask an AI follow-up questions.
          </p>
        </div>

        <div className="flex justify-end border-t border-slate-100 bg-slate-50 px-5 py-3">
          <button
            onClick={onClose}
            className="rounded-lg bg-slate-900 px-4 py-2 text-xs font-semibold text-white hover:bg-slate-800"
          >
            Understood
          </button>
        </div>
      </div>
    </div>
  );
}

export function EmergencyTakeoverCard({ emergency }) {
  if (!emergency) return null;
  return (
    <div className="rounded-2xl border-2 border-red-400 bg-red-50 p-6 shadow-sm">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="flex items-start gap-3">
          <div className="rounded-xl bg-red-600 p-2.5 text-white">
            <ShieldAlert className="h-6 w-6" />
          </div>
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-red-700">
              Module 8 — Emergency Detection Triggered
            </p>
            <h2 className="mt-0.5 text-xl font-bold text-red-900">
              Seek Immediate Emergency Medical Care
            </h2>
          </div>
        </div>
        <div className="rounded-xl border border-red-300 bg-white px-4 py-2 text-center shadow-xs">
          <div className="text-[10px] font-semibold uppercase tracking-wide text-red-600">Call Immediately</div>
          <div className="text-2xl font-extrabold text-red-700">{emergency.emergency_number}</div>
        </div>
      </div>

      <p className="mt-4 rounded-xl bg-white/80 p-3.5 text-sm font-medium text-red-900 border border-red-200">
        {emergency.banner_message}
      </p>

      <div className="mt-4 grid gap-4 md:grid-cols-2">
        <div className="rounded-xl border border-red-200 bg-white p-4">
          <h3 className="text-xs font-bold uppercase tracking-wide text-red-700">Warning Sign Category</h3>
          <ul className="mt-2 space-y-2 text-sm text-slate-800">
            {emergency.triggered_categories.map((cat, idx) => (
              <li key={cat}>
                <span className="font-semibold text-red-800">{cat}:</span>{' '}
                <span className="text-slate-700">{emergency.concerns[idx]}</span>
              </li>
            ))}
          </ul>
        </div>
        <div className="rounded-xl border border-red-200 bg-white p-4">
          <h3 className="text-xs font-bold uppercase tracking-wide text-red-700">Immediate Safety Steps</h3>
          <ol className="mt-2 list-decimal space-y-1.5 pl-4 text-sm text-slate-800">
            {emergency.immediate_steps.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ol>
        </div>
      </div>

      <p className="mt-4 text-xs text-red-800/80">
        <strong>Medical Limitation:</strong> {emergency.limitations}
      </p>
    </div>
  );
}
