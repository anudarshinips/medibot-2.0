import React, { useCallback, useEffect, useState } from 'react';
import {
  LayoutDashboard,
  Stethoscope,
  GitCompare,
  FlaskConical,
  Pill,
  ClipboardList,
  ShieldCheck,
  FileText,
  Lock,
  PhoneCall,
  Menu,
  X,
  Activity,
} from 'lucide-react';
import { api } from './api';
import { EmergencyModal } from './components/EmergencyModal';
import { DashboardView } from './components/DashboardView';
import { ConsultView } from './components/ConsultView';
import { DifferentialView } from './components/DifferentialView';
import { LabsAndImagingView } from './components/LabsAndImagingView';
import { MedicationSafetyView } from './components/MedicationSafetyView';
import { HealthRecordView } from './components/HealthRecordView';
import { PreventiveView } from './components/PreventiveView';
import { HandoffView } from './components/HandoffView';
import { PrivacyAuditView } from './components/PrivacyAuditView';

const NAV_ITEMS = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'consult', label: 'Consult & Triage', icon: Stethoscope },
  { id: 'differential', label: 'Differential Matrix', icon: GitCompare },
  { id: 'labs', label: 'Lab & Imaging', icon: FlaskConical },
  { id: 'meds', label: 'Medication Safety', icon: Pill },
  { id: 'record', label: 'Health Record', icon: ClipboardList },
  { id: 'preventive', label: 'Preventive & Evidence', icon: ShieldCheck },
  { id: 'handoff', label: 'Doctor Handoff', icon: FileText },
  { id: 'privacy', label: 'Privacy & Audit', icon: Lock },
];

