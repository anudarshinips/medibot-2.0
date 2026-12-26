import React, { useEffect, useState } from 'react';
import { ClipboardList, Save, Plus, X, Activity, CheckCircle2 } from 'lucide-react';
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts';
import { api } from '../api';

const METRIC_OPTIONS = [
  { key: 'blood_pressure', label: 'Blood Pressure (Systolic/Diastolic)', unit: 'mmHg', secondary: true },
  { key: 'hemoglobin', label: 'Hemoglobin', unit: 'g/dL', secondary: false },
  { key: 'ferritin', label: 'Ferritin', unit: 'ng/mL', secondary: false },
  { key: 'tsh', label: 'TSH', unit: 'mIU/L', secondary: false },
  { key: 'hba1c', label: 'HbA1c', unit: '%', secondary: false },
  { key: 'fasting_glucose', label: 'Fasting Glucose', unit: 'mg/dL', secondary: false },
  { key: 'weight', label: 'Weight', unit: 'kg', secondary: false },
];

export function HealthRecordView({ profile, vitals, onProfileSaved, onVitalAdded }) {
  const [form, setForm] = useState(profile);
  const [saving, setSaving] = useState(false);
  const [savedToast, setSavedToast] = useState(false);

  // Vitals form & chart selector
  const [activeMetric, setActiveMetric] = useState('hemoglobin');
  const [vDate, setVDate] = useState(new Date().toISOString().slice(0, 10));
  const [vMetric, setVMetric] = useState('blood_pressure');
  const [vVal, setVVal] = useState('');
  const [vVal2, setVVal2] = useState('');
  const [vNotes, setVNotes] = useState('');

  useEffect(() => {
    setForm(profile);
  }, [profile]);

  const handleSave = async () => {
    setSaving(true);
    try {
      const updated = await api.updateProfile({ ...form, is_demo: false });
      onProfileSaved(updated);
      setSavedToast(true);
      setTimeout(() => setSavedToast(false), 2500);
    } finally {
      setSaving(false);
    }
  };

  const handleAddVital = async (e) => {
    e.preventDefault();
    if (!vVal) return;
    const def = METRIC_OPTIONS.find((m) => m.key === vMetric);
    await api.addVital({
      recorded_date: vDate,
      metric: vMetric,
      value: parseFloat(vVal),
      value_secondary: def?.secondary && vVal2 ? parseFloat(vVal2) : null,
      unit: def?.unit || '',
      source: 'User-reported',
      notes: vNotes,
    });
    setVVal('');
    setVVal2('');
    setVNotes('');
    setActiveMetric(vMetric);
    await onVitalAdded();
  };

  const chartData = vitals
    .filter((v) => v.metric === activeMetric)
    .map((v) => ({
      date: v.recorded_date,
      value: v.value,
      diastolic: v.value_secondary,
      source: v.source,
    }));

  const metricMeta = METRIC_OPTIONS.find((m) => m.key === activeMetric);

  return (
    <div className="space-y-6">
      {/* Unified Patient Health Record */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="flex items-center gap-2 text-lg font-bold text-slate-900">
              <ClipboardList className="h-5 w-5 text-teal-700" />
              Unified Patient Health Record
            </h1>
            <p className="text-xs text-slate-500">
              Module 2 & 9 — Authorized health context reused across triage, medication safety, preventive guidance & doctor handoffs.
            </p>
          </div>
          <div className="flex items-center gap-2">
            {savedToast && (
              <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-700 border border-emerald-200">
                <CheckCircle2 className="h-3.5 w-3.5" /> Saved
              </span>
            )}
            <button
              onClick={handleSave}
              disabled={saving}
              className="inline-flex items-center gap-1.5 rounded-xl bg-teal-700 px-4 py-2 text-xs font-semibold text-white hover:bg-teal-800"
            >
              <Save className="h-3.5 w-3.5" /> {saving ? 'Saving...' : 'Save Record'}
            </button>
          </div>
        </div>

        <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-4">
          <div>
            <label className="text-xs font-medium text-slate-600">Profile Label</label>
            <input
              type="text"
              value={form.display_label || ''}
              onChange={(e) => setForm({ ...form, display_label: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs text-slate-900"
            />
          </div>
          <div>
            <label className="text-xs font-medium text-slate-600">Age</label>
            <input
              type="number"
              value={form.age ?? ''}
              onChange={(e) => setForm({ ...form, age: e.target.value ? Number(e.target.value) : null })}
              className="mt-1 w-full rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs text-slate-900"
            />
          </div>
          <div>
            <label className="text-xs font-medium text-slate-600">Biological Sex</label>
            <select
              value={form.biological_sex || ''}
              onChange={(e) => setForm({ ...form, biological_sex: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs text-slate-900"
            >
              <option value="">Not specified</option>
              <option value="Female">Female</option>
              <option value="Male">Male</option>
              <option value="Intersex / Other">Intersex / Other</option>
            </select>
          </div>
          <div>
            <label className="text-xs font-medium text-slate-600">Country (Emergency #)</label>
            <select
              value={form.location_country || 'IN'}
              onChange={(e) => setForm({ ...form, location_country: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs text-slate-900"
            >
              <option value="IN">India (112)</option>
              <option value="US">United States (911)</option>
              <option value="UK">United Kingdom (999)</option>
              <option value="OTHER">Other (Local emergency)</option>
            </select>
          </div>
        </div>

        <div className="mt-4">
          <label className="text-xs font-medium text-slate-600">Pregnancy / Reproductive Relevance (where clinically relevant)</label>
          <input
            type="text"
            value={form.pregnancy_status || ''}
            onChange={(e) => setForm({ ...form, pregnancy_status: e.target.value })}
            placeholder="e.g., Not pregnant / Possible / Pregnant (trimester) / Not applicable"
            className="mt-1 w-full rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs text-slate-900"
          />
        </div>

        <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-2">
          <TagEditor
            label="Existing Medical Conditions"
            items={form.existing_conditions || []}
            onChange={(items) => setForm({ ...form, existing_conditions: items })}
            placeholder="Add condition (e.g., Asthma)"
          />
          <TagEditor
            label="Current Medications & Supplements"
            items={form.current_medications || []}
            onChange={(items) => setForm({ ...form, current_medications: items })}
            placeholder="Add medication (e.g., Metformin)"
            chipCls="bg-teal-50 text-teal-800 border-teal-200"
          />
          <TagEditor
            label="Allergies (Important for Safety Check)"
            items={form.allergies || []}
            onChange={(items) => setForm({ ...form, allergies: items })}
            placeholder="Add allergy (e.g., Penicillin)"
            chipCls="bg-red-50 text-red-700 border-red-200"
          />
          <TagEditor
            label="Family Medical History"
            items={form.family_history || []}
            onChange={(items) => setForm({ ...form, family_history: items })}
            placeholder="Add family history"
          />
          <TagEditor
            label="Previous Surgeries"
            items={form.previous_surgeries || []}
            onChange={(items) => setForm({ ...form, previous_surgeries: items })}
            placeholder="Add surgery"
          />
          <TagEditor
            label="Previous Investigations"
            items={form.previous_investigations || []}
            onChange={(items) => setForm({ ...form, previous_investigations: items })}
            placeholder="Add report/scan"
          />
        </div>
      </div>

      {/* Longitudinal Health Tracking */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 lg:col-span-8">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
                <Activity className="h-4 w-4 text-teal-700" />
                Longitudinal Trend Monitor (Module 9)
              </h2>
              <p className="text-[11px] text-slate-500">Trends never prove disease progression alone — discuss persistent shifts with your physician.</p>
            </div>
            <select
              value={activeMetric}
              onChange={(e) => setActiveMetric(e.target.value)}
              className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-medium text-slate-800"
            >
              {METRIC_OPTIONS.map((m) => (
                <option key={m.key} value={m.key}>{m.label}</option>
              ))}
            </select>
          </div>
          <div className="mt-4 h-64 w-full">
            {chartData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData} margin={{ top: 10, right: 20, bottom: 5, left: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#64748B' }} />
                  <YAxis tick={{ fontSize: 11, fill: '#64748B' }} domain={['auto', 'auto']} />
                  <Tooltip contentStyle={{ borderRadius: 10, fontSize: 12, borderColor: '#E2E8F0' }} />
                  <Line type="monotone" dataKey="value" name={`${metricMeta?.label} (${metricMeta?.unit})`} stroke="#0D9488" strokeWidth={2.5} dot={{ r: 4 }} />
                  {activeMetric === 'blood_pressure' && (
                    <Line type="monotone" dataKey="diastolic" name="Diastolic (mmHg)" stroke="#2563EB" strokeWidth={2} dot={{ r: 3.5 }} />
                  )}
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-xs text-slate-400">
                No entries recorded for {metricMeta?.label} yet.
              </div>
            )}
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 lg:col-span-4">
          <h3 className="text-sm font-bold text-slate-900">Log New Reading</h3>
          <form onSubmit={handleAddVital} className="mt-3 space-y-3 text-xs">
            <div>
              <label className="font-medium text-slate-600">Metric</label>
              <select
                value={vMetric}
                onChange={(e) => setVMetric(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-200 bg-slate-50 px-3 py-2"
              >
                {METRIC_OPTIONS.map((m) => (
                  <option key={m.key} value={m.key}>{m.label} ({m.unit})</option>
                ))}
              </select>
            </div>
            <div>
              <label className="font-medium text-slate-600">Date</label>
              <input type="date" value={vDate} onChange={(e) => setVDate(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-200 bg-slate-50 px-3 py-2" />
            </div>
            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="font-medium text-slate-600">{vMetric === 'blood_pressure' ? 'Systolic' : 'Value'}</label>
                <input type="number" step="0.1" value={vVal} onChange={(e) => setVVal(e.target.value)} placeholder="e.g., 120" className="mt-1 w-full rounded-lg border border-slate-200 bg-slate-50 px-3 py-2" required />
              </div>
              {vMetric === 'blood_pressure' && (
                <div>
                  <label className="font-medium text-slate-600">Diastolic</label>
                  <input type="number" step="1" value={vVal2} onChange={(e) => setVVal2(e.target.value)} placeholder="e.g., 78" className="mt-1 w-full rounded-lg border border-slate-200 bg-slate-50 px-3 py-2" />
                </div>
              )}
            </div>
            <div>
              <label className="font-medium text-slate-600">Notes (optional)</label>
              <input type="text" value={vNotes} onChange={(e) => setVNotes(e.target.value)} placeholder="e.g., Morning resting check" className="mt-1 w-full rounded-lg border border-slate-200 bg-slate-50 px-3 py-2" />
            </div>
            <button type="submit" className="flex w-full items-center justify-center gap-1.5 rounded-xl bg-slate-900 py-2.5 text-xs font-semibold text-white hover:bg-slate-800">
              <Plus className="h-3.5 w-3.5" /> Add Longitudinal Reading
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}

function TagEditor({ label, items, onChange, placeholder, chipCls = 'bg-slate-100 text-slate-700 border-slate-200' }) {
  const [draft, setDraft] = useState('');
  const add = () => {
    const val = draft.trim();
    if (!val || items.includes(val)) return;
    onChange([...items, val]);
    setDraft('');
  };
  return (
    <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-3">
      <div className="text-xs font-semibold text-slate-700">{label}</div>
      <div className="mt-2 flex flex-wrap gap-1.5">
        {items.length === 0 && <span className="text-[11px] text-slate-400">None recorded</span>}
        {items.map((it) => (
          <span key={it} className={`inline-flex items-center gap-1 rounded-md border px-2 py-0.5 text-[11px] font-medium ${chipCls}`}>
            {it}
            <button onClick={() => onChange(items.filter((x) => x !== it))} className="opacity-60 hover:opacity-100">
              <X className="h-3 w-3" />
            </button>
          </span>
        ))}
      </div>
      <div className="mt-2 flex gap-1.5">
        <input
          type="text"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              e.preventDefault();
              add();
            }
          }}
          placeholder={placeholder}
          className="flex-1 rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs focus:border-teal-500 focus:outline-none"
        />
        <button type="button" onClick={add} className="rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:border-teal-400 hover:text-teal-700">
          Add
        </button>
      </div>
    </div>
  );
}
