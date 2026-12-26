import React from 'react';
import { AlertTriangle, AlertCircle, CalendarClock, CheckCircle2, Info } from 'lucide-react';

export function UrgencyBadge({ level, size = 'md' }) {
  const norm = (level || '').toUpperCase();
  const configs = {
    EMERGENCY: {
      cls: 'bg-red-50 text-red-700 border-red-200',
      Icon: AlertTriangle,
      label: 'EMERGENCY',
    },
    URGENT: {
      cls: 'bg-amber-50 text-amber-800 border-amber-200',
      Icon: AlertCircle,
      label: 'URGENT',
    },
    ROUTINE: {
      cls: 'bg-blue-50 text-blue-700 border-blue-200',
      Icon: CalendarClock,
      label: 'ROUTINE',
    },
    'SELF-CARE': {
      cls: 'bg-emerald-50 text-emerald-700 border-emerald-200',
      Icon: CheckCircle2,
      label: 'SELF-CARE',
    },
  };
  const cfg = configs[norm] || {
    cls: 'bg-slate-50 text-slate-700 border-slate-200',
    Icon: Info,
    label: norm || 'INFO',
  };
  const { Icon } = cfg;
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border font-semibold tracking-wide ${cfg.cls} ${
        size === 'sm' ? 'px-2 py-0.5 text-[11px]' : 'px-3 py-1 text-xs'
      }`}
    >
      <Icon className={size === 'sm' ? 'h-3 w-3' : 'h-3.5 w-3.5'} />
      {cfg.label}
    </span>
  );
}

export function LabStatusBadge({ status }) {
  const s = (status || '').toLowerCase();
  let cls = 'bg-slate-100 text-slate-600 border-slate-200';
  if (s === 'low') cls = 'bg-amber-50 text-amber-800 border-amber-200';
  else if (s === 'high') cls = 'bg-rose-50 text-rose-700 border-rose-200';
  else if (s === 'normal') cls = 'bg-emerald-50 text-emerald-700 border-emerald-200';
  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${cls}`}>
      {status || 'Indeterminate'}
    </span>
  );
}
