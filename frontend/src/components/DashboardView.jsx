import React, { useState } from 'react';
import {
  Activity,
  ArrowRight,
  ClipboardList,
  FileText,
  FlaskConical,
  HeartPulse,
  Pill,
  ShieldCheck,
  Sparkles,
  Stethoscope,
  AlertTriangle,
  CheckCircle2,
  Clock,
} from 'lucide-react';
import { ResponsiveContainer, AreaChart, Area, Tooltip } from 'recharts';
import { LabStatusBadge, UrgencyBadge } from './UrgencyBadge';

export function DashboardView({
  profile,
  meta,
  labs,
  vitals,
  consultations,
  onNavigate,
  onQuickConsult,
}) {
  const [quickSymptom, setQuickSymptom] = useState('');

  const latestLab = labs[0];
  const abnormalMarkers = latestLab ? latestLab.markers.filter((m) => m.status !== 'Normal') : [];
  const latestConsult = consultations[0];

  const metricSeries = (metric) =>
    vitals
      .filter((v) => v.metric === metric)
      .slice(-8)
      .map((v) => ({ date: v.recorded_date, value: v.value }));

  const hbData = metricSeries('hemoglobin');
  const tshData = metricSeries('tsh');
  const hba1cData = metricSeries('hba1c');
  const bpData = metricSeries('blood_pressure');

  const handleQuickSubmit = (e) => {
    e.preventDefault();
    if (!quickSymptom.trim()) return;
    onQuickConsult(quickSymptom.trim(), 'general_physician');
    setQuickSymptom('');
  };

  return (
    <div className="space-y-6">
      {/* Welcome & Quick Triage Hero */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="max-w-2xl">
            <div className="inline-flex items-center gap-2 rounded-full border border-teal-200 bg-teal-50 px-3 py-1 text-xs font-semibold text-teal-800">
              <Sparkles className="h-3.5 w-3.5" />
              Multidisciplinary AI Clinical Decision Support Prototype
            </div>
            <h1 className="mt-3 text-2xl font-bold tracking-tight text-slate-900">
              MEDI-BOT 2.0 Health Intelligence Workspace
            </h1>
            <p className="mt-1.5 text-sm text-slate-600">
              Structured symptom reasoning, emergency red-flag screening, biomarker correlation, medication safety, and printable physician handoff briefs — grounded in safety-first clinical discipline.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => onNavigate('handoff')}
              className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-100"
            >
              <FileText className="h-4 w-4 text-teal-700" />
              Doctor Handoff
            </button>
            <button
              onClick={() => onNavigate('labs')}
              className="inline-flex items-center gap-2 rounded-xl bg-teal-700 px-3.5 py-2 text-xs font-semibold text-white hover:bg-teal-800"
            >
              <FlaskConical className="h-4 w-4" />
              Analyze Lab Report
            </button>
          </div>
        </div>

        <form onSubmit={handleQuickSubmit} className="mt-5 flex flex-col gap-2.5 sm:flex-row">
          <div className="relative flex-1">
            <Stethoscope className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              value={quickSymptom}
              onChange={(e) => setQuickSymptom(e.target.value)}
              placeholder="Describe a symptom for structured intake & red-flag check (e.g., persistent fatigue for 3 weeks, mild dizziness)..."
              className="w-full rounded-xl border border-slate-200 bg-slate-50/70 py-3 pl-10 pr-4 text-sm text-slate-900 placeholder:text-slate-400 focus:border-teal-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-teal-500/20"
            />
          </div>
          <button
            type="submit"
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-slate-900 px-5 py-3 text-sm font-semibold text-white hover:bg-slate-800"
          >
            Run Triage Analysis
            <ArrowRight className="h-4 w-4" />
          </button>
        </form>

        <div className="mt-3 flex flex-wrap items-center gap-2 text-[11px] text-slate-500">
          <span>Try quick example:</span>
          {[
            { label: 'Fatigue & dizziness', mode: 'hematology', text: 'Persistent fatigue for 3 weeks with pale skin and mild dizziness on standing' },
            { label: 'One-sided headache', mode: 'neurology', text: 'Throbbing one-sided headache with light sensitivity and mild nausea' },
            { label: 'Test emergency alert', mode: 'emergency_triage', text: 'Sudden crushing chest pain spreading to my left arm' },
          ].map((ex) => (
            <button
              key={ex.label}
              onClick={() => onQuickConsult(ex.text, ex.mode)}
              className={`rounded-full border px-2.5 py-0.5 font-medium transition ${
                ex.mode === 'emergency_triage'
                  ? 'border-red-200 bg-red-50 text-red-700 hover:bg-red-100'
                  : 'border-slate-200 bg-white text-slate-600 hover:border-teal-300 hover:text-teal-700'
              }`}
            >
              {ex.label}
            </button>
          ))}
        </div>
      </div>

      {/* Longitudinal Sparkline KPIs */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <SparkCard
          title="Hemoglobin"
          value={hbData.at(-1)?.value ?? '—'}
          unit="g/dL"
          note={hbData.length ? `Ref ~12.0–15.5 · ${hbData.at(-1).date}` : 'No entries'}
          color="#D97706"
          data={hbData}
          onClick={() => onNavigate('record')}
        />
        <SparkCard
          title="TSH"
          value={tshData.at(-1)?.value ?? '—'}
          unit="mIU/L"
          note={tshData.length ? `Ref ~0.4–4.0 · ${tshData.at(-1).date}` : 'No entries'}
          color="#0D9488"
          data={tshData}
          onClick={() => onNavigate('record')}
        />
        <SparkCard
          title="HbA1c"
          value={hba1cData.at(-1)?.value ?? '—'}
          unit="%"
          note={hba1cData.length ? `Ref <5.7 · ${hba1cData.at(-1).date}` : 'No entries'}
          color="#E11D48"
          data={hba1cData}
          onClick={() => onNavigate('record')}
        />
        <SparkCard
          title="Systolic BP"
          value={bpData.at(-1)?.value ?? '—'}
          unit="mmHg"
          note={bpData.length ? `Latest reading · ${bpData.at(-1).date}` : 'No entries'}
          color="#2563EB"
          data={bpData}
          onClick={() => onNavigate('record')}
        />
      </div>

      {/* Middle 3-column insight grid */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        {/* Authorized Patient Profile Card */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center justify-between">
            <h2 className="flex items-center gap-2 text-sm font-semibold text-slate-900">
              <ClipboardList className="h-4 w-4 text-teal-700" />
              Unified Patient Record
            </h2>
            <button onClick={() => onNavigate('record')} className="text-xs font-semibold text-teal-700 hover:underline">
              Edit
            </button>
          </div>
          {profile?.is_demo && (
            <div className="mt-2 inline-flex items-center gap-1 rounded-md bg-amber-50 px-2 py-0.5 text-[11px] font-medium text-amber-800 border border-amber-200">
              Sample Demo Profile (Editable)
            </div>
          )}
          <div className="mt-3 space-y-2.5 text-xs text-slate-700">
            <div className="flex justify-between border-b border-slate-100 pb-2">
              <span className="text-slate-500">Age / Sex</span>
              <span className="font-medium text-slate-900">
                {profile?.age ?? '—'} yrs · {profile?.biological_sex || 'Not set'}
              </span>
            </div>
            <div>
              <span className="text-slate-500">Existing Conditions</span>
              <div className="mt-1 flex flex-wrap gap-1.5">
                {profile?.existing_conditions?.length ? (
                  profile.existing_conditions.map((c) => (
                    <span key={c} className="rounded-md bg-slate-100 px-2 py-0.5 text-[11px] text-slate-700">{c}</span>
                  ))
                ) : (
                  <span className="text-slate-400">None recorded</span>
                )}
              </div>
            </div>
            <div>
              <span className="text-slate-500">Allergies</span>
              <div className="mt-1 flex flex-wrap gap-1.5">
                {profile?.allergies?.length ? (
                  profile.allergies.map((a) => (
                    <span key={a} className="rounded-md border border-red-200 bg-red-50 px-2 py-0.5 text-[11px] font-medium text-red-700">{a}</span>
                  ))
                ) : (
                  <span className="text-slate-400">No known allergies recorded</span>
                )}
              </div>
            </div>
            <div>
              <span className="text-slate-500">Active Medications ({profile?.current_medications?.length || 0})</span>
              <div className="mt-1 flex flex-wrap gap-1.5">
                {profile?.current_medications?.map((m) => (
                  <span key={m} className="inline-flex items-center gap-1 rounded-md border border-teal-200 bg-teal-50 px-2 py-0.5 text-[11px] font-medium text-teal-800">
                    <Pill className="h-3 w-3" /> {m}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Latest Lab Flags & Correlation */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center justify-between">
            <h2 className="flex items-center gap-2 text-sm font-semibold text-slate-900">
              <FlaskConical className="h-4 w-4 text-teal-700" />
              Latest Lab & Correlation Flags
            </h2>
            <button onClick={() => onNavigate('labs')} className="text-xs font-semibold text-teal-700 hover:underline">
              Open
            </button>
          </div>
          {latestLab ? (
            <div className="mt-3 space-y-3">
              <div className="text-xs text-slate-500">
                <div className="font-medium text-slate-800">{latestLab.title}</div>
                <div className="mt-0.5">{latestLab.report_date} · {latestLab.verification_status}</div>
              </div>
              <div className="space-y-1.5">
                {abnormalMarkers.slice(0, 4).map((mk) => (
                  <div key={mk.key} className="flex items-center justify-between rounded-lg border border-slate-100 bg-slate-50 px-3 py-1.5 text-xs">
                    <span className="font-medium text-slate-800">{mk.test_name}</span>
                    <div className="flex items-center gap-2">
                      <span className="font-semibold text-slate-900">{mk.value} {mk.unit}</span>
                      <LabStatusBadge status={mk.status} />
                    </div>
                  </div>
                ))}
              </div>
              {latestLab.correlations?.[0] && (
                <div className="rounded-xl border border-amber-200 bg-amber-50/70 p-3 text-xs">
                  <div className="flex items-center gap-1.5 font-semibold text-amber-900">
                    <AlertTriangle className="h-3.5 w-3.5" />
                    {latestLab.correlations[0].pattern}
                  </div>
                  <p className="mt-1 line-clamp-2 text-[11px] text-amber-800">{latestLab.correlations[0].explanation}</p>
                </div>
              )}
            </div>
          ) : (
            <p className="mt-4 text-xs text-slate-500">No lab report analyzed yet. Upload a PDF/TXT report or load a sample panel.</p>
          )}
        </div>

        {/* Recent Consultation Activity */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center justify-between">
            <h2 className="flex items-center gap-2 text-sm font-semibold text-slate-900">
              <HeartPulse className="h-4 w-4 text-teal-700" />
              Latest Assessment Status
            </h2>
            <button onClick={() => onNavigate('consult')} className="text-xs font-semibold text-teal-700 hover:underline">
              New
            </button>
          </div>
          {latestConsult ? (
            <div className="mt-3 space-y-3">
              <div className="flex items-center justify-between">
                <UrgencyBadge level={latestConsult.urgency} size="sm" />
                <span className="text-[11px] text-slate-400">{latestConsult.created_at.slice(0, 10)}</span>
              </div>
              <p className="text-xs font-medium text-slate-800">{latestConsult.complaint}</p>
              <div className="flex flex-wrap gap-1.5">
                {(latestConsult.analysis?.integrated_specialties || []).map((s) => (
                  <span key={s} className="rounded-md bg-teal-50 px-2 py-0.5 text-[11px] font-medium text-teal-800">{s}</span>
                ))}
              </div>
              {!latestConsult.is_emergency && (
                <button
                  onClick={() => onNavigate('differential')}
                  className="inline-flex items-center gap-1.5 text-xs font-semibold text-teal-700 hover:underline"
                >
                  Compare Differential Matrix <ArrowRight className="h-3.5 w-3.5" />
                </button>
              )}
            </div>
          ) : (
            <div className="mt-4 rounded-xl border border-dashed border-slate-200 bg-slate-50/70 p-4 text-center">
              <p className="text-xs text-slate-500">No symptom consultations logged yet.</p>
              <button
                onClick={() => onNavigate('consult')}
                className="mt-2 rounded-lg bg-teal-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-teal-800"
              >
                Start First Intake
              </button>
            </div>
          )}
        </div>
      </div>

      {/* 15 Consultation Modes Quick Grid */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-sm font-semibold text-slate-900">15 Specialized Consultation Modes</h2>
            <p className="text-xs text-slate-500">Knowledge assistance modes (not specialist physicians). Multi-specialty concerns integrate automatically.</p>
          </div>
          <button onClick={() => onNavigate('consult')} className="text-xs font-semibold text-teal-700 hover:underline">
            Open Consultation Studio →
          </button>
        </div>
        <div className="mt-4 flex flex-wrap gap-2">
          {(meta?.modes || []).map((m) => (
            <button
              key={m.id}
              onClick={() => {
                if (m.id === 'report_analysis') onNavigate('labs');
                else if (m.id === 'medication_safety') onNavigate('meds');
                else if (m.id === 'preventive_health') onNavigate('preventive');
                else onQuickConsult('', m.id);
              }}
              className={`rounded-xl border px-3 py-1.5 text-xs font-medium transition ${
                m.id === 'emergency_triage'
                  ? 'border-red-200 bg-red-50 text-red-700 hover:bg-red-100'
                  : 'border-slate-200 bg-slate-50/80 text-slate-700 hover:border-teal-300 hover:bg-teal-50 hover:text-teal-800'
              }`}
            >
              {m.short}
            </button>
          ))}
        </div>
      </div>

      {/* Development Roadmap Status */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5">
        <div className="flex items-center justify-between">
          <h2 className="flex items-center gap-2 text-sm font-semibold text-slate-900">
            <ShieldCheck className="h-4 w-4 text-teal-700" />
            Platform Build Roadmap (Phases 1–5)
          </h2>
          <span className="text-[11px] font-medium text-slate-500">CDSCO / clinical validation required before live clinical use</span>
        </div>
        <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-5">
          {(meta?.roadmap || []).map((p) => (
            <div key={p.phase} className={`rounded-xl border p-3 ${p.status === 'Active' ? 'border-teal-200 bg-teal-50/40' : 'border-slate-200 bg-slate-50'}`}>
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">Phase {p.phase}</span>
                {p.status === 'Active' ? (
                  <CheckCircle2 className="h-3.5 w-3.5 text-teal-600" />
                ) : (
                  <Clock className="h-3.5 w-3.5 text-slate-400" />
                )}
              </div>
              <div className="mt-1 text-xs font-semibold text-slate-900">{p.title}</div>
              <p className="mt-1 text-[11px] text-slate-600">{p.detail}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function SparkCard({ title, value, unit, note, color, data, onClick }) {
  return (
    <button
      onClick={onClick}
      className="group flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-4 text-left transition hover:border-teal-300 hover:shadow-sm"
    >
      <div className="flex items-start justify-between">
        <div>
          <div className="text-xs font-medium text-slate-500">{title}</div>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="text-2xl font-bold tracking-tight text-slate-900">{value}</span>
            <span className="text-xs font-medium text-slate-500">{unit}</span>
          </div>
        </div>
        <Activity className="h-4 w-4 text-slate-300 transition group-hover:text-teal-600" />
      </div>
      <div className="mt-2 h-12 w-full">
        {data.length > 1 ? (
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={data}>
              <defs>
                <linearGradient id={`grad-${title}`} x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor={color} stopOpacity={0.25} />
                  <stop offset="100%" stopColor={color} stopOpacity={0} />
                </linearGradient>
              </defs>
              <Tooltip
                contentStyle={{ fontSize: 11, borderRadius: 8, padding: '4px 8px', borderColor: '#E2E8F0' }}
                formatter={(val) => [`${val} ${unit}`, title]}
              />
              <Area type="monotone" dataKey="value" stroke={color} strokeWidth={2} fill={`url(#grad-${title})`} />
            </AreaChart>
          </ResponsiveContainer>
        ) : (
          <div className="flex h-full items-center text-[11px] text-slate-400">Log more entries to see trend</div>
        )}
      </div>
      <div className="mt-1 text-[11px] text-slate-500">{note}</div>
    </button>
  );
}
