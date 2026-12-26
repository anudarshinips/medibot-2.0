import React, { useEffect, useState } from 'react';
import { ShieldCheck, BookOpen, ExternalLink, HeartPulse, CalendarCheck } from 'lucide-react';
import { api } from '../api';

export function PreventiveView({ profile }) {
  const [plan, setPlan] = useState(null);

  useEffect(() => {
    api.getPreventive().then(setPlan).catch(() => {});
  }, [profile]);

  if (!plan) {
    return <div className="rounded-2xl border border-slate-200 bg-white p-6 text-xs text-slate-500">Loading personalized preventive guidance...</div>;
  }

  return (
    <div className="space-y-5">
      <div className="rounded-2xl border border-slate-200 bg-white p-5">
        <h1 className="flex items-center gap-2 text-lg font-bold text-slate-900">
          <ShieldCheck className="h-5 w-5 text-teal-700" />
          Preventive Health & Authoritative Evidence Sources
        </h1>
        <p className="mt-1 text-xs text-slate-500">
          Modules 10 & 11 — Tailored to your age ({profile?.age || 'unspecified'}), sex ({profile?.biological_sex || 'unspecified'}), medical history & family risk profile.
        </p>
      </div>

      {/* Screenings */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5">
        <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
          <CalendarCheck className="h-4 w-4 text-teal-700" />
          Recommended Health Checks to Discuss with Your Clinician
        </h2>
        <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-2">
          {plan.screenings.map((sc) => (
            <div key={sc.item} className="rounded-xl border border-slate-100 bg-slate-50 p-3.5 text-xs">
              <div className="font-semibold text-slate-900">{sc.item}</div>
              <div className="mt-0.5 font-medium text-teal-700">{sc.cadence}</div>
              <p className="mt-1 text-slate-600">{sc.reason}</p>
            </div>
          ))}
        </div>
        <div className="mt-3 rounded-xl border border-blue-100 bg-blue-50/60 p-3 text-xs text-blue-900">
          <strong>Vaccination Reminder:</strong> {plan.vaccines_note}
        </div>
      </div>

      {/* Lifestyle Pillars */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5">
        <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
          <HeartPulse className="h-4 w-4 text-teal-700" />
          Evidence-Based Everyday Health Pillars
        </h2>
        <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-3">
          {plan.pillars.map((p) => (
            <div key={p.pillar} className="rounded-xl border border-slate-200 bg-white p-3.5 text-xs">
              <div className="font-bold text-slate-900">{p.pillar}</div>
              <p className="mt-1 text-slate-600 leading-relaxed">{p.guidance}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Authoritative Sources */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5">
        <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
          <BookOpen className="h-4 w-4 text-teal-700" />
          Authoritative Reference Bodies (Evidence Verification Engine)
        </h2>
        <p className="mt-1 text-xs text-slate-500">
          MEDI-BOT 2.0 prioritizes established public-health & regulatory institutions. No fabricated research papers or invented statistics are emitted.
        </p>
        <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-2 lg:grid-cols-3">
          {plan.sources.map((src) => (
            <a
              key={src.org}
              href={src.url}
              target="_blank"
              rel="noreferrer"
              className="group rounded-xl border border-slate-200 bg-slate-50/70 p-3.5 text-xs transition hover:border-teal-400 hover:bg-teal-50/40"
            >
              <div className="flex items-center justify-between font-bold text-slate-900 group-hover:text-teal-800">
                <span>{src.org}</span>
                <ExternalLink className="h-3.5 w-3.5 text-slate-400 group-hover:text-teal-700" />
              </div>
              <p className="mt-1 text-[11px] text-slate-600">{src.scope}</p>
            </a>
          ))}
        </div>
      </div>
    </div>
  );
}