export default function App() {
  const [tab, setTab] = useState('dashboard');
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const [emergencyOpen, setEmergencyOpen] = useState(false);

  const [meta, setMeta] = useState(null);
  const [profile, setProfile] = useState(null);
  const [consultations, setConsultations] = useState([]);
  const [activeResult, setActiveResult] = useState(null);
  const [labs, setLabs] = useState([]);
  const [vitals, setVitals] = useState([]);
  const [imagingRecords, setImagingRecords] = useState([]);

  const [consultInitMode, setConsultInitMode] = useState('general_physician');
  const [consultInitText, setConsultInitText] = useState('');
  const [consultLoading, setConsultLoading] = useState(false);
  const [bootError, setBootError] = useState('');

  const loadAll = useCallback(async () => {
    try {
      const [m, p, c, l, v, im] = await Promise.all([
        api.getMeta(),
        api.getProfile(),
        api.getConsultations(),
        api.getLabs(),
        api.getVitals(),
        api.getImaging(),
      ]);
      setMeta(m);
      setProfile(p);
      setConsultations(c.items || []);
      setLabs(l.items || []);
      setVitals(v.items || []);
      setImagingRecords(im.items || []);
      if ((c.items || []).length > 0 && !activeResult) {
        setActiveResult(c.items[0]);
      }
      setBootError('');
    } catch (err) {
      setBootError(`Unable to connect to FastAPI backend: ${err.message}`);
    }
  }, [activeResult]);

  useEffect(() => {
    loadAll();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const refreshLabs = async () => {
    const [l, v] = await Promise.all([api.getLabs(), api.getVitals()]);
    setLabs(l.items || []);
    setVitals(v.items || []);
  };

  const refreshImaging = async () => {
    const im = await api.getImaging();
    setImagingRecords(im.items || []);
  };

  const refreshVitals = async () => {
    const v = await api.getVitals();
    setVitals(v.items || []);
  };

  const handleRunConsult = async (payload) => {
    setConsultLoading(true);
    try {
      const saved = await api.consult(payload);
      setActiveResult(saved);
      const c = await api.getConsultations();
      setConsultations(c.items || []);
      return saved;
    } finally {
      setConsultLoading(false);
    }
  };

  const handleQuickConsult = async (text, mode) => {
    setConsultInitMode(mode || 'general_physician');
    setConsultInitText(text || '');
    setTab('consult');
    if (text && text.trim().length >= 3) {
      await handleRunConsult({ mode: mode || 'general_physician', complaint: text.trim() });
    }
  };

  const handleNavigate = (nextTab) => {
    setTab(nextTab);
    setMobileNavOpen(false);
  };

  return (
    <div className="min-h-screen bg-clinical-bg text-clinical-ink">
      {/* Persistent Top Safety Bar */}
      <header className="no-print sticky top-0 z-40 border-b border-slate-200 bg-white/95 backdrop-blur-sm">
        <div className="flex h-14 items-center justify-between px-4 lg:px-6">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileNavOpen((v) => !v)}
              className="rounded-lg p-1.5 text-slate-600 hover:bg-slate-100 lg:hidden"
              aria-label="Toggle Menu"
            >
              {mobileNavOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </button>
            <button onClick={() => handleNavigate('dashboard')} className="flex items-center gap-2.5">
              <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-teal-700 text-white shadow-xs">
                <Activity className="h-4.5 w-4.5" />
              </div>
              <div className="text-left leading-tight">
                <div className="text-sm font-bold tracking-tight text-slate-900">MEDI-BOT <span className="text-teal-700">2.0</span></div>
                <div className="hidden text-[10px] font-medium text-slate-500 sm:block">AI Medical Intelligence Prototype · Not a licensed physician</div>
              </div>
            </button>
          </div>

          <div className="flex items-center gap-2.5">
            {profile && (
              <button
                onClick={() => handleNavigate('record')}
                className="hidden items-center gap-2 rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-medium text-slate-700 hover:border-teal-300 md:inline-flex"
              >
                <span className="h-2 w-2 rounded-full bg-teal-600" />
                <span>{profile.age ? `${profile.age}y` : 'Profile'} · {profile.biological_sex || 'Editable'}</span>
                {profile.is_demo && <span className="rounded bg-amber-100 px-1.5 py-0.5 text-[9px] font-bold uppercase text-amber-800">Demo</span>}
              </button>
            )}
            <button
              onClick={() => setEmergencyOpen(true)}
              className="inline-flex items-center gap-1.5 rounded-full bg-red-600 px-3.5 py-1.5 text-xs font-bold text-white shadow-xs transition hover:bg-red-700"
            >
              <PhoneCall className="h-3.5 w-3.5" />
              Emergency 112
            </button>
          </div>
        </div>
      </header>

      <div className="flex">
        {/* Left Navigation Rail */}
        <aside
          className={`no-print fixed inset-y-14 left-0 z-30 w-60 transform border-r border-slate-200 bg-white transition-transform lg:sticky lg:top-14 lg:h-[calc(100vh-3.5rem)] lg:translate-x-0 ${
            mobileNavOpen ? 'translate-x-0' : '-translate-x-full'
          }`}
        >
          <div className="flex h-full flex-col justify-between p-3">
            <nav className="space-y-1">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                const active = tab === item.id;
                return (
                  <button
                    key={item.id}
                    onClick={() => handleNavigate(item.id)}
                    className={`flex w-full items-center gap-2.5 rounded-xl px-3 py-2.5 text-xs font-semibold transition ${
                      active
                        ? 'bg-teal-50 text-teal-800 border border-teal-200/80'
                        : 'text-slate-600 border border-transparent hover:bg-slate-50 hover:text-slate-900'
                    }`}
                  >
                    <Icon className={`h-4 w-4 ${active ? 'text-teal-700' : 'text-slate-400'}`} />
                    <span>{item.label}</span>
                  </button>
                );
              })}
            </nav>

            <div className="rounded-xl border border-slate-100 bg-slate-50 p-3 text-[11px] text-slate-500">
              <div className="font-semibold text-slate-700">Safety Priority #1</div>
              <p className="mt-0.5 leading-snug">
                Educational clinical decision support only. Always verify findings with a qualified physician.
              </p>
            </div>
          </div>
        </aside>

        {/* Backdrop for mobile nav */}
        {mobileNavOpen && (
          <div
            onClick={() => setMobileNavOpen(false)}
            className="fixed inset-0 z-20 bg-slate-900/30 lg:hidden"
          />
        )}

        {/* Main Workspace Canvas */}
        <main className="flex-1 p-4 lg:p-6">
          <div className="mx-auto max-w-7xl">
            {bootError && (
              <div className="mb-4 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-xs text-red-700">
                {bootError}
              </div>
            )}

            {tab === 'dashboard' && (
              <DashboardView
                profile={profile}
                meta={meta}
                labs={labs}
                vitals={vitals}
                consultations={consultations}
                onNavigate={handleNavigate}
                onQuickConsult={handleQuickConsult}
              />
            )}

            {tab === 'consult' && (
              <ConsultView
                modes={meta?.modes || []}
                initialMode={consultInitMode}
                initialComplaint={consultInitText}
                consultations={consultations}
                activeResult={activeResult}
                onRunConsult={handleRunConsult}
                onSelectConsult={(c) => setActiveResult(c)}
                onNavigate={handleNavigate}
                loading={consultLoading}
              />
            )}

            {tab === 'differential' && (
              <DifferentialView
                consultations={consultations}
                activeResult={activeResult}
                onSelectConsult={(c) => setActiveResult(c)}
                onNavigate={handleNavigate}
              />
            )}

            {tab === 'labs' && (
              <LabsAndImagingView
                labs={labs}
                sampleLabs={meta?.sample_labs || []}
                imagingRecords={imagingRecords}
                onRefreshLabs={refreshLabs}
                onRefreshImaging={refreshImaging}
              />
            )}

            {tab === 'meds' && (
              <MedicationSafetyView catalog={meta?.medications_catalog || []} profile={profile} />
            )}

            {tab === 'record' && profile && (
              <HealthRecordView
                profile={profile}
                vitals={vitals}
                onProfileSaved={(p) => setProfile(p)}
                onVitalAdded={refreshVitals}
              />
            )}

            {tab === 'preventive' && <PreventiveView profile={profile} />}

            {tab === 'handoff' && <HandoffView />}

            {tab === 'privacy' && (
              <PrivacyAuditView
                onDataReset={async () => {
                  setActiveResult(null);
                  await loadAll();
                }}
              />
            )}
          </div>
        </main>
      </div>

      <EmergencyModal open={emergencyOpen} onClose={() => setEmergencyOpen(false)} />
    </div>
  );
}
