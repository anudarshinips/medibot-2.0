import React, { useState } from 'react';
import {
  FlaskConical,
  Upload,
  Sparkles,
  Trash2,
  TrendingUp,
  TrendingDown,
  Minus,
  Image as ImageIcon,
  AlertTriangle,
  Info,
  Loader2,
  FileText,
} from 'lucide-react';
import { LabStatusBadge } from './UrgencyBadge';
import { api } from '../api';

export function LabsAndImagingView({
  labs,
  sampleLabs,
  imagingRecords,
  onRefreshLabs,
  onRefreshImaging,
}) {
  const [subTab, setSubTab] = useState('labs');
  const [title, setTitle] = useState('');
  const [reportDate, setReportDate] = useState(new Date().toISOString().slice(0, 10));
  const [rawText, setRawText] = useState('');
  const [selectedLabId, setSelectedLabId] = useState(labs[0]?.id || null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  // Imaging state
  const [modality, setModality] = useState('X-Ray');
  const [imgReportText, setImgReportText] = useState('');
  const [imgFile, setImgFile] = useState(null);
  const [imgBusy, setImgBusy] = useState(false);
  const [imgError, setImgError] = useState('');

  const activeLab = labs.find((l) => l.id === selectedLabId) || labs[0];

  const handleParse = async (e) => {
    e.preventDefault();
    setError('');
    if (!rawText.trim()) {
      setError('Paste lab report lines or load one of the sample panels.');
      return;
    }
    setBusy(true);
    try {
      const saved = await api.parseLab({
        title: title.trim() || `Lab Panel (${reportDate})`,
        report_date: reportDate,
        raw_text: rawText,
        source_type: 'paste',
      });
      setTitle('');
      setRawText('');
      await onRefreshLabs();
      setSelectedLabId(saved.id);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleLoadSample = async (sample) => {
    setError('');
    setBusy(true);
    try {
      const saved = await api.parseLab({
        title: sample.title,
        report_date: sample.date,
        raw_text: sample.text,
        source_type: 'sample',
      });
      await onRefreshLabs();
      setSelectedLabId(saved.id);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError('');
    setBusy(true);
    try {
      const fd = new FormData();
      fd.append('file', file);
      fd.append('title', title.trim() || file.name);
      fd.append('report_date', reportDate);
      const saved = await api.uploadLabFile(fd);
      await onRefreshLabs();
      setSelectedLabId(saved.id);
      e.target.value = '';
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleDelete = async (id) => {
    await api.deleteLab(id);
    await onRefreshLabs();
    if (selectedLabId === id) setSelectedLabId(null);
  };

  const handleImagingSubmit = async (e) => {
    e.preventDefault();
    setImgError('');
    if (!imgFile && !imgReportText.trim()) {
      setImgError('Attach an image file or paste the official radiology/ECG report text.');
      return;
    }
    setImgBusy(true);
    try {
      const fd = new FormData();
      fd.append('modality', modality);
      fd.append('report_text', imgReportText);
      if (imgFile) fd.append('file', imgFile);
      await api.submitImaging(fd);
      setImgReportText('');
      setImgFile(null);
      await onRefreshImaging();
    } catch (err) {
      setImgError(err.message);
    } finally {
      setImgBusy(false);
    }
  };

  return (
    <div className="space-y-5">
      {/* Header + Sub-tabs */}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white p-5">
        <div>
          <h1 className="flex items-center gap-2 text-lg font-bold text-slate-900">
            <FlaskConical className="h-5 w-5 text-teal-700" />
            Medical Report, Lab & Imaging Intelligence
          </h1>
          <p className="text-xs text-slate-500">
            Modules 5 & 6 + Biomarker Correlation Engine — extracts values, honors supplied reference ranges, and highlights multi-marker patterns.
          </p>
        </div>
        <div className="flex rounded-xl border border-slate-200 bg-slate-50 p-1 text-xs font-semibold">
          <button
            onClick={() => setSubTab('labs')}
            className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-1.5 transition ${
              subTab === 'labs' ? 'bg-white text-teal-800 shadow-xs' : 'text-slate-500 hover:text-slate-800'
            }`}
          >
            <FlaskConical className="h-3.5 w-3.5" /> Lab Reports ({labs.length})
          </button>
          <button
            onClick={() => setSubTab('imaging')}
            className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-1.5 transition ${
              subTab === 'imaging' ? 'bg-white text-teal-800 shadow-xs' : 'text-slate-500 hover:text-slate-800'
            }`}
          >
            <ImageIcon className="h-3.5 w-3.5" /> Imaging Assistance ({imagingRecords.length})
          </button>
        </div>
      </div>

      {subTab === 'labs' ? (
        <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
          {/* Upload / Paste Column */}
          <div className="space-y-4 xl:col-span-4">
            <div className="rounded-2xl border border-slate-200 bg-white p-5">
              <h2 className="text-sm font-semibold text-slate-900">Analyze New Lab Report</h2>
              <p className="mt-0.5 text-[11px] text-slate-500">Upload a text-based PDF/TXT/CSV or paste lab lines. Never invents missing values.</p>

              <label className="mt-3 flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-slate-200 bg-slate-50/70 p-4 text-center transition hover:border-teal-400 hover:bg-teal-50/30">
                <Upload className="h-5 w-5 text-teal-700" />
                <span className="mt-1 text-xs font-semibold text-slate-800">Upload PDF / TXT / CSV</span>
                <span className="text-[11px] text-slate-400">Text-extractable lab reports (parsed on FastAPI backend)</span>
                <input type="file" accept=".pdf,.txt,.csv,.md" onChange={handleFileUpload} className="hidden" />
              </label>

              <form onSubmit={handleParse} className="mt-4 space-y-3">
                <div className="grid grid-cols-2 gap-2.5">
                  <input
                    type="text"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="Report title"
                    className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-2 text-xs focus:border-teal-500 focus:bg-white focus:outline-none"
                  />
                  <input
                    type="date"
                    value={reportDate}
                    onChange={(e) => setReportDate(e.target.value)}
                    className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-2 text-xs focus:border-teal-500 focus:bg-white focus:outline-none"
                  />
                </div>
                <textarea
                  rows={5}
                  value={rawText}
                  onChange={(e) => setRawText(e.target.value)}
                  placeholder={`Paste lab values, e.g.:\nHemoglobin: 10.2 g/dL (Ref: 12.0 - 15.5)\nFerritin: 9.0 ng/mL (Ref: 15 - 150)\nTSH: 6.4 mIU/L (Ref: 0.4 - 4.0)`}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 p-3 font-mono text-[11px] text-slate-800 placeholder:text-slate-400 focus:border-teal-500 focus:bg-white focus:outline-none"
                />
                {error && <div className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-700">{error}</div>}
                <button
                  type="submit"
                  disabled={busy}
                  className="flex w-full items-center justify-center gap-2 rounded-xl bg-teal-700 py-2.5 text-xs font-semibold text-white hover:bg-teal-800 disabled:opacity-60"
                >
                  {busy ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
                  Parse & Correlate Biomarkers
                </button>
              </form>

              <div className="mt-4 border-t border-slate-100 pt-3">
                <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">One-Click Demo Lab Panels</p>
                <div className="mt-2 space-y-1.5">
                  {sampleLabs.map((s) => (
                    <button
                      key={s.id}
                      disabled={busy}
                      onClick={() => handleLoadSample(s)}
                      className="flex w-full items-center justify-between rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-left text-xs font-medium text-slate-700 hover:border-teal-300 hover:bg-teal-50 hover:text-teal-800"
                    >
                      <span>{s.title}</span>
                      <span className="text-[10px] text-teal-700">Load →</span>
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Stored Reports List */}
            <div className="rounded-2xl border border-slate-200 bg-white p-4">
              <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500">Saved Reports ({labs.length})</h3>
              <div className="mt-2 space-y-2">
                {labs.map((lab) => (
                  <div
                    key={lab.id}
                    className={`flex items-start justify-between gap-2 rounded-xl border p-3 transition ${
                      activeLab?.id === lab.id ? 'border-teal-400 bg-teal-50/50' : 'border-slate-100 bg-slate-50 hover:border-slate-300'
                    }`}
                  >
                    <button onClick={() => setSelectedLabId(lab.id)} className="flex-1 text-left">
                      <div className="text-xs font-semibold text-slate-900">{lab.title}</div>
                      <div className="text-[11px] text-slate-500">{lab.report_date} · {lab.markers.length} markers</div>
                    </button>
                    <button
                      onClick={() => handleDelete(lab.id)}
                      className="rounded-lg p-1 text-slate-400 hover:bg-red-50 hover:text-red-600"
                      title="Delete report"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Extracted Table + Biomarker Correlation Engine */}
          <div className="space-y-5 xl:col-span-8">
            {!activeLab ? (
              <div className="flex min-h-[360px] items-center justify-center rounded-2xl border border-dashed border-slate-300 bg-white p-8 text-center text-xs text-slate-500">
                Upload a lab report or load a demo panel to see biomarker extraction and correlations.
              </div>
            ) : (
              <>
                <div className="rounded-2xl border border-slate-200 bg-white p-5">
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div>
                      <h2 className="text-base font-bold text-slate-900">{activeLab.title}</h2>
                      <p className="text-xs text-slate-500">
                        Report Date: {activeLab.report_date} · <span className="font-medium text-amber-700">{activeLab.verification_status}</span>
                      </p>
                    </div>
                    <div className="text-[11px] text-slate-500">
                      {activeLab.markers.filter((m) => m.status !== 'Normal').length} flagged / {activeLab.markers.length} total
                    </div>
                  </div>
                  <p className="mt-2 text-xs text-slate-600">{activeLab.summary_notes}</p>
                </div>

                {/* Biomarker Correlation Engine Cards */}
                <div className="space-y-3">
                  <h3 className="flex items-center gap-2 text-sm font-bold text-slate-900">
                    <Sparkles className="h-4 w-4 text-teal-700" />
                    Biomarker Correlation Engine ({activeLab.correlations.length} pattern{activeLab.correlations.length === 1 ? '' : 's'})
                  </h3>
                  {activeLab.correlations.map((corr, idx) => (
                    <div
                      key={idx}
                      className={`rounded-2xl border p-4 ${
                        corr.severity === 'Attention'
                          ? 'border-amber-200 bg-amber-50/60'
                          : 'border-blue-200 bg-blue-50/50'
                      }`}
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div className="flex items-center gap-2 text-sm font-bold text-slate-900">
                          {corr.severity === 'Attention' ? (
                            <AlertTriangle className="h-4 w-4 text-amber-700" />
                          ) : (
                            <Info className="h-4 w-4 text-blue-700" />
                          )}
                          {corr.pattern}
                        </div>
                        <div className="flex flex-wrap gap-1">
                          {corr.markers_involved.map((mi) => (
                            <span key={mi} className="rounded-md bg-white px-2 py-0.5 text-[10px] font-semibold text-slate-700 border border-slate-200">
                              {mi}
                            </span>
                          ))}
                        </div>
                      </div>
                      <p className="mt-2 text-xs text-slate-800">{corr.explanation}</p>
                      <p className="mt-1.5 text-[11px] text-slate-600">
                        <strong>What cannot be concluded:</strong> {corr.cannot_conclude}
                      </p>
                      {corr.next_questions?.length > 0 && (
                        <div className="mt-2.5 rounded-lg bg-white/80 p-2.5 text-[11px] text-slate-700 border border-slate-200/70">
                          <span className="font-semibold text-teal-800">Questions for your doctor:</span>
                          <ul className="mt-1 list-disc pl-4 space-y-0.5">
                            {corr.next_questions.map((q) => <li key={q}>{q}</li>)}
                          </ul>
                        </div>
                      )}
                    </div>
                  ))}
                </div>

                {/* Extracted Biomarker Table */}
                <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white">
                  <table className="w-full min-w-[760px] border-collapse text-left text-xs">
                    <thead>
                      <tr className="border-b border-slate-200 bg-slate-50 text-[11px] font-semibold uppercase tracking-wide text-slate-500">
                        <th className="p-3.5">Test</th>
                        <th className="p-3.5">Value</th>
                        <th className="p-3.5">Reference Range</th>
                        <th className="p-3.5">Position</th>
                        <th className="p-3.5">Status</th>
                        <th className="p-3.5">Trend</th>
                        <th className="p-3.5 w-64">Meaning & Possible Causes</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {activeLab.markers.map((mk) => (
                        <tr key={mk.key} className="align-top hover:bg-slate-50/60">
                          <td className="p-3.5 font-semibold text-slate-900">{mk.test_name}</td>
                          <td className="p-3.5 font-bold text-slate-900">{mk.value} <span className="font-normal text-slate-500">{mk.unit}</span></td>
                          <td className="p-3.5">
                            <div className="text-slate-700">{mk.ref_text}</div>
                            <div className="text-[10px] text-slate-400">{mk.ref_source}</div>
                          </td>
                          <td className="p-3.5 w-28">
                            <RangeBar val={mk.value} low={mk.ref_low} high={mk.ref_high} status={mk.status} />
                          </td>
                          <td className="p-3.5"><LabStatusBadge status={mk.status} /></td>
                          <td className="p-3.5">
                            {mk.trend ? (
                              <span className="inline-flex items-center gap-1 text-[11px] font-medium text-slate-700">
                                {mk.trend.direction === 'up' && <TrendingUp className="h-3.5 w-3.5 text-rose-500" />}
                                {mk.trend.direction === 'down' && <TrendingDown className="h-3.5 w-3.5 text-amber-600" />}
                                {mk.trend.direction === 'unchanged' && <Minus className="h-3.5 w-3.5 text-slate-400" />}
                                {mk.trend.delta > 0 ? `+${mk.trend.delta}` : mk.trend.delta}
                                <span className="text-[10px] text-slate-400">vs {mk.trend.previous_value}</span>
                              </span>
                            ) : (
                              <span className="text-[11px] text-slate-400">—</span>
                            )}
                          </td>
                          <td className="p-3.5 text-[11px] text-slate-600">
                            <div>{mk.measures}</div>
                            <div className="mt-1 text-slate-500">
                              <strong>Possible context:</strong> {mk.possible_causes.join(', ')}
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            )}
          </div>
        </div>
      ) : (
        /* Module 6: Medical Imaging Assistance */
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 lg:col-span-5">
            <h2 className="text-sm font-bold text-slate-900">Imaging & Official Report Assistance</h2>
            <p className="mt-1 text-xs text-slate-500">
              Honest Module 6 safeguard: pixel-level tumor, fracture, or cancer detection is NOT claimed. Upload an image for readability check or paste the official radiologist/ECG report.
            </p>
            <form onSubmit={handleImagingSubmit} className="mt-4 space-y-3.5">
              <div>
                <label className="text-xs font-semibold text-slate-700">Imaging Modality</label>
                <select
                  value={modality}
                  onChange={(e) => setModality(e.target.value)}
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs text-slate-900"
                >
                  {['X-Ray', 'CT Scan', 'MRI Scan', 'Ultrasound', 'ECG Report / Image', 'Dermatology Photo', 'Ophthalmology Image'].map((m) => (
                    <option key={m} value={m}>{m}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="text-xs font-semibold text-slate-700">Optional File (PNG/JPG/PDF)</label>
                <input
                  type="file"
                  accept="image/*,.pdf"
                  onChange={(e) => setImgFile(e.target.files?.[0] || null)}
                  className="mt-1 block w-full rounded-lg border border-slate-200 bg-slate-50 p-2 text-xs text-slate-700"
                />
              </div>
              <div>
                <label className="text-xs font-semibold text-slate-700">Official Radiology / ECG Report Text (Recommended)</label>
                <textarea
                  rows={5}
                  value={imgReportText}
                  onChange={(e) => setImgReportText(e.target.value)}
                  placeholder="e.g., Chest X-ray PA view: No acute consolidation, effusion, or pneumothorax. Cardiac silhouette normal..."
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50 p-3 text-xs text-slate-900 focus:border-teal-500 focus:bg-white focus:outline-none"
                />
              </div>
              {imgError && <div className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-700">{imgError}</div>}
              <button
                type="submit"
                disabled={imgBusy}
                className="flex w-full items-center justify-center gap-2 rounded-xl bg-teal-700 py-2.5 text-xs font-semibold text-white hover:bg-teal-800 disabled:opacity-60"
              >
                {imgBusy ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileText className="h-4 w-4" />}
                Review Report / Check File
              </button>
            </form>
          </div>

          <div className="space-y-4 lg:col-span-7">
            <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs text-amber-900">
              <strong>Important Safety Boundary:</strong> Unvalidated consumer AI cannot reliably diagnose fractures, tumors, nodules, or cardiac ischemia from raw image pixels. Always obtain an official interpretation from a qualified radiologist or cardiologist.
            </div>
            {imagingRecords.length === 0 ? (
              <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center text-xs text-slate-400">
                No imaging records submitted yet.
              </div>
            ) : (
              imagingRecords.map((rec) => (
                <div key={rec.id} className="rounded-2xl border border-slate-200 bg-white p-5 space-y-2.5 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-900">{rec.modality} {rec.filename ? `· ${rec.filename}` : ''}</span>
                    <span className="text-[11px] text-slate-400">{rec.created_at.slice(0, 16).replace('T', ' ')}</span>
                  </div>
                  <ul className="list-disc pl-4 text-slate-700 space-y-1">
                    {rec.assessment.visible_features.map((f) => <li key={f}>{f}</li>)}
                  </ul>
                  {rec.assessment.flagged_report_terms?.length > 0 && (
                    <div className="flex flex-wrap items-center gap-1.5">
                      <span className="font-semibold text-amber-800">Report terms highlighted for physician review:</span>
                      {rec.assessment.flagged_report_terms.map((t) => (
                        <span key={t} className="rounded-md border border-amber-200 bg-amber-50 px-2 py-0.5 font-semibold text-amber-800">{t}</span>
                      ))}
                    </div>
                  )}
                  <p className="text-slate-600"><strong>Recommendation:</strong> {rec.assessment.recommendation}</p>
                  <p className="text-[11px] text-slate-500"><strong>Limitations:</strong> {rec.assessment.limitations}</p>
                </div>
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
}

function RangeBar({ val, low, high, status }) {
  const span = Math.max(high - low, 1);
  const pad = span * 0.4;
  const min = low - pad;
  const max = high + pad;
  const pct = Math.min(100, Math.max(0, ((val - min) / (max - min)) * 100));
  const lowPct = ((low - min) / (max - min)) * 100;
  const highPct = ((high - min) / (max - min)) * 100;
  const dotColor = status === 'Low' ? 'bg-amber-600' : status === 'High' ? 'bg-rose-600' : 'bg-emerald-600';

  return (
    <div className="relative h-2.5 w-24 rounded-full bg-slate-200">
      <div
        className="absolute top-0 h-2.5 rounded-full bg-emerald-200"
        style={{ left: `${lowPct}%`, width: `${Math.max(4, highPct - lowPct)}%` }}
      />
      <div
        className={`absolute top-1/2 h-3.5 w-3.5 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-white shadow ${dotColor}`}
        style={{ left: `${pct}%` }}
      />
    </div>
  );
}
