import React, { useEffect, useState } from 'react';
import { Pill, AlertTriangle, ShieldAlert, CheckCircle2, Plus, X, Loader2 } from 'lucide-react';
import { api } from '../api';

export function MedicationSafetyView({ catalog, profile }) {
  const [selected, setSelected] = useState(['Iron', 'Amoxicillin']);
  const [includeProfile, setIncludeProfile] = useState(true);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const runCheck = async (medsList = selected, inc = includeProfile) => {
    setLoading(true);
    try {
      const data = await api.checkMedications({
        medications: medsList,
        include_profile_meds: inc,
      });
      setResult(data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runCheck();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const toggleMed = (name) => {
    const clean = name.split(' (')[0];
    setSelected((prev) =>
      prev.includes(clean) ? prev.filter((p) => p !== clean) : [...prev, clean]
    );
  };

  return (
    <div className="space-y-5">
      <div className="rounded-2xl border border-slate-200 bg-white p-5">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 className="flex items-center gap-2 text-lg font-bold text-slate-900">
              <Pill className="h-5 w-5 text-teal-700" />
              Medication & Pharmacology Safety Intelligence
            </h1>
            <p className="mt-0.5 text-xs text-slate-500">
              Module 7 — Drug class, mechanism, adverse effects, pregnancy considerations, monitoring, pairwise interactions & allergy cross-checks.
            </p>
          </div>
          <label className="inline-flex cursor-pointer items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-700">
            <input
              type="checkbox"
              checked={includeProfile}
              onChange={(e) => {
                setIncludeProfile(e.target.checked);
                runCheck(selected, e.target.checked);
              }}
              className="rounded border-slate-300 text-teal-700 focus:ring-teal-600"
            />
            Include active record meds ({profile?.current_medications?.length || 0})
          </label>
        </div>

        <div className="mt-4">
          <div className="text-xs font-semibold text-slate-700">Select medications/supplements to evaluate:</div>
          <div className="mt-2 flex flex-wrap gap-2">
            {(catalog || []).map((name) => {
              const clean = name.split(' (')[0];
              const isSelected = selected.some((s) => name.toLowerCase().includes(s.toLowerCase()) || s.toLowerCase() === clean.toLowerCase());
              return (
                <button
                  key={name}
                  onClick={() => toggleMed(name)}
                  className={`inline-flex items-center gap-1 rounded-full border px-3 py-1 text-xs font-medium transition ${
                    isSelected
                      ? 'border-teal-600 bg-teal-700 text-white'
                      : 'border-slate-200 bg-slate-50 text-slate-700 hover:border-teal-300'
                  }`}
                >
                  {isSelected ? <X className="h-3 w-3" /> : <Plus className="h-3 w-3" />}
                  {name}
                </button>
              );
            })}
          </div>
        </div>

        <div className="mt-4 flex flex-wrap items-center gap-3">
          <button
            onClick={() => runCheck(selected, includeProfile)}
            disabled={loading}
            className="inline-flex items-center gap-2 rounded-xl bg-slate-900 px-4 py-2 text-xs font-semibold text-white hover:bg-slate-800 disabled:opacity-60"
          >
            {loading && <Loader2 className="h-3.5 w-3.5 animate-spin" />}
            Run Interaction & Allergy Check
          </button>
          <span className="text-[11px] text-slate-500">
            Patient allergies cross-checked: <strong>{profile?.allergies?.join(', ') || 'None recorded'}</strong>
          </span>
        </div>
      </div>

      {result && (
        <div className="space-y-5">
          {/* Safety Disclaimer */}
          <div className="rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-xs text-slate-600">
            <strong>Safety Notice:</strong> {result.safety_disclaimer}
          </div>

          {/* Allergy Critical Flags */}
          {result.allergy_flags.length > 0 && (
            <div className="space-y-2">
              {result.allergy_flags.map((af, idx) => (
                <div key={idx} className="flex items-start gap-3 rounded-2xl border-2 border-red-300 bg-red-50 p-4 text-xs text-red-900">
                  <ShieldAlert className="h-5 w-5 shrink-0 text-red-600" />
                  <div>
                    <div className="text-sm font-bold text-red-800">Critical Allergy Cross-Check: {af.medication}</div>
                    <p className="mt-0.5 font-medium">{af.allergy}</p>
                    <p className="mt-1">{af.guidance}</p>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Pairwise Interactions */}
          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <h2 className="text-sm font-bold text-slate-900">
              Pairwise Interaction Review ({result.interactions.length} found)
            </h2>
            {result.interactions.length === 0 ? (
              <div className="mt-3 flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-xs text-emerald-800">
                <CheckCircle2 className="h-4 w-4" />
                No pairwise interactions flagged among the selected items in this prototype database. Always verify with a pharmacist for full prescribing databases.
              </div>
            ) : (
              <div className="mt-3 space-y-2.5">
                {result.interactions.map((inter, idx) => (
                  <div
                    key={idx}
                    className={`rounded-xl border p-3.5 text-xs ${
                      inter.severity === 'Major'
                        ? 'border-red-200 bg-red-50/70'
                        : inter.severity === 'Moderate'
                        ? 'border-amber-200 bg-amber-50/70'
                        : 'border-blue-200 bg-blue-50/60'
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="flex items-center gap-1.5 font-bold text-slate-900">
                        <AlertTriangle className="h-3.5 w-3.5 text-amber-700" />
                        {inter.drugs.join(' + ')}
                      </span>
                      <span className="rounded-full border border-current bg-white/80 px-2 py-0.5 text-[10px] font-bold uppercase">
                        {inter.severity}
                      </span>
                    </div>
                    <p className="mt-1.5 text-slate-800">{inter.effect}</p>
                    <p className="mt-1 text-slate-600"><strong>Recommended review:</strong> {inter.action}</p>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Detailed Pharmacology Cards */}
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
            {result.medications.map((med) => (
              <div key={med.generic_name} className="rounded-2xl border border-slate-200 bg-white p-5 space-y-3 text-xs">
                <div>
                  <div className="text-base font-bold text-slate-900">{med.generic_name}</div>
                  <div className="text-[11px] font-medium text-teal-700">{med.drug_class}</div>
                </div>
                <p className="text-slate-700"><strong>Purpose:</strong> {med.purpose}</p>
                <p className="text-slate-600"><strong>Mechanism:</strong> {med.mechanism}</p>
                <div className="grid gap-2.5 sm:grid-cols-2">
                  <div className="rounded-lg bg-slate-50 p-2.5">
                    <div className="font-semibold text-slate-800">Common Effects</div>
                    <ul className="mt-1 list-disc pl-4 text-slate-600 space-y-0.5">
                      {med.common_effects.map((e) => <li key={e}>{e}</li>)}
                    </ul>
                  </div>
                  <div className="rounded-lg bg-red-50/50 p-2.5 border border-red-100">
                    <div className="font-semibold text-red-800">Serious Warnings</div>
                    <ul className="mt-1 list-disc pl-4 text-red-900/80 space-y-0.5">
                      {med.serious_effects.map((e) => <li key={e}>{e}</li>)}
                    </ul>
                  </div>
                </div>
                <div className="space-y-1 text-[11px] text-slate-600 border-t border-slate-100 pt-2.5">
                  <div><strong>Contraindications:</strong> {med.contraindications.join('; ')}</div>
                  <div><strong>Pregnancy/Breastfeeding:</strong> {med.pregnancy_breastfeeding}</div>
                  <div><strong>Monitoring:</strong> {med.monitoring.join('; ')}</div>
                  <div><strong>Allergy Note:</strong> {med.allergies.join('; ')}</div>
                </div>
                <div className="rounded-lg bg-teal-50/60 p-2.5 text-[11px] text-teal-900 border border-teal-100">
                  {med.counseling_note}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
