import React, { useState } from 'react';
import { GitCompare, ArrowRight, AlertTriangle } from 'lucide-react';
import { UrgencyBadge } from './UrgencyBadge';

export function DifferentialView({ consultations, activeResult, onSelectConsult, onNavigate }) {
  const [tierFilter, setTierFilter] = useState('all');

  const nonEmergency = consultations.filter((c) => !c.is_emergency);
  const current = activeResult && !activeResult.is_emergency ? activeResult : nonEmergency[0];

  if (!current) {
    return (
      <div className="flex min-h-[400px] flex-col items-center justify-center rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center">
        <GitCompare className="h-10 w-10 text-teal-600" />
        <h2 className="mt-3 text-base font-bold text-slate-900">Differential Diagnosis Comparison Matrix</h2>
        <p className="mt-1.5 max-w-md text-xs text-slate-500">
          Run a non-emergency symptom intake first to compare plausible medical conditions side by side — including supporting evidence, non-fitting details, missing information, risk factors, and clinician investigations.
        </p>
        <button
          onClick={() => onNavigate('consult')}
          className="mt-5 inline-flex items-center gap-2 rounded-xl bg-teal-700 px-4 py-2.5 text-xs font-semibold text-white hover:bg-teal-800"
        >
          Go to Consult & Triage <ArrowRight className="h-4 w-4" />
        </button>
      </div>
    );
  }

  const diff = current.analysis.sections['3_possible_medical_explanations'];
  const allRows = [
    ...diff.common.map((d) => ({ ...d, group: 'common', groupLabel: 'Common' })),
    ...diff.other_plausible.map((d) => ({ ...d, group: 'other', groupLabel: 'Other Plausible' })),
    ...diff.must_not_miss.map((d) => ({ ...d, group: 'must_not_miss', groupLabel: 'Must Not Miss' })),
  ];
  const visible = tierFilter === 'all' ? allRows : allRows.filter((r) => r.group === tierFilter);

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-start justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-5">
        <div>
          <div className="flex items-center gap-2">
            <GitCompare className="h-5 w-5 text-teal-700" />
            <h1 className="text-lg font-bold text-slate-900">Differential Diagnosis Comparison</h1>
          </div>
          <p className="mt-1 text-xs text-slate-500">
            Active case: <strong className="text-slate-700">{current.complaint}</strong>
          </p>
          <div className="mt-2 flex flex-wrap items-center gap-2">
            <UrgencyBadge level={current.urgency} size="sm" />
            {(current.analysis.integrated_specialties || []).map((s) => (
              <span key={s} className="rounded-md bg-teal-50 px-2 py-0.5 text-[11px] font-medium text-teal-800">{s}</span>
            ))}
          </div>
        </div>

        <div className="flex flex-col items-end gap-2">
          {nonEmergency.length > 1 && (
            <select
              value={current.id}
              onChange={(e) => {
                const found = nonEmergency.find((c) => c.id === Number(e.target.value));
                if (found) onSelectConsult(found);
              }}
              className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs text-slate-800"
            >
              {nonEmergency.map((c) => (
                <option key={c.id} value={c.id}>
                  #{c.id}: {c.complaint.slice(0, 42)}...
                </option>
              ))}
            </select>
          )}
          <div className="flex rounded-lg border border-slate-200 bg-slate-50 p-0.5 text-xs">
            {[
              { id: 'all', label: `All (${allRows.length})` },
              { id: 'common', label: 'Common' },
              { id: 'other', label: 'Other Plausible' },
              { id: 'must_not_miss', label: 'Must Not Miss' },
            ].map((t) => (
              <button
                key={t.id}
                onClick={() => setTierFilter(t.id)}
                className={`rounded-md px-2.5 py-1 font-medium transition ${
                  tierFilter === t.id ? 'bg-white text-slate-900 shadow-xs' : 'text-slate-500 hover:text-slate-800'
                }`}
              >
                {t.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="rounded-xl border border-amber-200 bg-amber-50/70 px-4 py-2.5 text-xs text-amber-900 flex items-center gap-2">
        <AlertTriangle className="h-4 w-4 shrink-0" />
        These are possible explanations to explore with a clinician — NOT confirmed diagnoses. No percentages or confidence scores are fabricated.
      </div>

      {/* Side-by-side scrollable matrix */}
      <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-xs">
        <table className="w-full min-w-[920px] border-collapse text-left text-xs">
          <thead>
            <tr className="border-b border-slate-200 bg-slate-50 text-[11px] font-semibold uppercase tracking-wide text-slate-500">
              <th className="p-3.5 w-48">Condition & Category</th>
              <th className="p-3.5 w-52">Definition & Mechanism</th>
              <th className="p-3.5 w-48">Supporting Reported Info</th>
              <th className="p-3.5 w-44">Unreported / Doesn’t Fit</th>
              <th className="p-3.5 w-44">Missing Information</th>
              <th className="p-3.5 w-48">Typical Workup & Risks</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {visible.map((row) => {
              const badgeCls =
                row.group === 'must_not_miss'
                  ? 'bg-red-50 text-red-700 border-red-200'
                  : row.group === 'common'
                  ? 'bg-blue-50 text-blue-700 border-blue-200'
                  : 'bg-slate-100 text-slate-700 border-slate-200';
              return (
                <tr key={row.name} className="align-top hover:bg-slate-50/50">
                  <td className="p-3.5">
                    <span className={`inline-block rounded-full border px-2 py-0.5 text-[10px] font-semibold ${badgeCls}`}>
                      {row.groupLabel}
                    </span>
                    <div className="mt-1.5 text-sm font-semibold text-slate-900">{row.name}</div>
                    <p className="mt-1 text-[11px] text-slate-500">{row.more_less_likely}</p>
                  </td>
                  <td className="p-3.5 space-y-1.5 text-slate-700">
                    <p>{row.definition}</p>
                    <p className="text-[11px] text-slate-500"><strong>Mechanism:</strong> {row.mechanism}</p>
                  </td>
                  <td className="p-3.5">
                    <ul className="list-disc space-y-1 pl-4 text-emerald-800">
                      {row.supporting_user_symptoms.map((s) => (
                        <li key={s}>{s}</li>
                      ))}
                    </ul>
                  </td>
                  <td className="p-3.5">
                    <ul className="list-disc space-y-1 pl-4 text-slate-600">
                      {row.non_fitting_or_unreported.map((s) => (
                        <li key={s}>{s}</li>
                      ))}
                    </ul>
                  </td>
                  <td className="p-3.5">
                    <ul className="list-disc space-y-1 pl-4 text-amber-800">
                      {row.missing_info.map((s) => (
                        <li key={s}>{s}</li>
                      ))}
                    </ul>
                  </td>
                  <td className="p-3.5 space-y-1.5 text-slate-700">
                    <div>
                      <strong className="text-slate-800">Tests:</strong> {Array.isArray(row.investigations) ? row.investigations.join('; ') : row.investigations}
                    </div>
                    <div className="text-[11px] text-slate-500">
                      <strong>Risk factors:</strong> {row.risk_factors.join(', ')}
                    </div>
                    <div className="text-[11px] text-slate-500">
                      <strong>Complications:</strong> {row.complications.join(', ')}
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
