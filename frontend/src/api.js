// Relative URLs only — proxied by Vite dev server to FastAPI backend on 127.0.0.1:8000

async function req(path, options = {}) {
  const res = await fetch(path, {
    headers: options.body instanceof FormData ? undefined : { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  if (!res.ok) {
    let msg = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (data?.detail) msg = typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail);
    } catch {
      // ignore json parse failure
    }
    throw new Error(msg);
  }
  return res.json();
}

export const api = {
  getMeta: () => req('/api/meta'),
  getProfile: () => req('/api/profile'),
  updateProfile: (payload) => req('/api/profile', { method: 'PUT', body: JSON.stringify(payload) }),
  consult: (payload) => req('/api/consult', { method: 'POST', body: JSON.stringify(payload) }),
  getConsultations: () => req('/api/consultations'),
  getLabs: () => req('/api/labs'),
  parseLab: (payload) => req('/api/labs/parse', { method: 'POST', body: JSON.stringify(payload) }),
  uploadLabFile: (formData) => req('/api/labs/upload', { method: 'POST', body: formData }),
  deleteLab: (id) => req(`/api/labs/${id}`, { method: 'DELETE' }),
  getImaging: () => req('/api/imaging'),
  submitImaging: (formData) => req('/api/imaging/assist', { method: 'POST', body: formData }),
  checkMedications: (payload) => req('/api/medications/check', { method: 'POST', body: JSON.stringify(payload) }),
  getVitals: (metric) => req(metric ? `/api/vitals?metric=${encodeURIComponent(metric)}` : '/api/vitals'),
  addVital: (payload) => req('/api/vitals', { method: 'POST', body: JSON.stringify(payload) }),
  getPreventive: () => req('/api/preventive'),
  getHandoff: () => req('/api/handoff'),
  getAudit: () => req('/api/audit'),
  resetData: (reseedDemo = false) => req('/api/privacy/reset', { method: 'POST', body: JSON.stringify({ reseed_demo: reseedDemo }) }),
};
