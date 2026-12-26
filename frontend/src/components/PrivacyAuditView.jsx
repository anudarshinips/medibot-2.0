import React, { useEffect, useState } from 'react';
import { Lock, Trash2, RotateCcw, ShieldAlert, CheckCircle2 } from 'lucide-react';
import { api } from '../api';

export function PrivacyAuditView({ onDataReset }) {
  const [audit, setAudit] = useState(null);
  const [statusMsg, setStatusMsg] = useState('');

  const load = async () => {
    const res = await api.getAudit();
    setAudit(res);
  };

  useEffect(() => {
    load();
  }, []);

  const handleReset = async (reseed) => {
    const ok = window.confirm(
      reseed
        ? 'Replace current workspace data with the clean editable demo patient profile?'
        : 'Permanently delete all stored consultations, lab reports, vitals, and profile entries from local SQLite?'
    );
    if (!ok) return;
    await api.resetData(reseed);
    setStatusMsg(reseed ? 'Reloaded clean demo dataset.' : 'All stored local health records deleted.');
    await onDataReset();
    await load();
  };

  return (
    <div className="space-y-5">
      <div className="rounded-2xl border border-slate-200 bg-white p-5">
        <h1 className="flex items-center gap-2 text-lg font-bold text-slate-900">
          <Lock className="h-5 w-5 text-teal-700" />
          Data Privacy, Security Posture & Audit Log
        </h1>
        <p className="mt-1 text-xs text-slate-500">
          Module 15 — Full transparency on how this prototype stores data. We never claim production encryption or compliance that isn’t implemented.
        </p>
      </div>

      {/* Honest Security Disclosure */}
      <div className="rounded-2xl border border-amber-300 bg-amber-50 p-5 text-xs text-amber-950 space-y-2">
        <div className="flex items-center gap-2 text-sm font-bold text-amber-900">
          <ShieldAlert className="h-5 w-5 text-amber-700" />
          Honest Prototype Security Disclosure
        </div>
        <p>{audit?.security_disclosure?.note}</p>
        <div className="grid gap-2 pt-1 sm:grid-cols-3 text-[11px]">
          <div className="rounded-lg border border-amber-200 bg-white/80 p-2.5">
            <div className="text-slate-500">Storage</div>
            <div className="font-semibold text-slate-900">Local SQLite (Unencrypted)</div>
          </div>
          <div className="rounded-lg border border-amber-200 bg-white/80 p-2.5">
            <div className="text-slate-500">HIPAA / DPDP Certification</div>
            <div className="font-semibold text-red-700">Not Certified (Prototype)</div>
          </div>
          <div className="rounded-lg border border-amber-200 bg-white/80 p-2.5">
            <div className="text-slate-500">CDSCO Medical Device Status</div>
            <div className="font-semibold text-red-700">Not Approved for Clinical Use</div>
          </div>
        </div>
      </div>

      {/* Data Retention & Deletion */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5">
        <h2 className="text-sm font-bold text-slate-900">Data Controls & Retention</h2>
        <p className="mt-1 text-xs text-slate-500">You control all records stored in this workspace database.</p>
        {statusMsg && (
          <div className="mt-3 inline-flex items-center gap-1.5 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-1.5 text-xs font-medium text-emerald-800">
            <CheckCircle2 className="h-3.5 w-3.5" /> {statusMsg}
          </div>
        )}
        <div className="mt-4 flex flex-wrap gap-3">
          <button
            onClick={() => handleReset(true)}
            className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-100"
          >
            <RotateCcw className="h-4 w-4 text-teal-700" />
            Reload Demo Patient Data
          </button>
          <button
            onClick={() => handleReset(false)}
            className="inline-flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-2 text-xs font-semibold text-red-700 hover:bg-red-100"
          >
            <Trash2 className="h-4 w-4" />
            Delete All My Local Data
          </button>
        </div>
      </div>

      {/* Audit Log */}
      <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white">
        <div className="border-b border-slate-200 px-5 py-3.5">
          <h2 className="text-sm font-bold text-slate-900">Activity Audit Log ({audit?.logs?.length || 0} recent events)</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[600px] border-collapse text-left text-xs">
            <thead>
              <tr className="bg-slate-50 text-[11px] font-semibold uppercase tracking-wide text-slate-500 border-b border-slate-200">
                <th className="p-3">Timestamp (UTC)</th>
                <th className="p-3">Action</th>
                <th className="p-3">Category</th>
                <th className="p-3">Details</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {(audit?.logs || []).map((log) => (
                <tr key={log.id} className="hover:bg-slate-50/50">
                  <td className="p-3 font-mono text-[11px] text-slate-500">{log.created_at.replace('T', ' ')}</td>
                  <td className="p-3 font-semibold text-slate-900">{log.action}</td>
                  <td className="p-3">
                    <span className="rounded-md bg-slate-100 px-2 py-0.5 text-[10px] font-semibold uppercase text-slate-600">{log.category}</span>
                  </td>
                  <td className="p-3 text-slate-600">{log.details}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
